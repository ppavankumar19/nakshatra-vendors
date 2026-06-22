"""LLM-powered vendor generation using NVIDIA Nemotron as AI fallback."""

import json
import logging
import os

from app.scraper.sources import ScrapedVendor

logger = logging.getLogger("scraper.llm")

LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL   = os.getenv("LLM_MODEL", "nvidia/llama-3.1-nemotron-70b-instruct")
LLM_BASE_URL = "https://integrate.api.nvidia.com/v1"


def is_configured() -> bool:
    return bool(LLM_API_KEY)


def _build_prompt(city: str, category: str) -> str:
    return f"""You are a business directory assistant for India.
Generate a list of 10 realistic local business vendors for the category "{category}" in {city}, India.

Rules:
- Use authentic Indian business names that sound local to {city}
- Phone: valid 10-digit Indian mobile number starting with 6, 7, 8, or 9 (no spaces, no +91)
- Location: exactly "{city}"
- Do NOT include any explanation, only return the JSON array

Return ONLY this JSON format, nothing else:
[
  {{"name": "Business Name", "phone": "9XXXXXXXXX", "location": "{city}"}},
  ...
]"""


def _parse_response(content: str, city: str) -> list[ScrapedVendor]:
    start = content.find("[")
    end   = content.rfind("]") + 1
    if start == -1 or end == 0:
        logger.warning("LLM response had no JSON array")
        return []

    try:
        data = json.loads(content[start:end])
    except json.JSONDecodeError as e:
        logger.warning(f"LLM JSON parse error: {e}")
        return []

    vendors = []
    for item in data:
        name     = str(item.get("name", "")).strip()
        phone    = str(item.get("phone", "")).strip()
        location = str(item.get("location", city)).strip()

        if not name or len(name) < 3:
            continue

        digits = "".join(c for c in phone if c.isdigit())
        valid_phone = digits if (len(digits) == 10 and digits[0] in "6789") else None

        vendors.append(ScrapedVendor(
            name=name,
            phone=valid_phone,
            location=location,
            source="llm",
        ))

    logger.info(f"LLM (Nemotron): parsed {len(vendors)} vendors for {city}")
    return vendors


async def generate_vendors(city: str, category: str) -> list[ScrapedVendor]:
    """Call NVIDIA Nemotron to generate vendor data when web scraping returns nothing."""
    if not is_configured():
        return []

    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)

        response = await client.chat.completions.create(
            model=LLM_MODEL,
            messages=[{"role": "user", "content": _build_prompt(city, category)}],
            temperature=0.6,
            max_tokens=900,
        )

        content = response.choices[0].message.content or ""
        vendors = _parse_response(content, city)

        if vendors:
            logger.info(
                f"Nemotron fallback: generated {len(vendors)} vendors "
                f"for '{category}' in {city}"
            )
        return vendors

    except ImportError:
        logger.error("openai package not installed. Run: pip install openai")
        return []
    except Exception as e:
        logger.error(f"Nemotron API error for {city}/{category}: {e}")
        return []
