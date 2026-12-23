import socket, subprocess, sys, threading, concurrent.futures
exe=sys.argv[1]
def run(proto,port,status,timeout=300):
    p=subprocess.run([exe,proto,'127.0.0.1',str(port),str(timeout)],capture_output=True,text=True,timeout=3)
    assert p.returncode==(0 if status=='ok' else 1),p
    assert f'status={status} ' in p.stdout,p
with socket.socket() as tcp:
    tcp.bind(('127.0.0.1',0));tcp.listen(16);port=tcp.getsockname()[1]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda _:run('tcp',port,'ok'),range(8)))
    for _ in range(8):
        tcp.settimeout(1);conn,_=tcp.accept();conn.close()
with socket.socket() as closed:
    closed.bind(('127.0.0.1',0));run('tcp',closed.getsockname()[1],'refused')
with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as udp:
    udp.bind(('127.0.0.1',0));udp.settimeout(2);port=udp.getsockname()[1]
    def echo():
        data,peer=udp.recvfrom(1024);udp.sendto(b'wrong',peer);udp.sendto(data,peer)
    t=threading.Thread(target=echo);t.start();run('udp',port,'ok');t.join()
    run('udp',port,'timeout',100)
print('TCP concurrent success, refusal, UDP matching echo and timeout verified')
