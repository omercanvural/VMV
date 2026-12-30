"""Create an offline lab with a live browser implementation of the 21-operation experiment."""
from trials import *
from small_source import SMALL
from semantic import dataset
import base64

def encode(x):
    return base64.b64encode(x.astype('<f4').tobytes()).decode()
def build(root):
    db={'alphabet':ABC[:33],'lines':{}}
    efficiency={(r['line'],r['reader'],r['episode']):int(r['pruned']) for r in records(root/'efficiency.csv')}
    for k in LINES:
        policy=speaker_policy(k,'speaker')
        speaker=Frozen(k,'speaker')
        d=db['lines'][k]=dict(actions=encode(speaker.net['action']),focus=[int(policy.lex[w]) for w,_,_ in dataset(k)],readers={})
        for t in SMALL:
            old=Frozen(k,t,'small')
            rd=d['readers'][t]=dict(tensors={key:encode(value)for key,value in old.net.items()},rows=[])
            for r in records(root/str(k)/f'small-{t}.csv'):
                tests=[test[:3]for test in json.loads(r['tests'])]
                rd['rows'].append([r['word'],r['example'],r['start'],r['output'],r['q'],r['path'],tests,efficiency[str(k),t,r['episode']]])
    html=(BASE/'lab.template').read_text().replace('/*SCRIPT*/',(BASE/'lab.js').read_text())
    dest=BASE/'Pair-2.2.html'
    dest.write_text(html.replace('/*DATA*/',json.dumps(db,separators=(',',':'))))
    print(dest.name,dest.stat().st_size)
if __name__=='__main__':build(opts().root)
