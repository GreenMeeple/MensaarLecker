"""Tests for mensaar.storage seeding, deduplication, and Sheets sync fallback."""

from __future__ import annotations

import json
from pathlib import Path

from mensaar.storage import (
    deduplicate_records,
    merge_menus_into_history,
    save_data_files,
    seed_from_sheets_export,
    sync_to_google_sheets,
)


def test_seed_from_sheets_export_deduplicates(tmp_path: Path):
    export = {
        "Menu_uds": [
            {
                "Date": "2025-03-26",
                "Counter": "Mensacafé",
                "Meal": "Bratwurst mit Currysoße",
                "Component 1": "Pommes Frites",
                "Component 2": "",
            },
            # Exact duplicate row like in the original Google Sheet
            {
                "Date": "2025-03-26",
                "Counter": "Mensacafé",
                "Meal": "Bratwurst mit Currysoße",
                "Component 1": "Pommes Frites",
                "Component 2": "",
            },
        ],
        "Menu_htw": [
            {
                "Date": "2025-04-22T00:00:00.000Z",
                "Counter": "Menü 1",
                "Meal": "Pasta mit Zucchini",
                "Component 1": "Blattsalat",
                "Component 2": "Obst",
            },
            # Malformed date row should be skipped safely
            {"Date": "invalid", "Counter": "Menü 2", "Meal": "Ghost Meal"},
        ],
    }
    export_file = tmp_path / "sheets.json"
    export_file.write_text(json.dumps(export), encoding="utf-8")

    records = seed_from_sheets_export(export_file)
    assert len(records) == 2
    assert records[0]["location"] == "sb"
    assert records[0]["components"] == ["Pommes Frites"]
    assert records[1]["location"] == "htwcrb"
    assert records[1]["date"] == "2025-04-22"


def test_api_record_enriches_legacy_sheets_record():
    legacy = [
        {
            "date": "2025-06-10",
            "location": "sb",
            "counter": "Menü 1",
            "meal": "Schnitzel",
            "components": ["Pommes Frites"],
            "prices": {},
            "notices": [],
            "dietary": [],
            "source": "sheets",
        }
    ]
    live_menus = {
        "sb": [
            {
                "date": "2025-06-10",
                "is_past": False,
                "counters": [
                    {
                        "id": "Menü 1",
                        "display_name": "Menü 1",
                        "meals": [
                            {
                                "name": "Schnitzel",
                                "notices": ["swf", "we"],
                                "all_notices": ["swf", "we"],
                                "dietary": ["pork"],
                                "components": [{"name": "Pommes Frites", "notices": []}],
                                "prices": {"s": "3,65", "m": "6,70", "g": "9,35"},
                            }
                        ],
                    }
                ],
            }
        ]
    }

    merged = merge_menus_into_history(legacy, live_menus)
    assert len(merged) == 1
    assert merged[0]["source"] == "api"
    assert merged[0]["prices"]["s"] == "3,65"
    assert "pork" in merged[0]["dietary"]


def test_deduplicate_and_save_files(tmp_path: Path):
    recs = deduplicate_records(
        [
            {"date": "2026-01-05", "location": "sb", "counter": "Menü 2", "meal": "B"},
            {"date": "2026-01-04", "location": "sb", "counter": "Menü 1", "meal": "A"},
        ]
    )
    assert [r["date"] for r in recs] == ["2026-01-04", "2026-01-05"]

    save_data_files(tmp_path, {"locations": {}}, {"menus": {}}, recs)
    assert (tmp_path / "meta.json").exists()
    assert (tmp_path / "current.json").exists()
    assert (tmp_path / "history.json").exists()


def test_sync_to_google_sheets_skips_when_no_credentials(tmp_path: Path):
    res = sync_to_google_sheets([], credentials_path=tmp_path / "missing.json")
    assert res == {"Menu_uds": 0, "Menu_htw": 0}
