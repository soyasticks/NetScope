import asyncio
import json
import os
import sqlite3
import csv
import io
import subprocess
import sys
import threading
import time
from typing import Literal
from pydantic import BaseModel, Field
from fastapi import HTTPException
from fastapi.responses import Response
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware

DB = Path(os.environ.get('NETSCOPE_DB', str(Path(__file__).with_name('netscope.sqlite3'))))

def connect():
    return sqlite3.connect(DB, timeout=5)

def init():
    with connect() as db:
        db.execute('PRAGMA journal_mode=WAL')
        db.execute('CREATE TABLE IF NOT EXISTS telemetry (id INTEGER PRIMARY KEY, kind TEXT NOT NULL, timestamp_ms INTEGER NOT NULL, payload TEXT NOT NULL)')
        db.execute('CREATE INDEX IF NOT EXISTS telemetry_kind_id ON telemetry(kind,id)')
        db.execute('CREATE TABLE IF NOT EXISTS experiments (id INTEGER PRIMARY KEY, started_ms INTEGER NOT NULL, ended_ms INTEGER, config TEXT NOT NULL, status TEXT NOT NULL)')

def store(record):
    kind = record['type']
    if kind not in ('probe','traffic') or not isinstance(record['timestamp_ms'], int):
        raise ValueError('Invalid telemetry envelope')
    payload = json.dumps(record, allow_nan=False)
    with connect() as db:
        return db.execute('INSERT INTO telemetry(kind,timestamp_ms,payload) VALUES(?,?,?)',(kind,record['timestamp_ms'],payload)).lastrowid

def read(kind=None, limit=100, after=None):
    clauses, args = [], []
    if kind:
        clauses.append('kind=?'); args.append(kind)
    if after is not None:
        clauses.append('id>?'); args.append(after)
    where = ' WHERE ' + ' AND '.join(clauses) if clauses else ''
    order = 'ASC' if after is not None else 'DESC'
    with connect() as db:
        rows = db.execute(f'SELECT id,payload FROM telemetry{where} ORDER BY id {order} LIMIT ?', (*args,limit)).fetchall()
    return [{'id':i, **json.loads(p)} for i,p in rows]

@asynccontextmanager
async def lifespan(app):
    init()
    with connect() as db:
        db.execute("UPDATE experiments SET status='interrupted', ended_ms=? WHERE status='running'", (int(time.time()*1000),))
    try:
        initial = os.environ.get("NETSCOPE_INITIAL_SCENARIO")
        if initial: start_sim(Simulation(scenario=initial, duration=0))
        yield
    finally:
        with sim_lock: stop_sim_locked()

app = FastAPI(title='NetScope', lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173','http://127.0.0.1:5173'], allow_methods=['GET','POST'], allow_headers=['*'])

@app.get('/api/health')
def health():
    return {'status':'ok','latest':read(limit=1)}

@app.get('/api/telemetry')
def telemetry(kind: str | None = None, limit: int = Query(100,ge=1,le=1000)):
    return read(kind,limit)

@app.get('/api/incidents')
def incidents(limit: int = Query(100,ge=1,le=1000)):
    return [{'record_id':r['id'],'timestamp_ms':r['timestamp_ms'],'source':r.get('endpoint',r['type']),**e} for r in read(limit=limit) for e in r.get('incidents',[])]

@app.websocket('/ws')
async def stream(ws: WebSocket):
    await ws.accept()
    latest = await asyncio.to_thread(read, None, 1)
    cursor = latest[0]['id'] if latest else 0
    try:
        while True:
            rows = await asyncio.to_thread(read,None,200,cursor)
            for row in rows:
                await ws.send_json(row); cursor=row['id']
            await asyncio.sleep(.25)
    except (WebSocketDisconnect, RuntimeError, OSError):
        pass


class Simulation(BaseModel):
    scenario: Literal['normal','latency','loss','bandwidth','interruption','unstable','concurrent'] = 'normal'
    duration: int = Field(120, ge=0, le=600)
    latency: int | None = Field(None, ge=0, le=450)
    loss: int | None = Field(None, ge=0, le=100)
    bandwidth: int | None = Field(None, ge=8, le=1024)

sim_lock = threading.RLock()
process = None
active = None

def refresh_sim():
    global process, active
    if process is not None and process.poll() is not None:
        finish_sim('completed' if process.returncode == 0 else 'failed')

def finish_sim(status):
    global process, active
    if active is not None:
        with connect() as db:
            db.execute('UPDATE experiments SET ended_ms=?, status=? WHERE id=?', (int(time.time()*1000),status,active['id']))
    process = None
    active = None

def stop_sim_locked():
    refresh_sim()
    if process is not None:
        process.terminate()
        try: process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill(); process.wait()
        finish_sim('stopped')

def start_sim(config):
    global process, active
    with sim_lock:
        stop_sim_locked()
        root = Path(__file__).resolve().parent.parent
        args = [sys.executable, str(root/'simulator/lab.py'),config.scenario,'--duration',str(config.duration)]
        for name in ('latency','loss','bandwidth'):
            value = getattr(config,name)
            if value is not None: args.extend(['--'+name,str(value)])
        started = int(time.time()*1000)
        with connect() as db:
            ident = db.execute('INSERT INTO experiments(started_ms,config,status) VALUES(?,?,?)',(started,config.model_dump_json(),'running')).lastrowid
        active = {'id':ident,'started_ms':started,**config.model_dump()}
        try:
            (root/'logs').mkdir(exist_ok=True)
            with open(root/'logs/simulator.log','a') as log:
                process = subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT)
        except OSError as exc:
            finish_sim('failed'); raise HTTPException(500,str(exc))
        return {'running':True,'experiment':active}

@app.post('/api/simulation/start')
def simulation_start(config: Simulation):
    return start_sim(config)

@app.post('/api/simulation/stop')
def simulation_stop():
    with sim_lock: stop_sim_locked()
    return {'running':False}

@app.get('/api/simulation')
def simulation_status():
    with sim_lock:
        refresh_sim()
        return {'running':process is not None,'experiment':active}

@app.get('/api/experiments')
def experiments():
    with sim_lock: refresh_sim()
    with connect() as db:
        rows = db.execute('SELECT id,started_ms,ended_ms,config,status FROM experiments ORDER BY id DESC LIMIT 100').fetchall()
    return [{'id':i,'started_ms':s,'ended_ms':e,'config':json.loads(c),'status':st} for i,s,e,c,st in rows]

@app.get('/api/experiments/{ident}/csv')
def export_experiment(ident: int):
    with sim_lock: refresh_sim()
    with connect() as db:
        row = db.execute('SELECT started_ms,ended_ms FROM experiments WHERE id=?',(ident,)).fetchone()
        if not row: raise HTTPException(404,'Experiment not found')
        records = db.execute('SELECT id,kind,timestamp_ms,payload FROM telemetry WHERE timestamp_ms>=? AND timestamp_ms<=? ORDER BY id',(row[0],row[1] or int(time.time()*1000))).fetchall()
    out = io.StringIO(); writer = csv.writer(out)
    writer.writerow(['id','kind','timestamp_ms','payload_json']); writer.writerows(records)
    return Response(out.getvalue(),media_type='text/csv',headers={'Content-Disposition':f'attachment; filename="experiment-{ident}.csv"'})
