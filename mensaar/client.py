"""Fast, resilient JSON API client for mensaar.de."""

from __future__ import annotations

import logging
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from mensaar.config import (
    API_BASE,
    DEFAULT_ALLERGEN_CODES,
    LOCATIONS_META,
    USER_AGENT,
    classify_dietary,
)

logger = logging.getLogger(__name__)


def _rgb_to_hex(color: dict[str, Any] | None) -> str:
    """Convert mensaar.de `{r, g, b}` color dict to `#rrggbb`."""
    if not isinstance(color, dict):
        return "#003c71"
    try:
        r = max(0, min(255, int(color.get("r", 0))))
        g = max(0, min(255, int(color.get("g", 60))))
        b = max(0, min(255, int(color.get("b", 113))))
        return f"#{r:02x}{g:02x}{b:02x}"
    except (TypeError, ValueError):
        return "#003c71"


def _extract_hhmm(iso_ts: str | None) -> str | None:
    """Extract local HH:MM from mensaar.de's 1970-01-01T11:30:00.000Z wall-clock format."""
    if not iso_ts or not isinstance(iso_ts, str):
        return None
    if "T" in iso_ts:
        time_part = iso_ts.split("T", 1)[1]
        if len(time_part) >= 5 and time_part[2] == ":":
            return time_part[:5]
    return None


def parse_price_float(price_str: str | None) -> float | None:
    """Parse German decimal price string like '3,65' into 3.65."""
    if not price_str or not isinstance(price_str, str):
        return None
    cleaned = price_str.strip().replace("€", "").replace(",", ".")
    try:
        return round(float(cleaned), 2)
    except ValueError:
        return None


def _normalize_prices(raw_prices: dict[str, Any] | None) -> dict[str, str]:
    """Normalize price tier dict `{s, m, g}` keeping formatted German/Euro strings."""
    if not isinstance(raw_prices, dict):
        return {}
    out: dict[str, str] = {}
    for tier in ("s", "m", "g"):
        val = raw_prices.get(tier)
        if val is not None and str(val).strip():
            out[tier] = str(val).strip()
    return out


class MensaarClient:
    """HTTP client for the public mensaar.de v2 JSON API."""

    def __init__(
        self,
        api_base: str = API_BASE,
        timeout: float = 15.0,
        session: requests.Session | None = None,
    ) -> None:
        self.api_base = api_base.rstrip("/")
        self.timeout = timeout
        self.session = session or self._build_session()

    @staticmethod
    def _build_session() -> requests.Session:
        session = requests.Session()
        retry = Retry(
            total=3,
            backoff_factor=0.6,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET",),
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        session.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
        return session

    def _get_json(self, path: str) -> dict[str, Any]:
        url = f"{self.api_base}/{path.lstrip('/')}"
        resp = self.session.get(url, timeout=self.timeout)
        resp.raise_for_status()
        data = resp.json()
        if not isinstance(data, dict):
            raise ValueError(f"Unexpected JSON payload from {url}: expected dict")
        return data

    def get_base_data_raw(self, lang: str = "de") -> dict[str, Any]:
        """Fetch raw `getBaseData` payload for a language (`de` or `en`)."""
        return self._get_json(f"{lang}/getBaseData")

    def get_base_data_bilingual(self) -> dict[str, Any]:
        """Fetch both German and English base data and merge notices/locations cleanly."""
        de = self.get_base_data_raw("de")
        try:
            en = self.get_base_data_raw("en")
        except Exception as exc:  # pragma: no cover - fallback when EN fails
            logger.warning("Failed to fetch English base data, falling back to DE: %s", exc)
            en = {}

        notices: dict[str, dict[str, Any]] = {}
        en_notices = en.get("notices", {}) if isinstance(en, dict) else {}
        for code, info in (de.get("notices") or {}).items():
            if not isinstance(info, dict):
                continue
            en_info = en_notices.get(code, {}) if isinstance(en_notices, dict) else {}
            notices[code] = {
                "de": info.get("displayName", code),
                "en": en_info.get("displayName") or info.get("displayName", code),
                "isAllergen": bool(info.get("isAllergen", False)),
                "isNegated": bool(info.get("isNegated", False)),
            }

        locations: dict[str, dict[str, Any]] = {}
        en_locs = en.get("locations", {}) if isinstance(en, dict) else {}
        raw_locs = de.get("locations") or {}
        # Preserve LOCATIONS_META order first, then any newly discovered API locations
        ordered_keys = list(LOCATIONS_META.keys()) + [
            k for k in raw_locs.keys() if k not in LOCATIONS_META
        ]
        for loc_id in ordered_keys:
            if loc_id not in raw_locs and loc_id not in LOCATIONS_META:
                continue
            api_de = raw_locs.get(loc_id, {})
            api_en = en_locs.get(loc_id, {}) if isinstance(en_locs, dict) else {}
            meta = LOCATIONS_META.get(loc_id, {})
            locations[loc_id] = {
                "id": loc_id,
                "short_name": meta.get("short_name") or api_de.get("displayName") or loc_id,
                "name_de": meta.get("name_de") or api_de.get("displayName") or loc_id,
                "name_en": meta.get("name_en") or api_en.get("displayName") or api_de.get("displayName") or loc_id,
                "description_de": api_de.get("description", ""),
                "description_en": api_en.get("description") or api_de.get("description", ""),
                "group": meta.get("group", "Other"),
                "primary": bool(meta.get("primary", False)),
                "default_hours": meta.get("default_hours", {"start": "11:30", "end": "14:15"}),
                "web_url": meta.get("web_url") or f"https://mensaar.de/#/menu/{loc_id}",
            }

        price_tiers = {
            "s": {"de": "Studierende", "en": "Students"},
            "m": {"de": "Bedienstete", "en": "Staff"},
            "g": {"de": "Gäste", "en": "Guests"},
        }

        return {
            "locations": locations,
            "notices": notices,
            "price_tiers": price_tiers,
        }

    def get_menu_raw(self, location: str = "sb", lang: str = "de") -> dict[str, Any]:
        """Fetch raw `getMenu/{location}` payload."""
        return self._get_json(f"{lang}/getMenu/{location}")

    def get_menu(
        self,
        location: str = "sb",
        lang: str = "de",
        allergen_codes: set[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Fetch and normalize upcoming days for a campus location."""
        raw = self.get_menu_raw(location=location, lang=lang)
        return self.parse_menu(raw, location=location, allergen_codes=allergen_codes)

    @staticmethod
    def parse_menu(
        raw: dict[str, Any],
        location: str = "sb",
        allergen_codes: set[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Parse a raw `getMenu` API dictionary into normalized day records."""
        known_allergens = allergen_codes if allergen_codes is not None else DEFAULT_ALLERGEN_CODES
        default_hours = LOCATIONS_META.get(location, {}).get(
            "default_hours", {"start": "11:30", "end": "14:15"}
        )
        days_out: list[dict[str, Any]] = []

        for raw_day in raw.get("days") or []:
            raw_date = str(raw_day.get("date", ""))
            date_str = raw_date[:10]
            if len(date_str) != 10 or date_str[4] != "-":
                continue

            counters_out: list[dict[str, Any]] = []
            for raw_counter in raw_day.get("counters") or []:
                oh = raw_counter.get("openingHours") or {}
                start_hhmm = _extract_hhmm(oh.get("start")) or default_hours["start"]
                end_hhmm = _extract_hhmm(oh.get("end")) or default_hours["end"]
                counter_name = (
                    str(raw_counter.get("displayName") or raw_counter.get("id") or "").strip()
                )
                counter_desc = str(raw_counter.get("description") or "").strip()

                meals_out: list[dict[str, Any]] = []
                for raw_meal in raw_counter.get("meals") or []:
                    meal_name = str(raw_meal.get("name") or "").strip()
                    if not meal_name:
                        continue

                    meal_notices = [
                        str(c).strip() for c in (raw_meal.get("notices") or []) if str(c).strip()
                    ]
                    components_out: list[dict[str, Any]] = []
                    comp_notice_set: set[str] = set()
                    for raw_comp in raw_meal.get("components") or []:
                        comp_name = str(raw_comp.get("name") or "").strip()
                        if not comp_name:
                            continue
                        comp_notices = [
                            str(c).strip()
                            for c in (raw_comp.get("notices") or [])
                            if str(c).strip()
                        ]
                        comp_notice_set.update(comp_notices)
                        components_out.append({"name": comp_name, "notices": comp_notices})

                    all_notices = sorted(set(meal_notices) | comp_notice_set)
                    allergens = sorted(c for c in all_notices if c in known_allergens)
                    dietary = classify_dietary(meal_name, meal_notices, comp_notice_set)
                    prices = _normalize_prices(raw_meal.get("prices"))

                    meals_out.append(
                        {
                            "name": meal_name,
                            "notices": meal_notices,
                            "all_notices": all_notices,
                            "allergens": allergens,
                            "dietary": dietary,
                            "components": components_out,
                            "prices": prices,
                        }
                    )

                if meals_out:
                    counters_out.append(
                        {
                            "id": str(raw_counter.get("id") or counter_name),
                            "display_name": counter_name,
                            "description": counter_desc,
                            "opening_hours": {"start": start_hhmm, "end": end_hhmm},
                            "color": _rgb_to_hex(raw_counter.get("color")),
                            "meals": meals_out,
                        }
                    )

            if counters_out:
                days_out.append(
                    {
                        "date": date_str,
                        "is_past": bool(raw_day.get("isPast", False)),
                        "counters": counters_out,
                    }
                )

        days_out.sort(key=lambda d: d["date"])
        return days_out
