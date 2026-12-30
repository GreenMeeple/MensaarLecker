"""MensaarLecker — Saarland University & HTW Saar Mensa API client, archiver, and generator."""

from mensaar.analytics import compute_stats, normalize_meal_key
from mensaar.client import MensaarClient
from mensaar.config import API_BASE, BERLIN_TZ, DEFAULT_LOCATIONS, LOCATIONS_META
from mensaar.storage import (
    load_history,
    merge_menus_into_history,
    save_data_files,
    seed_from_sheets_export,
    sync_all,
    sync_to_google_sheets,
)

__all__ = [
    "API_BASE",
    "BERLIN_TZ",
    "DEFAULT_LOCATIONS",
    "LOCATIONS_META",
    "MensaarClient",
    "compute_stats",
    "load_history",
    "merge_menus_into_history",
    "normalize_meal_key",
    "save_data_files",
    "seed_from_sheets_export",
    "sync_all",
    "sync_to_google_sheets",
]
