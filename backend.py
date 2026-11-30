from __future__ import annotations

import csv
import io
import json
import logging
import os
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

LEVEL_NAMES = {
    1: "Produsen",
    2: "Pedagang Grosir",
    3: "Konsumen (Eceran)",
}

DEFAULT_API_URL_TEMPLATE = os.environ.get(
    "BAPANAS_API_URL_TEMPLATE",
    "https://api-panelhargav2.badanpangan.go.id/api/front/harga-pangan-informasi?level_harga_id={level_id}",
)

# In-memory memory cache structure: {level_id: {"data": payload, "timestamp": float}}
_CACHE: dict[int, dict[str, Any]] = {}
CACHE_TTL_SECONDS = int(os.environ.get("CACHE_TTL_SECONDS", "30"))


class DataSourceError(Exception):
    """Raised when fetching or parsing data fails and no fallback is available."""


def _get_snapshot_path(level_id: int) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if level_id == 1:
        return DATA_DIR / "bapanas_prices_snapshot.json"
    return DATA_DIR / f"bapanas_prices_snapshot_lvl{level_id}.json"


def _parse_payload(payload: dict[str, Any], level_id: int) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if not isinstance(payload, dict) or payload.get("status") != "success":
        raise DataSourceError("Format respons Bapanas tidak valid atau status bukan success.")

    records = payload.get("data")
    if not isinstance(records, list) or not records:
        raise DataSourceError("Data komoditas dari API kosong.")

    request_data = payload.get("request_data", [])
    req_meta = request_data[0] if (isinstance(request_data, list) and request_data and isinstance(request_data[0], dict)) else {}

    meta = {
        "level_id": level_id,
        "level_name": req_meta.get("level_harga_desc") or LEVEL_NAMES.get(level_id, f"Level {level_id}"),
        "region": req_meta.get("nasional", "Nasional"),
        "today_date": req_meta.get("today", "Hari ini"),
        "yesterday_date": req_meta.get("yesterday", "Kemarin"),
        "fetched_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }

    prices: list[dict[str, Any]] = []
    for row in records:
        if not isinstance(row, dict) or not row.get("name"):
            continue

        try:
            today = float(row.get("today", 0))
            yesterday = float(row.get("yesterday", 0))
        except (ValueError, TypeError):
            today = 0.0
            yesterday = 0.0

        gap = row.get("gap")
        if gap is None:
            gap = today - yesterday
        else:
            try:
                gap = float(gap)
            except (ValueError, TypeError):
                gap = today - yesterday

        gap_percentage = row.get("gap_percentage")
        if gap_percentage is None:
            gap_percentage = (gap / yesterday * 100) if yesterday else 0.0
        else:
            try:
                gap_percentage = float(gap_percentage)
            except (ValueError, TypeError):
                gap_percentage = (gap / yesterday * 100) if yesterday else 0.0

        gap_change = row.get("gap_change")
        if not gap_change:
            gap_change = "up" if gap > 0 else "down" if gap < 0 else "flat"

        prices.append(
            {
                "id": row.get("id"),
                "name": str(row["name"]).strip(),
                "unit": str(row.get("satuan") or "Rp/kg").strip(),
                "today": today,
                "yesterday": yesterday,
                "change": gap,
                "change_percentage": round(gap_percentage, 2),
                "direction": gap_change,
                "color": row.get("gap_color", "gray"),
                "icon": row.get("background") or "",
                "level_id": level_id,
                "level_name": meta["level_name"],
            }
        )

    if not prices:
        raise DataSourceError("Tidak ada data komoditas yang valid untuk diproses.")

    return prices, meta


def fetch_live_data(
    level_id: int = 1,
    force_refresh: bool = False,
    timeout_seconds: int = 8,
) -> tuple[list[dict[str, Any]], dict[str, Any], bool]:
    """
    Mengambil data harga pangan dari API Bapanas secara realtime.
    Mengembalikan (prices, metadata, is_live).
    Jika gagal mengambil data realtime (misal offline/timeout),
    otomatis fallback ke snapshot lokal.
    """
    now = time.time()
    cache_entry = _CACHE.get(level_id)
    snapshot_path = _get_snapshot_path(level_id)

    # Cek in-memory cache jika tidak dipaksa refresh
    if not force_refresh and cache_entry and (now - cache_entry["timestamp"] < CACHE_TTL_SECONDS):
        prices, meta = _parse_payload(cache_entry["payload"], level_id)
        meta["cache_status"] = "in-memory-cached"
        return prices, meta, True

    api_url = DEFAULT_API_URL_TEMPLATE.format(level_id=level_id)
    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    }
    req = Request(api_url, headers=headers)

    try:
        with urlopen(req, timeout=timeout_seconds) as response:
            payload = json.load(response)

        # Validasi struktur
        prices, meta = _parse_payload(payload, level_id)

        # Simpan ke cache memori
        _CACHE[level_id] = {"payload": payload, "timestamp": now}

        # Simpan ke snapshot file lokal untuk fallback offline
        try:
            snapshot_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError as write_err:
            logger.warning(f"Gagal menulis file snapshot: {write_err}")

        meta["is_live"] = True
        meta["source"] = "API Resmi Badan Pangan Nasional (Real-time)"
        return prices, meta, True

    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, DataSourceError) as exc:
        logger.warning(f"Gagal mengambil data realtime level {level_id}: {exc}. Beralih ke fallback snapshot.")
        # Fallback ke snapshot disk
        if snapshot_path.exists():
            try:
                local_payload = json.loads(snapshot_path.read_text(encoding="utf-8"))
                prices, meta = _parse_payload(local_payload, level_id)
                meta["is_live"] = False
                meta["source"] = f"Snapshot Lokal Cadangan ({snapshot_path.name})"
                meta["warning"] = f"API Bapanas sementara tidak dapat dihubungi ({exc}). Menampilkan snapshot lokal terakhir."
                return prices, meta, False
            except Exception as read_err:
                raise DataSourceError(f"API gagal ({exc}) dan snapshot lokal rusak ({read_err}).") from read_err

        # Jika snapshot spesifik level tidak ada dan level bukan 1, coba fallback ke level 1
        default_snap = _get_snapshot_path(1)
        if default_snap.exists():
            try:
                local_payload = json.loads(default_snap.read_text(encoding="utf-8"))
                prices, meta = _parse_payload(local_payload, 1)
                meta["is_live"] = False
                meta["source"] = "Snapshot Lokal Default (Produsen)"
                meta["warning"] = f"Gagal fetch realtime level {level_id}. Menggunakan snapshot level 1."
                return prices, meta, False
            except Exception as read_err:
                raise DataSourceError(f"Gagal total memuat data: {read_err}") from read_err

        raise DataSourceError(f"Tidak dapat terhubung ke API Bapanas ({exc}) dan tidak ada snapshot lokal.") from exc


def calculate_statistics(prices: list[dict[str, Any]]) -> dict[str, Any]:
    """Menghitung ringkasan statistik komoditas."""
    if not prices:
        return {
            "total": 0,
            "average_price": 0.0,
            "average_change": 0.0,
            "rising_count": 0,
            "falling_count": 0,
            "flat_count": 0,
            "top_gainer": None,
            "top_loser": None,
        }

    total = len(prices)
    avg_price = sum(p["today"] for p in prices) / total
    avg_change = sum(p["change_percentage"] for p in prices) / total

    rising = [p for p in prices if p["direction"] == "up"]
    falling = [p for p in prices if p["direction"] == "down"]
    flat = [p for p in prices if p["direction"] == "flat"]

    top_gainer = max(prices, key=lambda p: p["change_percentage"]) if prices else None
    top_loser = min(prices, key=lambda p: p["change_percentage"]) if prices else None

    return {
        "total": total,
        "average_price": round(avg_price, 0),
        "average_change": round(avg_change, 2),
        "rising_count": len(rising),
        "falling_count": len(falling),
        "flat_count": len(flat),
        "top_gainer": top_gainer,
        "top_loser": top_loser,
    }


def filter_and_sort_prices(
    prices: list[dict[str, Any]],
    query: str = "",
    trend: str = "all",
    sort_by: str = "name_asc",
) -> list[dict[str, Any]]:
    """Menyaring dan mengurutkan daftar harga pangan."""
    query_clean = query.strip().casefold()
    trend_clean = trend.strip().lower()

    filtered = prices
    if query_clean:
        filtered = [p for p in filtered if query_clean in p["name"].casefold()]

    if trend_clean in {"up", "down", "flat"}:
        filtered = [p for p in filtered if p["direction"] == trend_clean]

    sort_map = {
        "name_asc": lambda p: p["name"].casefold(),
        "name_desc": lambda p: p["name"].casefold(),
        "price_asc": lambda p: p["today"],
        "price_desc": lambda p: p["today"],
        "change_desc": lambda p: p["change_percentage"],
        "change_asc": lambda p: p["change_percentage"],
    }

    reverse_map = {
        "name_asc": False,
        "name_desc": True,
        "price_asc": False,
        "price_desc": True,
        "change_desc": True,
        "change_asc": False,
    }

    key_fn = sort_map.get(sort_by, sort_map["name_asc"])
    is_reverse = reverse_map.get(sort_by, False)

    return sorted(filtered, key=key_fn, reverse=is_reverse)


def export_to_csv(prices: list[dict[str, Any]]) -> str:
    """Mengonversi daftar harga menjadi teks CSV."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID",
        "Komoditas",
        "Satuan",
        "Harga Hari Ini (Rp)",
        "Harga Kemarin (Rp)",
        "Selisih (Rp)",
        "Perubahan (%)",
        "Tren",
        "Tingkat Pasar",
    ])
    for p in prices:
        writer.writerow([
            p.get("id"),
            p.get("name"),
            p.get("unit"),
            p.get("today"),
            p.get("yesterday"),
            p.get("change"),
            f"{p.get('change_percentage'):+.2f}%",
            p.get("direction"),
            p.get("level_name"),
        ])
    return output.getvalue()


# Compatibility helpers for existing scripts (like update_data.py)
def refresh_price_data(data_path: Path, api_url: str) -> tuple[int, str]:
    prices, meta, _ = fetch_live_data(level_id=1, force_refresh=True)
    return len(prices), meta.get("today_date", "hari ini")


def load_price_data(data_path: Path) -> tuple[list[dict[str, Any]], str]:
    prices, meta, _ = fetch_live_data(level_id=1, force_refresh=False)
    return prices, meta.get("today_date", "hari ini")
