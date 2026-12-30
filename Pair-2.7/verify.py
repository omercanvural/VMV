"""Verify model messages and symbolic records offline. No API key or Python packages needed."""
from study import *
from ablation import check
from teaching import bind,introduce
from tempfile import TemporaryDirectory
import contextlib,io
sys.path.insert(0,str(HERE/'handoff'))
from score import score
import bench

def quick():
    results=score()
    for case in bench.generate():
        train={q[:3] for q in case['examples'].split()}
        test=set(case['queries'].split())
        assert len(train)==12 and len(test)==8 and not train & test
        ref=ref_table(bench.spell('vmv',case['rule']))
        assert ''.join(map(str,ref.values()))==case['table']
        assert ''.join(str(ref[tuple(map(int,q))]) for q in case['queries'].split())==case['gold']
    print('Regenerated 12 rule tasks and rescored all eight handoffs.')
    check()
    root=HERE/'runs'
    assert fingerprints()==json.loads((root/'frozen.json').read_text())
    tasks,lessons,faults=[read(root/(name+'.jsonl')) for name in ('tasks','lessons','faults')]
    assert len(tasks)==192 and len(lessons)==384 and len(faults)==192
    assert json.loads(dumps(summarize(tasks,lessons,faults)))==json.loads((root/'summary.json').read_text())
    for t in tasks:
        if t['turn']==1:
            aliases={}
        if not t['code']:
            continue
        table=unpack(t['table'])
        assert all(m>>table[i]&1 for i,m in t['private'])
        if t['track']=='free':
            assert useful(table)
        else:
            assert sum(table[i]==v for i,v in t['held'])==t['held_correct']
        flat=''.join(aliases.get(c,c) for c in t['code'])
        aliases[t['name']]=flat
        assert bytes(ref_table(flat).values())==table
    for l in lessons:
        t=tasks[l['id']]
        for trial in ('queries','ordered'):
            assert len(set(x[:2] for x in l[trial]))==len(l[trial])
            assert all(respond(unpack(t['table']),x[:2])==x[2] for x in l[trial])
    for name in ('depth','pressure'):
        for r in read(root/(name+'.jsonl')):
            if r['transfers']:
                t=unpack(r['table'])
                assert bytes(ref_table(r['code']).values())==t and useful(t)
                assert all(x!=y for x,y in zip(t,unpack(r['forbidden'])))
    peer=Reader(2601)
    for action in [lambda:peer.accept('DD'),lambda:bind(peer,'DX0bca'),
                   lambda:introduce(peer,'DX1ED1DY'),lambda:peer.execute('D0bab')]:
        try:
            action()
        except ValueError:
            pass
        else:
            raise AssertionError('Invalid session accepted')
        assert peer.memory=={}
    assert bind(peer,'DY0bacab')=='cb'
    assert peer.execute('D0bab')=='b'
    print('Checked symbolic task tables, literal replies, held-out scores, dense constraints and malformed sessions.')
    return results

def repeat():
    from followup import follow
    from depth import run_depth
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        with contextlib.redirect_stdout(io.StringIO()):
            run(root)
            follow(root)
            run_depth(root)
        for p in root.iterdir():
            if p.name not in {'cpu.csv','host.json'}:
                assert p.read_bytes()==(HERE/'runs'/p.name).read_bytes(),p.name
    print('Full symbolic rerun matched stored outputs.')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('--deep',action='store_true')
    args=parser.parse_args()
    quick()
    if args.deep:
        repeat()
