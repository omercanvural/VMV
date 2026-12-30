"""One group 500 corpus, several semantically equivalent wire formats."""
from model import np,Path,VOCAB
import corpus,full,random,json
BASE=Path(__file__).resolve().parent
OLD=corpus.shapes
EXPLICIT=['123456']*9
REF=list(corpus.forms.values())
CUES=[''.join(c for c in form if c.isalpha())for form in OLD]
COUNTS=[int(max(r))for r in REF]
B=48
def check_grammar(forms):
    if len(forms)!=9 or forms[-1]!='123456':return False
    bare=set()
    for c,n,form in zip(CUES,COUNTS,forms):
        digits=''.join(k for k in form if k.isdigit())
        if sorted(digits)!=list('123456'[:n]):return False
        if digits==form:
            if n in bare:return False
            bare.add(n)
        elif not c or form.replace(c,'',1)!=digits:return False
    return True
def grammar(forms):
    assert check_grammar(forms)
    g={}
    for form,refs in zip(forms,REF):
        order=[t for t in form if t.isdigit()]
        key=''.join(str(order.index(t)+1) if t.isdigit() else t for t in form)
        g[key]=''.join(str(order.index(t)+1)for t in refs)
    assert len(g)==9
    return g
def expand(seq,g):
    for form,refs in g.items():
        if len(seq)==len(form)and all((x.isdigit() and c in full.number)or x==c for x,c in zip(form,seq)):
            return tuple(seq[form.index(k)]for k in refs)
    raise ValueError('Unknown form in this dialect')
def convert(seq,g):
    seq=full.split(seq)
    for k,form in enumerate(OLD):
        if len(seq)==len(form) and all((a.isdigit()and b in full.number)or a==b for a,b in zip(form,seq)):
            return ''.join(seq[form.index(c)]if c.isdigit()else c for c in g[k])
    raise ValueError('Bad 1.6 message')
def vocabulary(size):return len(VOCAB) if size==21 else full.V
def skeleton(size):
    api=corpus if size==21 else full
    d=api.corpus(97001+size)
    # Separate the search score from the confirmation validation programs.
    sets=dict(train=[x[:-48]for x in d['train']],dev=[x[-48:]for x in d['train']],val=d['valid'],test=d['test'])
    arrays={}
    seen=set()
    for split,group in sets.items():
        arrays[split]=[]
        for k,examples in enumerate(group):
            expanded=np.array([full.tokenize(api.expand(x)if size==21 else api.unpack(x))for x in examples],dtype=np.int32)
            ids=set(map(tuple,expanded))
            assert len(ids)==len(examples) and not ids&seen
            seen.update(ids)
            arrays[split].append(expanded)
    return arrays
def ordered_sets(size,seed,steps,search=False,test=False):
    p=skeleton(size)
    rng=np.random.default_rng(430000+seed*300+size)
    def draw(k,rows):
        st=rng.integers(0,4,(len(rows),6),dtype=np.int32)
        return (k,rows,st,full.tables[rows,st].astype(np.int32))
    data=[]
    for i in range(0,steps,9):
        for k in rng.permutation(9):
            rows=p['train'][k]
            data.append(draw(int(k),rows[rng.integers(len(rows),size=B)]))
    val=[draw(k,rows)for k,rows in enumerate(p['dev' if search else 'val'])]
    # Never expose test labels to the search.
    held=[draw(k,np.tile(a,(16,1)))for k,a in enumerate(p['test'])]if test else []
    return data,val,held
def materialize(batch,forms):
    k,x,s,y=batch
    if forms==EXPLICIT:return x,s,y
    seq=forms[k]
    ix=[REF[k].index(a) if a.isdigit()else 0 for a in seq]
    out=np.ascontiguousarray(x[:,ix])
    if CUES[k] and CUES[k] in seq:out[:,seq.index(CUES[k])]=full.ids[CUES[k]]
    return out,s,y
def corpus_for(batches,forms):
    return [materialize(b,forms)for b in batches]
def compile_t(batches,forms):
    return [(np.concatenate((s,m),axis=1),y)for m,s,y in corpus_for(batches,forms)]
def save(path,data):Path(path).write_text(json.dumps(data,indent=2)+'\n')
def read(path):return json.loads(Path(path).read_text())
