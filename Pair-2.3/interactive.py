"""Qwen chooses each next question online. A deterministic executor uses complete transcripts."""
from prompting import instruction
from qwen import *
def consume(r,history):
    n=r['n']
    width=(n-1).bit_length()
    if len(history)!=width:return None
    a={q:ans for q,ans in history}
    if sorted(a)!=list('789'[:width]):return None
    try:route,_=infer(n,lambda q:a[q])
    except ValueError:return None
    return ''.join(r['values'][j] for j in route)
def run(args):
    assert digest(args.model)==Q4
    d=args.root/'q4'
    cases=read(d/'cases.json')
    rows=[]
    with running_server(args.model,args.engine,args.threads,0)as url:
        c=Model(url)
        for idx,r in enumerate(cases):
            if r['line']>=1806:continue
            answers=dict(r['turns'])
            history=[];log=[];pred=None
            for _ in range(4):
                p=instruction(dict(n=r['n'],turns=history),len(history),'raw')
                response=c.post('/completion',dict(prompt=p,temperature=0,seed=42,cache_prompt=True,stream=False,
                                     n_predict=1,grammar='root ::= [0789]'))
                q=response['content']
                log.append(dict(prompt=p,q=q,input_tokens=response['tokens_evaluated'],output_tokens=response['tokens_predicted']))
                if q=='0':
                    pred=consume(r,history)
                    reason='complete' if pred else 'early'
                    break
                if q not in answers or q in dict(history):
                    reason='invalid';break
                history.append([q,answers[q]])
            else:reason='limit'
            rows.append(dict(idx=idx,turns=history,log=log,status=reason,pred=pred,target=r['target']))
            if len(rows)%18==0:print(len(rows),collections.Counter(a['status']for a in rows),flush=True)
    wrz(d/'online.json.gz',rows)
    print('both',sum(a['pred']==a['target'] and b['pred']==b['target'] for a,b in zip(rows[::2],rows[1::2])))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--model',type=Path,required=True);a.add_argument('--engine',required=True)
    a.add_argument('--root',type=Path,default=Path('runs'));a.add_argument('--threads',type=int,default=2)
    run(a.parse_args())
