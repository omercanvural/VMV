"""Train a fresh receiver. Choose a new output filename for each run."""
from trial import *
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--format',choices=['core','V2','free','guard','explicit'],default='core')
    p.add_argument('--line',type=int,choices=SEEDS,default=1800)
    p.add_argument('--seed',type=int,default=28210001)
    args=p.parse_args()
    if args.output.exists():p.error('Choose a new file')
    if args.format=='core':
        agent,hit,curve,t=teach_core(args.seed)
        print('Primed after',hit,'six-position practice commands. Last primitive check',curve[-1][1],'/ 12.')
        if not hit:p.error('Calibration failed. No model written.')
    else:
        sender=natives(BASE/'runs',args.line)[args.format]
        h,agent,_=run(sender,args.seed,lesson(world(256),args.seed,240,'val',True),'visitor',True,tuning=SETTINGS[256])
        print('Sustained validation target',h['hit'],'Final validation',h['curve'][-1][1],'/ 432.')
    with args.output.open('xb')as f:np.savez_compressed(f,**agent.net)
