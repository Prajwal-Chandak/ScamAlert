# Deployment Guide

ScamAlert supports **local development**, **single-host Docker Compose**, and **zero-cost/low-cost cloud hosting** (Render + Vercel + Neon/Supabase Postgres + GitHub Actions APK).

---

## 1. Local Docker Compose Stack (`infra/docker-compose.yml`)

Runs PostgreSQL 16 (`pgvector`), Redis 7, FastAPI backend, and Nginx-served React web application together:
```bash
cd infra
docker compose up --build -d
```
- Web UI: `http://localhost:3000`
- FastAPI Docs: `http://localhost:8000/docs`
- Web Nginx configuration (`web/nginx.conf`) automatically proxies `/api/*` (including long-lived `/api/v1/alerts/stream` SSE connections with `proxy_buffering off`) to `backend:8000`.

---

## 2. Cloud Production Architecture (Render + Vercel)

1. **PostgreSQL + pgvector:** Provision a managed PostgreSQL database (e.g., Supabase or Neon) and enable `CREATE EXTENSION IF NOT EXISTS vector;`.
2. **Backend API (`render.yaml`):** Connect repository on Render using `render.yaml` (`rootDir: backend`, `Dockerfile`). Set environment secrets:
   - `DATABASE_URL` (`postgresql+asyncpg://...`)
   - `SECRET_KEY` and `JWT_SECRET_KEY`
   - `GOOGLE_SAFE_BROWSING_API_KEY`
   - `URLHAUS_AUTH_KEY` (optional, free at `https://auth.abuse.ch/`)
   - `FIREBASE_CREDENTIALS_JSON` (optional, enables live FCM push)
   - `BACKEND_CORS_ORIGINS` (your Vercel URL JSON list)
3. **Web Frontend (`web/vercel.json`):** Deploy `web/` on Vercel (`npm run build`, output `dist`), setting environment variable:
   - `VITE_API_BASE_URL=https://<your-render-service>.onrender.com/api/v1`
4. **GitHub Actions CI (`.github/workflows/`):**
   - `backend-web-ci.yml`: Runs `pytest tests/` + `npm run build` on push/PR.
   - `build-apk.yml`: Compiles signed/debug APKs cleanly on Linux runners.
