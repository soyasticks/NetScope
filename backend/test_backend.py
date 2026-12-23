import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
import app

class BackendTest(unittest.TestCase):
    def test_storage_rest_and_websocket(self):
        with tempfile.TemporaryDirectory() as d:
            app.DB = Path(d)/'test.sqlite3'
            with TestClient(app.app) as client:
                self.assertEqual(client.get('/api/health').status_code,200)
                with client.websocket_connect('/ws') as ws:
                    # Allow the socket to establish its initial cursor before inserting.
                    import time; time.sleep(.1)
                    record = {'type':'probe','timestamp_ms':123,'status':'ok','latency_ms':2,'incidents':[]}
                    ident=app.store(record)
                    self.assertEqual(ws.receive_json()['id'],ident)
                self.assertEqual(client.get('/api/telemetry?kind=probe').json()[0]['latency_ms'],2)
                app.store({'type':'traffic','timestamp_ms':124,'bps':100,'incidents':[{'type':'high_traffic'}]})
                self.assertEqual(client.get('/api/incidents').json()[0]['type'],'high_traffic')
                self.assertEqual(len(app.read()),2)
                with self.assertRaises(ValueError): app.store({'type':'bad','timestamp_ms':1})
