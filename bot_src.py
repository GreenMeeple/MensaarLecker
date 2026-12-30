"""Telegram bot helpers & persona (fast JSON API backed — zero Selenium)."""

from __future__ import annotations

from datetime import date, timedelta

from mensaar.bot_formatter import (
    ABOUT,
    HELP,
    MENU_KEYWORDS,
    NOPE,
    QUOTES,
    MenuService,
    SubscriberStore,
    format_day_menu_html,
    format_stats_html,
    is_menu_query,
    resolve_location,
)

menu_service = MenuService()


def get_menu(mensa: str, day_offset: int = 0) -> str:
    """Return formatted HTML menu for a campus ('UdS', 'HTW', 'Homburg', 'sb', 'htwcrb', 'hom')."""
    target = date.today() + timedelta(days=day_offset) if day_offset else None
    return menu_service.get_menu_for_date(mensa, target_date=target)


def get_next_menu(mensa: str) -> str:
    """Return formatted HTML menu for the next open Mensa day."""
    return menu_service.get_next_open_menu(mensa)


def get_stats() -> str:
    """Return formatted HTML Fries Tracker & Top Meals summary."""
    return menu_service.get_stats_message()


__all__ = [
    "ABOUT",
    "HELP",
    "MENU_KEYWORDS",
    "NOPE",
    "QUOTES",
    "MenuService",
    "SubscriberStore",
    "format_day_menu_html",
    "format_stats_html",
    "get_menu",
    "get_next_menu",
    "get_stats",
    "is_menu_query",
    "menu_service",
    "resolve_location",
]
