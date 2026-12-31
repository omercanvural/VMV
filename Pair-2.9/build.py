"""Build a portable replay with no external dependencies or participant code."""
import json
from study import HOME


def render():
    scores = json.loads((HOME/'scores.json').read_text())
    data = dict(summary=scores['summary'], tasks=json.loads((HOME/'cases.json').read_text()), sessions=[])
    for s in scores['sessions']:
        rows = []
        for r in s['rows']:
            rows.append({k:r[k] for k in ['case','draft','sent','answer','reviewed']} |
                        {'wrong':r['pre']['demo_errors'], 'left':r['post']['demo_errors'],
                         'implied':r['post']['implied'], 'exact':r['post']['exact']})
        data['sessions'].append(dict(id=s['id'], batch=s['batch'], teacher=s['teacher'],
                                     format=s['format'], rows=rows))
    safe = json.dumps(data, separators=(',',':')).replace('<',r'\u003c')
    return (HOME/'lab.template').read_text().replace('__RECORDS__',safe)


if __name__=='__main__':
    (HOME/'Pair-2.9.html').write_text(render())
