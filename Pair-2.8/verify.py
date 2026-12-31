"""Offline reproducibility checks. No model calls. Use --deep for exhaustive identifiability."""
from itertools import combinations,product
from controls import mismatch
from contest import reconstruct
from score import *
from build import render

def brute_force(cases):
    # Independent implementation. Use integer coordinate indices throughout.
    contexts=list(product(range(4),repeat=3))
    examples=[[(int(s[:3],4),int(s[3])) for s in row['examples'].split()] for row in cases]
    supports=[set() for _ in cases]
    total=0
    for i,j in combinations(range(3),2):
        for t,f in product(range(3),repeat=2):
            for a,b in product(itertools.permutations(range(4)),repeat=2):
                table=bytes(a[q[t]] if q[i]==q[j] else b[q[f]] for q in contexts)
                for index,rows in enumerate(examples):
                    if all(table[addr]==expected for addr,expected in rows):
                        supports[index].add(table)
                total+=1
    assert total==15552
    for row,compatible in zip(cases,supports):
        assert compatible=={bytes(map(int,row['table']))}
    print('All 24 tasks have exactly one behavior among 15,552 formulas each.')

def verify(deep=False):
    design=select()
    assert design==json.loads((D/'selection.json').read_text())
    batches,samples=reconstruct()
    assert len(batches)==6 and len(samples)==4
    for i,(_,sample,_) in enumerate(samples):
        targets=material()[4*(i%2):4*(i%2)+4]
        assert [parse('pair',s) for s in sample.splitlines()[1:]]==targets
    print('Both negotiation directions and the choice of spelling reproduced.')
    groups=tasks()
    assert json.loads(json.dumps(groups))==json.loads(read(HOME/'cases.json'))
    cases=[row for m in SIZES for row in groups[m]]
    excluded={row['table'] for row in generate(12,2727)}|{content(u) for u in material()+[FROZEN]}
    assert len({row['table'] for row in cases})==24
    for row in cases:
        assert row['table'] not in excluded
        demo=[e[:3] for e in row['examples'].split()]
        held=row['queries'].split()
        assert len(set(demo))==12 and len(set(held))==8 and set(demo).isdisjoint(held)
        assert ''.join(row['table'][int(q,4)] for q in held)==row['gold']
        assert all(row['table'][int(q[:3],4)]==q[3] for q in row['examples'].split())
    if deep:
        brute_force(cases)
    for bad in ['XXZ2031X1320','XYA2031X1320','XYZ2031X1111','XYZ2031X132','XYZ2031X1320C']:
        try:
            parse('pair',bad)
        except ValueError:
            continue
        raise AssertionError('An invalid spelling was accepted')
    report=score()
    assert mismatch(report)==json.loads(read(HOME/'controls.json'))['teacher_errors']
    assert len(report['sessions'])==12
    for s in report['sessions']:
        assert len(s['rows'])==s['size']
        for v,spec in zip(s['rows'],groups[s['size']]):
            if not v['teacher_valid']:
                continue
            a,b,t,p,f,u=parse(s['format'],v['sent'])
            ia,ib,it,jf=[XYZ.index(k) for k in (a,b,t,f)]
            table=[p[q[it]] if q[ia]==q[ib] else u[q[jf]] for q in product(range(4),repeat=3)]
            assert (''.join(table)==spec['table'])==v['teacher_ok']
            assert ''.join(table[int(q,4)] for q in spec['queries'].split())==v['implied']
    assert render()==(HOME/'Pair-2.8.html').read_text()
    print('Reconstructed prompts and scored 96 transfers across 24 unique rules. Viewer matches the records.')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('--deep',action='store_true')
    verify(**vars(parser.parse_args()))
