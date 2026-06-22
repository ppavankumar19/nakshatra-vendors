from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.scraper import scraper_instance

router = APIRouter(prefix="/api/scraper", tags=["scraper"])


class StartRequest(BaseModel):
    cities: Optional[list[str]] = None
    categories: Optional[list[str]] = None


@router.get("/status")
def get_status():
    return scraper_instance.get_status()


@router.post("/start")
async def start_scraper(body: StartRequest = StartRequest()):
    if scraper_instance.status.state == "running":
        raise HTTPException(status_code=409, detail="Scraper is already running")
    await scraper_instance.start(cities=body.cities, categories=body.categories)
    return {"message": "Scraper started", "status": scraper_instance.get_status()}


@router.post("/stop")
def stop_scraper():
    if scraper_instance.status.state != "running":
        raise HTTPException(status_code=409, detail="Scraper is not running")
    scraper_instance.stop()
    return {"message": "Scraper stopping", "status": scraper_instance.get_status()}
