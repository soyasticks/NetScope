# NetScope — Stage 1
A Linux network observability project. This release is the active-probe foundation, not the complete dashboard.

## Build and test
On Ubuntu or WSL2:
```sh
sudo apt update
sudo apt install build-essential cmake python3
cmake -S engine -B build
cmake --build build -j2
ctest --test-dir build --output-on-failure
```
## Manual test
In one terminal run `python3 -m http.server 8080 --bind 127.0.0.1`.
In another run `./build/netscope_probe tcp 127.0.0.1 8080 1000`.
Stop the server and repeat to observe refusal. UDP requires a cooperating echo server; the integration test supplies one.
Exit codes: 0 success, 1 failed probe, 2 invalid input or exception.
Only probe endpoints you own or have permission to monitor.

## Design
The C++20 library uses nonblocking POSIX sockets, poll with a monotonic deadline, SO_ERROR for TCP completion, and RAII for socket cleanup. UDP sends a random token and requires an exact echo. TCP timing measures connection establishment, not HTTP response time. UDP timing measures probe round trip, including local processing. Failed probe elapsed time is not a successful latency sample.

## Verification
Built with GCC 14.2 on Linux. CTest passed both unit and integration tests. Integration covers eight concurrent TCP probe processes, TCP refusal, UDP echo with an unrelated response, and UDP timeout. No leak profiler or Windows/WSL verification performed.

## Next stages
Persistent concurrent monitoring, libpcap and rule-based detection; local simulator; FastAPI and SQLite; React dashboard; end-to-end testing. No packet loss, throughput, passive capture or persistent connection metrics are claimed in this release. IPv4 numeric addresses only.
