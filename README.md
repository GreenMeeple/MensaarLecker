# 🦉🍽️ MensaarLecker — Saarland's Mensa Companion

[![CI](https://github.com/GreenMeeple/MensaarLecker/actions/workflows/ci.yml/badge.svg)](https://github.com/GreenMeeple/MensaarLecker/actions/workflows/ci.yml)
[![Update Mensaar Menu](https://github.com/GreenMeeple/MensaarLecker/actions/workflows/update_menu.yml/badge.svg)](https://github.com/GreenMeeple/MensaarLecker/actions/workflows/update_menu.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Telegram Bot](https://img.shields.io/badge/Telegram-@Mensaar__Bot-26A5E4?logo=telegram&logoColor=white)](https://t.me/Mensaar_Bot)

> As an [UdS](https://www.uni-saarland.de/) or [htw saar](https://www.htwsaar.de/) student, are you tired of seeing French Fries 🍟 three times a week, hunting for the best pizza 🍕 in the Mensacafé, or decoding cryptic allergen numbers at 11:25 AM?
>
> **MensaarLecker** fetches live menus directly from `mensaar.de`, archives every dish across Saarland campuses, tracks French Fries & Mensa Ladies' favourites, and delivers everything via a fast static web app and the wisest (and hungriest) Telegram owl: **[@Mensaar_Bot](https://t.me/Mensaar_Bot)**.

🌐 **Live Web App:** [greenmeeple.github.io/MensaarLecker](https://greenmeeple.github.io/MensaarLecker/index.html)
🤖 **Telegram Bot:** [@Mensaar_Bot](https://t.me/Mensaar_Bot)

---

## 📸 Screenshots

### Live Menu Explorer (Multi-Campus, Allergen Filters & Student Prices)
![MensaarLecker Menu View](./src/main.png)

### 🍟 French Fries Tracker, 👑 Mensa Ladies' Favourites & Weekday Heatmap
![MensaarLecker Stats & Fries Dashboard](./src/menu.png)

### 🌙 Dark Mode & 🦉 Telegram Owl Bot
![MensaarLecker Dark Mode](./src/dark.png)

![Telegram Bot @Mensaar_Bot](./src/bot.png)

---

## ✨ Features

### 🌐 Static Web App (`index.html`)
- **Multi-Campus Coverage**: UdS Saarbrücken (`sb`), HTW CRB (`htwcrb`), UdS Homburg (`hom`), HTW CAS (`htwcas`), Café B4.r1sta (`b4r1sta`), HTW Göttelborn (`htwgtb`), and HBK Saar (`hbk`).
- **Today + Upcoming Week**: Browse the entire upcoming week's menu with live `Europe/Berlin` open/closes-in status badges and a friendly closed-day banner with one-click jump to the next open day.
- **Interactive Dietary & Allergen Filtering**: One-tap filters for **🌱 Vegan**, **🥗 Vegetarian**, **🚫🐷 Pork-free**, **🍟 With Fries**, instant search, and a persistent **Hide Allergens** drawer covering all 51 official `mensaar.de` notices in **DE & EN**.
- **Student / Staff / Guest Price Switcher**: Toggle pricing tiers (`€ Stud` / `€ Staff` / `€ Guest`) with full three-tier hover tooltips.
- **Historical Frequency Badges**: Every meal card shows how often a dish has been served (`🔥 Served 4× · Last 2027-01-04` or `✨ New / Rare!`) — click any badge to inspect its full history.
- **Analytics & Fun Stats**:
  - **🍟 French Fries Tracker**: total sightings, percentage of open days, weekly average, campus comparison, and next upcoming Fries alert.
  - **🍕 Pizza & Flammkuchen Radar**: track Mensacafé pizza & flammkuchen sightings.
  - **👑 Mensa Ladies' Favourites**: Top-15 most frequently served dishes filterable by campus.
  - **📅 Weekday Pattern Heatmap** & **🏪 Counter Breakdown**.
- **Fast History Explorer**: Search, filter, sort, paginate, and export CSV across the entire archived history since September 2024 — zero jQuery bloat, works 100% offline.
- **Dark/Light Mode**, **DE/EN UI**, and **PWA Manifest** for adding to your phone home screen.

### 🦉 Telegram Bot (`@Mensaar_Bot`)
Powered directly by the fast `mensaar.de` JSON API (no Selenium!) with per-day caching, clean HTML formatting, prices, dietary badges, allergen codes, and the beloved owl personality:

| Command | Description |
| --- | --- |
| `/start` | Meet the wisest (and hungriest) owl in Saarbrücken |
| `/menu` or `/today` | Today's UdS & HTW menu (or pass campus: `/menu hom`, `/menu htw`) |
| `/tomorrow` | Tomorrow's menu |
| `/next` | Next open Mensa day (great on weekends & semester breaks!) |
| `/owl` | Interactive button panel (UdS, HTW, Homburg, Next Open Day, Stats, Hoot) |
| `/stats` | 🍟 French Fries Tracker & 👑 Top 5 Mensa Favourites |
| `/subscribe` / `/unsubscribe` | Opt in/out of weekday morning menu pushes |
| `@Mensaar_Bot <text>` | Mention the owl in group chats with food keywords! |

---

## 🏗️ Architecture

```mermaid
flowchart LR
    API["mensaar.de v2 JSON API<br/>(getBaseData + getMenu/*)"] --> Client["mensaar/client.py<br/>(requests + retries)"]
    Client --> Sync["Mensaar_scraper.py<br/>(mensaar/storage.py)"]
    Sync --> Data["data/*.json<br/>(meta, current, history)"]
    Sync -. "Optional (if credentials.json)" .-> Sheets["Google Sheets<br/>(Menu_uds / Menu_htw)"]
    Data --> Analytics["mensaar/analytics.py<br/>(Fries, Pizza, Top 15, Heatmap)"]
    Data --> Gen["generate_menu.py<br/>(mensaar/generator.py)"]
    Analytics --> Gen
    Gen --> Site["index.html + assets/*<br/>(GitHub Pages)"]
    Client --> Bot["telegram_bot.py<br/>(@Mensaar_Bot)"]
    Data --> Bot
```

GitHub Actions (`.github/workflows/update_menu.yml`) runs automatically on weekdays at **06:00 & 10:00 UTC**, refreshing `data/*.json` and rebuilding `index.html` in seconds with zero browser/Selenium overhead.

---

## 🚀 Local Development

```bash
# 1. Clone and install dependencies
git clone https://github.com/GreenMeeple/MensaarLecker.git
cd MensaarLecker
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Fetch live menus from mensaar.de and update data/*.json
python3 Mensaar_scraper.py

# 3. Generate the static web app (index.html)
python3 generate_menu.py

# 4. Preview locally
python3 -m http.server 8000
# Open http://localhost:8000/index.html
```

### Running Tests & Linter

```bash
pip install pytest ruff
ruff check .
pytest -v
```

### Self-Hosting `@Mensaar_Bot`

```bash
cp .env.example .env
# Edit .env and set TOKEN=<your-telegram-bot-token>
python3 telegram_bot.py
```

Or run with Docker:

```bash
docker build -t mensaar-bot .
docker run --rm --env-file .env -v $(pwd)/subscribers.json:/app/subscribers.json mensaar-bot
```

---

## 📁 Project Structure

```text
.
├── mensaar/
│   ├── __init__.py          # Public package exports
│   ├── config.py            # Campus metadata, allergen groups, dietary classifier
│   ├── client.py            # Resilient mensaar.de v2 JSON API client
│   ├── storage.py           # History archiver, deduplicator, optional Sheets sync
│   ├── analytics.py         # Fries Tracker, Pizza Radar, Leaderboard, Heatmap
│   ├── generator.py         # Static site builder (index.html)
│   └── bot_formatter.py     # Telegram HTML formatter, owl persona, subscriber store
├── assets/
│   ├── styles.css           # Responsive light/dark theme stylesheet
│   ├── app.js               # Zero-dependency interactive frontend
│   └── favicon.svg          # UdS owl SVG favicon
├── data/
│   ├── meta.json            # Campuses, bilingual DE/EN notices, allergen groups
│   ├── current.json         # Latest live menus across Saarland campuses
│   └── history.json         # Deduplicated historical archive (since 2024-09-25)
├── tests/                   # Offline pytest suite with recorded API fixtures
├── .github/workflows/
│   ├── update_menu.yml      # Scheduled weekday menu sync & Pages rebuild
│   └── ci.yml               # Ruff lint + pytest CI
├── Mensaar_scraper.py       # CLI entrypoint for syncing data
├── generate_menu.py         # CLI entrypoint for generating index.html
├── telegram_bot.py          # Telegram bot entrypoint
├── bot_src.py               # Backward-compatible bot helpers
├── index.html               # Generated GitHub Pages entrypoint
├── manifest.json            # PWA manifest
├── Dockerfile               # Container image for the Telegram bot
├── requirements.txt         # Runtime dependencies
└── LICENSE                  # MIT License
```

---

## 📄 License

MIT © 2025–2026 Alex Li ([GreenMeeple](https://github.com/GreenMeeple)). Menu data belongs to Studierendenwerk im Saarland ([mensaar.de](https://mensaar.de)).
