"""Collect historical targets and messages before training. No torch dependency."""
from pathlib import Path
import sys,numpy as np,json,shutil,hashlib,itertools,gzip
HERE=Path(__file__).resolve().parent
prev=HERE.parent/'Pair-2.3'
sys.path.insert(0,str(prev))
from study import data,Policy,LINES,full,ABC,OPS,read,save,rdz
dest=HERE/'data'
dest.mkdir(exist_ok=True)
def store(path,x):
    (dest/path).write_bytes(gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def go():
    paired=read(prev/'runs/q4/cases.json')
    assert paired==read(prev/'runs/q8/cases.json')
    store('paired.gz',paired)
    models={t:{name:rdz(prev/f'runs/{t}/{name}.json.gz')for name in ['compact','ask']}for t in ['q4','q8']}
    for t in models:
        for logs in models[t].values():
            for r in logs:r.pop('prompt')
    store('prior.gz',models)
    online=rdz(prev/'runs/q4/online.json.gz')
    store('online.gz',[{k:v for k,v in r.items()if k!='log'}for r in online])
    save(dest/'alphabet.json',ABC)
    disjoint=set(t['route']for t in paired)
    for k in LINES:
        p,x,s,y=data(k)
        epochs=[]
        for g in range(7):
            f=read(prev.parent/f'Pair-2.1/runs/{k}/free/{g}.json')
            pol=Policy.restore(f);routes={}
            for key,(pos,tag)in pol.forms.items():
                order=[key[z]for z in pos]
                v=''.join(str(order.index(z))for z in key)
                routes[v]=[key,pos,tag]
                disjoint.add(v)
            epochs.append(dict(routes=routes,lex=f['lex']))
        store(f'line{k}.gz',epochs)
        assert (y==full.tables[p[None],s]).all()
        np.savez_compressed(dest/f'test{k}.npz',p=p,s=s,x=x)
    np.savez_compressed(dest/'actions.npz',ops=OPS,table=full.tables)
    save(dest/'excluded.json',sorted(disjoint))
    (dest/'checksums.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name+'\n' for f in sorted(dest.iterdir())if f.name!='checksums.txt'))
    print(len(disjoint),'distinct historical routes')
if __name__=='__main__':go()
