from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from services.image_utils import (
    PROCESSED_DIR,
    UPLOAD_DIR,
    generate_filename,
    read_image_from_path,
    safe_path,
    save_image_to_path,
)
from services.inpaint_service import inpaint_image

router = APIRouter(prefix="/api/inpaint", tags=["inpaint"])


class Selection(BaseModel):
    x: float
    y: float
    width: float
    height: float


class InpaintRequest(BaseModel):
    selections: list[Selection] = Field(..., min_length=1)
    inpaint_radius: int = Field(default=5, ge=1, le=20)
    algorithm: str = Field(default="telea", pattern="^(telea|ns)$")


@router.post("/{image_id}")
async def inpaint(image_id: str, request: InpaintRequest):
    """Apply inpainting to remove text/objects from selected regions."""
    matches = list(UPLOAD_DIR.glob(f"{image_id}.*"))
    if not matches:
        raise HTTPException(status_code=404, detail="Image not found")

    filepath = safe_path(UPLOAD_DIR, matches[0].name)
    image = read_image_from_path(filepath)

    selections = [s.model_dump() for s in request.selections]
    result = inpaint_image(
        image,
        selections,
        inpaint_radius=request.inpaint_radius,
        algorithm=request.algorithm,
    )

    ext = matches[0].suffix.lstrip(".")
    out_filename = generate_filename(ext)
    out_path = safe_path(PROCESSED_DIR, out_filename)
    save_image_to_path(result, out_path)

    result_id = out_path.stem
    return {"image_id": result_id, "filename": out_filename}
