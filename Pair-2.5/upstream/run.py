"""Run independent seeds with three matched question prices on a shared acquired executor."""
from game import *
import acquire,control,time,sys
SEEDS=(2401,2402,2403)
PRICES={'base':.04,'free':0.,'high':.35}
def run(root,seed):
    dest=root/str(seed)
    begin=time.monotonic()
    acquire.train(dest,seed,1200,192)
    for key,price in PRICES.items():
        print('price',price,flush=True)
        control.train(dest,seed,price,key,1200,192)
    dump(dest/'environment.json',dict(torch=str(torch.__version__),numpy=np.__version__,python=sys.version.split()[0],
          wall_s=round(time.monotonic()-begin,4),parameters=sum(p.numel() for p in control.agent_from(dest,'base').parameters())))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path,nargs='?',default=Path('runs'))
    p.add_argument('--seed',type=int,choices=SEEDS)
    args=p.parse_args()
    for seed in ([args.seed] if args.seed else SEEDS):run(args.root,seed)
