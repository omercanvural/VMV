"""Count exact wire text, and separately the cost if the transport frames each symbol."""
from experiment import *
import subprocess
def audit(root,tokenizer):
    from tokenizers import Tokenizer
    h=hashlib.sha256(tokenizer.read_bytes()).hexdigest()
    assert h=='aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4'
    q=Tokenizer.from_file(str(tokenizer))
    with (root/'mixed.csv').open()as f:trials=list(csv.DictReader(f))
    atoms=list(ROOTS+'0XYZC')+[a+b for a in ROOTS for b in ROOTS]
    atoms=list(dict.fromkeys(atoms))
    messages=[(r['expr']+'0'+r['initial'],r['frames'],r['expected'])for r in trials]
    texts=atoms+[s for head,frames,target in messages for s in (head+frames,target,head,frames)]
    cmd="""const {getEncoding}=require('js-tiktoken')
const t=getEncoding('o200k_base')
const strings=JSON.parse(require('fs').readFileSync(0,'utf8'))
process.stdout.write(JSON.stringify(strings.map(x=>t.encode(x).length)))"""
    o=json.loads(subprocess.check_output(['node','-e',cmd],cwd=RUNS.parent,input=json.dumps(texts).encode()))
    qs=[len(s.ids) for s in q.encode_batch(texts,add_special_tokens=False)]
    for counts in [o,qs]:
        assert all(v==1 for v in counts[:len(atoms)])
    rows=[]
    for j,r in enumerate(trials):
        ix=len(atoms)+4*j
        row=dict(program=int(r['program']),frames=int(r['length']),framed_header=sum(1 for _ in parse(r['expr']))+2,
                 framed_input=int(r['length']),framed_output=int(r['length']))
        for prefix,vec in [('o',o),('q',qs)]:
            for l,v in enumerate(['wire','output','header','body']):row[prefix+'_'+v]=vec[ix+l]
        rows.append(row)
    savecsv(root/'tokens.csv',rows)
    stats=dict(qwen_sha256=h,source='Qwen/Qwen3-0.6B',encoders=['js-tiktoken 1.0.21 o200k_base','tokenizers 0.22.2'],
               single_payloads=len(atoms),groups=[])
    for n in (1,6,7,31,64,257):
        group=[v for v in rows if v['frames']==n]
        tot=lambda *fields:sum(sum(a[k] for k in fields)for a in group)
        stats['groups'].append(dict(frames=n,trials=len(group),framed=tot('framed_header','framed_input','framed_output'),
                    o=tot('o_wire','o_output'),q=tot('q_wire','q_output'),o_body=tot('o_body','o_output'),
                    q_body=tot('q_body','q_output')))
    dump(root/'token_summary.json',stats)
    for a in stats['groups']:print(a['frames'],[round(a[k]/a['trials']/a['frames'],4) for k in ['framed','o','q','o_body','q_body']])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('tokenizer',type=Path)
    audit(**vars(p.parse_args()))
