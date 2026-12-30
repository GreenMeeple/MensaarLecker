"""History archiving, Sheets seeding, deduplication, and optional Google Sheets sync."""

from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from mensaar.client import MensaarClient
from mensaar.config import (
    ALLERGEN_GROUPS,
    BERLIN_TZ,
    DATA_DIR,
    DEFAULT_LOCATIONS,
    classify_dietary,
)

logger = logging.getLogger(__name__)

SHEET_NAME = "MensaarLecker"
SHEETS_LOCATION_MAP = {
    "Menu_uds": "sb",
    "Menu_htw": "htwcrb",
}
LOCATION_TO_SHEET = {v: k for k, v in SHEETS_LOCATION_MAP.items()}


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def record_dedup_key(record: dict[str, Any]) -> tuple[str, str, str, str]:
    """Canonical deduplication key: (date, location, counter_lower, meal_lower)."""
    return (
        str(record.get("date", ""))[:10],
        str(record.get("location", "sb")).strip().lower(),
        _clean_text(str(record.get("counter", ""))).lower(),
        _clean_text(str(record.get("meal", ""))).lower(),
    )


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    with tmp_path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    tmp_path.replace(path)


def load_history(data_dir: Path = DATA_DIR) -> list[dict[str, Any]]:
    """Load existing archived history records from `data/history.json`."""
    data = load_json(data_dir / "history.json", [])
    return data if isinstance(data, list) else []


def seed_from_sheets_export(export_path: Path | str) -> list[dict[str, Any]]:
    """Parse a Google Apps Script JSON export (`Menu_uds`, `Menu_htw`) into history records."""
    path = Path(export_path)
    raw = load_json(path, {})
    if not isinstance(raw, dict):
        return []

    records: list[dict[str, Any]] = []
    for sheet_key, location in SHEETS_LOCATION_MAP.items():
        rows = raw.get(sheet_key) or []
        for row in rows:
            if not isinstance(row, dict):
                continue
            date_str = str(row.get("Date") or "").strip()[:10]
            if len(date_str) != 10 or not date_str.startswith("20"):
                continue
            counter = _clean_text(str(row.get("Counter") or ""))
            meal = _clean_text(str(row.get("Meal") or ""))
            if not meal:
                continue

            components: list[str] = []
            for idx in range(1, 12):
                val = _clean_text(str(row.get(f"Component {idx}") or ""))
                if val:
                    components.append(val)

            records.append(
                {
                    "date": date_str,
                    "location": location,
                    "counter": counter,
                    "meal": meal,
                    "components": components,
                    "prices": {},
                    "notices": [],
                    "dietary": classify_dietary(meal),
                    "source": "sheets",
                }
            )
    return deduplicate_records(records)


def menus_to_history_records(menus_by_location: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Flatten normalized live API menus into archived history records."""
    records: list[dict[str, Any]] = []
    for location, days in menus_by_location.items():
        for day in days:
            date_str = str(day.get("date", ""))[:10]
            for counter in day.get("counters") or []:
                counter_name = _clean_text(str(counter.get("display_name") or counter.get("id") or ""))
                for meal in counter.get("meals") or []:
                    meal_name = _clean_text(str(meal.get("name") or ""))
                    if not meal_name:
                        continue
                    comp_names = [
                        _clean_text(str(c.get("name") if isinstance(c, dict) else c))
                        for c in (meal.get("components") or [])
                    ]
                    comp_names = [c for c in comp_names if c]
                    records.append(
                        {
                            "date": date_str,
                            "location": location,
                            "counter": counter_name,
                            "meal": meal_name,
                            "components": comp_names,
                            "prices": meal.get("prices") or {},
                            "notices": meal.get("all_notices") or meal.get("notices") or [],
                            "dietary": meal.get("dietary") or classify_dietary(meal_name, meal.get("notices")),
                            "source": "api",
                        }
                    )
    return records


def _record_richness(record: dict[str, Any]) -> tuple[int, int, int, int]:
    """Score record richness so API entries enrich legacy Sheets rows on collision."""
    return (
        1 if record.get("source") == "api" else 0,
        len(record.get("prices") or {}),
        len(record.get("notices") or []),
        len(record.get("components") or []),
    )


def deduplicate_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate history records by (date, location, counter, meal), preferring richer entries."""
    by_key: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for rec in records:
        key = record_dedup_key(rec)
        if not key[0] or not key[3]:
            continue
        existing = by_key.get(key)
        if existing is None or _record_richness(rec) >= _record_richness(existing):
            by_key[key] = rec

    return sorted(
        by_key.values(),
        key=lambda r: (r["date"], r["location"], r["counter"].lower(), r["meal"].lower()),
    )


def merge_menus_into_history(
    existing_history: list[dict[str, Any]],
    menus_by_location: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Merge live API menus into existing archived history, deduplicated and sorted."""
    new_records = menus_to_history_records(menus_by_location)
    return deduplicate_records(list(existing_history) + new_records)


def save_data_files(
    data_dir: Path,
    meta: dict[str, Any],
    current: dict[str, Any],
    history: list[dict[str, Any]],
) -> None:
    """Persist `meta.json`, `current.json`, and `history.json` atomically."""
    write_json(data_dir / "meta.json", meta)
    write_json(data_dir / "current.json", current)
    write_json(data_dir / "history.json", history)


def sync_to_google_sheets(
    records: list[dict[str, Any]],
    credentials_path: str | Path = "credentials.json",
    sheet_name: str = SHEET_NAME,
) -> dict[str, int]:
    """Optionally append deduplicated rows for UdS (`sb`) and HTW (`htwcrb`) to Google Sheets.

    Silently skips if `credentials_path` is not present. Keeps the exact legacy column schema:
    Date, Counter, Meal, Component 1..N.
    """
    creds_file = Path(credentials_path)
    if not creds_file.exists():
        logger.info("No %s found — skipping optional Google Sheets sync.", creds_file)
        return {"Menu_uds": 0, "Menu_htw": 0}

    try:
        import gspread
    except ImportError:  # pragma: no cover
        logger.warning("gspread is not installed — skipping Google Sheets sync.")
        return {"Menu_uds": 0, "Menu_htw": 0}

    try:
        client = gspread.service_account(filename=str(creds_file))
        spreadsheet = client.open(sheet_name)
    except Exception as exc:
        logger.error("Google Sheets authentication/open failed: %s", exc)
        return {"Menu_uds": 0, "Menu_htw": 0}

    appended: dict[str, int] = {"Menu_uds": 0, "Menu_htw": 0}
    for loc_id, ws_name in LOCATION_TO_SHEET.items():
        loc_records = [r for r in records if r.get("location") == loc_id]
        if not loc_records:
            continue
        try:
            ws = spreadsheet.worksheet(ws_name)
            existing_rows = ws.get_all_values()
            existing_keys: set[tuple[str, str, str]] = set()
            for row in existing_rows[1:]:
                if len(row) >= 3:
                    existing_keys.add(
                        (row[0].strip()[:10], row[1].strip().lower(), row[2].strip().lower())
                    )

            max_comps = max(5, *(len(r.get("components") or []) for r in loc_records))
            if not existing_rows:
                headers = ["Date", "Counter", "Meal"] + [
                    f"Component {i + 1}" for i in range(max_comps)
                ]
                ws.append_row(headers)

            new_rows: list[list[str]] = []
            for rec in loc_records:
                key = (
                    rec["date"][:10],
                    rec["counter"].strip().lower(),
                    rec["meal"].strip().lower(),
                )
                if key in existing_keys:
                    continue
                comps = list(rec.get("components") or [])
                comps += [""] * max(0, max_comps - len(comps))
                new_rows.append([rec["date"][:10], rec["counter"], rec["meal"], *comps[:max_comps]])
                existing_keys.add(key)

            if new_rows:
                ws.append_rows(new_rows, value_input_option="USER_ENTERED")
                appended[ws_name] = len(new_rows)
                logger.info("Appended %d new rows to %s.", len(new_rows), ws_name)
        except Exception as exc:
            logger.error("Failed syncing worksheet %s: %s", ws_name, exc)

    return appended


def sync_all(
    data_dir: Path = DATA_DIR,
    locations: list[str] | None = None,
    seed_path: Path | str | None = None,
    sync_sheets: bool = True,
    credentials_path: str | Path = "credentials.json",
    client: MensaarClient | None = None,
) -> dict[str, Any]:
    """Fetch base data and menus from mensaar.de, archive into `data/*.json`, and optionally sync Sheets."""
    api = client or MensaarClient()
    base_data = api.get_base_data_bilingual()
    allergen_codes = {
        code for code, info in base_data["notices"].items() if info.get("isAllergen")
    }

    target_locations = list(locations) if locations else list(DEFAULT_LOCATIONS)
    # Also include any additional locations discovered in getBaseData
    for loc_id in base_data["locations"].keys():
        if loc_id not in target_locations:
            target_locations.append(loc_id)

    menus_by_location: dict[str, list[dict[str, Any]]] = {}
    for loc_id in target_locations:
        try:
            days = api.get_menu(location=loc_id, lang="de", allergen_codes=allergen_codes)
            menus_by_location[loc_id] = days
        except Exception as exc:
            logger.warning("Failed fetching menu for location %s: %s", loc_id, exc)
            menus_by_location[loc_id] = []

    now_berlin = datetime.now(BERLIN_TZ)
    meta_payload = {
        "updated_at": now_berlin.isoformat(timespec="seconds"),
        "timezone": "Europe/Berlin",
        "locations": base_data["locations"],
        "notices": base_data["notices"],
        "price_tiers": base_data["price_tiers"],
        "allergen_groups": ALLERGEN_GROUPS,
    }
    current_payload = {
        "updated_at": now_berlin.isoformat(timespec="seconds"),
        "today": now_berlin.date().isoformat(),
        "menus": menus_by_location,
    }

    existing_history = load_history(data_dir)
    if seed_path and Path(seed_path).exists():
        seeded = seed_from_sheets_export(seed_path)
        existing_history = deduplicate_records(existing_history + seeded)

    merged_history = merge_menus_into_history(existing_history, menus_by_location)
    save_data_files(data_dir, meta_payload, current_payload, merged_history)

    sheets_result = {"Menu_uds": 0, "Menu_htw": 0}
    if sync_sheets and os.path.exists(credentials_path):
        today_and_future = [
            r
            for r in menus_to_history_records(menus_by_location)
            if r["date"] == now_berlin.date().isoformat()
        ]
        if today_and_future:
            sheets_result = sync_to_google_sheets(
                today_and_future, credentials_path=credentials_path
            )

    return {
        "meta": meta_payload,
        "current": current_payload,
        "history": merged_history,
        "sheets_appended": sheets_result,
    }
