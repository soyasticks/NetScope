# Backend
From project root create a venv: `python3 -m venv .venv`, then `.venv/bin/pip install -r backend/requirements.txt`.
Run API: `.venv/bin/python -m uvicorn app:app --app-dir backend --host 127.0.0.1 --port 8000`.
Run simulator: `python3 simulator/lab.py normal --duration 120`.
In separate terminals pipe monitor and capture into `.venv/bin/python backend/ingest.py`. Only capture requires sudo.
REST: /api/health, /api/telemetry?kind=probe&limit=100, /api/telemetry?kind=traffic, /api/incidents. WebSocket /ws sends new records after connection; fetch history via REST. Incident endpoint scans latest N telemetry records. SQLite uses WAL; database grows until manually archived. Local-only development service, no authentication. No process supervisor yet.
Tests: `cd backend && ../.venv/bin/python -m unittest -v` (requires httpx: `../.venv/bin/pip install httpx`).
