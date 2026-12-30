"""One VMV episode, with no persistent state. Only the harness loads the two dialects."""
from chain import learn,execute
from semantic import dataset,render,Policy,read,BASE,Frozen,speaker_policy,SMALL,LINES,Speaker,digits,spell
import argparse,numpy as np
def demo(a):
    reader=Frozen(a.line,a.reader,'small')
    source=Frozen(a.line,'speaker')
    p=Policy.restore(read(BASE/'small'/str(a.line)/(a.reader+'.json')))
    post=speaker_policy(a.line,'speaker')
    w,focus,cases=list(dataset(a.line))[a.trial]
    answer=Speaker(source,post.lex[w]).reply
    context=None if a.cold else render(p,w,focus,cases[0])
    print('Focus',focus)
    if context:print('Observed',*context)
    path,turns,n,_=learn(reader,answer,focus,context)
    for q,v in turns:print('Reader',q,'  Speaker',v)
    print('Exchanges',len(turns),'  Payload tokens',2*len(turns),'  Candidates',n)
    print('Sequence',spell(path))
    for c in cases[1:]:
        text,start,truth=render(p,w,focus,c)
        got=digits(execute(reader,focus,text,np.array(list(map(int,start))),path)[0])
        print(text,start,got,'OK' if got==truth else 'FAIL')
        assert got==truth
    reader.verify();source.verify()
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--line',type=int,choices=LINES,default=1800)
    ap.add_argument('--reader',choices=SMALL,default='v17')
    ap.add_argument('--trial',type=int,choices=range(235),metavar='0..234',default=0)
    ap.add_argument('--cold',action='store_true')
    demo(ap.parse_args())
