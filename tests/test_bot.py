"""Tests for Telegram bot formatting, owl persona preservation, and subscribers."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from mensaar.analytics import compute_stats
from mensaar.bot_formatter import (
    ABOUT,
    HELP,
    NOPE,
    QUOTES,
    SubscriberStore,
    format_day_menu_html,
    format_stats_html,
    is_menu_query,
    resolve_location,
)
from mensaar.config import BERLIN_TZ
from Mensaar_scraper import format_date


def test_owl_persona_preserved():
    assert "wisest OWL" in ABOUT
    assert "hungriest" in HELP
    assert "mental health" in NOPE
    assert len(QUOTES) >= 14
    assert any("Womensa" in q for q in QUOTES)


def test_fuzzy_menu_query_detection():
    assert is_menu_query("Hey @Mensaar_Bot what's for lunch today?") is True
    assert is_menu_query("speiseplan udS") is True
    assert is_menu_query("gib pommes!") is True
    assert is_menu_query("just saying hello") is False


def test_resolve_location_aliases():
    assert resolve_location("UdS") == "sb"
    assert resolve_location("HTW") == "htwcrb"
    assert resolve_location("Homburg") == "hom"


def test_format_day_menu_html_open_and_closed():
    now = datetime(2027, 1, 4, 12, 0, tzinfo=BERLIN_TZ)
    day = {
        "date": "2027-01-04",
        "counters": [
            {
                "id": "Menü 1",
                "display_name": "Menü 1",
                "opening_hours": {"start": "11:30", "end": "14:15"},
                "meals": [
                    {
                        "name": "Chili-Pasta & Knoblauch",
                        "dietary": ["vegan", "vegetarian"],
                        "prices": {"s": "3,10", "m": "5,60", "g": "7,80"},
                        "components": [{"name": "Pommes Frites", "notices": []}],
                        "allergens": ["we"],
                    }
                ],
            }
        ],
    }

    open_msg = format_day_menu_html("UdS", day, "2027-01-04", now=now)
    assert "UdS Saarbrücken" in open_msg
    assert "Open now" in open_msg
    assert "Chili-Pasta &amp; Knoblauch" in open_msg
    assert "€3,10" in open_msg
    assert "🌱" in open_msg

    closed_msg = format_day_menu_html(
        "UdS", None, "2026-12-30", next_open_day=day, now=datetime(2026, 12, 30, 12, 0, tzinfo=BERLIN_TZ)
    )
    assert "Closed" in closed_msg
    assert "2027-01-04" in closed_msg
    assert "/next" in closed_msg


def test_format_stats_html():
    stats = compute_stats(
        [
            {
                "date": "2026-01-05",
                "location": "sb",
                "counter": "Menü 1",
                "meal": "Currywurst",
                "components": ["Pommes Frites"],
                "prices": {"s": "3,65"},
                "dietary": ["pork"],
            }
        ],
        reference_date="2026-01-05",
    )
    msg = format_stats_html(stats)
    assert "French Fries Tracker" in msg
    assert "Currywurst" in msg
    assert "1×" in msg


def test_subscriber_store(tmp_path: Path):
    store = SubscriberStore(tmp_path / "subs.json")
    assert store.list_chat_ids() == []
    assert store.add(12345) is True
    assert store.add(12345) is False
    assert store.add(67890) is True
    assert store.list_chat_ids() == [12345, 67890]
    assert store.remove(12345) is True
    assert store.remove(12345) is False
    assert store.list_chat_ids() == [67890]


def test_legacy_format_date_compat():
    assert format_date("Montag, 21. April 2025") == "2025-04-21"
    assert format_date("invalid") == "0000-00-00"
