"""Replace every learned prediction by ordinary arithmetic and repeat the symbolic tests."""
from itertools import product
from tempfile import TemporaryDirectory
import contextlib,io
import peers
from study import *
from followup import follow
from depth import run_depth

class Plain(Kernel):
    def __init__(self,seed):
        self.words={a+b:bytes([i//4,i%4,j//4,j%4])+bytes(range(4,256))
                    for i,a in enumerate(ROOTS) for j,b in enumerate(ROOTS)}
        self.branch=bytes(t if a==b else f for a,b,t,f in product(range(4),repeat=4))

def check():
    p=Plain(0)
    for seed in IDS:
        k=Kernel(seed)
        assert p.words==k.words and p.branch==k.branch
    print('All three frozen kernels exactly equal direct arithmetic.')

def ablate(dest):
    check()
    peers.Kernel=Plain
    try:
        with TemporaryDirectory() as tmp:
            target=Path(tmp)
            with contextlib.redirect_stdout(io.StringIO()):
                run(target)
                follow(target)
                run_depth(target)
            fields=['tasks.jsonl','lessons.jsonl','faults.jsonl','summary.json','pressure.jsonl',
                    'arrivals.jsonl','patches.jsonl','extra.json','depth.jsonl']
            for name in fields:
                assert (dest/name).read_bytes()==(target/name).read_bytes(),name
            print('All',len(fields),'symbolic output files reproduced without learned predictions.')
    finally:
        peers.Kernel=Kernel

if __name__=='__main__':
    ablate(HERE/'runs')
