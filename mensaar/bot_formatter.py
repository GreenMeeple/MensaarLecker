"""Telegram bot formatting, owl persona, caching, and subscriber persistence."""

from __future__ import annotations

import html
import json
import logging
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from rapidfuzz import fuzz

from mensaar.analytics import compute_stats
from mensaar.client import MensaarClient
from mensaar.config import BERLIN_TZ, DATA_DIR, LOCATIONS_META
from mensaar.storage import load_history

logger = logging.getLogger(__name__)

# Beloved original owl persona & quotes preserved verbatim!
ABOUT = (
    "🦉 I'm the wisest OWL — your friendly helper for Saarbrücken's cafeteria menus❗ "
    "I used my clumsy wings to get what i need from 📜 https://mensaar.de/#/menu/htwcrb "
    "and 📜 https://mensaar.de/#/menu/sb (and Homburg too!). "
    "That's modern technology my youngling 😉\n"
    "🌐 Web app: https://greenmeeple.github.io/MensaarLecker/index.html"
)

HELP = (
    "🦉 I'm the wisest OWL in Saarbrücken, also the hungriest❗ "
    "Of course I know today's menu in UdS, HTW & Homburg...\n\n"
    "<b>Commands:</b>\n"
    "• /menu or /today — Today's UdS &amp; HTW menu\n"
    "• /tomorrow — Tomorrow's menu\n"
    "• /next — Next open Mensa day (handy on weekends/holidays!)\n"
    "• /owl — Interactive owl button panel\n"
    "• /stats — 🍟 French Fries Tracker &amp; 👑 Top Mensa Favourites\n"
    "• /subscribe / /unsubscribe — Daily morning menu push\n\n"
    "Or @tag me in a group to show me your enthusiasm towards food 🔥🔥🔥"
)

NOPE = "🦉 Sorry, I only care about the Mensa menu, and my mental health 💪🏾"

QUOTES = [
    "⌛Time is what we want most but what we use worst, so as your wisdom.",
    "🍎An apple a day keeps my life gray. That's not enough to feed a wise OWL❗",
    "🥈Speech is silver, Slient❗ I need food now❗",
    "The best I can do is to give you today's menu, but the best you can do is to talk to an OWL❓ Ha, Pathetic youngling❗",
    "You know I can talk right❓ No need to HOOT❗",
    "Even an OWL sometimes enjoys the vegan menu🥗, I enjoy how it destroys my digestive system🫃",
    "The second worst thing you can do is to talk to a wise OWL, and the first is going to mensa.",
    "If women cannot do anything but cooking, why don't they call it Womensa❓",
    "I learn you mortal's language so that I can flame you like a phoenix🐦‍🔥",
    "Don't Judge a person unless you've walked in their shoes👞. Don't judge a mensa menu unless that's your 30th time walk in your toilet.🚽",
    "🦉Hoot",
    "🦉Hoot❓",
    "🦉 Hoot❗",
    "🦉 Hoot😡",
    NOPE,
]

MENU_KEYWORDS = [
    "menu", "mensa", "lunch", "essen", "meal", "speiseplan", "cafeteria",
    "food", "mittagessen", "hungry", "htw", "forage", "plan", "cook", "deal",
    "pommes", "fries", "homburg", "mensacafe",
]

CAMPUS_ALIASES: dict[str, str] = {
    "uds": "sb",
    "sb": "sb",
    "saarbrücken": "sb",
    "htw": "htwcrb",
    "htwcrb": "htwcrb",
    "htwcas": "htwcas",
    "hom": "hom",
    "homburg": "hom",
    "b4r1sta": "b4r1sta",
}

DIETARY_ICONS: dict[str, str] = {
    "vegan": "🌱",
    "vegetarian": "🥗",
    "pork": "🐷",
    "poultry": "🍗",
    "beef": "🐄",
    "fish": "🐟",
    "organic": "🌿",
}


def resolve_location(campus: str) -> str:
    """Map legacy names like 'UdS' / 'HTW' or API IDs like 'sb' / 'hom' to a location ID."""
    return CAMPUS_ALIASES.get(campus.strip().lower(), campus.strip().lower())


def is_menu_query(text: str, threshold: int = 80) -> bool:
    """Return True if a free-text message is asking about the Mensa menu."""
    cleaned = re.sub(r"@\w+", "", text or "").lower().strip()
    if not cleaned:
        return False
    return any(fuzz.partial_ratio(cleaned, kw) >= threshold for kw in MENU_KEYWORDS)


def _format_open_status(day_date: str, counters: list[dict[str, Any]], now: datetime) -> str:
    """Compute a human-readable open/closed status string in Europe/Berlin time."""
    today_iso = now.date().isoformat()
    if day_date > today_iso:
        return f"📅 Upcoming ({day_date})"
    if day_date < today_iso:
        return f"📜 Past ({day_date})"

    starts = [c.get("opening_hours", {}).get("start", "11:30") for c in counters]
    ends = [c.get("opening_hours", {}).get("end", "14:15") for c in counters]
    earliest = min(starts) if starts else "11:30"
    latest = max(ends) if ends else "14:15"

    sh, sm = (int(x) for x in earliest.split(":"))
    eh, em = (int(x) for x in latest.split(":"))
    open_dt = now.replace(hour=sh, minute=sm, second=0, microsecond=0)
    close_dt = now.replace(hour=eh, minute=em, second=0, microsecond=0)

    if now < open_dt:
        mins = int((open_dt - now).total_seconds() // 60)
        return f"🕚 Opens in {mins // 60}h {mins % 60}m ({earliest}–{latest})"
    if now <= close_dt:
        mins = int((close_dt - now).total_seconds() // 60)
        return f"🟢 Open now · closes in {mins // 60}h {mins % 60}m"
    return f"🌙 Closed for today (was {earliest}–{latest})"


def _dietary_badge_str(dietary: list[str]) -> str:
    badges = []
    if "vegan" in dietary:
        badges.append("🌱")
    elif "vegetarian" in dietary:
        badges.append("🥗")
    for tag in ("pork", "poultry", "beef", "fish", "organic"):
        if tag in dietary:
            badges.append(DIETARY_ICONS[tag])
    return "".join(badges)


def format_day_menu_html(
    location: str,
    day: dict[str, Any] | None,
    target_date: str,
    next_open_day: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> str:
    """Render a single campus day's menu as clean Telegram HTML."""
    loc_id = resolve_location(location)
    loc_meta = LOCATIONS_META.get(loc_id, {})
    campus_label = html.escape(str(loc_meta.get("short_name") or loc_id.upper()))
    now_dt = now or datetime.now(BERLIN_TZ)

    if not day or not day.get("counters"):
        lines = [f"📍 <b>{campus_label}</b> — {html.escape(target_date)}"]
        lines.append("🌙 <i>Closed / no menu published for this day.</i>")
        if next_open_day:
            next_date = html.escape(str(next_open_day.get("date", "")))
            lines.append(f"👉 Next open menu: <b>{next_date}</b> (use /next)")
        return "\n".join(lines)

    counters = day.get("counters") or []
    status = _format_open_status(day["date"], counters, now_dt)
    lines = [
        f"📍 <b>{campus_label}</b> — <code>{html.escape(day['date'])}</code>",
        f"🕰️ {html.escape(status)}",
    ]

    for counter in counters:
        c_name = html.escape(str(counter.get("display_name") or counter.get("id") or ""))
        oh = counter.get("opening_hours") or {}
        hours_str = f"{oh.get('start', '?')}–{oh.get('end', '?')}"
        lines.append(f"\n<b>▸ {c_name}</b> <i>({html.escape(hours_str)})</i>")

        for meal in counter.get("meals") or []:
            m_name = html.escape(str(meal.get("name") or ""))
            badges = _dietary_badge_str(meal.get("dietary") or [])
            badge_prefix = f"{badges} " if badges else ""
            prices = meal.get("prices") or {}
            price_str = f" · <code>€{html.escape(prices['s'])}</code>" if prices.get("s") else ""
            lines.append(f"  • {badge_prefix}<b>{m_name}</b>{price_str}")

            comps = [
                c.get("name") if isinstance(c, dict) else str(c)
                for c in (meal.get("components") or [])
            ]
            comps = [c for c in comps if c]
            if comps:
                comp_text = html.escape(", ".join(comps[:5]))
                lines.append(f"    <i>↳ {comp_text}</i>")

            allergens = meal.get("allergens") or []
            if allergens:
                alg_text = html.escape(", ".join(allergens[:8]))
                lines.append(f"    ⚠️ <code>{alg_text}</code>")

    return "\n".join(lines)


def format_stats_html(stats: dict[str, Any]) -> str:
    """Format MensaarLecker analytics (Fries Tracker + Top Meals) as Telegram HTML."""
    summary = stats.get("summary") or {}
    fries = stats.get("fries") or {}
    pizza = stats.get("pizza") or {}
    top_meals = (stats.get("leaderboard") or {}).get("all") or []

    lines = [
        "🦉 <b>MensaarLecker Stats &amp; Fries Report</b>",
        f"📊 <b>{summary.get('total_meals', 0)}</b> archived meals across "
        f"<b>{summary.get('days_tracked', 0)}</b> Mensa days "
        f"(since <code>{html.escape(str(summary.get('first_date') or 'N/A'))}</code>)",
        "",
        "🍟 <b>French Fries Tracker</b>",
        f"• Spotted <b>{fries.get('total_appearances', 0)}×</b> on "
        f"<b>{fries.get('days_with_fries', 0)}/{fries.get('open_days', 0)}</b> open days "
        f"(<b>{fries.get('day_rate_pct', 0)}%</b> · ~<b>{fries.get('avg_per_week', 0)}×/week</b>)",
    ]
    if fries.get("next_upcoming"):
        lines.append(f"• Next Fries alert: <b>{html.escape(str(fries['next_upcoming']))}</b> 🚨")
    elif fries.get("last_seen"):
        lines.append(f"• Last seen: <code>{html.escape(str(fries['last_seen']))}</code>")

    lines.append("")
    lines.append(
        f"🍕 <b>Pizza / Flammkuchen Radar:</b> {pizza.get('total_appearances', 0)} sightings"
        + (f" (next: <b>{html.escape(str(pizza['next_upcoming']))}</b>)" if pizza.get("next_upcoming") else "")
    )
    lines.append(
        f"🌱 <b>Plant-based share:</b> {summary.get('veg_pct', 0)}% vegetarian "
        f"({summary.get('vegan_pct', 0)}% vegan)"
    )

    if top_meals:
        lines.append("\n👑 <b>Mensa Ladies' Top 5 Favourites</b>")
        for idx, item in enumerate(top_meals[:5], start=1):
            lines.append(
                f"{idx}. <b>{html.escape(str(item['name']))}</b> — {item['count']}×"
            )

    lines.append(
        "\n🌐 Full dashboard: https://greenmeeple.github.io/MensaarLecker/index.html"
    )
    return "\n".join(lines)


class MenuService:
    """Per-day cached menu provider backed by the fast JSON MensaarClient."""

    def __init__(self, client: MensaarClient | None = None, data_dir: Path = DATA_DIR) -> None:
        self.client = client or MensaarClient()
        self.data_dir = data_dir
        self._cache: dict[str, tuple[str, list[dict[str, Any]]]] = {}

    def get_days(self, location: str, now: datetime | None = None) -> list[dict[str, Any]]:
        loc_id = resolve_location(location)
        today = (now or datetime.now(BERLIN_TZ)).date().isoformat()
        cached = self._cache.get(loc_id)
        if cached and cached[0] == today:
            return cached[1]
        try:
            days = self.client.get_menu(loc_id)
            self._cache[loc_id] = (today, days)
            return days
        except Exception as exc:
            logger.warning("API fetch failed for %s: %s; trying local fallback", loc_id, exc)
            local_current = self.data_dir / "current.json"
            if local_current.exists():
                payload = json.loads(local_current.read_text(encoding="utf-8"))
                return payload.get("menus", {}).get(loc_id, [])
            return []

    def get_menu_for_date(
        self,
        location: str,
        target_date: date | None = None,
        now: datetime | None = None,
    ) -> str:
        now_dt = now or datetime.now(BERLIN_TZ)
        t_date = (target_date or now_dt.date()).isoformat()
        days = self.get_days(location, now=now_dt)
        day_match = next((d for d in days if d.get("date") == t_date), None)
        next_open = next((d for d in days if d.get("date", "") >= t_date and d.get("counters")), None)
        return format_day_menu_html(
            location=location,
            day=day_match,
            target_date=t_date,
            next_open_day=next_open if day_match is None else None,
            now=now_dt,
        )

    def get_next_open_menu(self, location: str, now: datetime | None = None) -> str:
        now_dt = now or datetime.now(BERLIN_TZ)
        today_iso = now_dt.date().isoformat()
        days = self.get_days(location, now=now_dt)
        next_open = next((d for d in days if d.get("date", "") >= today_iso and d.get("counters")), None)
        if not next_open:
            return format_day_menu_html(location, None, today_iso, now=now_dt)
        return format_day_menu_html(
            location=location,
            day=next_open,
            target_date=next_open["date"],
            now=now_dt,
        )

    def get_combined_menu(
        self,
        locations: tuple[str, ...] = ("sb", "htwcrb"),
        day_offset: int = 0,
        next_open: bool = False,
        now: datetime | None = None,
    ) -> str:
        now_dt = now or datetime.now(BERLIN_TZ)
        target = now_dt.date() + timedelta(days=day_offset)
        parts = [
            self.get_next_open_menu(loc, now=now_dt)
            if next_open
            else self.get_menu_for_date(loc, target_date=target, now=now_dt)
            for loc in locations
        ]
        return "\n\n".join(parts)

    def get_stats_message(self) -> str:
        history = load_history(self.data_dir)
        stats = compute_stats(history, reference_date=datetime.now(BERLIN_TZ).date().isoformat())
        return format_stats_html(stats)


class SubscriberStore:
    """Simple JSON-backed store for Telegram chat IDs subscribed to daily morning push."""

    def __init__(self, path: Path | str = "subscribers.json") -> None:
        self.path = Path(path)

    def list_chat_ids(self) -> list[int]:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return sorted({int(x) for x in data})
        except Exception as exc:
            logger.warning("Could not read subscribers file %s: %s", self.path, exc)
        return []

    def _save(self, chat_ids: list[int]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(sorted(set(chat_ids)), indent=2) + "\n", encoding="utf-8")

    def add(self, chat_id: int) -> bool:
        ids = self.list_chat_ids()
        if chat_id in ids:
            return False
        ids.append(chat_id)
        self._save(ids)
        return True

    def remove(self, chat_id: int) -> bool:
        ids = self.list_chat_ids()
        if chat_id not in ids:
            return False
        ids = [i for i in ids if i != chat_id]
        self._save(ids)
        return True
