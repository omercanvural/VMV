"""Held-out operations absent from a smaller native vocabulary."""
from trials import *
from small_source import SMALL
from chain import execute,learn
def dataset(k):
    rng=np.random.default_rng(420000+k)
    seen=set();keys=corpus()[1]
    aliases=rng.choice(np.arange(600,1000),235,replace=False)
    for j,w in enumerate(rng.permutation(OPS[21:])):
        selected=[j%9]+rng.choice([u for u in range(9)if u!=j%9],4,replace=False).tolist()
        cases=[]
        order=rng.permutation(4)
        for r,idx in enumerate(selected):
            key=keys[idx];n=int(max(key));slot=rng.integers(n)
            while True:
                args=rng.choice(OPS[:21],n,replace=False)
                args[slot]=w
                seq=args[[int(t)-1 for t in key]]
                if tuple(seq)not in seen:break
            seen.add(tuple(seq))
            st=rng.integers(4,size=6,dtype='i')
            if r:st[np.flatnonzero(seq==w)[0]]=order[r-1]
            cases.append((seq,st,full.tables[seq,st],key))
        yield int(w),str(aliases[j]),cases
def render(p,w,name,c):
    seq,start,end,key=c
    pos,tag=p.forms[key]
    return ''.join(name if seq[j]==w else ABC[p.lex[seq[j]]]for j in pos)+(ABC[tag]if tag else ''),digits(start),digits(end)
def study(spec):
    root,k,tag=spec
    d=root/str(k);d.mkdir(parents=True,exist_ok=True)
    small=Frozen(k,tag,'small');teacher=Frozen(k,'speaker')
    small.verify();teacher.verify()
    p=Policy.restore(read(BASE/'small'/str(k)/(tag+'.json')))
    post=speaker_policy(k,'speaker')
    res=[]
    for j,(w,focus,cases)in enumerate(dataset(k)):
        speaker=Speaker(teacher,post.lex[w])
        demo=render(p,w,focus,cases[0])
        before=time.process_time()
        path,turns,probes,used=learn(small,speaker.reply,focus,demo,prune=False)
        runtime=(time.process_time()-before)*1000
        # Score the actual composition by standard unoptimized forward passes.
        trial=np.tile(np.arange(4,dtype='i')[:,None],(1,6))
        for word in path:trial=small.direct(np.full_like(trial,word),trial)
        matched=bool(path) and np.array_equal(trial[:,0],full.tables[w])
        success=[];strict=[];prove=[]
        for c in cases[1:]:
            text,st,goal=render(p,w,focus,c)
            s=np.vstack([c[1],np.tile(np.arange(4)[:,None],(1,6))])
            y=full.tables[c[0][None,:],s]
            got=execute(small,focus,text,s,path)if path else np.full_like(y,-1)
            success.append(bool((got[0]==y[0]).all()));strict.append(bool((got[1:]==y[1:]).all()))
            prove.append([text,st,goal,digits(got[0])if path else None])
        res.append(dict(line=k,tag=tag,family=FAMILIES[tag],episode=j,word=focus,example=demo[0],start=demo[1],output=demo[2],
            seen=used,q=' '.join(a+'.'+b for a,b in turns),rounds=len(turns),steps=len(path),path=spell(path),probes=probes,
            correct=int(matched),transfer=int(matched and all(success)),strict=int(matched and all(strict)),ms=round(runtime,4),
            tests=json.dumps(prove,separators=(',',':'))))
    small.verify();teacher.verify()
    csvfile(d/f'small-{tag}.csv',res)
    return k
if __name__=='__main__':
    a=opts()
    with ProcessPoolExecutor(a.workers)as pool:
        for i,k in enumerate(pool.map(study,[(a.root,k,t)for k in LINES for t in SMALL]),1):
            if i%10==0:print(i,flush=True)
