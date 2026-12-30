"""Independent scorer, including all recorded historical transfers and every legal route."""
from study import *
from packed import transmit,number,unpack,ways
from qwen import samples,score,asktext,user
import itertools
def test_code():
    counts=[]
    for n in range(2,7):
        key=0
        for r in itertools.product(range(n),repeat=6):
            if len(set(r))!=n:continue
            assert number(n,r)==key and tuple(unpack(n,key))==r
            key+=1
        assert key==ways(n,n,6)
        counts.append(key)
    print('Independently enumerated legal routes',counts)
def verify_line(job):
    root,k=job
    p,x,s,y=data(k)
    truth=oracle(k)
    young=Frozen(k,'speaker');young.verify()
    src=Source(young)
    for d in range(4):assert np.array_equal(young.direct(x,np.full_like(x,d)),full.tables[p,d])
    # Alternate substitutions independently of the ones used by the speaker.
    # Use ordinary full forward passes and inputs 1 and 2 with disjoint output codes.
    compact=[]
    for (n,t),expected in truth.items():
        result,turns=transmit(n,lambda q:src.respond(n,t,q))
        assert np.array_equal(result,expected)
        for d in [1,2]:
            xx=np.repeat(OPS[:,None],6,1)
            pick=young.direct(xx,np.full_like(xx,d))[:,0]
            for i in range(n):
                a=OPS[pick==2][:n].tolist()
                a[i]=int(OPS[pick==3][0])
                if t:a.append(t)
                v=np.zeros((1,6),dtype=int);v[0,:len(a)]=a
                bits=young.direct(v,np.full_like(v,d))[0]-2
                assert np.array_equal(bits,(expected==i).astype(int))
        compact.append(dict(line=k,arity=n,ending=ABC[t]if t else '',route=digits(result),
                          turns=' '.join(q+a for q,a in turns),rounds=len(turns)))
    every=np.repeat(OPS[:,None],6,axis=1)
    sp=young.direct(every,np.tile([0,1,2,3,0,0],(len(OPS),1)))[:,:4]
    total=0
    for tag in TAGS:
        old=Frozen(k,tag);old.verify()
        own=old.direct(every,np.tile([0,1,2,3,0,0],(len(OPS),1)))[:,:4]
        rows=rdz(root/str(k)/(tag+'.json.gz'))
        assert len(rows)==len(p)
        ids={int(w):i for i,w in enumerate(OPS)}
        loc={w:i for i,w in enumerate(ABC)}
        native=[];words=set();forms=set()
        for row,xx,program in zip(rows,x,p):
            assert row['text']==spell(xx) and row['output']==row['target']
            cmd=np.zeros(6,dtype='i')
            pieces=full.split(row['native']);assert len(pieces)==6
            cmd[:]=[loc[w]for w in pieces];native.append(cmd)
            form=tuple(row['form']);r=truth[form]
            assert row['route']==digits(r)
            assert row['new']==(form not in forms);forms.add(form)
            for i,(w,z,turns,fresh) in enumerate(row['words']):
                assert w==ABC[xx[i]] and fresh==(w not in words);words.add(w)
                behavior=sp[ids[loc[w]]]
                assert np.array_equal(behavior,own[ids[loc[z]]])
                assert np.array_equal(behavior,full.tables[program[np.flatnonzero(r==i)[0]]])
                assert [q for q,a in turns]==['L','R']
                assert [BASE62.index(a)for q,a in turns]==[int(4*a+b)for a,b in behavior.reshape(2,2)]
            for j,(q,a)in enumerate(row['grammar']):
                assert int(q)==7+j and BASE62.index(a)+1==int(''.join(str((int(v)>>j)%2)for v in r),2)
        native=np.array(native)
        for d in range(4):
            assert np.array_equal(old.direct(native,np.full_like(native,d)),full.tables[p,d])
        total+=len(rows)
    return compact,total
def verify_qwen(dest):
    recs=read(dest/'cases.json')
    assert recs==samples()
    for a,b in zip(recs[::2],recs[1::2]):
        assert a['values']==b['values'] and all(e!=f for e,f in zip(a['target'],b['target']))
    for kind in ['ask','compact','expanded','route','blind']:
        logs=rdz(dest/(kind+'.json.gz'))
        assert len(logs)==(432 if kind=='ask' else 144)
        seen={}
        for item in logs:
            if item.get('reused'):assert seen[item['prompt']]==item['answer']
            else:seen[item['prompt']]=item['answer']
        for row in logs:
            r=recs[row['idx']]
            if kind=='ask':
                j=row['step'];msg=asktext(r,j)
                assert row['gold']==([q for q,a in r['turns']]+['0'])[j]
            else:
                msg=user(r,kind)
                assert row['gold']==''.join(r['values'][int(v)]for v in r['route'])
            assert msg in row['prompt'] and len(row['answer'])==row['output_tokens']
    assert score(dest)==read(dest/'summary.json')
    print('Checked prompts, twin pairs and response scores',dest.name)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('root',type=Path,nargs='?',default=Path('runs'));ap.add_argument('--workers',type=int,default=3)
    ap.add_argument('--models',nargs='*',default=['q4','q8']);a=ap.parse_args()
    for name,h in read(BASE/'manifest.json').items():assert digest(BASE/name)==h
    test_code()
    with ProcessPoolExecutor(a.workers)as pool:
        parts=list(pool.map(verify_line,[(a.root,k)for k in LINES]))
    assert sum(m for _,m in parts)==60480
    out=sum([v for v,m in parts],[])
    assert len(out)==72
    assert sum(r['rounds']for r in out)==128
    if (a.root/'packed.csv').exists():
        assert readcsv(a.root/'packed.csv')==[{k:str(v)for k,v in r.items()}for r in out]
    else:wr(a.root/'packed.csv',out)
    print('Verified all layouts, responses and 60480 native commands at every local input')
    for model in a.models:verify_qwen(a.root/model)
