import tempfile, unittest, time, socket
from pathlib import Path
from fastapi.testclient import TestClient
import app
class SimulationTest(unittest.TestCase):
    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            app.DB=Path(d)/'test.sqlite3'
            with TestClient(app.app) as c:
                self.assertEqual(c.post('/api/simulation/start',json={'duration':601}).status_code,422)
                r=c.post('/api/simulation/start',json={'scenario':'normal','duration':0,'latency':20,'loss':0})
                self.assertEqual(r.status_code,200)
                ident=r.json()['experiment']['id']
                time.sleep(1.0)
                with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
                    s.settimeout(1); s.sendto(b'hello',('127.0.0.1',9091)); self.assertEqual(s.recv(100),b'hello')
                self.assertTrue(c.get('/api/simulation').json()['running'])
                self.assertEqual(c.post('/api/simulation/stop').status_code,200)
                self.assertFalse(c.get('/api/simulation').json()['running'])
                self.assertEqual(c.get('/api/experiments').json()[0]['status'],'stopped')
                self.assertIn('payload_json',c.get(f'/api/experiments/{ident}/csv').text)
                c.post('/api/simulation/start',json={'duration':1})
                time.sleep(3)
                self.assertFalse(c.get('/api/simulation').json()['running'])
                self.assertEqual(c.get('/api/experiments').json()[0]['status'],'completed')
                self.assertEqual(c.get('/api/health').status_code,200)
