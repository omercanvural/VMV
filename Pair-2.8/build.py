"""Bundle only the experimental data needed by the offline viewer."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
def render():
    def load(name):
        return json.loads((HERE/(name+'.json')).read_text())
    obj=load('scores')
    obj.update(cases=load('cases'),selection=load('design/selection'),controls=load('controls'))
    payload=json.dumps(obj,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c')
    return (HERE/'lab.template').read_text().replace('/*DATA*/',payload)

if __name__=='__main__':
    (HERE/'Pair-2.8.html').write_text(render())
