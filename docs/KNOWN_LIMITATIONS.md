# Known Limitations & Honest Engineering Disclosure

1. **Indian Synthetic Multiclass Corpus Size (`n = 220`):** The 7-class Indian scam classifier (`ScamAlert-LogReg-Ensemble-v2.1`) is trained on 220 deduplicated curated examples (`176` train / `44` test, 93.18% holdout / 90.94% 5-fold CV). It is kept strictly separate from the 5,105-message real-world UCI SMS Spam Collection benchmark (98.96% test accuracy) and serves alongside heuristic rules and embeddings rather than claiming large-scale production corpus coverage.
2. **External Provider Keys:**
   - Google Safe Browsing v4 was verified live (`HTTP 200 OK`, `SOCIAL_ENGINEERING` test match) when `GOOGLE_SAFE_BROWSING_API_KEY` is provided.
   - abuse.ch URLhaus requires a free registered `URLHAUS_AUTH_KEY`; without it, URLhaus responds `HTTP 401 AUTH_REQUIRED` and ScamAlert displays reduced evidence coverage rather than faking a `CLEAN` lookup.
3. **Screenshot OCR Dependency:** Screenshot upload requires the `tesseract` binary on the backend host (`backend/Dockerfile` installs `tesseract-ocr`). Hosts lacking Tesseract cleanly return `INCONCLUSIVE` (`OCR_UNAVAILABLE`) instead of dummy scores.
4. **Local Flutter Toolchain:** This Windows workstation does not have Flutter SDK / Android SDK installed locally; Dart files passed automated 38-file structural/import/delimiter verification cleanly, while full Gradle APK compilation runs inside `.github/workflows/build-apk.yml`.
5. **Mobile Firebase Client Config:** Backend Firebase Admin push readiness was verified locally (`is_fcm_configured() -> True`), while client `google-services.json` and Android signing keystores remain out of source control for security.
6. **Non-Government Status:** ScamAlert provides early warning decision support only; official legal/banking freezes require contacting **1930** and **`cybercrime.gov.in`**.
