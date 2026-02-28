from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from services.brightness_service import adjust_brightness
from services.image_utils import (
    PROCESSED_DIR,
    UPLOAD_DIR,
    generate_filename,
    read_image_from_path,
    safe_path,
    save_image_to_path,
)

router = APIRouter(prefix="/api/brightness", tags=["brightness"])


class BrightnessRequest(BaseModel):
    factor: float = Field(default=1.0, ge=0.2, le=3.0)


@router.post("/{image_id}")
async def adjust(image_id: str, request: BrightnessRequest):
    """Adjust image brightness using HSV color space."""
    matches = list(UPLOAD_DIR.glob(f"{image_id}.*"))
    if not matches:
        raise HTTPException(status_code=404, detail="Image not found")

    filepath = safe_path(UPLOAD_DIR, matches[0].name)
    image = read_image_from_path(filepath)
    result = adjust_brightness(image, request.factor)

    ext = matches[0].suffix.lstrip(".")
    out_filename = generate_filename(ext)
    out_path = safe_path(PROCESSED_DIR, out_filename)
    save_image_to_path(result, out_path)

    result_id = out_path.stem
    return {"image_id": result_id, "filename": out_filename}
