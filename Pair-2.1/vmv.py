"""Read or convert a command with a frozen three-operation model and the fixed 2.1 interpreter."""
import argparse,json
from pathlib import Path
import numpy as np
from core import Core,pack,unpack_packed,inline,patch
ROOT=Path(__file__).resolve().parent
def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('message')
    ap.add_argument('state',nargs='?',default='333333')
    ap.add_argument('--source',choices=('free','guard','extended','V2','packed','inline'),default='free')
    ap.add_argument('--line',type=int,choices=range(1800,1808),default=1800)
    ap.add_argument('--output',choices=('answer','packed','inline','recipes'),default='answer')
    ap.add_argument('--model',type=Path,help='Three-operation reader trained by learn.py')
    ap.add_argument('--delta',action='store_true',help='Rebuild the sheet using the original line as a base')
    a=ap.parse_args()
    d=ROOT/'runs'/str(a.line)
    with np.load(a.model or d/'core0.npz',allow_pickle=False)as net:
        if len(net['action'])!=7:ap.error('Expected a three-operation model')
        c=Core(net['action'][4:7].argmax(2).tolist())
    try:
        if a.source=='packed':seq=unpack_packed(a.message)
        elif a.source=='inline':seq=c.unpack_inline(a.message)
        else:
            def read(name):return json.loads((d/f'{name}-wire.json').read_text())
            pkg=read(a.source)
            h=patch(read('V2')['header'],pkg['delta'])if a.delta else pkg['header']
            seq=c.install(h).unpack(a.message)
        if a.output=='packed':print(pack(seq))
        elif a.output=='inline':print(inline(seq))
        elif a.output=='recipes':print(' '.join(c.paths[n] or 'identity'for n in seq))
        else:
            if len(a.state)!=6 or set(a.state)-set('0123'):raise ValueError('Expected six starting digits')
            print(''.join(str(c.ops[n][int(s)])for n,s in zip(seq,a.state)))
    except ValueError as exc:ap.error(str(exc))
if __name__=='__main__':run()
