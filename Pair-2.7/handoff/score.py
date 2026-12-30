"""Score saved messages, without calling models or executing their spelling."""
from bench import *
from statistics import mean

def message(path):
    text=path.read_text()
    return text.removesuffix('\n')

def assess(fmt,data,lesson,result):
    messages=lesson.splitlines()
    answers=result.splitlines()
    rows=[]
    for i,r in enumerate(data):
        text=messages[i] if i<len(messages) else ''
        guess=answers[i] if i<len(answers) else ''
        try:
            rule=parse(fmt,text)
            full=''.join(decide(rule,q) for q in TRIPLES)
            prediction=''.join(decide(rule,q) for q in r['queries'].split())
        except (ValueError,TypeError,IndexError):
            full=prediction=''
        valid=bool(re.fullmatch('[0-3]{8}',guess))
        rows.append(dict(case=i+1,teacher=text,teacher_valid=bool(full),
                         teacher_exact=full==r['table'],teacher_outputs=prediction,learner=guess,
                         faithful=valid and guess==prediction,want=r['gold'],exact=guess==r['gold'],
                         digits=sum(x==y for x,y in zip(guess,r['gold'])) if valid else 0))
    return rows

def score(root=ROOT,tokenizer=None,write=False):
    data=generate()
    assert json.loads((root/'cases.json').read_text())==json.loads(json.dumps(data))
    sessions=[]
    visible={}
    for fmt in FORMATS:
        assert message(root/'prompts'/(fmt+'.txt'))==teacher(fmt,data)
        for sender in MODELS:
            key=sender+'-'+fmt
            lesson,result=[message(root/'responses'/(key+'-'+k+'.txt')) for k in ('teacher','learner')]
            texts=[teacher(fmt,data),lesson,learner(fmt,data,lesson),result]
            prompt=root/'prompts'/(key+'-learner.txt')
            if write:
                prompt.write_text(texts[2]+'\n')
            assert message(prompt)==texts[2]
            visible[key]=texts
            rows=assess(fmt,data,lesson,result)
            sessions.append(dict(key=key,format=fmt,teacher=MODELS[sender],learner=MODELS['a' if sender=='s' else 's'],
                                 **{k:sum(row[k] for row in rows) for k in ('teacher_exact','faithful','exact','digits')},
                                 rows=rows))
        for n in range(1,len(data)+1):
            subset=data[:n]
            canon=canonical(fmt,subset)
            visible[fmt+str(n)]=[teacher(fmt,subset),canon,learner(fmt,subset,canon),gold(subset)]
    if tokenizer:
        sys.path.insert(0,str(ROOT.parent))
        import cost
        enc,meta=cost.count({text for messages in visible.values() for text in messages},tokenizer)
        budgets={'tokenizers':meta,'order':['teacher prompt','teacher output','learner prompt','learner output']}
        budgets['counts']={k:{name:[d[text] for text in texts] for name,d in enc.items()} for k,texts in visible.items()}
        if write:
            (root/'tokens.json').write_text(json.dumps(budgets,indent=2)+'\n')
        assert budgets==json.loads((root/'tokens.json').read_text())
    else:
        budgets=json.loads((root/'tokens.json').read_text())
    counts=budgets['counts']
    summary={}
    for fmt in FORMATS:
        both=[s for s in sessions if s['format']==fmt]
        r={k:sum(s[k] for s in both) for k in ('teacher_exact','faithful','exact','digits')}
        for label in ('o200k','qwen'):
            cost=sum(sum(counts[s['key']][label]) for s in both)
            r[label]=dict(total=cost,correct_per_1k=round(1000*r['exact']/cost,4),
                          canonical=[sum(counts[fmt+str(n)][label]) for n in range(1,len(data)+1)])
        summary[fmt]=r
    report=dict(summary=summary,sessions=sessions)
    if write:
        (root/'scores.json').write_text(json.dumps(report,indent=2)+'\n')
    assert report==json.loads((root/'scores.json').read_text())
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tokenizer',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    result=score(tokenizer=a.tokenizer,write=a.write)
    print(json.dumps(result['summary']))
    for s in result['sessions']:
        print(s['key'],s['teacher_exact'],s['faithful'],s['exact'],s['digits'])
        for r in s['rows']:
            if not r['exact'] or not r['teacher_exact']:
                print(r)
