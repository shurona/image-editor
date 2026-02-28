import asyncio
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import brightness, images, inpaint
from services.image_utils import PROCESSED_DIR, UPLOAD_DIR

app = FastAPI(title="Image Editor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(images.router)
app.include_router(inpaint.router)
app.include_router(brightness.router)

CLEANUP_INTERVAL = 300  # check every 5 minutes
MAX_AGE_SECONDS = 1800  # 30 minutes


async def cleanup_old_files():
    """Periodically delete processed files older than MAX_AGE_SECONDS."""
    while True:
        await asyncio.sleep(CLEANUP_INTERVAL)
        now = time.time()
        for directory in (UPLOAD_DIR, PROCESSED_DIR):
            for f in directory.iterdir():
                if f.is_file() and (now - f.stat().st_mtime) > MAX_AGE_SECONDS:
                    f.unlink(missing_ok=True)


@app.on_event("startup")
async def startup():
    asyncio.create_task(cleanup_old_files())


@app.get("/api/health")
async def health():
    return {"status": "ok"}
