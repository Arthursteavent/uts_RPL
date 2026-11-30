from __future__ import annotations

import os
import sys
from pathlib import Path

# Auto-switch ke .venv jika dijalankan lewat python sistem
PROJECT_ROOT = Path(__file__).resolve().parent
VENV_PYTHON = PROJECT_ROOT / ".venv" / "bin" / "python"
if VENV_PYTHON.exists() and sys.prefix != str(PROJECT_ROOT / ".venv"):
    os.execv(str(VENV_PYTHON), [str(VENV_PYTHON)] + sys.argv)

import unittest
from unittest.mock import patch
from urllib.error import URLError

from app import app
import backend


class PantauPanganTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_tc01_page_routes_loading(self):
        """TC-01: Pemuatan Halaman Utama & Health Check."""
        for route in ["/", "/api/health"]:
            response = self.client.get(route)
            self.assertEqual(response.status_code, 200)
            if route == "/":
                self.assertIn(b"PantauPangan", response.data)

    def test_tc02_api_prices_realtime_structure(self):
        """TC-02: Endpoint Real-time API Komoditas (/api/prices)."""
        response = self.client.get("/api/prices?level_id=1")
        self.assertEqual(response.status_code, 200)

        json_data = response.get_json()
        self.assertEqual(json_data.get("status"), "success")
        items = json_data["data"]
        self.assertGreater(len(items), 0)
        sample = items[0]
        for key in ["id", "name", "unit", "today", "yesterday", "change", "direction"]:
            self.assertIn(key, sample)

    def test_tc03_search_filter(self):
        """TC-03: Fitur Pencarian Kata Kunci Komoditas."""
        response = self.client.get("/api/prices?level_id=1&q=beras")
        self.assertEqual(response.status_code, 200)
        items = response.get_json()["data"]
        for item in items:
            self.assertIn("beras", item["name"].lower())

    def test_tc04_trend_and_sort_filter(self):
        """TC-04: Penyaringan Berdasarkan Tren & Pengurutan."""
        resp_up = self.client.get("/api/prices?level_id=1&trend=up")
        self.assertEqual(resp_up.status_code, 200)
        for item in resp_up.get_json()["data"]:
            self.assertEqual(item["direction"], "up")

        resp_sort = self.client.get("/api/prices?level_id=1&sort=price_desc")
        self.assertEqual(resp_sort.status_code, 200)
        items = resp_sort.get_json()["data"]
        for i in range(len(items) - 1):
            self.assertGreaterEqual(items[i]["today"], items[i + 1]["today"])

    def test_tc05_export_csv(self):
        """TC-05: Fitur Ekspor Data ke Format CSV."""
        response = self.client.get("/api/export?level_id=1")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response.content_type)
        csv_text = response.data.decode("utf-8")
        self.assertIn("ID,Komoditas,Satuan,Harga Hari Ini (Rp)", csv_text)

    @patch("backend.urlopen")
    def test_tc06_graceful_degradation_offline_fallback(self, mock_urlopen):
        """TC-06: Ketahanan Sistem saat API Offline / Fallback Snapshot."""
        mock_urlopen.side_effect = URLError("Koneksi Bapanas offline disimulasikan")
        prices, meta, is_live = backend.fetch_live_data(level_id=1, force_refresh=True)
        self.assertFalse(is_live)
        self.assertGreater(len(prices), 0)


if __name__ == "__main__":
    unittest.main()
