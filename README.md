# NetScope
Linux network observability lab using C++20 POSIX sockets, libpcap, Python, FastAPI, SQLite and React. No AI or synthetic dashboard metrics.

## Setup (Ubuntu / WSL)
Install build-essential, cmake, libpcap-dev, python3, python3-venv, curl and native Linux Node.js 22/npm. From the repository root:
```bash
cmake -S engine -B build
cmake --build build -j2
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt httpx
(cd frontend && npm install)
bash scripts/test.sh
bash scripts/start.sh
```
Open http://localhost:5173; API docs at http://localhost:8000/docs. Ctrl+C stops the stack. Capture requires sudo; other services run unprivileged. Logs are in logs/. Stop old processes before starting. Use `bash scripts/start.sh latency` or `loss`, `bandwidth`, `interruption`, `unstable`, `concurrent` for experiments.

## Architecture
Active TCP connect and UDP echo probes and passive libpcap capture emit newline-delimited JSON. Separate Python ingestion processes write SQLite; FastAPI serves REST and streams new records over WebSockets. React renders telemetry. The simulator provides local controlled socket workloads.

## Limitations
IPv4 flow decoding, loopback default, observed directional flows rather than established TCP sessions, application-level delay/loss/pacing rather than physical link impairment. No authentication or automatic database retention. Simulation controls are command-based. Local development only. See docs/ for stage details and verification checklist.
