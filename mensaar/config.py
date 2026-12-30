"""Configuration, campus metadata, allergen groups, and dietary classification."""

from __future__ import annotations

import re
from pathlib import Path
from zoneinfo import ZoneInfo

API_BASE = "https://mensaar.de/api/2/TFtD8CTykAXXwrW4WBU4/1"
USER_AGENT = "MensaarLecker/2.0 (+https://github.com/GreenMeeple/MensaarLecker)"
TIMEZONE_NAME = "Europe/Berlin"
BERLIN_TZ = ZoneInfo(TIMEZONE_NAME)

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"

# Ordered campus metadata (primary campuses appear first in the UI switcher)
LOCATIONS_META: dict[str, dict[str, object]] = {
    "sb": {
        "short_name": "UdS Saarbrücken",
        "name_de": "Mensa / Mensacafé Saarbrücken (UdS)",
        "name_en": "Saarbrücken Mensa / Mensacafé (UdS)",
        "group": "UdS",
        "primary": True,
        "default_hours": {"start": "11:30", "end": "14:15"},
        "web_url": "https://mensaar.de/#/menu/sb",
    },
    "htwcrb": {
        "short_name": "HTW CRB",
        "name_de": "Mensa HTW Saar CRB",
        "name_en": "HTW Saar CRB Mensa",
        "group": "HTW",
        "primary": True,
        "default_hours": {"start": "11:00", "end": "14:15"},
        "web_url": "https://mensaar.de/#/menu/htwcrb",
    },
    "hom": {
        "short_name": "UdS Homburg",
        "name_de": "Mensa Homburg (UdS)",
        "name_en": "Homburg Mensa (UdS Medical)",
        "group": "UdS",
        "primary": True,
        "default_hours": {"start": "11:15", "end": "14:00"},
        "web_url": "https://mensaar.de/#/menu/hom",
    },
    "htwcas": {
        "short_name": "HTW CAS",
        "name_de": "Mensa HTW Saar CAS",
        "name_en": "HTW Saar CAS Mensa",
        "group": "HTW",
        "primary": True,
        "default_hours": {"start": "11:00", "end": "14:15"},
        "web_url": "https://mensaar.de/#/menu/htwcas",
    },
    "b4r1sta": {
        "short_name": "Café B4.r1sta",
        "name_de": "Café B4.r1sta (UdS)",
        "name_en": "Café B4.r1sta (UdS)",
        "group": "UdS",
        "primary": True,
        "default_hours": {"start": "11:30", "end": "14:30"},
        "web_url": "https://mensaar.de/#/menu/b4r1sta",
    },
    "htwgtb": {
        "short_name": "HTW Göttelborn",
        "name_de": "Cafeteria HTW Göttelborn",
        "name_en": "HTW Göttelborn Cafeteria",
        "group": "HTW",
        "primary": False,
        "default_hours": {"start": "11:30", "end": "14:00"},
        "web_url": "https://mensaar.de/#/menu/htwgtb",
    },
    "hbk": {
        "short_name": "HBK Saar",
        "name_de": "Cafeteria HBK Saar",
        "name_en": "HBK Saar Cafeteria",
        "group": "Other",
        "primary": False,
        "default_hours": {"start": "11:30", "end": "14:00"},
        "web_url": "https://mensaar.de/#/menu/hbk",
    },
    "mensagarten": {
        "short_name": "Mensagarten",
        "name_de": "Mensagarten (UdS)",
        "name_en": "Mensagarten Foodtruck (UdS)",
        "group": "UdS",
        "primary": False,
        "default_hours": {"start": "11:30", "end": "14:30"},
        "web_url": "https://mensaar.de/#/menu/mensagarten",
    },
    "musiksb": {
        "short_name": "HfM Saar",
        "name_de": "Cafeteria Hochschule für Musik Saar",
        "name_en": "University of Music Saar Cafeteria",
        "group": "Other",
        "primary": False,
        "default_hours": {"start": "11:30", "end": "14:00"},
        "web_url": "https://mensaar.de/#/menu/musiksb",
    },
}

DEFAULT_LOCATIONS = ["sb", "htwcrb", "hom", "htwcas", "b4r1sta", "htwgtb", "hbk"]

# Student-friendly allergen exclusion groups mapped to mensaar.de notice codes
ALLERGEN_GROUPS: list[dict[str, object]] = [
    {
        "id": "gluten",
        "emoji": "🌾",
        "label_de": "Gluten",
        "label_en": "Gluten",
        "codes": ["gl", "we", "ro", "ge", "ha", "di", "ka"],
    },
    {
        "id": "lactose",
        "emoji": "🥛",
        "label_de": "Milch / Laktose",
        "label_en": "Milk / Lactose",
        "codes": ["la", "me"],
    },
    {
        "id": "egg",
        "emoji": "🥚",
        "label_de": "Ei",
        "label_en": "Egg",
        "codes": ["ei"],
    },
    {
        "id": "nuts",
        "emoji": "🥜",
        "label_de": "Nüsse & Erdnüsse",
        "label_en": "Nuts & Peanuts",
        "codes": ["nu", "en", "ma", "has", "wa", "kas", "pe", "pi", "mq", "pa"],
    },
    {
        "id": "soy",
        "emoji": "🫘",
        "label_de": "Soja",
        "label_en": "Soy",
        "codes": ["so"],
    },
    {
        "id": "fish",
        "emoji": "🐟",
        "label_de": "Fisch & Meeresfrüchte",
        "label_en": "Fish & Seafood",
        "codes": ["fi", "kr", "wt"],
    },
    {
        "id": "celery",
        "emoji": "🥬",
        "label_de": "Sellerie",
        "label_en": "Celery",
        "codes": ["sl"],
    },
    {
        "id": "mustard",
        "emoji": "🟡",
        "label_de": "Senf",
        "label_en": "Mustard",
        "codes": ["snf"],
    },
    {
        "id": "sesame",
        "emoji": "⚪",
        "label_de": "Sesam",
        "label_en": "Sesame",
        "codes": ["se"],
    },
    {
        "id": "sulfites",
        "emoji": "🧪",
        "label_de": "Sulfite",
        "label_en": "Sulfites",
        "codes": ["sw"],
    },
    {
        "id": "alcohol",
        "emoji": "🍷",
        "label_de": "Alkohol",
        "label_en": "Alcohol",
        "codes": ["al"],
    },
    {
        "id": "pork",
        "emoji": "🐷",
        "label_de": "Schweinefleisch",
        "label_en": "Pork",
        "codes": ["swf"],
    },
]

# Known allergen codes from mensaar.de getBaseData (fallback if base data not loaded)
DEFAULT_ALLERGEN_CODES: set[str] = {
    "gl", "kr", "ei", "fi", "en", "so", "la", "lab", "sl", "snf",
    "se", "sw", "lu", "wt", "we", "ro", "ge", "ha", "di", "ka",
    "nu", "ma", "has", "wa", "kas", "pe", "pi", "mq", "pa",
}

FRIES_PATTERNS = re.compile(
    r"\b(pommes(\s+frites)?|french\s+fries|süßkartoffelpommes|kartoffelpommes|frites)\b",
    re.IGNORECASE,
)
PIZZA_PATTERNS = re.compile(
    r"\b(pizza|pinsa|flammkuchen|lahmacun)\b",
    re.IGNORECASE,
)

_VEGAN_RE = re.compile(r"\b(vegan\w*|rein\s+pflanzlich)\b", re.IGNORECASE)
_VEG_RE = re.compile(r"\b(vegetarisch\w*|veggie)\b", re.IGNORECASE)
_PORK_RE = re.compile(
    r"\b(schwein\w*|schinken|speck|bacon|salami|kasseler|bockwurst|currywurst|bratwurst|schnitzel\s+vom\s+schwein)\b",
    re.IGNORECASE,
)
_NO_PORK_RE = re.compile(r"\bohne\s+schwein\w*\b", re.IGNORECASE)
_POULTRY_RE = re.compile(
    r"\b(hähnchen\w*|hühn\w*|pute\w*|geflügel\w*|ente\w*|chicken)\b",
    re.IGNORECASE,
)
_BEEF_RE = re.compile(
    r"\b(rind\w*|bifteki|köttbullar|kalb\w*|beef|lamm\w*)\b",
    re.IGNORECASE,
)
_FISH_RE = re.compile(
    r"\b(fisch\w*|lachs\w*|seelachs\w*|forelle\w*|thunfisch\w*|scholle\w*|kabeljau\w*|matjes|garnele\w*)\b",
    re.IGNORECASE,
)


def classify_dietary(
    meal_name: str,
    notices: list[str] | set[str] | None = None,
    component_notices: list[str] | set[str] | None = None,
) -> list[str]:
    """Return normalized dietary tags derived from API notices and meal name heuristics."""
    code_set = set(notices or [])
    all_codes = code_set | set(component_notices or [])
    tags: set[str] = set()
    name = meal_name or ""

    # Plant-based tags from API notices or explicit meal text
    if "vn" in code_set or _VEGAN_RE.search(name):
        tags.add("vegan")
        tags.add("vegetarian")
    elif "ve" in code_set or _VEG_RE.search(name):
        tags.add("vegetarian")

    # Animal / protein notices
    if "swf" in all_codes:
        tags.add("pork")
    if "gf" in all_codes:
        tags.add("poultry")
    if "fi" in all_codes or "fnf" in all_codes:
        tags.add("fish")

    # Only infer meat from text if meal is not explicitly vegan/vegetarian
    is_plant_based = "vegan" in tags or "vegetarian" in tags
    if not is_plant_based:
        if "pork" not in tags and not _NO_PORK_RE.search(name) and _PORK_RE.search(name):
            # Avoid tagging poultry sausages/currywurst as pork
            if not _POULTRY_RE.search(name) and not _BEEF_RE.search(name):
                tags.add("pork")
        if "poultry" not in tags and _POULTRY_RE.search(name):
            tags.add("poultry")
        if _BEEF_RE.search(name):
            tags.add("beef")
        if "fish" not in tags and _FISH_RE.search(name):
            tags.add("fish")

    # Positive / attribute badges
    if "bio" in all_codes or "biologische" in name.lower():
        tags.add("organic")
    if "nla" in code_set:
        tags.add("lactose_free")
    if "nsf" in code_set:
        tags.add("pork_free")
    if "al" in all_codes:
        tags.add("alcohol")

    # Canonical priority ordering for display
    order = [
        "vegan",
        "vegetarian",
        "organic",
        "lactose_free",
        "pork_free",
        "poultry",
        "beef",
        "fish",
        "pork",
        "alcohol",
    ]
    return [t for t in order if t in tags]


def is_fries_meal(meal_name: str, components: list[str] | None = None) -> bool:
    """Return True if the meal or any of its components includes French Fries / Pommes."""
    texts = [meal_name or ""] + list(components or [])
    return any(FRIES_PATTERNS.search(t) for t in texts if t)


def is_pizza_meal(meal_name: str, components: list[str] | None = None) -> bool:
    """Return True if the meal is a pizza / pinsa / flammkuchen / lahmacun."""
    texts = [meal_name or ""] + list(components or [])
    return any(PIZZA_PATTERNS.search(t) for t in texts if t)
