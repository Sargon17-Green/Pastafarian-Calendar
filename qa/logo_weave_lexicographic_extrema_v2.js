'use strict';
// PC-BRANCH-LOGO-IDO. QA; ne produkta kodo.
// La minimuma o maximuma restanta vorto ne bezonas kalkular singla bloki.
// La duala nombro kalkulas la sama kombinatoriala transformo inverse,
// de la unesma etiketo til la lasta; oraklo literala por mikra vektori.
const {countResidual:count}=require('./logo_weave_residual_rolling_count_v1.js');
const {literal}=require('./logo_weave_lexicographic_rank_v1.js');
const ANCHOR=[115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,97,115,96,107,61,106,115,119,39,84,103,115,107,55,119,97,50,122,110,81,54,101,83,88,40,25,77,98,122,105];
function total(v){return v.reduce((a,b)=>a+b,0);}
function check(v){if(!Array.isArray(v)||!v.length||v.length>47||v.some(x=>!Number.isInteger(x)||x<1||x>123))throw Error('vektoro nevalida');}
function dual(rem,opened){
  let c=0;while(c<rem.length&&!rem[c])c++;
  if(c===rem.length)return 1n;
  let L=total(rem),w=Array(L+1).fill(1n);
  for(let i=c;i<rem.length-1;i++){
    const r=rem[i],S=L-r,d=i>=opened?2:1,n=Array(S+1).fill(0n);
    if(d===2&&r===1){for(let t=1;t<=S;t++)n[t]=w[1];}
    else{
      let b=1n,sum=0n;
      for(let t=1;t<=S;t++){
        sum+=b*w[r+t-1];n[t]=sum;
        b=b*BigInt(r+t-d)/BigInt(t);
      }
    }
    w=n;L=S;
  }
  return w[rem.at(-1)];
}
function choices(r,o){const c=r.findIndex(n=>n>0);return r.map((n,j)=>j).filter(j=>r[j]>0&&j<=o&&(r[j]>1||j===c));}
function move(r,o,j){r[j]--;return Math.max(o,j+1);}
function suffix(r,o,max){r=r.slice();const w=[];for(let i=total(r);i>0;i--){const c=choices(r,o),j=max?c.at(-1):c[0];w.push(j);o=move(r,o,j);}return w;}
function fastRank(v,w){
  check(v);
  let r=v.slice(),o=0,lo=0,hi=0;
  if(!Array.isArray(w)||w.length!==total(v))throw Error('longeso nevalida');
  for(let p=0;p<w.length;p++){
    const c=choices(r,o),j=w[p];
    if(!c.includes(j))throw Error('vorto nevalida');
    if(j!==c[0])lo=p+1;
    if(j!==c.at(-1))hi=p+1;
    o=move(r,o,j);
  }
  const end=Math.min(lo,hi);
  r=v.slice();o=0;let q=1n;
  for(let p=0;p<end;p++){
    for(const j of choices(r,o)){
      if(j===w[p])break;
      r[j]--;q+=count(r,Math.max(o,j+1));r[j]++;
    }
    o=move(r,o,w[p]);
  }
  return hi<lo?q+count(r,o)-1n:q;
}
function fastUnrank(v,q){
  check(v);
  let r=v.slice(),o=0,w=[],n=count(r,o),L=total(v);
  if(typeof q!=='bigint'||q<1n||q>n)throw Error('rango nevalida');
  while(w.length<L){
    if(q===1n||q===n)return w.concat(suffix(r,o,q!==1n));
    const cs=choices(r,o);let found=false;
    for(const j of cs){
      r[j]--;const oo=Math.max(o,j+1),b=cs.length===1?n:count(r,oo);
      if(q<=b){w.push(j);o=oo;n=b;found=true;break;}
      r[j]++;q-=b;
    }
    if(!found)throw Error('bloko mankanta');
  }
  return w;
}
function eq(a,b){return a.length===b.length&&a.every((x,i)=>x===b[i]);}
function selftest(){
  let vectors=0,words=0,states=0;
  function test(v){
    const list=literal(v);
    if(dual(v,0)!==BigInt(list.length)||count(v,0)!==BigInt(list.length))throw Error('nombro');
    for(let i=0;i<list.length;i++){
      const q=BigInt(i+1);
      if(fastRank(v,list[i])!==q||!eq(fastUnrank(v,q),list[i]))throw Error('rango');
      let t=v.slice(),o=0;
      for(const j of list[i]){
        if(dual(t,o)!==count(t,o))throw Error('duala nombro');
        states++;o=move(t,o,j);
      }
      words++;
    }
    vectors++;
  }
  function gen(v,k,m){if(k===0){test(v);return;}for(let i=1;i<=m;i++)gen([...v,i],k-1,m);}
  for(let k=1;k<=3;k++)gen([],k,3);gen([],4,2);test([3,3]);
  return {vectors,words,states};
}
function anchorTest(){
  const v=ANCHOR.slice();if(v.length!==45||total(v)!==4244)throw Error('ankro');
  const r=v.slice();r[0]-=2;
  const q=dual(r,1),n=dual(v,0);
  if(q!==count(r,1)||n!==count(v,0)||q<1n||q>=n)throw Error('ankro nombro');
  const w0=[0,0,...suffix(r,1,true)];
  const s=v.slice();s[0]--;s[1]--;
  const w1=[0,1,...suffix(s,2,false)];
  if(fastRank(v,w0)!==q||fastRank(v,w1)!==q+1n||!eq(fastUnrank(v,q),w0)||!eq(fastUnrank(v,q+1n),w1))throw Error('ankro rango');
  return {K:v.length,L:total(v),totalDigits:n.toString().length,rankDigits:q.toString().length,rank:q.toString(),nextRank:(q+1n).toString(),total:n.toString(),boundary:'PASS'};
}
if(require.main===module){
  console.log(JSON.stringify(selftest()));
  if(process.argv.includes('--anchor'))console.log(JSON.stringify(anchorTest()));
}
module.exports={dual,fastRank,fastUnrank,selftest,anchorTest};
