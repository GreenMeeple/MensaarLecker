#!/usr/bin/env python3
"""Static site generator entrypoint — builds `index.html` from `data/*.json`."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from mensaar.config import DATA_DIR, REPO_ROOT
from mensaar.generator import build_site
from mensaar.storage import sync_all


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate MensaarLecker static site (index.html)")
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Refresh data/*.json from mensaar.de API before generating HTML",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DATA_DIR,
        help="Directory containing meta.json, current.json, and history.json",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "index.html",
        help="Output HTML path (defaults to repo root index.html)",
    )
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if args.fetch or not (args.data_dir / "current.json").exists():
        print("🔄 Fetching fresh menus from mensaar.de...")
        sync_all(data_dir=args.data_dir, sync_sheets=False)

    dest = build_site(data_dir=args.data_dir, output_path=args.output)
    print(f"✅ Generated {dest} ({dest.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
