# Firebase Cloud Messaging (FCM) Setup Guide

ScamAlert uses Firebase Admin SDK on the FastAPI backend (`backend/app/services/fcm_service.py`) to dispatch push notifications when moderators publish verified Early Warning bulletins (`lifecycle_status == "published"`).

## 1. Backend Credentials (Firebase Admin SDK)
1. Open [Firebase Console](https://console.firebase.google.com/) -> Project Settings -> **Service accounts**.
2. Click **Generate new private key** and download the JSON file.
3. Save locally as `backend/firebase-key.json` OR paste its raw content into the `FIREBASE_CREDENTIALS_JSON` environment variable in production (Render/Railway/Docker).
4. **Never commit `firebase-key.json` to Git** (already excluded in `.gitignore` and `backend/.dockerignore`).
5. Verify backend readiness via `GET /api/v1/admin/providers-health` (`firebase_fcm.configured: true`).

## 2. Notification Filtering & Preference Matching
Before dispatching pushes, `backend/app/services/alert_service.py` checks each user's `user_preferences`:
- `notify_push` must be enabled.
- `preferred_region` matches `"ALL"`, `"National"`, or the alert's `target_region`.
- `subscribed_categories` matches alert `category` or `"general"`.
- `min_severity` threshold is satisfied (`informational` < `advisory` < `elevated_risk` < `high_risk` < `critical_verified_threat`).
- **Quiet Hours:** Current UTC hour is checked against `quiet_hours_start` / `quiet_hours_end`; **`critical_verified_threat` bypasses quiet hours** for urgent life-safety/financial threats.
- Unregistered / invalid tokens reported by Firebase (`UnregisteredError`) are automatically deactivated (`is_active = False`).

## 3. Android App Client Push Reception (`google-services.json`)
Because repository security excludes private Firebase mobile keys by default:
1. Register Android package `com.scamalert.app` in Firebase Console.
2. Download `google-services.json` and place it at `mobile/android/app/google-services.json` when building signed production push-enabled releases.
3. The notification icon uses monochrome vector drawable `ic_stat_scamalert.xml` cleanly styled in `#14B8A6`.
