'use strict'
const $=id=>document.getElementById(id),symbols=db.alphabet,ops=Array.from({length:21},(_,i)=>i+4)
let index=0,mode='seen',state,active,teacher,trial,model,oldKey=''
const unpack=s=>new Float32Array(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer)
const digits=a=>a.join(''),nums=t=>t.split('').map(Number),spell=a=>a.map(i=>symbols[i]).join('')
const pick=a=>a.indexOf(Math.max(...a))
function soft(z){
 const top=Math.max(...z),e=z.map(x=>Math.exp(x-top)),d=e.reduce((a,b)=>a+b)
 return e.map(x=>x/d)
}
function infer(x,s){
 const p=model,n=x.length,tail=x[n-1]
 return s.map((d,i)=>{
  const z=x.map((w,j)=>p.base[i*6+j]+p.len[n*36+i*6+j]+p.gate[tail*36+i*6+j])
  const a=soft(z),out=[0,0,0,0]
  x.forEach((w,j)=>{
   const q=soft(out.map((_,v)=>p.action[16*w+4*d+v]))
   for(let k=0;k<4;k++)out[k]+=a[j]*q[k]
  })
  return pick(out)
 })
}
function act(A,w,d){
 const i=16*w+4*d
 return pick(A.subarray(i,i+4))
}
function frame(text,focus,w){
 return text.match(/[a-zA-Z]|[0-9]{3}/g).map(t=>t===focus?w:symbols.indexOf(t))
}
function positions(text,focus,s){
 const ys=ops.map(w=>infer(frame(text,focus,w),s))
 return s.map((d,i)=>ys.some(y=>y[i]!==ys[0][i]))
}
function evidence(focus,text,s,out){
 const seen=[null,null,null,null]
 if(text)positions(text,focus,nums(s)).forEach((v,i)=>{if(v)seen[Number(s[i])]=Number(out[i])})
 return seen
}
const slots=a=>[0,1,2,3].filter(i=>a[i]===null)
function question(a){
 const m=slots(a)
 if(!m.length)return ''
 if(m.length===3)return a.findIndex(x=>x!==null)+'6'
 return digits(m.slice(0,2))+'4'
}
function turn(a,q,respond){
 const ix=q.endsWith('6')?[0,1,2,3].filter(i=>i!==Number(q[0])):nums(q.slice(0,-1))
 const ans=respond(ix)
 ix.forEach((v,i)=>a[v]=ans[i])
 return digits(ans)
}
function search(goal){
 let frontier=[[[0,1,2,3],[]]],work=0
 const seen=new Set(),ck=[]
 for(let i=0;i<4;i++)for(let j=0;j<i;j++)if(goal[i]!==goal[j])ck.push([j,i])
 for(let depth=0;depth<4;depth++){
  const next=[]
  work+=frontier.length*ops.length
  let match
  for(const [vec,path]of frontier)for(const op of ops){
   const y=vec.map(d=>act(model.action,op,d))
   if(!match&&y.every((v,i)=>v===goal[i]))match=[...path,op]
   if(ck.some(([i,j])=>y[i]===y[j]))continue
   const id=((y[0]*4+y[1])*4+y[2])*4+y[3]
   if(!seen.has(id)){seen.add(id);next.push([y,[...path,op]])}
  }
  if(match)return [match,work]
  frontier=next
 }
 throw Error('No sequence found')
}
function run(focus,phrase,start,path){
 const s=nums(start),mask=positions(phrase,focus,s)
 const x=s.map((d,j)=>mask[j]?path.slice(0,-1).reduce((v,w)=>act(model.action,w,v),d):d)
 return digits(infer(frame(phrase,focus,path.at(-1)),x))
}
function select(k,tag,ix){
 const line=db.lines[k],rd=line.readers[tag],id=k+'-'+tag
 if(oldKey!==id){
  oldKey=id
  model=Object.fromEntries(Object.entries(rd.tensors).map(([key,data])=>[key,unpack(data)]))
  teacher=unpack(line.actions)
 }
 trial=rd.rows[ix]
 const word=line.focus[ix]
 active=indices=>indices.map(d=>act(teacher,word,d))
}
function reset(){
 select($('line').value,$('reader').value,index)
 const [focus,text,s,out]=trial
 state={seen:mode==='seen'?evidence(focus,text,s,out):evidence(focus),rounds:[],path:null}
 $('word').textContent=focus
 $('counter').textContent=(index+1)+' / 235'
 $('example').hidden=mode!=='seen'
 $('empty').hidden=mode==='seen'
 $('phrase').textContent=text
 $('start').textContent=s
 $('end').textContent=out
 $('checks').hidden=true
 $('outcome').hidden=false
 $('log').replaceChildren()
 $('seen').setAttribute('aria-pressed',mode==='seen')
 $('cold').setAttribute('aria-pressed',mode==='cold')
 paint()
}
function paint(){
 const q=question(state.seen)
 $('ask').textContent=q?'Ask '+q+'  →':'Build sequence  →'
 $('ask').hidden=!!state.path
 $('note').textContent=q?'Request the output for '+(q.endsWith('6')?'every digit except '+q[0]:q.slice(0,-1).split('').join(' and '))+'.':(state.path?'All four inputs accounted for.':'The example covers all four inputs.')
 $('known').replaceChildren()
 state.seen.forEach((y,i)=>{
  const b=document.createElement('div')
  b.className=y===null?'unknown':''
  b.innerHTML='<small>Input '+i+'</small><b>'+(y===null?'?':y)+'</b>'
  $('known').appendChild(b)
 })
 $('score').textContent=state.rounds.length+' exchange'+(state.rounds.length===1?'':'s')+' · '+2*state.rounds.length+' payload tokens'
}
function ask(){
 const q=question(state.seen)
 if(q){
  const a=turn(state.seen,q,active)
  state.rounds.push([q,a])
  const node=document.createElement('div')
  node.className='exchange'
  node.innerHTML='<span>Reader <b>'+q+'</b></span><span>Speaker <b>'+a+'</b></span>'
  $('log').appendChild(node)
 }
 if(!question(state.seen)){
  const [path,work]=search(state.seen)
  state.path=path
  $('steps').textContent=path.map(i=>symbols[i]).join(' → ')
  $('count').textContent=work.toLocaleString('en-US')+' candidate sequences tested'
  $('outcome').hidden=true
  $('checks').hidden=false
  $('tests').replaceChildren()
  let hits=0
  for(const [text,s,ref]of trial[6]){
   const got=run(trial[0],text,s,path),pass=got===ref
   hits+=Number(pass)
   const tr=document.createElement('tr')
   for(const v of [text,s,got,pass?'✓':ref]){let td=document.createElement('td');td.textContent=v;tr.appendChild(td)}
   $('tests').appendChild(tr)
  }
  $('hits').textContent=hits+' / 4 exact'
 }
 paint()
}
for(const k of Object.keys(db.lines))$('line').add(new Option(k,k))
for(const [id,label]of Object.entries({v17:'1.7',v18:'1.8',G0:'1.9 · G0',G1:'1.9 · G1',G2:'1.9 · G2',G3:'1.9 · G3',G4:'1.9 · G4',G5:'1.9 · G5',V2:'2.0',B6:'2.0 · B6'}))$('reader').add(new Option(label,id))
$('line').onchange=$('reader').onchange=reset
for(const id of ['seen','cold'])$(id).onclick=()=>{mode=id;reset()}
$('next').onclick=()=>{index=(index+1)%235;reset()}
$('prev').onclick=()=>{index=(index+234)%235;reset()}
$('restart').onclick=reset
$('ask').onclick=ask
reset()
