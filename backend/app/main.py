import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.database import engine, Base
from app.routes import categories, vendors, scraper

FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Nakshatra Vendor Directory", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(categories.router)
app.include_router(vendors.router)
app.include_router(scraper.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.get("/api/stats")
def get_stats():
    from sqlalchemy import func, distinct
    from app.database import SessionLocal
    from app.models import Vendor, BusinessType

    db = SessionLocal()
    try:
        return {
            "total_vendors": db.query(Vendor).count(),
            "total_categories": db.query(BusinessType).count(),
            "total_cities": db.query(func.count(distinct(Vendor.location))).scalar() or 0,
        }
    finally:
        db.close()


if FRONTEND_DIR.is_dir():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="static")

    @app.get("/{full_path:path}")
    async def serve_frontend(request: Request, full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        file_path = FRONTEND_DIR / full_path
        if full_path and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(FRONTEND_DIR / "index.html")
