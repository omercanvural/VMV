"""Count separately sent texts, on both tokenizers, without special tokens or chat wrappers."""
from study import *
import subprocess
from statistics import median

def count(texts,tokenizer):
    from tokenizers import Tokenizer
    import tokenizers
    sha=hashlib.sha256(tokenizer.read_bytes()).hexdigest()
    assert sha=='aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4'
    q=Tokenizer.from_file(str(tokenizer))
    javascript="""const {getEncoding}=require('js-tiktoken')
const t=getEncoding('o200k_base')
const strings=JSON.parse(require('fs').readFileSync(0,'utf8'))
process.stdout.write(JSON.stringify(strings.map(s=>t.encode(s).length)))"""
    items=sorted(texts)
    o=json.loads(subprocess.check_output(['node','-e',javascript],cwd=HERE,input=json.dumps(items).encode()))
    qs=[len(s.ids) for s in q.encode_batch(items,add_special_tokens=False)]
    assert len(items)==len(o)==len(qs)
    return {'o200k':dict(zip(items,o)),'qwen':dict(zip(items,qs))},dict(
        qwen='Qwen/Qwen3-0.6B',sha256=sha,tokenizers=tokenizers.__version__,
        o200k='js-tiktoken 1.0.21 o200k_base',distinct_texts=len(items))

def turns(dialogue):
    return [piece for triple in dialogue for piece in (triple[:2],triple[2:])]

def items(data,lessons):
    previous={}
    for t in data:
        if not t['code']:
            continue
        if t['turn']==1:
            previous={}
        code=t['code']
        name=t['name']
        flat=''.join(previous.get(c,c) for c in code)
        assert len(flat)==t['expanded_chars']
        previous[name]=flat
        for lesson in lessons[t['id']]:
            a=turns(lesson['queries'])
            f=turns(lesson['ordered'])
            initial={
                'direct':[name+code,'R'],
                'active':[name]+a+['R'],
                'ordered':[name]+f+['R'],
                'verified':[name]+a+['P'+lesson['proposed'],lesson['checked']],
                'packed':[name+'0'+t['table'],'R'],
                'inline':[], 'flat26':[], 'bind':[]
            }
            for method,setup in initial.items():
                start={'inline':code,'flat26':flat}.get(method,name)
                calls=[]
                for j,(x,y) in enumerate(t['uses'][:16]):
                    ref=name+code if method=='bind' and j==0 else start
                    calls.extend((ref+'0'+x,y))
                yield t['id'],lesson['to'],t['track'],method,setup,calls

def audit(dest,tokenizer):
    data=read(dest/'tasks.jsonl')
    lessons={t['id']:[] for t in data}
    for r in read(dest/'lessons.jsonl'):
        lessons[r['id']].append(r)
    faults=read(dest/'faults.jsonl')
    events=list(items(data,lessons))
    texts={x for *_,h,c in events for x in h+c}
    faulttexts=[['D']+turns(t['questions'])+['P'+t['proposed'],t['check']]+(['R'] if t['check']!='R' else []) for t in faults]
    texts.update(x for z in faulttexts for x in z)
    counts,meta=count(texts,tokenizer)
    output=[]
    for i,peer,track,method,setup,calls in events:
        row=dict(task=i,peer=peer,track=track,method=method,lesson_messages=len(setup))
        for label,enc in counts.items():
            prefix=sum(enc[x] for x in setup)
            row[label+'_lesson']=prefix
            for j in (1,4,16):
                row[label+'_'+str(j)]=prefix+sum(enc[x] for x in calls[:2*j])
        output.append(row)
    with (dest/'tokens.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=output[0],lineterminator='\n')
        w.writeheader()
        w.writerows(output)
    summary={'tokenizers':meta,'means':{},'cpu_ms':{},'fault_lesson':{}}
    for kind in ('random','unasked'):
        summary['fault_lesson'][kind]={k:round(mean(sum(enc[x] for x in seq) for seq,r in zip(faulttexts,faults) if r['kind']==kind),4) for k,enc in counts.items()}
    for track in ('free','sensor','both'):
        report={}
        for method in sorted({r['method'] for r in output}):
            group=[r for r in output if r['method']==method and track in ('both',r['track'])]
            report[method]={k:round(mean(r[k] for r in group),4) for k in list(group[0])[4:]}
        summary['means'][track]=report
    with (dest/'cpu.csv').open() as f:
        c=list(csv.DictReader(f))
    for k in sorted({r['operation'] for r in c}):
        x=[int(r['process_ns'])/1e6 for r in c if r['operation']==k]
        summary['cpu_ms'][k]={'median':round(median(x),4),'mean':round(mean(x),4),'n':len(x)}
    save(dest/'cost.json',summary)
    print(json.dumps(summary['means']['both'],indent=2))
    print(summary['cpu_ms'])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('tokenizer',type=Path)
    audit(**vars(p.parse_args()))
