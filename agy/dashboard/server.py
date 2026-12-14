#!/usr/bin/env python3
"""
agy/dashboard/server.py - Lightweight Live Dashboard Server for Belp Harness
Provides local HTTP service with live data endpoint and browser preview:
  - GET  /            : Serves docs/dashboard/index.html
  - GET  /api/data    : Returns latest JSON telemetry (skills, benchmark, tokens, time)
  - POST /api/refresh : Regenerates static dashboard files on demand
"""

import os
import sys
import json
import webbrowser
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Tuple

# Ensure repository root is on sys.path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from agy.dashboard.collector import collect_dashboard_data
from agy.dashboard.generate_dashboard import generate_dashboard_files, DOCS_DASHBOARD_DIR

INDEX_HTML_PATH = os.path.join(DOCS_DASHBOARD_DIR, "index.html")

class DashboardRequestHandler(BaseHTTPRequestHandler):
    """Handles HTTP requests for Belp Harness Dashboard."""

    def log_message(self, format, *args):
        # Clean terminal logging
        sys.stderr.write(f"[{self.log_date_time_string()}] {format % args}\n")

    def send_cors_headers(self):
        origin = self.headers.get("Origin", "")
        if origin.startswith(("http://127.0.0.1", "http://localhost")):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        url_path = self.path.split("?")[0]

        if url_path in ["", "/", "/index.html"]:
            if not os.path.exists(INDEX_HTML_PATH):
                generate_dashboard_files()

            try:
                with open(INDEX_HTML_PATH, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
                self.send_cors_headers()
                self.end_headers()
                self.wfile.write(content)
            except Exception as e:
                self.send_error(500, f"Error reading dashboard file: {e}")

        elif url_path == "/api/data":
            try:
                data = collect_dashboard_data()
                payload = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
                self.send_cors_headers()
                self.end_headers()
                self.wfile.write(payload)
            except Exception as e:
                self.send_error(500, f"Error gathering telemetry data: {e}")

        elif url_path == "/api/refresh":
            try:
                out_path = generate_dashboard_files()
                resp = json.dumps({"status": "ok", "path": out_path}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(resp)))
                self.send_cors_headers()
                self.end_headers()
                self.wfile.write(resp)
            except Exception as e:
                self.send_error(500, f"Error regenerating dashboard: {e}")

        else:
            self.send_error(404, "Endpoint not found")

    def do_POST(self):
        url_path = self.path.split("?")[0]
        if url_path == "/api/refresh":
            self.do_GET()
        else:
            self.send_error(404, "Endpoint not found")


def run_server(host: str = "127.0.0.1", port: int = 8505, open_browser: bool = True):
    """Runs the HTTP dashboard server."""
    # Ensure index.html exists
    if not os.path.exists(INDEX_HTML_PATH):
        print("⚡ Generating dashboard index.html...")
        generate_dashboard_files()

    server_address = (host, port)
    try:
        httpd = HTTPServer(server_address, DashboardRequestHandler)
    except OSError as e:
        print(f"❌ Port {port} is in use or unavailable: {e}")
        # Try port fallback
        port += 1
        server_address = (host, port)
        httpd = HTTPServer(server_address, DashboardRequestHandler)

    url = f"http://{host}:{port}/"
    print("=" * 70)
    print(" 🚀 BELP HARNESS TELEMETRY DASHBOARD")
    print(f" • Dashboard URL : {url}")
    print(f" • Live API      : {url}api/data")
    print(f" • Static File   : {INDEX_HTML_PATH}")
    print("=" * 70)
    print(" [i] Press Ctrl+C in terminal to stop server.\n")

    if open_browser:
        def _open():
            try:
                webbrowser.open(url)
            except Exception:
                pass
        threading.Timer(0.6, _open).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Stopping Harness Dashboard Server...")
    finally:
        httpd.server_close()
        print("✅ Server stopped.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Belp Harness Dashboard Server")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8505, help="Port to listen on (default: 8505)")
    parser.add_argument("--no-browser", action="store_true", help="Do not automatically open browser")

    args = parser.parse_args()
    run_server(host=args.host, port=args.port, open_browser=not args.no_browser)
