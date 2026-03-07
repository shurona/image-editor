import uuid
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
PROCESSED_DIR = Path(__file__).resolve().parent.parent / "processed"

UPLOAD_DIR.mkdir(exist_ok=True)
PROCESSED_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB

ALLOWED_MAGIC = {
    b"\xff\xd8\xff": "jpeg",
    b"\x89PNG\r\n\x1a\n": "png",
    b"GIF87a": "gif",
    b"GIF89a": "gif",
    b"RIFF": "webp",
}


def validate_image_magic(data: bytes) -> str | None:
    """Check file header magic bytes. Returns format name or None."""
    for magic, fmt in ALLOWED_MAGIC.items():
        if data[: len(magic)] == magic:
            return fmt
    return None


def safe_path(base: Path, filename: str) -> Path:
    """Resolve path and ensure it stays within base directory."""
    resolved = (base / filename).resolve()
    if not str(resolved).startswith(str(base.resolve())):
        raise ValueError("Path traversal detected")
    return resolved


def generate_filename(extension: str = "jpg") -> str:
    return f"{uuid.uuid4().hex}.{extension}"


def find_image(image_id: str) -> Path | None:
    """Find an image by ID, searching uploads first then processed."""
    for directory in (UPLOAD_DIR, PROCESSED_DIR):
        matches = list(directory.glob(f"{image_id}.*"))
        if matches:
            return safe_path(directory, matches[0].name)
    return None


def read_image_from_path(path: Path) -> np.ndarray:
    """Read image file as BGR numpy array via Pillow."""
    import cv2

    img = Image.open(path)
    img = img.convert("RGB")
    arr = np.array(img)
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)


def save_image_to_path(image: np.ndarray, path: Path, quality: int = 95) -> None:
    """Save BGR numpy array to file via Pillow."""
    import cv2

    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(rgb)
    ext = path.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        pil_img.save(path, "JPEG", quality=quality)
    elif ext == ".png":
        pil_img.save(path, "PNG")
    else:
        pil_img.save(path, quality=quality)
