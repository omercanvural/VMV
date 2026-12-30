"""Generate independent phrases and score transfers. The receiver imports none of this module."""
from pathlib import Path
from inputs import BASE,LINES,FAMILIES,read,save
from network import Frozen
from talk import OPS,ABC,clarify,Speaker,frame,spell,digits,Listener
from language import Policy,structure
from task import full,skeleton
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import argparse,csv,copy,json,numpy as np,time
def csvfile(path,data):
    with path.open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def records(p):
    with p.open()as f:return list(csv.DictReader(f))
def speaker_policy(k,label):
    return Policy.restore(read(BASE/'frozen'/str(k)/(label+'.json')))
@lru_cache(maxsize=1)
def corpus():
    data=skeleton(256)
    seen={tuple(row) for groups in data.values()for g in groups for row in g}
    keys=[structure(g[0].tolist())[0]for g in data['test']]
    return seen,keys
@lru_cache(maxsize=8)
def examples(k,confirmation=False):
    orig,keys=corpus();seen=set(orig)
    if confirmation:
        seen.update(tuple(c[0])for _,_,cases in examples(k)for c in cases)
    rng=np.random.default_rng((2110000 if confirmation else 220000)+k)
    inventory=rng.permutation(OPS)
    pseudo=rng.choice(np.arange(600,1000),len(inventory),replace=False)
    out=[]
    for j,w in enumerate(inventory):
        selected=[j%9]+rng.choice([u for u in range(9)if u!=j%9],4,replace=False).tolist()
        cases=[]
        order=rng.permutation(4)
        for r,idx in enumerate(selected):
            key=keys[idx];n=int(max(key));slot=rng.integers(n)
            while True:
                args=rng.choice(OPS[OPS!=w],n,replace=False)
                args[slot]=w
                seq=args[[int(t)-1 for t in key]]
                if tuple(seq)not in seen:break
            seen.add(tuple(seq))
            st=rng.integers(4,size=6,dtype='i')
            if r:st[np.flatnonzero(seq==w)[0]]=order[r-1]
            cases.append((seq,st,full.tables[seq,st],key))
        out.append((int(w),str(pseudo[j]),cases))
    return out
def alias(p,w,word,seq):
    x=p.emit(seq[None])[0]
    return ''.join(word if t==p.lex[w]else ABC[t] for t in x if t)
def shortlog(a,goal):
    return [a.first,[[q,r,int(n)]for q,r,n in a.rounds],int(a.binding==goal),a.tested]
def summary(a):
    return ''.join(f'{q}.{v}.{n} 'for q,v,n in a.rounds).strip()
def query(head,reply,kind,rng=None):
    q=copy.copy(head);q.seen=set(head.seen);q.bits=set(head.bits);q.rounds=[]
    for _ in range(8):
        text=q.ask(kind,rng)
        if not text:break
        q.hear(text,reply(text))
    return q
def evaluate(job):
    root,k,label=job;d=root/str(k);d.mkdir(parents=True,exist_ok=True)
    p=speaker_policy(k,label);f=speaker_policy(k,'speaker')
    old=Frozen(k,label);young=Frozen(k,'speaker')
    old.verify();young.verify()
    result=[];raw=[];transfer=[];truth=[];pred=[];local=[];xs=[];always=[]
    for j,(w,word,cases)in enumerate(examples(k)):
        target=int(p.lex[w])
        demo,start,ans,key=cases[0]
        text=alias(p,w,word,demo)
        context=(word,text,digits(start),digits(ans))
        speaker=Speaker(young,f.lex[w])
        rng=np.random.default_rng(23000000+100*k+j*13)
        begin=time.process_time()
        blank=clarify(old,speaker.reply,'pair')
        cold_time=time.process_time()-begin
        head=Listener(old);begin=time.process_time()
        head.watch(*context)
        active=query(head,speaker.reply,'pair')
        warm_time=time.process_time()-begin
        one=query(head,speaker.reply,'single')
        bits=query(head,speaker.reply,'bit')
        rnd=query(head,speaker.reply,'random',rng)
        if not head.first:forced=None
        else:forced=int(rng.choice(head.pool))
        rec=dict(line=k,reader=label,family=FAMILIES[label],trial=j,word=word,template=key,
            example=text,start=context[2],result=context[3],example_states=len(set(start[demo==w].tolist())),
            remaining=head.first,context_match=int(head.binding==target),guess_match=int(forced==target),
            pair_rounds=len(active.rounds),pair_match=int(active.binding==target),pair_remaining=len(active.pool),
            single_rounds=len(one.rounds),single_match=int(one.binding==target),
            bit_rounds=len(bits.rounds),bit_match=int(bits.binding==target),
            random_rounds=len(rnd.rounds),random_match=int(rnd.binding==target),
            cold_rounds=len(blank.rounds),cold_match=int(blank.binding==target),
            cold_tested=blank.tested,pair_tested=active.tested,cold_us=round(cold_time*1e6,2),pair_us=round(warm_time*1e6,2))
        result.append(rec)
        # Invalid bindings use a stand-in for batched evaluation only. They are scored as failures below.
        bindings=[target,blank.binding,active.binding,forced]
        for seq,st,y,pattern in cases[1:]:
            t=alias(p,w,word,seq)
            truth.append(full.tables[seq]);pred.append(y);local.append(st)
            xs.append([frame(t,word,b if b is not None else 4)for b in bindings])
        raw.append(dict(trial=j,context=context,original=ABC[target],bound=ABC[active.binding]if active.binding else None,
                    pair=shortlog(active,target),cold=shortlog(blank,target),single=shortlog(one,target),
                    bit=shortlog(bits,target),random=shortlog(rnd,target)))
    ts=np.asarray(truth);y=np.asarray(pred);s=np.asarray(local);wires=np.asarray(xs)
    for idx,kind in enumerate(('familiar','cold','pair','guess')):
        x=wires[:,idx,:]
        got=old.direct(x,s)
        allstates=np.stack([old.direct(x,np.full_like(s,b))for b in range(4)],axis=2)
        assert np.array_equal(got,allstates[np.arange(len(x))[:,None],np.arange(6)[None],s])
        ok=(got==y).all(1).reshape(-1,4)
        universal=(allstates==ts).all((1,2)).reshape(-1,4)
        for j,r in enumerate(result):
            right=(kind=='familiar'or bool(r[kind+'_match']))
            r[kind+'_transfer']=int(right and ok[j].all())
            r[kind+'_allstates']=int(right and universal[j].all())
            r[kind+'_programs']=int(ok[j].sum()if right else 0)
            if kind=='pair':
                word=r['word'];w,_,cs=examples(k)[j]
                raw[j]['transfer']=[[alias(p,w,word,a),digits(st),digits(tr),digits(got[4*j+z])if raw[j]['bound']else None]for z,(a,st,tr,_)in enumerate(cs[1:])]
    old.verify();young.verify()
    csvfile(d/f'{label}.csv',result)
    import gzip
    (d/f'{label}.json.gz').write_bytes(gzip.compress(json.dumps(raw,separators=(',',':')).encode(),mtime=0))
    return label
def opts():
    ap=argparse.ArgumentParser()
    ap.add_argument('root',nargs='?',type=Path,default=Path('runs'))
    ap.add_argument('--workers',type=int,default=6)
    return ap.parse_args()
if __name__=='__main__':
    a=opts()
    with ProcessPoolExecutor(a.workers)as pool:
        for j,n in enumerate(pool.map(evaluate,[(a.root,k,t)for k in LINES for t in FAMILIES]),1):
            if j%22==0:print(j,'readers finished',flush=True)
