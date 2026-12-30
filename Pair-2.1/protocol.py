"""Sender-side compiler for a complete definition sheet, a delta or a self-contained message."""
from evolve import *
from core import Core,ROUTES,WORDS,TAGS,inline,routeid,patch
CANON=Core(KEYS)
INDEX=np.array([CANON.ops.index(tuple(t))if i in IDS else -1 for i,t in enumerate(full.tables)])
assert [full.units[i]for i in IDS]==WORDS
def sheet(p):
    meanings={int(p.lex[j]):int(INDEX[j])for j in IDS}
    vocabulary=''.join(f'{meanings[i]:03}'for i in IDS)
    rules=[]
    for pattern,(pos,tag)in sorted(p.forms.items()):
        labels=[pattern[j] for j in pos]
        order=[labels.index(t)for t in pattern]
        rules.append((full.units[tag]if tag else '0')+f'{routeid(order):05}')
    header=vocabulary+''.join(rules)
    Core(KEYS).install(header)
    return header
def delta(old,new):
    # Encode changes as disjoint cycles. Add 256 to the last index of each cycle.
    prev={old[i:i+3]:i//3 for i in range(0,768,3)}
    nxt=[prev[new[i:i+3]]for i in range(0,768,3)]
    edits=[];seen=set()
    for start in range(256):
        if start==nxt[start] or start in seen:continue
        j=start
        while j not in seen:
            seen.add(j);edits.append(j);j=nxt[j]
        assert j==start
        edits[-1]+=256
    return f'{len(edits):03}'+''.join(f'{i:03}'for i in edits)+new[768:]
def serialized(p,g):
    a=texts(speak(p,g))
    assert len(set(a))==len(a)
    return a
def added(p,k,meter):
    """Separate extension stress test. Choose one fresh syntax rule per round on 48 dev messages."""
    rng=np.random.default_rng(41000000+k)
    available={''.join(str(j+1)for j in r)for r in ROUTES if 2<=max(r)+1<=5}-set(p.forms)
    q=copy.deepcopy(p)
    held=[];logs=[]
    for iteration in range(6):
        n=[2,3,4,5,3,4][iteration]
        key=str(rng.choice(sorted(key for key in available if len(set(key))==n)))
        available.remove(key)
        positions=[key.index(c)for c in sorted(set(key))]
        taken={t for pos,t in q.forms.values()if len(pos)==n}
        unused=sorted(set(range(25,33))-taken)
        samples=[];seen=set()
        while len(samples)<132:
            # Preserve the old local frequency mixture.
            args=[]
            while len(args)<n:
                t=int(rng.choice(IDS[:21]if rng.random()<.5 else IDS[21:]))
                if t not in args:args.append(t)
            vals=tuple(args[int(c)-1]for c in key)
            if vals in seen:continue
            seen.add(vals);samples.append(vals)
        dev=np.array(samples[:48],dtype='i')
        held.append(np.array(samples[48:],dtype='i'))
        candidates=[];samples=[]
        for j in range(16):
            rule=[rng.permutation(positions).tolist(),int(rng.choice(unused))]
            candidates.append(rule)
            q.forms[key]=rule
            samples.append(texts(q.emit(dev)))
        costs=meter.count(samples)
        q.forms[key]=candidates[int(np.argmin(costs))]
        logs.append(dict(pattern=key,candidates=candidates,dev_tokens=costs,selected=q.forms[key]))
    return q,held,logs
def compile_line(root,k,meter):
    d=root/str(k);g=world(256)['test']
    p=natives_for_sheet(root,k)
    q,other,logs=added(p['free'],k,meter)
    save(d/'extended.json',q.export());save(d/'extension-log.json',logs)
    save(d/'novel.json',[a.tolist()for a in other])
    out=[]
    for name,c in dict(**p,extended=q).items():
        groups=other if name=='extended'else g
        body=serialized(c,groups)
        h=sheet(c);change=delta(sheet(p['V2']),h)
        assert patch(sheet(p['V2']),change)==h
        runtime=Core(KEYS).install(h)
        seq=INDEX[np.vstack(groups)]
        bare=[inline(s.tolist())for s in seq]
        assert np.array_equal([runtime.unpack(t)for t in body],seq)
        assert np.array_equal([runtime.unpack_inline(t)for t in bare],seq)
        a,b,f,upd=meter.count([body,bare,[h],[change]])
        save(d/f'{name}-wire.json',dict(header=h,delta=change,messages=body,inline=bare))
        out.append(dict(line=k,format=name,commands=len(body),body=a,inline=b,header=f,delta=upd,
                        symbols=speak(c,groups).astype(bool).sum(),changed=sum(x!=y for x,y in zip(body,serialized(p['V2'],g)))if groups is g else ''))
    return out
def natives_for_sheet(root,k):
    return dict(V2=founder(k),**{b:policy(root/str(k)/b/'6.json')for b in BRANCHES})
if __name__=='__main__':
    a=arguments()
    meter=Meter()
    try:res=[r for k in SEEDS for r in compile_line(a.root,k,meter)]
    finally:meter.close()
    write(a.root/'costs.csv',res)
    for fmt in ('V2','free','guard','extended'):
        sel=[x for x in res if x['format']==fmt]
        print(fmt,{s:sum(float(x[s])for x in sel)for s in sel[0]if s not in ('line','format')and sel[0][s]!=''})
