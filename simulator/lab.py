"""Loopback-only, bounded network experiments. No system network changes."""
import argparse
import socket
import socketserver
import threading
import time
import random
from contextlib import ExitStack

SCENARIOS = ('normal', 'latency', 'loss', 'bandwidth', 'interruption', 'unstable', 'concurrent')

class TCP(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

class UDP(socketserver.UDPServer):
    pass

class Echo(socketserver.BaseRequestHandler):
    def handle(self):
        data, sock = self.request
        self.server.count += 1
        n = self.server.count
        scenario = self.server.scenario
        loss = getattr(self.server, 'loss', None)
        if (self.server.rng.random() * 100 < loss if loss is not None else (scenario == 'loss' and n % 3 == 0 or scenario == 'unstable' and n % 5 == 0)):
            return
        delay = .2 if scenario == 'latency' else ([.01,.15,.35][n % 3] if scenario == 'unstable' else 0)
        custom = getattr(self.server, 'latency', None)
        time.sleep(delay if custom is None else custom / 1000)
        sock.sendto(data, self.client_address)

class Stream(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(2)
        try:
            if self.request.recv(1) != b'G':
                return
            for _ in range(16):
                self.request.sendall(b'x' * 4096)
                rate = getattr(self.server, 'bandwidth', None)
                if rate is not None or self.server.scenario == 'bandwidth':
                    time.sleep(4 / (rate or 32))
        except (TimeoutError, ConnectionError):
            return

def start(stack, server):
    stack.callback(server.server_close)
    thread = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .05})
    thread.start()
    stack.callback(thread.join)
    stack.callback(server.shutdown)
    return server

def traffic(port, count):
    def client():
        try:
            with socket.create_connection(('127.0.0.1', port), timeout=3) as s:
                s.sendall(b'G')
                while s.recv(8192):
                    pass
        except OSError as exc:
            print(f'client: {exc}', flush=True)
    threads = [threading.Thread(target=client) for _ in range(count)]
    for t in threads: t.start()
    for t in threads: t.join()

def run(scenario, tcp_port, udp_port, duration, latency=None, loss=None, bandwidth=None):
    with ExitStack() as stack:
        udp = UDP(('127.0.0.1', udp_port), Echo)
        udp.scenario, udp.count = scenario, 0
        udp.latency, udp.loss, udp.rng = latency, loss, random.Random(42)
        start(stack, udp)
        deadline = time.monotonic() + duration if duration else float("inf")
        print(f'{scenario}: TCP {tcp_port}, UDP {udp_port}', flush=True)
        while time.monotonic() < deadline:
            with ExitStack() as tcp_stack:
                tcp = TCP(('127.0.0.1', tcp_port), Stream)
                tcp.scenario, tcp.bandwidth = scenario, bandwidth
                start(tcp_stack, tcp)
                if scenario in ('bandwidth','concurrent') or bandwidth is not None:
                    traffic(tcp_port, 8 if scenario == 'concurrent' else 1)
                else:
                    time.sleep(min(5 if scenario == 'interruption' else .2, max(0, deadline-time.monotonic())))
                    if scenario != 'interruption':
                        while time.monotonic() < deadline: time.sleep(.1)
            if scenario == 'interruption': time.sleep(min(5, max(0, deadline-time.monotonic())))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('scenario', choices=SCENARIOS)
    p.add_argument('--tcp-port', type=int, default=9090)
    p.add_argument('--udp-port', type=int, default=9091)
    p.add_argument('--duration', type=int, default=60)
    p.add_argument('--latency', type=int)
    p.add_argument('--loss', type=int)
    p.add_argument('--bandwidth', type=int)
    a = p.parse_args()
    if not all(1024 <= x <= 65535 for x in (a.tcp_port,a.udp_port)) or not 0 <= a.duration <= 600:
        p.error('ports must be 1024–65535; duration 0–600 seconds (0 = continuous)')
    if any(v is not None and not lo <= v <= hi for v,lo,hi in [(a.latency,0,450),(a.loss,0,100),(a.bandwidth,8,1024)]): p.error('invalid custom settings')
    try: run(a.scenario,a.tcp_port,a.udp_port,a.duration,a.latency,a.loss,a.bandwidth)
    except KeyboardInterrupt: pass
    except OSError as exc: p.exit(1, f'lab: {exc}\n')

if __name__ == '__main__': main()
