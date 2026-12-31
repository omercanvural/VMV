"""Exploratory controls after all 12 handoffs had been scored. No extra model runs."""
from score import *
from statistics import mean

def mismatch(data):
    groups=tasks()
    failures=[]
    for s in data['sessions']:
        for r,spec in zip(s['rows'],groups[s['size']]):
            try:
                rule=parse(s['format'],r['sent'])
            except (TypeError,ValueError):
                failures.append(dict(key=s['key'],case=r['case'],invalid=True))
                continue
            wrong=[ex for ex in spec['examples'].split() if decide(rule,ex[:3])!=ex[3]]
            if wrong:
                failures.append(dict(key=s['key'],case=r['case'],contradictions=wrong))
    return failures

def forms(r):
    a,b,t,p,f,u=r
    body=''.join(r)
    roots='abcdehiklmnoprst'
    def encode(s):
        return ''.join(roots[int(s[i:i+2],4)] for i in (0,2))
    encodings={'vmv27':a+b+t+encode(p)+f+encode(u)+'C',
               'vmv28':body,'json_string':json.dumps(body),
               'json_three':json.dumps([a+b,t+p,f+u],separators=(',',':')),
               'json_six':json.dumps(r,separators=(',',':'))}
    assert ''.join(json.loads(encodings['json_three']))==body
    return encodings

def audit(tokenizer):
    # Compare canonical spells for the same targets across the same batch boundaries.
    groups=tasks()
    version={}
    for n,rows in groups.items():
        seq=[forms(r['rule']) for r in rows]
        for k in seq[0]:
            version.setdefault(k,[]).append('\n'.join(s[k] for s in seq))
    counts,_=count([s for group in version.values() for s in group],tokenizer)
    return dict(teacher_errors=mismatch(score()),payloads={
        k:{token:sum(enc[s] for s in group) for token,enc in counts.items()}
        for k,group in version.items()})

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('tokenizer',type=Path)
    p.add_argument('--record',action='store_true')
    a=p.parse_args()
    controls=audit(a.tokenizer)
    if a.record:
        store(HOME/'controls.json',controls)
    assert controls==json.loads(read(HOME/'controls.json'))
    print(controls)
