"""Short lessons and a feedback channel. All messages are alphanumeric."""
from peers import *

def bind(reader,wire):
    """Install one new name on its first call. Roll back if the payload is malformed."""
    header,sep,payload=wire.partition('0')
    if len(header)<2 or not sep:
        raise ValueError('Expected a fresh definition and call')
    reader.accept(header)
    try:
        return reader.execute(header[0]+'0'+payload)
    except ValueError:
        reader.memory.pop(header[0])
        raise

def introduce(reader,text):
    """Accept an ordered series of definitions as a single lesson."""
    start=reader.memory.copy()
    try:
        for part in text.split('1'):
            reader.accept(part)
    except ValueError:
        reader.memory=start
        raise
    return 'R'

def welcome(name,definitions,flat,table):
    """Choose by character length without access to tokenizers or a learner's answers."""
    needed={name}
    for key in reversed(definitions):
        if key in needed:
            needed.update(set(definitions[key]) & set(NAMES))
    chain='1'.join(k+v for k,v in definitions.items() if k in needed)
    options={'flat':name+flat,'chain':chain,'packed':name+'0'+pack(table)}
    chosen=min(options,key=lambda fmt:len(options[fmt]))
    return chosen,options

def offer_patch(teacher,original,proposed):
    """An empty proposal after P indicates that no hypothesis survived."""
    if not proposed.startswith('P'):
        raise ValueError('Expected a proposal')
    full='T'+pack(original)
    if proposed=='P':
        return full
    candidate=teacher.interpret(proposed[1:]).table
    edits=''.join(address(i)+DIGITS[x] for i,x in enumerate(original) if x!=candidate[i])
    if not edits:
        return 'R'
    patch='U'+edits
    return patch if len(patch)<len(full) else full

def take_patch(student,name,proposed,message):
    if message.startswith('T'):
        return student.accept(name+'0'+message[1:])
    if message=='R':
        return student.accept(name+proposed[1:])
    if not message.startswith('U') or len(message)<4 or (len(message)-1)%3:
        raise ValueError('Invalid correction')
    out=bytearray(student.interpret(proposed[1:]).table)
    seen=set()
    for i in range(1,len(message),3):
        cell=index(message[i:i+2])
        if cell in seen:
            raise ValueError('Duplicate correction')
        seen.add(cell)
        out[cell]=DIGITS.index(message[i+2])
    return student.accept(name+'0'+pack(out))

def grow(space,private):
    """Search one choice first. On failure split the cases and synthesize each side."""
    simple,_=space.invent(private,free=True)
    if simple:
        return 'single',simple
    options=[]
    for axis in 'XYZ':
        for v in range(4):
            groups=[[],[]]
            for cell,mask in private:
                groups[int(VARS[axis][cell]!=v)].append((cell,mask))
            a,b=[space.invent(rows)[0] for rows in groups]
            if not (a and b):
                continue
            test=axis+'X'+unary([v]*4)
            code=test+a.code+b.code+'C'
            table=space.reader.interpret(code).table
            if useful(table) and all(allowed >> table[i]&1 for i,allowed in private):
                options.append(Rule(code,table))
    if options:
        return 'split',min(options,key=lambda r:(len(r.code),r.code))
    return 'failed',None
