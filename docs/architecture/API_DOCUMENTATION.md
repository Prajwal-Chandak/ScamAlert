# API Documentation (`/api/v1`)

Interactive OpenAPI/Swagger UI is automatically served at `/docs` and ReDoc at `/redoc` when running the FastAPI server.

## 1. Health & Public Telemetry
- `GET /api/v1/health` — Backend heartbeat and DB check
- `GET /api/v1/telemetry/public` — Live public landing counts (`total_reports`, `total_indicators`, `active_campaigns`, `published_alerts`, `reported_financial_loss`, verified UCI & multiclass ML metrics)

## 2. Authentication & Account Lifecycle
- `POST /api/v1/auth/register` — Register citizen account (JWT access + refresh issued)
- `POST /api/v1/auth/login` — Authenticate and issue JWT tokens
- `POST /api/v1/auth/refresh` — Rotate refresh token
- `GET /api/v1/auth/me` — Current user profile
- `DELETE /api/v1/auth/account` — Account deletion / scrubbing
- `POST /api/v1/auth/forgot-password` & `POST /api/v1/auth/reset-password`

## 3. Threat Analysis Engine
Accepts canonical (`message`, `url`, `phone`) and frontend-friendly (`message_text`, `target_url`, `phone_number`) payload keys via Pydantic `AliasChoices`.
- `POST /api/v1/analysis/message` — NLP + Heuristic + Semantic risk analysis
- `POST /api/v1/analysis/url` — SSRF-protected URL analysis + Google Safe Browsing & URLhaus checks
- `POST /api/v1/analysis/phone` — Phone indicator & community match analysis
- `POST /api/v1/analysis/screenshot` — Real Tesseract OCR extraction (or explicit `INCONCLUSIVE` if OCR unavailable) + text scoring
- `GET /api/v1/analysis/{analysis_id}` — Fetch prior analysis record

## 4. Incident Reports & Moderator Triage
- `POST /api/v1/reports` — Lodge fraud incident (normalized indicator extraction + async correlation trigger)
- `GET /api/v1/reports` & `GET /api/v1/reports/{id}` — Paginated listing and detail view
- `POST /api/v1/reports/{id}/feedback` — Community feedback

## 5. Campaigns & Human-in-the-Loop Graph
- `GET /api/v1/campaigns` & `GET /api/v1/campaigns/{id}`
- `GET /api/v1/campaigns/{id}/graph` — Cytoscape-compatible node/edge intelligence graph
- `GET /api/v1/campaigns/associations/proposed` (*Moderator/Admin*) — Pending automated report links
- `POST /api/v1/campaigns/{id}/reports/{report_id}/approve` & `.../reject` (*Moderator/Admin*)

## 6. Stage 7 Early Warning, Lifecycle & Real-Time Alerts
- `GET /api/v1/alerts` — Public active published alerts (region & category filters)
- `GET /api/v1/alerts/stream` — Live Server-Sent Events (`text/event-stream`) feed for published/updated alerts & surges
- `POST /api/v1/alerts` (*Moderator/Admin*) — Direct alert creation (supports lifecycle status, severity, recommended actions)
- `GET /api/v1/alerts/surges` (*Moderator/Admin*) — Velocity ratio & recurring IOC surge analysis
- `POST /api/v1/alerts/surges/propose` (*Moderator/Admin*) — Propose duplicate-suppressed `pending_verification` candidate alerts
- `GET /api/v1/alerts/management` (*Moderator/Admin*) — Full alert lifecycle queue
- `PATCH /api/v1/alerts/{id}/lifecycle` (*Moderator/Admin*) — Transition (`approved`, `published`, `updated`, `expired`, `withdrawn`) with audit logging & FCM dispatch
- `GET /api/v1/alerts/delivery-stats` (*Moderator/Admin*) — Alert, notification, and active FCM token metrics
- `POST /api/v1/alerts/devices` & `DELETE /api/v1/alerts/devices/{fcm_token}` — Register / unregister FCM device tokens
- `GET /api/v1/alerts/notifications` & `PATCH /api/v1/notifications/{id}/read`

## 7. Preferences & Administration
- `GET /api/v1/users/profile`, `GET /api/v1/users/preferences`, `PATCH /api/v1/users/preferences` (supports `min_severity`, `quiet_hours_start`, `quiet_hours_end`, `subscribed_categories`, `preferred_region`)
- `GET /api/v1/admin/overview`, `GET /api/v1/admin/analytics`, `GET /api/v1/admin/reports`, `PATCH /api/v1/admin/reports/{id}/moderate`
- `GET /api/v1/admin/ml-evaluation` & `GET /api/v1/admin/providers-health` (*Moderator/Admin*)
