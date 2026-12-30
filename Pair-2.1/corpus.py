"""Ground-truth generator isolated from the network."""
from model import VOCAB,Path,np
import json,random
BASE=Path(__file__).resolve().parent
language=json.loads((BASE/'dialect.json').read_text())
words=''.join(language['letters'])
forms={a:b for a,b in [pair.split('=')for pair in language['grammar'].split()]}
forms['123456']='123456'
shapes=list(forms)
assert len(words)==21 and set(words+'0123atzouvfE')==set(VOCAB)
alphabet={c:i for i,c in enumerate(VOCAB)}
fn=np.array([[int(i)for i in language['actions'].get(c,'0000')]for c in VOCAB])
def expand(v):
    for form,refs in forms.items():
        if len(v)==len(form)and all((a.isdigit()and b in words) or a==b for a,b in zip(form,v)):
            return ''.join(v[form.index(k)]for k in refs)
    raise ValueError('Expected a canonical letter command from group 500')
def encode(m):return [alphabet[c] for c in m]
def make(vs,states):
    codes=np.array([encode(s)for s in vs])
    rows=np.array([encode(expand(s)) for s in vs])
    labels=fn[rows,states]
    return (np.concatenate((states,codes),axis=1),np.concatenate((states,rows),axis=1),labels)
def corpus(seed):
    r=random.Random(seed)
    bag={s:[]for s in ('train','valid','test','repeat')}
    for form,refs in forms.items():
        n=max(map(int,refs));size=288 if n==2 else 2304
        used=set();all_v=[]
        while len(all_v)<size+48+84:
            arg=''.join(r.sample(words,n))
            if arg in used:continue
            used.add(arg)
            all_v.append(''.join(arg[int(c)-1]if c.isdigit()else c for c in form))
        repeated=[]
        for _ in range(84):
            arg=r.sample(words,n)
            i,j=r.sample(range(n),2);arg[i]=arg[j]
            repeated.append(''.join(arg[int(c)-1]if c.isdigit()else c for c in form))
        for name,vs in zip(bag,(all_v[:size],all_v[size:size+48],all_v[size+48:],repeated)):bag[name].append(vs)
    for key in ['train','valid','test']:
        a=[expand(v)for group in bag[key]for v in group]
        assert len(set(a))==len(a)
    sets=[set(expand(v)for g in bag[k]for v in g)for k in ['train','valid','test']]
    assert len(set.union(*sets))==sum(map(len,sets))
    return bag
def arrays(groups,count=1,seed=55):
    rng=np.random.default_rng(seed)
    out=[]
    for g in groups:
        vs=g*count
        out.append(make(vs,rng.integers(0,4,(len(vs),6))))
    return out
def batches(groups,seed,batchsize,steps):
    # Each window balances the 9 forms. Each batch contains one uniform length.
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
