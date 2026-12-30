"""Build a portable, offline explorer from the archived handoff records."""
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent
ROOT=HERE/'handoff'
def build():
    def load(name):
        return json.loads((ROOT/name).read_text())
    data=load('scores.json')
    data['counts']=load('tokens.json')['counts']
    data['cases']=load('cases.json')
    template=(HERE/'lab.template').read_text()
    return template.replace('/*DATA*/',json.dumps(data,separators=(',',':')).replace('<','\\u003c'))
if __name__=='__main__':
    (HERE/'Pair-2.7.html').write_text(build())
