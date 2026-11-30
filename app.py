from __future__ import annotations

import os
import sys
from pathlib import Path

# Auto-switch ke .venv jika dijalankan lewat python sistem
BASE_DIR = Path(__file__).resolve().parent
VENV_DIR = BASE_DIR / ".venv"
VENV_PYTHON = VENV_DIR / "bin" / "python"

if VENV_PYTHON.exists() and sys.prefix != str(VENV_DIR):
    os.execv(str(VENV_PYTHON), [str(VENV_PYTHON)] + sys.argv)

import json
import logging
import time

try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass

from flask import Flask, Response, jsonify, render_template, request

from backend import (
    DataSourceError,
    calculate_statistics,
    export_to_csv,
    fetch_live_data,
    filter_and_sort_prices,
)

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(message)s")
logger = logging.getLogger("pantau_pangan")

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "pantau-pangan-uts-2026")


@app.route("/")
def index():
    """Halaman Utama Dashboard PantauPangan."""
    try:
        raw_prices, meta, is_live = fetch_live_data(level_id=1, force_refresh=False)
    except DataSourceError:
        raw_prices, meta, is_live = [], {"level_id": 1, "is_live": False, "level_name": "Produsen"}, False

    stats = calculate_statistics(raw_prices)
    bootstrap_data = {
        "status": "success",
        "data": raw_prices,
        "meta": meta,
        "stats": stats,
    }
    return render_template(
        "index.html",
        initial_data_json=json.dumps(bootstrap_data),
    )


@app.route("/api/prices", methods=["GET"])
def api_prices():
    """Endpoint REST API Real-time Data Komoditas."""
    try:
        level_id = int(request.args.get("level_id", 1))
    except (ValueError, TypeError):
        level_id = 1

    query = request.args.get("q", "")
    trend = request.args.get("trend", "all")
    sort_by = request.args.get("sort", "name_asc")
    force_refresh = request.args.get("refresh", "0").lower() in {"1", "true", "yes"}

    try:
        raw_prices, meta, is_live = fetch_live_data(
            level_id=level_id,
            force_refresh=force_refresh,
        )
    except DataSourceError as exc:
        return jsonify({
            "status": "error",
            "message": str(exc),
            "data": [],
            "meta": {"level_id": level_id, "is_live": False},
            "stats": {},
        }), 503

    stats = calculate_statistics(raw_prices)
    filtered_prices = filter_and_sort_prices(raw_prices, query=query, trend=trend, sort_by=sort_by)

    return jsonify({
        "status": "success",
        "data": filtered_prices,
        "meta": meta,
        "stats": stats,
        "filtered_count": len(filtered_prices),
        "total_count": len(raw_prices),
    })


@app.route("/api/export", methods=["GET"])
def api_export():
    """Download data komoditas ke format CSV."""
    try:
        level_id = int(request.args.get("level_id", 1))
    except (ValueError, TypeError):
        level_id = 1

    query = request.args.get("q", "")
    trend = request.args.get("trend", "all")
    sort_by = request.args.get("sort", "name_asc")

    try:
        raw_prices, meta, _ = fetch_live_data(level_id=level_id, force_refresh=False)
        filtered = filter_and_sort_prices(raw_prices, query=query, trend=trend, sort_by=sort_by)
        csv_data = export_to_csv(filtered)

        level_slug = meta.get("level_name", f"level_{level_id}").replace(" ", "_").lower()
        filename = f"harga_pangan_{level_slug}.csv"

        return Response(
            csv_data,
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )
    except DataSourceError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 500


@app.route("/api/health", methods=["GET"])
def api_health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "service": "PantauPangan API"})


if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", os.environ.get("PORT", "5050")))
    debug = os.environ.get("FLASK_DEBUG", "True").lower() in {"true", "1", "yes"}

    print(f"\n🚀 PantauPangan berjalan di http://{host}:{port}\n")
    app.run(host=host, port=port, debug=debug)
