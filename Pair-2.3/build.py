"""Assemble the local VMV lab, including compact records of actual Qwen answers."""
from study import *
import base64
def weights(k,name):
    return {key:base64.b64encode(w.astype('<f4').tobytes()).decode()for key,w in Frozen(k,name).net.items()}
def lab(root,preview=False):
    db=dict(alphabet=ABC,lines={},models={})
    for k in LINES:
        raw=rdz(root/str(k)/'V2.json.gz')
        commands=[[r['text'],r['start'],r['target'],r['raw'],r['lexical'],r['route'],r['native']] for r in raw]
        db['lines'][k]=dict(reader=weights(k,'V2'),speaker=weights(k,'speaker'),commands=commands)
    cases=read(root/'q4/cases.json')
    db['twins']=[[c['values'],c['route'],c['target'],c['turns']]for c in cases]
    db['online']=[[r['status'],[q['q'] for q in r['log']]]for r in rdz(root/'q4/online.json.gz')]
    for tag in ['q4','q8']:
        d=root/tag
        if preview and not (d/'summary.json').exists():continue
        out=dict(summary=read(d/'summary.json'))
        for kind in ['blind','compact','expanded','route']:
            out[kind]=[v['answer']for v in rdz(d/(kind+'.json.gz'))]
        db['models'][tag]=out
    html=(BASE/'lab.template').read_text().replace('/*SCRIPT*/',(BASE/'lab.js').read_text())
    path=BASE/'Pair-2.3.html'
    path.write_text(html.replace('/*DATA*/',json.dumps(db,separators=(',',':'))))
    print(path.name,path.stat().st_size)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('root',type=Path,nargs='?',default=Path('runs'))
    a.add_argument('--preview',action='store_true');lab(**vars(a.parse_args()))
