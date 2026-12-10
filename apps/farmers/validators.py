import os
import uuid
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from PIL import Image

MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_PIL_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_profile_photo(file):
    """
    Validates user profile photos:
    1. Size limit (max 5 MB).
    2. Extension whitelist (JPG, JPEG, PNG, WEBP).
    3. Deep Pillow image verification to prevent malicious file execution.
    """
    if not file:
        return

    # 1. Size check
    if hasattr(file, "size") and file.size > MAX_UPLOAD_SIZE_BYTES:
        max_mb = MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)
        raise ValidationError(
            f"Profile photo cannot exceed {max_mb} MB. Uploaded size is {file.size / (1024 * 1024):.1f} MB."
        )

    # 2. Extension check
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(
            f"Unsupported file format '{ext}'. Allowed image formats are: JPG, JPEG, PNG, WEBP."
        )

    # 3. Pillow content verification
    try:
        file.seek(0)
        img = Image.open(file)
        img.verify()
        if img.format not in ALLOWED_PIL_FORMATS:
            raise ValidationError(f"Invalid image format: '{img.format}'. Allowed formats: JPEG, PNG, WEBP.")
    except Exception as e:
        if isinstance(e, ValidationError):
            raise
        raise ValidationError("Invalid or corrupted image file. Please upload a genuine photo.")
    finally:
        file.seek(0)


def safe_profile_photo_upload_path(instance, filename):
    """
    Sanitizes upload filename to prevent path traversal and collision.
    Format: profile_photos/{username}_{uuid[:8]}.{ext}
    """
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        ext = ".jpg"
    safe_name = slugify(instance.username or "user")
    unique_suffix = uuid.uuid4().hex[:8]
    return f"profile_photos/{safe_name}_{unique_suffix}{ext}"
