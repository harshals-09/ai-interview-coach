# 🎯 AI Interview Coach

> A production-ready full-stack AI-powered interview simulation, evaluation, and coaching platform.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.4-3178C6?logo=typescript)](https://typescriptlang.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql)](https://postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker)](https://docker.com)

---

## ✨ Features

| Module | Capabilities |
|--------|-------------|
| **Auth** | JWT login/register, refresh tokens, bcrypt passwords |
| **Dashboard** | Stats, skill radar, recent sessions, AI recommendations |
| **Interviews** | HR, Technical, Behavioral, Aptitude, Coding, Custom |
| **AI Evaluation** | 7-dimension scoring, ideal answers, follow-up questions |
| **Voice** | Whisper STT, real-time transcription |
| **Analytics** | Skill breakdown, score trends, weekly insights |
| **Admin** | User management, question bank, platform stats |

---

## 🏗️ Architecture

```
ai-interview-coach/
├── backend/               # FastAPI Python backend
│   ├── app/
│   │   ├── api/v1/        # REST endpoints (auth, interviews, analytics, admin, ai)
│   │   ├── core/          # Config, security (JWT), logging
│   │   ├── db/            # SQLAlchemy engine + session
│   │   ├── models/        # ORM models (User, Question, Session, Answer)
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   └── services/      # Business logic + AI evaluation engine
│   ├── alembic/           # Database migrations
│   └── tests/             # pytest integration tests
│
├── frontend/              # React 18 + TypeScript + Tailwind
│   └── src/
│       ├── components/    # UI primitives + layout
│       ├── pages/         # Route-level page components
│       ├── services/      # Axios API clients
│       ├── store/         # Zustand global state
│       ├── types/         # TypeScript interfaces
│       └── utils/         # Helpers (cn, format)
│
└── docker-compose.yml     # One-command stack (db + redis + backend + frontend)
```

---

## 🚀 Quick Start

### Prerequisites
- Docker + Docker Compose
- Node 20+ (for frontend dev)
- Python 3.11+ (for backend dev)

### 1. Clone & configure
```bash
git clone https://github.com/your-org/ai-interview-coach
cd ai-interview-coach
cp backend/.env.example backend/.env
# Edit backend/.env — set SECRET_KEY and OPENAI_API_KEY
```

### 2. Start with Docker Compose
```bash
docker compose up --build
```
- **Frontend**: http://localhost
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### 3. Run backend locally (dev)
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in DATABASE_URL and SECRET_KEY

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --port 8000
```

### 4. Run frontend locally (dev)
```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev   # → http://localhost:3000
```

---

## 🧪 Running Tests

```bash
cd backend
pip install pytest pytest-asyncio httpx
pytest tests/ -v
```

---

## 🔑 Environment Variables

### Backend (`backend/.env`)

| Variable | Description | Required |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | ✅ |
| `SECRET_KEY` | JWT signing key (≥32 chars) | ✅ |
| `OPENAI_API_KEY` | OpenAI API key for GPT + Whisper | ⚡ |
| `GEMINI_API_KEY` | Google Gemini API key | ⚡ |
| `DEFAULT_AI_PROVIDER` | `openai` \| `gemini` \| mock | - |
| `DEBUG` | Enable docs + debug logs | - |

### Frontend (`frontend/.env.local`)

| Variable | Description |
|----------|-------------|
| `VITE_API_BASE_URL` | Backend API base URL |

---

## 📡 API Reference

| Method | Endpoint | Description |
|--------|---------|-------------|
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | Login → JWT tokens |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| GET | `/api/v1/auth/me` | Current user |
| GET | `/api/v1/interviews/questions` | List questions |
| POST | `/api/v1/interviews/sessions` | Start session |
| POST | `/api/v1/interviews/answers` | Submit + evaluate answer |
| POST | `/api/v1/interviews/sessions/{id}/complete` | Complete session |
| GET | `/api/v1/analytics/dashboard` | Dashboard stats |
| GET | `/api/v1/analytics/skills` | Skill breakdown |
| POST | `/api/v1/ai/generate-questions` | AI question generation |
| POST | `/api/v1/ai/transcribe` | Whisper transcription |
| GET | `/api/v1/admin/stats` | Platform stats (admin) |

Full interactive docs: **http://localhost:8000/docs**

---

## 🎨 Tech Stack

**Backend**: FastAPI · SQLAlchemy · Alembic · PostgreSQL · Redis · JWT · Bcrypt · OpenAI / Gemini

**Frontend**: React 18 · TypeScript · Tailwind CSS · Framer Motion · React Query · Zustand · Recharts · React Hook Form · Zod

**AI**: OpenAI GPT-4o-mini · Whisper STT · Google Gemini · Extensible provider pattern

**DevOps**: Docker · Docker Compose · Nginx · GitHub Actions (add your CI)

---

## 🗺️ Roadmap

- [ ] WebSocket real-time voice interview
- [ ] Monaco code editor for coding interviews
- [ ] RAG-powered company-specific prep (FAISS + embeddings)
- [ ] Weekly email reports (Celery + SMTP)
- [ ] Stripe subscription billing
- [ ] Mobile app (React Native)

---

## 📄 License

MIT © 2024 AI Interview Coach
