from __future__ import annotations

import os
import sys
from pathlib import Path

# Auto-switch ke .venv jika dijalankan lewat python sistem
PROJECT_ROOT = Path(__file__).resolve().parent
VENV_PYTHON = PROJECT_ROOT / ".venv" / "bin" / "python"
if VENV_PYTHON.exists() and sys.prefix != str(PROJECT_ROOT / ".venv"):
    os.execv(str(VENV_PYTHON), [str(VENV_PYTHON)] + sys.argv)

import logging
from datetime import datetime

from dotenv import load_dotenv

import backend

PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")

logging.basicConfig(level=logging.INFO, format="%(message)s")


def main() -> int:
    print(f"[{datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S')}] Memulai pembaruan snapshot data Bapanas...")
    total_items = 0

    for level_id in [1, 2, 3]:
        level_name = backend.LEVEL_NAMES.get(level_id, f"Level {level_id}")
        try:
            prices, meta, is_live = backend.fetch_live_data(level_id=level_id, force_refresh=True)
            status_str = "LIVE API" if is_live else "SNAPSHOT FALLBACK"
            print(f"  ✓ Level {level_id} ({level_name}): {len(prices)} komoditas ({status_str}, Tanggal: {meta.get('today_date')})")
            total_items += len(prices)
        except backend.DataSourceError as exc:
            print(f"  ✗ Level {level_id} ({level_name}) Gagal: {exc}", file=sys.stderr)
            return 1

    print(f"Selesai! Total {total_items} komoditas berhasil diperbarui ke direktori data/.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
