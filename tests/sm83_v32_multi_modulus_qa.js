// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፈተና፡ ብዝኃ፡ መጠናት፡ ወዕቃቤ፡ ተረፋት።
'use strict';
const ok=x=>{if(!x)throw Error('E_QA')};
const gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
const mod=(a,m)=>(a%m+m)%m;
const prime=n=>{if(n<2)return false;for(let d=2;d*d<=n;d++)if(n%d===0)return false;return true};
const pow2=(e,d)=>{let a=2%d,r=1%d;while(e){if(e%2)r=r*a%d;a=a*a%d;e=Math.floor(e/2)}return r};
const SETS={three:[10771,10781,10789],four:[8069,8081,8087,8089],five:[6451,6469,6473,6481,6491]};
function certify(es){
 let product=1n,units=0;const ms=es.map(e=>(1n<<BigInt(e))-1n);
 for(let i=0;i<es.length;i++){
  ok(prime(es[i])&&es[i]>2889);
  for(let j=0;j<i;j++)ok(gcd(ms[i],ms[j])===1n);
  for(let d=1;d<=5778;d++){ok(gcd((pow2(es[i],d)+d-1)%d,d)===1);units++}
  product*=ms[i];
 }
 ok(product>48n**5778n);return {ms,product,units};
}
function inverse(a,m){let r=m,s=mod(a,m),x=0n,y=1n;while(s){let q=r/s;[r,s]=[s,r-q*s];[x,y]=[y,x-q*y]}ok(r===1n);return mod(x,m)}
function crt(rs,ms){let x=0n,P=1n;for(let i=0;i<rs.length;i++){let m=ms[i];ok(rs[i]>=0n&&rs[i]<m);x+=P*mod((rs[i]-x)*inverse(P,m),m);P*=m;ok(x>=0n&&x<P);for(let j=0;j<=i;j++)ok(x%ms[j]===rs[j])}return x}
function profile(seed,sweep,es){
 const {ms,product,units}=certify(es),L=[...Array(46).fill(123),120],N=seed(0,L).N,rows=[],rs=[];
 let saved=0,peak=0,peakGeneral=0;
 for(let i=0;i<es.length;i++){
  const bits=es[i],W=Math.ceil(bits/8),{N:r,...v}=sweep(0,L,bits);
  ok(r===N%ms[i]);rs.push(r);
  // አንብር፡ ተረፋት፡ ዘቀድሙ፡ በልክዓ፡ መጠኖሙ።
  const phase=v.memory-W+saved;
  peak=Math.max(peak,phase);peakGeneral=Math.max(peakGeneral,phase+W+22);
  rows.push({bits,W,phase,phaseGeneral:phase+W+22,...v});saved+=W;
 }
 ok(crt(rs,ms)===N);
 const total={};for(const k of ['cells','read','write','metaR','metaW','idealT','LD','fallback1','fallback2'])total[k]=rows.reduce((s,r)=>s+r[k],0);
 return {es,units,productBits:product.toString(2).length,Nbits:N.toString(2).length,exactCRT:true,peak,peakGeneral,saved,rows,total,
 scope:'COUNT_PHASE_MODEL_ONLY; GENERAL_MEMORY_ESTIMATE; CRT_SCRATCH_AND_RUNTIME_NOT_MODELED; NO_NATIVE'};
}
function suite(seed,sweep,key){ok(Object.hasOwn(SETS,key));return profile(seed,sweep,SETS[key])}
if(require.main===module){const key=process.argv[2]||'three';console.log('HOST_V32_MULTI_MODULUS='+JSON.stringify(suite(require('./sm83_v32_diagonal_qa.js').seed,require('./sm83_v32_pair_diagonal_qa.js').sweep,key)))}
module.exports={suite,certify,crt,SETS};
