"""Only the raw alphabet, stored weights and receiver architecture are needed for inference."""
from player import np,observe
from pathlib import Path
import json,re,argparse
BASE=Path(__file__).resolve().parent
def execute(file,msg,states):
    alpha=json.loads((BASE/'alphabet.json').read_text())
    with np.load(file,allow_pickle=False)as z:net=dict(z)
    alphabet=alpha[:len(net['action'])]
    pieces=re.findall('[A-Za-z]|[0-9]{3}',msg)
    if ''.join(pieces)!=msg or not 2<=len(pieces)<=6:raise ValueError('Expected 2 to 6 canonical symbols')
    if not re.fullmatch('[0-3]{6}',states):raise ValueError('Expected six digits from 0 through 3')
    x=np.zeros((1,6),dtype='i')
    x[0,:len(pieces)]=[alphabet.index(t)for t in pieces]
    s=np.array([list(map(int,states))])
    return ''.join(map(str,observe(net,x,s)[0][0].argmax(1)))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('message')
    p.add_argument('state')
    p.add_argument('--model',type=Path,default=BASE/'past'/'1800'/'V2.npz')
    opt=p.parse_args()
    try:print(execute(opt.model,opt.message,opt.state))
    except ValueError as e:p.error(str(e))
