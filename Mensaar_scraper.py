#!/usr/bin/env python3
"""MensaarLecker scraper entrypoint — fetches live JSON menus from mensaar.de and archives them."""

from __future__ import annotations

import argparse
import logging
import re
from pathlib import Path

from mensaar.client import MensaarClient
from mensaar.config import DATA_DIR
from mensaar.storage import SHEET_NAME, sync_all, sync_to_google_sheets

UDS_URL = "https://mensaar.de/#/menu/sb"
HTW_URL = "https://mensaar.de/#/menu/htwcrb"

GERMAN_MONTHS = {
    "Januar": "01",
    "Februar": "02",
    "März": "03",
    "April": "04",
    "Mai": "05",
    "Juni": "06",
    "Juli": "07",
    "August": "08",
    "September": "09",
    "Oktober": "10",
    "November": "11",
    "Dezember": "12",
}


def format_date(german_date: str) -> str:
    """Convert a German date string like '21. April 2025' to 'YYYY-MM-DD'."""
    match = re.search(r"(\d{1,2})\.\s*(\w+)\s*(\d{4})", german_date or "")
    if match:
        day, month, year = match.groups()
        month_number = GERMAN_MONTHS.get(month, "00")
        return f"{year}-{month_number}-{int(day):02d}"
    return "0000-00-00"


def scrape_mensaar(url_or_location: str) -> list[list[object]]:
    """Backward-compatible wrapper returning `[date, counter, meal, [components]]` rows via JSON API."""
    loc_id = url_or_location.rstrip("/").split("/")[-1]
    client = MensaarClient()
    days = client.get_menu(loc_id)
    rows: list[list[object]] = []
    for day in days:
        for counter in day.get("counters") or []:
            for meal in counter.get("meals") or []:
                comps = [c["name"] for c in (meal.get("components") or []) if c.get("name")]
                rows.append([day["date"], counter["display_name"], meal["name"], comps])
    return rows


def save_to_google_sheets(meal_data: list[list[object]], sheet_name: str) -> None:
    """Backward-compatible helper delegating to `mensaar.storage.sync_to_google_sheets`."""
    loc_id = "sb" if sheet_name == "Menu_uds" else "htwcrb"
    records = [
        {
            "date": str(row[0])[:10],
            "location": loc_id,
            "counter": str(row[1]),
            "meal": str(row[2]),
            "components": list(row[3]) if isinstance(row[3], list) else [],
        }
        for row in meal_data
    ]
    sync_to_google_sheets(records, sheet_name=SHEET_NAME)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync mensaar.de menus into data/*.json")
    parser.add_argument(
        "--seed",
        type=Path,
        default=None,
        help="Optional path to legacy Google Apps Script history JSON export to seed history.json",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DATA_DIR,
        help="Directory for meta.json, current.json, and history.json",
    )
    parser.add_argument(
        "--no-sheets",
        action="store_true",
        help="Skip optional Google Sheets sync even if credentials.json exists",
    )
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    result = sync_all(
        data_dir=args.data_dir,
        seed_path=args.seed,
        sync_sheets=not args.no_sheets,
    )
    menus = result["current"]["menus"]
    total_live_meals = sum(
        len(c["meals"])
        for days in menus.values()
        for d in days
        for c in d.get("counters", [])
    )
    active_locs = sum(1 for days in menus.values() if days)
    print(
        f"✅ Synced {active_locs} active locations ({total_live_meals} upcoming meals) · "
        f"{len(result['history'])} total archived history rows."
    )
    if any(result["sheets_appended"].values()):
        print(f"📊 Google Sheets appended: {result['sheets_appended']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
