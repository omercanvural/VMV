"""Post-study checks. All reference tests are separate from the evaluator."""
from experiment import *
import math,tempfile
def algebra():
    for m in range(16):
        assert DIAG[m]==sum(1<<(4*i+i)for i in range(4)if m>>i&1)
    checked=0
    for rel in range(65536):
        rows=tuple((rel>>(4*i))&15 for i in range(4))
        expected=0
        for v in rows:expected|=v
        assert union(rel)==expected
        image=lift(rows)
        # Compare one row of every possible matrix composition with an ordinary relational join.
        for m in range(16):
            want=0
            for i in range(4):
                if m&(1<<i):want|=rows[i]
            assert image[m]==want
            checked+=1
        for source in [0x8421,0x1248,0xffff,0x0000,0x7531,rel]:
            target=sum(image[(source>>(4*i))&15]<<(4*i)for i in range(4))
            assert apply(image,source)==target
    return dict(support_images=checked,unions=65536,diagonals=16,packed_checks=65536*6)
def uncertain(depth):
    # Every saved value has two or three possibilities. Each step introduces a fresh observation.
    rng=random.Random(260572)
    xs=''.join(rng.choices('dhik',k=depth))
    top=xs[1:]+'b'
    return REVERSE,xs[0],''.join('b'+s for s in top)+'cl'*depth,top+xs[::-1],xs.count('k')
def extra(root):
    result=algebra()
    code,init,frames,target,threes=uncertain(500000)
    result.update(two_way=500000-threes,three_way=threes,
        log10_combinations=(500000-threes)*math.log10(2)+threes*math.log10(3),
        input_sha256=sha(code+'0'+init+frames),output_sha256=sha(target),exact={})
    for seed in READERS:
        k=Kernel(seed,root);meta={}
        answer=k.compile(code).run(domain(init),frames,meta)
        assert answer==target and meta['depth']==500000
        result['exact'][str(seed)]=len(answer)
    return result
def check_traces(root):
    with (root/'mixed.csv').open()as f:trials=list(csv.DictReader(f))
    assert len(trials)==1920
    for r in trials:
        assert len(r['frames'])==2*int(r['length'])
        ref=ref_table(r['expr'])
        expected,peak=literal(ref,r['initial'],r['frames'])
        assert r['expected']==expected and peak==int(r['peak_concrete'])
        for seed in READERS:
            assert r[str(seed)]==expected and r['local_'+str(seed)]=='1'
    with (root/'stress.csv').open()as f:rows=list(csv.DictReader(f))
    assert len(rows)==72
    assert all(r['correct']=='1' and r['first_error']=='-1' and r['output_sha256']==r['expected_sha256']for r in rows)
    print('Validated all mixed traces and recorded stress digests',flush=True)
def quick(root):
    kernels={s:Kernel(s,root)for s in READERS}
    with tempfile.TemporaryDirectory()as tmp:
        d=Path(tmp)
        for seed in READERS:(d/f"{seed}.json").write_bytes((root/f"{seed}.json").read_bytes())
        exhaustive(d,kernels);errors(d,kernels)
        for name in ['local.json','controls.json']:assert json.loads((d/name).read_text())==json.loads((root/name).read_text())
        for seed,k in kernels.items():
            for data in [reversal(500),correlated(500),fixed_input(500),uncertain(500)[:4]]:
                code,init,frames,expected=data
                assert k.run(code+'0'+init+frames)==expected
            for ex in json.loads((root/'short.json').read_text())['examples']:
                assert k.run(ex['wire'])==ex['truth']
    print('Local functions, rejections, injected fault, and sampled replays passed',flush=True)
def deep(root):
    check_traces(root)
    kernels={s:Kernel(s,root)for s in READERS}
    with tempfile.TemporaryDirectory()as tmp:
        d=Path(tmp)
        for seed in READERS:(d/f"{seed}.json").write_bytes((root/f"{seed}.json").read_bytes())
        small(d,kernels);mixed(d,kernels);stress(d,kernels);depth_test(d,kernels)
        for name in ['short.json','mixed.json','mixed.csv']:assert (d/name).read_bytes()==(root/name).read_bytes()
        for name in ['stress.csv','depth.csv']:
            def clean(p):
                with p.open()as f:return [{k:v for k,v in row.items()if not k.startswith('cpu_')}for row in csv.DictReader(f)]
            assert clean(d/name)==clean(root/name)
    assert extra(root)==json.loads((root/'additional.json').read_text())
    print('All checked outputs reproduced',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',nargs='?',type=Path,default=RUNS)
    p.add_argument('--extra',action='store_true');p.add_argument('--deep',action='store_true')
    a=p.parse_args();quick(a.root)
    if a.extra:dump(a.root/'additional.json',extra(a.root))
    if a.deep:deep(a.root)
