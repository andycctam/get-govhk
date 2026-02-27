# app/api.py
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path

router = APIRouter()

@router.get("/feed/{category}.xml")
async def rss_feed(category: str):
    rss_path = Path(__file__).parents[1] / "data" / "rss" / f"{category}.xml"
    if not rss_path.is_file():
        raise HTTPException(status_code=404, detail="RSS feed not found")
    return FileResponse(rss_path, media_type="application/rss+xml")
