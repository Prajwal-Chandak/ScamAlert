# ScamAlert: Machine Learning & NLP Intelligence Architecture

**System Name:** ScamAlert – Community-Powered Digital Fraud Intelligence & Early Warning System  
**Version:** 1.0.0 (Stage 0 Baseline)  
**Core Model:** `sentence-transformers/all-MiniLM-L6-v2`  
**Vector Space:** 384-dimensional dense semantic embeddings  
**Vector Index:** pgvector HNSW (Hierarchical Navigable Small World)  

---

## 1. Problem Formulation & Machine Learning Objectives

Scammers exploit psychological vulnerabilities and rapidly alter message wording to bypass traditional keyword blacklists and regular expression filters. In the Indian digital ecosystem, fraudsters combine:
- Polymorphic phrasing across English and Romanized Hindi (Hinglish)
- Social engineering triggers: Fear (electricity cut-off, CBI digital arrest), Greed (YouTube task jobs, crypto doubling), Urgency (immediate account block), and Authority impersonation (TRAI, RBI, SBI, Income Tax)
- Reused payment infrastructure: UPI Virtual Payment Addresses (VPAs), burner mobile numbers, newly registered phishing domains, and malicious Android APKs

The ScamAlert ML system solves five interrelated tasks:
1. **Indicator Extraction & Normalization:** Deterministic extraction of technical indicators (UPI IDs, phone numbers, URLs, APK links, Telegram handles).
2. **Dense Semantic Embedding Generation:** Transforming polymorphic scam texts into 384-dimensional dense vectors to capture underlying intent regardless of minor phrasing variations.
3. **Semantic Similarity & Duplicate Detection:** Sub-10ms nearest neighbor search across historical reports using `pgvector` HNSW index.
4. **Scam Classification & Urgency Quantification:** Multi-category classification and social engineering trigger scoring.
5. **Explainable Composite Risk Scoring:** Synthesizing ML confidence, external threat intelligence, technical indicators, and community consensus into an interpretable 0–100 risk score with human-readable factor attributions.

---

## 2. Machine Learning Architecture Pipeline

```mermaid
flowchart TD
    RawInput["Raw Incident Text / Message\n(SMS, WhatsApp, Email, URL)"] --> TextCleaner["Text Cleaner & Normalizer\n(Unicode, Hinglish slang, Leetspeak)"]
    
    TextCleaner --> Extractor["Regex & NER Indicator Extractor\n(UPIs, URLs, Phones, APKs, Handles)"]
    TextCleaner --> EmbeddingGen["Sentence Transformers\n(all-MiniLM-L6-v2)\n384-dim Dense Vector"]
    TextCleaner --> TriggerDetector["Psychological Trigger Analyzer\n(Authority, Urgency, Fear, Greed)"]
    TextCleaner --> CategoryClassifier["Intent & Category Classifier\n(8-Class Scam Classifier)"]

    Extractor --> IntelLookup["Threat Intel Service\n(VirusTotal, Google SB, WHOIS)"]
    
    EmbeddingGen --> PgVectorSearch[("pgvector HNSW Search\n(Cosine Distance <= 0.30)\nTop-k Similar Historical Reports")]

    PgVectorSearch --> ClusterEngine["Campaign Correlation Engine\n(Bipartite Indicator Graph + Cosine Similarity)"]

    IntelLookup --> RiskEngine["Explainable Composite Risk Scoring Engine"]
    TriggerDetector --> RiskEngine
    CategoryClassifier --> RiskEngine
    PgVectorSearch --> RiskEngine
    ClusterEngine --> RiskEngine

    RiskEngine --> OutputPayload["Explainable Risk Assessment Payload\n• Composite Risk Score (0-100)\n• Risk Verdict & Primary Category\n• Human-Readable Factor Attributions\n• Nearest Historical Report Links\n• Protective Action Recommendations"]
```

---

## 3. Component Details & Methodologies

### 3.1 Text Cleaning & Preprocessing
Scam messages frequently include obfuscation techniques (zero-width spaces, leetspeak, punctuation insertion, random capitalization) to evade simplistic regex matching.

- **Unicode Canonicalization:** Convert Unicode characters to NFKC normalization (replaces lookalike Cyrillic or mathematical symbols with standard ASCII equivalents).
- **Whitespace & Punctuation Stripping:** Remove repeated whitespace and extraneous punctuation while preserving URL and email syntax.
- **Hinglish Normalization:** Normalize common Hindi romanized words frequently found in Indian fraud communications:
  - *"bijli"* / *"power"* $\to$ electricity
  - *"kaat di jayegi"* / *"disconnection"* $\to$ urgent disconnection
  - *"turant call karein"* $\to$ call immediately
  - *"lottery lagi hai"* $\to$ lottery reward

### 3.2 Technical Indicator Extraction Engine
Regular expressions and heuristic validators isolate threat indicators before passing cleaned text to deep models:

| Indicator Type | Regex / Pattern Definition | Normalization Rules |
| :--- | :--- | :--- |
| **UPI VPA** | `[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z]{2,64}` | Lowercase, strip whitespace, validate against 80+ known bank handles (`okaxis`, `okhdfcbank`, `paytm`, `ybl`, `ibl`, etc.) |
| **Indian Phone** | `(?:(?:\+|0{0,2})91[\s-]*)?[6-9]\d{9}` | Canonicalize to E.164 format (`+91XXXXXXXXXX`) |
| **URL / Phishing** | `https?:\/\/(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&//=]*)` | Strip tracking params, lowercase domain, extract base domain |
| **Android APK** | `https?:\/\/.*\.(?:apk|bin)(?:\?.*)?$` | Flag as high-risk dropper indicator |
| **Telegram Handle** | `(?:@|(?:https?:\/\/)?t\.me\/)([a-zA-Z0-9_]{5,32})` | Strip `@` and URL prefix, store handle |

---

### 3.3 Semantic Embeddings & pgvector Nearest Neighbor Search
ScamAlert utilizes the pretrained **`all-MiniLM-L6-v2`** model from Sentence-Transformers:
- **Vector Dimension:** 384 floats.
- **Context Length:** 256 tokens (covers over 99% of SMS, WhatsApp, and email lure texts).
- **Inference Speed:** ~15ms on an Intel i5 / modern x86 CPU without requiring dedicated GPU acceleration.
- **Representation Quality:** Captures conceptual equivalence even when zero vocabulary overlap occurs (e.g., *"Your power is cut tonight at 9"* vs *"Dear consumer, your electricity connection will be suspended today"* yield cosine similarity $\ge 0.89$).

#### Similarity Thresholds:
$$\text{Cosine Similarity } S_c(u, v) = \frac{u \cdot v}{\|u\|_2 \|v\|_2} = 1 - \text{Cosine Distance}(u, v)$$
- **$S_c \ge 0.88$ (Duplicate / Template Match):** The input text is a direct copy or trivial variant of an existing recorded scam incident.
- **$0.72 \le S_c < 0.88$ (Campaign Variant):** The message belongs to the same fraud family or uses a shared playbook.
- **$S_c < 0.72$ (Novel Threat / Distinct Text):** Distinct incident requiring fresh clustering and analysis.

---

### 3.4 Multi-Class Scam Intent Classifier
The classification subsystem predicts the primary fraud typology from 8 distinct classes:
1. `phishing`: Credential harvesting, fake bank portals, SIM swap links.
2. `upi_fraud`: Fake QR codes, money-request traps ("Enter PIN to receive money"), refund fraud.
3. `job_scam`: Part-time YouTube/Telegram rating tasks, data entry deposit traps.
4. `investment_ponzi`: Crypto doubling, high daily return schemes, VIP trading groups.
5. `loan_blackmail`: Illegal micro-lending apps accessing contacts, photo morphing extortion.
6. `tech_support`: Fake customer care numbers for Google Pay/Amazon/Banks, remote desktop screen sharing (AnyDesk, TeamViewer).
7. `lottery_gift`: Kaun Banega Crorepati (KBC) lottery calls, fake e-commerce shopping contests.
8. `electricity_bill`: Threat of immediate power disconnection, fake officer numbers, APK installation.

Architecture: A lightweight linear classifier with softmax over the 384-dimensional embedding vector, fine-tunable on verified community reports.

---

### 3.5 Psychological Trigger & Urgency Scoring
Social engineering attacks exploit predictable human cognitive biases. The urgency model scores four core triggers on a $[0, 100]$ scale:
1. **Urgency / Time Pressure ($U_{time}$):** Detects explicit temporal constraints (*"within 2 hours"*, *"tonight at 9:30 PM"*, *"immediate action required"*).
2. **Authority / Coercion ($U_{auth}$):** Detects impersonation of law enforcement, regulatory bodies, and judiciary (*"CBI"*, *"Cyber Cell"*, *"Police Inspector"*, *"TRAI notice"*, *"RBI guidelines"*).
3. **Loss Aversion / Fear ($U_{fear}$):** Detects threats of loss or punitive action (*"account suspended"*, *"warrant issued"*, *"power cut"*, *"fine imposed"*).
4. **Unrealistic Greed / Gain ($U_{greed}$):** Detects disproportionate rewards (*"earn Rs 5000 per hour"*, *"guaranteed 300% return"*, *"won cash award"*).

$$\text{Urgency Score } U = \min(100, 0.35 \cdot U_{time} + 0.30 \cdot U_{fear} + 0.20 \cdot U_{auth} + 0.15 \cdot U_{greed})$$

---

## 4. Explainable Multi-Factor Composite Risk Engine

Rather than producing an uninterpretable probability, ScamAlert computes a transparent **Composite Risk Score ($R \in [0, 100]$)** composed of five explainable factors:

$$R = \min(100.0, \, w_1 \cdot S_{ML} + w_2 \cdot S_{Intel} + w_3 \cdot S_{IndHistory} + w_4 \cdot U + w_5 \cdot S_{Sim})$$

### Factor Weights:
| Factor | Weight ($w_i$) | Component Source | Description |
| :--- | :--- | :--- | :--- |
| **$S_{ML}$** | 0.25 | Intent & NLP Classifier | Probability of fraud classified by deep embedding model |
| **$S_{Intel}$** | 0.25 | External Threat APIs | VirusTotal, Google Safe Browsing, WHOIS domain age |
| **$S_{IndHistory}$** | 0.20 | Indicator Database | Known fraud appearances of extracted phone/UPI/URL |
| **$S_{Sim}$** | 0.15 | pgvector Nearest Neighbor | Cosine similarity to verified historical community reports |
| **$U$** | 0.15 | Urgency & Trigger Detector | Quantification of psychological coercion and panic triggers |

### Verdict Categories:
- **$R \ge 80.0$ $\implies$ CRITICAL THREAT:** High probability of financial or identity loss. Active scam indicators present.
- **$55.0 \le R < 80.0$ $\implies$ SUSPICIOUS / HIGH RISK:** Significant social engineering patterns or unverified new infrastructure.
- **$30.0 \le R < 55.0$ $\implies$ CAUTION ADVISED:** Unsolicited communication with low-confidence flags.
- **$R < 30.0$ $\implies$ LIKELY BENIGN:** No known threat indicators or scam patterns detected.

---

## 5. Campaign Correlation & Graph Engine

Scammers operate distributed syndicates. A single campaign might employ 50 different burner phone numbers, 10 rotating UPI IDs, and 5 domains.

```mermaid
graph LR
    subgraph Campaign["Coordinated Fraud Campaign #12"]
        R1["Report #1\n(Victim in Mumbai)"]
        R2["Report #2\n(Victim in Pune)"]
        R3["Report #3\n(Victim in Delhi)"]
    end

    U1["UPI: payment@okaxis"]
    P1["Phone: +919876543210"]
    D1["URL: quick-power.in"]

    R1 --> U1
    R1 --> P1
    R2 --> P1
    R2 --> D1
    R3 --> D1
    R3 --> U1
```

### Graph Clustering Algorithm:
1. **Bipartite Graph Construction:** Build an undirected graph $G = (V_R \cup V_I, E)$, where $V_R$ are reports, $V_I$ are indicators, and edges $E$ represent indicator inclusion.
2. **Connected Components / Union-Find:** Traverse the graph to group reports sharing at least one verified indicator into connected subgraphs.
3. **Semantic Edge Augmentation:** If two reports have $S_c \ge 0.85$ and identical categories, insert a weighted semantic similarity edge between them even if their indicators differ.
4. **Campaign Entity Generation:** If a component contains $\ge 3$ reports or accumulated loss $\ge ₹25,000$, elevate the cluster into an official `scam_campaign`.
5. **Cytoscape.js Export:** Serialize the graph structure into nodes (campaigns, reports, indicators) and edges (relations) for interactive frontend canvas inspection.
