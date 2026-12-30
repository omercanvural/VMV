"""Paired historical experiment. Only the evaluator has access to task labels and policies."""
from inputs import BASE,LINES,save,read,digest
from sources import TAGS
from exchange import *
from language import Policy
from network import Frozen
from task import full,skeleton
from functools import lru_cache
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import gzip,csv,io,json,argparse
def wr(path,rows):
    with path.open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def readcsv(p):
    with p.open()as f:return list(csv.DictReader(f))
def wrz(p,v):p.write_bytes(gzip.compress(json.dumps(v,separators=(',',':')).encode(),mtime=0))
def rdz(p):return json.loads(gzip.decompress(p.read_bytes()))
def policy(k,t):
    return Policy.restore(read(BASE/'frozen'/str(k)/(t+'.json')))
@lru_cache(maxsize=1)
def groups():return skeleton(256)['test']
def data(k):
    post=policy(k,'speaker')
    p=np.vstack(groups())
    x=np.vstack([post.emit(g)for g in groups()])
    s=np.random.default_rng(26100000+k).integers(4,size=(len(p)*16,6),dtype='i').reshape(16,len(p),6)
    y=full.tables[p[None],s]
    return p,x,s,y
def oracle(k):
    # Scoring only. Actual receiver never gets a word-to-role mapping.
    p=policy(k,'speaker')
    return {(len(pos),int(t)):np.array([[key[j]for j in pos].index(v)for v in key])for key,(pos,t)in p.forms.items()}

class Shifted:
    """Unannounced syntax change after the first session. Start states stay attached to positions."""
    def __init__(self,predict):self.predict=predict
    def __call__(self,x,s):
        return np.roll(self.predict(x,np.roll(s,-1,axis=1)),1,axis=1)

def session(k,old,young,x,changed=False,cold=False):
    source=Source(Shifted(young) if changed else young)
    order=native_order(old)
    rules={};lex={};logs=[];mapped=[];executed=[]
    for i,command in enumerate(x):
        args,t=split(command)
        n=len(args);key=(n,t)
        if cold:rules.clear();lex.clear()
        route_fresh=key not in rules
        if route_fresh:rules[key]=infer(n,lambda q:source.respond(n,t,q))
        r,turns=rules[key]
        m=[];look=[]
        for u in args:
            first=u not in lex
            if first:lex[u]=bind(old,young,u)
            match,wordlog=lex[u]
            m.append(match);look.append([ABC[u],ABC[match],wordlog,first])
        v=command.copy();v[:n]=m;mapped.append(v)
        native=np.array(m)[r][order]
        executed.append(native)
        logs.append(dict(index=i,text=spell(command),form=[n,t],words=look,grammar=turns,new=route_fresh,
                         route=digits(r),native=spell(native),exchanges=len(turns)+2*n,
                         charged=len(turns)*int(route_fresh)+2*sum(int(w[-1])for w in look)))
    return np.stack(mapped),np.stack(executed),logs

def metric(net,x,s,y):
    out=np.stack([net.direct(x,b)for b in s])
    return int((out==y).all(2).sum())
def study_line(job):
    root,k=job
    dest=root/str(k);dest.mkdir(exist_ok=True,parents=True)
    p,x,s,y=data(k);truth=oracle(k)
    b=Frozen(k,'speaker');b.verify()
    speaker=Source(b)
    solo={}
    for (n,t),true in truth.items():
        r,turns=infer(n,lambda q:speaker.respond(n,t,q),solo=True)
        assert np.array_equal(r,true)
        solo[(n,t)]=turns
    baseline=next(t for t in readcsv(BASE/'baseline.csv')if int(t['line'])==k)
    rows=[]
    shifted=np.roll(p,1,axis=1)
    changed_truth=full.tables[shifted[None],s]
    for tag in TAGS:
        old=Frozen(k,tag);old.verify()
        mapped,cmds,logs=session(k,old,b,x)
        if tag=='V2':
            om,oc,ol=session(k,old,b,x,cold=True)
            assert np.array_equal(om,mapped) and np.array_equal(oc,cmds)
            assert all(r['charged']==r['exchanges'] for r in ol)
            for a,z in zip(logs,ol):
                assert a['grammar']==z['grammar'] and [w[:3]for w in a['words']]==[w[:3]for w in z['words']]
        # Never send these reference labels to the receiver.
        exact=0;solo_turns=0
        for r in logs:
            f=tuple(r['form']);exact+=r['route']==digits(truth[f])
            solo_turns+=len(solo[f])
            r['solo']=solo[f]
        _,reset,relog=session(k,old,b,x,changed=True)
        assert all(a['route']==digits(np.roll(truth[tuple(a['form'])],1)) for a in relog)
        raw=metric(old,x,s,y)
        words=metric(old,mapped,s,y)
        repaired=metric(old,cmds,s,y)
        stale=metric(old,cmds,s,changed_truth)
        resumed=metric(old,reset,s,changed_truth)
        allstates=np.stack([old.direct(cmds,np.full_like(cmds,i))for i in range(4)],2)
        strict=(allstates==full.tables[p]).all((1,2))
        if tag=='V2':
            assert raw==int(baseline['free_raw']) and words==int(baseline['free_help'])
        for idx,record in enumerate(logs):
            start=s[0,idx]
            pred=lambda u:digits(old.direct(u[idx:idx+1],start[None])[0])
            record.update(start=digits(start),target=digits(y[0,idx]),raw=pred(x),lexical=pred(mapped),
                          output=pred(cmds),all_inputs=bool(strict[idx]))
        wrz(dest/(tag+'.json.gz'),logs)
        if tag=='V2':wrz(dest/'shifted.json.gz',relog)
        old.verify()
        rows.append(dict(line=k,reader=tag,commands=len(p),cases=len(p)*16,raw=raw,words=words,
                repaired=repaired,strict=int(strict.sum()),routes=exact,stale=stale,reset=resumed,
                word_exchanges=sum(len(r['words'])*2 for r in logs),role_exchanges=sum(len(r['grammar'])for r in logs),
                solo_exchanges=solo_turns,session_words=sum(sum(w[-1]for w in r['words'])*2 for r in logs),
                session_roles=sum(len(r['grammar'])*int(r['new'])for r in logs)))
    b.verify()
    return rows
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('root',type=Path,nargs='?',default=Path('runs'));a.add_argument('--workers',type=int,default=3)
    args=a.parse_args();args.root.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(args.workers)as pool:
        result=[]
        for part in pool.map(study_line,[(args.root,k)for k in LINES]):
            print(part[-2],flush=True);result.extend(part)
    wr(args.root/'readers.csv',result)
