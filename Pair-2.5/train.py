"""Train the four original loops on the same batches with split grammar replies."""
from encoding25 import *
import acquire,control,argparse,platform,time,numpy as np
def train(root,seed):
    begin=time.monotonic()
    dest=root/str(seed)
    acquire.Agent=control.Agent=Reader
    acquire.train(dest,seed,1200,192)
    control.train(dest,seed,.04,'base',1200,192)
    model=load(root,seed)
    old=load(root,seed,'old')
    for group in ('body','policy'):
        for (k,v) in getattr(model,group)['word'].state_dict().items():
            assert torch.equal(v,getattr(old,group)['word'].state_dict()[k])
    game.dump(dest/'environment.json',dict(python=platform.python_version(),numpy=np.__version__,
        torch=str(torch.__version__),parameters=sum(p.numel()for p in model.parameters()),
        wall_s=time.monotonic()-begin,word_weights_identical=True))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('--seed',type=int,choices=SEEDS)
    a=p.parse_args()
    for seed in ([a.seed]if a.seed else SEEDS): train(a.root,seed)
