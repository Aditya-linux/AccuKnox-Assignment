"""
Very small API that returns student scores as JSON.

I could not find a free public API for student test scores, so this
serves students.json at http://localhost:8000/students for the other
script to consume.

Usage:
    python mock_api.py
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

PORT = 8000
DATA_FILE = Path(__file__).parent / "students.json"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/students":
            self.send_error(404, "Not found")
            return

        body = DATA_FILE.read_bytes()
        json.loads(body)  # fail loudly if someone breaks the file

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print(f"Serving on http://localhost:{PORT}/students  (Ctrl+C to stop)")
    HTTPServer(("localhost", PORT), Handler).serve_forever()
