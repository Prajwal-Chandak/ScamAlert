# ScamAlert: Comprehensive 8-Stage Development Roadmap

**System Name:** ScamAlert – Community-Powered Digital Fraud Intelligence & Early Warning System  
**Version:** 1.0.0 (Stage 0 Baseline)  
**Methodology:** Incremental, Production-Grade Engineering with Strict Quality Verification  

---

## 1. Roadmap Overview & Phasing

```mermaid
flowchart LR
    S0["Stage 0\nArchitecture & Foundation"] --> S1["Stage 1\nBackend Core & JWT RBAC"]
    S1 --> S2["Stage 2\nNLP, Embeddings & pgvector"]
    S2 --> S3["Stage 3\nThreat Intel & Scoring Engine"]
    S3 --> S4["Stage 4\nReporting, Campaigns & Graph"]
    S4 --> S5["Stage 5\nReact Web Application"]
    S5 --> S6["Stage 6\nFlutter Mobile Application"]
    S6 --> S7["Stage 7\nEarly Warning & FCM Alerts"]
    S7 --> S8["Stage 8\nHardening, Testing & Deploy"]
```

---

## 2. Detailed Stage Breakdown

### Stage 0: System Architecture & Technical Foundation *(Current Stage)*
- **Objective:** Establish the comprehensive architectural blueprint, relational/vector database schemas, API specifications, ML pipeline architecture, environment configuration templates, and directory skeleton.
- **Key Deliverables:**
  - Complete monorepo directory layout (`backend`, `ml`, `web`, `mobile`, `infra`, `docs`, `scripts`).
  - Architecture documents (`technical_architecture.md`, `database_design.md`, `api_specification.md`, `ml_architecture.md`).
  - Environment variable templates (`.env.example`, `backend/.env.example`, `web/.env.example`).
  - Containerized infrastructure files (`docker-compose.yml`, `infra/postgres/init.sql`).
  - Initial configuration scaffolding (`backend/app/core/config.py`, `backend/requirements.txt`).
- **Acceptance Criteria:**
  - All specifications fully documented without placeholder text or vague hand-waving.
  - Directory structure initialized and verified.
  - Clean separation of concerns between web, mobile, ML, and backend layers.

---

### Stage 1: Backend Core, Database Schema, Alembic Migrations & Secure JWT RBAC
- **Objective:** Build the foundational backend engine in Python FastAPI, establish PostgreSQL connectivity with pgvector, run Alembic migrations, and implement secure JWT authentication with Role-Based Access Control (RBAC).
- **Key Deliverables:**
  - FastAPI application factory with CORS middleware, rate limiting (`slowapi`), and centralized RFC 7807 exception handling.
  - SQLAlchemy 2.0 async database session lifecycle with connection pooling.
  - Full relational ORM models: `User`, `RefreshToken`, `ScamReport`, `ScamIndicator`, `ScamEmbedding`, `ScamCampaign`, `CampaignAssociation`, `CommunityVerification`, `ModeratorAction`, `CommunityAlert`, `AlertSubscription`, `AuditLog`.
  - Alembic async migration environment with initial migration creating all tables, indexes, and pgvector extension.
  - Auth module (`/api/v1/auth`): Registration, login, token refresh with rotation, logout, password hashing (Argon2id/Bcrypt).
  - RBAC dependency injection guards enforcing `user`, `moderator`, and `admin` permissions.
- **Acceptance Criteria:**
  - Automated tests passing for auth endpoints, token issuance, and unauthorized access rejections.
  - Database migrations execute cleanly up and down.

---

### Stage 2: ML Engine, NLP Pipeline, pgvector Semantic Matching & Indicator Extraction
- **Objective:** Implement text cleaning, regex indicator extraction, Sentence Transformers embeddings (`all-MiniLM-L6-v2`), and semantic similarity search via pgvector.
- **Key Deliverables:**
  - NLP text normalization module handling Hinglish transliteration, character obfuscations, and leetspeak.
  - Extraction module isolating UPI VPAs, Indian mobile numbers, phishing URLs, APK direct download links, and Telegram handles.
  - Embedding pipeline loading `all-MiniLM-L6-v2` with batch inference and vector serialization.
  - Vector similarity search repository querying `scam_embeddings` with Cosine distance operators (`<=>`) over HNSW index.
  - Scam category classifier identifying the 8 primary fraud typologies.
  - Psychological trigger analyzer scoring urgency, fear, authority impersonation, and greed lure factors.
- **Acceptance Criteria:**
  - Extraction accuracy $> 95\%$ on benchmark scam SMS/WhatsApp lure texts.
  - Vector similarity returns semantically identical scam variants regardless of word substitutions in $< 30$ms.

---

### Stage 3: External Threat Intelligence Integrations & Explainable Multi-Factor Scoring Engine
- **Objective:** Integrate external threat APIs (VirusTotal, Google Safe Browsing, WHOIS) with Redis caching, and synthesize all signals into an explainable 0–100 composite risk score.
- **Key Deliverables:**
  - Asynchronous clients for VirusTotal API v3 and Google Safe Browsing v4 with timeout circuit breakers.
  - WHOIS / RDAP domain age and registrar extraction client.
  - Redis caching layer preventing duplicate queries and adhering to API rate limits.
  - Explainable Multi-Factor Risk Scoring Engine weighting ML predictions, external threat intelligence, known indicator history, semantic similarity, and psychological urgency.
  - Factor attribution generator providing human-readable explanations and protective recommendations for end users.
  - Multi-input Scam Checker API (`POST /api/v1/checker/analyze`).
- **Acceptance Criteria:**
  - Resilient execution: graceful fallback to heuristic/ML scoring when external APIs are unreachable or throttled.
  - Complete explainability payload returned for every analyzed input.

---

### Stage 4: Incident Reporting Workflow, Community Verification & Campaign Correlation Graph Engine
- **Objective:** Implement citizen incident reporting with automated indicator harvesting, crowdsourced community validation, and the graph-based campaign clustering engine.
- **Key Deliverables:**
  - Report ingestion API (`POST /api/v1/reports/submit`) with automatic PII masking, entity extraction, embedding computation, and persistence in atomic transactions.
  - Community voting API (`POST /api/v1/reports/{id}/vote`) updating report verification status and user reputation.
  - Campaign correlation engine clustering reports based on shared indicators (bipartite graph) and high semantic similarity.
  - Cytoscape.js graph serializer formatting nodes and edges for campaign visualization.
  - Moderator review and escalation queue (`/api/v1/moderation`).
- **Acceptance Criteria:**
  - Reports sharing the same UPI or phone number automatically link into unified campaigns.
  - Graph serialization renders valid connected network structures.

---

### Stage 5: Web Application Frontend (React, TypeScript, Vite, Tailwind CSS)
- **Objective:** Develop a modern, responsive web application with exceptional UI/UX, incorporating interactive scam checking, report submission, threat intelligence explorer, and Cytoscape campaign graph visualization.
- **Key Deliverables:**
  - Modern UI design system with Tailwind CSS, custom color palette (cyber defense theme), and Lucide React icons.
  - Public Landing Page with live threat ticker and platform statistics.
  - Interactive Scam Checker Page with multi-input analysis, animated risk gauge, and factor breakdown accordions.
  - Incident Report Wizard with multi-step validation, evidence attachment, and preview.
  - Threat Intelligence & Feed Page with filtering by category, risk level, and date.
  - Campaign Explorer Page featuring interactive Cytoscape.js network graph canvas with zoom, pan, and node inspection.
  - User Dashboard (My Reports, Verification Karma), Moderator Dashboard, and Admin Portal.
  - Recharts integration displaying category distributions, monthly loss trends, and fraud velocity.
- **Acceptance Criteria:**
  - Zero TypeScript compile errors (`tsc --noEmit`).
  - Seamless communication with FastAPI backend with complete loading, empty, and error state handling.

---

### Stage 6: Cross-Platform Mobile Application (Flutter & Dart)
- **Objective:** Develop a native-feel mobile application for Android and iOS using Flutter and Dart, connecting to the unified backend.
- **Key Deliverables:**
  - Clean architecture layout (`core`, `data`, `presentation` with BLoC or Riverpod state management).
  - Shared authentication and secure token storage (`flutter_secure_storage`).
  - Mobile Scam Checker with quick-paste SMS/WhatsApp text scanner and risk score visualization.
  - Report Incident Screen with camera/gallery screenshot picker.
  - Community Alerts Feed with urgent push warning badges.
  - User Profile, reputation score, and personalized notification settings.
- **Acceptance Criteria:**
  - Compiles and runs cleanly on Android simulator/device.
  - Shares exact same user accounts and backend endpoints with web app.

---

### Stage 7: Early Warning System, FCM Alerts & Real-Time Threat Feed
- **Objective:** Build the targeted push notification broadcasting system alerting citizens to active local or category-specific fraud waves.
- **Key Deliverables:**
  - Firebase Cloud Messaging (FCM) integration on backend using `firebase-admin` SDK.
  - Flutter FCM client handling background, foreground, and terminated state push notifications.
  - Web Push notification support via Firebase Web SDK.
  - Geolocation and category subscription management (`/api/v1/alerts/subscribe`).
  - Automated threshold-triggered alert dispatcher notifying subscribers when a campaign exceeds velocity or loss triggers.
- **Acceptance Criteria:**
  - Push notifications successfully received on mobile devices within 5 seconds of campaign trigger.

---

### Stage 8: Production Hardening, Testing, Security Auditing & Deployment Guide
- **Objective:** Comprehensive end-to-end testing, performance profiling, security vulnerability auditing, documentation, and production containerization.
- **Key Deliverables:**
  - Backend automated test suite with Pytest (Unit tests for scoring, integration tests for API endpoints, mock external services).
  - Frontend component tests with Vitest / React Testing Library.
  - Flutter integration and widget test suite.
  - Security audit: OWASP Top 10 checklist, CORS lockdown, rate limiting stress test, SQL injection / vector search validation.
  - Multi-stage Dockerfiles and production Docker Compose deployment scripts.
  - Comprehensive operations and administrator manual.
- **Acceptance Criteria:**
  - Test coverage $> 80\%$ on core business logic.
  - All CI/CD pipelines passing.
  - Ready for national-scale production deployment.
