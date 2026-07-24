# Deployment Guide

This document walks through deploying AI Interview Coach to production using:
- **Frontend**: Vercel
- **Backend API**: Render (or Railway)
- **Database**: Render PostgreSQL (or Railway Postgres)
- **Redis + Celery**: Render Redis + Worker services

---

## 1. Prerequisites

```bash
# Tools needed
node >= 20
python >= 3.11
docker
git
vercel CLI      — npm install -g vercel
render CLI      — https://render.com/docs/cli  (optional)
```

---

## 2. GitHub Repository Setup

### 2.1 Create the repository
```bash
cd ai-interview-coach
git init
git add .
git commit -m "chore: initial production-ready commit"
git remote add origin https://github.com/YOUR_ORG/ai-interview-coach.git
git push -u origin main
```

### 2.2 Branch strategy
| Branch | Purpose |
|---|---|
| `main` | Production — triggers deploy on push |
| `develop` | Staging — CI runs, no deploy |
| `feature/*` | Feature branches — CI on PR |

### 2.3 Required GitHub Secrets
Navigate to **Settings → Secrets and variables → Actions** and add:

| Secret | How to get it |
|---|---|
| `GHCR_TOKEN` | GitHub → Settings → Developer settings → Personal access tokens → write:packages |
| `RENDER_SERVICE_ID` | Render dashboard → Your service → ID in URL |
| `RENDER_API_KEY` | Render → Account Settings → API Keys |
| `RENDER_WORKER_SERVICE_ID` | Render → Celery worker service ID |
| `VERCEL_TOKEN` | Vercel → Settings → Tokens |
| `VERCEL_ORG_ID` | From `.vercel/project.json` after `vercel link` |
| `VERCEL_PROJECT_ID` | From `.vercel/project.json` after `vercel link` |
| `VITE_API_BASE_URL` | Your backend URL e.g. `https://ai-interview-coach-api.onrender.com/api/v1` |

---

## 3. Frontend Deployment (Vercel)

### 3.1 Link the project
```bash
cd ai-interview-coach
vercel link        # follow prompts, select/create project
# Creates .vercel/project.json — add ORG_ID and PROJECT_ID to GitHub Secrets
```

### 3.2 Set environment variable in Vercel
```bash
vercel env add VITE_API_BASE_URL production
# → enter: https://ai-interview-coach-api.onrender.com/api/v1
```

### 3.3 Deploy manually (first time)
```bash
cd frontend
npm ci && npm run build
vercel --prod
```

### 3.4 Automatic deploys
After GitHub Secrets are set, every push to `main` auto-deploys via the
[`frontend.yml`](.github/workflows/frontend.yml) workflow.
Pull request previews are also created automatically.

### 3.5 Custom domain
In Vercel dashboard → Project → Settings → Domains → add your domain.

---

## 4. Backend Deployment (Render)

### Option A — Render Blueprint (recommended)

```bash
# Connect your GitHub repo in Render dashboard, then:
render blueprint apply --confirm
# OR: push render.yaml to your repo and use Render's "Apply Blueprint" button
```

This creates **5 services** automatically:
- Web service (FastAPI API)
- Worker service (Celery worker)
- Beat service (Celery scheduler)
- PostgreSQL database
- Redis

### Option B — Manual Render setup

1. **New Web Service** → Docker → `./backend/Dockerfile`
2. **Environment Variables** (from the table below)
3. **New Worker** → same Docker image → `celery -A app.worker.celery_app.celery worker --loglevel=info`
4. **New Redis** → free plan

### Option C — Railway

```bash
railway login
railway init
railway up     # deploys using railway.toml
# Add env vars in Railway dashboard
railway variables set SECRET_KEY=$(openssl rand -hex 32)
railway variables set OPENAI_API_KEY=sk-...
```

---

## 5. Required Production Environment Variables

### Backend `.env` / Render Dashboard / Railway Variables

| Variable | Required | Notes |
|---|---|---|
| `DATABASE_URL` | ✅ | Set automatically by Render/Railway Postgres plugin |
| `SECRET_KEY` | ✅ | `openssl rand -hex 32` |
| `ENVIRONMENT` | ✅ | `production` |
| `DEBUG` | — | `false` |
| `OPENAI_API_KEY` | ⚡ | Required for AI evaluation + Whisper |
| `GEMINI_API_KEY` | ⚡ | Alternative to OpenAI |
| `DEFAULT_AI_PROVIDER` | — | `openai` \| `gemini` |
| `REDIS_URL` | ✅ | Set automatically by Render/Railway Redis plugin |
| `CELERY_BROKER_URL` | ✅ | Same as `REDIS_URL` |
| `CELERY_RESULT_BACKEND` | ✅ | Same as `REDIS_URL` |
| `SMTP_HOST` | ⚡ | For email reports |
| `SMTP_PORT` | ⚡ | `587` |
| `SMTP_USER` | ⚡ | Gmail / SendGrid |
| `SMTP_PASSWORD` | ⚡ | App password |
| `FRONTEND_URL` | ✅ | Your Vercel URL |
| `ALLOWED_ORIGINS` | ✅ | Your Vercel URL + `http://localhost:3000` |
| `JUDGE0_API_URL` | — | For coding execution |
| `JUDGE0_API_KEY` | — | RapidAPI key |
| `WEB_CONCURRENCY` | — | `2` on free tier, `4` on standard |
| `AUTO_SEED` | — | `true` (seeds questions on first boot) |

### Frontend Vercel Environment Variables

| Variable | Value |
|---|---|
| `VITE_API_BASE_URL` | `https://your-backend.onrender.com/api/v1` |

---

## 6. Database Migration

On first deploy (or after schema changes):
```bash
# Via Render shell / Railway shell / SSH:
alembic upgrade head

# Or run via one-off job in Render dashboard
```

The app also auto-creates tables on startup (`create_tables()` in `main.py`).
For production, prefer Alembic migrations for traceability.

---

## 7. Run Alembic Migration in CI (optional)

Add to your backend GitHub workflow after deploy:
```yaml
- name: Run migrations
  run: |
    curl -X POST "https://api.render.com/v1/services/${{ secrets.RENDER_SERVICE_ID }}/jobs" \
      -H "Authorization: Bearer ${{ secrets.RENDER_API_KEY }}" \
      -d '{"startCommand": "alembic upgrade head"}'
```

---

## 8. Health Checks & Monitoring

| URL | Expected |
|---|---|
| `GET /health` | `{"status":"ok","version":"1.0.0"}` |
| `GET /docs` | Interactive API docs (only when `DEBUG=true`) |

**Uptime monitoring**: Add `/health` to UptimeRobot / Better Uptime / Render health checks.

---

## 9. Scaling

| Resource | Free tier | Production |
|---|---|---|
| Render API | 512 MB RAM, spins down | Standard: 2 GB, always on |
| PostgreSQL | 256 MB | Standard: 4 GB |
| Redis | 256 MB | Starter: 512 MB |
| Workers | 1 Celery worker | Scale with `--concurrency=4` |
| Vercel | 100 GB bandwidth | Pro: unlimited |

For >1000 concurrent users, add:
- Horizontal pod autoscaling (Kubernetes or Railway autoscale)
- Read replicas for PostgreSQL
- CDN caching for static assets (already configured in `nginx.conf`)

---

## 10. Rollback

```bash
# Revert to previous Docker image on GHCR:
# In Render dashboard → Deploys → select previous deploy → Rollback

# Or manually:
git revert HEAD
git push origin main    # triggers fresh deploy
```

---

## 11. Local Production Simulation

```bash
# Simulate production locally with Docker Compose:
cp backend/.env.example backend/.env
# Edit .env — set SECRET_KEY, OPENAI_API_KEY

docker compose up --build

# Services:
#   Frontend:  http://localhost
#   API:       http://localhost:8000
#   API Docs:  http://localhost:8000/docs  (DEBUG=true only)
```
