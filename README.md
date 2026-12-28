# Support ticket API troubleshooting (AI-assisted)

A small practice API (Python, SQLite) with three deliberately planted bugs.
Claude (an AI assistant) wrote the code, planted the bugs, then fixed them and
wrote the tests.

## Run
1. `python app.py`
2. In a second terminal: `python send_requests.py`
3. Tests: `python -m unittest -v`

## Issues and fixes
| Complaint | Evidence before fix | Root cause | Fix |
|---|---|---|---|
| Oldest tickets missing | `page=1` returned ids 4-6 | Offset was `page * size` | `(page - 1) * size`; reject values below 1 |
| Create sometimes fails | POST without priority returned 500 | No input validation | Validate fields; return 400 with a reason |
| Average looks too good | `/stats` returned 4.57 | Unresolved tickets counted as 0 hours | Average resolved tickets only (8.0 for seed data) |
