const $=id=>document.getElementById(id)
const fmt=x=>x.toLocaleString('en-US'),pct=x=>(x*100).toFixed(2)+'%'
let line=1800,ix=0,state=[3,3,3,3,3,3],mode='free'
const view=()=>db.lines[line]
const models={}
function net(){
 if(!models[line]){
  const m={}
  for(const [k,v]of Object.entries(view().tensors))m[k]=new Float32Array(Uint8Array.from(atob(v),c=>c.charCodeAt(0)).buffer)
  models[line]=m
 }
 return models[line]
}
function soft(logits){
 const peak=Math.max(...logits),v=logits.map(x=>Math.exp(x-peak)),den=v.reduce((a,b)=>a+b)
 return v.map(x=>x/den)
}
function infer(x,s,index){
 const p=net(),n=x.length,tail=x[n-1]
 return s.map((digit,i)=>{
  const z=x.map((w,j)=>p.base[i*6+j]+p.len[n*36+i*6+j]+p.gate[tail*36+i*6+j])
  const a=soft(z),out=[0,0,0,0]
  x.forEach((w,j)=>{
   const q=soft(out.map((_,d)=>p.action[16*w+4*digit+d]))
   for(let k=0;k<4;k++)out[k]+=a[j]*q[k]
  })
  return out.indexOf(Math.max(...out))
 })
}
function generate(atoms){
 const ops=[[0,1,2,3]],paths=[''],seen=new Set(['0123'])
 for(let i=0;i<ops.length;i++)atoms.forEach((a,j)=>{
  const row=ops[i].map(k=>a[k]),key=row.join('')
  if(!seen.has(key)){seen.add(key);ops.push(row);paths.push(paths[i]+'ABC'[j])}
 })
 if(ops.length!==256)throw Error('Primitive coverage failed')
 return {ops,paths}
}
const ids=new Map(db.alpha.map((x,i)=>[x,i]))
function atoms(){
 return view().slots.map(slot=>[0,1,2,3].map(j=>{
  const p=net().action.slice(16*slot+4*j,16*slot+4*j+4)
  return p.indexOf(Math.max(...p))
 }))
}
const words=[...db.alpha.slice(4,25),...db.alpha.slice(33)]
const tokens=text=>text.match(/[A-Za-z]|[0-9]{3}/g)
function sheetMap(header){
 const alias=new Map(words.map((w,i)=>[w,Number(header.slice(i*3,i*3+3))]))
 const rules={}
 for(let i=768;i<header.length;i+=6){
  let z=Number(header.slice(i+1,i+6)),r=[]
  for(let j=0;j<6;j++){r.unshift(z%6);z=Math.floor(z/6)}
  rules[(1+Math.max(...r))+header[i]]=r
 }
 return t=>{
  const v=tokens(t),tag=alias.has(v[v.length-1])?'0':v.pop()
  return rules[v.length+tag].map(i=>alias.get(v[i]))
 }
}
let routes=[[0]]
for(let k=0;k<5;k++)routes=routes.flatMap(r=>Array.from({length:Math.max(...r)+2},(_,j)=>r.concat(j)))
routes.sort((a,b)=>Math.max(...a)-Math.max(...b))
function unpack(txt){
 let x=BigInt(txt)
 for(const r of routes){
  const n=Math.max(...r)+1,space=256n**BigInt(n)
  if(x<space){
   const a=[]
   for(let i=0;i<n;i++){a.unshift(Number(x%256n));x/=256n}
   return r.map(j=>a[j])
  }
  x-=space
 }
 throw Error('Invalid message')
}
let oldCore,newCore,decode
function predict(idx,s){
 const w=view().setup[mode].body[idx],p=(mode==='extended'?view().extra:db.packed)[idx]
 const target=(mode==='extended'?view().extraTruth:db.truth)[idx].map((r,j)=>r[s[j]]).join('')
 const native=infer(tokens(w).map(x=>ids.get(x)),s).join('')
 const help=decode(w).map((x,j)=>oldCore.ops[x][s[j]]).join('')
 const newcomer=unpack(p).map((x,j)=>newCore.ops[x][s[j]]).join('')
 return [target,native,help,newcomer]
}
function example(){
 const b=view().setup[mode].body,w=b[ix],extra=mode==='extended'
 $('index').textContent='Example '+(ix+1)+' / '+b.length
 $('msg').textContent=w
 $('before').textContent=extra?'New repetition pattern':'2.0 spelling · '+view().original[ix]
 $('packed').textContent=(extra?view().extra:db.packed)[ix]
 $('digits').replaceChildren(...state.map((x,j)=>{
  const a=document.createElement('button');a.className='digit';a.textContent=x
  a.setAttribute('aria-label','Digit '+(j+1)+', now '+x)
  a.onclick=()=>{state[j]=(x+1)%4;example();$('digits').children[j].focus()}
  return a
 }))
 const vals=predict(ix,state)
 ;['truth','old','help','new'].forEach((id,j)=>{
  const a=$(id);a.textContent=vals[j];a.className=j===0?'':vals[j]===vals[0]?'good':'bad'
  a.setAttribute('aria-label',(j===0?'Expected ':vals[j]===vals[0]?'Correct ':'Incorrect ')+vals[j])
 })
 $('recipes').textContent=decode(w).map(i=>oldCore.paths[i]||'empty').join(' · ')
}
function cost(){
 const n=Math.round(10**(Number($('num').value)/100)),v=db.stats[mode],k=v.body/v.commands
 const packed=mode==='extended'?14806/4032:2836/756
 $('length').textContent=fmt(n)+' total'
 const c=[['Packed number',packed],['Spelling + full sheet',k+v.header/n],['Spelling + update',k+v.delta/n]]
 $('prices').innerHTML=c.map(([t,p])=>'<div class="pair"><span>'+t+'</span><b>'+p.toFixed(3)+'</b></div>').join('')
 $('tips').textContent='A full sheet costs '+v.header+' tokens. An update averages '+v.delta.toFixed(1)+' and needs the matching 2.0 base sheet. Counts use isolated o200k_base strings and exclude framing.'
}
function render(){
 const a=atoms(),d=db.stats[mode]
 oldCore=generate(a);newCore=generate(view().new);decode=sheetMap(view().setup[mode].header)
 document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===mode))
 $('atoms').innerHTML=a.map((v,i)=>'<div class="atom"><span>'+('ABC'[i])+' · <code>'+db.alpha[view().slots[i]]+'</code></span><b class="mono">'+v.join('')+'</b><small>'+['Cycle','Swap 0 and 1','Map 3 to 2'][i]+'</small></div>').join('')
 $('about').textContent={free:'Senders could change vocabulary and syntax. Trial learners helped choose fast, compact variants.',guard:'Edits needed at least 96% development accuracy on every earlier reader in that lineage.',extended:'After evolution, each free dialect gained six new repetition patterns. No legacy reader had practiced them.'}[mode]
 $('main').textContent=pct(d.older)
 $('rates').innerHTML=[['Archived 1.9 readers',d.g1],['Archived 2.0 readers',d.older],['Earlier 2.1 generations',d.gate],['2.0 with interpreter',1]].map(([name,x])=>'<div class="bar"><div class="spread"><span>'+name+'</span><b>'+pct(x)+'</b></div><div class="track"><i style="width:'+100*x+'%;background:'+(x<.95?'#cc6239':'#006f5b')+'"></i></div></div>').join('')
 $('insight').textContent=mode==='extended'?'The new patterns were selected separately after six handoffs. The interpreter receives routing rules for these forms.':fmt(d.changed*8)+' of 6,048 test messages changed spelling. '+(mode==='free'?'Word order changed in every lineage.':'No grammar changes survived selection.')
 $('sample').textContent='Each reader faced '+fmt(16*d.commands)+' tests. The first three rows use the original inference path. The last uses an extra interpreter with the current definition sheet.'
 cost();example()
}
$('line').innerHTML=Object.keys(db.lines).map(k=>'<option>'+k+'</option>').join('')
$('line').onchange=()=>{line=Number($('line').value);render()}
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;ix=0;render()})
$('next').onclick=()=>{ix=(ix+1)%view().setup[mode].body.length;example()}
$('reset').onclick=()=>{ix=0;state.fill(3);example()}
$('num').oninput=cost
render()
