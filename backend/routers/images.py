from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile
from fastapi.responses import FileResponse

from services.image_utils import (
    MAX_FILE_SIZE,
    PROCESSED_DIR,
    UPLOAD_DIR,
    generate_filename,
    safe_path,
    validate_image_magic,
)

router = APIRouter(prefix="/api/images", tags=["images"])


@router.post("/upload")
async def upload_image(file: UploadFile):
    """Upload an image file. Returns the generated image ID."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    data = await file.read()
    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File size exceeds 20MB limit")

    fmt = validate_image_magic(data)
    if fmt is None:
        raise HTTPException(status_code=400, detail="Invalid image format")

    ext = "jpg" if fmt == "jpeg" else fmt
    filename = generate_filename(ext)
    filepath = safe_path(UPLOAD_DIR, filename)
    filepath.write_bytes(data)

    image_id = Path(filename).stem
    return {"image_id": image_id, "filename": filename}


@router.get("/{image_id}")
async def get_image(image_id: str):
    """Serve an uploaded image by its ID."""
    matches = list(UPLOAD_DIR.glob(f"{image_id}.*"))
    if not matches:
        raise HTTPException(status_code=404, detail="Image not found")
    filepath = safe_path(UPLOAD_DIR, matches[0].name)
    return FileResponse(filepath)


@router.get("/processed/{image_id}")
async def get_processed_image(image_id: str):
    """Serve a processed image by its ID."""
    matches = list(PROCESSED_DIR.glob(f"{image_id}.*"))
    if not matches:
        raise HTTPException(status_code=404, detail="Processed image not found")
    filepath = safe_path(PROCESSED_DIR, matches[0].name)
    return FileResponse(filepath)
