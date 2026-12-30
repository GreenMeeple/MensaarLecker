"""Analytics engine: French Fries Tracker, Pizza Radar, Top Meals, Weekday Heatmap."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from datetime import date
from typing import Any

from mensaar.client import parse_price_float
from mensaar.config import is_fries_meal, is_pizza_meal

_PREFIX_RE = re.compile(
    r"^(klima\s*teller\s*:|„?rein\s+pflanzlich“?\s*:?|aktion\s*:|neu\s*:)\s*",
    re.IGNORECASE,
)


def normalize_meal_key(meal_name: str) -> str:
    """Normalize a meal name for frequency grouping (e.g. strip 'KlimaTeller:' prefix)."""
    cleaned = re.sub(r"\s+", " ", (meal_name or "").strip())
    stripped = _PREFIX_RE.sub("", cleaned).strip()
    return stripped.lower()


def _best_display_name(names: list[str]) -> str:
    """Choose the cleanest canonical display title among variants of the same meal."""
    # Prefer the version without 'KlimaTeller:' prefix when available, breaking ties by frequency
    counts = Counter(names)
    return sorted(
        counts.keys(),
        key=lambda n: (bool(_PREFIX_RE.match(n)), -counts[n], len(n)),
    )[0]


def compute_stats(
    history: list[dict[str, Any]],
    reference_date: str | None = None,
) -> dict[str, Any]:
    """Compute comprehensive MensaarLecker statistics from archived history records."""
    ref_day = reference_date or date.today().isoformat()

    total_records = len(history)
    all_dates = sorted({r["date"] for r in history if r.get("date")})
    first_date = all_dates[0] if all_dates else None
    last_date = all_dates[-1] if all_dates else None

    # Per-meal canonical index
    meal_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    # Per-campus counts
    location_counts: Counter[str] = Counter()
    location_days: dict[str, set[str]] = defaultdict(set)
    # Counter breakdown
    counter_counts: Counter[str] = Counter()
    counter_prices: dict[str, list[float]] = defaultdict(list)
    # Fries & pizza tracking
    fries_records: list[dict[str, Any]] = []
    fries_days_all: set[str] = set()
    fries_days_by_loc: dict[str, set[str]] = defaultdict(set)
    fries_count_by_loc: Counter[str] = Counter()
    pizza_records: list[dict[str, Any]] = []
    # Weekday patterns (0=Mon .. 4=Fri)
    weekday_dates: dict[int, set[str]] = defaultdict(set)
    weekday_meals: Counter[int] = Counter()
    weekday_vegan: Counter[int] = Counter()
    weekday_veg: Counter[int] = Counter()
    weekday_fries_days: dict[int, set[str]] = defaultdict(set)

    vegan_total = 0
    veg_total = 0

    for rec in history:
        d_str = str(rec.get("date", ""))[:10]
        loc = str(rec.get("location", "sb"))
        counter = str(rec.get("counter", "")).strip() or "Other"
        meal = str(rec.get("meal", "")).strip()
        comps = list(rec.get("components") or [])
        dietary = set(rec.get("dietary") or [])
        prices = rec.get("prices") or {}

        if not d_str or not meal:
            continue

        key = normalize_meal_key(meal)
        meal_groups[key].append(rec)

        location_counts[loc] += 1
        location_days[loc].add(d_str)
        counter_counts[counter] += 1

        s_price = parse_price_float(prices.get("s"))
        if s_price is not None:
            counter_prices[counter].append(s_price)

        if "vegan" in dietary:
            vegan_total += 1
        if "vegetarian" in dietary or "vegan" in dietary:
            veg_total += 1

        has_fries = is_fries_meal(meal, comps)
        if has_fries:
            fries_records.append(rec)
            fries_days_all.add(d_str)
            fries_days_by_loc[loc].add(d_str)
            fries_count_by_loc[loc] += 1

        if is_pizza_meal(meal, comps):
            pizza_records.append(rec)

        try:
            wd = date.fromisoformat(d_str).weekday()
        except ValueError:
            wd = -1
        if 0 <= wd <= 4:
            weekday_dates[wd].add(d_str)
            weekday_meals[wd] += 1
            if "vegan" in dietary:
                weekday_vegan[wd] += 1
            if "vegetarian" in dietary or "vegan" in dietary:
                weekday_veg[wd] += 1
            if has_fries:
                weekday_fries_days[wd].add(d_str)

    # Meal frequency lookup & leaderboard
    meal_frequency: dict[str, dict[str, Any]] = {}
    leaderboard_all: list[dict[str, Any]] = []
    leaderboard_by_location: dict[str, list[dict[str, Any]]] = {}

    for key, recs in meal_groups.items():
        dates_seen = sorted({r["date"] for r in recs})
        locs = sorted({r["location"] for r in recs})
        display = _best_display_name([r["meal"] for r in recs])
        dietary_union = sorted({t for r in recs for t in (r.get("dietary") or [])})
        top_counter = Counter(r["counter"] for r in recs).most_common(1)[0][0]
        entry = {
            "key": key,
            "name": display,
            "count": len(recs),
            "first_seen": dates_seen[0],
            "last_seen": dates_seen[-1],
            "locations": locs,
            "counter": top_counter,
            "dietary": dietary_union,
        }
        meal_frequency[key] = {
            "count": entry["count"],
            "first_seen": entry["first_seen"],
            "last_seen": entry["last_seen"],
            "locations": locs,
        }
        leaderboard_all.append(entry)

    leaderboard_all.sort(key=lambda e: (-e["count"], -len(e["locations"]), e["name"].lower()))

    for loc in sorted(location_counts.keys()):
        loc_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for rec in history:
            if rec.get("location") == loc and rec.get("meal"):
                loc_groups[normalize_meal_key(rec["meal"])].append(rec)
        loc_board = []
        for key, recs in loc_groups.items():
            dates_seen = sorted({r["date"] for r in recs})
            loc_board.append(
                {
                    "key": key,
                    "name": _best_display_name([r["meal"] for r in recs]),
                    "count": len(recs),
                    "first_seen": dates_seen[0],
                    "last_seen": dates_seen[-1],
                    "counter": Counter(r["counter"] for r in recs).most_common(1)[0][0],
                    "dietary": sorted({t for r in recs for t in (r.get("dietary") or [])}),
                }
            )
        loc_board.sort(key=lambda e: (-e["count"], e["name"].lower()))
        leaderboard_by_location[loc] = loc_board[:15]

    # Fries stats
    total_open_days = len(all_dates)
    fries_day_list = sorted(fries_days_all)
    fries_pct = round((len(fries_day_list) / total_open_days) * 100, 1) if total_open_days else 0.0
    fries_avg_per_week = round((len(fries_day_list) / total_open_days) * 5, 2) if total_open_days else 0.0
    past_fries = [d for d in fries_day_list if d <= ref_day]
    upcoming_fries = [d for d in fries_day_list if d >= ref_day]

    fries_by_location = {}
    for loc in sorted(location_counts.keys()):
        loc_open = len(location_days[loc])
        loc_f_days = len(fries_days_by_loc[loc])
        fries_by_location[loc] = {
            "appearances": fries_count_by_loc[loc],
            "days_with_fries": loc_f_days,
            "open_days": loc_open,
            "day_rate_pct": round((loc_f_days / loc_open) * 100, 1) if loc_open else 0.0,
            "avg_per_week": round((loc_f_days / loc_open) * 5, 2) if loc_open else 0.0,
        }

    # Pizza stats
    pizza_dates = sorted({r["date"] for r in pizza_records})
    pizza_past = [d for d in pizza_dates if d <= ref_day]
    pizza_upcoming = [d for d in pizza_dates if d >= ref_day]

    # Weekday heatmap (Mon..Fri)
    weekday_labels = [
        ("Mon", "Mo"),
        ("Tue", "Di"),
        ("Wed", "Mi"),
        ("Thu", "Do"),
        ("Fri", "Fr"),
    ]
    weekdays = []
    for wd in range(5):
        n_days = len(weekday_dates[wd])
        n_meals = weekday_meals[wd]
        f_days = len(weekday_fries_days[wd])
        weekdays.append(
            {
                "weekday": wd,
                "label_en": weekday_labels[wd][0],
                "label_de": weekday_labels[wd][1],
                "days": n_days,
                "meals": n_meals,
                "avg_meals_per_day": round(n_meals / n_days, 1) if n_days else 0.0,
                "vegan_pct": round((weekday_vegan[wd] / n_meals) * 100, 1) if n_meals else 0.0,
                "veg_pct": round((weekday_veg[wd] / n_meals) * 100, 1) if n_meals else 0.0,
                "fries_day_pct": round((f_days / n_days) * 100, 1) if n_days else 0.0,
            }
        )

    # Counter breakdown
    counters = []
    for name, cnt in counter_counts.most_common():
        plist = counter_prices.get(name, [])
        counters.append(
            {
                "name": name,
                "count": cnt,
                "share_pct": round((cnt / total_records) * 100, 1) if total_records else 0.0,
                "avg_student_price": round(sum(plist) / len(plist), 2) if plist else None,
            }
        )

    return {
        "summary": {
            "total_meals": total_records,
            "unique_meals": len(meal_groups),
            "days_tracked": total_open_days,
            "first_date": first_date,
            "last_date": last_date,
            "vegan_meals": vegan_total,
            "veg_meals": veg_total,
            "vegan_pct": round((vegan_total / total_records) * 100, 1) if total_records else 0.0,
            "veg_pct": round((veg_total / total_records) * 100, 1) if total_records else 0.0,
            "locations_tracked": len(location_counts),
        },
        "fries": {
            "total_appearances": len(fries_records),
            "days_with_fries": len(fries_day_list),
            "open_days": total_open_days,
            "day_rate_pct": fries_pct,
            "avg_per_week": fries_avg_per_week,
            "last_seen": past_fries[-1] if past_fries else (fries_day_list[-1] if fries_day_list else None),
            "next_upcoming": upcoming_fries[0] if upcoming_fries else None,
            "by_location": fries_by_location,
        },
        "pizza": {
            "total_appearances": len(pizza_records),
            "days_with_pizza": len(pizza_dates),
            "last_seen": pizza_past[-1] if pizza_past else (pizza_dates[-1] if pizza_dates else None),
            "next_upcoming": pizza_upcoming[0] if pizza_upcoming else None,
            "recent_meals": [
                {"date": r["date"], "location": r["location"], "counter": r["counter"], "meal": r["meal"]}
                for r in sorted(pizza_records, key=lambda x: x["date"], reverse=True)[:5]
            ],
        },
        "leaderboard": {
            "all": leaderboard_all[:15],
            "by_location": leaderboard_by_location,
        },
        "weekdays": weekdays,
        "counters": counters,
        "meal_frequency": meal_frequency,
    }
