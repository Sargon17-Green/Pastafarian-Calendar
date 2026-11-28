// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Exact three-unstarted-label suffix factorization; Host QA only.
// From reverse insertion, for L=[a,b,c], a,b,c>=2, T=a+b+c:
// D2 prefix at k = C(b+c-2,b-1)-C(b+c-k,b-1), k=3..b+c+1.
// Reverse anonymous insertion weight is C(S+T-k,T-k).
// Thus F = H*sum(v_k)-sum(u_k), where H=C(b+c-2,b-1),
// v_k=C(T-k-1,a-2)*C(S+T-k,T-k), u_k=C(b+c-k,b-1)*v_k.
// Both streams have exact successive scalar ratios. No DP row.
// A singleton separates all earlier and later labels (first/last order);
// F splits at each singleton, with S=0 for subsequent segments.
// Scope: <=3 consecutive non-singleton labels, not general 47-label fit.
function threeSuite(prior,two){
"use strict";
const assert=(v,m)=>{if(!v)throw Error(m)},sum=L=>L.reduce((x,y)=>x+y,0);
const bits=x=>x===0n?0:x.toString(2).length;
const fresh=()=>({scalar:0,wide:0,terms:0,priorProducts:0,maxBits:0});
function C(n,k,s){if(k<0||k>n)return 0n;k=Math.min(k,n-k);let v=1n;for(let i=1;i<=k;i++){v=v*BigInt(n-k+i)/BigInt(i);s.scalar++;}return v;}
function mul(x,y,s){s.wide++;return x*y;}
function ratio(x,n,d,s){const z=x*BigInt(n),q=BigInt(d);assert(q>0n&&z%q===0n,"inexact ratio");s.scalar++;s.maxBits=Math.max(s.maxBits,bits(z));return z/q;}
function triple(S,L,s){
 const [a,b,c]=L,T=a+b+c,H=C(b+c-2,b-1,s);
 let d=T-3,k=3;
 let v=mul(C(d-1,a-2,s),C(S+d,d,s),s);
 let u=mul(C(b+c-3,b-1,s),v,s),V=0n,U=0n;
 for(;;){
  V+=v;U+=u;s.terms++;
  s.maxBits=Math.max(s.maxBits,bits(v),bits(u),bits(V),bits(U),bits(H));
  if(k===b+c+1)break;
  const n=(d-a+1)*d,q=(d-1)*(S+d);
  v=ratio(v,n,q,s);
  if(u!==0n)u=ratio(u,n*(c-k+1),q*(b+c-k),s);
  d--;k++;
 }
 const hv=mul(H,V,s),x=hv-U;s.maxBits=Math.max(s.maxBits,bits(hv));
 assert(x>0n,"positive");return x;
}
function count(S,L,s=fresh()){
 assert(Number.isInteger(S)&&S>=0&&L.length<=47&&L.every(r=>Number.isInteger(r)&&r>=1&&r<=123)&&S+sum(L)<=5778,"domain");
 let total=1n,block=[];
 function flush(){
  assert(block.length<=3,"unsupported non-singleton run");
  let v;if(block.length===3)v=triple(S,block,s);
  else {let t={scalar:0,wide:0,terms:0};v=two(S,block,t);for(const key of ["scalar","wide","terms"])s[key]+=t[key];}
  if(total===1n)total=v;else total=mul(total,v,s);
  block=[];S=0;
 }
 for(const r of L){if(r===1)flush();else block.push(r);}
 flush();return total;
}
function check(S,L){const stats=fresh(),old={slots:0,ops:0};const start=Date.now(),x=count(S,L,stats),ms=Date.now()-start;const y=prior.suffix(S,L,0,old);assert(x===y,"mismatch "+S+"/"+L);return {S,L,bits:bits(x),scalar:stats.scalar,wide:stats.wide,terms:stats.terms,ratioIntermediateMaxBits:stats.maxBits,forwardProducts:old.ops,ms};}
let checks=0;for(let S=0;S<=10;S++)for(let a=1;a<=8;a++)for(let b=1;b<=8;b++)for(let c=1;c<=8;c++){check(S,[a,b,c]);checks++;}
let barrierChecks=0;
for(let S=0;S<=4;S++)for(let a=1;a<=4;a++)for(let b=1;b<=4;b++)for(let c=1;c<=4;c++)for(let d=1;d<=4;d++){check(S,[a,b,1,c,d]);barrierChecks++;}
let seed=1077;function next(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n;}
for(let i=0;i<120;i++){const L=Array.from({length:3},()=>2+next(122));check(next(5779-sum(L)),L);checks++;}
const large=[check(5409,[123,123,123]),check(0,[123,123,123])];
// Profiles from completed historical exact-source AC.1 job 141087663420.
// Each S is the reachable prefix with every preceding label started once.
const profiles=[{"S":3877,"L":[98,122,105],"fullLength":4244},{"S":3732,"L":[123,119,121],"fullLength":4126},{"S":5155,"L":[123,123,123],"fullLength":5567},{"S":3311,"L":[75,117,90],"fullLength":3628},{"S":3224,"L":[118,113,36],"fullLength":3531},{"S":3559,"L":[69,122,120],"fullLength":3911}];
const actual=profiles.map(p=>({...check(p.S,p.L),fullLength:p.fullLength}));
return {checks,barrierChecks,large,actual};
}
if(typeof require!=="undefined"&&require.main===module){
 const fs=require("fs"),path=require("path"),read=f=>fs.readFileSync(path.join(__dirname,f),"utf8");
 const prior=new Function(read("sm83_v32_shared_prefix_qa.js")+"\nreturn optimizedSuite(true);")();
 const two=new Function(read("sm83_v32_closed_ring_qa.js")+"\nreturn closed;")();
 console.log("HOST_V32_THREE_FACTOR="+JSON.stringify(threeSuite(prior,two)));
}
