# ScamAlert: Local Development & Quickstart Guide

This guide walks you through setting up and running the ScamAlert ecosystem locally.

---

## 1. Quick Architecture & Monorepo Map

```
ScamAlert/
├── backend/          # Python FastAPI async backend & API endpoints
├── ml/               # NLP pipelines, embedding generators, evaluation scripts
├── web/              # React 18 + TypeScript + Vite + Tailwind CSS frontend
├── mobile/           # Flutter + Dart mobile application (Android / iOS)
├── infra/            # Docker Compose & PostgreSQL init scripts with pgvector
├── docs/             # Technical architecture, DB, API, and ML specifications
└── scripts/          # Automation scripts for database seeding & environment setup
```

---

## 2. Step-by-Step Setup

### Step 1: Environment Configuration
Copy the template `.env.example` files into their active locations:
```powershell
# In project root
Copy-Item .env.example .env

# In backend folder
Copy-Item backend\.env.example backend\.env

# In web folder
Copy-Item web\.env.example web\.env
```

Review the values in `backend/.env`. The defaults are configured for local development (`localhost:5432`, database `scamalert_db`, user `postgres`).

---

### Step 2: Database Initialization (PostgreSQL + pgvector)

#### Using Docker (Recommended):
From the project root directory, run:
```powershell
docker compose -f infra/docker-compose.yml up -d db redis
```
This boots:
- PostgreSQL 16 on port `5432` with `pgvector` pre-installed.
- Executes `infra/postgres/init.sql` to initialize the `vector` extension and database schema.
- Boots Redis 7 on port `6379`.

To verify database readiness:
```powershell
docker compose -f infra/docker-compose.yml ps
```

---

### Step 3: Backend Setup (FastAPI & ML)

1. Open PowerShell and navigate to the `backend` folder:
   ```powershell
   cd backend
   ```

2. Create and activate a Python virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Upgrade pip and install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Run database migrations:
   ```powershell
   alembic upgrade head
   ```

5. Start the FastAPI development server with hot-reload:
   ```powershell
   uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
   ```

6. Verify the backend is functioning:
   - Interactive Swagger API Documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - OpenAPI Specification: [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)
   - Healthcheck: [http://127.0.0.1:8000/api/v1/health](http://127.0.0.1:8000/api/v1/health)

---

### Step 4: Web Application Setup (React + Vite)

1. Open a new PowerShell terminal and navigate to the `web` directory:
   ```powershell
   cd web
   ```

2. Install npm dependencies:
   ```powershell
   npm.cmd install
   ```

3. Start the Vite development server:
   ```powershell
   npm.cmd run dev
   ```

4. Open [http://localhost:5173](http://localhost:5173) in your web browser.

---

### Step 5: Mobile Application Setup (Flutter - Stage 6)

1. Ensure the Flutter SDK is installed and configured in your PATH.
2. Navigate to the `mobile` directory:
   ```powershell
   cd mobile
   flutter pub get
   ```
3. Run the mobile application on an Android simulator or connected physical device:
   ```powershell
   flutter run
   ```

---

## 3. Seed Initial Demo / Synthetic Data

For testing campaign correlation graphs and vector similarity without waiting for live submissions:
```powershell
cd backend
python ..\scripts\seed_database.py
```
*(Note: Synthetic demo data is clearly flagged with `metadata: {"is_synthetic": true}` in compliance with engineering rules).*

---

## 4. Running Automated Tests

### Backend Tests:
```powershell
cd backend
pytest -v
```

### Web Frontend Type Check & Tests:
```powershell
cd web
npm.cmd run build
```
