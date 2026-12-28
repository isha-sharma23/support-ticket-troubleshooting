"""Replays customer activity. Start app.py first."""
import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = "http://localhost:8000"


def call(path, data=None):
    body = json.dumps(data).encode() if data is not None else None
    try:
        with urlopen(Request(BASE + path, data=body)) as r:
            print(path, r.status, r.read().decode())
    except HTTPError as e:
        print(path, e.code, e.read().decode())


call("/tickets?page=1")
call("/tickets?page=2")
call("/tickets", {"title": "Email not sending", "priority": "High"})
call("/tickets", {"title": "Report is blank"})
call("/stats")
