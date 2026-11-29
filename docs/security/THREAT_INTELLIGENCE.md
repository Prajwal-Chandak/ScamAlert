# Threat Intelligence Integration

ScamAlert enriches suspicious URLs, phones, and UPI handles with external feeds while defending the backend against Server-Side Request Forgery (SSRF) and API outage cascades.

## 1. Google Safe Browsing Lookup API v4
- **Endpoint:** `https://safebrowsing.googleapis.com/v4/threatMatches:find`
- **Configuration:** `GOOGLE_SAFE_BROWSING_API_KEY` in `backend/.env` (or runtime environment).
- **Threat Types Checked:** `MALWARE`, `SOCIAL_ENGINEERING`, `UNWANTED_SOFTWARE`, `POTENTIALLY_HARMFUL_APPLICATION`.
- **Verified Behavior:** Confirmed `HTTP 200 OK` returning `SOCIAL_ENGINEERING` match against Safe Browsing test vectors when the key is set.
- **Note on v5:** Safe Browsing v5 requires protobuf encoding and rejects JSON REST requests; ScamAlert deliberately targets the stable REST JSON v4 endpoint.

## 2. abuse.ch URLhaus API v1
- **Endpoint:** `https://urlhaus-api.abuse.ch/v1/url/`
- **Configuration:** `URLHAUS_AUTH_KEY` header (`Auth-Key`). Note that abuse.ch enforces mandatory `Auth-Key` registration; without a key, the endpoint returns `HTTP 401 Unauthorized`.
- **Graceful Degradation:** ScamAlert detects HTTP `401`/`403` and classifies the lookup explicitly as `AUTH_REQUIRED` rather than silently reporting a clean verdict (`CLEAN`). Evidence completeness metrics on the frontend reflect this honestly.

## 3. SSRF & Input Normalization Defenses
Before any external URL inspection (`backend/app/services/analysis_service.py` & schema validators):
- Only `http://` and `https://` schemes are accepted.
- Loopback (`127.0.0.1`, `localhost`, `::1`), link-local metadata endpoints (`169.254.169.254`), and RFC1918 private network blocks (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`) are rejected with `HTTP 422`.
- URLs and UPI IDs are normalized (lowercase host, defanged variants normalized, whitespace stripped) before indicator correlation.
