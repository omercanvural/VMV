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
 const obs=agg.concat(count,registers.map(t=>Number(t!==0)),registers.flatMap(t=>policy[k+'ev.weight'][t]))
 return argmax(linear(policy,k+'out',ff(policy,k+'ff',linear(policy,k+'states',obs))))
}
function execute(w,mode,x,registers){
 const k=mode+'.',r=registers.map(z=>w[k+'reply.weight'][z])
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
function askAgent(model,price,mode,x,reply){
 const qs=mode==='word'?'LR':'789'
 const registers=Array(qs.length).fill(0),trace=[]
 while(true){
  const action=choose(model[price],mode,x,registers)
  if(!action)return {answer:execute(model.body,mode,x,registers),trace}
  const index=action-1,key=qs[index],a=registers[index]?null:reply(index)
  trace.push(key+(a||'!'))
  if(!a)return {answer:null,trace}
  registers[index]=abc.indexOf(a)+1
 }
}
function pair(model,price,c){
 const answers=Object.fromEntries(c.turns)
 const v=c.values.split('').map(d=>Array(6).fill(Number(d)))
 return askAgent(model,price,'grammar',v,j=>answers['789'[j]])
}
function episode(model,price,c,start){
 const effects=c.tables.map(table=>askAgent(model,price,'word',start,j=>abc[4*table[j*2]+table[2*j+1]]))
 const values=effects.map(r=>r.answer||Array(6).fill(0))
 const reply=j=>{
  const n=parseInt(c.route.split('').map(d=>(Number(d)>>j)&1).join(''),2)
  return n?abc[n-1]:null
 }
 const route=askAgent(model,price,'grammar',values,reply)
 const answer=effects.every(v=>v.answer)?route.answer:null
 return {answer,route,effects,expected:c.route.split('').map((d,i)=>c.tables[+d][start[i]])}
}
let seed='2401',price='base',ix=8,live=false,start
const pct=x=>(100*x).toFixed(2)+'%'
const outcome=t=>t.answer?digits(t.answer):'Invalid'
function result(t,ref){
 const y=outcome(t)
 return '<span class="'+(y===ref?'pass':'fail')+'">'+y+(y===ref?' ✓':' ×')+'</span>'
}
function history(t,mark=true){
 return t.trace.map(s=>'<span class="turn'+(mark&&db.missing.includes(s[1])?' missing':'')+'">'+s[0]+' → '+s[1]+'</span>').join('')+'<span class="stop">'+(t.answer?'Stop':'Invalid')+'</span>'
}
function update(){
 const model=db.m[seed]
 $('score').textContent=model.scores[price].autonomous.correct+' / 144'
 $('joint').textContent=model.scores[price].autonomous.pairs+' / 72'
 $('average').textContent=(model.scores[price].exchanges/144).toFixed(2)
 $('paired').hidden=live;$('full').hidden=!live
 $('pairedTab').setAttribute('aria-pressed',!live);$('liveTab').setAttribute('aria-pressed',live)
 if(!live){
  $('counter').textContent=(ix+1)+' / 72'
  $('values').innerHTML=db.pairs[2*ix].values.split('').map((v,j)=>'<div><small>Slot '+j+'</small><b>'+v+'</b></div>').join('')
  $('twins').innerHTML=[2*ix,2*ix+1].map((i,b)=>{
   const c=db.pairs[i],t=pair(model,price,c)
   return '<section class="panel"><div class="space"><h2>Command '+(b?'B':'A')+'</h2><small>'+t.trace.length*2+' tokens</small></div><div class="turns">'+history(t)+'</div>'+
    '<div class="space metric">VMV 2.4 <strong>'+result(t,c.target)+'</strong></div><div class="space metric">Target <code>'+c.target+'</code></div>'+
    '<div class="space metric">Qwen3 Q4 <code>'+c.q4+'</code></div><div class="space metric">Qwen3 Q8 <code>'+c.q8+'</code></div>'+
    '<details><summary>Speaker rule</summary><p>Slot indices in output order</p><code>'+c.route+'</code><p>All available replies</p><code>'+c.turns.map(v=>v.join(' → ')).join(' · ')+'</code></details></section>'
  }).join('')
  $('missing').hidden=!$('twins').querySelector('.missing')
 }else{
  const g=Number($('epoch').value)
  const c=db.frames[((+$('line').value-1800)*7+g)*9+Number($('form').value)]
  if(!start)start=c.start.split('').map(Number)
  $('start').innerHTML=start.map((d,j)=>'<button aria-label="Change starting digit '+(j+1)+'" data-i="'+j+'">'+d+'</button>').join('')
  $('start').querySelectorAll('button').forEach(b=>b.onclick=()=>{start[b.dataset.i]=(start[b.dataset.i]+1)%4;update()})
  const a=episode(model,price,c,start)
  $('incoming').textContent=c.message
  $('words').innerHTML=a.effects.map((t,j)=>'<div class="space metric"><b>'+c.words[j]+'</b><div class="turns">'+history(t,false)+'</div></div>').join('')
  $('grammar').innerHTML=history(a.route)
  $('actual').innerHTML=result(a,digits(a.expected))
  $('goal').textContent=digits(a.expected)
  $('spent').textContent=2*(a.route.trace.length+sum(a.effects.map(v=>v.trace.length)))+' tokens'
  $('allG').innerHTML=model.epochs.map((v,j)=>'<button class="epoch" aria-pressed="'+(j===g)+'" data-j="'+j+'"><small>G'+j+'</small><b>'+pct(v)+'</b></button>').join('')
  $('allG').querySelectorAll('button').forEach(b=>b.onclick=()=>{$('epoch').value=b.dataset.j;update()})
 }
}
for(const s of Object.keys(db.m))$('seed').add(new Option(s,s))
for(let k=1800;k<=1807;k++)$('line').add(new Option(k,k))
for(let g=0;g<=6;g++)$('epoch').add(new Option('G'+g,g))
for(let j=0;j<9;j++)$('form').add(new Option('Form '+(j+1),j))
$('epoch').value=6
$('seed').onchange=()=>{seed=$('seed').value;update()}
$('price').onchange=()=>{price=$('price').value;update()}
$('pairedTab').onclick=()=>{live=false;update()}
$('liveTab').onclick=()=>{live=true;update()}
$('prev').onclick=()=>{ix=(ix+71)%72;update()}
$('next').onclick=()=>{ix=(ix+1)%72;update()}
$('error').onclick=()=>{const m=db.m[seed];for(let j=1;j<=72;j++){
  const n=(ix+j)%72
  if([0,1].some(i=>{const c=db.pairs[2*n+i];return outcome(pair(m,price,c))!==c.target})){ix=n;break}
 }update()}
$('line').onchange=$('form').onchange=$('restore').onclick=()=>{start=null;update()}
$('epoch').onchange=update
update()
