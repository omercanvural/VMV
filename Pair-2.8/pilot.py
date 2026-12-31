"""Matched prompt generation. No execution of text sent by a participant."""
from family import *
from contest import HOME, D, content, read, store, material, select
import json, re

FROZEN=['X','Y','Z','2031','X','1320']
SIZES=(4,8,12)
COMMON='Inputs X,Y,Z are digits 0–3. Each rule compares two distinct inputs for equality. Each branch maps one input through a permutation of 0123 in input order. Format example for X=Y, then Z via 2031, else X via 1320.'
def guide(fmt):
    if fmt=='json':
        return 'Compact JSON '+json.dumps(FROZEN,separators=(',',':'))
    return select()['guide']

def tasks():
    prior={t['table'] for t in generate(12,2727)}
    prior.update(content(t) for t in material()+[FROZEN])
    data=generate(sum(SIZES),2828,prior)
    return {4:data[:4],8:data[4:12],12:data[12:]}

def teacher(fmt,data):
    return ('No tools or external help. Infer one rule per line from examples XYZr where r is the result. '+
            COMMON+'\n'+guide(fmt)+'\nReturn only the rules, one per line in order, no numbering or fences.\n'+
            '\n'.join(r['examples'] for r in data))

def learner(fmt,data,lesson):
    return ('No tools or external help. Apply each rule to the corresponding line of XYZ triples. '+
            COMMON+'\n'+guide(fmt)+'\nReturn only one string of eight result digits per line in order, no spaces, numbering or fences.\nRules\n'+
            lesson+'\nInputs\n'+'\n'.join(r['queries'] for r in data))

def parse(fmt,text):
    if fmt=='json':
        r=json.loads(text)
    else:
        m=re.fullmatch('([XYZ])([XYZ])([XYZ])([0-3]{4})([XYZ])([0-3]{4})',text.strip())
        if not m:
            raise ValueError()
        r=list(m.groups())
    if not isinstance(r,list) or len(r)!=6:
        raise ValueError()
    a,b,t,p,f,u=r
    if a==b or any(e not in list(XYZ) for e in (a,b,t,f)) or p not in PERMS or u not in PERMS:
        raise ValueError()
    return r

def write():
    groups=tasks()
    store(HOME/'cases.json',groups)
    for n,data in groups.items():
        for f in FORMATS:
            (HOME/'prompts'/f'{n}-{f}-teach.txt').write_text(teacher(f,data)+'\n')
            for a in MODELS:
                k=f'{n}-{f}-{a}'
                path=HOME/'replies'/(k+'-teach.txt')
                if path.exists():
                    (HOME/'prompts'/(k+'-learn.txt')).write_text(learner(f,data,read(path))+'\n')
if __name__=='__main__':
    write()
