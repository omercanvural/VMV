"""Initializer and original 1.7 inference for cross-checks. Only symbol IDs and state IDs enter forward()."""
from model import np,softmax,Adam
def init(seed,vocab,a,dtype=np.float32):
    rng=np.random.default_rng(seed)
    def r(shape):return rng.normal(0,.04,shape).astype(dtype)
    # A shared categorical head for all word/state pairs, no action labels or grammar supplied.
    net={'action':r((vocab,4,4)),'base':r((6,6))}
    net['base']+=np.eye(6,dtype=dtype)*a['prior']
    if a['length']:net['len']=r((7,6,6))
    if a['read']!='none':net['gate']=r((vocab,6,6))
    if a['head']>0:
        h=a['head']
        net['action']=r((vocab,4,h))
        net['out']=r((h,4))*5
    return net
def context(x,read):
    if read=='first':return x[:,:1]
    if read=='last':return x[:,-1:]
    if read=='edges':return x[:,[0,-1]]
    if read=='all':return x
    return None
def forward(p,a,x,s,train=False):
    b,n=x.shape
    key=context(x,a['read'])
    gate=p['base'][:,:n]
    if a['length']:gate=gate+p['len'][n,:,:n]
    if key is not None:
        gate=gate+(p['gate'][key[:,0],:,:n]if key.shape[1]==1 else p['gate'][key,:,:n].sum(1))
    route=softmax(gate)
    # Each word gives a categorical distribution over next states for every starting state.
    raw=p['action'][x]
    act=softmax(raw@p['out'] if a['head']else raw)
    # B x channels x candidate tokens x possible next states
    bi=np.arange(b)[:,None,None];ji=np.arange(n)[None,None,:]
    vals=act[bi,ji,s[:,:,None],:]
    probs=(route[...,None]*vals).sum(2)
    if train:return probs,(key,raw,act,route,vals)
    return probs
