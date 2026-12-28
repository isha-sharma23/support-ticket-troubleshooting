"""Tiny support-ticket API. Run: python app.py"""
import json
import logging
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

logging.basicConfig(filename="app.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE tickets (id INTEGER PRIMARY KEY, title TEXT, "
           "priority TEXT, resolution_hours REAL)")
db.executemany(
    "INSERT INTO tickets (title, priority, resolution_hours) VALUES (?, ?, ?)",
    [("Login fails", "high", 4), ("Slow dashboard", "medium", 10),
     ("Export error", "low", 16), ("Password reset", "high", 2),
     ("Billing mismatch", "medium", None), ("App crash", "high", None)])
db.commit()

COLUMNS = ["id", "title", "priority", "resolution_hours"]


def list_tickets(page, size):
    if page < 1 or size < 1:
        raise ValueError("page and size must be 1 or more")
    offset = (page - 1) * size
    rows = db.execute("SELECT * FROM tickets ORDER BY id LIMIT ? OFFSET ?",
                      (size, offset)).fetchall()
    return [dict(zip(COLUMNS, r)) for r in rows]


def create_ticket(data):
    if not isinstance(data, dict):
        raise ValueError("body must be a JSON object")
    for field in ("title", "priority"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(field + " is required")
    priority = data["priority"].strip().lower()
    if priority not in ("low", "medium", "high"):
        raise ValueError("priority must be low, medium or high")
    cur = db.execute("INSERT INTO tickets (title, priority) VALUES (?, ?)",
                     (data["title"].strip(), priority))
    db.commit()
    return {"id": cur.lastrowid}


def stats():
    avg = db.execute(
        "SELECT AVG(resolution_hours) FROM tickets").fetchone()[0]
    return {"avg_resolution_hours": None if avg is None else round(avg, 2)}


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())
        logging.info("%s %s -> %s", self.command, self.path, status)

    def handle_safely(self, action):
        try:
            status, body = action()
        except ValueError as e:
            logging.warning("Bad request: %s %s: %s", self.command, self.path, e)
            status, body = 400, {"error": str(e)}
        except Exception:
            logging.exception("Request failed: %s %s", self.command, self.path)
            status, body = 500, {"error": "internal server error"}
        self.reply(status, body)

    def do_GET(self):
        def action():
            url = urlparse(self.path)
            query = parse_qs(url.query)
            if url.path == "/tickets":
                page = int(query.get("page", ["1"])[0])
                size = int(query.get("size", ["3"])[0])
                return 200, list_tickets(page, size)
            if url.path == "/stats":
                return 200, stats()
            return 404, {"error": "not found"}
        self.handle_safely(action)

    def do_POST(self):
        def action():
            if self.path != "/tickets":
                return 404, {"error": "not found"}
            length = int(self.headers.get("Content-Length", 0))
            return 201, create_ticket(json.loads(self.rfile.read(length)))
        self.handle_safely(action)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Running on http://localhost:8000")
    HTTPServer(("localhost", 8000), Handler).serve_forever()
