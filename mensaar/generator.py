"""Static site generator producing `index.html` from archived `data/*.json`."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from mensaar.analytics import compute_stats
from mensaar.config import BERLIN_TZ, DATA_DIR, REPO_ROOT
from mensaar.storage import load_json


def _safe_json_for_script(payload: Any) -> str:
    """Serialize JSON safely for embedding inside `<script type="application/json">`."""
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("</", "<\\/")


def render_index_html(
    meta: dict[str, Any],
    current: dict[str, Any],
    history: list[dict[str, Any]],
    stats: dict[str, Any] | None = None,
) -> str:
    """Render the complete, self-contained `index.html` page."""
    ref_date = str(current.get("today") or datetime.now(BERLIN_TZ).date().isoformat())
    computed_stats = stats if stats is not None else compute_stats(history, reference_date=ref_date)

    embedded = {
        "meta": meta,
        "current": current,
        "history": history,
        "stats": computed_stats,
    }
    json_blob = _safe_json_for_script(embedded)
    updated_label = str(current.get("updated_at") or meta.get("updated_at") or ref_date)[:16].replace("T", " ")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>MensaarLecker — Saarland University &amp; HTW Mensa Companion</title>
  <meta name="description" content="Live Saarland University (UdS) &amp; HTW Saar Mensa menus, allergen filters, student prices, and the official French Fries Tracker.">
  <meta name="theme-color" content="#003C71">
  <meta property="og:title" content="MensaarLecker — Saarland Mensa Companion">
  <meta property="og:description" content="Live menus, allergen filters, prices, and French Fries analytics for UdS Saarbrücken, HTW Saar &amp; Homburg.">
  <meta property="og:type" content="website">
  <meta property="og:image" content="src/uds_spirit.jpg">
  <link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
  <link rel="manifest" href="manifest.json">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/styles.css">
  <script>
    (function(){{
      var p = new URLSearchParams(location.search).get("theme");
      var s = localStorage.getItem("mensaar_theme");
      var d = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
      document.documentElement.setAttribute("data-theme", (p === "light" || p === "dark") ? p : (s || (d ? "dark" : "light")));
    }})();
  </script>
</head>
<body>
  <header class="hero">
    <div class="container hero-inner">
      <div class="brand-block">
        <div class="owl-avatar-wrap" title="Hoot Hoot! UdS Owl Spirit">
          <img src="src/uds_spirit.jpg" alt="MensaarLecker UdS Owl Mascot" class="owl-avatar">
        </div>
        <div>
          <div class="brand-title-row">
            <h1 class="brand-title">MensaarLecker</h1>
            <span class="brand-pill">UdS · HTW · Homburg</span>
          </div>
          <p class="brand-subtitle" id="hero-subtitle">Saarland's Mensa companion — live menus, allergens, prices &amp; fries analytics</p>
        </div>
      </div>

      <div class="hero-controls">
        <div class="segmented" role="group" aria-label="Price tier">
          <button type="button" id="tier-s" class="active">€ Stud</button>
          <button type="button" id="tier-m">€ Staff</button>
          <button type="button" id="tier-g">€ Guest</button>
        </div>
        <div class="segmented" role="group" aria-label="Language">
          <button type="button" id="lang-en" class="active">EN</button>
          <button type="button" id="lang-de">DE</button>
        </div>
        <button type="button" class="hero-icon-btn" id="theme-toggle" aria-label="Toggle dark mode">🌙 Dark</button>
        <a href="https://t.me/Mensaar_Bot" target="_blank" rel="noopener noreferrer" class="hero-icon-btn hero-bot-btn">
          🦉 @Mensaar_Bot
        </a>
      </div>
    </div>
  </header>

  <nav class="nav-bar" aria-label="Primary navigation">
    <div class="container nav-inner">
      <div class="nav-tabs" role="tablist">
        <button type="button" role="tab" class="nav-tab active" data-tab="menu" id="tab-btn-menu">🍽️ <span>Menu</span></button>
        <button type="button" role="tab" class="nav-tab" data-tab="stats" id="tab-btn-stats">📊 <span>Stats &amp; Fries</span></button>
        <button type="button" role="tab" class="nav-tab" data-tab="history" id="tab-btn-history">📜 <span>History</span></button>
      </div>
      <div class="nav-meta" id="berlin-clock">
        <span class="live-dot"></span> Updated {updated_label}
      </div>
    </div>
  </nav>

  <main class="container">
    <section id="panel-menu" class="tab-panel active" role="tabpanel">
      <div class="campus-bar" id="campus-bar" aria-label="Campus selector"></div>
      <div class="status-banner" id="status-banner"></div>
      <div class="day-strip" id="day-strip" aria-label="Day selector"></div>
      <div class="filter-panel" id="filter-panel"></div>
      <div class="results-bar" id="results-bar"></div>
      <div id="meals-grid"></div>
    </section>

    <section id="panel-stats" class="tab-panel" role="tabpanel">
      <div class="kpi-grid" id="kpi-grid"></div>
      <div class="analytics-grid">
        <div class="panel-card" id="leaderboard-panel"></div>
        <div class="panel-stack">
          <div class="panel-card" id="fries-meter-panel"></div>
          <div class="panel-card" id="weekday-panel"></div>
          <div class="panel-card" id="counter-panel"></div>
        </div>
      </div>
    </section>

    <section id="panel-history" class="tab-panel" role="tabpanel">
      <div class="history-controls" id="history-controls"></div>
      <div class="table-wrap" id="history-table-wrap"></div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <div>🦉 <strong>MensaarLecker</strong> — Data sourced live from <a href="https://mensaar.de" target="_blank" rel="noopener noreferrer">mensaar.de</a> (Studierendenwerk im Saarland). Last sync: <code>{updated_label}</code>.</div>
      <div class="footer-links">
        <a href="https://t.me/Mensaar_Bot" target="_blank" rel="noopener noreferrer">Telegram Bot</a>
        <a href="https://github.com/GreenMeeple/MensaarLecker" target="_blank" rel="noopener noreferrer">GitHub</a>
        <a href="data/current.json" target="_blank" rel="noopener noreferrer">API JSON</a>
      </div>
    </div>
  </footer>

  <script id="mensaar-data" type="application/json">{json_blob}</script>
  <script src="assets/app.js"></script>
</body>
</html>
"""


def build_site(
    data_dir: Path = DATA_DIR,
    output_path: Path | None = None,
) -> Path:
    """Load `data/*.json`, compute analytics, and write `index.html`."""
    meta = load_json(data_dir / "meta.json", {})
    current = load_json(data_dir / "current.json", {})
    history = load_json(data_dir / "history.json", [])

    html = render_index_html(meta=meta, current=current, history=history)
    dest = output_path or (REPO_ROOT / "index.html")
    dest.write_text(html, encoding="utf-8")
    return dest
