"""Measure exact output support at all prefixes. All trials use final weights."""
from vmv26 import *
from oracle import literal,ref_table,random_expression,random_frames
from itertools import product,permutations
import random,time,hashlib,csv,platform,sys,gc
READERS=(2601,2602,2603)
REVERSE='YYttZYC'
CANCEL='YYaaXXZXaaXhhCC'
CORRELATED='YYaaXXZXXttCC'
SIZES=(1,6,7,31,257,4096,65536,1000000)
DEPTHS=(0,1,6,7,64,1024,65536,500000)
def table(oracle):return bytes(oracle[x,y,z]for x,y,z in TRIPLES)
def savecsv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def dump(path,data):path.write_text(json.dumps(data,indent=2)+'\n')
def sha(x):return hashlib.sha256(x.encode('ascii')).hexdigest()
def records():
    # All legal save/return patterns up to three frames, all domains including initial.
    patterns=['a','aa','bc','aaa','abc','bac','bca']
    for pattern in patterns:
        for combo in product(ROOTS[1:],repeat=len(pattern)+1):
            yield combo[0],''.join(op+s for op,s in zip(pattern,combo[1:]))
def small(root,kernels):
    source=ref_table(CANCEL)
    progs={s:k.compile(CANCEL)for s,k in kernels.items()}
    # Avoid recomputing the same circuit: check every checkpoint, then coalesce identical tables.
    distinct={v.table:v for v in progs.values()}
    result={a:dict(n=0,exact=0,prefixes=0,missing=0,extra=0,lossy=0)for a in distinct}
    examples=[]
    for init,frames in records():
        y,_=literal(source,init,frames)
        for key,p in distinct.items():
            v=p.run(domain(init),frames);bad=p.forget(domain(init),frames)
            d=result[key];d['n']+=1;d['exact']+=v==y;d['prefixes']+=len(v);d['lossy']+=bad==y
            if v!=y:
                d['missing']+=sum(bool(domain(a)&~domain(b))for a,b in zip(y,v))
                d['extra']+=sum(bool(domain(b)&~domain(a))for a,b in zip(y,v))
            if bad!=y and len(examples)<8:examples.append(dict(wire=CANCEL+'0'+init+frames,truth=y,actual=v,marginal=bad))
    dump(root/'short.json',dict(patterns=7,distinct=len(distinct),by_reader={s:result[p.table]for s,p in progs.items()},examples=examples))
    print('Short',list(result.values()),flush=True)
def mixed(root,kernels):
    rng=random.Random(261901);trials=[]
    comparison={seed:Kernel(seed,root,True)for seed in kernels}
    for j in range(320):
        ncond=[1,2,4,8,16][j%5]
        code=random_expression(rng,ncond)
        truth=ref_table(code)
        compiled={s:k.compile(code)for s,k in kernels.items()}
        flat={s:k.compile(code)for s,k in comparison.items()}
        for n in [1,6,7,31,64,257]:
            init=rng.choice(ROOTS[1:]);frames=random_frames(rng,n)
            out,peak=literal(truth,init,frames)
            record=dict(program=j,expr=code,conditions=ncond,length=n,initial=init,frames=frames,
                        expected=out,peak_concrete=peak)
            for s,p in compiled.items():
                pred=p.run(domain(init),frames);control=flat[s].run(domain(init),frames)
                record[str(s)]=pred
                record[f'local_{s}']=int(p.table==table(truth));record[f'flat_{s}']=int(control==out)
                record[f'marginal_{s}']=int(p.forget(domain(init),frames)==out)
            trials.append(record)
    savecsv(root/'mixed.csv',trials)
    counts={}
    for s in kernels:
        counts[s]=dict(n=len(trials),exact=sum(a[str(s)]==a['expected']for a in trials),
             flat=sum(a[f'flat_{s}']for a in trials),marginal=sum(a[f'marginal_{s}']for a in trials),
             prefixes=sum(a['length'] for a in trials),local_programs=sum(a[f'local_{s}']for a in trials[::6]))
    dump(root/'mixed.json',counts);print('Mixed',counts,flush=True)
def fixed_input(n):
    rng=random.Random(261010+n)
    labels=rng.choices('bce',k=n)
    # A delay of one: when digit 3 arrives, retain the previous digit.
    for i in range(0,n,5):labels[i]='l'
    x='b';expected=[]
    for c in labels:
        if c!='l':x=c
        expected.append(x)
    return REVERSE,'b',''.join('a'+c for c in labels),''.join(expected)
def reversal(depth):
    if not depth:return REVERSE,'b','ac','c'
    rng=random.Random(262000+depth)
    data=''.join(rng.choices('bce',k=depth))
    # Push each prior trit and flush the last one with a zero. 3 marks a return.
    pushed=data[1:]+'b'
    return REVERSE,data[0],''.join('b'+c for c in pushed)+'cl'*depth,pushed+data[::-1]
def correlated(depth):
    if not depth:return CORRELATED,'d','ab','d'
    return CORRELATED,'d','bb'*depth+'cc'*depth,'d'*(depth*2)
def stress(root,kernels):
    rows=[]
    for task,sizes,fn in [('flat',SIZES,fixed_input),('reverse',DEPTHS,reversal),('correlated',DEPTHS,correlated)]:
        for size in sizes:
            code,init,frames,truth=fn(size)
            for seed,k in kernels.items():
                p=k.compile(code);meta={}
                begin=time.process_time_ns()
                pred=p.run(domain(init),frames,meta)
                elapsed=time.process_time_ns()-begin
                diff=next((j for j,(a,b) in enumerate(zip(pred,truth))if a!=b),-1)
                assert len(pred)==len(truth)
                rows.append(dict(task=task,size=size,seed=seed,**meta,correct=int(pred==truth),first_error=diff,
                    cpu_ms=round(elapsed/1e6,4),wire_sha256=sha(code+'0'+init+frames),output_sha256=sha(pred),expected_sha256=sha(truth)))
    savecsv(root/'stress.csv',rows)
    print('Stress',sum(r['correct']for r in rows),len(rows),flush=True)
def depth_test(root,kernels):
    rows=[];rng=random.Random(264321)
    perms=list(permutations(range(4)))
    chain=bytearray();target=[0,1,2,3]
    for i in range(1000000):
        a=rng.choice(perms)
        chain.extend((ROOTS[4*a[0]+a[1]]+ROOTS[4*a[2]+a[3]]).encode())
        target=[a[x]for x in target]
    unary='X'+chain.decode()
    deep='XYZ'*100000+'Y'+'Cip'*100000
    # ip means add one modulo four. With X==Y the outermost conditional always selects Z.
    for name,code,ref in [('permutations',unary,bytes(target[x]for x,y,z in TRIPLES)),
                         ('nested',deep,bytes((z+1)%4 if x==y else y for x,y,z in TRIPLES))]:
        for seed,k in kernels.items():
            begin=time.process_time()
            p=k.compile(code)
            rows.append(dict(test=name,seed=seed,chars=len(code),ops=p.steps,peak_tables=p.peak,
                 correct_cells=sum(a==b for a,b in zip(p.table,ref)),cpu_s=round(time.process_time()-begin,5),
                 expr_sha256=sha(code),output=p.table.hex(),reference=ref.hex()))
    savecsv(root/'depth.csv',rows);print('Depth',[r['correct_cells']for r in rows],flush=True)
def errors(root,kernels):
    malformed=['','0bab','Y0','Y0b','Y0bb','Y0acb','Y0baa','Y0da','Y0tdb','Y0tab0','X0tcb','X0tbb','C0tab',
               'XX0tab','aa0tab','Xq0tab','Xh0tab','Y0tbbca','1X0tab','XL0tab','Y0tccbbaa','Y0Aab','XYZC0tab']
    for k in kernels.values():
        for bad in malformed:
            try:k.run(bad)
            except ValueError:continue
            raise AssertionError('Invalid message accepted '+bad)
    rows=[]
    for seed,k in kernels.items():
        bad=Kernel(seed,root)
        # Corrupt a single learned word cell in the identity transform. Prior state persists.
        identity=ROOTS[1]+ROOTS[11]
        bad.words[identity]=bytes([1])+bad.words[identity][1:]
        expr='X'+identity
        trace=k.compile(expr).run(1,'ab'*4096)
        altered=bad.compile(expr).run(1,'ab'*4096)
        assert trace=='b'*4096
        rows.append(dict(seed=seed,changed_cells=1,word=identity,frames=4096,wrong=sum(a!=b for a,b in zip(trace,altered))))
    dump(root/'controls.json',dict(malformed=malformed,faults=rows))
def exhaustive(root,kernels):
    rows=[]
    for seed,k in kernels.items():
        words=sum(list(k.words[a+b][:4])==[i//4,i%4,j//4,j%4]for i,a in enumerate(ROOTS)for j,b in enumerate(ROOTS))
        cond=sum(k.branch[p]==(u if l==r else v)for p,(l,r,u,v)in enumerate(product(range(4),repeat=4)))
        rows.append(dict(seed=seed,word_functions=words,conditional_cases=cond))
        assert words==256 and cond==256
    dump(root/'local.json',rows)
def run(root):
    kernels={seed:Kernel(seed,root)for seed in READERS}
    dump(root/'machine.json',dict(python=sys.version.split()[0],arch=platform.machine(),platform=platform.system()))
    exhaustive(root,kernels);errors(root,kernels);small(root,kernels);mixed(root,kernels)
    stress(root,kernels);depth_test(root,kernels)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path,nargs='?',default=RUNS)
    run(**vars(p.parse_args()))
