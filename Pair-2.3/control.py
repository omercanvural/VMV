"""Post-hoc Q4 controls for example copying and the six-digit output constraint."""
from qwen import *
def control_prompt(r,kind):
    if kind=='copy':
        return 'Copy the following six digits exactly. Return only the six digits.\n'+r['target']
    lines=user(r,'route').splitlines()
    return lines[0]+'\n'+lines[-1]
def run(args):
    assert digest(args.model)==Q4
    d=args.root/'q4'
    cases=read(d/'cases.json')
    with running_server(args.model,args.engine,2,0)as url:
        c=Model(url)
        for kind in ['copy','nodemo']:
            rows=[]
            for i,r in enumerate(cases):
                if r['line']<1806:continue
                rows.append(dict(idx=i,gold=r['target'],**ask(c,control_prompt(r,kind),6)))
            wrz(d/(kind+'.json.gz'),rows)
            print(kind,len(rows),sum(r['gold']==r['answer']for r in rows),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--model',type=Path,required=True);a.add_argument('--engine',required=True)
    a.add_argument('--root',type=Path,default=Path('runs'));run(a.parse_args())
