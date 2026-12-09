// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፈተና፡ ሕብረተ፡ ፪፡ ደረጃት።
'use strict';
const ok=x=>{if(!x)throw Error('E_QA')};
const gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
const bytes=z=>z===0n?0:Math.ceil(z.toString(16).length/2);
const mod=(z,d)=>(z%d+d)%d;
function inv(a,d){if(d===1)return 0;let r=d,s=a%d,x=0,y=1;while(s){let q=Math.floor(r/s);[r,s]=[s,r-q*s];[x,y]=[y,x-q*y]}ok(r===1);return (x%d+d)%d}
function plan(v,y,d,j,a){
 const x=y[j]-d,b=y[a]-d||v[a];
 if(j===v.length-1&&x===0)return {D:1,raw:[]};
 const raw=(j===v.length-1?[[0,x+v[j],b]]:[[0,x,b],[1,v[j],x+v[j]]]).filter(([,n])=>n!==0).map(([i,n,d])=>{let g=gcd(n,d);return [i,n/g,d/g]});
 let D=1;for(const [,,d] of raw)D=D/gcd(D,d)*d;
 return {D,raw:raw.map(([i,n,d])=>[i,BigInt(n*(D/d))])}
}
function sweep(S,L,bits){
 const M=(1n<<BigInt(bits))-1n,K=BigInt(Math.max(0,bits-64)),W=Math.ceil(bits/8),m=L.length,v=L.map(x=>x-1),y=[S],B=Array(m).fill(0n);
 for(const x of v)y.push(y.at(-1)+x);
 let a=m-1,cells=0,read=0,write=0,metaR=0,metaW=0,odd=0,skipRead=0,skipWrite=0,checks=0,fallback1=0,fallback2=0,maxProduct=0n;
 function rd(z,meta){const n=bytes(z);read+=n;odd+=n%2;metaR+=meta}
 function wr(z,meta){write+=bytes(z);metaW+=meta}
 function bounds(z){const l=(z>>K)<<K,h=l+(1n<<K)-1n;return [l,h<M?h:M-1n]}
 function step(p,inputs,prior=null){
  cells++;
  if(!p.raw.length)return {q:1n,lo:1n,hi:1n,X:1n,t:0n,D:1n,raw:[],inputs};
  const D=BigInt(p.D);let X=0n,lo=0n,hi=0n,R=0n;
  for(const [i,n] of p.raw){
   const z=inputs[i];X+=z*n;let l,h,r;
   if(i===0&&prior){l=prior.lo;h=prior.hi;
    const P=prior.D*D;if(P>maxProduct)maxProduct=P;
    let A=prior.raw.length?prior.t*M:1n;
    for(const [k,c] of prior.raw)A+=mod(prior.inputs[k],P)*c;
    const qR=mod(A,P);ok(qR%prior.D===0n);
    r=qR/prior.D;ok(r===z%D);checks++;
   }else{[l,h]=bounds(z);r=z%D}
   lo+=l*n;hi+=h*n;R=(R+r*n)%D;
  }
  ok(lo<=X&&X<=hi&&R===X%D);
  if(lo/M!==hi/M){if(prior)fallback2++;else fallback1++}
  const t0=p.D===1?0:((p.D-Number(R))*inv(Number(M%D),p.D))%p.D;
  const t=BigInt(t0)-((X/M+BigInt(t0))/D)*D;
  const num=X+t*M;ok(num>=0n&&num%D===0n);
  const q=num/D;ok(q<M);
  let l=(lo+t*M);l=l<0n?0n:(l+D-1n)/D;let h=(hi+t*M)/D;h=h<M?h:M-1n;
  ok(l<=q&&q<=h);
  return {q,lo:l,hi:h,X,t,D,raw:p.raw,inputs}
 }
 for(let d=m?y[m-1]:-1;d>=0;d-=2){
  while(a&&y[a-1]>=d)a--;let a2=a;
  if(d>0)while(a2&&y[a2-1]>=d-1)a2--;
  let right=0n;
  for(let j=m-1;j>=a2;j--){
   let p1=null;
   if(j>=a){
    const p=plan(v,y,d,j,a),z=[B[j],right];
    for(const [i] of p.raw)rd(z[i],i===0?22:18);
    p1=step(p,z);
    right=p1.q;
    if(d===0){wr(right,22);B[j]=right;continue}
    if(j>a)wr(right,18);else skipWrite+=bytes(right);
   }
   const p=plan(v,y,d-1,j,a2),z=[p1?p1.q:0n,B[j+1]??0n];
   for(const [i] of p.raw){if(i===0){ok(p1!==null);skipRead+=bytes(z[i])}else rd(z[i],22)}
   const p2=step(p,z,p1);
   wr(p2.q,22);B[j]=p2.q;
  }
  a=a2;
 }
 const slots=S===0?Math.max(0,m-1):m;
 const memory=slots*(W+22)+2*W+18+141+64;
 return {N:B[0]??1n,cells,read,write,metaR,metaW,odd,skipRead,skipWrite,checks,fallback1,fallback2,maxProduct:maxProduct.toString(),memory,idealT:6*(read+metaR)+2*odd+8*(write+metaW),LD:8*(read+write+metaR+metaW)}
}
function suite(seed){
 let cases=0,checks=0;
 for(let i=0;i<32;i++){const S=i%4,L=Array.from({length:2+i%6},(_,j)=>2+(i*7+j*5)%9),N=seed(S,L).N;
 for(const bits of [16139,16141]){const r=sweep(S,L,bits);ok(r.N===N%((1n<<BigInt(bits))-1n));cases++;checks+=r.checks}}
 const L=[...Array(46).fill(123),120],N=seed(0,L).N,rr=[];
 for(const bits of [16139,16141]){const {N:r,...t}=sweep(0,L,bits);ok(r===N%((1n<<BigInt(bits))-1n));rr.push(t)}
 const total={};for(const k of ['cells','read','write','metaR','metaW','skipRead','skipWrite','checks','fallback1','fallback2','idealT','LD'])total[k]=rr.reduce((a,b)=>a+b[k],0);
 return {cases,checks,total,rings:rr,scope:'HOST_COMPOSITION_AND_TRAFFIC_MODEL; FALLBACK_NOT_CHARGED; NO_STREAM_OR_NATIVE'}
}
if(require.main===module)console.log('HOST_V32_PAIR_DIAGONAL='+JSON.stringify(suite(require('./sm83_v32_diagonal_qa.js').seed)));
module.exports={suite,sweep};
