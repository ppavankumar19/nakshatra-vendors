"""Scraper engine: orchestrates scraping, saves to DB, tracks status."""

import asyncio
import logging
import random
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import httpx

from app.database import SessionLocal
from app.models import BusinessType, Vendor
from app.scraper.config import (
    CATEGORY_SEARCH_MAP,
    TARGET_CITIES,
    MIN_DELAY,
    MAX_DELAY,
)
from app.scraper.sources import (
    ScrapedVendor,
    scrape_sulekha,
    scrape_yellowpages,
    scrape_indiamart,
)
from app.scraper import llm_source

logger = logging.getLogger("scraper.engine")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")


@dataclass
class ScraperStatus:
    state: str = "idle"  # idle | running | stopping | completed | error
    progress: float = 0.0
    total_tasks: int = 0
    completed_tasks: int = 0
    vendors_found: int = 0
    vendors_saved: int = 0
    vendors_skipped: int = 0
    errors: list[str] = field(default_factory=list)
    started_at: Optional[str] = None
    finished_at: Optional[str] = None
    current_task: str = ""


class VendorScraper:
    def __init__(self):
        self.status = ScraperStatus()
        self._stop_flag = False
        self._task: Optional[asyncio.Task] = None

    async def start(
        self,
        cities: Optional[list[str]] = None,
        categories: Optional[list[str]] = None,
    ):
        if self.status.state == "running":
            raise RuntimeError("Scraper is already running")

        self._stop_flag = False
        self.status = ScraperStatus(
            state="running",
            started_at=datetime.now().isoformat(),
        )
        self._task = asyncio.create_task(self._run(cities, categories))

    def stop(self):
        if self.status.state != "running":
            return
        self._stop_flag = True
        self.status.state = "stopping"

    def get_status(self) -> dict:
        return {
            "state": self.status.state,
            "progress": round(self.status.progress, 1),
            "total_tasks": self.status.total_tasks,
            "completed_tasks": self.status.completed_tasks,
            "vendors_found": self.status.vendors_found,
            "vendors_saved": self.status.vendors_saved,
            "vendors_skipped": self.status.vendors_skipped,
            "errors": self.status.errors[-20:],
            "started_at": self.status.started_at,
            "finished_at": self.status.finished_at,
            "current_task": self.status.current_task,
        }

    async def _run(
        self,
        cities: Optional[list[str]],
        categories: Optional[list[str]],
    ):
        target_cities = cities or TARGET_CITIES
        target_categories = categories or list(CATEGORY_SEARCH_MAP.keys())

        # Calculate total tasks
        total = 0
        for cat in target_categories:
            mapping = CATEGORY_SEARCH_MAP.get(cat)
            if mapping:
                total += len(mapping["queries"]) * len(target_cities)
        self.status.total_tasks = total

        logger.info(
            f"Scraper started: {len(target_cities)} cities x "
            f"{len(target_categories)} categories = {total} tasks"
        )

        try:
            async with httpx.AsyncClient(
                timeout=httpx.Timeout(30.0),
                follow_redirects=True,
                limits=httpx.Limits(max_connections=5),
            ) as client:
                for cat_name in target_categories:
                    if self._stop_flag:
                        break

                    mapping = CATEGORY_SEARCH_MAP.get(cat_name)
                    if not mapping:
                        continue

                    for query in mapping["queries"]:
                        if self._stop_flag:
                            break

                        for city in target_cities:
                            if self._stop_flag:
                                break

                            self.status.current_task = f"{query} in {city}"
                            logger.info(f"Scraping: {query} in {city}")

                            vendors = await self._scrape_with_fallback(
                                client, city, query, cat_name
                            )
                            self.status.vendors_found += len(vendors)

                            if vendors:
                                saved, skipped = self._save_vendors(
                                    vendors, cat_name
                                )
                                self.status.vendors_saved += saved
                                self.status.vendors_skipped += skipped

                            self.status.completed_tasks += 1
                            if self.status.total_tasks > 0:
                                self.status.progress = (
                                    self.status.completed_tasks
                                    / self.status.total_tasks
                                    * 100
                                )

                            # Rate limit
                            delay = random.uniform(MIN_DELAY, MAX_DELAY)
                            await asyncio.sleep(delay)

            if self._stop_flag:
                self.status.state = "stopped"
                logger.info("Scraper stopped by user")
            else:
                self.status.state = "completed"
                logger.info(
                    f"Scraper completed: {self.status.vendors_saved} saved, "
                    f"{self.status.vendors_skipped} skipped"
                )

        except Exception as e:
            self.status.state = "error"
            self.status.errors.append(f"Fatal: {str(e)}")
            logger.error(f"Scraper fatal error: {e}", exc_info=True)

        self.status.current_task = ""
        self.status.finished_at = datetime.now().isoformat()

    async def _scrape_with_fallback(
        self, client: httpx.AsyncClient, city: str, query: str, category_name: str = ""
    ) -> list[ScrapedVendor]:
        """Try multiple sources: Sulekha -> IndiaMART -> YellowPages -> LLM fallback."""
        sources = [
            ("Sulekha", scrape_sulekha),
            ("IndiaMART", scrape_indiamart),
            ("YellowPages", scrape_yellowpages),
        ]

        for name, scrape_fn in sources:
            try:
                vendors = await scrape_fn(client, city, query)
                if vendors:
                    return vendors
            except Exception as e:
                msg = f"{name} error ({city}/{query}): {e}"
                self.status.errors.append(msg)
                logger.warning(msg)

            await asyncio.sleep(random.uniform(1, 2))

        # LLM fallback when all web sources return nothing
        if llm_source.is_configured() and category_name:
            try:
                vendors = await llm_source.generate_vendors(city, category_name)
                if vendors:
                    logger.info(f"LLM fallback: {len(vendors)} vendors for {category_name} in {city}")
                    return vendors
            except Exception as e:
                msg = f"LLM fallback error ({city}/{category_name}): {e}"
                self.status.errors.append(msg)
                logger.warning(msg)

        return []

    def _save_vendors(
        self,
        scraped: list[ScrapedVendor],
        category_name: str,
    ) -> tuple[int, int]:
        """Save scraped vendors to database. Returns (saved, skipped)."""
        db = SessionLocal()
        saved = 0
        skipped = 0

        try:
            category = (
                db.query(BusinessType)
                .filter(BusinessType.name == category_name)
                .first()
            )
            if not category:
                logger.warning(f"Category not found: {category_name}")
                return 0, len(scraped)

            for sv in scraped:
                name_lower = sv.name.strip().lower()
                existing = (
                    db.query(Vendor)
                    .filter(Vendor.name.ilike(name_lower))
                    .first()
                )
                if existing:
                    skipped += 1
                    continue

                vendor = Vendor(
                    name=sv.name.strip(),
                    phone=sv.phone,
                    location=sv.location,
                    category_id=category.id,
                )
                db.add(vendor)
                saved += 1

            db.commit()
            if saved:
                logger.info(
                    f"Saved {saved} vendors for {category_name} "
                    f"(skipped {skipped} duplicates)"
                )

        except Exception as e:
            db.rollback()
            logger.error(f"DB save error: {e}")
            self.status.errors.append(f"DB error: {str(e)}")
        finally:
            db.close()

        return saved, skipped


# Singleton instance
scraper_instance = VendorScraper()
