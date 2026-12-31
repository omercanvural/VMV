"""Rebuild each spelling negotiation and freeze a winner using only practice evidence."""
from pathlib import Path
import json, argparse
from family import TRIPLES, decide
from encoding import count

HOME=Path(__file__).resolve().parent
D=HOME/'design'
TOKENS=('o200k','qwen')
def read(p):
    return p.read_text().removesuffix('\n')

def store(p,v):
    p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')

def content(r):
    return ''.join(decide(r,q) for q in TRIPLES)

def material():
    return [json.loads(row) for fname in ['propose','revise']
            for row in read(D/(fname+'.txt')).splitlines()[-4:]]

def reconstruct():
    batches=[]
    samples=[]
    for first,second in [('a','s'),('s','a')]:
        outputs=[read(D/(key+'.txt')) for key in (first+'1',second+'2',first+'3')]
        proposed=outputs[0]
        adapted='\n'.join(outputs[1].splitlines()[4:])
        prompts=[read(D/'propose.txt'),read(D/'revise.txt').replace('{message}',proposed),
                 read(D/'decode.txt').replace('{message}',adapted)]
        batches.extend(zip(prompts,outputs))
        for j,(name,text) in enumerate(((first+'1',proposed),(second+'2',adapted))):
            guesses=outputs[j+1].splitlines()[:4]
            exact=sum(content(json.loads(row))==content(truth)
                      for row,truth in zip(guesses,material()[4*j:4*j+4]))
            samples.append((name,text,exact))
    return batches,samples

def select(tokenizer=None):
    batches,samples=reconstruct()
    texts=[s for pair in batches for s in pair]+[s for _,s,_ in samples]
    if tokenizer:
        enc,meta=count(texts,tokenizer)
    else:
        known=json.loads((D/'selection.json').read_text())
        enc={k:dict(zip(texts,known['messages'][k])) for k in TOKENS}
        meta=known['tokenizers']
    candidates=[dict(id=key,guide=text.splitlines()[0],correct=n,**{k:v[text] for k,v in enc.items()})
                for key,text,n in samples]
    winner=min(candidates,key=lambda v:(-v['correct'],v['o200k'],v['qwen']))
    return dict(winner=winner['id'],guide=winner['guide'],candidates=candidates,
        development={k:sum(v[s] for pair in batches for s in pair) for k,v in enc.items()},
        messages={k:[v[s] for s in texts] for k,v in enc.items()},tokenizers=meta)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tokenizer',type=Path)
    p.add_argument('--record',action='store_true')
    args=p.parse_args()
    report=select(args.tokenizer)
    if args.record:
        assert args.tokenizer
        store(D/'selection.json',report)
    assert report==json.loads((D/'selection.json').read_text())
    print(json.dumps(report,ensure_ascii=False,indent=2))
