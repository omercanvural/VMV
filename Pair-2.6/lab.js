'use strict'
const ABC='abcdehiklmnoprst'
const $=id=>document.getElementById(id)
const vals=m=>[0,1,2,3].filter(v=>(m>>v)&1)
const fmt=m=>'{'+vals(m).join(', ')+'}'
const all=arr=>arr.reduce((a,b)=>a|b,0)
function domain(c){
 const n=ABC.indexOf(c)
 if(n<1)throw Error('Each support must be one of the 15 nonempty letters from b to t.')
 return n
}
function reader(info){
 const w=info.weights,emb=w['letters.weight'],p=w['scores.weight'],b=w['scores.bias']
 const branch=[]
 for(let l=0;l<4;l++)for(let r=0;r<4;r++){
  const z=emb[l].map((a,i)=>(a-emb[r][i])**2)
  const scores=p.map((v,i)=>b[i]+v.reduce((a,k,j)=>a+z[j]*k,0))
  for(const a of info.routes)branch.push(a[Number(scores[1]>scores[0])])
 }
 if(branch.some((v,j)=>v!==info.branch[j]))throw Error('Model check failed.')
 return {branch,word:info.word}
}
const readers=Object.fromEntries(Object.entries(MODELS).map(([k,v])=>[k,reader(v)]))
function compile(expr,model){
 const stack=[]
 const columns=[0,1,2].map(j=>Array.from({length:64},(_,i)=>(i>>[4,2,0][j])&3))
 for(let i=0;i<expr.length;i++){
  const c=expr[i],variable='XYZ'.indexOf(c)
  if(variable>=0)stack.push(columns[variable])
  else if(c==='C'){
   if(stack.length<4)throw Error('C needs four earlier expressions.')
   const f=stack.pop(),t=stack.pop(),r=stack.pop(),l=stack.pop()
   stack.push(l.map((x,k)=>model.branch[64*x+16*r[k]+4*t[k]+f[k]]))
  }else{
   const a=ABC.indexOf(c),b=ABC.indexOf(expr[++i])
   if(a<0||b<0||!stack.length)throw Error('Write a variable before each pair of lowercase roots.')
   const t=model.word[16*a+b]
   stack.push(stack.pop().map(v=>t[v]))
  }
 }
 if(stack.length!==1)throw Error('The expression must yield one result.')
 return stack[0]
}
function run(msg,model,trace=true){
 const a=msg.split('0')
 if(a.length!==2||a[1].length<3||a[1].length%2!==1)throw Error('Use one 0 delimiter, one initial letter, then pairs of letters.')
 const table=compile(a[0],model)
 const init=domain(a[1][0]),xs=a[1].slice(1)
 const diag=m=>[0,1,2,3].map(i=>m&(1<<i))
 const stack=[],loose=[],events=[]
 let peak=0,rows=diag(init),gray=init,out='',plain=''
 for(let j=0;j<xs.length;j+=2){
  const mode=xs[j],m=domain(xs[j+1])
  if(!'abc'.includes(mode))throw Error('Frame mode must be a, b or c.')
  const before=all(rows)
  const step=(s,fixed)=>{let h=0
   for(let x of vals(s))for(let y of vals(m))for(let z of fixed===null?[x]:vals(fixed))h|=1<<table[16*x+4*y+z]
   return h
  }
  if(mode==='b'){
   stack.push(rows);rows=diag(before);loose.push(gray);peak=Math.max(peak,stack.length)
  }
  const saved=mode==='c'?rows.slice():null
  if(mode==='c'){
   if(!stack.length)throw Error('A return needs an earlier save.')
   const dest=rows.map((v,k)=>step(v,1<<k))
   rows=stack.pop().map(source=>all(vals(source).map(k=>dest[k])))
   gray=step(gray,loose.pop())
  }else{
   rows=rows.map(v=>step(v,null));gray=step(gray,null)
  }
  const value=all(rows)
  out+=ABC[value];plain+=ABC[gray]
  if(trace)events.push({mode,frame:xs.slice(j,j+2),input:m,before,after:value,gray,depth:stack.length,saved:saved||rows,pop:mode==='c'})
 }
 if(stack.length)throw Error('Close every saved level with a return.')
 return {out,plain,events,peak,init}
}
const demos=[
 ['YYaaXXZXaaXhhCC0dbbcc','The reader saves an unknown digit, then tests it against its own copy. If they match, the result is 0. If they differ, the result is 1.'],
 ['','A save stores the previous digit. A return uses 3 as its input and recalls the saved digit. The second half must reproduce the first values in reverse.'],
 ['XYXaaXhhC0baeadabacat','Compare the previous result with the next input. Return 0 for a match and 1 otherwise. Some input letters allow several digits.']
]
const modes={a:'Read',b:'Save',c:'Return'}
let selection=0,record=null,stepIndex=0
function reverseWire(n){
 const raw=Array.from({length:n},(_,j)=>'bce'[(7*j+j%5)%3]).join('')
 return 'YYttZYC0'+raw[0]+[...raw.slice(1)+'b'].map(s=>'b'+s).join('')+'cl'.repeat(n)
}
function dots(m){return [0,1,2,3].map(j=>'<span class="dot '+(m>>j&1?'lit':'')+'">'+j+'</span>').join('')}
function put(id,text){$(id).textContent=text}
function showStep(){
 if(!record)return
 const n=record.events.length,t=record.events[stepIndex]
 $('step').max=n;$('step').value=stepIndex+1
 $('prev').disabled=stepIndex===0;$('next').disabled=stepIndex+1===n
 put('counter',(stepIndex+1)+' / '+n);put('mode',modes[t.mode]+'  ·  '+t.frame);put('level',t.depth)
 put('before',fmt(t.before));put('incoming',fmt(t.input))
 $('exact').innerHTML=dots(t.after);$('loose').innerHTML=dots(t.gray)
 put('msg',t.gray===t.after?'Both methods agree on this step.':'Losing the link adds '+fmt(t.gray&~t.after)+' to the possible results.')
 $('msg').className=t.gray===t.after?'':'alert'
 put('caption',t.pop?'Before this return':'After this step')
 $('grid').innerHTML=t.saved.map((mask,j)=>'<b>'+j+'</b>'+[0,1,2,3].map(k=>'<span class="'+(mask>>k&1?'on':'')+'">'+(mask>>k&1?'●':'·')+'</span>').join('')).join('')
 const left=Math.max(0,Math.min(n-9,stepIndex-4)),right=Math.min(n,left+9)
 $('trace').innerHTML=record.events.slice(left,right).map((v,j)=>'<button data-i="'+(j+left)+'" class="'+(j+left===stepIndex?'active':'')+'" aria-label="Step '+(j+left+1)+'"><small>'+(left+j+1)+'</small>'+ABC[v.after]+'</button>').join('')
 $('status').textContent=record.out===record.plain?'Identical traces':'Different traces'
}
function execute(last=true){
 try{
  const msg=$('wire').value.trim()
  if(msg.length>15000)throw Error('For messages longer than 15,000 characters, use the Python reader.')
  record=run(msg,readers[$('seed').value])
  $('error').hidden=true;$('display').hidden=false
  put('cost',record.events.length.toLocaleString());put('peak',record.peak.toLocaleString())
  put('out',record.out);put('plain',record.plain)
  if(last)stepIndex=record.events.length-1
  stepIndex=Math.min(stepIndex,record.events.length-1)
  showStep()
 }catch(e){record=null;$('error').hidden=false;$('display').hidden=true;put('error',e.message)}
}
function example(i){
 selection=i
 document.querySelectorAll('.preset').forEach((v,j)=>v.setAttribute('aria-pressed',String(i===j)))
 $('lengths').hidden=i!==1
 $('wire').value=i===1?reverseWire(+$('depth').value):demos[i][0]
 put('intro',demos[i][1]);execute()
}
document.querySelectorAll('.preset').forEach((v,j)=>v.onclick=()=>example(j))
$('depth').onchange=()=>example(1);$('seed').onchange=()=>execute(false)
$('run').onclick=()=>{put('intro','Custom VMV message. Each letter in the output represents a set of possible digits.');execute()}
$('wire').onkeydown=e=>{if(e.key==='Enter')$('run').click()}
$('prev').onclick=()=>{stepIndex--;showStep()};$('next').onclick=()=>{stepIndex++;showStep()}
$('step').oninput=e=>{stepIndex=+e.target.value-1;showStep()}
$('trace').onclick=e=>{const b=e.target.closest('button');if(b){stepIndex=+b.dataset.i;showStep()}}
$('alphabet').innerHTML=[...ABC.slice(1)].map((v,i)=>'<span><b>'+v+'</b> '+fmt(i+1)+'</span>').join('')
example(0)
