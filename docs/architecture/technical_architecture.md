# ScamAlert: Technical Architecture & System Design Document

**System Name:** ScamAlert – Community-Powered Digital Fraud Intelligence & Early Warning System  
**Version:** 1.0.0 (Stage 0 Baseline)  
**Author / Architect:** ScamAlert Engineering Core  
**Classification:** Open National Cyber Defense & Community Intelligence  

---

## 1. Executive Summary & Vision

Digital fraud has exploded into an organized, industrial-scale threat targeting millions of citizens across demographic groups. Conventional defense mechanisms (basic SMS spam filters, single-URL blacklists, isolated corporate fraud databases) suffer from severe limitations:
1. **Siloed Intelligence:** Scammers reuse identical infrastructure (UPI Virtual Payment Addresses, phishing domains, burner SIM numbers, WhatsApp business numbers, and mule bank accounts) across thousands of targets before legacy databases flag them.
2. **Delayed Propagation:** Victims report to local police stations or bank hotlines hours or days after the incident; no rapid community broadcast mechanism warns citizens in the same geographic radius or demographic bucket.
3. **Black-Box Predictions:** Legacy anti-spam tools provide opaque binary flags ("Spam" or "Ham") without actionable explanations, leaving vulnerable users unable to recognize social engineering tactics (fake KYC expirations, lottery scams, arrest threats from fake police/CBI, job review tasks).
4. **Lack of Campaign Correlation:** Scammers constantly morph scam message wording (polymorphic phishing). Without vector embeddings and graph-based indicator clustering, individual reports appear as disconnected incidents rather than synchronized campaigns.

**ScamAlert** solves these challenges by combining:
- **Community-driven incident reporting** with crowdsourced reputation and verification.
- **Deep NLP & Sentence Transformers** for semantic similarity search over dense vector embeddings (`pgvector`).
- **Explainable Multi-Factor Risk Scoring** that unpacks psychological triggers, technical indicators, and real-time threat intelligence.
- **Graph-based Campaign Correlation Engine** linking disparate reports by shared infrastructure (UPI VPAs, URLs, phone numbers, mule accounts) and semantic equivalence.
- **Early Warning System (EWS)** broadcasting geo-targeted and category-specific push notifications via Firebase Cloud Messaging (FCM).
- **Dual-platform unified access** through a modern Web application (React + TypeScript + Vite + Cytoscape.js + Recharts) and an Android/Cross-platform Mobile application (Flutter + Dart), backed by an asynchronous Python FastAPI backend.

---

## 2. High-Level System Architecture

```mermaid
flowchart TD
    subgraph Clients["Client Applications"]
        Web["Web Application\n(React 18 + TS + Vite + Tailwind)"]
        Mobile["Mobile Application\n(Flutter + Dart for Android/iOS)"]
        ModDash["Moderator & Admin Portal\n(Web Application RBAC)"]
    end

    subgraph Gateway["API & Security Layer"]
        Nginx["Reverse Proxy / TLS Termination"]
        FastAPI["FastAPI Gateway & Router\n(/api/v1)\n(Async, Pydantic v2, JWT Auth, Rate Limiter)"]
    end

    subgraph ApplicationServices["Core Backend Micro-Services / Domain Modules"]
        AuthSvc["Auth & RBAC Service\n(JWT, Refresh Tokens, Scopes)"]
        CheckerSvc["Scam Checker Service\n(Quick Multi-Input Inspection)"]
        ReportSvc["Report Ingestion & Triage\n(PII Masking, Normalization)"]
        ScoringEng["Explainable Scoring Engine\n(Multi-Factor Composite Score)"]
        ThreatIntel["External Threat Intel Aggregator\n(VT, SafeBrowsing, WHOIS, IPQS)"]
        CampaignEng["Campaign Correlation Engine\n(Graph Clustering & Union-Find)"]
        AlertDispatcher["Early Warning Dispatcher\n(FCM Geo/Category Broadcast)"]
        AnalyticsSvc["Threat Intelligence & Analytics\n(Aggregation & Reporting)"]
    end

    subgraph MLEngine["ML & NLP Intelligence Pipeline"]
        Preprocessor["Text Preprocessor & Normalizer\n(Regex, Hinglish, URL extraction)"]
        SentenceTrans["Sentence Transformers\n(all-MiniLM-L6-v2 Embeddings)"]
        IntentClassifier["Scam Category & Intent Classifier\n(Phishing, UPI, Job, Ponzi, etc.)"]
        UrgencyDetector["Psychological Trigger & Urgency Scorer\n(Fear, Authority, Pressure)"]
        GraphClusterer["Network Graph Builder\n(Indicator Co-occurrence & Cytoscape)"]
    end

    subgraph Persistence["Data & State Persistence"]
        Postgres[("PostgreSQL 16 Relational Engine\n(ACID, Transactions, Relations)")]
        PgVector[("pgvector Extension\n(HNSW Index, 384-dim Cosine Similarity)")]
        RedisCache[("Redis 7 Cache & Task Queue\n(Rate Limiting, Lookup Cache, Tasks)")]
    end

    subgraph ExternalServices["External APIs & Services"]
        VirusTotal["VirusTotal API v3"]
        GoogleSB["Google Safe Browsing API v4"]
        WhoisAPI["RDAP / WHOIS Lookup"]
        FCM["Firebase Cloud Messaging (FCM)"]
    end

    %% Client Interactions
    Web -->|HTTPS / REST| Nginx
    Mobile -->|HTTPS / REST| Nginx
    ModDash -->|HTTPS / REST| Nginx
    Nginx --> FastAPI

    %% Gateway to Services
    FastAPI --> AuthSvc
    FastAPI --> CheckerSvc
    FastAPI --> ReportSvc
    FastAPI --> CampaignEng
    FastAPI --> AlertDispatcher
    FastAPI --> AnalyticsSvc

    %% Service to ML
    CheckerSvc --> Preprocessor
    ReportSvc --> Preprocessor
    Preprocessor --> SentenceTrans
    Preprocessor --> IntentClassifier
    Preprocessor --> UrgencyDetector
    SentenceTrans --> ScoringEng
    IntentClassifier --> ScoringEng
    UrgencyDetector --> ScoringEng

    %% External Lookups
    CheckerSvc --> ThreatIntel
    ReportSvc --> ThreatIntel
    ThreatIntel --> VirusTotal
    ThreatIntel --> GoogleSB
    ThreatIntel --> WhoisAPI

    %% Persistence
    AuthSvc --> Postgres
    ReportSvc --> Postgres
    SentenceTrans --> PgVector
    CampaignEng --> Postgres
    CampaignEng --> PgVector
    AnalyticsSvc --> Postgres
    FastAPI --> RedisCache
    ThreatIntel --> RedisCache

    %% Notifications
    AlertDispatcher --> FCM
    FCM -->|Push Notification| Mobile
```

---

## 3. Technology Stack Selection & Technical Justifications

| Tier | Technology | Selected Version | Engineering Rationale |
| :--- | :--- | :--- | :--- |
| **Backend API** | Python / FastAPI | Python 3.11+, FastAPI 0.115+ | High-throughput asynchronous async/await support, automatic OpenAPI/Swagger spec generation, native Pydantic v2 data validation, first-class ecosystem for ML integration without IPC overhead. |
| **Relational Database** | PostgreSQL | 16.x | Enterprise-grade ACID compliance, robust foreign key guarantees, jsonb support for unstructured indicator data, high-performance concurrency. |
| **Vector Search** | pgvector | 0.7+ | Seamless coexistence of vector embeddings and relational entities in the same transactional engine. Avoids maintaining a separate vector database (e.g. Pinecone/Milvus), eliminating sync lag and distributed failure modes. Uses HNSW indexing for sub-10ms similarity searches. |
| **Machine Learning** | PyTorch, Sentence-Transformers, scikit-learn | `sentence-transformers` 3.x, `all-MiniLM-L6-v2` | `all-MiniLM-L6-v2` produces compact 384-dimensional embeddings with state-of-the-art semantic sentence similarity, running in ~15ms on CPU. scikit-learn handles TF-IDF heuristics, logistic regression baselines, and graph clustering algorithms. |
| **Caching & Queue** | Redis | 7.x | Sub-millisecond caching of external API results (VirusTotal, WHOIS) to avoid quota exhaustion. Distributed rate-limiting (Token Bucket) and background message scheduling. |
| **Web Frontend** | React, TypeScript, Vite | React 18.3, Vite 5.x, TypeScript 5.x | Ultra-fast HMR build performance, compile-time type safety preventing runtime null/undefined crashes, component reusability. |
| **Styling & Icons** | Tailwind CSS, Lucide React | Tailwind 3.4+, Lucide React | Utility-first responsive design, dark/light theme support, accessible micro-interactions, clean design system. |
| **Web Data Viz** | Recharts | 2.13+ | Declarative SVG charting for threat trends, risk score breakdowns, temporal distribution of scams. |
| **Graph Visualization**| Cytoscape.js | 3.30+ | Industrial-strength graph theory analysis and interactive canvas visualization for scam networks (campaign nodes, phone indicators, shared UPIs, malicious URLs). |
| **Mobile App** | Flutter & Dart | Flutter 3.24+, Dart 3.5+ | Single unified codebase for Android & iOS with native 60fps performance, reactive state management, seamless platform channels for notifications, identical API models. |
| **Push Notifications** | Firebase Cloud Messaging (FCM) | Admin SDK (Python) / FlutterFire | Reliable, battery-efficient cross-platform push notifications with device token management, topic-based subscription (by category/city), and silent background payloads. |
| **Authentication** | JWT (PyJWT / Passlib / Argon2) | RFC 7519, Argon2id | Stateless JWT access tokens (15-min TTL) paired with stateful, rotating HTTP-only refresh tokens (7-day TTL) and granular Role-Based Access Control (RBAC). |

---

## 4. Architectural Principles & Quality Attributes

### 4.1 Modularity & Separation of Concerns
The backend follows Domain-Driven Design (DDD) principles:
- **Core Layer:** Global configurations, security primitives, database engine sessions, central exception handlers.
- **Models Layer:** SQLAlchemy 2.0 ORM declarations defining schema, constraints, relationships, and pgvector types.
- **Schemas Layer:** Pydantic v2 validation contracts separating input payloads, internal models, and public API representations.
- **Services Layer:** Pure business logic decoupled from HTTP request/response objects. Services are independently testable via unit tests with mock repositories.
- **Endpoints (API) Layer:** Thin routing controllers validating request parameters, checking RBAC permissions, invoking service orchestrators, and serializing outputs.

### 4.2 Security & Zero-Trust Posture
- **No Client Secrets:** All external API keys (VirusTotal, Google Safe Browsing, FCM Service Accounts) reside strictly in backend environment variables. Web and mobile clients never receive raw credentials.
- **PII Scrubbing & Masking:** Sensitive victim details (personal phone numbers, Aadhaar numbers, private bank account numbers) are automatically redacted using regular expression filters before persistence and public display (e.g., `+91 98****1234`, `account ****5678`).
- **Defensive Rate Limiting:** Layer 7 rate limiting enforced per IP address and per authenticated user to prevent credential stuffing, scraper attacks, and denial-of-service on ML inference endpoints.
- **Secure Password Hashing:** User passwords hashed using Argon2id / Bcrypt with configurable salt rounds and work factors.

### 4.3 Resilience & Fault Tolerance
- **Circuit Breakers for External Threat APIs:** If VirusTotal or Google Safe Browsing APIs experience network timeouts (threshold: 3000ms) or rate limits (HTTP 429), the system falls back to cached results or heuristic ML scoring without failing the user request. Responses clearly indicate `intel_sources_available: ["heuristic", "ml"]` versus `["virustotal", "safebrowsing"]`.
- **Atomic Database Transactions:** Multi-table inserts (e.g., creating a report, saving extracted indicators, and computing vector embeddings) execute inside atomic database transactions (`session.commit()` with rollback on failure).

---

## 5. End-to-End Data Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as Citizen / Victim
    participant Client as Web / Mobile App
    participant API as FastAPI Gateway
    participant Checker as Checker / Report Service
    participant ML as ML & NLP Engine
    participant Intel as Threat Intel Service
    participant ExtAPI as External APIs (VT/GSB)
    participant DB as Postgres + pgvector
    participant Campaign as Campaign Engine
    participant FCM as Firebase Cloud Messaging

    User->>Client: Input suspicious SMS / WhatsApp / URL / UPI
    Client->>API: POST /api/v1/checker/analyze (Text, Indicators)
    API->>Checker: Validate & sanitize input
    par Parallel ML Analysis & External Lookups
        Checker->>ML: Extract entities & compute embeddings
        ML-->>Checker: Categories, Urgency Score, 384-d Vector
        Checker->>DB: pgvector cosine query (1 - (embedding <=> q))
        DB-->>Checker: Top-k nearest scam reports
        Checker->>Intel: Query indicators (URLs, Domains, Phone)
        Intel->>ExtAPI: VirusTotal / SafeBrowsing query (or Redis cache)
        ExtAPI-->>Intel: Domain age, reputation, malware flags
        Intel-->>Checker: Aggregated threat intelligence
    end
    Checker->>Checker: Compute Composite Explainable Risk Score
    Checker-->>API: Detailed Analysis Result + Breakdown
    API-->>Client: 200 OK (Score, Verdict, Factors, Match Previews)
    Client-->>User: Visual Risk Gauge + Actionable Warnings + One-click "Report Scam"

    alt User submits official report
        User->>Client: Click "Submit Scam Report" (evidence, loss amount)
        Client->>API: POST /api/v1/reports/submit (Authorized)
        API->>DB: Insert Report, Indicators & Vector
        API->>Campaign: Trigger Campaign Correlation
        Campaign->>DB: Query shared indicators & semantic links
        Campaign->>Campaign: Cluster detection & update Campaign Graph
        opt High Risk or Widespread Outbreak Detected
            Campaign->>FCM: Dispatch Early Warning Alert
            FCM-->>Client: Push Notification ("Urgent: New UPI Scam Active")
        end
        API-->>Client: 201 Created (Report ID, Campaign Association)
    end
```

---

## 6. Deployment & Infrastructure Strategy

The infrastructure is orchestrated using Docker and Docker Compose for consistent local development and production environments:

1. **`scamalert-postgres`:** PostgreSQL 16 container pre-configured with the `pgvector` compilation extension and initialization scripts.
2. **`scamalert-redis`:** High-speed Redis 7 cache for token blacklist, external API cache, and rate-limiting buckets.
3. **`scamalert-backend`:** Multi-worker Uvicorn ASGI server running FastAPI with pre-warmed ML models in memory.
4. **`scamalert-web`:** Static production build served via Nginx with Brotli/Gzip compression, caching headers, and reverse proxy routing to `/api`.
5. **Mobile Distribution:** Flutter APK / App Bundle built for Android deployment with Android Studio / Gradle tooling.

This architecture forms the robust blueprint for all eight subsequent stages of the ScamAlert platform.
