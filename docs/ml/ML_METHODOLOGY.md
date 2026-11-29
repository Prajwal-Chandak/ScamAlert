# Machine Learning Methodology

ScamAlert combines **lexical classical ML**, **dense semantic embeddings**, and **domain-specific threat rules** inside a fast, explainable inference pipeline (`backend/app/services/ml/`).

---

## 1. Text Preprocessing & Hinglish Normalization

Located in `backend/app/services/ml/classifier.py` (`clean_and_normalize_text()`):
1. Lowercasing and whitespace normalization.
2. **Indicator Masking:** Replaces raw URLs (`<URL>`), currency values (`<CURRENCY>`), UPI handles (`<UPI_ID>`), and phone numbers (`<PHONE>`) with semantic placeholder tokens so models generalize across rotating domains and numbers rather than memorizing one literal phone number.
3. **Hinglish & Romanized Fraud Lexicon Normalization:** Maps common Indian colloquial fraud terms into canonical English equivalents (e.g., `bijli` -> `electricity`, `khata` -> `account`, `turant`/`jaldi` -> `urgent`, `paisa`/`inaam` -> `money`/`prize`).

---

## 2. Models & Feature Engineering

### Model A: Multiclass Indian Scam Classifier (`ScamAlert-LogReg-Ensemble-v2.1`)
- **Features:** Dual TF-IDF representation combining word n-grams `(1, 2)` (`max_features=3000`, `sublinear_tf=True`) and character-wb n-grams `(3, 5)` (`max_features=3000`) to stay resilient against typo-squatting and spacing obfuscation.
- **Classifier:** Calibrated `LogisticRegression(max_iter=1000, class_weight='balanced', C=1.5)`.
- **Explainability:** Extracts the highest positive class-coefficient contributing TF-IDF tokens (`top_risk_signals`) plus detected indicator metadata.

### Model B: Public UCI SMS Spam Benchmark (`ScamAlert-UCI-Binary-v1.0`)
- **Features & Architecture:** Word TF-IDF `(1, 2)` + Character-wb TF-IDF `(3, 5)` (`FeatureUnion`) + `LogisticRegression(class_weight='balanced', C=2.0)`.
- **Purpose:** Provides an independently verifiable, real-world binary spam/ham accuracy baseline completely separate from synthetic Indian examples.

### Model C: Semantic Similarity Engine (`sentence-transformers/all-MiniLM-L6-v2`)
- Located in `backend/app/services/ml/embeddings.py`.
- Generates L2-normalized **384-dimensional** dense sentence vectors for report descriptions.
- Loads cached local HuggingFace weights (`local_files_only=True`) first to avoid runtime network delays, falling back to download only if absent.
- Supports PostgreSQL `pgvector` cosine distance similarity (`embedding <=> query_vec`) alongside JSON array storage for SQLite test parity.

---

## 3. Explainable Multi-Factor Scoring Formula

Located in `backend/app/services/analysis_service.py` (`combine_risk_scores()`), configured via environment weights in `backend/app/core/config.py`:

| Signal Category | Default Weight | Source |
|---|---|---|
| Heuristic & Typology Signals | `0.30` | Domain/TLD checks (`.xyz`, `.top`, `.tk`), APK sideloading alerts, urgency/OTP coercion |
| ML Classifier Probability | `0.35` | `ScamAlert-LogReg-Ensemble-v2.1` non-benign probability |
| External Threat Intel Feeds | `0.25` | Google Safe Browsing v4 + abuse.ch URLhaus |
| Community Consensus Reports | `0.10` | Prior verified incidents + correlated community indicators |

- **Override Escalation:** Confirmed matches on Google Safe Browsing or URLhaus automatically floor URL risk scores to prevent malicious domains from slipping under threshold weights.
- **Verdict Mapping:**
  - `>= 70.0`: `HIGH_RISK`
  - `>= 35.0`: `SUSPICIOUS`
  - `< 35.0`: `SAFE`
  - Unreadable/unavailable OCR without text: `INCONCLUSIVE`
