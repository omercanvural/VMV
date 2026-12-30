"""Start an isolated local GGUF benchmark and write an offline report."""
import argparse, socket, subprocess, time, http.client, shutil
from pathlib import Path
from contextlib import contextmanager
@contextmanager
def running_server(model,engine,threads,gpu_layers):
    model=Path(model).expanduser().resolve(strict=True)
    if not model.is_file() or model.suffix.lower()!='.gguf':
        raise ValueError("Select a local GGUF model file.")
    exe=shutil.which(engine)
    if exe is None: raise FileNotFoundError("Supply --engine with the path to llama-server")
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    cmd=[exe,'-m',str(model),'-t',str(threads),'-tb',str(threads),'-ngl',str(gpu_layers),
         '--host','127.0.0.1','--port',str(port),'-c','4096','--parallel','1','--cache-ram','0',
         '--reasoning','off','--no-webui','-lv','1']
    proc=subprocess.Popen(cmd)
    try:
        timeout=time.monotonic()+480
        while True:
            if proc.poll() is not None: raise RuntimeError("llama-server stopped during startup.")
            if time.monotonic()>timeout: raise TimeoutError('Server startup timed out.')
            conn=http.client.HTTPConnection('127.0.0.1',port,timeout=3)
            try:
                conn.request('GET','/health')
                if conn.getresponse().status==200:break
            except (http.client.HTTPException,OSError):pass
            finally:conn.close()
            time.sleep(.25)
        yield 'http://127.0.0.1:'+str(port)
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=20)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()

import json
class Model:
    def __init__(self,url):
        from urllib.parse import urlparse
        u=urlparse(url)
        if u.scheme!='http' or u.hostname not in ('localhost','127.0.0.1','::1'):raise ValueError('Use a loopback address')
        self.conn=http.client.HTTPConnection(u.hostname,u.port or 8080,timeout=120)
        self.profiles={}
    def post(self,route,data):
        self.conn.request('POST',route,json.dumps(data),{'Content-Type':'application/json'})
        r=self.conn.getresponse()
        b=r.read()
        if r.status!=200:raise RuntimeError((r.status,b[:300]))
        return json.loads(b)
    def tokens(self,s):
        return self.post('/tokenize',{'content':s,'add_special':False})['tokens']
