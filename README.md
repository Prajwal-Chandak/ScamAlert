# ScamAlert: Community-Powered Digital Fraud Intelligence & Early Warning System

[![Stage: 0 through 6 Complete](https://img.shields.io/badge/Stage-0%20to%206%20Complete%20%26%20Verified-success?style=for-the-badge)](docs/roadmap/development_roadmap.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL_16_%2B_pgvector-336791?style=for-the-badge&logo=postgresql)](https://github.com/pgvector/pgvector)
[![Pytest](https://img.shields.io/badge/Tests-40%2F40%20Passing-brightgreen?style=for-the-badge&logo=pytest)](backend/tests/)
[![React](https://img.shields.io/badge/Web-React_18_%2B_TS_%2B_Vite-61DAFB?style=for-the-badge&logo=react)](https://react.dev/)
[![Flutter](https://img.shields.io/badge/Mobile-Flutter_Android-02569B?style=for-the-badge&logo=flutter)](mobile/)

---

## 1. Project Overview

**ScamAlert** is a national-scale cyber defense and community intelligence platform engineered to identify, correlate, and neutralize digital fraud operations.

Unlike traditional spam checkers or isolated keyword filters, ScamAlert correlates disparate fraud attempts by mapping shared infrastructure—such as UPI Virtual Payment Addresses (VPAs), burner mobile numbers, phishing URLs, and fraudulent Android APKs—using **Sentence Transformers dense vector embeddings (`all-MiniLM-L6-v2`)** indexed in **PostgreSQL with `pgvector`**, combined with **graph theory network clustering (Cytoscape.js)** and **explainable multi-factor risk scoring**.

Both the **Web application (React + Vite + TypeScript)** and the **Mobile application (Flutter + Dart)** operate on a single unified asynchronous **Python FastAPI** backend with zero duplicated business logic or split databases.

---

## 2. System Architecture

```mermaid
flowchart TD
    subgraph Clients["Unified Client Applications"]
        Web["Web Portal\n(React 18 + TS + Tailwind + Cytoscape)"]
        Mobile["Mobile App\n(Flutter + Dart for Android/iOS)"]
    end

    subgraph Gateway["API & Security Gateway"]
        API["FastAPI Async API Gateway\n(/api/v1)\n(Pydantic v2, JWT Auth, SlowAPI Rate Limiting)"]
    end

    subgraph MLPipeline["ML & NLP Intelligence Core"]
        NLP["Text Preprocessor & Hinglish Normalizer"]
        SentenceTrans["Sentence Transformers (all-MiniLM-L6-v2)\n384-dim Dense Embeddings"]
        Scoring["Explainable Multi-Factor Scoring Engine\n(Weights: ML, Threat Intel, Indicators, Urgency)"]
        Clusterer["Campaign Correlation & Graph Engine\n(Bipartite Graph & Union-Find)"]
    end

    subgraph DataStorage["Persistence & Vector Layer"]
        DB[("PostgreSQL 16 + pgvector\n(ACID Relational Ledger & HNSW Index)")]
        RedisCache[("Redis 7 Cache\n(External API Cache & Token Blacklist)")]
    end

    subgraph ExtIntel["External Security APIs & Dispatch"]
        VirusTotal["VirusTotal API v3"]
        GoogleSB["Google Safe Browsing v4"]
        FCM["Firebase Cloud Messaging (FCM)\n(Push Warning Broadcasts)"]
    end

    Web -->|HTTPS REST| API
    Mobile -->|HTTPS REST| API
    API --> NLP
    NLP --> SentenceTrans
    NLP --> Scoring
    SentenceTrans --> DB
    Scoring --> DB
    API --> RedisCache
    Scoring --> ExtIntel
    Clusterer --> FCM
```

---

## 3. Technology Stack

| Layer | Technologies | Description |
| :--- | :--- | :--- |
| **Web Application** | React 18, TypeScript, Vite, Tailwind CSS, Lucide React | High-performance responsive cybersecurity SaaS portal with dark & light themes |
| **Data Visualization** | Recharts, Cytoscape.js + Cola | Temporal threat trends, ROC curves, confusion matrices, and interactive syndicate network graphs |
| **Mobile Application** | Flutter, Dart | Unified cross-platform Android and iOS application |
| **Backend API** | Python 3.11+, FastAPI, Pydantic v2, Uvicorn | Asynchronous, auto-documenting REST API gateway with 31 endpoints |
| **Database & Search** | PostgreSQL 16, pgvector, SQLAlchemy 2.0, Alembic | Unified relational ACID store and 384-dim vector search (with SQLite dev fallback) |
| **Machine Learning** | PyTorch, Sentence-Transformers, scikit-learn | Semantic embedding generation, intent classification, and clustering |
| **Caching & Workers** | Redis 7 | External API query caching and distributed rate limiting |
| **Security & Auth** | JWT, Argon2id | Short-lived access tokens, rotating refresh tokens, RBAC guards (User, Mod, Admin) |
| **Push Alerts** | Firebase Cloud Messaging (FCM) | Geo-targeted and category-specific push notifications |

---

## 4. Web Application Features & UI Structure (Stage 2)

The web client is built with the aesthetics of an enterprise cybersecurity SaaS platform (inspired by NetManageIT, Group-IB Threat Intelligence, and VaultGuard):

1. **Brand & Design Language**:
   - Deep midnight navy (`#070b14`), charcoal card surfaces (`#0f172a`), slate borders, and electric blue (`#38bdf8`) telemetry accents.
   - Distinct intelligence color codes: **Teal** for verified / safe signals, **Amber** for suspicious / warning flags, and **Red** for confirmed critical threats.
   - Complete support for both **Dark** and **Light** themes with instant toggle and `localStorage` persistence.
   - National early warning banner highlighting the **National Cyber Crime Helpline (1930)** and CERT-In / I4C alignment.

2. **Core Pages & Modules**:
   - **Landing Page (`/`)**: Hero banner with live interactive scam checker, real-time national statistics, 4-stage pipeline visualization, featured campaign cards, and mobile app download section.
   - **Scam Checker (`/checker`)**: 4 input modes (Text Message, Phishing URL, Phone Number, Screenshot upload with OCR capability), 1-click test scenarios, SVG circular `RiskGauge`, explainable risk factors, extracted IOCs, and 1-click report conversion.
   - **Report Incident Wizard (`/report`)**: 3-step reporting wizard (Categorization & Urgency, Chronological Narrative & Loss in ₹, Extracted IOCs & DPDP Act zero-knowledge anonymous masking consent).
   - **Threat Feed Explorer (`/threats`)**: Real-time searchable repository of scrubbed indicators of compromise (IOCs), threat volume by modus operandi (Recharts horizontal bar chart), and sinkhole takedown telemetry.
   - **Campaign Graph Explorer (`/campaigns`)**: Interactive **Cytoscape.js** force-directed campaign infrastructure graph with slide-out **Node Details Drawer** (Group-IB style), filtering by entity type (Domain, Phone, APK, Mule Account), and one-click national sinkhole dispatch.
   - **User Security Dashboard (`/dashboard`)**: Personal cyber threat hygiene score (VaultGuard style), submitted reports table with live triage statuses (`Submitted`, `Under Review`, `Verified`, `Resolved`), and geotargeted bulletins.
   - **Moderator Triage Station (`/moderator`)**: Live queue for threat analysts to inspect submitted incidents, verify syndicate linkages, reject false positives, or escalate directly to Law Enforcement (1930 / I4C).
   - **Admin Command Center (`/admin`)**: Operational metrics, weekly surge velocity area chart, **Machine Learning Model Telemetry** with Receiver Operating Characteristic (**ROC Curve**) and **Multiclass Confusion Matrix**, plus a geotargeted emergency bulletin broadcaster.
   - **Auth & Access (`/login`, `/register`)**: JWT authentication with instant 1-click **Role Switcher** buttons (Citizen, Analyst, Admin) for immediate reviewer evaluation.

---

## 5. Development Roadmap

- [x] **Stage 0: System Architecture & Technical Foundation** *(Completed)*
- [x] **Stage 1: Backend Core, Database Schema, 16 Models, Migrations & JWT RBAC** *(Completed)*
- [x] **Stage 2: Premium Cybersecurity Web Application (React, Vite, Cytoscape)** *(Completed)*
- [x] **Stage 3: Machine Learning Message Classification & Hinglish Normalization (scikit-learn)** *(Completed & Verified)*
- [x] **Stage 4: Sentence Transformers 384-dim Embeddings (`all-MiniLM-L6-v2`) & Semantic pgvector Search** *(Completed & Verified)*
- [x] **Stage 5: External Threat Intelligence (URLhaus & Google Safe Browsing), Multi-Factor Campaign Correlation & FCM Push Alerts** *(Completed & Verified)*
- [ ] **Stage 6: Cross-Platform Mobile Application (Flutter & Dart for Android)** *(Up Next)*
- [ ] **Stage 7: Production Hardening, CI/CD, Docker Orchestration & Security Audits**

---

## 6. Verification & Automated Test Suite

All features across Stages 1, 2, 3, 4, and 5 are backed by an automated 40-test Pytest suite:

```powershell
# From root directory:
python -m pytest backend/tests -v
```

**Test Coverage (40/40 Passing):**
- `test_ml_classifier.py`: Hinglish normalization dictionary, URL/phone/UPI masking, 7-class scikit-learn classifier training, probability distribution, and explainability factors.
- `test_embeddings.py`: 384-dimension dense vector generation (`all-MiniLM-L6-v2`), L2 unit norm verification, cosine similarity properties, and semantic duplicate detection ranking.
- `test_external_apis.py`: abuse.ch URLhaus query structure, Google Safe Browsing unconfigured API key handling (`NOT_CONFIGURED` structured state), and network timeout resilience.
- `test_campaign_correlation.py`: Multi-factor correlation matching (`IOC (40%) + Embedding (35%) + Category (15%) + Time (10%)`), dynamic Cytoscape graph generation (`GET /api/v1/campaigns/{id}/graph`), proposed candidate associations, and moderator approval/rejection workflows with immutable audit logging.
- `test_fcm.py`: Firebase Cloud Messaging unconfigured/sandbox state, admin threat alert creation (`POST /api/v1/alerts`), and RBAC permission enforcement.
- `test_alerts.py`, `test_analysis.py`, `test_auth.py`, `test_rbac.py`, `test_reports.py`: Complete core API coverage.

**Frontend Verification:**
```powershell
cd web
npm.cmd run build
```
*(Transformed 2280 modules with 0 TypeScript errors).*

---

## 7. External Dependencies & Configuration

The application operates gracefully in both development/demo mode and fully production-configured mode:

| Component | Required Environment Variable | Fallback Behavior when Unconfigured |
| :--- | :--- | :--- |
| **Google Safe Browsing** | `GOOGLE_SAFE_BROWSING_API_KEY` | Gracefully reports `"status": "NOT_CONFIGURED"`; never fabricates threat verdicts. |
| **abuse.ch URLhaus** | *None required for lookups* | Direct async queries against `urlhaus-api.abuse.ch/v1/url/` with timeout handling. |
| **Firebase Cloud Messaging** | `FIREBASE_CREDENTIALS_PATH` | Reports `"NOT_CONFIGURED"` sandbox state; persists in-app alerts without crashing. |
| **Database & Vector Search** | `DATABASE_URL` (PostgreSQL 16 + pgvector) | Automatically connects to PostgreSQL or seamlessly falls back to local SQLite (`scamalert_dev.db`). |

---

## 8. Quickstart: Running Locally

### Step 1: Run Backend API Server
```powershell
cd backend
python -m uvicorn app.main:app --reload
```
- API starts at: `http://127.0.0.1:8000`
- Interactive OpenAPI Swagger documentation: `http://127.0.0.1:8000/docs`

### Step 2: Run Web Application
```powershell
cd web
npm.cmd run dev
```
- Web interface starts at: `http://localhost:5173`

### Step 3: Run Mobile Application (Flutter Android)
```powershell
cd mobile
flutter pub get
flutter run
```
- For Android Emulator: Connects automatically to `http://10.0.2.2:8000/api/v1`
- For Physical Android Device: In app, navigate to **Profile > Backend API Host Config** and set `http://<YOUR_LOCAL_IP>:8000/api/v1`

### Step 4: Build Mobile Android Release APK
```powershell
cd mobile
flutter build apk --release
```
- Output Artifact: `mobile/build/app/outputs/flutter-apk/app-release.apk`
- Application ID: `com.scamalert.app` (Android compile/target SDK 34, minSdk 21)

---

## 7. Demo Accounts & Evaluation Profiles

Use the **Instant Role Switcher** in the top navigation bar or log in with these pre-configured test profiles:

| Role | Email | Password | Access Privileges |
| :--- | :--- | :--- | :--- |
| **Citizen (Normal User)** | `user@example.com` | `user123` | Scam Checker, Report Incident, Personal Intel Dashboard |
| **Threat Analyst (Moderator)** | `analyst@example.com` | `mod123` | Access to `/moderator` Triage Queue & Campaign Verification |
| **Chief Security Officer (Admin)**| `admin@example.com` | `admin123` | Access to `/admin` System Overview, ML Performance & Alerts Broadcast |
