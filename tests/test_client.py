"""Tests for mensaar.client and dietary/allergen decoding using recorded API fixtures."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock

from mensaar.client import MensaarClient, parse_price_float
from mensaar.config import classify_dietary, is_fries_meal, is_pizza_meal

FIXTURES = Path(__file__).parent / "fixtures"


def _load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_parse_sb_menu_fixture():
    raw = _load_fixture("menu_sb.json")
    days = MensaarClient.parse_menu(raw, location="sb")

    assert len(days) == 2
    first_day = days[0]
    assert len(first_day["date"]) == 10
    assert len(first_day["counters"]) >= 2

    counter_names = [c["display_name"] for c in first_day["counters"]]
    assert "Menü 1" in counter_names

    m1 = next(c for c in first_day["counters"] if c["display_name"] == "Menü 1")
    assert m1["opening_hours"] == {"start": "11:30", "end": "14:15"}
    assert m1["color"].startswith("#") and len(m1["color"]) == 7

    meal = m1["meals"][0]
    assert meal["name"]
    assert "s" in meal["prices"]
    assert isinstance(meal["components"], list)
    assert isinstance(meal["allergens"], list)


def test_parse_htw_menu_infers_plant_based_from_name():
    raw = _load_fixture("menu_htwcrb.json")
    days = MensaarClient.parse_menu(raw, location="htwcrb")
    assert len(days) == 1

    all_meals = [m for c in days[0]["counters"] for m in c["meals"]]
    plant_meals = [m for m in all_meals if "rein pflanzlich" in m["name"].lower()]
    if plant_meals:
        assert "vegan" in plant_meals[0]["dietary"]
        assert "vegetarian" in plant_meals[0]["dietary"]


def test_bilingual_base_data_merges_de_and_en():
    de = _load_fixture("base_data_de.json")
    en = _load_fixture("base_data_en.json")

    client = MensaarClient()
    client.get_base_data_raw = MagicMock(side_effect=lambda lang="de": de if lang == "de" else en)

    merged = client.get_base_data_bilingual()
    assert "sb" in merged["locations"]
    assert "htwcrb" in merged["locations"]
    assert "hom" in merged["locations"]

    assert merged["notices"]["vn"]["de"] == "vegan"
    assert "vegan" in merged["notices"]["vn"]["en"].lower()
    assert merged["notices"]["la"]["isAllergen"] is True
    assert merged["notices"]["la"]["de"] == "Milch und Laktose"
    assert "milk" in merged["notices"]["la"]["en"].lower()


def test_classify_dietary_edge_cases():
    # Vegan notice implies vegetarian too, and prevents false pork tag on vegan currywurst
    tags = classify_dietary("Vegane Currywurst", notices=["vn", "we"])
    assert "vegan" in tags
    assert "vegetarian" in tags
    assert "pork" not in tags

    # Explicit pork notice
    tags_pork = classify_dietary("Rote Currywurst", notices=["swf", "la"])
    assert "pork" in tags_pork
    assert "vegan" not in tags_pork

    # Beef + organic
    tags_beef = classify_dietary("Mini Bifteki vom Rind", notices=["bio", "la"])
    assert "beef" in tags_beef
    assert "organic" in tags_beef


def test_price_and_food_detectors():
    assert parse_price_float("3,65") == 3.65
    assert parse_price_float("€ 6,70") == 6.7
    assert parse_price_float("") is None

    assert is_fries_meal("Currywurst", ["Pommes Frites", "Salat"]) is True
    assert is_fries_meal("Pasta Pomodoro", ["Blattsalat"]) is False
    assert is_pizza_meal("Flammkuchen mit Tomaten") is True
    assert is_pizza_meal("Pizza Salami") is True
    assert is_pizza_meal("Schnitzel") is False
