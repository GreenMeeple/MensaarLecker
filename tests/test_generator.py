"""Tests for static site HTML generation."""

from __future__ import annotations

import json
import re
from pathlib import Path

from mensaar.generator import build_site, render_index_html
from mensaar.storage import save_data_files


def test_render_index_html_embeds_valid_json_and_escapes_script_tags():
    meta = {
        "updated_at": "2026-12-30T10:00:00+01:00",
        "locations": {"sb": {"short_name": "UdS Saarbrücken"}},
        "notices": {"vn": {"de": "vegan", "en": "vegan dish", "isAllergen": False}},
        "allergen_groups": [],
    }
    current = {
        "updated_at": "2026-12-30T10:00:00+01:00",
        "today": "2026-12-30",
        "menus": {"sb": []},
    }
    history = [
        {
            "date": "2026-01-05",
            "location": "sb",
            "counter": "Menü 1",
            "meal": "Test </script> Meal",
            "components": ["Pommes Frites"],
            "prices": {"s": "3,10"},
            "dietary": ["vegan"],
        }
    ]

    html = render_index_html(meta=meta, current=current, history=history)
    assert "<!DOCTYPE html>" in html
    assert "assets/styles.css" in html
    assert "assets/app.js" in html
    assert "script.google.com" not in html  # No Sheets dependency!
    assert "Test <\\/script> Meal" in html

    match = re.search(
        r'<script id="mensaar-data" type="application/json">(.*?)</script>', html, re.S
    )
    assert match is not None
    parsed = json.loads(match.group(1).replace("<\\/", "</"))
    assert parsed["history"][0]["meal"] == "Test </script> Meal"
    assert parsed["stats"]["fries"]["total_appearances"] == 1


def test_build_site_writes_output_file(tmp_path: Path):
    data_dir = tmp_path / "data"
    save_data_files(
        data_dir,
        meta={"updated_at": "2026-12-30T10:00:00+01:00", "locations": {}, "notices": {}},
        current={"updated_at": "2026-12-30T10:00:00+01:00", "today": "2026-12-30", "menus": {}},
        history=[],
    )
    out = build_site(data_dir=data_dir, output_path=tmp_path / "index.html")
    assert out.exists()
    assert "MensaarLecker" in out.read_text(encoding="utf-8")
