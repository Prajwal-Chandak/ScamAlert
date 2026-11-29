<p align="center">
  <img src="brand/scamalert_logo_dark.svg" alt="ScamAlert Official Brand Identity" width="420" />
</p>

<h3 align="center">Community-Powered Digital Fraud Intelligence and Early Warning System</h3>

<p align="center">
  <em>One report. Shared intelligence. A safer digital community.</em>
</p>

---

## Overview

**ScamAlert** is an end-to-end cybersecurity early warning ecosystem uniting a **React 18 + TypeScript Web Command Portal**, a **Flutter Material 3 Android App**, and a shared **FastAPI + PostgreSQL (`pgvector`) Intelligence Backend**.

Citizens verify suspicious SMS/WhatsApp messages, URLs, phone handles, and screenshots against hybrid Machine Learning + External Threat Intelligence feeds, submit structured fraud reports, and receive real-time verified advisories when coordinated scam campaigns surge.

> **Official Fraud Disclaimer:** ScamAlert is an independent community intelligence system and is **not** a government, banking, or police agency. If you experience financial fraud in India, immediately call the **National Cyber Crime Helpline `1930`** and file a report at **[`cybercrime.gov.in`](https://cybercrime.gov.in/)**.

---

## Core Capabilities

- **Explainable Multi-Factor Threat Checker (`/checker`)**
  - Dual TF-IDF (word + character n-gram) Logistic Regression NLP classifier with Hinglish normalization (`ScamAlert-LogReg-Ensemble-v2.1`).
  - Dense **384-dimensional semantic similarity** (`all-MiniLM-L6-v2`) for paraphrase and campaign clustering.
  - External reputation checks against **Google Safe Browsing v4** and **abuse.ch URLhaus v1** with strict **SSRF network blocking** and honest evidence completeness indicators.
  - Tesseract OCR support for screenshot analysis (`INCONCLUSIVE` fallback when OCR is unavailable on host).
- **Scientifically Separated ML Benchmarking**
  - **Public Benchmark (`ScamAlert-UCI-Binary-v1.0`):** Evaluated strictly on deduplicated **UCI SMS Spam Collection** (`5,574` raw -> `5,105` deduplicated, `766` held-out test split): **98.96% Test Accuracy**, **0.9560 F1**, **0.9942 ROC-AUC**, **0.9782 PR-AUC**, `0.0717 ms/msg`.
  - **Indian Typology Classifier (`ScamAlert-LogReg-Ensemble-v2.1`):** Evaluated on 220 deduplicated Indian scam scenarios across 7 classes (`176` train / `44` test): **93.18% holdout accuracy**, **90.94% 5-fold CV**, `0.9952` weighted OvR ROC-AUC.
- **Coordinated Campaign Knowledge Graph (`/campaigns`)**
  - Shared-indicator & semantic correlation creates `pending_association` links — requiring human moderator verification before joining official **Cytoscape.js** campaign clusters.
- **Stage 7 Early Warning & Real-Time Alerts (`/alerts`)**
  - Automated surge velocity & recurring-IOC detection (`/api/v1/alerts/surges`).
  - Duplicate-suppressed candidate alerts (`pending_verification`) and full lifecycle transitions (`draft` -> `pending_verification` -> `approved` -> `published` -> `updated` -> `expired` -> `withdrawn`).
  - Live **Server-Sent Events (`GET /api/v1/alerts/stream`)** for real-time web updates + **Firebase Cloud Messaging** push notification dispatch matching category, severity, region, and quiet-hours rules.
- **Cross-Platform Brand Redesign (`brand/`)**
  - Cohesive Midnight Navy (`#0B1220`), Intelligence Teal (`#14B8A6`), and Electric Blue (`#2563EB`) shield-hub visual identity across desktop web, PWA icons, and Android adaptive icons.

---

## Repository Layout

```text
ScamAlert/
├── backend/                 # FastAPI async API, 16-table SQLAlchemy ORM, ML, Stage 7 & pytest suite
├── web/                     # React 18, TypeScript, Tailwind CSS, Cytoscape & Recharts portal
├── mobile/                  # Flutter Material 3 Android app with Share Intent & host config
├── brand/                   # Master PNGs, transparent symbols, SVG lockups & design concepts
├── ml/datasets/             # UCI SMS Spam Collection (cleanly separated public benchmark)
├── infra/                   # Docker Compose stack (PostgreSQL + pgvector, Redis, Backend, Nginx Web)
├── docs/                    # Architecture, ML Evaluation, Security, Firebase, Deployment & Demo guides
└── .github/workflows/       # Cloud CI tests + Android Release/Debug APK builder
```

---

## Quick Start

### Option A: Local Backend + Web Development
1. **Backend (FastAPI + Python 3.11+):**
   ```powershell
   cd backend
   copy .env.example .env
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```
2. **Web App (React + Vite):**
   ```powershell
   cd web
   npm install
   npm run dev
   ```
   Open `http://localhost:5173`. API interactive docs are at `http://localhost:8000/docs`.

### Option B: Full Container Stack (Docker Compose)
```bash
cd infra
docker compose up --build -d
```
Web runs on `http://localhost:3000` (with `/api/*` + SSE proxy to `backend:8000`).

### Option C: Android APK (GitHub Actions Cloud Build)
No local Android Studio or Flutter installation required:
1. Optionally set GitHub repository secret `API_BASE_URL` to your deployed backend URL.
2. Push changes or trigger **Actions -> Build ScamAlert Android APK**.
3. Download **`ScamAlert-Release-APK`** from workflow artifacts (in-app **Profile -> Backend API Host Config** also allows live endpoint changes on-device).

---

## Documentation Index

- [`BRAND_GUIDELINES.md`](BRAND_GUIDELINES.md)
- [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md)
- [`docs/architecture/DATABASE_SCHEMA.md`](docs/architecture/DATABASE_SCHEMA.md)
- [`docs/architecture/API_DOCUMENTATION.md`](docs/architecture/API_DOCUMENTATION.md)
- [`docs/ml/ML_METHODOLOGY.md`](docs/ml/ML_METHODOLOGY.md)
- [`docs/ml/MODEL_EVALUATION.md`](docs/ml/MODEL_EVALUATION.md)
- [`docs/ml/DATASET_REFERENCES.md`](docs/ml/DATASET_REFERENCES.md)
- [`docs/security/THREAT_INTELLIGENCE.md`](docs/security/THREAT_INTELLIGENCE.md)
- [`docs/security/SECURITY_AND_PRIVACY.md`](docs/security/SECURITY_AND_PRIVACY.md)
- [`docs/setup/FIREBASE_SETUP.md`](docs/setup/FIREBASE_SETUP.md)
- [`docs/setup/DEPLOYMENT_GUIDE.md`](docs/setup/DEPLOYMENT_GUIDE.md)
- [`docs/setup/APK_BUILD_GUIDE.md`](docs/setup/APK_BUILD_GUIDE.md)
- [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md)
- [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)
- [`docs/COMPETITION_DEMO_GUIDE.md`](docs/COMPETITION_DEMO_GUIDE.md)
- [`FINAL_PROJECT_REPORT.md`](FINAL_PROJECT_REPORT.md)
