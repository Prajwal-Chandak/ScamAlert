# ScamAlert: RESTful API Specification (v1)

**System Name:** ScamAlert – Community-Powered Digital Fraud Intelligence & Early Warning System  
**Base URL:** `https://api.scamalert.local/api/v1` (Production: `/api/v1`)  
**Specification Standard:** OpenAPI 3.1.0 / RESTful JSON  
**Error Standard:** RFC 7807 (Problem Details for HTTP APIs)  
**Authentication:** HTTP Bearer JSON Web Token (JWT)  

---

## 1. Global Conventions & Standards

### 1.1 Headers
| Header | Description | Required |
| :--- | :--- | :--- |
| `Authorization` | Bearer token format: `Bearer <jwt_access_token>` | For protected endpoints |
| `Content-Type` | `application/json` | For all POST/PUT/PATCH requests |
| `X-Request-ID` | Client-generated or gateway-assigned UUID for distributed tracing | Optional (Auto-assigned if omitted) |
| `X-Device-Type` | Client platform: `web`, `android`, `ios` | Recommended |

### 1.2 Standard HTTP Status Codes
- `200 OK`: Request succeeded, response body contains resource.
- `201 Created`: Resource created successfully (`Location` header populated where applicable).
- `400 Bad Request`: Validation failure or malformed payload.
- `401 Unauthorized`: Missing or invalid Bearer token.
- `403 Forbidden`: Authenticated user lacks required role/permission.
- `404 Not Found`: Resource does not exist.
- `409 Conflict`: Duplicate entry (e.g. existing email, duplicate indicator).
- `422 Unprocessable Entity`: Semantic validation failed (Pydantic validation error).
- `429 Too Many Requests`: Rate limit threshold exceeded.
- `500 Internal Server Error`: Unhandled server exception.

### 1.3 Standard Error Format (RFC 7807)
```json
{
  "type": "https://errors.scamalert.local/validation-error",
  "title": "Unprocessable Entity",
  "status": 422,
  "detail": "Input validation failed for field 'upi_id'",
  "instance": "/api/v1/reports/submit",
  "timestamp": "2026-11-15T16:50:00Z",
  "errors": [
    {
      "field": "upi_id",
      "message": "Invalid UPI VPA format. Expected user@bank."
    }
  ]
}
```

### 1.4 Standard Pagination Response
```json
{
  "items": [],
  "total": 128,
  "page": 1,
  "size": 20,
  "total_pages": 7,
  "has_next": true,
  "has_prev": false
}
```

---

## 2. Authentication & User Identity (`/api/v1/auth`)

### 2.1 User Registration
- **Endpoint:** `POST /api/v1/auth/register`
- **Auth:** Public
- **Rate Limit:** 5 requests / minute

**Request Payload:**
```json
{
  "email": "citizen@example.com",
  "password": "StrongPassword123!",
  "full_name": "Aarav Sharma",
  "phone_number": "+919876543210"
}
```

**Success Response (`201 Created`):**
```json
{
  "id": "7b0a33cb-bf78-4389-9dbb-866981cf0504",
  "email": "citizen@example.com",
  "full_name": "Aarav Sharma",
  "role": "user",
  "reputation_score": 10,
  "is_verified": false,
  "created_at": "2026-11-15T16:50:00Z"
}
```

---

### 2.2 User Login
- **Endpoint:** `POST /api/v1/auth/login`
- **Auth:** Public
- **Rate Limit:** 10 requests / minute

**Request Payload:**
```json
{
  "email": "citizen@example.com",
  "password": "StrongPassword123!"
}
```

**Success Response (`200 OK`):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "8f3b25f7-33a7-4b77-a841-fcf05c93d9b0",
  "token_type": "bearer",
  "expires_in": 900,
  "user": {
    "id": "7b0a33cb-bf78-4389-9dbb-866981cf0504",
    "email": "citizen@example.com",
    "full_name": "Aarav Sharma",
    "role": "user",
    "reputation_score": 10
  }
}
```

---

### 2.3 Token Refresh
- **Endpoint:** `POST /api/v1/auth/refresh`
- **Auth:** Public (requires valid refresh token)

**Request Payload:**
```json
{
  "refresh_token": "8f3b25f7-33a7-4b77-a841-fcf05c93d9b0"
}
```

**Success Response (`200 OK`):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "e429db97-6a58-48b2-b43e-f24fa1da74d2",
  "token_type": "bearer",
  "expires_in": 900
}
```

---

### 2.4 Current User Profile
- **Endpoint:** `GET /api/v1/auth/me`
- **Auth:** Bearer Token required

**Success Response (`200 OK`):**
```json
{
  "id": "7b0a33cb-bf78-4389-9dbb-866981cf0504",
  "email": "citizen@example.com",
  "full_name": "Aarav Sharma",
  "role": "user",
  "reputation_score": 10,
  "total_reports_submitted": 3,
  "verified_reports_count": 2,
  "created_at": "2026-11-15T16:50:00Z"
}
```

---

## 3. Scam Checker & Explainable Analysis (`/api/v1/checker`)

### 3.1 Multi-Input Scam Analysis
- **Endpoint:** `POST /api/v1/checker/analyze`
- **Auth:** Public (Anonymous) or Authenticated (Enhanced context)
- **Rate Limit:** 20 requests / minute (Anonymous: 10 / min)

**Request Payload:**
```json
{
  "text": "Dear customer, your electricity power will be disconnected tonight at 9:30 PM due to pending bill update. Immediately call electricity officer Sharma at 9876543210 or install update APK from http://quick-power-update.in/bill.apk",
  "extracted_indicators": {
    "phone": "+919876543210",
    "url": "http://quick-power-update.in/bill.apk",
    "upi_id": null
  }
}
```

**Success Response (`200 OK`):**
```json
{
  "risk_score": 94.5,
  "risk_verdict": "CRITICAL_THREAT",
  "primary_category": "electricity_bill",
  "urgency_score": 88.0,
  "confidence": 0.96,
  "indicators_detected": [
    {
      "type": "phone",
      "value": "+919876543210",
      "threat_score": 85.0,
      "previous_reports_count": 14,
      "first_reported": "2026-11-01T10:00:00Z"
    },
    {
      "type": "url",
      "value": "http://quick-power-update.in/bill.apk",
      "threat_score": 98.0,
      "domain_age_days": 3,
      "is_malicious": true,
      "external_provider_matches": ["virustotal", "safebrowsing"]
    }
  ],
  "explainability_factors": [
    {
      "factor": "Malicious Download / Dropper Detected",
      "impact": "+35%",
      "description": "URL links directly to an unverified Android APK package often used as remote access trojan (RAT)."
    },
    {
      "factor": "Urgency & Disconnection Threat",
      "impact": "+25%",
      "description": "Artificial deadline ('tonight at 9:30 PM') matches standard coercive social engineering playbook."
    },
    {
      "factor": "Known Fraudulent Infrastructure",
      "impact": "+20%",
      "description": "Phone number +919876543210 has 14 verified fraud reports filed within the last 14 days."
    },
    {
      "factor": "Newly Registered Suspicious Domain",
      "impact": "+14.5%",
      "description": "Domain 'quick-power-update.in' was registered 3 days ago with privacy-masked WHOIS records."
    }
  ],
  "recommended_actions": [
    "Do NOT download or install the APK application.",
    "Do NOT call the phone number provided in the message.",
    "Pay electricity bills exclusively via official board portals or licensed banking apps.",
    "File an official community report on ScamAlert to warn your neighborhood."
  ],
  "semantic_matches": [
    {
      "report_id": "c13a695b-0149-4b13-9878-18e55e09f53e",
      "title": "Fake Electricity Disconnection SMS with APK link",
      "similarity_score": 0.92,
      "incident_date": "2026-11-12"
    }
  ]
}
```

---

## 4. Community Incident Reporting (`/api/v1/reports`)

### 4.1 Submit Scam Report
- **Endpoint:** `POST /api/v1/reports/submit`
- **Auth:** Optional Bearer Token (Allows anonymous submissions)

**Request Payload:**
```json
{
  "title": "Part-Time YouTube Video Liking Job Scam",
  "raw_content": "Received WhatsApp message from HR recruiter offering Rs. 3,500 daily for liking videos. After paying Rs. 1,000 security fee to UPI ID scammer@okaxis, they removed me from Telegram group.",
  "scam_type": "job_scam",
  "urgency_level": "medium",
  "financial_loss": 1000.00,
  "currency": "INR",
  "incident_date": "2026-11-14",
  "is_anonymous": false,
  "metadata": {
    "channel": "whatsapp",
    "telegram_handle": "@hr_recruiter_vid"
  },
  "indicators": [
    {
      "indicator_type": "upi_id",
      "raw_value": "scammer@okaxis"
    },
    {
      "indicator_type": "telegram_handle",
      "raw_value": "@hr_recruiter_vid"
    }
  ]
}
```

**Success Response (`201 Created`):**
```json
{
  "id": "e44d5678-2234-45aa-bbcc-099123847a11",
  "title": "Part-Time YouTube Video Liking Job Scam",
  "scam_type": "job_scam",
  "status": "submitted",
  "composite_risk_score": 87.0,
  "verification_status": "unverified",
  "associated_campaign_id": "893c5612-4521-4322-8111-9a7711223344",
  "indicators_count": 2,
  "created_at": "2026-11-15T16:51:00Z"
}
```

---

### 4.2 List Reports (Feed & Search)
- **Endpoint:** `GET /api/v1/reports/list`
- **Auth:** Public
- **Query Parameters:**
  - `page` (int, default: 1)
  - `size` (int, default: 20)
  - `scam_type` (string, optional)
  - `status` (string, optional)
  - `min_risk` (float, optional)
  - `search` (string, text query)
  - `sort_by` (`created_at`, `risk_score`, `loss`, default: `created_at`)

**Success Response (`200 OK`):** Standard pagination format with list of report summaries.

---

### 4.3 Report Detail & Threat Context
- **Endpoint:** `GET /api/v1/reports/{id}`
- **Auth:** Public

**Success Response (`200 OK`):**
```json
{
  "id": "e44d5678-2234-45aa-bbcc-099123847a11",
  "title": "Part-Time YouTube Video Liking Job Scam",
  "raw_content": "Received WhatsApp message from HR recruiter offering Rs. 3,500 daily...",
  "scam_type": "job_scam",
  "urgency_level": "medium",
  "financial_loss": 1000.00,
  "currency": "INR",
  "incident_date": "2026-11-14",
  "status": "submitted",
  "composite_risk_score": 87.0,
  "verification_status": "community_confirmed",
  "votes_summary": {
    "confirm_count": 18,
    "false_positive_count": 0,
    "duplicate_count": 2
  },
  "indicators": [
    {
      "id": "993a-indicator-1",
      "type": "upi_id",
      "normalized_value": "scammer@okaxis",
      "threat_score": 88.0,
      "linked_reports_count": 9
    }
  ],
  "associated_campaign": {
    "id": "893c5612-4521-4322-8111-9a7711223344",
    "title": "YouTube Video Liking Task Scam Syndicate",
    "severity": "high"
  },
  "created_at": "2026-11-15T16:51:00Z"
}
```

---

### 4.4 Community Vote / Verification
- **Endpoint:** `POST /api/v1/reports/{id}/vote`
- **Auth:** Bearer Token required
- **Rate Limit:** 30 requests / minute

**Request Payload:**
```json
{
  "vote_type": "confirm_scam",
  "comment": "Received the exact same Telegram link yesterday from another burner number."
}
```

**Success Response (`200 OK`):**
```json
{
  "message": "Vote recorded successfully",
  "updated_confirm_count": 19,
  "updated_reputation": 12
}
```

---

## 5. Threat Intelligence & Campaigns (`/api/v1/campaigns` & `/api/v1/threat-intel`)

### 5.1 List Coordinated Campaigns
- **Endpoint:** `GET /api/v1/campaigns/list`
- **Auth:** Public
- **Query Parameters:** `status`, `severity`, `category`, `page`, `size`

---

### 5.2 Campaign Network Graph Data (Cytoscape.js Format)
- **Endpoint:** `GET /api/v1/campaigns/{id}/graph`
- **Auth:** Public

**Success Response (`200 OK`):**
```json
{
  "campaign_id": "893c5612-4521-4322-8111-9a7711223344",
  "elements": {
    "nodes": [
      {
        "data": {
          "id": "camp-893c",
          "label": "YouTube Liking Task Syndicate",
          "type": "campaign",
          "severity": "high"
        }
      },
      {
        "data": {
          "id": "ind-upi-scammer-okaxis",
          "label": "scammer@okaxis",
          "type": "upi_id",
          "threat_score": 88.0
        }
      },
      {
        "data": {
          "id": "ind-phone-9876543210",
          "label": "+919876543210",
          "type": "phone",
          "threat_score": 85.0
        }
      },
      {
        "data": {
          "id": "rep-e44d",
          "label": "Report #e44d (Loss: ₹1000)",
          "type": "report",
          "risk": 87.0
        }
      }
    ],
    "edges": [
      {
        "data": {
          "id": "edge-1",
          "source": "camp-893c",
          "target": "rep-e44d",
          "relation": "includes_report"
        }
      },
      {
        "data": {
          "id": "edge-2",
          "source": "rep-e44d",
          "target": "ind-upi-scammer-okaxis",
          "relation": "contains_indicator"
        }
      },
      {
        "data": {
          "id": "edge-3",
          "source": "rep-e44d",
          "target": "ind-phone-9876543210",
          "relation": "contains_indicator"
        }
      }
    ]
  }
}
```

---

### 5.3 Indicator Quick Lookup
- **Endpoint:** `GET /api/v1/threat-intel/indicators/search`
- **Auth:** Public
- **Query Parameters:** `q` (e.g. `scammer@okaxis` or `+919876543210`)

---

### 5.4 Overview & Temporal Analytics (Recharts Format)
- **Endpoint:** `GET /api/v1/threat-intel/analytics/overview`
- **Auth:** Public

**Success Response (`200 OK`):**
```json
{
  "summary": {
    "total_reports": 1420,
    "active_campaigns": 38,
    "total_financial_loss_reported": 18450000.00,
    "scams_prevented_estimate": 8920
  },
  "category_breakdown": [
    { "category": "upi_fraud", "count": 520, "percentage": 36.6 },
    { "category": "job_scam", "count": 340, "percentage": 23.9 },
    { "category": "electricity_bill", "count": 260, "percentage": 18.3 },
    { "category": "phishing", "count": 180, "percentage": 12.7 },
    { "category": "loan_blackmail", "count": 120, "percentage": 8.5 }
  ],
  "monthly_trends": [
    { "month": "2026-06", "reports": 110, "loss": 1200000 },
    { "month": "2026-07", "reports": 190, "loss": 2100000 },
    { "month": "2026-08", "reports": 280, "loss": 3400000 },
    { "month": "2026-09", "reports": 390, "loss": 5100000 },
    { "month": "2026-10", "reports": 450, "loss": 6650000 }
  ]
}
```

---

## 6. Community Alerts & Early Warning (`/api/v1/alerts`)

### 6.1 Active Early Warning Alerts
- **Endpoint:** `GET /api/v1/alerts/feed`
- **Auth:** Public
- **Query Parameters:** `region`, `category`

---

### 6.2 Subscribe FCM Device Token
- **Endpoint:** `POST /api/v1/alerts/subscribe`
- **Auth:** Optional Bearer Token

**Request Payload:**
```json
{
  "fcm_token": "dK_3f92Jld0:APA91bFw...",
  "device_type": "android",
  "region": "Maharashtra",
  "categories": ["electricity_bill", "upi_fraud"]
}
```

**Success Response (`200 OK`):**
```json
{
  "message": "FCM device registered successfully",
  "subscription_id": "673f4412-8877-44aa-9911-33221100aaee"
}
```

---

## 7. Moderation & Administration (`/api/v1/moderation` & `/api/v1/admin`)

### 7.1 Moderation Triage Queue
- **Endpoint:** `GET /api/v1/moderation/queue`
- **Auth:** Bearer Token (Roles: `moderator`, `admin`)
- **Query Parameters:** `status` (default: `unverified`), `min_risk`, `page`, `size`

---

### 7.2 Submit Moderator Review
- **Endpoint:** `POST /api/v1/moderation/review`
- **Auth:** Bearer Token (Roles: `moderator`, `admin`)

**Request Payload:**
```json
{
  "report_id": "e44d5678-2234-45aa-bbcc-099123847a11",
  "decision": "verified_scam",
  "assigned_campaign_id": "893c5612-4521-4322-8111-9a7711223344",
  "notes": "Verified against known FIR data. UPI VPA confirmed belonging to active mule account.",
  "trigger_broadcast": true
}
```

**Success Response (`200 OK`):**
```json
{
  "message": "Report reviewed and status updated to 'mod_verified'",
  "audit_log_id": "0101beef-9922-4411-8899-776655443322"
}
```

---

### 7.3 System Audit Logs
- **Endpoint:** `GET /api/v1/admin/audit-logs`
- **Auth:** Bearer Token (Role: `admin`)
- **Query Parameters:** `actor_id`, `action`, `from_date`, `to_date`, `page`, `size`
