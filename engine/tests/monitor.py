import json, socket, subprocess, sys, threading, signal
with socket.socket() as server, socket.socket() as unused:
    server.bind(('127.0.0.1',0)); server.listen(32)
    unused.bind(('127.0.0.1',0))
    a,b=server.getsockname()[1],unused.getsockname()[1]
    p=subprocess.Popen([sys.argv[1],'100','200','tcp','127.0.0.1',str(a),'tcp','127.0.0.1',str(b)],stdout=subprocess.PIPE,text=True)
    try:
        rows=[json.loads(p.stdout.readline()) for _ in range(8)]
        assert any(r['status']=='ok' and r['endpoint'].endswith(':'+str(a)) for r in rows)
        assert any(r['status']=='refused' and r['latency_ms'] is None for r in rows)
        assert any(e['type']=='unresponsive' for r in rows for e in r['incidents'])
    finally:
        p.send_signal(signal.SIGINT); assert p.wait(timeout=3)==0; p.stdout.close()
