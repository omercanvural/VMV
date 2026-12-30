"""Direct frozen evaluation, explicit extension runtime, and unseen pattern stress test."""
from trial import *
from protocol import sheet,serialized,patch,delta
import hashlib
def raw(texts):
    x=np.zeros((len(texts),6),dtype=np.int32)
    for j,t in enumerate(texts):
        ids=full.tokenize(full.split(t))
        x[j,:len(ids)]=ids
    return x
def atom_read(net,p):
    return net['action'][p.lex[list(CORE)]].argmax(2).tolist()
def run_eval(job):
    root,k=job;d=root/str(k)
    groups,s,y,truth=tasks(26100000+k)
    novel=[np.array(t,dtype='i')for t in read(d/'novel.json')]
    extra=np.vstack(novel)
    start,target=context(np.tile(extra,(16,1)),np.random.default_rng(26300000+k))
    test=dict(base=(groups,s,y,truth),extra=(novel,start,target,full.tables[extra]))
    packages={n:read(d/f'{n}-wire.json')for n in ('V2','free','guard','extended')}
    hist=[('VMV2','V2',datafile(k,'V2.npz'),founder(k))]
    for lab in ['B6','v17','v18']+[f'G{i}'for i in range(6)]:
        hist.append(('VMV1.9'if lab.startswith('G')else lab,lab,datafile(k,lab+'.npz'),policy(datafile(k,lab+'.json'))))
    for b in BRANCHES:
        hist.extend((b,f'{b}{i}',d/b/f'{i}.npz',policy(d/b/f'{i}.json'))for i in range(6))
    records=[];portable=[];checks={}
    for panel,label,path,p in hist:
        old=hashlib.sha256(path.read_bytes()).hexdigest()
        net=load(path)
        for w in net.values():w.setflags(write=False)
        for name in ['own','V2','guard','free','extended']:
            if panel in BRANCHES and name in BRANCHES and name!=panel:continue
            g,st,t,ref=test['extra' if name=='extended' else 'base']
            x=raw(serialized(p,g) if name=='own'else packages[name]['messages'])
            tab=table(net,x)
            assert np.array_equal(observe(net,x,st[:len(x)])[0].argmax(2),tab[np.arange(len(x))[:,None],np.arange(6)[None,:],st[:len(x)]])
            hit,perfect=evaluate(tab,st,t,ref)
            records.append(dict(line=k,panel=panel,reader=label,sent=name,correct=hit,cases=len(t),complete=perfect,total=len(g)*len(g[0])))
        if panel in ('free','guard','VMV2','VMV1.9','B6','v17','v18'):
            for name in (['free','guard','extended']if panel not in BRANCHES else [panel,'extended']):
                g,st,t,ref=test['extra'if name=='extended'else'base']
                pack=packages[name]
                local=atom_read(net,p)
                try:c=Core(local).install(pack['header'])
                except ValueError:
                    for mode in ('sheet','inline'):
                        portable.append(dict(line=k,panel=panel,reader=label,sent=name,method=mode,correct=0,cases=len(t),complete=0))
                    continue
                for mode in ['sheet','inline']:
                    a=np.array([c.unpack(m)for m in pack['messages']] if mode=='sheet'else[c.unpack_inline(m)for m in pack['inline']])
                    hit,allgood=evaluate(np.asarray(c.ops)[a],st,t,ref)
                    portable.append(dict(line=k,panel=panel,reader=label,sent=name,method=mode,correct=hit,cases=len(t),complete=allgood))
        assert old==hashlib.sha256(path.read_bytes()).hexdigest()
        checks[label]=old
    # Fixed three-operation learners take the same sheets. The actual artifacts are the sole lexical input.
    for i in range(8):
        net=load(d/f'core{i}.npz')
        atoms=net['action'][4:7].argmax(2).tolist()
        for name in ['free','guard','extended']:
            g,st,t,ref=test['extra'if name=='extended'else'base']
            pack=packages[name]
            c=Core(atoms).install(pack['header'])
            assert patch(packages['V2']['header'],pack['delta'])==pack['header']
            for mode in ['sheet','inline','stale']:
                if mode=='stale'and name=='extended':continue
                if mode=='stale':c.install(packages['V2']['header'])
                try:
                    a=np.array([c.unpack(x)for x in pack['messages']]if mode!='inline'else[c.unpack_inline(x)for x in pack['inline']])
                    hit,complete=evaluate(np.array(c.ops)[a],st,t,ref)
                except ValueError:
                    if mode!='stale':raise
                    # Count invalid stale forms as failures for that message only.
                    a=[]
                    for m in pack['messages']:
                        try:a.append(c.unpack(m))
                        except ValueError:a.append([256]*6)
                    hit,complete=evaluate(np.array(c.ops+[(-1,)*4])[a],st,t,ref)
                portable.append(dict(line=k,panel='core',reader=f'core{i}',sent=name,method=mode,correct=hit,cases=len(t),complete=complete))
    logs=[]
    for b in BRANCHES:
        p=founder(k)
        for j in range(1,7):
            tr=read(d/b/f'trace{j}.json');opt=tr['candidates'][tr['choice']]
            q=policy(d/b/f'{j}.json')
            logs.append(dict(line=k,branch=b,generation=j,promoted=tr['training']['curve'][-1][0],
                adopted=int(any(opt['delta'].values())),selected=opt['name'],**opt['delta'],
                words_from_start=changes(p,q)['words'],orders_from_start=changes(p,q)['orders'],endings_from_start=changes(p,q)['endings']))
    save(d/'checks.json',checks)
    return records,portable,logs
def print_summary(r):
    for panel,name,method in dict.fromkeys((x['panel'],x['sent'],x.get('method','raw'))for x in r):
        z=[x for x in r if x['panel']==panel and x['sent']==name and x.get('method','raw')==method]
        s=np.array([x['correct']/x['cases']for x in z])
        print(panel,name,method,len(s),round(s.mean()*100,4),sum(s>=.95),round(min(s)*100,3))
if __name__=='__main__':
    a=arguments()
    with ProcessPoolExecutor(a.workers)as pool:outputs=list(pool.map(run_eval,[(a.root,k)for k in SEEDS]))
    for i,name in enumerate(('native','portable','lineage')):
        rs=[r for z in outputs for r in z[i]]
        write(a.root/(name+'.csv'),rs)
        if i<2:print_summary(rs)
