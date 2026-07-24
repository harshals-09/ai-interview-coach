"""
ai-interview-coach/backend/app/api/v1/endpoints/voice.py

WebSocket endpoint for real-time voice interviews.

Connection lifecycle
────────────────────
  ws://host/api/v1/voice/ws?token=<access_jwt>

  1. Client connects → server validates JWT → creates VoiceSession
  2. Client sends  { "type": "start",  "config": {...} }
  3. Server sends  { "type": "ai_question", "text": "...", "tts_audio": "..." }
  4. Client sends audio chunks: { "type": "audio", "data": "<base64>" }
  5. Client sends  { "type": "end_turn" }
  6. Server → transcript, evaluation, next question (repeat from step 3)
  7. When all questions done → server sends session_complete
  8. Client may send { "type": "end_session" } at any time for early exit
"""
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
from fastapi.websockets import WebSocketState

from app.core.security import decode_token
from app.core.logging import logger
from app.schemas.voice import ClientMessage, VoiceConfig
from app.services.voice_session import VoiceSession

router = APIRouter(prefix="/voice", tags=["Voice"])


# ── Active sessions registry (in-process; use Redis pub/sub for multi-node) ──
_active_sessions: dict[str, VoiceSession] = {}


async def _authenticate_ws(websocket: WebSocket, token: str) -> str | None:
    """Decode JWT from query param. Return user_id string or None."""
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return None
    return payload["sub"]


@router.websocket("/ws")
async def voice_ws(
    websocket: WebSocket,
    token: str = Query(..., description="Access JWT"),
):
    """
    Real-time voice interview WebSocket.

    Query params
    ------------
    token : str   — access token (same JWT used for REST calls)
    """
    # ── Auth ──────────────────────────────────────────────────────────────────
    user_id = await _authenticate_ws(websocket, token)
    if user_id is None:
        return

    await websocket.accept()
    logger.info(f"Voice WS connected: user={user_id}")

    session: VoiceSession | None = None

    async def _send(payload: dict) -> None:
        """Send a dict as JSON if the socket is still open."""
        if websocket.client_state == WebSocketState.CONNECTED:
            try:
                await websocket.send_text(json.dumps(payload))
            except Exception:
                pass

    try:
        while True:
            raw = await websocket.receive_text()

            try:
                msg = ClientMessage.model_validate_json(raw)
            except Exception as exc:
                await _send({"type": "error", "detail": f"Invalid message: {exc}", "recoverable": True})
                continue

            # ── Handle each client message type ───────────────────────────────

            if msg.type == "start":
                config = msg.config or VoiceConfig()
                session = VoiceSession(config=config, send=_send)
                conn_key = f"{user_id}:{id(session)}"
                _active_sessions[conn_key] = session
                logger.info(f"Voice session started: {conn_key} type={config.interview_type}")
                await session.start()

            elif msg.type == "audio":
                if session is None:
                    await _send({"type": "error", "detail": "Send 'start' first.", "recoverable": True})
                    continue
                if msg.data:
                    await session.push_audio_chunk(msg.data)

            elif msg.type == "end_turn":
                if session is None:
                    await _send({"type": "error", "detail": "No active session.", "recoverable": True})
                    continue
                await session.end_turn()

            elif msg.type == "skip":
                if session:
                    await session.skip()

            elif msg.type == "end_session":
                if session:
                    await session.end_session()
                break

    except WebSocketDisconnect:
        logger.info(f"Voice WS disconnected: user={user_id}")
    except Exception as exc:
        logger.error(f"Voice WS error for user={user_id}: {exc}")
        await _send({"type": "error", "detail": str(exc), "recoverable": False})
    finally:
        # Cleanup
        keys_to_remove = [k for k, v in _active_sessions.items() if v is session]
        for k in keys_to_remove:
            _active_sessions.pop(k, None)
        if websocket.client_state == WebSocketState.CONNECTED:
            await websocket.close()
        logger.info(f"Voice WS cleaned up: user={user_id}")
