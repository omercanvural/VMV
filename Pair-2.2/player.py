"""Blind receiver. Has no import of the task, teacher, language or label generator."""
from attention import init, softmax, Adam, np

ARCH = dict(read='last', length=True, prior=1.5, head=0, lr=.32)

def observe(p, x, s):
    """Vectorized form of the 1.7 learner. ID 0 pads a framed message on the right."""
    b = len(x)
    n = (x != 0).sum(1)
    key = x[np.arange(b), n-1]
    logits = p['base'][None] + p['len'][n] + p['gate'][key]
    logits = np.where(np.arange(6)[None,None,:] < n[:,None,None], logits, -np.inf)
    route = softmax(logits)
    act = softmax(p['action'][x])
    a = act[np.arange(b)[:,None,None],np.arange(6)[None,None,:],s[:,:,None]]
    probs = (route[:,:,:,None]*a).sum(2)
    return probs, (key,n,route,act,a)

def gradients(p,x,s,cache,choice,bits=None,slot=False):
    """Negative log probability of the outcome or observed correctness event."""
    key,n,r,act,a = cache
    b = len(x)
    z = np.take_along_axis(a,choice[:,:,None,None],axis=-1)[:,:,:,0]
    chosen = (z*r).sum(2,keepdims=True)
    weight = 1.
    if bits is not None:
        # d[-log(1-p)] = -p/(1-p) * d[-log(p)] for an incorrect guess.
        event = chosen if bits.ndim == 2 else chosen.prod(1,keepdims=True)
        weight = np.where(bits.reshape(b,-1,1), 1., -event/np.maximum(1.-event,1.e-6))
    if slot:
        mask = np.arange(6)[None,:] == (np.arange(b)%6)[:,None]
        weight = weight*mask[:,:,None]*6
    post = r*z/np.maximum(chosen,1.e-30)
    g = weight*(r-post)/(6*b)
    grad = {k:np.zeros_like(w) for k,w in p.items()}
    grad['base'] = g.sum(0)
    np.add.at(grad['gate'],key,g)
    np.add.at(grad['len'],n,g)
    idx = (np.arange(6*b).reshape(b,1,6)*16+(s*4+choice)[:,:,None])
    counts = np.bincount(idx.ravel(),weights=(post*weight).ravel(),minlength=b*6*16)
    counts = counts.reshape(b,6,4,4).astype(act.dtype)
    d = (counts.sum(3,keepdims=True)*act-counts)/(6*b)
    np.add.at(grad['action'],x,d)
    return grad

class Receiver:
    def __init__(self,seed,width):
        self.net = init(seed,width,ARCH)
        self.opt = Adam(self.net)
        self.rng = np.random.default_rng(seed+301)
    def guess(self,x,s,explore=False):
        probs,cache = observe(self.net,x,s)
        guess = probs.argmax(2)
        if explore:
            guess = np.where(self.rng.random(s.shape)<.15,self.rng.integers(4,size=s.shape),guess)
        self.last = (x,s,cache,guess)
        return guess
    def correct(self,outcomes):
        x,s,c,_ = self.last
        self.opt.update(gradients(self.net,x,s,c,outcomes),ARCH['lr'])
    def reward(self,bits,slot=False):
        x,s,c,guess = self.last
        self.opt.update(gradients(self.net,x,s,c,guess,bits,slot),ARCH['lr'])
    def predict(self,x,s):
        return observe(self.net,x,s)[0].argmax(2)
