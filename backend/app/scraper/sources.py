"""Web scraping source implementations."""

import logging
import random
import re
from dataclasses import dataclass
from typing import Optional

import httpx
from bs4 import BeautifulSoup

from app.scraper.config import USER_AGENTS

logger = logging.getLogger("scraper.sources")


@dataclass
class ScrapedVendor:
    name: str
    phone: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    source: str = ""


def _get_headers() -> dict:
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9,te;q=0.8,hi;q=0.7",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }


def _clean_text(text: str | None) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def _extract_phone(text: str) -> Optional[str]:
    """Extract a 10-digit Indian mobile number from text."""
    cleaned = re.sub(r"[\s\-()]", "", text)
    # Match 10-digit mobile numbers
    match = re.search(r"(?:\+91|91|0)?([6-9]\d{9})", cleaned)
    if match:
        return match.group(1)
    # Match landline-style Sulekha numbers (080...)
    match = re.search(r"(0\d{10,11})", cleaned)
    if match:
        return match.group(1)
    return None


# ── Sulekha (Primary Source) ─────────────────────────────────────

async def scrape_sulekha(client: httpx.AsyncClient, city: str, query: str) -> list[ScrapedVendor]:
    """Scrape vendor listings from Sulekha — primary source."""
    slug = query.lower().replace(" ", "-")
    url = f"https://www.sulekha.com/{slug}/{city.lower()}"
    headers = _get_headers()
    headers["Referer"] = "https://www.sulekha.com/"

    try:
        resp = await client.get(url, headers=headers)
        if resp.status_code != 200:
            logger.warning(f"Sulekha returned {resp.status_code} for {url}")
            return []

        html = resp.text
        if len(html) < 2000:
            logger.warning(f"Sulekha returned minimal content for {url}")
            return []

        return _parse_sulekha(html, city)

    except httpx.HTTPError as e:
        logger.error(f"Sulekha HTTP error for {url}: {e}")
        return []


def _parse_sulekha(html: str, city: str) -> list[ScrapedVendor]:
    """Parse Sulekha HTML — uses sk-card structure with h3 names."""
    soup = BeautifulSoup(html, "lxml")
    vendors: list[ScrapedVendor] = []

    # Sulekha uses div.sk-card for each listing
    cards = soup.select("div.sk-card")
    if not cards:
        # Fallback to other patterns
        cards = soup.find_all("div", class_=re.compile(r"(card|listing)", re.I))

    for card in cards[:20]:
        # Name: h3.title-xlarge
        h3 = card.select_one("h3.title-xlarge") or card.select_one("h3")
        if not h3:
            continue
        name = _clean_text(h3.get_text())
        if not name or len(name) < 3:
            continue

        # Phone: tel: link or span.mobile
        phone = None
        tel_link = card.select_one("a[href^='tel:']")
        if tel_link:
            phone = _extract_phone(tel_link.get("href", ""))
        if not phone:
            mobile_el = card.select_one("span.mobile")
            if mobile_el:
                phone = _extract_phone(mobile_el.get_text())

        # Rating
        rating = ""
        rating_el = card.select_one("div.ratings-group, span.ratings-group")
        if rating_el:
            rating_text = _clean_text(rating_el.get_text())
            match = re.search(r"(\d\.?\d?)/5", rating_text)
            if match:
                rating = match.group(1)

        # Reviews count
        reviews = ""
        if rating_el:
            review_match = re.search(r"Based on (\d+) Review", rating_el.get_text())
            if review_match:
                reviews = review_match.group(1)

        # Build description
        desc_parts = []
        if rating:
            desc_parts.append(f"Rating: {rating}/5")
        if reviews:
            desc_parts.append(f"{reviews} reviews")

        location = city

        vendors.append(ScrapedVendor(
            name=name,
            phone=phone,
            location=location,
            description=" | ".join(desc_parts) if desc_parts else None,
            source="sulekha",
        ))

    logger.info(f"Sulekha: found {len(vendors)} vendors for {city} ({len(cards)} cards)")
    return vendors


# ── Yellow Pages India (Fallback) ────────────────────────────────

async def scrape_yellowpages(client: httpx.AsyncClient, city: str, query: str) -> list[ScrapedVendor]:
    """Scrape from Yellow Pages India as fallback."""
    slug = query.lower().replace("-", "+").replace(" ", "+")
    url = f"https://www.yellowpages.co.in/{city.lower()}/{slug}"
    headers = _get_headers()

    try:
        resp = await client.get(url, headers=headers)
        if resp.status_code != 200:
            return []

        html = resp.text
        if len(html) < 500:
            return []

        return _parse_yellowpages(html, city)

    except httpx.HTTPError as e:
        logger.error(f"YellowPages HTTP error for {url}: {e}")
        return []


def _parse_yellowpages(html: str, city: str) -> list[ScrapedVendor]:
    """Parse Yellow Pages India HTML."""
    soup = BeautifulSoup(html, "lxml")
    vendors: list[ScrapedVendor] = []

    listings = soup.select("div.listing-card, div.company-info, div[class*='listing']")
    if not listings:
        listings = soup.find_all("div", class_=re.compile(r"(listing|company|result)", re.I))

    for item in listings[:15]:
        name = ""
        for tag in ["h2", "h3", "h4", "a[class*='name']"]:
            el = item.select_one(tag)
            if el:
                name = _clean_text(el.get_text())
                if name and len(name) > 2:
                    break

        if not name:
            continue

        address = ""
        for sel in ["span[class*='address']", "p[class*='address']", "div[class*='address']"]:
            el = item.select_one(sel)
            if el:
                address = _clean_text(el.get_text())
                break

        phone = None
        phone_el = item.select_one("a[href^='tel:']")
        if phone_el:
            phone = _extract_phone(phone_el.get("href", ""))
        if not phone:
            phone = _extract_phone(item.get_text())

        vendors.append(ScrapedVendor(
            name=name,
            phone=phone,
            location=f"{address}, {city}" if address else city,
            description=None,
            source="yellowpages",
        ))

    logger.info(f"YellowPages: found {len(vendors)} vendors for {city}")
    return vendors


# ── IndiaMART (Additional Fallback) ─────────────────────────────

async def scrape_indiamart(client: httpx.AsyncClient, city: str, query: str) -> list[ScrapedVendor]:
    """Scrape from IndiaMART as additional fallback."""
    slug = query.lower().replace("-", "+").replace(" ", "+")
    url = f"https://dir.indiamart.com/search.mp?ss={slug}&city_id=0&city_name={city}"
    headers = _get_headers()
    headers["Referer"] = "https://www.indiamart.com/"

    try:
        resp = await client.get(url, headers=headers)
        if resp.status_code != 200:
            return []

        html = resp.text
        if len(html) < 1000:
            return []

        return _parse_indiamart(html, city)

    except httpx.HTTPError as e:
        logger.error(f"IndiaMART HTTP error for {url}: {e}")
        return []


def _parse_indiamart(html: str, city: str) -> list[ScrapedVendor]:
    """Parse IndiaMART search results."""
    soup = BeautifulSoup(html, "lxml")
    vendors: list[ScrapedVendor] = []

    # IndiaMART listing cards
    listings = soup.select("div.lst-cl, div[class*='productsw']")
    if not listings:
        listings = soup.find_all("div", class_=re.compile(r"(lst|company|card)", re.I))

    for item in listings[:15]:
        name = ""
        for sel in ["a.company-name", "span.company-name", "h2 a", "h3 a"]:
            el = item.select_one(sel)
            if el:
                name = _clean_text(el.get_text())
                if name:
                    break

        if not name or len(name) < 3:
            continue

        # Location
        location = city
        loc_el = item.select_one("span.location, span[class*='city'], span[class*='loc']")
        if loc_el:
            loc_text = _clean_text(loc_el.get_text())
            if loc_text:
                location = loc_text

        # Phone
        phone = None
        tel_link = item.select_one("a[href^='tel:']")
        if tel_link:
            phone = _extract_phone(tel_link.get("href", ""))

        vendors.append(ScrapedVendor(
            name=name,
            phone=phone,
            location=location,
            description=None,
            source="indiamart",
        ))

    logger.info(f"IndiaMART: found {len(vendors)} vendors for {city}")
    return vendors
