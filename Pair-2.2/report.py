"""Compute wire traffic from the saved traces. Count user-visible messages individually."""
from trials import *
from small_source import SMALL
import subprocess,gzip,collections
def zread(path):return json.loads(gzip.decompress(path.read_bytes()))
def visit(root):
    for k in LINES:
        for tag in FAMILIES:
            d=root/str(k)
            yield k,tag,records(d/f'{tag}.csv'),zread(d/f'{tag}.json.gz'),zread(d/f'{tag}-wide.json.gz'),zread(d/f'{tag}-fresh.json.gz')
def costs(root):
    worker=subprocess.Popen(['node',str(BASE/'tokens.mjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def measure(v):
        worker.stdin.write(json.dumps(v)+'\n');worker.stdin.flush()
        return json.loads(worker.stdout.readline())
    # Enumerate every allowed payload, including all possible replies.
    from itertools import product
    turns=[digits(p)for n in range(1,4)for p in product(range(4),repeat=n)]
    turns.extend(str(j)+'4'for j in range(4))
    turns.extend(str(j)+str(i)+'4'for j in range(4)for i in range(4)if i!=j)
    turns.extend(str(j)+str(i)+'5'for j in range(4)for i in range(2))
    turns.extend(str(j)+'6'for j in range(4))
    assert set(measure([[x]for x in turns]))=={1}
    groups=[]
    for k in LINES:
        d=root/str(k)
        for t in FAMILIES:
            rows=records(d/f'{t}.csv')
            examples=[[a['example'],a['start'],a['result']]for a in rows]
            fresh=[a['context'][1:]for a in zread(d/f'{t}-fresh.json.gz')]
            vals=measure([sum(examples,[]),sum(fresh,[]),[r['word']for r in rows]])
            assert vals[2]==256
            groups.append(dict(line=k,panel=t,n=256,context=vals[0],fresh=vals[1],focus=vals[2],small=0))
        for t in SMALL:
            rows=records(d/f'small-{t}.csv')
            v=measure([sum([[a['example'],a['start'],a['output']]for a in rows],[]),[a['word']for a in rows]])
            assert v[1]==235
            groups.append(dict(line=k,panel=t,n=235,context=0,fresh=0,focus=v[1],small=v[0]))
    worker.stdin.close();assert worker.wait()==0
    csvfile(root/'tokens.csv',groups)
def describe(r,key):
    vals=[float(t[key])for t in r]
    return [round(float(t),5)for t in (np.mean(vals),np.median(vals),np.percentile(vals,90,method='inverted_cdf'),max(vals))]
def tally(rows):
    return {int(n):int(t)for n,t in sorted(collections.Counter(rows).items())}
def total(r,key):return sum(int(t[key])for t in r)
def summarize(root):
    old=[];wide=[];novel=[];small=[];per=[]
    for k,t,main,plain,w,f in visit(root):
        assert len(w)==len(f)==len(plain)==len(main)==256
        old.extend(main);wide.extend(w);novel.extend(f)
        for a,r in zip(main,plain):
            assert a['word']==r['context'][0]
            for method in ['pair','random','single','bit','cold']:
                assert len(r[method][1])==int(a[method+'_rounds'])
        per.append(dict(line=k,reader=t,family=FAMILIES[t],n=256,context=total(main,'context_match'),
            after_pair=total(main,'pair_transfer'),cold=total(main,'cold_transfer'),one_fresh=sum(v['transfer']and len(v['q'])<=1 for v in f),
            one_strict=total(f,'strict'),now=total(f,'now_ok')))
    for k in LINES:
        for tag in SMALL:small.extend(records(root/str(k)/f'small-{tag}.csv'))
    csvfile(root/'by-reader.csv',per)
    obs=records(root/'tokens.csv')
    d={'main':dict(n=len(old),evidence=total(obs,'context')/len(old),fresh_evidence=total(obs,'fresh')/len(novel),
              by_context=tally(int(t['example_states'])for t in old),guess=total(old,'guess_match'),
              context=total(old,'context_match'),native=total(old,'familiar_transfer'),native_strict=total(old,'familiar_allstates'))}
    for method in ['cold','pair','single','bit','random']:
        m=method+'_rounds'
        r=dict(n=len(old),count=tally(int(t[m])for t in old),stats=describe(old,m),match=total(old,method+'_match'),
               success_by_round=[sum(int(v[method+'_match'])and int(v[m])<=lim for v in old)for lim in range(9)])
        if method in ('cold','pair'):
            r.update(transfer=total(old,method+'_transfer'),strict=total(old,method+'_allstates'),cost_us=describe(old,method+'_us'),tested=describe(old,method+'_tested'))
        d[method]=r
    for tag,r in [('wide',wide),('confirmation',novel)]:
        d[tag]=dict(n=len(r),count=tally(len(t['q'])for t in r),mean=sum(len(t['q'])for t in r)/len(r),correct=total(r,'correct'),
            abstain=sum(int(t['remaining']!=1)for t in r),wrong=sum(t['remaining']==1 and not t['correct']for t in r),
            transfer=total(r,'transfer'),strict=total(r,'strict'),now_count=tally(len(t['now_q'])for t in r),
            now=total(r,'now_ok'),now_ambiguous=sum(t['now_ok'] and t['now_left']>1 for t in r),
            now_noask=sum(t['now_ok'] and len(t['now_q'])==0 for t in r),tested=describe(r,'tested'),cost_us=describe(r,'micros'))
    d['small']=dict(n=len(small),steps=tally(int(t['steps'])for t in small),count=tally(int(t['rounds'])for t in small),
        mean=total(small,'rounds')/len(small),evidence=total(obs,'small')/len(small),
        ms=describe(small,'ms'),search=describe(small,'probes'),correct=total(small,'correct'),transfer=total(small,'transfer'),strict=total(small,'strict'))
    drift=records(root/'drift.csv')
    d['drift']={k:total(drift,k)for k in list(drift[0])[1:]}
    d['outside']={k:total(records(root/'out_of_family.csv'),k)for k in ('accepted','correct','cases')}
    cold_small=[r for k in LINES for r in records(root/str(k)/'small-cold.csv')]
    assert len(cold_small)==len(small)==18800 and all(int(a['rounds'])==2 and a['path']==b['path']for a,b in zip(cold_small,small))
    d['small']['cold_same_sequence']=len(cold_small)
    d['small']['ambiguity']={}
    for n in range(1,5):
        sizes=[int(a['compatible'])for a in cold_small if int(a['seen'])==n]
        d['small']['ambiguity'][n]=[len(sizes),min(sizes),max(sizes)]
    work=records(root/'efficiency.csv')
    assert len(work)==len(small) and all(int(r['pruned'])==int(c['probes'])for r,c in zip(work,cold_small))
    d['search']={key:describe(work,key)for key in ['probes','pruned','us','pruned_us']}
    save(root/'summary.json',d)
    print(json.dumps(d))
if __name__=='__main__':
    a=opts();costs(a.root);summarize(a.root)
