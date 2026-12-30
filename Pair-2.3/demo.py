"""Run one complete grammar exchange on the archived weights."""
from study import *
from packed import transmit
def demo(args):
    k=args.line;tag=args.reader;i=args.command-1
    src=Frozen(k,'speaker');old=Frozen(k,tag)
    _,x,s,y=data(k)
    command=x[i]
    words,t=split(command);n=len(words)
    speaker=Source(Shifted(src)if args.shift else src)
    current=command.copy()
    print('Command',spell(command),'   Initial state',digits(s[0,i]))
    for j,w in enumerate(words):
        match,turns=bind(old,src,w);current[j]=match
        print(ABC[w],*[q+' → '+a for q,a in turns],'   Match',ABC[match])
    print('Words only',digits(old.direct(current[None],s[0,i:i+1])[0]))
    method=transmit if args.packed else infer
    route,questions=method(n,lambda q:speaker.respond(n,t,q))
    for q,a in questions:print('Grammar',q,'→',a)
    order=native_order(old)
    target=current[route][order]
    out=old.direct(target[None],s[0,i:i+1])[0]
    print('Positions',digits(route),'   Native command',spell(target))
    print('Output',digits(out),'   Clarification tokens',2*(2*n+len(questions)))
    goal=(Shifted(src)if args.shift else src)(command[None],s[0,i:i+1])[0]
    assert np.array_equal(goal,out)
    if not args.shift:assert np.array_equal(y[0,i],out)
    old.verify();src.verify()
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--line',type=int,choices=LINES,default=1800)
    a.add_argument('--command',type=int,metavar='1..756',choices=range(1,757),default=3)
    a.add_argument('--reader',choices=TAGS,default='V2')
    a.add_argument('--shift',action='store_true')
    a.add_argument('--packed',action='store_true')
    demo(a.parse_args())
