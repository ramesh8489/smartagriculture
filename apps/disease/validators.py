import os
from django.core.exceptions import ValidationError
from PIL import Image

MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_PIL_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_leaf_image(file):
    """
    Validates that the uploaded file:
    1. Does not exceed 5 MB in size.
    2. Has an allowed image extension (.jpg, .jpeg, .png, .webp).
    3. Is a genuine, readable image file (verified via Pillow).
    """
    # 1. File size check
    if file.size > MAX_UPLOAD_SIZE_BYTES:
        max_mb = MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)
        raise ValidationError(f"Image file size cannot exceed {max_mb} MB. Uploaded size is {file.size / (1024 * 1024):.1f} MB.")

    # 2. Extension check
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(
            f"Unsupported file format '{ext}'. Allowed formats are: JPG, JPEG, PNG, WEBP."
        )

    # 3. Pillow content verification (deep integrity inspection)
    try:
        # Save position in case of in-memory or temporary file
        file.seek(0)
        img = Image.open(file)
        img.verify()
        
        # Verify format matches allowed image types
        if img.format not in ALLOWED_PIL_FORMATS:
            raise ValidationError(f"Invalid image format: '{img.format}'. Allowed formats are JPEG, PNG, WEBP.")
    except Exception as e:
        if isinstance(e, ValidationError):
            raise
        raise ValidationError("Corrupt or invalid image file. Please upload a clear photo of the plant leaf.")
    finally:
        # Reset file pointer so Django can save it to storage
        file.seek(0)
