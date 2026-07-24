// ai-interview-coach/frontend/src/hooks/useVoiceInterview.ts
//
// Encapsulates the full WebSocket + MediaRecorder lifecycle for voice interviews.
//
// Usage
// ─────
//   const vi = useVoiceInterview({ onMessage, onError })
//   vi.connect(token, config)   // open WS
//   vi.startRecording()         // begin capturing mic audio
//   vi.stopRecording()          // flush buffer → send end_turn
//   vi.skip()                   // skip current question
//   vi.endSession()             // graceful finish
//   vi.disconnect()             // close WS
//
import { useRef, useState, useCallback } from 'react'

// ── Protocol types ────────────────────────────────────────────────────────────

export interface VoiceConfig {
  interview_type?: string
  difficulty?: string
  role?: string
  company?: string
  num_questions?: number
  language?: string
  tts_enabled?: boolean
  tts_voice?: string
}

export type VoiceSessionPhase =
  | 'idle'
  | 'connecting'
  | 'ready'
  | 'listening'
  | 'processing'
  | 'speaking'        // TTS playing
  | 'complete'
  | 'error'

export interface ServerMessage {
  type: string
  [key: string]: unknown
}

interface UseVoiceInterviewOptions {
  onMessage: (msg: ServerMessage) => void
  onError?: (detail: string) => void
  onPhaseChange?: (phase: VoiceSessionPhase) => void
}

// ── Helpers ───────────────────────────────────────────────────────────────────

const WS_BASE =
  (import.meta.env.VITE_API_BASE_URL as string ?? '/api/v1')
    .replace(/^http/, 'ws')
    .replace(/\/api\/v1$/, '')   // strip path — we append /api/v1/voice/ws

function buildWsUrl(token: string): string {
  const base = (import.meta.env.VITE_API_BASE_URL as string ?? 'http://localhost:8000/api/v1')
    .replace(/^https?/, (p) => (p === 'https' ? 'wss' : 'ws'))
  return `${base}/voice/ws?token=${encodeURIComponent(token)}`
}

function toBase64(buffer: ArrayBuffer): string {
  const bytes = new Uint8Array(buffer)
  let bin = ''
  bytes.forEach((b) => (bin += String.fromCharCode(b)))
  return btoa(bin)
}

// ── Hook ──────────────────────────────────────────────────────────────────────

export function useVoiceInterview({
  onMessage,
  onError,
  onPhaseChange,
}: UseVoiceInterviewOptions) {
  const wsRef = useRef<WebSocket | null>(null)
  const recorderRef = useRef<MediaRecorder | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const [phase, setPhaseState] = useState<VoiceSessionPhase>('idle')
  const audioQueueRef = useRef<string[]>([])
  const isPlayingRef = useRef(false)

  const setPhase = useCallback(
    (p: VoiceSessionPhase) => {
      setPhaseState(p)
      onPhaseChange?.(p)
    },
    [onPhaseChange],
  )

  // ── Internal send ─────────────────────────────────────────────────────────
  const _send = useCallback((payload: object) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(payload))
    }
  }, [])

  // ── TTS playback queue ─────────────────────────────────────────────────────
  const _playNextAudio = useCallback(() => {
    if (isPlayingRef.current || audioQueueRef.current.length === 0) return
    const b64 = audioQueueRef.current.shift()!
    isPlayingRef.current = true
    setPhase('speaking')

    try {
      const binary = atob(b64)
      const bytes = new Uint8Array(binary.length)
      for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i)
      const blob = new Blob([bytes], { type: 'audio/mpeg' })
      const url = URL.createObjectURL(blob)
      const audio = new Audio(url)
      audio.onended = () => {
        URL.revokeObjectURL(url)
        isPlayingRef.current = false
        if (audioQueueRef.current.length > 0) {
          _playNextAudio()
        } else {
          setPhase('listening')
        }
      }
      audio.onerror = () => {
        isPlayingRef.current = false
        setPhase('listening')
      }
      audio.play().catch(() => {
        isPlayingRef.current = false
        setPhase('listening')
      })
    } catch {
      isPlayingRef.current = false
      setPhase('listening')
    }
  }, [setPhase])

  const _queueAudio = useCallback(
    (b64: string) => {
      audioQueueRef.current.push(b64)
      _playNextAudio()
    },
    [_playNextAudio],
  )

  // ── Connect ───────────────────────────────────────────────────────────────
  const connect = useCallback(
    (token: string, config: VoiceConfig = {}) => {
      if (wsRef.current) return   // already connected
      setPhase('connecting')

      const ws = new WebSocket(buildWsUrl(token))
      wsRef.current = ws

      ws.onopen = () => {
        setPhase('ready')
        _send({ type: 'start', config })
      }

      ws.onmessage = (event) => {
        let msg: ServerMessage
        try {
          msg = JSON.parse(event.data)
        } catch {
          return
        }

        // Handle TTS audio
        if ((msg.type === 'ai_question' || msg.type === 'ready') && msg.tts_audio) {
          _queueAudio(msg.tts_audio as string)
        } else if (msg.type === 'evaluation') {
          setPhase('processing')
          setTimeout(() => setPhase('listening'), 800)
        } else if (msg.type === 'session_complete') {
          setPhase('complete')
        } else if (msg.type === 'error') {
          const detail = msg.detail as string ?? 'Unknown error'
          onError?.(detail)
          if (!(msg.recoverable as boolean)) setPhase('error')
        }

        onMessage(msg)
      }

      ws.onerror = () => {
        setPhase('error')
        onError?.('WebSocket connection error')
      }

      ws.onclose = () => {
        wsRef.current = null
        if (phase !== 'complete' && phase !== 'error') {
          setPhaseState('idle')
        }
      }
    },
    [_send, _queueAudio, onMessage, onError, phase, setPhase],
  )

  // ── Start recording ───────────────────────────────────────────────────────
  const startRecording = useCallback(async () => {
    if (recorderRef.current?.state === 'recording') return
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { sampleRate: 16000, channelCount: 1, echoCancellation: true },
      })
      streamRef.current = stream

      const mimeType = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
        ? 'audio/webm;codecs=opus'
        : 'audio/webm'

      const recorder = new MediaRecorder(stream, { mimeType, audioBitsPerSecond: 32000 })
      recorderRef.current = recorder

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) {
          e.data.arrayBuffer().then((buf) => {
            _send({ type: 'audio', data: toBase64(buf) })
          })
        }
      }

      recorder.start(250)   // emit 250 ms chunks
      setPhase('listening')
    } catch (err) {
      onError?.('Microphone access denied. Please allow microphone permissions.')
      setPhase('error')
    }
  }, [_send, onError, setPhase])

  // ── Stop recording → end_turn ─────────────────────────────────────────────
  const stopRecording = useCallback(() => {
    const recorder = recorderRef.current
    if (!recorder || recorder.state === 'inactive') return

    recorder.onstop = () => {
      _send({ type: 'end_turn' })
      setPhase('processing')
      streamRef.current?.getTracks().forEach((t) => t.stop())
      streamRef.current = null
      recorderRef.current = null
    }
    recorder.stop()
  }, [_send, setPhase])

  // ── Skip, end session, disconnect ─────────────────────────────────────────
  const skip = useCallback(() => {
    if (recorderRef.current?.state === 'recording') {
      recorderRef.current.stop()
    }
    _send({ type: 'skip' })
    setPhase('processing')
  }, [_send, setPhase])

  const endSession = useCallback(() => {
    _send({ type: 'end_session' })
    setPhase('complete')
  }, [_send, setPhase])

  const disconnect = useCallback(() => {
    recorderRef.current?.stop()
    streamRef.current?.getTracks().forEach((t) => t.stop())
    wsRef.current?.close()
    wsRef.current = null
    setPhase('idle')
  }, [setPhase])

  return {
    phase,
    connect,
    startRecording,
    stopRecording,
    skip,
    endSession,
    disconnect,
  }
}
