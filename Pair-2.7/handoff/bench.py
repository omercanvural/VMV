"""Generate unambiguous tasks, canonical prompts and scores. No model response is executed."""
from pathlib import Path
import argparse,itertools,json,random,re,sys
from collections import defaultdict

ROOT=Path(__file__).resolve().parent
XYZ='XYZ'
ABC='abcdehiklmnoprst'
TRIPLES=[''.join(t) for t in itertools.product('0123',repeat=3)]
PERMS=[''.join(t) for t in itertools.permutations('0123')]
FORMATS=('vmv','english','json','python')
MODELS={'a':'gpt-6.3-astra','s':'gpt-6.2-sol'}

def decide(r,q):
    a,b,t,p,f,u=r
    x,y=(int(q[XYZ.index(k)]) for k in (t,f))
    return p[x] if q[XYZ.index(a)]==q[XYZ.index(b)] else u[y]

def mask(cases,condition):
    return sum(1<<i for i,q in enumerate(cases) if condition(q))

def unique(rows,target):
    # Factor the possible pairs of branch expressions by their condition.
    matches=[]
    for t,p in itertools.product(XYZ,PERMS):
        vals=''.join(p[int(q[XYZ.index(t)])] for q in TRIPLES)
        wrong=sum(1<<i for i,q in enumerate(TRIPLES) if target[i]!=vals[i])
        matches.append(wrong)
    seen=sum(1<<TRIPLES.index(q) for q in rows)
    for a,b in itertools.combinations(range(3),2):
        cond=mask(TRIPLES,lambda q:q[a]==q[b])
        valid=[[w&m for w in matches if not (w&m&seen)] for m in (cond,~cond)]
        if all(valid) and any(any(ws) for ws in valid):
            return False
    return True

def generate(n=12):
    rng=random.Random(2727)
    data=[]
    while len(data)<n:
        a,b=rng.choice(list(itertools.combinations(XYZ,2)))
        p,u=rng.sample(PERMS,2)
        if '0123' in (p,u):
            continue
        t=rng.choice([a, next(v for v in XYZ if v not in (a,b))])
        f=rng.choice(XYZ)
        r=(a,b,t,p,f,u)
        target=''.join(decide(r,q) for q in TRIPLES)
        if any(target==z['table'] for z in data):
            continue
        eq,ne=[],[]
        for q in TRIPLES:
            (eq if q[XYZ.index(a)]==q[XYZ.index(b)] else ne).append(q)
        def cover(pool,v):
            return [rng.choice([q for q in pool if q[XYZ.index(v)]==d]) for d in '0123']
        yes,no=cover(eq,t),cover(ne,f)
        rest=rng.sample([q for q in ne if q not in no],4)
        demo=yes+no+rest
        rng.shuffle(demo)
        if not unique(demo,target):
            continue
        test=rng.sample([q for q in eq if q not in demo],4)+rng.sample([q for q in ne if q not in demo],4)
        rng.shuffle(test)
        data.append(dict(rule=r,table=target,examples=' '.join(q+decide(r,q) for q in demo),
                         queries=' '.join(test),gold=''.join(decide(r,q) for q in test)))
    return data

def word(p):
    return ''.join(ABC[4*int(a)+int(b)] for a,b in (p[:2],p[2:]))

def spell(fmt,r):
    a,b,t,p,f,u=r
    return {'vmv':a+b+t+word(p)+f+word(u)+'C',
            'english':f'If {a} equals {b} use {t} via {p} else {f} via {u}',
            'json':json.dumps(r,separators=(',',':')),
            'python':f'"{p}"[{t}] if {a}=={b} else "{u}"[{f}]'}[fmt]

def parse(fmt,s):
    s=s.strip()
    if fmt=='vmv':
        if len(s)!=9 or s[-1]!='C':
            raise ValueError()
        def decode(w):
            return ''.join(str(x) for c in w for x in divmod(ABC.index(c),4))
        r=[s[0],s[1],s[2],decode(s[3:5]),s[5],decode(s[6:8])]
    if fmt=='english':
        m=re.fullmatch(r'If ([XYZ]) equals ([XYZ]) use ([XYZ]) via (\d{4}) else ([XYZ]) via (\d{4})',s,re.I)
        if not m:
            raise ValueError()
        r=[k.upper() for k in m.groups()]
    if fmt=='python':
        m=re.fullmatch(r"""["'](\d{4})["']\[([XYZ])\]\s*if\s*([XYZ])\s*==\s*([XYZ])\s*else\s*["'](\d{4})["']\[([XYZ])\]""",s)
        if not m:
            raise ValueError()
        p,t,a,b,u,f=m.groups()
        r=[a,b,t,p,f,u]
    if fmt=='json':
        r=json.loads(s)
    if not isinstance(r,list) or len(r)!=6:
        raise ValueError()
    a,b,t,p,f,u=r
    if a==b or any(v not in list(XYZ) for v in (a,b,t,f)) or p not in PERMS or u not in PERMS:
        raise ValueError()
    return r

COMMON='Inputs are digits X,Y,Z from 0 to 3. Each rule compares two distinct inputs for equality. Each branch maps one input through a permutation of 0123 in input order.'
EXAMPLE=('X','Y','Z','2031','X','1320')
def guide(fmt):
    sample=spell(fmt,EXAMPLE)
    label={'english':'terse English','vmv':'VMV','json':'compact JSON','python':'Python'}[fmt]
    extra=''
    if fmt=='vmv':
        extra=' In VMV the first two letters are compared, then each branch is a variable and two lowercase letters encoding its four output digits in pairs. End with C. '+ ' '.join(c+'='+str(i//4)+str(i%4) for i,c in enumerate(ABC))
    return COMMON+' Use this '+label+' form for “if X equals Y use Z via 2031 else X via 1320”.\n'+sample+extra
def teacher(fmt,data):
    return 'No tools or external help. Infer one rule per line from examples XYZr where r is the result. '+guide(fmt)+'\nReturn only the rules, one per line in order, no numbering or fences.\n'+'\n'.join(r['examples'] for r in data)
def learner(fmt,data,lesson):
    return 'No tools or external help. Apply each rule to the corresponding line of XYZ triples. '+guide(fmt)+'\nReturn only one string of eight result digits per line in order, no spaces, numbering or fences.\nRules\n'+lesson+'\nInputs\n'+'\n'.join(r['queries'] for r in data)
def gold(data):
    return '\n'.join(r['gold'] for r in data)
def canonical(fmt,data):
    return '\n'.join(spell(fmt,r['rule']) for r in data)
def make(root=ROOT):
    path=root/'prompts'
    path.mkdir(exist_ok=True,parents=True)
    data=generate()
    for fmt in FORMATS:
        for r in data:
            assert parse(fmt,spell(fmt,r['rule']))==list(r['rule'])
        (path/(fmt+'.txt')).write_text(teacher(fmt,data)+'\n')
    (root/'cases.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':
    make()
