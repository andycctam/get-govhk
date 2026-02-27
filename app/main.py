# app/main.py
import uvicorn
from fastapi import FastAPI, Response, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path

from .api import router as api_router

app = FastAPI(title="Hong Kong Gazette RSS Reader")

app.include_router(api_router)

# Root endpoint
@app.get("/")
async def root():
    return {"message": "Welcome to the Hong Kong Gazette RSS Reader API"}

# Serve RSS files directly (fallback if not using router)
@app.get("/feed/{category}.xml")
async def get_rss(category: str):
    rss_path = Path(__file__).parents[1] / "data" / "rss" / f"{category}.xml"
    if not rss_path.is_file():
        raise HTTPException(status_code=404, detail="RSS feed not found")
    return FileResponse(rss_path, media_type="application/rss+xml")

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
