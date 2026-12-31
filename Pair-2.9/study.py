"""VMV 2.9. Delivery IDs identify sessions, not individual rules."""
from pathlib import Path
import json
import re
from family import XYZ, PERMS, generate

HOME = Path(__file__).resolve().parent
ORDER = ('pair-a', 'json-s', 'json-a', 'pair-s')
CHECK_T = 'Review your own draft once. Recheck all 12 examples for each rule. Fix every inconsistency in the same format. No tools or outside help. Return only OK if no changes, otherwise one replacement per changed line as its 1-based line number, a space, and the complete corrected rule. No other text.'
CHECK_L = 'Review your own answers once. Check each digit against the supplied rule and input. No tools or outside help. Return only OK if no changes, otherwise one replacement per changed line as its 1-based line number, a space, and the complete corrected eight-digit answer. No other text.'
COMMON = 'Inputs X,Y,Z are digits 0–3. Each rule compares two distinct inputs for equality. Each branch maps one input through a permutation of 0123 in input order. Format example for X=Y, then Z via 2031, else X via 1320.'
GUIDES = {
    'pair': 'ABTpFu gives p[T] if A=B, else u[F]. X,Y,Z are digits 0–3. Index from 0. Example XYZ2031X1320.',
    'json': 'Compact JSON ["X","Y","Z","2031","X","1320"]'
}


def delivery(i):
    call = 'text((await tools.exec_command({cmd:"cat work29/in/%03d"})).output)' % i
    intro = 'Your only tool use is to fetch the task once with this exact functions.exec call. No other tools, code or outside help. Give only the requested final answer.'
    return [intro + '\n' + call, call]


def design(i):
    return ((i-1)//4+1, *ORDER[(i-1) % 4].split('-'))


def sample():
    return json.loads(json.dumps(generate(100, 2929, set(json.loads((HOME/'excluded.json').read_text())))))


def subset(data, i):
    b = design(i)[0]
    return data[20*(b-1):20*b]


def teacher(fmt, data):
    return ('Infer one rule per line from examples XYZr where r is the result. ' +
            COMMON+'\n'+GUIDES[fmt]+'\nReturn only the rules, one per line in order, no numbering or fences.\n'+
            '\n'.join(r['examples'] for r in data)+'\n')


def learner(fmt, data, lesson):
    return ('Apply each rule to the corresponding line of XYZ triples. ' +
            COMMON+'\n'+GUIDES[fmt]+'\nReturn only one string of eight result digits per line in order, no spaces, numbering or fences.\nRules\n'+
            '\n'.join(lesson)+'\nInputs\n'+'\n'.join(r['queries'] for r in data)+'\n')


def prompt(i):
    return HOME/'prompts'/('%03d.txt' % i)


def reply(i, check=False):
    return HOME/'replies'/('%03d%s.txt' % (i, '-review' if check else ''))


def read(i, check=False):
    return reply(i, check).read_text().removesuffix('\n')


def revised(i):
    rows = read(i).splitlines()
    assert len(rows) == 20, (i, len(rows))
    changes = read(i, True)
    used = set()
    if changes != 'OK':
        for line in changes.splitlines():
            m = re.fullmatch(r'([1-9][0-9]?) (.+)', line)
            if not m or int(m[1]) > 20:
                raise ValueError((i, line))
            k = int(m[1])-1
            if k in used:
                raise ValueError((i, line))
            used.add(k)
            rows[k] = m[2]
    return rows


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
    data = sample()
    (HOME/'cases.json').write_text(json.dumps(data, indent=2)+'\n')
    for i in range(1, 21):
        _, fmt, _ = design(i)
        chunk = subset(data, i)
        prompt(i).write_text(teacher(fmt, chunk))
        if reply(i, True).exists():
            prompt(i+20).write_text(learner(fmt, chunk, revised(i)))


if __name__ == '__main__':
    write()
