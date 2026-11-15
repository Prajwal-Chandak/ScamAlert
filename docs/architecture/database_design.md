# ScamAlert: Database Design & Vector Schema Specification

**System Name:** ScamAlert – Community-Powered Digital Fraud Intelligence & Early Warning System  
**Version:** 1.0.0 (Stage 0 Baseline)  
**Database Engine:** PostgreSQL 16  
**Vector Extension:** `pgvector` 0.7+  
**ORM / Migration Engine:** SQLAlchemy 2.0 (Async) + Alembic  

---

## 1. Database Architecture Overview

ScamAlert requires a unified transactional and analytical data architecture capable of handling:
1. **Relational Entities:** Users, RBAC permissions, incident reports, moderation audit logs, and community votes.
2. **Dense Vector Embeddings:** High-dimensional text embeddings (384-dimensional vectors from `all-MiniLM-L6-v2`) querying millions of reported scams in milliseconds for semantic duplicate detection.
3. **Graph-Adjacent Campaign Associations:** Many-to-many relationship mappings between reports, shared indicators (UPI IDs, phone numbers, phishing URLs, bank accounts), and clustered campaigns.
4. **Time-Series Indicators & Audit Logs:** Temporal tracking of indicator appearances, threat intelligence query caches, and security events.

By utilizing **PostgreSQL 16** with **pgvector**, ScamAlert achieves full ACID compliance, transactional integrity between incident reports and vector embeddings, and zero synchronization lag—eliminating the operational complexity and failure modes of separate vector databases.

---

## 2. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o{ REFRESH_TOKENS : owns
    USERS ||--o{ SCAM_REPORTS : reports
    USERS ||--o{ COMMUNITY_VERIFICATIONS : submits
    USERS ||--o{ MODERATOR_ACTIONS : performs
    USERS ||--o{ ALERT_SUBSCRIPTIONS : configures
    USERS ||--o{ AUDIT_LOGS : triggers

    SCAM_REPORTS ||--|{ SCAM_INDICATORS : contains
    SCAM_REPORTS ||--|| SCAM_EMBEDDINGS : generates
    SCAM_REPORTS ||--o{ COMMUNITY_VERIFICATIONS : receives
    SCAM_REPORTS ||--o{ MODERATOR_ACTIONS : audited_by
    SCAM_REPORTS }o--o{ CAMPAIGN_ASSOCIATIONS : links_to

    SCAM_CAMPAIGNS ||--o{ CAMPAIGN_ASSOCIATIONS : contains
    SCAM_CAMPAIGNS ||--o{ COMMUNITY_ALERTS : originates

    SCAM_INDICATORS ||--o{ EXTERNAL_THREAT_LOOKUPS : checked_against

    USERS {
        uuid id PK
        varchar email UK
        varchar hashed_password
        varchar full_name
        varchar phone_number
        varchar role
        int reputation_score
        boolean is_active
        boolean is_verified
        timestamp created_at
        timestamp updated_at
    }

    REFRESH_TOKENS {
        uuid id PK
        uuid user_id FK
        varchar token_hash UK
        timestamp expires_at
        boolean is_revoked
        timestamp created_at
    }

    SCAM_REPORTS {
        uuid id PK
        uuid reporter_id FK
        varchar title
        text raw_content
        varchar scam_type
        varchar urgency_level
        numeric financial_loss
        varchar currency
        date incident_date
        varchar status
        float composite_risk_score
        varchar verification_status
        boolean is_anonymous
        jsonb metadata
        timestamp created_at
        timestamp updated_at
    }

    SCAM_INDICATORS {
        uuid id PK
        uuid report_id FK
        varchar indicator_type
        varchar raw_value
        varchar normalized_value
        float threat_score
        timestamp first_seen_at
        timestamp last_seen_at
    }

    SCAM_EMBEDDINGS {
        uuid id PK
        uuid report_id FK, UK
        varchar content_hash
        vector_384 embedding
        varchar model_name
        timestamp created_at
    }

    EXTERNAL_THREAT_LOOKUPS {
        uuid id PK
        uuid indicator_id FK
        varchar provider
        float threat_score
        boolean is_malicious
        jsonb raw_payload
        timestamp cached_until
        timestamp created_at
    }

    SCAM_CAMPAIGNS {
        uuid id PK
        varchar title
        text description
        varchar primary_category
        varchar severity
        int total_reports_count
        numeric total_financial_loss
        varchar status
        timestamp first_detected_at
        timestamp last_active_at
        timestamp created_at
        timestamp updated_at
    }

    CAMPAIGN_ASSOCIATIONS {
        uuid id PK
        uuid campaign_id FK
        uuid report_id FK
        float confidence_score
        varchar association_type
        timestamp linked_at
    }

    COMMUNITY_VERIFICATIONS {
        uuid id PK
        uuid report_id FK
        uuid user_id FK
        varchar vote_type
        text comment
        timestamp created_at
    }

    MODERATOR_ACTIONS {
        uuid id PK
        uuid report_id FK
        uuid campaign_id FK
        uuid moderator_id FK
        varchar action_type
        text notes
        timestamp created_at
    }

    COMMUNITY_ALERTS {
        uuid id PK
        uuid campaign_id FK
        varchar title
        varchar alert_level
        varchar category
        varchar target_region
        text message
        boolean is_active
        timestamp expires_at
        timestamp created_at
    }

    ALERT_SUBSCRIPTIONS {
        uuid id PK
        uuid user_id FK
        varchar fcm_token UK
        varchar device_type
        varchar region
        varchar[] subscribed_categories
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }

    AUDIT_LOGS {
        uuid id PK
        uuid actor_id FK
        varchar action
        varchar resource_type
        varchar resource_id
        inet ip_address
        text user_agent
        jsonb changes
        timestamp created_at
    }
```

---

## 3. Detailed Table Schema Definitions

### 3.1 `users`
Stores user identities, credentials, roles, and community reputation scores.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Unique identifier for user |
| `email` | `VARCHAR(255)` | `UNIQUE, NOT NULL` | Verified email address |
| `hashed_password` | `VARCHAR(255)` | `NOT NULL` | Argon2id / Bcrypt password hash |
| `full_name` | `VARCHAR(150)` | `NOT NULL` | Display name of user |
| `phone_number` | `VARCHAR(20)` | `NULL` | Optional mobile number (PII encrypted/masked) |
| `role` | `VARCHAR(30)` | `NOT NULL, DEFAULT 'user'` | `user`, `moderator`, `admin`, `analyst` |
| `reputation_score` | `INTEGER` | `NOT NULL, DEFAULT 10` | Reputation score derived from verified reports |
| `is_active` | `BOOLEAN` | `NOT NULL, DEFAULT true` | Account active status flag |
| `is_verified` | `BOOLEAN` | `NOT NULL, DEFAULT false` | Email verification flag |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Registration timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Last update timestamp |

**Indexes:**
- `idx_users_email` (B-Tree on `email`)
- `idx_users_role` (B-Tree on `role`)

---

### 3.2 `refresh_tokens`
Manages long-lived JWT refresh sessions with rotation and revocation.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Token record identifier |
| `user_id` | `UUID` | `NOT NULL, REFERENCES users(id) ON DELETE CASCADE` | Associated user |
| `token_hash` | `VARCHAR(64)` | `UNIQUE, NOT NULL` | SHA-256 hash of refresh token |
| `expires_at` | `TIMESTAMPTZ` | `NOT NULL` | Expiry timestamp |
| `is_revoked` | `BOOLEAN` | `NOT NULL, DEFAULT false` | Revocation status flag |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Issuance timestamp |

**Indexes:**
- `idx_refresh_tokens_hash` (B-Tree on `token_hash`)
- `idx_refresh_tokens_user` (B-Tree on `user_id`)

---

### 3.3 `scam_reports`
The central ledger of citizen-reported scams, containing incident narratives, categories, and risk scores.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Unique report identifier |
| `reporter_id` | `UUID` | `NULL, REFERENCES users(id) ON DELETE SET NULL` | Submitting user (null if anonymous) |
| `title` | `VARCHAR(255)` | `NOT NULL` | Headline summary of the scam |
| `raw_content` | `TEXT` | `NOT NULL` | Full raw message text / narrative of the scam |
| `scam_type` | `VARCHAR(50)` | `NOT NULL` | `phishing`, `upi_fraud`, `job_scam`, `investment_ponzi`, `loan_blackmail`, `tech_support`, `lottery_gift`, `electricity_bill`, `other` |
| `urgency_level` | `VARCHAR(20)` | `NOT NULL, DEFAULT 'medium'` | `low`, `medium`, `high`, `critical` |
| `financial_loss` | `NUMERIC(14, 2)` | `DEFAULT 0.00` | Incurred financial loss in INR (or base currency) |
| `currency` | `VARCHAR(3)` | `NOT NULL, DEFAULT 'INR'` | ISO 4217 Currency code |
| `incident_date` | `DATE` | `NOT NULL` | Date when the scam attempt occurred |
| `status` | `VARCHAR(30)` | `NOT NULL, DEFAULT 'submitted'` | `submitted`, `triaged`, `verified`, `dismissed`, `merged` |
| `composite_risk_score` | `FLOAT` | `NOT NULL, DEFAULT 0.0` | Algorithmic risk rating (0.0 to 100.0) |
| `verification_status` | `VARCHAR(30)` | `NOT NULL, DEFAULT 'unverified'` | `unverified`, `community_confirmed`, `mod_verified`, `rejected` |
| `is_anonymous` | `BOOLEAN` | `NOT NULL, DEFAULT false` | Hide reporter identity from public view |
| `metadata` | `JSONB` | `DEFAULT '{}'` | Structured context (channel: SMS, WhatsApp, Telegram, Email, Call) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Ingestion timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Last update timestamp |

**Indexes:**
- `idx_scam_reports_scam_type` (B-Tree on `scam_type`)
- `idx_scam_reports_status` (B-Tree on `status`)
- `idx_scam_reports_created_at` (B-Tree on `created_at DESC`)
- `idx_scam_reports_risk_score` (B-Tree on `composite_risk_score DESC`)
- `idx_scam_reports_fts` (GIN on `to_tsvector('english', raw_content)`)

---

### 3.4 `scam_indicators`
Normalized technical indicators extracted from reports (URLs, UPI IDs, Phone numbers, Bank Accounts).

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Unique indicator identifier |
| `report_id` | `UUID` | `NOT NULL, REFERENCES scam_reports(id) ON DELETE CASCADE` | Parent scam report |
| `indicator_type` | `VARCHAR(30)` | `NOT NULL` | `url`, `domain`, `phone`, `upi_id`, `bank_account`, `crypto_wallet`, `telegram_handle`, `apk_hash`, `email` |
| `raw_value` | `VARCHAR(500)` | `NOT NULL` | Raw indicator string as submitted |
| `normalized_value` | `VARCHAR(500)` | `NOT NULL` | Cleaned/canonicalized value (lowercase, E.164 phone, clean domain) |
| `threat_score` | `FLOAT` | `DEFAULT 0.0` | Threat score specific to this indicator (0.0 to 100.0) |
| `first_seen_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Earliest detection date |
| `last_seen_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Most recent detection date |

**Indexes:**
- `idx_indicators_normalized` (B-Tree on `normalized_value`)
- `idx_indicators_type_val` (B-Tree on `indicator_type, normalized_value`)
- `idx_indicators_report_id` (B-Tree on `report_id`)

---

### 3.5 `scam_embeddings`
High-dimensional dense vector embeddings generated by Sentence Transformers (`all-MiniLM-L6-v2`) stored via `pgvector`.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Unique record identifier |
| `report_id` | `UUID` | `UNIQUE, NOT NULL, REFERENCES scam_reports(id) ON DELETE CASCADE` | Associated report |
| `content_hash` | `VARCHAR(64)` | `NOT NULL` | SHA-256 hash of text used for embedding |
| `embedding` | `vector(384)` | `NOT NULL` | 384-dimensional dense semantic embedding vector |
| `model_name` | `VARCHAR(100)` | `NOT NULL, DEFAULT 'all-MiniLM-L6-v2'` | Encoder model identifier |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Embedding generation timestamp |

**Indexes:**
- `idx_scam_embeddings_hnsw` (`USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64)`)

---

### 3.6 `external_threat_lookups`
Cached results from external threat intelligence providers (VirusTotal, Google Safe Browsing, WHOIS).

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Unique lookup identifier |
| `indicator_id` | `UUID` | `NOT NULL, REFERENCES scam_indicators(id) ON DELETE CASCADE` | Linked indicator |
| `provider` | `VARCHAR(50)` | `NOT NULL` | `virustotal`, `google_safebrowsing`, `whois`, `ipqs` |
| `threat_score` | `FLOAT` | `DEFAULT 0.0` | Score returned or derived from provider |
| `is_malicious` | `BOOLEAN` | `NOT NULL, DEFAULT false` | Whether provider classified entity as malicious |
| `raw_payload` | `JSONB` | `NOT NULL, DEFAULT '{}'` | Raw API response payload |
| `cached_until` | `TIMESTAMPTZ` | `NOT NULL` | Cache expiration timestamp (TTL usually 24-72 hours) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Query execution timestamp |

**Indexes:**
- `idx_threat_lookups_indicator_provider` (B-Tree on `indicator_id, provider`)
- `idx_threat_lookups_cached_until` (B-Tree on `cached_until`)

---

### 3.7 `scam_campaigns`
Aggregated scam rings and coordinated campaigns identified through graph and semantic correlation.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Unique campaign identifier |
| `title` | `VARCHAR(255)` | `NOT NULL` | Descriptive name (e.g., "Electricity Cut-off APK Campaign #4") |
| `description` | `TEXT` | `NOT NULL` | Analysis of modus operandi and attack vector |
| `primary_category` | `VARCHAR(50)` | `NOT NULL` | Primary scam classification |
| `severity` | `VARCHAR(20)` | `NOT NULL, DEFAULT 'medium'` | `low`, `medium`, `high`, `critical` |
| `total_reports_count`| `INTEGER` | `NOT NULL, DEFAULT 1` | Aggregated report count |
| `total_financial_loss`| `NUMERIC(14, 2)`| `DEFAULT 0.00` | Sum of financial loss across linked reports |
| `status` | `VARCHAR(30)` | `NOT NULL, DEFAULT 'active'` | `active`, `contained`, `dormant`, `archived` |
| `first_detected_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Earliest report date in campaign |
| `last_active_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Most recent report date in campaign |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Campaign record creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Campaign record update timestamp |

**Indexes:**
- `idx_campaigns_status` (B-Tree on `status`)
- `idx_campaigns_severity` (B-Tree on `severity`)
- `idx_campaigns_last_active` (B-Tree on `last_active_at DESC`)

---

### 3.8 `campaign_associations`
Many-to-many bridge linking individual reports to overarching campaigns with confidence metrics.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Association identifier |
| `campaign_id` | `UUID` | `NOT NULL, REFERENCES scam_campaigns(id) ON DELETE CASCADE` | Associated campaign |
| `report_id` | `UUID` | `NOT NULL, REFERENCES scam_reports(id) ON DELETE CASCADE` | Associated report |
| `confidence_score` | `FLOAT` | `NOT NULL` | Link confidence (0.0 to 1.0) |
| `association_type` | `VARCHAR(50)` | `NOT NULL` | `shared_upi`, `shared_phone`, `shared_domain`, `semantic_similarity`, `manual_moderator` |
| `linked_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Link creation timestamp |

**Indexes:**
- `idx_campaign_assoc_unique` (`UNIQUE (campaign_id, report_id)`)
- `idx_campaign_assoc_report` (B-Tree on `report_id`)

---

### 3.9 `community_verifications`
Crowdsourced validation and consensus signals submitted by registered community members.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Vote identifier |
| `report_id` | `UUID` | `NOT NULL, REFERENCES scam_reports(id) ON DELETE CASCADE` | Report being verified |
| `user_id` | `UUID` | `NOT NULL, REFERENCES users(id) ON DELETE CASCADE` | Voting user |
| `vote_type` | `VARCHAR(30)` | `NOT NULL` | `confirm_scam`, `flag_false_positive`, `mark_duplicate` |
| `comment` | `TEXT` | `NULL` | Optional verification reasoning |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Vote timestamp |

**Indexes:**
- `idx_community_vote_unique` (`UNIQUE (report_id, user_id)`)

---

### 3.10 `moderator_actions`
Immutable audit record of actions taken by verified moderators or system administrators.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Action identifier |
| `report_id` | `UUID` | `NULL, REFERENCES scam_reports(id) ON DELETE CASCADE` | Target report (if applicable) |
| `campaign_id` | `UUID` | `NULL, REFERENCES scam_campaigns(id) ON DELETE CASCADE`| Target campaign (if applicable) |
| `moderator_id` | `UUID` | `NOT NULL, REFERENCES users(id) ON DELETE RESTRICT` | Acting moderator |
| `action_type` | `VARCHAR(50)` | `NOT NULL` | `verified_scam`, `rejected_report`, `escalated_to_cert`, `merged_into_campaign`, `issued_alert` |
| `notes` | `TEXT` | `NOT NULL` | Justification note |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Action timestamp |

**Indexes:**
- `idx_moderator_actions_report` (B-Tree on `report_id`)
- `idx_moderator_actions_mod` (B-Tree on `moderator_id`)

---

### 3.11 `community_alerts`
Early warning broadcasts triggered for emerging fraud waves.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Alert identifier |
| `campaign_id` | `UUID` | `NULL, REFERENCES scam_campaigns(id) ON DELETE SET NULL`| Linked campaign |
| `title` | `VARCHAR(255)` | `NOT NULL` | Alert headline |
| `alert_level` | `VARCHAR(20)` | `NOT NULL` | `info`, `warning`, `critical` |
| `category` | `VARCHAR(50)` | `NOT NULL` | Scam category |
| `target_region` | `VARCHAR(100)` | `NOT NULL, DEFAULT 'ALL'` | Target state / country or `ALL` |
| `message` | `TEXT` | `NOT NULL` | Warning advisory and protective actions |
| `is_active` | `BOOLEAN` | `NOT NULL, DEFAULT true` | Active broadcasting status |
| `expires_at` | `TIMESTAMPTZ` | `NOT NULL` | Automatic alert expiration date |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Broadcast issuance date |

**Indexes:**
- `idx_alerts_active_level` (B-Tree on `is_active, alert_level`)
- `idx_alerts_region` (B-Tree on `target_region`)

---

### 3.12 `alert_subscriptions`
FCM device tokens and user notification preferences for targeted push delivery.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Subscription identifier |
| `user_id` | `UUID` | `NULL, REFERENCES users(id) ON DELETE CASCADE` | Optional logged-in user |
| `fcm_token` | `VARCHAR(500)` | `UNIQUE, NOT NULL` | Firebase Cloud Messaging device token |
| `device_type` | `VARCHAR(20)` | `NOT NULL` | `android`, `ios`, `web` |
| `region` | `VARCHAR(100)` | `NOT NULL, DEFAULT 'ALL'` | User location / region preference |
| `subscribed_categories`| `TEXT[]` | `NOT NULL, DEFAULT '{}'` | List of category filters |
| `is_active` | `BOOLEAN` | `NOT NULL, DEFAULT true` | Token validity flag |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Registration timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Token refresh timestamp |

**Indexes:**
- `idx_alert_subs_token` (B-Tree on `fcm_token`)
- `idx_alert_subs_region` (B-Tree on `region`)

---

### 3.13 `audit_logs`
Security, compliance, and tamper-evident event log.

| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PRIMARY KEY, DEFAULT gen_random_uuid()` | Unique log identifier |
| `actor_id` | `UUID` | `NULL, REFERENCES users(id) ON DELETE SET NULL` | User performing the action |
| `action` | `VARCHAR(100)` | `NOT NULL` | `user.login`, `report.submit`, `report.verify`, `campaign.create`, etc. |
| `resource_type` | `VARCHAR(50)` | `NOT NULL` | Target resource (`report`, `campaign`, `user`) |
| `resource_id` | `VARCHAR(100)` | `NOT NULL` | ID of affected entity |
| `ip_address` | `INET` | `NULL` | Client IP address |
| `user_agent` | `TEXT` | `NULL` | Client User-Agent string |
| `changes` | `JSONB` | `DEFAULT '{}'` | Key-value delta of mutated fields |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT now()` | Event timestamp |

**Indexes:**
- `idx_audit_logs_actor` (B-Tree on `actor_id`)
- `idx_audit_logs_action_created` (B-Tree on `action, created_at DESC`)

---

## 4. Vector Query Optimization & pgvector Strategy

Vector similarity searches are executed using the Cosine distance operator (`<=>`).

### 4.1 Index Configuration
```sql
CREATE EXTENSION IF NOT EXISTS vector;

-- HNSW Index for ultra-fast approximate nearest neighbor search
CREATE INDEX idx_scam_embeddings_hnsw 
ON scam_embeddings 
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);
```

### 4.2 Query Pattern for Duplicate Detection
To identify similar reported scams when a user checks or reports an incident:
```sql
SELECT 
    r.id,
    r.title,
    r.scam_type,
    r.composite_risk_score,
    r.status,
    (1 - (e.embedding <=> :query_vector)) AS similarity_score
FROM scam_embeddings e
JOIN scam_reports r ON e.report_id = r.id
WHERE (1 - (e.embedding <=> :query_vector)) >= 0.70
ORDER BY e.embedding <=> :query_vector
LIMIT 5;
```

---

## 5. Migration Strategy via Alembic

Database migrations are managed strictly through Alembic:
1. `alembic init -t async alembic` provisions the migration environment.
2. `alembic/env.py` binds to the shared SQLAlchemy `Base.metadata`.
3. The custom `vector` type from `pgvector.sqlalchemy` is registered to ensure Alembic autogenerate understands vector dimensions.
4. Each migration is stored in `backend/alembic/versions/` as a version-controlled Python script with reversible `upgrade()` and `downgrade()` methods.
