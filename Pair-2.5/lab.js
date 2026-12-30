'use strict'
const $=s=>document.getElementById(s),seq=n=>Array.from({length:n},(_,i)=>i)
const abc='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
const digits=a=>a.join(''),argmax=a=>a.indexOf(Math.max(...a))
const sum=a=>a.reduce((u,v)=>u+v,0),dot=(a,b)=>{let t=0;for(let j=0;j<a.length;j++)t+=a[j]*b[j];return t}
function gelu(x){
 const z=Math.abs(x)*Math.SQRT1_2,t=1/(1+.3275911*z)
 const v=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t*Math.exp(-z*z)
 return x*.5*(1+Math.sign(x)*v)
}
function linear(w,k,x){const b=w[k+'.bias'];return w[k+'.weight'].map((row,j)=>dot(row,x)+b[j])}
function ff(w,k,x){
 const mean=sum(x)/x.length,sd=Math.sqrt(1e-5+sum(x.map(t=>(t-mean)**2))/x.length)
 const a=w[k+'.ff.0.weight'],b=w[k+'.ff.0.bias']
 const norm=x.map((v,i)=>a[i]*(v-mean)/sd+b[i])
 const hidden=linear(w,k+'.ff.1',norm).map(gelu)
 return linear(w,k+'.ff.3',hidden).map((v,i)=>v+x[i])
}
function choose(policy,mode,x,registers){
 const lex=mode==='word',k=mode+'.'
 const count=policy[k+'count.weight'][lex?0:x.length]
 const agg=Array(12).fill(0)
 for(let j=0;j<6;j++){
  const vec=[0,0,0,0]
  if(lex)vec[x[j]]=1
  else for(const row of x)vec[row[j]]+=1/x.length
  const a=linear(policy,k+'col.0',vec).map(gelu)
  linear(policy,k+'col.2',a).map(gelu).forEach((v,i)=>agg[i]+=v/6)
 }
 const obs=agg.concat(count,registers.map(t=>Number(t!==0)),registers.flatMap(t=>{if(lex)return policy[k+'ev.weight'][t];const [a,b]=parts(t,policy[k+'ev.letters.weight']);return a.map((v,i)=>(v+b[i])/2)}))
 return argmax(linear(policy,k+'out',ff(policy,k+'ff',linear(policy,k+'states',obs))))
}
function execute(w,mode,x,registers){
 const k=mode+'.',r=registers.map(z=>mode==='word'?w[k+'reply.weight'][z]:parts(z,w[k+'reply.letters.weight']).flat())
 if(mode==='word'){
  const parts=r.flat()
  return x.map(a=>argmax(linear(w,k+'out',ff(w,k+'ff',linear(w,k+'inp',w[k+'state.weight'][a].concat(parts))))))
 }
 return seq(6).map(i=>{
  const q=ff(w,k+'ff',linear(w,k+'query',r.map(row=>row[i])))
  const score=x.map((v,j)=>dot(w[k+'key'][j],q)/4)
  const exp=score.map(v=>Math.exp(v-Math.max(...score))),den=sum(exp)
  let out=Array(16).fill(0)
  x.forEach((row,j)=>w[k+'symbol.weight'][row[i]].forEach((v,p)=>out[p]+=v*exp[j]/den))
  return argmax(linear(w,k+'out',ff(w,k+'post',out)))
 })
}
function parts(s,weights){return s?[...s].map(c=>weights[db.roots.indexOf(c)+1]):[weights[0],weights[0]]}
function talk(reader,mode,x,m,speaker){
 const qs=mode==='grammar'?'789':'LR', chat=[]
 for(let step=0;step<=m.length;step++){
  const act=choose(reader.policy,mode,x,m)
  if(act===0)return {pred:execute(reader.body,mode,x,m),chat}
  const j=act-1,c=m[j]?null:speaker(j)
  chat.push([qs[j],c||'!'])
  if(!c)return {pred:null,chat}
  m[j]=mode==='grammar'?c:db.roots.indexOf(c)+1
 }
 throw Error('Missing stop')
}
function test(reader,index,state,gene,flip){
 const c=db.examples[index],names=c.names.map(name=>name.slice(0,+gene[db.roots.indexOf(name[0])])||'0')
 const word=names.map((name,i)=>talk(reader,'word',state,[0,1].map(k=>db.roots.indexOf(name[k]||'0')+1),j=>c.names[i][j]))
 const grammar=talk(reader,'grammar',word.map(z=>z.pred||[0,0,0,0,0,0]),[0,0,0],
  j=>flip&&c.answers[j]?[...c.answers[j]].reverse().join(''):c.answers[j])
 const expected=c.route.map((v,i)=>c.tables[v][state[i]])
 const turns=sum(word.map(a=>a.chat.length))+grammar.chat.length
 const result=grammar.pred&&word.every(v=>v.pred)?digits(grammar.pred):'Invalid'
 return {names,word,grammar,result,target:digits(expected),turns,cost:turns*2+names.length}
}
let idx=0,state=db.examples[idx].s.slice()
const buttons=(s,fn)=>$(s).addEventListener('click',fn)
function options(id,values){$(id).innerHTML=values.map((v,j)=>'<option value="'+j+'">'+v+'</option>').join('')}
options('line',seq(8).map(x=>'Line '+(x+1)))
options('reader',Object.keys(db.reader))
const label=t=>'<span class="chip">'+t+'</span>'
const transcript=a=>a.map(([q,v])=>'<span class="turn">'+q+' <span>→</span> '+v+'</span>').join(' ')||'<span class="muted">No question</span>'
function render(){
 const c=db.examples[idx],g=+$('gen').value,line=+$('line').value
 const reader=Object.values(db.reader)[+$('reader').value]
 const profile=db.gene[line][g],gene=$('full').checked?'2'.repeat(16):profile
 const a=test(reader,idx,state,gene,$('reverse').checked),ok=a.result===a.target
 $('stage').textContent='G'+g
 $('gen').disabled=$('full').checked
 $('index').textContent=(idx+1)+' / '+db.examples.length
 $('wordcost').textContent=a.names.length
 $('turns').textContent=a.turns
 $('cost').textContent=a.cost
 $('initial').innerHTML=state.map((v,i)=>'<button aria-label="Change digit '+(i+1)+'" data-j="'+i+'">'+v+'</button>').join('')
 $('lex').innerHTML=a.word.map((w,i)=>'<div class="row"><div><small>'+(i+1)+'</small>'+label(a.names[i])+'</div><div>'+transcript(w.chat)+'</div><code>'+(w.pred?digits(w.pred):'Invalid')+'</code></div>').join('')
 $('grammar').innerHTML=transcript(a.grammar.chat)
 $('result').textContent=a.result
 $('target').textContent=a.target
 $('verdict').textContent=ok?'Exact match':'Mismatch'
 $('verdict').className=ok?'good':'bad'
 $('gene').innerHTML=[...gene].map((v,i)=>'<div class="gene g'+v+'"><b>'+db.roots[i]+'</b><span>'+v+'</span></div>').join('')
 $('actual').innerHTML=c.names.map((v,i)=>label(v)+' <code>'+digits(c.tables[i])+'</code>').join(' &nbsp; ')
 $('routing').textContent=c.route.map(x=>x+1).join(' ')
 $('legacy').textContent=test(reader,idx,state,'0'.repeat(16),false).cost
 $('best').textContent=test(reader,idx,state,'2'.repeat(16),false).cost
}
function move(j){idx=(j+db.examples.length)%db.examples.length;state=db.examples[idx].s.slice();render()}
buttons('prev',()=>move(idx-1));buttons('next',()=>move(idx+1));buttons('reset',()=>move(idx))
buttons('initial',e=>{if(e.target.dataset.j!==undefined){let i=+e.target.dataset.j;state[i]=(state[i]+1)%4;render();$('initial').children[i].focus()}})
for(const id of ['reader','line','gen','full','reverse'])$(id).oninput=render
render()
