"""Rescore literal sessions and price their visible messages."""
import argparse
import hashlib
import json
from pathlib import Path
from family import TRIPLES, decide, FORMATS, MODELS
from study import HOME, CHECK_T, CHECK_L, delivery, parse, read, design, subset, revised, prompt

DESIGN = {'o200k': 1872, 'qwen': 2192}
OTHER = {'a': 's', 's': 'a'}


def inspect_rule(fmt, text, row):
    try:
        formula = parse(fmt, text)
    except (ValueError, TypeError):
        return dict(valid=False, exact=False, demo_errors=None, domain_errors=None, implied=None)
    bad = [n+1 for n, x in enumerate(row['examples'].split()) if decide(formula, x[:3]) != x[3]]
    errors = sum(decide(formula, q) != gold for q, gold in zip(TRIPLES, row['table']))
    return dict(valid=True, exact=errors == 0, demo_errors=bad, domain_errors=errors,
                implied=''.join(decide(formula, q) for q in row['queries'].split()))


def messages(i):
    t, l = delivery(i), delivery(i+20)
    return dict(teacher_wrapper=t[0], teacher_read=t[1], teacher_task=prompt(i).read_text(),
                draft=read(i), teacher_check=CHECK_T, teacher_reply=read(i, True),
                learner_wrapper=l[0], learner_read=l[1], learner_task=prompt(i+20).read_text(),
                answer=read(i+20), learner_check=CHECK_L, learner_reply=read(i+20, True))


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def price(all_texts, tokenizer, record):
    path = HOME/'tokens.json'
    if tokenizer:
        from encoding import count
        tables, meta = count(set(all_texts), tokenizer)
        table = {name: {digest(k): v for k, v in counts.items()} for name, counts in tables.items()}
        if record:
            path.write_text(json.dumps(dict(meta=meta, table=table), indent=2, sort_keys=True)+'\n')
        else:
            assert table == json.loads(path.read_text())['table']
    else:
        table = json.loads(path.read_text())['table']
    assert set(table) == set(DESIGN)
    for counts in table.values():
        assert set(counts) == {digest(s) for s in all_texts}
    return table


def assess(i, cases, table, msgs):
    batch, fmt, author = design(i)
    rows = []
    for k, (r, first, sent, ans, final) in enumerate(zip(
            subset(cases, i), read(i).splitlines(), revised(i),
            read(i+20).splitlines(), revised(i+20), strict=True)):
        pre = inspect_rule(fmt, first, r)
        post = inspect_rule(fmt, sent, r)
        row = dict(case=20*(batch-1)+k+1, draft=first, sent=sent, pre=pre, post=post,
                   answer=ans, reviewed=final)
        for key, text in [('primary', ans), ('secondary', final)]:
            valid = len(text) == 8 and set(text) <= set('0123')
            row[key] = dict(valid=valid, exact=text == r['gold'], faithful=text == post['implied'],
                            digits=sum(x == y for x,y in zip(text, r['gold'])) if valid else 0)
        rows.append(row)
    counts = {name: {k: lookup[digest(x)] for k,x in msgs.items()} for name,lookup in table.items()}
    return dict(id=i, learner_id=i+20, batch=batch, format=fmt,
                teacher=MODELS[author], learner=MODELS[OTHER[author]], rows=rows, counts=counts)


def totals(rows):
    result = dict(n=len(rows))
    for stage in ['pre', 'post', 'primary', 'secondary']:
        result[stage] = sum(r[stage]['exact'] for r in rows)
        result[stage+'_invalid'] = sum(not r[stage]['valid'] for r in rows)
    for a,b,key1,key2 in [('pre','post','draft','sent'), ('primary','secondary','answer','reviewed')]:
        result[b+'_edits'] = sum(r[key1] != r[key2] for r in rows)
        result[b+'_rescued'] = sum(not r[a]['exact'] and r[b]['exact'] for r in rows)
        result[b+'_damaged'] = sum(r[a]['exact'] and not r[b]['exact'] for r in rows)
    for stage in ['primary','secondary']:
        result[stage+'_faithful'] = sum(r[stage]['faithful'] for r in rows)
        result[stage+'_digits'] = sum(r[stage]['digits'] for r in rows)
        result[stage+'_miss_correct_rule'] = sum(r['post']['exact'] and not r[stage]['exact'] for r in rows)
        result[stage+'_miss_wrong_rule'] = sum(not r['post']['exact'] and not r[stage]['exact'] for r in rows)
    return result


def cost(group, tok, fmt):
    items = [s['counts'][tok] for s in group]
    c = {k:sum(i[k] for i in items) for k in items[0]}
    setup = DESIGN[tok] if fmt == 'pair' else 0
    scaffolding = sum(n for k,n in c.items() if k.endswith(('_wrapper','_read')))
    def prior(side, output):
        return c[side+'_wrapper']+c[side+'_read']+c[side+'_task']+c[output]
    teacher_replay = prior('teacher','draft')
    learner_replay = prior('learner','answer')
    secondary = sum(c.values())
    primary = secondary-c['learner_check']-c['learner_reply']
    out = dict(breakdown=c, design=setup, scaffolding=scaffolding,
               teacher_review=c['teacher_check']+c['teacher_reply'], learner_review=secondary-primary)
    for stage,n,replay in [('primary',primary,teacher_replay),
                           ('secondary',secondary,teacher_replay+learner_replay)]:
        exact = sum(r[stage]['exact'] for s in group for r in s['rows'])
        out[stage] = dict(usage=n, total=n+setup, without_scaffolding=n+setup-scaffolding,
                          with_replay=n+setup+replay,
                          per_exact=round((n+setup)/exact,3) if exact else None)
    return out


def summarize(sessions):
    result = {}
    by_format = {}
    for fmt in FORMATS:
        group = [s for s in sessions if s['format']==fmt]
        rows = [r for s in group for r in s['rows']]
        by_format[fmt] = {(s['teacher'],r['case']): r for s in group for r in s['rows']}
        result[fmt] = dict(overall=totals(rows),
                           batches={str(s['id']): totals(s['rows']) for s in group},
                           teachers={model:totals([r for s in group if s['teacher']==model for r in s['rows']])
                                     for model in MODELS.values()},
                           costs={tok:cost(group,tok,fmt) for tok in DESIGN})
        result[fmt]['cumulative'] = {
            str(end*40): {tok: cost([s for s in group if s['batch']<=end], tok, fmt)['primary']['total']
                          for tok in DESIGN}
            for end in range(1,6)}
    a,b = by_format['pair'], by_format['json']
    assert a.keys()==b.keys() and len(a)==200
    paired = {}
    for stage in ['pre','post','primary','secondary']:
        labels = ['neither','json_only','pair_only','both']
        outcomes = [labels[2*a[k][stage]['exact'] + b[k][stage]['exact']] for k in a]
        paired[stage] = {label:outcomes.count(label) for label in labels}
    result['matched'] = paired
    for stage in ['primary','secondary']:
        result[stage+'_goal'] = (result['pair']['overall'][stage]==200 and
            all(result['pair']['costs'][tok][stage]['total'] < result['json']['costs'][tok][stage]['total']
                for tok in DESIGN))
    return result


def score(tokenizer=None, record=False):
    tasks = json.loads((HOME/'cases.json').read_text())
    all_msgs = {i:messages(i) for i in range(1,21)}
    table = price([x for m in all_msgs.values() for x in m.values()], tokenizer, record)
    sessions = [assess(i, tasks, table, m) for i,m in all_msgs.items()]
    report = dict(summary=summarize(sessions), sessions=sessions)
    path = HOME/'scores.json'
    if record:
        path.write_text(json.dumps(report, indent=2)+'\n')
    else:
        assert report == json.loads(path.read_text())
    return report


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--tokenizer', type=Path)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    if args.record and not args.tokenizer:
        parser.error('--record requires --tokenizer')
    s = score(**vars(args))['summary']
    for fmt in FORMATS:
        print(fmt, s[fmt]['overall'])
        print(json.dumps(s[fmt]['costs'], indent=2))
    print('Matched', s['matched'])
