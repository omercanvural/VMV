"""VMV speakers and the split. All semantics here stay on the environment side."""
import numpy as np,torch,itertools,json,gzip
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
ABC='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
def readz(path):return json.loads(gzip.decompress(Path(path).read_bytes()))
def writez(path,value):Path(path).write_bytes(gzip.compress(json.dumps(value,separators=(',',':')).encode(),mtime=0))
def dump(path,value):Path(path).write_text(json.dumps(value,indent=2)+'\n')
def read(path):return json.loads(Path(path).read_text())
def code(x):return ''.join(map(str,x))
def split():
    rng=np.random.default_rng(240021)
    omit=set(read(DATA/'excluded.json'))
    parts={k:{}for k in ('train','dev','test')}
    for n in range(2,7):
        routes=np.array([t for t in itertools.product(range(n),repeat=6)if len(set(t))==n and code(t) not in omit])
        rng.shuffle(routes);L=len(routes)
        for name,v in zip(parts,(routes[L//5:],routes[:L//10],routes[L//10:L//5])):
            parts[name][n]=torch.tensor(v)
    f=np.array(list(itertools.product(range(4),repeat=4)));rng.shuffle(f)
    for name,w in zip(parts,(f[64:],f[:16],f[16:64])):
        parts[name]['word']=torch.tensor(w)
    return parts
@lru_cache(None)
def corpus():return split()
def planes(route):
    groups=(route[:,:,None]>>torch.arange(3))&1
    return (groups*torch.tensor([32,16,8,4,2,1])[None,-route.size(1):,None]).sum(1)
def pairs(tables):
    return (tables.reshape(-1,2,2)*torch.tensor([4,1])).sum(-1)+1
def lookup(values,route):
    return values.gather(1,route[:,None]).squeeze(1)
def states(N):
    u=torch.randint(4,(N,6))
    a=torch.rand(N,1)
    return torch.where(a<.3,u[:,:1],torch.where(a<.6,(u%2)+2*(u[:,0:1]//2),u))
def word_batch(N,part):
    lib=corpus()[part]['word']
    tab=lib[torch.randint(len(lib),(N,))]
    state=states(N)
    return state,pairs(tab),tab.gather(1,state)
def grammar_batch(N,part):
    data=corpus()[part];a=[]
    for j in range(2,7):
        lib=data[j]
        a.append(lib[torch.randint(len(lib),((N+4)//5,))])
    r=torch.cat(a)[torch.randperm(len(a[0])*5)[:N]]
    n=r.amax(1)+1
    s=states(N)
    values=torch.randint(4,(N,6,4)).gather(2,s[:,None].expand(-1,6,-1))
    # Include equal-value commands, uniform starts and independent digit values.
    mix=torch.rand((N,1,1))
    values=torch.where(mix<.13,values[:,0:1],torch.where(mix<.52,values[:,:,:1],values))
    values=values.masked_fill(torch.arange(6)[None,:,None]>=n[:,None,None],4)
    return values,planes(r),lookup(values,r)
def supply(mode,N,part='train'):
    return (grammar_batch if mode=='grammar'else word_batch)(N,part)
