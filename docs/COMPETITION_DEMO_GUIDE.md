# ScamAlert Competition Demo & Presentation Guide

## 1. Live 7-Minute Jury Walkthrough

| Time | Screen / Endpoint | Live Action & Talking Point |
|---|---|---|
| **0:00 – 1:00** | Landing Page (`/`) & Brand Story | Introduce **ScamAlert** ("One report. Shared intelligence. A safer digital community."). Highlight live telemetry from `/api/v1/telemetry/public` and explain how **Simulated Preview** isolates demo fixtures cleanly from PostgreSQL. |
| **1:00 – 2:30** | Threat Checker (`/checker` + Android Share) | Paste an Hinglish electricity KYC SMS or `.xyz` phishing URL. Point out the 4-factor risk breakdown, ML token explainability (`top_risk_signals`), Evidence Completeness bar, and 1930 helpline advisory. |
| **2:30 – 4:00** | Community Report -> Campaign Correlation (`/campaigns`) | Submit two reports sharing a UPI ID (`scammer@ybl`). Show automatic `pending_association` creation (zero unverified pollution) and interactive Cytoscape syndicate graph. |
| **4:00 – 5:30** | Moderator Governance (`/moderator`) & Stage 7 Alerts (`/alerts`) | Approve the pending campaign link, inspect automated velocity surges (`/alerts/surges`), propose a candidate alert (`pending_verification`), publish it via lifecycle manager, and watch the live SSE alert appear instantaneously. |
| **5:30 – 6:30** | Admin ML Evaluation (`/admin`) & Provider Readiness | Show strict scientific separation: real-world **UCI SMS Spam Collection (`n = 5,105` dedup, `98.96%` test acc, `0.9942` ROC-AUC)** alongside Indian 7-class model + live Safe Browsing/FCM readiness. |
| **6:30 – 7:00** | Android APK & Production Architecture | Demo mobile dark Material 3 UI, host config flexibility, Docker Compose + cloud deployment, and close with the tagline. |

---

## 2. 12-Slide Presentation Outline
1. Title & Brand Identity (`Shield + Intelligence Hub`)
2. Problem Statement: High-velocity UPI, KYC & Hinglish Scams in India
3. Gap in Existing Tools (Siloed, Static Blacklists, No Early Warning Loop)
4. Solution Overview: Community-Powered Intelligence & Early Warning
5. Multi-Tier Architecture (React Web + Flutter Android + FastAPI + PostgreSQL/pgvector)
6. Hybrid AI & NLP Engine (Dual TF-IDF LogReg + `all-MiniLM-L6-v2` 384-d Embeddings)
7. Scientific ML Evaluation (UCI 5,105-msg Real Benchmark vs. Indian 7-Class Model)
8. External Threat Intelligence & SSRF Hardening (Safe Browsing v4 + URLhaus + Graceful Degradation)
9. Coordinated Campaign Correlation & Cytoscape Knowledge Graph
10. Stage 7 Early Warning Surge Engine & Human-in-the-Loop Alert Lifecycle
11. Cross-Platform Security, RBAC & Privacy Design (with 1930 Emergency Guidance)
12. Deployment, GitHub Actions CI/APK Pipeline & Future Roadmap
