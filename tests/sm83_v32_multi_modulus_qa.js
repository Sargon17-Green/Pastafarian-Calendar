// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፈተና፡ ብዝኃ፡ መጠናት፡ ወዕቃቤ፡ ተረፋት።
'use strict';
const ok=x=>{if(!x)throw Error('E_QA')};
const gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
const mod=(a,m)=>(a%m+m)%m;
const prime=n=>{if(n<2)return false;for(let d=2;d*d<=n;d++)if(n%d===0)return false;return true};
const pow2=(e,d)=>{let a=2%d,r=1%d;while(e){if(e%2)r=r*a%d;a=a*a%d;e=Math.floor(e/2)}return r};
const SETS={three:[10771,10781,10789],four:[8069,8081,8087,8089],five:[6451,6469,6473,6481,6491],fourTight:[7927,7949,7993,8009]};
/*
 * የላይኛ ወሰን፡ 47 መለያዎች፣ ድምር 5778።
 * የሁሉ የተቆጠሩ ልውጦች ቁጥር በተመጣጠነ ስርጭት ይበልጣል፤
 * 5778 = 44×123 + 3×122። ሕጋዊ ቃላት ከሁሉ ልውጦች ክፍል ናቸው።
 */
function choose(n,k){k=Math.min(k,n-k);let z=1n;for(let i=1;i<=k;i++)z=z*BigInt(n-k+i)/BigInt(i);return z}
function maximumMultisetBound(){
 let remaining=5778,bound=1n;
 for(let i=0;i<44;i++){bound*=choose(remaining,123);remaining-=123}
 for(let i=0;i<2;i++){bound*=choose(remaining,122);remaining-=122}
 ok(remaining===122,'የተመጣጠነ ወሰን');
 return bound;
}
const MAX_WORDS_BOUND=maximumMultisetBound();
ok(MAX_WORDS_BOUND.toString(2).length===31877,'የላይኛ ወሰን ስፋት');
function certify(es){
 let product=1n,units=0;const ms=es.map(e=>(1n<<BigInt(e))-1n);
 for(let i=0;i<es.length;i++){
  ok(prime(es[i])&&es[i]>2889);
  for(let j=0;j<i;j++)ok(gcd(ms[i],ms[j])===1n);
  for(let d=1;d<=5778;d++){ok(gcd((pow2(es[i],d)+d-1)%d,d)===1);units++}
  product*=ms[i];
 }
 ok(product>MAX_WORDS_BOUND,'የCRT ላይኛ ወሰን');return {ms,product,units,boundBits:MAX_WORDS_BOUND.toString(2).length};
}
function inverse(a,m){let r=m,s=mod(a,m),x=0n,y=1n;while(s){let q=r/s;[r,s]=[s,r-q*s];[x,y]=[y,x-q*y]}ok(r===1n);return mod(x,m)}
function crt(rs,ms){let x=0n,P=1n;for(let i=0;i<rs.length;i++){let m=ms[i];ok(rs[i]>=0n&&rs[i]<m);x+=P*mod((rs[i]-x)*inverse(P,m),m);P*=m;ok(x>=0n&&x<P);for(let j=0;j<=i;j++)ok(x%ms[j]===rs[j])}return x}
function profile(seed,sweep,es){
 const {ms,product,units,boundBits}=certify(es),L=[...Array(46).fill(123),120],N=seed(0,L).N,rows=[],rs=[];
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
 return {es,units,boundBits,productBits:product.toString(2).length,Nbits:N.toString(2).length,exactCRT:true,peak,peakGeneral,saved,rows,total,
 scope:'COUNT_PHASE_MODEL_ONLY; GENERAL_MEMORY_ESTIMATE; CRT_SCRATCH_AND_RUNTIME_NOT_MODELED; NO_NATIVE'};
}
function suite(seed,sweep,key){ok(Object.hasOwn(SETS,key));return profile(seed,sweep,SETS[key])}
if(require.main===module){const key=process.argv[2]||'three';console.log('HOST_V32_MULTI_MODULUS='+JSON.stringify(suite(require('./sm83_v32_diagonal_qa.js').seed,require('./sm83_v32_pair_diagonal_qa.js').sweep,key)))}
module.exports={suite,certify,crt,SETS,MAX_WORDS_BOUND};
