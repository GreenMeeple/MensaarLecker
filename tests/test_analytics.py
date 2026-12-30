"""Tests for mensaar.analytics (Fries Tracker, Pizza Radar, Leaderboard, Weekdays)."""

from __future__ import annotations

from mensaar.analytics import compute_stats, normalize_meal_key


def test_normalize_meal_key_collapses_klimateller_prefix():
    assert normalize_meal_key("KlimaTeller: Bami Goreng mit Nudeln") == "bami goreng mit nudeln"
    assert normalize_meal_key("Bami Goreng mit Nudeln") == "bami goreng mit nudeln"
    assert normalize_meal_key("„rein pflanzlich“ Chili-Gemüse") == "chili-gemüse"


def test_compute_stats_fries_leaderboard_and_weekdays():
    history = [
        {
            "date": "2026-01-05",  # Monday
            "location": "sb",
            "counter": "Menü 1",
            "meal": "Currywurst",
            "components": ["Pommes Frites", "Salat"],
            "prices": {"s": "3,65"},
            "dietary": ["pork"],
        },
        {
            "date": "2026-01-05",  # Monday
            "location": "sb",
            "counter": "Menü 2",
            "meal": "KlimaTeller: Bami Goreng mit Nudeln",
            "components": ["Obst"],
            "prices": {"s": "3,10"},
            "dietary": ["vegan", "vegetarian"],
        },
        {
            "date": "2026-01-06",  # Tuesday
            "location": "htwcrb",
            "counter": "Menü 1",
            "meal": "Bami Goreng mit Nudeln",
            "components": ["Salat"],
            "prices": {"s": "3,10"},
            "dietary": ["vegan", "vegetarian"],
        },
        {
            "date": "2026-01-07",  # Wednesday
            "location": "sb",
            "counter": "Mensacafé",
            "meal": "Pizza Salami",
            "components": ["Rucola"],
            "prices": {"s": "4,20"},
            "dietary": ["pork"],
        },
    ]

    stats = compute_stats(history, reference_date="2026-01-06")

    assert stats["summary"]["total_meals"] == 4
    assert stats["summary"]["unique_meals"] == 3  # Bami Goreng collapsed!
    assert stats["summary"]["days_tracked"] == 3
    assert stats["summary"]["vegan_meals"] == 2

    # Fries stats
    assert stats["fries"]["total_appearances"] == 1
    assert stats["fries"]["days_with_fries"] == 1
    assert stats["fries"]["by_location"]["sb"]["appearances"] == 1
    assert stats["fries"]["by_location"]["htwcrb"]["appearances"] == 0

    # Pizza stats
    assert stats["pizza"]["total_appearances"] == 1
    assert stats["pizza"]["next_upcoming"] == "2026-01-07"

    # Leaderboard puts Bami Goreng #1 with count=2
    top = stats["leaderboard"]["all"][0]
    assert top["name"] == "Bami Goreng mit Nudeln"
    assert top["count"] == 2

    # Weekday breakdown has 5 entries (Mon-Fri)
    assert len(stats["weekdays"]) == 5
    monday = stats["weekdays"][0]
    assert monday["label_en"] == "Mon"
    assert monday["fries_day_pct"] == 100.0
