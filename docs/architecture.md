# Target architecture
Active POSIX probes and passive libpcap capture -> C++ aggregation and deterministic incident rules -> local JSON telemetry -> FastAPI -> SQLite and WebSocket -> React.

Stage 1 implements only active probes. Future passive flow counters must distinguish observed flows from established sockets, capture drops from network packet loss, and interface direction from endpoint direction. UDP echo timeouts indicate missing responses, not proven network packet loss. Simulator traffic stays on loopback; no host network configuration changes.
