// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፈተና፡ ልክዓ፡ ትእዛዛተ፡ SM83።
'use strict';
const ok=x=>{if(!x)throw Error('E_QA')};
const gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
const bytes=z=>z===0n?0:Math.ceil(z.toString(16).length/2);
function inv(a,d){if(d===1)return 0;let r=d,s=a%d,x=0,y=1;while(s){let q=Math.floor(r/s);[r,s]=[s,r-q*s];[x,y]=[y,x-q*y]}ok(r===1);return (x%d+d)%d}
function interval(a,M,bits){
 const k=BigInt(Math.max(0,bits-64));let top=0n,coef=0n,X=0n;
 for(const [z,n] of a){top+=(z>>k)*n;coef+=n;X+=z*n}
 const lo=(top<<k)/M,hi=k===0n?lo:(((top+coef)<<k)-1n)/M;
 ok(lo<=X/M&&X/M<=hi);return {X,fallback:lo!==hi}
}
function timing(S,L,bits){
 const M=(1n<<BigInt(bits))-1n,m=L.length,v=L.map(x=>x-1),y=[S],B=Array(m).fill(0n);
 for(const x of v)y.push(y.at(-1)+x);
 let a=m-1,cells=0,read=0,write=0,metaR=0,metaW=0,oldRead=0,rightRead=0,oddRead=0,fallback=0;
 function rd(n){read+=n;oddRead+=n%2}
 for(let d=m?y[m-1]:-1;d>=0;d--){while(a&&y[a-1]>=d)a--;const b=y[a]-d||v[a];for(let j=m-1;j>=a;j--){
 const x=y[j]-d;let q;
 if(j===m-1&&x===0)q=1n;else{
 const raw=(j===m-1?[[j,x+v[j],b]]:[[j,x,b],[j+1,v[j],x+v[j]]]).filter(([,n])=>n!==0).map(([i,n,d])=>{let g=gcd(n,d);return [i,n/g,d/g]});
 let D=1;for(const [,,d] of raw)D=D/gcd(D,d)*d;
 const bd=BigInt(D),z=raw.map(([i,n,d])=>[B[i],BigInt(n*(D/d))]),r=interval(z,M,bits);
 for(const [i] of raw){const n=bytes(B[i]);rd(n);metaR+=18;if(i===j)oldRead+=n;else rightRead+=n}
 if(r.fallback){fallback++;for(const [i] of raw)rd(bytes(B[i]))}
 const t0=D===1?0:((D-Number(r.X%bd))*inv(Number(M%bd),D))%D;
 const t=BigInt(t0)-((r.X/M+BigInt(t0))/bd)*bd;
 ok((r.X+t*M)%bd===0n);q=(r.X+t*M)/bd;ok(q>=0n&&q<M)
 }
 write+=bytes(q);metaW+=18;B[j]=q;cells++;
 }}
 const abstract4=4*(read+write+metaR+metaW),idealStack=6*(read+metaR)+2*oddRead+8*(write+metaW);
 return {N:B[0]??1n,cells,read,write,metaR,metaW,oldRead,rightRead,oddRead,fallback,abstract4,idealStack,byteLD:2*abstract4,freeRight:idealStack-6*rightRead}
}
function adversarial(){
 let n=0,ambiguous=0;for(const bits of [65,79,127,16139,16141]){
 const M=(1n<<BigInt(bits))-1n;
 for(const delta of [0n,1n,2n,255n,256n,65535n])for(const c of [1n,2n,17n,123n]){
 const a=[[M-1n-delta,c],[1n+delta,c]];
 const r=interval(a,M,bits);ok(r.X===M*c);ok(r.fallback);ambiguous++;n++;
 const s=interval([[M-1n-delta,c]],M,bits);ok(s.X===(M-1n-delta)*c);n++;
 }}return {n,ambiguous}
}
function suite(seed){
 const stress=adversarial(),L=[...Array(46).fill(123),120],N=seed(0,L).N,rr=[];
 for(const bits of [16139,16141]){const {N:r,...t}=timing(0,L,bits);ok(r===N%((1n<<BigInt(bits))-1n));rr.push(t)}
 const total={};for(const k of Object.keys(rr[0]))total[k]=rr.reduce((a,b)=>a+b[k],0);
 ok(total.abstract4===5517856412);
 return {stress,total,rings:rr,scope:'OPTIMISTIC_TRANSFER_ONLY; NO_ARITHMETIC_OR_BANK_OR_STACK_SWITCH_COST; FREE_RIGHT_COUNTERFACTUAL'}
}
if(require.main===module)console.log('HOST_V32_OPCODE_COST='+JSON.stringify(suite(require('./sm83_v32_diagonal_qa.js').seed)));
module.exports={suite,timing,adversarial};
