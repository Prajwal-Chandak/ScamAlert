# Dataset References & Corpus Provenance

ScamAlert strictly separates **public real-world benchmark data** from **Indian-context curated training scenarios** to prevent artificial inflation of benchmark metrics.

---

## 1. Public Benchmark Dataset (Primary Real-World Reference)

- **Name:** UCI SMS Spam Collection Dataset  
- **Authors:** Tiago A. Almeida and José María Gómez Hidalgo  
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  
- **Source URL:** https://archive.ics.uci.edu/dataset/228/sms+spam+collection  
- **Local Storage:** `ml/datasets/uci_sms_spam/SMSSpamCollection`  
- **Statistics Measured During Training (`backend/app/services/ml/classifier.py`):**
  - **Raw rows:** 5,574 messages
  - **Duplicates removed before splitting:** 469 exact normalized duplicates
  - **Deduplicated unique messages:** 5,105 messages
  - **Class distribution (after deduplication):** 4,492 `ham` (legitimate) and 613 `spam` (~11.85% spam across splits)
  - **Stratified Split (Seed 42):** 3,573 Train (70%) / 766 Validation (15%) / 766 Test (15%)

---

## 2. Indian-Context Fraud Typology Corpus (Multiclass Extension)

Because international SMS datasets rarely reflect India-specific attack vectors (e.g., BESCOM/MSEB electricity disconnection threats, UPI collect PIN phishing, digital arrest coercion, Hinglish social engineering), ScamAlert maintains a **curated, deduplicated 7-class synthetic corpus** in `backend/app/services/ml/dataset.py`.

- **Deduplicated Count:** 220 messages (80% train = 176, 20% test = 44)
- **Classes (7):**
  1. `benign` (38 samples)
  2. `electricity_bill` (32 samples)
  3. `upi_fraud` (34 samples)
  4. `phishing` (32 samples)
  5. `job_scam` (32 samples)
  6. `loan_blackmail` (30 samples)
  7. `investment_ponzi` (22 samples)
- **Strict Separation Rule:** UCI messages and synthetic Indian samples are NEVER mixed inside the same train/test benchmark calculation.

---

## 3. External Threat Intelligence Feeds

- **Google Safe Browsing Lookup API v4 (`threatMatches:find`)** — Managed by Google; checks URLs against malware and social-engineering lists when `GOOGLE_SAFE_BROWSING_API_KEY` is configured.
- **abuse.ch URLhaus API v1 (`https://urlhaus-api.abuse.ch/v1/url/`)** — Community-maintained malware URL feed; requires a free `Auth-Key` (`URLHAUS_AUTH_KEY`) registered at `https://auth.abuse.ch/`.
- **Community Incident Database** — Normalized user-submitted indicators (`url`, `domain`, `phone`, `upi_id`, `email`) linked strictly after submission and moderator review (`pending_association` -> `approved` / `rejected`).
