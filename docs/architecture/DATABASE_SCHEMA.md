# Database Schema Reference

ScamAlert persists operational, ML, correlation, and audit data across **16 core relational tables** defined via SQLAlchemy async ORM models (`backend/app/models/`), with `pgvector` support on PostgreSQL 16 and automated idempotent column synchronization on startup (`_sync_missing_columns()` in `backend/app/main.py`).

## Table Inventory (16 Tables)

| # | Table Name | Purpose |
|---|---|---|
| 1 | `users` | Citizen, moderator, and admin identities, hashed passwords, RBAC role, reputation |
| 2 | `user_preferences` | Notification channels, `subscribed_categories`, `preferred_region`, `min_severity`, `quiet_hours_start`, `quiet_hours_end` |
| 3 | `user_devices` | Android/Web FCM registration tokens, `device_type`, `region`, `is_active` |
| 4 | `reports` | Citizen fraud incident submissions, scam category, financial loss, triage `status` |
| 5 | `indicators` | Extracted IOCs (`url`, `domain`, `phone`, `upi_id`, `email`) with `normalized_value` & `risk_score` |
| 6 | `report_embeddings` | 384-dimensional `all-MiniLM-L6-v2` vectors (`pgvector` / JSON fallback for SQLite) |
| 7 | `threat_entities` | Aggregated threat intelligence profiles for recurring indicators |
| 8 | `threat_intel_checks` | Cached external Google Safe Browsing / URLhaus lookup verdicts |
| 9 | `analysis_results` | Stored message, URL, phone, and screenshot scan verdicts, risk breakdowns, evidence completeness |
| 10 | `campaigns` | Correlated coordinated scam clusters (`status`, `severity`, `primary_category`, `total_reports_count`, `total_financial_loss`) |
| 11 | `campaign_reports` | Many-to-many link between `campaigns` and `reports` gated by `status` (`pending_association` / `approved` / `rejected`) |
| 12 | `alerts` | Early warning bulletins with `lifecycle_status` (`draft`..`withdrawn`), 5-tier `severity`, `evidence_summary`, `recommended_actions`, `approved_by`, `published_at`, `expires_at` |
| 13 | `notifications` | User-facing in-app notification records linked to published alerts |
| 14 | `feedback` | Citizen usefulness ratings on reports/analyses |
| 15 | `moderation_actions` | Audit log of report approvals, rejections, campaign links, and alert lifecycle transitions |
| 16 | `refresh_tokens` | Tracked JWT refresh tokens with revocation state |

## Data Preservation & Migration Behavior
Startup `lifespan()` in `backend/app/main.py` invokes `Base.metadata.create_all()` followed by `_sync_missing_columns()` to run non-destructive `ALTER TABLE ... ADD COLUMN` statements when upgrading existing Stage 1–6 databases to Stage 7 columns without dropping existing tables or rows.
