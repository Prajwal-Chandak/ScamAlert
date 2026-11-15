"""Secure file storage and upload validation for evidence and screenshots."""

import os
import uuid
from pathlib import Path
from typing import Tuple
from fastapi import UploadFile, status
from app.core.config import settings
from app.core.exceptions import ScamAlertException

# Allowed image MIME types and signature magic bytes
ALLOWED_MIME_TYPES = {
    "image/jpeg": [b"\xff\xd8\xff"],
    "image/png": [b"\x89PNG\r\n\x1a\n"],
    "image/webp": [b"RIFF"],
}


async def validate_and_save_upload(
    file: UploadFile,
    subfolder: str = "screenshots",
) -> Tuple[str, str]:
    """Validate uploaded file for size, MIME type, and magic bytes, then securely store it.

    Returns:
        Tuple[str, str]: (relative_file_path, original_filename)
    """
    if not file.filename:
        raise ScamAlertException(
            detail="File upload must include a filename.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_type="invalid_file",
        )

    # 1. Content-Type Header check
    content_type = file.content_type or ""
    if content_type not in ALLOWED_MIME_TYPES:
        raise ScamAlertException(
            detail=(
                f"Unsupported file type '{content_type}'. Allowed formats: "
                f"{', '.join(ALLOWED_MIME_TYPES.keys())}"
            ),
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            error_type="unsupported_media_type",
        )

    # 2. Read contents and check file size limit
    contents = await file.read()
    if len(contents) > settings.MAX_UPLOAD_SIZE_BYTES:
        raise ScamAlertException(
            detail=(
                f"File size exceeds maximum allowed threshold of "
                f"{settings.MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)} MB."
            ),
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            error_type="file_too_large",
        )

    # 3. Magic Bytes verification
    header = contents[:16]
    valid_magic = any(header.startswith(magic) for magic in ALLOWED_MIME_TYPES[content_type])
    if not valid_magic:
        raise ScamAlertException(
            detail="File content does not match the claimed MIME type header.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_type="corrupt_or_spoofed_file",
        )

    # 4. Generate secure random filename
    ext = Path(file.filename).suffix.lower()
    if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
        ext = ".png" if content_type == "image/png" else ".jpg"

    safe_name = f"{uuid.uuid4().hex}{ext}"
    target_dir = Path(settings.UPLOAD_DIR) / subfolder
    target_dir.mkdir(parents=True, exist_ok=True)

    file_path = target_dir / safe_name
    with open(file_path, "wb") as f:
        f.write(contents)

    relative_path = f"/{settings.UPLOAD_DIR}/{subfolder}/{safe_name}".replace("\\", "/")
    return relative_path, file.filename
