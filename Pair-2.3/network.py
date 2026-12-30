"""Read-only VMV inference. No optimization or updates."""
from player import observe,np
from inputs import BASE,digest
from talk import OPS
class Frozen:
    def __init__(self,k,name,folder='frozen'):
        self.file=BASE/folder/str(k)/(name+'.npz')
        self.before=digest(self.file)
        with np.load(self.file,allow_pickle=False)as z:self.net=dict(z)
        for w in self.net.values():w.setflags(write=False)
    def direct(self,x,s):
        return observe(self.net,x,s)[0].argmax(2)
    def __call__(self,x,s):
        # In isolation all six message slots are identical. Any normalized route
        # combines the same distribution. The full output head has the same argmax.
        if len(x) and np.all(x==x[:,:1]):
            return self.net['action'][x[:,:1],s].argmax(2)
        return self.direct(x,s)
    def verify(self):
        assert self.before==digest(self.file) and not any(w.flags.writeable for w in self.net.values())
        x=np.repeat(OPS[OPS<len(self.net['action'])][:,None],6,axis=1)
        for d in range(4):
            s=np.full_like(x,d)
            assert np.array_equal(self(x,s),self.direct(x,s))
