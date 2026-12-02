#!/usr/bin/env node
'use strict';
// Independent bounded source model; no converter imports or calls.
function verifyBoundary(old,disp) {
  const insist=(x,msg)=>{if(!x)throw Error(msg)};
  const same=(a,b,msg)=>insist(JSON.stringify(a)===JSON.stringify(b),msg);
  const M=(1n<<127n)-1n,F=-15055671, MAX=5778;
  const save=x=>(x-1n)%M+1n, sum=a=>a.reduce((s,x)=>s+x,0n);
  const tag=d=>2n*BigInt(Math.abs(d-F))+(d>=F?1n:0n);
  const st=[null,[17n,29n,43n,71n,101n]];
  for(let i=2;i<=46;i++){const [a,b,c,d,e]=st[i-1];st.push([save(a*a+3n*b+BigInt(i)),save(b*b+5n*c+a),save(c*c+7n*d+b),save(d*d+11n*e+c),save(e*e+13n*a+d)])}
  const primes=[3n,5n,7n,11n,13n,17n,19n,23n,29n,31n,37n,41n,43n,47n];
  // Factoradic permutation, not an imported production permutation table.
  function order(n){let r=Number((n-1n)%720n),a=[0,1,2,3,4,5],o=[];for(const block of [120,24,6,2,1,1]){const k=Math.floor(r/block);r%=block;o.push(a.splice(k,1)[0])}return o}
  function sauce(c,t) {
    const a=tag(c),b=tag(t),d=BigInt(Math.abs(c-t)+1),l=a+b,s=t<c?1n:t===c?2n:3n;
    const drops=new Map();
    for(let i=1;i<=7;i++){const k=BigInt(i);let x=save(a+(2n*k+1n)*b+(3n*k+1n)*d+(4n*k+2n)*l+(4n*k+4n)*s+sum(st[i]));for(let j=0;j<7;j++)x=save(x*x+3n*x+st[i][j%5]+BigInt(j+1));drops.set(1-i,x)}
    let bowls=[17n,19n,23n,29n,31n,37n].map((p,i)=>{const n=a+b*BigInt(i+1)+d+l+s+p*p;return save(n*n+BigInt(i+1))});
    let o=[];
    for(let i=1;i<=46;i++){const z=st[i],p=drops.get(i-1),q=drops.get(i-3),r=drops.get(i-7);let x=save(z[0]*a+z[1]*b+z[2]*d+z[3]*l+z[4]*s+p+3n*q+5n*r+BigInt(i));
      for(let j=0;j<11;j++)x=save(x*x+primes[j]*x+primes[j+1]*p+primes[j+2]*q+primes[j+3]*r+z[j%5]);
      drops.set(i,x);o=order(x);const before=bowls;bowls=Array(6);
      for(let j=0;j<6;j++){const k=o[j],prev=before[o[(j+5)%6]],next=before[o[(j+1)%6]],pour=j<3?save(x*x+z[j]*before[k]+BigInt((3+2*j)*i)):0n;const y=before[k]+2n*prev+3n*next+pour+x+z[j%5];bowls[k]=save(y*y+5n*prev*next+BigInt(i*(j+1)))}
    }
    const latch=o.slice();
    for(let i=1;i<=12;i++){const before=bowls,n=save(sum(before)+149n*BigInt(i));o=order(n);bowls=Array(6);for(let j=0;j<6;j++){const k=o[j],p=before[o[(j+5)%6]],q=before[o[(j+1)%6]],y=before[k]+3n*p+5n*q+n+BigInt(i+(j+1)**2);bowls[k]=save(y*y+7n*p*q)}}
    return {bowls,latch}
  }
  let calls=0;
  function choose(c,t,seal,n){
    insist(Number.isSafeInteger(n)&&n>0,"invalid choice domain");insist(++calls<=400,"bounded model call ceiling");
    const {bowls,latch}=sauce(c,t),k=BigInt(seal),N=BigInt(n);
    const q=save((bowls[0]+k+181n)**2n+179n*bowls[latch[(latch.indexOf(0)+1)%6]]+k);
    const direction=save((q+k+194n)**2n+193n*q+197n*bowls[5]);
    const limit=M/N*N,accepted=q<=limit?q:direction%2n===1n?1n:limit;
    return {first_answer:String(q),direction_number:String(direction),acceptance_limit:String(limit),accepted:String(accepted),rank:Number((accepted-1n)%N+1n),choices:n,last_drop_order:latch.map(i=>i+1),final_bowls:bowls.map(String)}
  }
  const G=new Map([[0,F]]),W={};let lo=0,hi=0;
  function expand(min,max){
    while(G.get(lo)>=min){insist(lo>-300,"left limit");const i=--lo,w=choose(F,F+i,1,922),gap=w.rank+41;G.set(i,G.get(i+1)-gap);W[i]={question_day:F+i,gap,gate:G.get(i),...w}}
    while(G.get(hi)<=max){insist(hi<300,"right limit");const i=++hi,w=choose(F,F+i,1,922),gap=w.rank+41;G.set(i,G.get(i-1)+gap);W[i]={question_day:F+i,gap,gate:G.get(i),...w}}
  }
  const byLength=(a,b)=>a.length-b.length||a.open_gate-b.open_gate;
  function row(i,j){return {length:G.get(j)-G.get(i),open_gate:G.get(i),open_index:i,close_index:j,close_gate:G.get(j)}}
  function anchor(c){expand(c-MAX,c+MAX);const rows=[];for(let i=lo;i<=hi;i++)for(let j=i+6;j<=hi;j++)if(G.get(i)<c&&c<=G.get(j)&&G.get(j)-G.get(i)>=252&&G.get(j)-G.get(i)<=MAX)rows.push(row(i,j));rows.sort(byLength);const w=choose(c,c,10,rows.length);return {rows,choice:w,selected:rows[w.rank-1]}}
  function neighbor(c,known,dir){const at=dir===1?known.close_index:known.open_index;const day=G.get(at);expand(day-MAX,day+MAX);const rows=[];for(let i=lo;i<=hi;i++){const a=dir===1?at:i,b=dir===1?i:at;if(b-a>=6&&G.get(b)-G.get(a)>=252&&G.get(b)-G.get(a)<=MAX)rows.push(row(a,b))}rows.sort(byLength);const w=choose(c,day,dir===1?11:12,rows.length);return {rows,choice:w,selected:rows[w.rank-1]}}
  insist(old.authority.sha256==="0add0726ef80f160f73594eba50c246c0bdeb0a5f613e14b6baa23e2f5321aae","authority");
  const a0=anchor(F);
  same(Object.fromEntries([...G]),old.gates,"foundation gates");
  for(const [i,w] of Object.entries(old.gate_witnesses))same(W[i],w,"gate witness "+i);
  same(a0.rows,old.candidates,"foundation candidates");
  same(a0.choice,old.year_selection,"foundation selection");
  same({open_index:a0.selected.open_index,close_index:a0.selected.close_index,first_target_day:a0.selected.open_gate+1,last_target_day:a0.selected.close_gate,days:a0.selected.length},old.selected,"foundation bounds");
  const records=[],known=new Map();
  for(const c of [...new Set(disp.reconciled.records.map(x=>x.c))].sort((a,b)=>a-b)){
    const a=c===F?a0:anchor(c),p=neighbor(c,a.selected,-1),n=neighbor(c,a.selected,1);
    insist(p.selected.close_gate===a.selected.open_gate&&a.selected.close_gate===n.selected.open_gate,"continuity");
    for(const [Y,v] of [[4999,p],[5000,a],[5001,n]]){const r={c,Y,first:v.selected.open_gate+1,last:v.selected.close_gate,days:v.selected.length,candidates:v.rows,selection:v.choice,open_index:v.selected.open_index,close_index:v.selected.close_index};known.set(c+":"+Y,r);records.push(r)}
  }
  const comparisons=disp.reconciled.records.map(x=>{const b=known.get(x.c+":"+x.fields[0]);insist(b&&x.t>=b.first&&x.t<=b.last,"Ada year mismatch "+JSON.stringify(x));return {source:x.source,c:x.c,t:x.t,observed_year:x.fields[0],first:b.first,last:b.last,match:true}});
  const gates=Object.fromEntries([...G].sort((a,b)=>a[0]-b[0]));
  return {schema:"SOAK_V315_SCROLL_BOUNDARY_ADJACENT_YEAR_AUDIT/1",authority:{...old.authority,bytes_rehashed_in_current_session:true},evidence_class:"SOURCE_MODEL_AND_ARCHIVED_NATIVE_YEAR_FIELD_COMPARISON",original_v273_match:{gates:Object.keys(old.gates).length,gate_witnesses:Object.keys(old.gate_witnesses).length,candidates:a0.rows.length,rank:a0.choice.rank,all_witness_fields_exact:true},gate_calls:Object.keys(W).length,model_sauce_calls:calls,gates,gate_witnesses:W,boundaries:records,archived_ada_year_field_comparisons:comparisons,archive_year_fields_matched:comparisons.length,limits:{model_max_sauce_calls:400,gate_ordinal_abs_max:300,only_years:[4999,5000,5001],calculation_days:4},native_date_calls:0,whole_year_credit:0,admitted_engines:0,independent_engine_credit:0,STOP_NEW_NATIVE_SOAK_DISPATCH:true};
}
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==6)throw Error('usage: node v315_boundary_audit.cjs AUTHORITY V273_JSON V206_JSON OUTPUT');
const [authority,v273,v206,out]=process.argv.slice(2);const raw=fs.readFileSync(authority);const old=JSON.parse(fs.readFileSync(v273));if(raw.length!==old.authority.bytes||crypto.createHash('sha256').update(raw).digest('hex')!==old.authority.sha256)throw Error('authority bytes mismatch');const result=verifyBoundary(old,JSON.parse(fs.readFileSync(v206)));fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n');console.log('V315_BOUNDARY_PASS boundaries='+result.boundaries.length+' archived_year_fields='+result.archive_year_fields_matched+' new_F=0');
