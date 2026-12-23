# NetScope

### Real-Time Network Observability & Failure Simulation Platform

![C++](https://img.shields.io/badge/C++-20-00599C?style=for-the-badge&logo=cplusplus)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite)

## Overview

NetScope is a Linux-based network observability platform that combines low-level socket programming, passive packet capture, concurrent endpoint monitoring and controlled network failure simulation.

The platform provides a real-time interactive dashboard for monitoring network performance, detecting connectivity failures and conducting reproducible networking experiments.

The project explores the intersection of computer networks, systems programming, distributed application architecture and real-time data visualization.

## Key Features

### Networking Engine

- C++20 networking engine using POSIX sockets.
- Active TCP and UDP endpoint monitoring.
- Passive packet capture using libpcap.
- Concurrent endpoint monitoring.
- Latency and throughput measurement.
- IPv4 network flow analysis.
- Deterministic failure detection.
- Connection interruption and recovery detection.

### Interactive Simulation Lab

- Normal network conditions.
- Artificial UDP response latency.
- Configurable UDP response loss.
- TCP application-level bandwidth pacing.
- Connection interruptions.
- Unstable network conditions.
- Concurrent connection simulation.
- Browser-based experiment controls.
- Persistent experiment history.
- CSV export for experimental analysis.

### Real-Time Dashboard

- Network overview.
- Connection monitoring.
- Traffic analytics.
- Failure analysis.
- Interactive simulation lab.
- System logs.
- Live WebSocket telemetry.
- Responsive dark interface with interactive visualizations.

## System Architecture

```mermaid
flowchart TD
    A[Python Simulation Lab] --> B[C++ Active Monitoring]
    A --> C[C++ Passive Packet Capture]
    B --> D[Telemetry Ingestion]
    C --> D
    D --> E[FastAPI Backend]
    E --> F[(SQLite Database)]
    E --> G[REST API and WebSockets]
    G --> H[React Dashboard]
    H -->|Experiment Controls| E
    E -->|Process Management| A
```

## Technology Stack

| Component | Technology |
|---|---|
| Networking Engine | C++20 |
| Socket Programming | POSIX TCP/UDP |
| Packet Capture | libpcap |
| Concurrency | C++ Multithreading |
| Simulation | Python |
| Backend | FastAPI |
| Database | SQLite |
| Communication | REST API, WebSockets |
| Frontend | React, Vite |
| Visualization | Recharts |
| Build System | CMake |
| Operating System | Linux / WSL2 |
| Version Control | Git |

## Project Structure

```text
NetScope/
├── engine/
│   ├── include/
│   ├── src/
│   ├── tests/
│   └── CMakeLists.txt
├── simulator/
├── backend/
├── frontend/
├── scripts/
├── docs/
├── .gitignore
└── README.md
```

## Installation

NetScope is designed for Linux environments, including Ubuntu running through WSL2.

### 1. Install System Dependencies

```bash
sudo apt update
sudo apt install -y build-essential cmake git python3 python3-pip python3-venv libpcap-dev libcap2-bin nodejs npm
```

### 2. Build the C++ Networking Engine

```bash
cmake -S engine -B build
cmake --build build -j2
```

### 3. Configure Packet Capture Permissions

Grant networking capabilities to the trusted, locally compiled capture executable.

```bash
sudo setcap cap_net_raw,cap_net_admin=ep ./build/netscope_capture
```

These permissions may need to be reapplied after recompilation.

### 4. Install Backend Dependencies

```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt httpx
```

### 5. Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

## Running NetScope

Start the application from the project root:

```bash
bash scripts/start.sh
```

Access the following services:

| Service | URL |
|---|---|
| Dashboard | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |

Press Ctrl+C to stop the application.

## Simulation Scenarios

| Scenario | Purpose |
|---|---|
| Normal | Establish baseline network behaviour |
| Latency | Introduce artificial UDP response delays |
| Loss | Simulate missing UDP responses |
| Bandwidth | Restrict TCP application throughput |
| Interruption | Simulate endpoint unavailability |
| Unstable | Observe changing network conditions |
| Concurrent | Generate concurrent connection activity |

Experiments can be configured, started, restarted and stopped directly from the dashboard.

## Testing

Run the C++ test suite:

```bash
ctest --test-dir build --output-on-failure
```

Run simulator tests:

```bash
python3 -m unittest discover -s simulator -v
```

Run backend tests:

```bash
cd backend
../.venv/bin/python -m unittest -v
cd ..
```

Verify the frontend build:

```bash
cd frontend
npm run build
cd ..
```

## Engineering Concepts

NetScope demonstrates practical implementation of:

- TCP/IP networking.
- POSIX socket programming.
- Non-blocking network operations.
- Multithreading and concurrency.
- Network packet parsing.
- Resource management using RAII.
- Inter-process communication.
- Real-time event streaming.
- Relational data persistence.
- Controlled failure injection.
- Network performance analysis.
- Modular software architecture.

## Design Decisions

### C++ for Network Monitoring

C++ provides direct access to operating system networking interfaces and explicit control over resource management.

### Active and Passive Monitoring

Active monitoring measures endpoint responsiveness through TCP and UDP probes, while passive monitoring observes network traffic through packet capture.

### Deterministic Failure Detection

Rule-based detection provides interpretable and reproducible failure classifications without relying on machine learning.

### Local Simulation

A controlled loopback environment enables repeatable experiments without disrupting external network infrastructure.

### WebSocket Communication

WebSockets enable continuous telemetry delivery to the dashboard without requiring repeated HTTP polling for live updates.

## Limitations

- Primarily designed for controlled Linux loopback experiments.
- Packet flow decoding currently focuses on IPv4.
- Simulated delay and loss operate at the application level.
- TCP stream pacing is not system-wide network bandwidth shaping.
- UDP response loss does not directly measure physical network packet loss.
- Failure detection is threshold-based.
- Not intended as a production-grade monitoring or intrusion detection system.
- Comprehensive performance benchmarking remains future work.

## Future Improvements

- IPv6 packet and flow analysis.
- System-level network emulation using Linux traffic control.
- Automated performance benchmarking.
- Advanced statistical anomaly detection.
- Remote endpoint monitoring.
- Distributed monitoring agents.
- Long-term telemetry aggregation.
- Continuous integration and automated regression testing.

## Author

**Shreyaa Ganesh**

Computer Science Engineering Student

Interests: Computer Networks, Systems Engineering, Backend Development and Distributed Systems.

---

Developed as an independent engineering project exploring low-level networking, real-time observability and controlled network experimentation.
