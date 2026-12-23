import socket, time, unittest
from contextlib import ExitStack
from lab import UDP, TCP, Echo, Stream, start

class LabTests(unittest.TestCase):
    def test_udp(self):
        for scenario in ('normal','latency','loss','unstable'):
            with self.subTest(scenario=scenario), ExitStack() as stack:
                server = UDP(('127.0.0.1',0),Echo)
                server.scenario,server.count=scenario,0
                start(stack,server)
                with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
                    s.settimeout(.6)
                    for n in range(1,6):
                        begin=time.monotonic(); s.sendto(b'test',server.server_address)
                        if (scenario=='loss' and n%3==0) or (scenario=='unstable' and n%5==0):
                            with self.assertRaises(TimeoutError): s.recv(100)
                        else:
                            self.assertEqual(s.recv(100),b'test')
                            if scenario=='latency': self.assertGreaterEqual(time.monotonic()-begin,.19)
    def test_stream(self):
        with ExitStack() as stack:
            server=TCP(('127.0.0.1',0),Stream); server.scenario='bandwidth'; start(stack,server)
            with socket.create_connection(server.server_address,timeout=3) as s:
                begin=time.monotonic(); s.sendall(b'G'); total=0
                while data:=s.recv(8192): total+=len(data)
                self.assertEqual(total,65536); self.assertGreaterEqual(time.monotonic()-begin,1.8)
if __name__=='__main__': unittest.main()
