# Security & Privacy Architecture

## 1. Authentication & Role-Based Access Control (RBAC)
- Passwords hashed using `bcrypt` via `passlib`.
- Stateless JWT access tokens (`role`: `user`, `moderator`, `admin`) plus persisted revocable refresh tokens.
- Administrative routes (`/admin/*`), moderation triage, campaign association approval (`/campaigns/associations/proposed`, `.../approve`, `.../reject`), surge alert proposals, and alert lifecycle transitions enforce `require_moderator` / `require_admin` dependencies and reject standard citizens with `HTTP 403 Forbidden`.

## 2. SSRF & Upload Hardening
- URL analyzer blocks private/internal IPs and non-HTTP(S) schemes before calling external services.
- Screenshot analysis (`/api/v1/analysis/screenshot`) validates MIME/file signature, enforces size limits, executes local Tesseract OCR in isolated temp files when available, and returns honest `INCONCLUSIVE` when OCR is absent.

## 3. Secrets & Credential Exclusion
- `.gitignore` excludes `.env`, `firebase-key.json`, `*firebase-adminsdk*.json`, `google-services.json`, `*.jks`, `*.keystore`, `*.db`, and `backend/.dockerignore` keeps local credentials out of Docker image layers.
- Never commit private API keys or Firebase Admin private keys to version control; supply secrets at deploy time via host environment variables or GitHub Actions Secrets (`API_BASE_URL`).

## 4. Data Minimization & User Rights
- Users can lodge anonymous incident reports (`is_anonymous=True`) while retaining duplicate-prevention hashes internally.
- `DELETE /api/v1/auth/account` enables citizens to remove their account session data, and `DELETE /api/v1/alerts/devices/{fcm_token}` lets users revoke push tokens at any time.
- **Official Emergency Guidance Disclaimer:** ScamAlert is an independent community intelligence platform (not a government or police portal) and directs active fraud victims in India to call **1930** and file official complaints at **`cybercrime.gov.in`**.
