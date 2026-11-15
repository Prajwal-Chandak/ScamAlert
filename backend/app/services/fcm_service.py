"""Firebase Cloud Messaging (FCM) integration for push notification dispatches."""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from app.core.config import settings

_fcm_initialized = False
_fcm_error_reason: Optional[str] = None


def initialize_firebase() -> bool:
    """Initialize Firebase Admin SDK using configured service account credentials."""
    global _fcm_initialized, _fcm_error_reason
    if _fcm_initialized:
        return True

    cred_path = settings.FIREBASE_CREDENTIALS_PATH.strip()
    if not cred_path:
        _fcm_error_reason = "FIREBASE_CREDENTIALS_PATH environment variable is not set."
        return False

    resolved_path = Path(cred_path).resolve()
    if not resolved_path.exists():
        _fcm_error_reason = f"Firebase credentials file not found at '{resolved_path}'."
        return False

    try:
        import firebase_admin
        from firebase_admin import credentials

        if not firebase_admin._apps:
            cred = credentials.Certificate(str(resolved_path))
            firebase_admin.initialize_app(cred)
        _fcm_initialized = True
        _fcm_error_reason = None
        return True
    except Exception as e:
        _fcm_error_reason = f"Failed to initialize Firebase app: {str(e)}"
        return False


def is_fcm_configured() -> Tuple[bool, Optional[str]]:
    """Check whether Firebase Cloud Messaging is actively configured with valid credentials."""
    success = initialize_firebase()
    return success, _fcm_error_reason


async def send_device_notification(
    token: str,
    title: str,
    body: str,
    data_payload: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Send push notification to a specific device FCM token."""
    configured, reason = is_fcm_configured()
    if not configured:
        return {
            "success": False,
            "status": "NOT_CONFIGURED",
            "message": f"Push notification skipped: {reason}",
            "token": token,
        }

    try:
        from firebase_admin import messaging

        message = messaging.Message(
            notification=messaging.Notification(
                title=title,
                body=body,
            ),
            data={k: str(v) for k, v in (data_payload or {}).items()},
            token=token,
        )
        msg_id = messaging.send(message)
        return {
            "success": True,
            "status": "DELIVERED",
            "message_id": msg_id,
            "token": token,
        }
    except Exception as e:
        return {
            "success": False,
            "status": "FAILED",
            "message": f"FCM delivery error: {str(e)}",
            "token": token,
        }


async def broadcast_topic_alert(
    topic: str,
    title: str,
    body: str,
    data_payload: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Broadcast an urgent threat advisory to an FCM topic (e.g. 'all_alerts', 'tier1_alerts')."""
    configured, reason = is_fcm_configured()
    clean_topic = topic.replace("/", "_").replace(" ", "_").lower()

    if not configured:
        return {
            "success": False,
            "status": "NOT_CONFIGURED",
            "message": f"Broadcast skipped: {reason}",
            "topic": clean_topic,
        }

    try:
        from firebase_admin import messaging

        message = messaging.Message(
            notification=messaging.Notification(
                title=title,
                body=body,
            ),
            data={k: str(v) for k, v in (data_payload or {}).items()},
            topic=clean_topic,
        )
        msg_id = messaging.send(message)
        return {
            "success": True,
            "status": "BROADCASTED",
            "message_id": msg_id,
            "topic": clean_topic,
        }
    except Exception as e:
        return {
            "success": False,
            "status": "FAILED",
            "message": f"FCM topic broadcast error: {str(e)}",
            "topic": clean_topic,
        }
