"""Grammar probes use prediction calls only. This module has no dialect or task tables."""
from talk import OPS,ABC,Speaker,Listener,spell,digits
import string,numpy as np
BASE62=string.digits+string.ascii_uppercase+string.ascii_lowercase
SINGLE='ABCDEF'

def enc(bits):
    n=int(digits(bits),2)
    if len(bits)!=6 or not 1<=n<=62:raise ValueError('Expected a nonconstant six-bit observation')
    return BASE62[n-1]
def decode(answer):
    if len(answer)!=1 or answer not in BASE62:raise ValueError('Unknown mask')
    return np.array(list(map(int,format(BASE62.index(answer)+1,'06b'))))
def split(x):
    v=[int(j)for j in x if j]
    tag=v.pop() if v and 25<=v[-1]<=32 else 0
    if not 2<=len(v)<=6 or len(set(v))!=len(v) or len(v)+bool(tag)>6 or not set(v)<=set(OPS):
        raise ValueError('Invalid command')
    return tuple(v),tag
def mask(n,q):
    if q in ('7','8','9'):
        k=int(q)-7
        if k>=(n-1).bit_length():raise ValueError('Redundant bit')
        return [(j>>k)&1 for j in range(n)]
    if q in SINGLE[:n] and len(q)==1:return [int(j==SINGLE.index(q))for j in range(n)]
    raise ValueError('Bad question')
def calibrate(predict):
    # Pick distinct words whose output at input 0 is 0 or 1. No lexicon required.
    x=np.repeat(OPS[:,None],6,1);y=predict(x,np.zeros_like(x))[:,0]
    chosen=np.stack([OPS[y==d][:6] for d in (0,1)])
    if chosen.shape!=(2,6):raise ValueError('Insufficient independent probes')
    return chosen
class Source:
    def __init__(self,predict):
        self.predict=predict
        self.probes=calibrate(predict)
    def respond(self,n,tag,q):
        groups=mask(n,q)
        x=np.zeros((1,6),dtype='i')
        x[0,:n]=self.probes[groups,np.arange(n)]
        if tag:x[0,n]=tag
        y=self.predict(x,np.zeros_like(x))[0]
        if np.any(y>1):raise ValueError('Probe outside binary channel')
        return enc(y)

def infer(n,reply,solo=False):
    """Return the observed zero-based route and the exact on-wire exchange."""
    stream=[]
    def ask(q):
        a=reply(q)
        stream.append([q,a])
        return decode(a)
    if solo:
        r=np.full(6,n-1)
        for j in range(n-1):
            selected=ask(SINGLE[j])==1
            if np.any(r[selected]!=n-1):raise ValueError('Inconsistent role')
            r[selected]=j
    else:
        r=sum(ask(str(7+i))<<i for i in range((n-1).bit_length()))
    if set(r)!=set(range(n)):raise ValueError('Incomplete role assignment')
    return r,stream

def bind(predict,source,focus):
    """2.2 word questions with a one-character encoding for each side."""
    old=Listener(predict)
    speaker=Speaker(source,focus)
    turns=[]
    for q,expanded in [('L','014'),('R','234')]:
        v=speaker.reply(expanded)
        a=BASE62[4*int(v[0])+int(v[1])]
        turns.append([q,a])
        old.hear(expanded,digits(divmod(BASE62.index(a),4)))
    if old.binding is None:raise ValueError('Unresolved old word')
    return old.binding,turns

def native_order(predict):
    model=Source(predict)
    seen,_=infer(6,lambda q:model.respond(6,0,q))
    if set(seen)!=set(range(6)):raise ValueError('Expected a permutation')
    return np.argsort(seen)
