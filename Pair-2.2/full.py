"""Extended vocabulary for Pair 1.5 canonical words. Only the data generator uses the tables."""
from corpus import *
from model import V as BASE_V
import re
raw={w:int(x) for w,x in language['letters'].items()}
literals=[str(i).zfill(3)for i in range(256) if i not in raw.values()]
units=list(VOCAB)+literals
V=len(units)
assert V==268
ids={w:k for k,w in enumerate(units)}
number={**raw,**{k:int(k)for k in literals}}
tables=np.array([[(number.get(w,0)>>s)&3 for s in [6,4,2,0]]for w in units])
archived=json.loads((BASE/'archive.json').read_text())
def split(m):
    z=tuple(re.findall('[a-zA-Z]|[0-9]{3}',m))
    if ''.join(z)!=m or any(c not in ids for c in z):raise ValueError('Noncanonical token')
    return z
def unpack(seq):
    for form,refs in forms.items():
        if len(form)==len(seq) and all((c.isdigit()and w in number) or w==c for c,w in zip(form,seq)):
            return tuple(seq[form.index(j)] for j in refs)
    raise ValueError('Invalid command')
def tokenize(seq):return [ids[c]for c in seq]
def make(vs,states):
    x=np.array([tokenize(v)for v in vs])
    y=np.array([tokenize(unpack(v))for v in vs])
    return np.concatenate((states,x),1),np.concatenate((states,y),1),tables[y,states]
reserved=set()
for k,items in archived.items():
    for s,literal in items:
        msg=unpack(split(s))
        assert ''.join(str(number[k]).zfill(3)for k in msg)==literal
        reserved.add(msg)
assert len(reserved)==960
def corpus(seed):
    rng=random.Random(seed)
    data={k:[]for k in ('train','valid','test')}
    used=reserved.copy()
    for form,refs in forms.items():
        n=max(map(int,refs));vs=[]
        while len(vs)<4608+48+84:
            args=[]
            while len(args)<n:
                t=rng.choice(words if rng.random()<.5 else literals)
                if t not in args:args.append(t)
            v=tuple(args[int(c)-1]if c.isdigit()else c for c in form)
            meaning=tuple(args[int(c)-1]for c in refs)
            if meaning in used:continue
            used.add(meaning);vs.append(v)
        for k,z in zip(data,(vs[:4608],vs[4608:-84],vs[-84:])):data[k].append(z)
    assert set(number)==set(t for g in data['train']for v in g for t in v if t in number)
    return data
def arrays(groups,count=1,seed=55):
    rng=np.random.default_rng(seed)
    return [make(g*count,rng.integers(0,4,(len(g)*count,6))) for g in groups]
def original(seed,count=8):
    rng=np.random.default_rng(seed)
    ans={}
    for key,rows in archived.items():
        items=[split(m)for m,_ in rows]
        groups=[[m for m in items if len(m)==n]for n in sorted({len(m)for m in items})]
        ans[key]=[make(g*count,rng.integers(0,4,(len(g)*count,6)))for g in groups]
    return ans
def batches(groups,seed,batchsize,steps):
    rng=np.random.default_rng(seed)
    order=np.repeat(np.arange(9),batchsize)
    for j in range(0,steps,9):
        inds=order.copy()
        lengths=np.array([len(k)for k in shapes])
        rng.shuffle(inds)
        ix=inds[np.argsort(lengths[inds],kind='stable')].reshape(9,batchsize)
        rng.shuffle(ix)
        for group in ix:
            states=rng.integers(0,4,(batchsize,6))
            v=[groups[i][rng.integers(len(groups[i]))] for i in group]
            yield make(v,states)
