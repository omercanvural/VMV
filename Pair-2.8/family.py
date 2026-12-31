"""Frozen 2.7 tasks. Only the seed, count and exclusion list change."""
import itertools,random

XYZ='XYZ'
ABC='abcdehiklmnoprst'
TRIPLES=[''.join(t) for t in itertools.product('0123',repeat=3)]
PERMS=[''.join(t) for t in itertools.permutations('0123')]
FORMATS=('pair','json')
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

def generate(n=24,seed=2828,excluded=()):
    rng=random.Random(seed)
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
        if target in excluded or any(target==z['table'] for z in data):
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
