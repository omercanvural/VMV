"""Reconstruct targets, verify all stored replies and independently score archived readers."""
from trials import *
from semantic import SMALL, dataset, render
from talk import parse,SYMS
from report import zread
from chain import learn
from inputs import digest

def check_reply(q,a,table):
    states,bit=parse(q)
    expected=''.join(str(int(table[x]) if bit is None else int(table[x])//(2**bit)%2) for x in states)
    assert a==expected,(q,a,expected)

def verify_line(job):
    root,k=job
    folder=root/str(k)
    young=Frozen(k,'speaker');young.verify()
    post=speaker_policy(k,'speaker')
    table=young.direct(np.repeat(np.asarray(post.lex)[OPS,None],6,1),np.tile([0,1,2,3,0,0],(256,1)))[:,:4]
    assert np.array_equal(table,full.tables[OPS])
    answers=dict(zip(OPS,table))
    data=list(dataset(k))
    small_pass=0
    for tag in SMALL:
        old=Frozen(k,tag,'small');old.verify()
        p=Policy.restore(read(BASE/'small'/str(k)/(tag+'.json')))
        rows=records(folder/f'small-{tag}.csv')
        assert len(rows)==len(data)==235
        for r,(w,focus,cs)in zip(rows,data):
            assert r['word']==focus and render(p,w,focus,cs[0])==(r['example'],r['start'],r['output'])
            for q in r['q'].split():check_reply(*q.split('.'),answers[w])
            assert 2<=len(r['path'])<=4 and len(r['q'].split())==int(r['rounds'])<=1
            for test,c in zip(json.loads(r['tests']),cs[1:],strict=True):
                assert test[:3]==list(render(p,w,focus,c)) and test[2]==test[3]
        # Independent execution uses the generator's actual focus positions, not the sensitivity heuristic.
        inp=np.tile([0,1,2,3,1,0],(len(rows),1))
        seq=[];mask=[];want=[];obs=[]
        for row,(w,word,cs)in zip(rows,data):
            for c,t in zip(cs[1:],json.loads(row['tests'])):
                seq.append(frame(t[0],word,SYMS[row['path'][-1]]))
                mask.append(c[0]==w);want.append(full.tables[c[0]]);obs.append(c[1])
        observed=np.asarray(obs);mask=np.asarray(mask)
        starts=np.stack([observed]+[np.full_like(observed,j)for j in range(4)])
        moving=starts.copy()
        for i in range(4):
            ids=np.array([SYMS[r['path'][i]] if len(r['path'])>i else -1 for r in rows])
            sel=ids!=-1
            inp[sel]=old.direct(np.repeat(ids[sel,None],6,1),inp[sel])
            prefix=np.repeat([len(r['path'])>i+1 for r in rows],4)
            if prefix.any():
                op=np.repeat(np.repeat(ids,4)[prefix,None],6,1)
                for z in moving:z[prefix]=old.direct(op,z[prefix])
        assert np.array_equal(inp[:,:4],np.vstack([answers[w]for w,_,_ in data]))
        target=np.array(want)
        for start,moved in zip(starts,moving):
            got=old.direct(np.array(seq),np.where(mask,moved,start))
            assert np.array_equal(got,np.take_along_axis(target,start[:,:,None],2)[:,:,0])
        for j in [0,45,234]:
            w,word,cs=data[j]
            path,turns,_,_=learn(old.direct,Speaker(young.direct,post.lex[w]).reply,word,render(p,w,word,cs[0]))
            assert spell(path)==rows[j]['path'] and ' '.join(q+'.'+a for q,a in turns)==rows[j]['q']
        small_pass+=len(rows);old.verify()
    fresh_pass=cold_pass=0
    for tag in FAMILIES:
        old=Frozen(k,tag);old.verify();p=speaker_policy(k,tag)
        base=zread(folder/f'{tag}.json.gz')
        original=records(folder/f'{tag}.csv')
        for label,confirm in [('wide',False),('fresh',True)]:
            logs=zread(folder/f'{tag}-{label}.json.gz')
            wires=[];states=[];want=[];bound=[]
            for j,((w,word,cs),r)in enumerate(zip(examples(k,confirm),logs,strict=True)):
                goal=int(p.lex[w])
                assert r['context']==[word,alias(p,w,word,cs[0][0]),digits(cs[0][1]),digits(cs[0][2])]
                assert len(r['q'])<=1
                for q,a,n in r['q']+r['now_q']:check_reply(q,a,answers[w])
                if not confirm:
                    assert base[j]['context']==r['context']
                    for name in ['pair','single','bit','random','cold']:
                        for q,a,n in base[j][name][1]:check_reply(q,a,answers[w])
                    assert base[j]['cold'][2]==1 and len(base[j]['cold'][1])==2
                if j%59==0:
                    response=Speaker(young.direct,post.lex[w]).reply
                    assert clarify(old.direct,response).binding==goal
                    h=clarify(old.direct,response,'wide',r['context'])
                    assert [list(t)for t in h.rounds]==r['q']
                    assert (ABC[h.binding]if h.binding else None)==r['bind']
                b=SYMS.get(r['bind'],4) if confirm else goal
                bound.append(r['bind']==ABC[goal] if confirm else True)
                for seq,s,y,_ in cs[1:]:
                    wires.append(frame(alias(p,w,word,seq),word,b))
                    states.append(s);want.append(y)
            got=old.direct(np.stack(wires),np.stack(states))
            hits=(got==want).all(1).reshape(-1,4).all(1)&np.array(bound)
            if confirm:
                assert hits.tolist()==[bool(r['transfer'])for r in logs]
                fresh_pass+=int(hits.sum())
            else:
                assert hits.tolist()==[bool(int(r['cold_transfer']))for r in original]
                cold_pass+=int(hits.sum())
        old.verify()
    young.verify()
    return small_pass,cold_pass,fresh_pass

if __name__=='__main__':
    a=opts()
    for panel in ['small','frozen']:
        for path,(_,expected)in read(BASE/panel/'manifest.json').items():assert digest(BASE/path)==expected,path
    with ProcessPoolExecutor(a.workers)as pool:
        passed=np.sum(list(pool.map(verify_line,[(a.root,k)for k in LINES])),axis=0)
    s=read(a.root/'summary.json')
    assert passed.tolist()==[s[t]['transfer']for t in ['small','cold','confirmation']]
    print('Verified model hashes, direct replies and transfer totals (small, cold, fresh)',passed)
