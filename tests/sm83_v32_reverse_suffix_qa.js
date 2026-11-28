// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host-only exact reverse suffix reuse with gcd factoring. Not a Native implementation.
// Run node tests/sm83_v32_reverse_suffix_qa.js [--full] < actual-structures.json
// Input is a JSON array of HOST_AC1_STRUCTURE objects from exact verify job logs.
function reverseSuffixSuite(actual, full=false){
const assert=(v,m)=>{if(!v)throw Error(m)},sum=a=>a.reduce((x,y)=>x+y,0),bits=x=>x===0n?0:x.toString(2).length,bytes=x=>Math.ceil(bits(x)/8);
function C(n,k){if(k<0||k>n)return 0n;k=Math.min(k,n-k);let z=1n;for(let i=1;i<=k;i++)z=z*BigInt(n-k+i)/BigInt(i);return z}
function fresh(){return {build:0,eval:0,maxRowBytes:0,maxSlots:0,maxResultBits:0,maxOperandBits:0,maxFactorBits:0,maxFactoredRowBytes:0}}
function gcd(a,b){while(b){let r=a%b;a=b;b=r}return a}
// Direct insertion recurrence, no reverse cache.
function dist(S,L,stats){let row=[],total=1n,has=false;for(const r of L){const T=S+r,next=Array(T+1).fill(0n);if(r===1){next[T]=total}else{let p=has?0n:total,z=C(T-2,r-2);for(let k=1;k<=S+1;k++){if(has)p+=row[k-1]||0n;next[k]=p*z;stats.build++;if(k<S+1)z=z*BigInt(S+1-k)/BigInt(T-k-1)}}total=next.reduce((x,y)=>x+y,0n);row=next;S=T;has=true}return {row,total,T:S}}
// Reverse and relabel exchanges first/last. For each valid word of
// unstarted labels, the first last occurrence is position d+1, and S
// identical already-started tokens may occupy its preceding d+1 gaps.
// F(S,u) = sum_k row[k] C(S+T-k,T-k).
// Cache only current u. Factor exact common gcd. Payload only, not heap.
function evaluator(L,stats){let u0=-1,row=[],T=0,factor=1n;return(S,u)=>{
if(u===L.length)return 1n;
if(u!==u0){const q=dist(0,L.slice(u).reverse(),stats);row=q.row;T=q.T;u0=u;stats.maxRowBytes=Math.max(stats.maxRowBytes,row.reduce((n,x)=>n+bytes(x),0));stats.maxSlots=Math.max(stats.maxSlots,row.length);let g=0n;for(const v of row){if(v)g=gcd(g,v);if(g===1n)break}factor=g||1n;if(factor>1n)row=row.map(v=>v/factor);stats.maxFactorBits=Math.max(stats.maxFactorBits,bits(factor));stats.maxFactoredRowBytes=Math.max(stats.maxFactoredRowBytes,row.reduce((n,x)=>n+bytes(x),bytes(factor)));stats.maxOperandBits=Math.max(stats.maxOperandBits,...row.map(bits))}
let z=1n,out=0n;for(let d=0;d<T;d++){if(row[T-d]){out+=row[T-d]*z;stats.eval++}if(d+1<T)z=z*BigInt(S+d+1)/BigInt(d+1)}
stats.maxOperandBits=Math.max(stats.maxOperandBits,bits(z),bits(factor));out*=factor;stats.maxResultBits=Math.max(stats.maxResultBits,bits(out));return out}}
let checks=0;function gen(L,n){if(!n){const st=fresh(),f=evaluator(L,st);for(let u=0;u<L.length;u++)for(let S=0;S<=8;S++){assert(f(S,u)===dist(S,L.slice(u),fresh()).total,"suffix "+L+" "+S+" "+u);checks++}return}for(let r=1;r<=4;r++)gen([...L,r],n-1)}
for(let n=1;n<=4;n++)gen([],n);
const rows=[];for(const a of actual){const L=a.monthLengths,st=fresh(),f=evaluator(L,st),t=Date.now(),N=f(0,0),r=BigInt(a.v32Rank);assert(N===BigInt(a.v32Count)&&r>=1n&&r<=N,"actual N/rank domain");for(const u of [0,Math.floor(L.length/2),L.length-1])for(const S of [1,17])assert(f(S,u)===dist(S,L.slice(u),fresh()).total,"actual suffix");rows.push({length:sum(L),Nbits:bits(N),rankBits:bits(r),NrankBytes:bytes(N)+bytes(r),...st,ms:Date.now()-t})}
function walk(L,rank,useReverse,word=null){let st=fresh(),F=useReverse?evaluator(L,st):(S,u)=>dist(S,L.slice(u),st).total;let S=0,u=0,R=L.map(()=>0),P=1n,total=F(0,0),N=total,rankOut=1n,out=[],maxState=0;
while(out.length<sum(L)){let first=R.findIndex(x=>x>0),blocks=[],cont=0n;
if(S){let f=F(S-1,u),pfx=[],s=0;for(let j=0;j<u;j++){s+=R[j];pfx[j]=s}let num=1n,den=1n;for(let j=u-1;j>=first;j--){let r=R[j],q=pfx[j];if(!r)continue;if(r>1||j===first){let a=P*num,b=den;if(j!==first){a*=BigInt(r-1);b*=BigInt(q-1)}assert(a%b===0n,"ratio");let p=a/b,n=p*f;blocks.push([j,p,n]);cont+=n}if(j!==first){num*=BigInt(q-r);den*=BigInt(q-1)}}blocks.reverse()}
if(u<L.length&&(L[u]>1||S===0)){let r=L[u]-1;blocks.push([u,r?P*C(S+r-1,r-1):P,total-cont])}assert(blocks.reduce((a,b)=>a+b[2],0n)===total,"partition");
let pick=null;for(let b of blocks){if(word?b[0]===word[out.length]:rank<=b[2]){pick=b;break}if(word)rankOut+=b[2];else rank-=b[2]}assert(pick&&pick[2]>0n,"rank");
let [j,p,n]=pick;if(j===u){R[u]=L[u]-1;S+=R[u];u++}else{R[j]--;S--}P=p;total=n;out.push(j);maxState=Math.max(maxState,bytes(N)+bytes(P)+bytes(total)+bytes(word?rankOut:rank))}
assert(total===1n&&P===1n,"terminal");return {word:out,rank:rankOut,N,stats:st,maxState}}
let whole=[];for(const L of [[4,4,4],Array(12).fill(20),Array(47).fill(6)]){let t=Date.now(),N=dist(0,L,fresh()).total,rank=(N+1n)/2n,a=walk(L,rank,true),b=walk(L,rank,false);assert(a.word.join()===b.word.join(),"whole");whole.push({length:sum(L),reverse:a.stats,direct:b.stats,stateBytes:a.maxState,ms:Date.now()-t})}
if(full){const L=[...Array(46).fill(123),120],t=Date.now(),a=walk(L,1n,true),expected=L.flatMap((r,j)=>Array(r).fill(j));assert(a.word.join()===expected.join(),"full serial");whole.push({length:sum(L),rank:"1",reverse:a.stats,stateBytes:a.maxState,ms:Date.now()-t})}
return {checks,rows,whole};
}
if(typeof require!=='undefined'&&require.main===module){const raw=require('fs').readFileSync(0,'utf8').trim();const r=reverseSuffixSuite(raw?JSON.parse(raw):[],process.argv.includes('--full'));console.log(JSON.stringify(r));}
