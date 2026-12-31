"""Independent checks on the frozen tasks and both stages of the handoff."""
import argparse
import itertools
import json
from itertools import combinations, product
from study import HOME, sample, generate, parse, revised, design, subset, teacher, learner, prompt, read, reply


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
    print('All 100 tasks have exactly one behavior among 15,552 formulas each.')


def check_cases(deep):
    data = json.loads((HOME/'cases.json').read_text())
    earlier = set(json.loads((HOME/'excluded.json').read_text()))
    assert {x['table'] for x in generate(12, 2727)} <= earlier
    assert len(earlier) == 45 and data == sample()
    targets = {r['table'] for r in data}
    assert len(targets) == len(data) == 100 and targets.isdisjoint(earlier)
    for r in data:
        examples = r['examples'].split()
        demo = {x[:3] for x in examples}
        qs = r['queries'].split()
        assert len(examples) == len(demo) == 12
        assert len(qs) == len(set(qs)) == 8 and demo.isdisjoint(qs)
        assert all(r['table'][int(e[:3], 4)] == e[-1] for e in examples)
        assert ''.join(r['table'][int(q, 4)] for q in qs) == r['gold']
    for i in range(1,21):
        assert teacher(design(i)[1], subset(data,i)) == prompt(i).read_text()
    if deep:
        brute_force(data)
    return data


def check_scores(data, report):
    from score import DESIGN, messages
    from lint import conflicts
    assert conflicts('pair', ['1123'], ['XYZ2031X1320']) == {}
    assert conflicts('pair', ['1120'], ['XYZ2031X1320']) == {1:'1120'}
    assert conflicts('pair', ['1120'], ['XYZ0000X1320']) == {1:'invalid'}
    assert len(report['sessions']) == 20
    assert len(list((HOME/'replies').glob('*.txt'))) == 80
    assert len(list((HOME/'prompts').glob('*.txt'))) == 40
    for s in report['sessions']:
        i = s['id']
        fmt = s['format']
        chunk = subset(data, i)
        assert learner(fmt, chunk, revised(i)) == prompt(i+20).read_text()
        assert len(messages(i)) == 12
        for stage, lines in [('pre', read(i).splitlines()), ('post', revised(i))]:
            flags = conflicts(fmt, prompt(i).read_text().splitlines()[-20:], lines)
            assert set(flags) == {k+1 for k,r in enumerate(s['rows']) if not r[stage]['exact']}
        assert len(s['rows']) == len(chunk)
        for n, (row, target) in enumerate(zip(s['rows'], chunk)):
            assert data[row['case']-1] == target
            assert row['draft'] == read(i).splitlines()[n] and row['sent'] == revised(i)[n]
            assert row['answer'] == read(i+20).splitlines()[n] and row['reviewed'] == revised(i+20)[n]
            for stage, key in [('pre','draft'),('post','sent')]:
                if not row[stage]['valid']:
                    continue
                a,b,t,p,f,u = parse(fmt, row[key])
                ia,ib,it,jf = ['XYZ'.index(k) for k in (a,b,t,f)]
                table = ''.join(p[q[it]] if q[ia]==q[ib] else u[q[jf]] for q in product(range(4), repeat=3))
                assert (table == target['table']) == row[stage]['exact']
                assert ''.join(table[int(q,4)] for q in target['queries'].split()) == row[stage]['implied']
                assert [k+1 for k,x in enumerate(target['examples'].split())
                        if table[int(x[:3],4)] != x[3]] == row[stage]['demo_errors']
                assert (not row[stage]['demo_errors']) == row[stage]['exact']
            for stage,key in [('primary','answer'),('secondary','reviewed')]:
                assert (row[key]==target['gold']) == row[stage]['exact']
                assert (row[key]==row['post']['implied']) == row[stage]['faithful']
    for fmt in ['pair','json']:
        sessions = [s for s in report['sessions'] if s['format']==fmt]
        assert len(sessions) == 10
        out = report['summary'][fmt]
        for tok, setup in DESIGN.items():
            ledger = out['costs'][tok]
            all_tokens = sum(sum(s['counts'][tok].values()) for s in sessions)
            assert ledger['secondary']['total'] == all_tokens + (setup if fmt=='pair' else 0)
            assert ledger['primary']['total'] + ledger['learner_review'] == ledger['secondary']['total']
            assert ledger['scaffolding'] == report['summary']['json']['costs'][tok]['scaffolding']
        for stage in ['pre','post','primary','secondary']:
            paired = report['summary']['matched'][stage]
            assert sum(paired.values()) == 200
            assert paired[fmt+'_only']+paired['both'] == out['overall'][stage]


def verify(deep=False):
    from score import score
    from build import render
    data = check_cases(deep)
    report = score()
    check_scores(data, report)
    assert render() == (HOME/'Pair-2.9.html').read_text()
    print('40 initial prompts, 80 replies, 400 transfers, both cost ledgers and the viewer reproduced.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    parser = argparse.ArgumentParser()
    parser.add_argument('--deep', action='store_true')
    verify(**vars(parser.parse_args()))
