# System Architecture

ScamAlert is a multi-tier cybersecurity intelligence platform connecting a React web client, a Flutter Android mobile client, and a shared FastAPI backend backed by PostgreSQL + pgvector, external threat intelligence APIs, and Firebase Cloud Messaging.

```mermaid
flowchart TB
    subgraph Clients
        Web["React 18 + TypeScript Web App\n(Vite, Tailwind, Cytoscape, Recharts)"]
        Mob["Flutter Material 3 Android App\n(Provider, Share Intent, Local Notifications)"]
    end

    subgraph Backend["FastAPI Async API (/api/v1)"]
        Auth["JWT RBAC Auth\n(Citizen / Moderator / Admin)"]
        Analyzer["Multi-Factor Risk Engine\n(Heuristics + ML + Threat Intel)"]
        ML["Scikit-Learn TF-IDF LogReg\n+ all-MiniLM-L6-v2 Embeddings"]
        Corr["Campaign Correlator\n(pending_association -> Moderator Gate)"]
        Early["Stage 7 Early Warning Engine\n(Surge Velocity + Lifecycle + SSE Bus)"]
    end

    subgraph Data["Persistence & Messaging"]
        PG[("PostgreSQL 16 + pgvector\n(16 Core Tables)")]
        Redis[("Redis 7\n(Cache / Queue Ready)")]
        FCM["Firebase Cloud Messaging\n(FCM Push Dispatch)"]
    end

    subgraph External["External Threat Feeds"]
        GSB["Google Safe Browsing v4"]
        URLH["abuse.ch URLhaus v1"]
    end

    Web -->|REST HTTPS & SSE Stream| Auth
    Web -->|REST HTTPS| Analyzer
    Web -->|SSE /alerts/stream| Early
    Mob -->|REST HTTPS & Share Intent| Auth
    Mob -->|REST HTTPS| Analyzer

    Analyzer --> ML
    Analyzer --> GSB
    Analyzer --> URLH
    Corr --> PG
    Early --> PG
    Early --> FCM
    FCM -->|Push Alerts| Mob
    Auth --> PG
    Backend -.-> Redis
```

## Core Design Principles
1. **Shared Single Source of Truth:** Web and Android applications consume identical FastAPI endpoints (`/api/v1/...`) and shared PostgreSQL tables.
2. **Human-in-the-Loop Governance:** Automated campaign associations (`pending_association`) and surge candidate alerts (`pending_verification`) require moderator approval before entering public knowledge graphs or broadcasting alerts.
3. **Graceful Provider Degradation:** If external feeds (`URLHAUS_AUTH_KEY`), Tesseract OCR, or FCM keys are missing in an environment, requests never crash or fabricate threat matches — instead, completeness badges clearly report reduced coverage.
4. **Honest Demo Isolation:** Simulated Showcase Mode in the UI runs explicitly on curated client preview data without polluting live PostgreSQL intelligence tables.
