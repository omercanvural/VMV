"""One-turn clarification and task-only agreement, including fresh examples."""
from trials import *
from talk import immediate
import gzip
def job(spec):
    root,k,label=spec;d=root/str(k)
    p=speaker_policy(k,label);f=speaker_policy(k,'speaker')
    old=Frozen(k,label);young=Frozen(k,'speaker')
    old.verify();young.verify()
    for confirm in (False,True):
        logs=[];allx=[];states=[];goals=[];truth=[]
        for j,(w,word,cases)in enumerate(examples(k,confirm)):
            target=int(p.lex[w])
            demo,start,out,key=cases[0]
            context=[word,alias(p,w,word,demo),digits(start),digits(out)]
            reply=Speaker(young,f.lex[w]).reply
            begin=time.process_time()
            head=Listener(old);head.watch(*context)
            a=query(head,reply,'wide')
            timer=time.process_time()-begin
            seq,st,y,_=cases[1]
            now,urgent=immediate(head,word,alias(p,w,word,seq),digits(st),reply)
            rec=dict(trial=j,word=word,context=context,initial=head.first,q=a.rounds,bind=ABC[a.binding]if a.binding is not None else None,
               correct=int(a.binding==target),remaining=len(a.pool),tested=a.tested,micros=round(timer*1e6,2),
               now=now,now_q=urgent.rounds,now_ok=int(now==digits(y)),now_left=len(urgent.pool))
            logs.append(rec)
            for seq,st,y,_ in cases[1:]:
                t=alias(p,w,word,seq)
                allx.append(frame(t,word,a.binding if a.binding is not None else 4))
                goals.append(y);states.append(st);truth.append(full.tables[seq])
        sx=np.asarray(allx);s=np.asarray(states)
        got=old.direct(sx,s)
        all_inputs=np.stack([old.direct(sx,np.full_like(s,v))for v in range(4)],2)
        matches=(got==np.asarray(goals)).all(1).reshape(-1,4)
        exact=(all_inputs==np.asarray(truth)).all((1,2)).reshape(-1,4)
        for j,r in enumerate(logs):
            r.update(transfer=int(r['correct']and matches[j].all()),strict=int(r['correct']and exact[j].all()))
        name='fresh'if confirm else 'wide'
        (d/f'{label}-{name}.json.gz').write_bytes(gzip.compress(json.dumps(logs,separators=(',',':')).encode(),mtime=0))
    old.verify();young.verify()
    return k
if __name__=='__main__':
    a=opts()
    with ProcessPoolExecutor(a.workers)as pool:
        for i,k in enumerate(pool.map(job,[(a.root,k,t)for k in LINES for t in FAMILIES]),1):
            if not i%22:print(i,flush=True)
