// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host-only factorized coefficient / repeated-diagonal profile.
'use strict';
function suite(){
const B=x=>x===0n?0:Math.ceil(x.toString(16).length/2);
const cache=new Map(), primes=[];for(let i=2;i<=5778;i++){if(primes.every(p=>p*p>i||i%p!==0))primes.push(i);}
function valuation(n,p){let v=0;while(n){n=Math.floor(n/p);v+=n;}return v;}
function factors(n,k){const key=n*8192+k;if(cache.has(key))return cache.get(key);let pack=1,parts=[],shift=0;
for(const p of primes){if(p>n)break;let e=valuation(n,p)-valuation(k,p)-valuation(n-k,p);
if(p===2){shift=e;continue;}while(e--){if(p>255){if(pack>1){parts.push(pack);pack=1;}parts.push(p);}else{if(pack*p>255){parts.push(pack);pack=1;}pack*=p;}}}
if(pack>1)parts.push(pack);
const f={parts,shift,charge:parts.reduce((s,x)=>s+(x>255?2:1),0)};cache.set(key,f);return f;}
function bin(n,k){if(k<0||k>n)return 0n;let a=1n;for(let i=1;i<=k;i++)a=a*BigInt(n-i+1)/BigInt(i);return a;}
function mul(x,f){for(const p of f.parts)x*=BigInt(p);return x<<BigInt(f.shift);}
function row(S,L){let prev=null,t=S;for(const r of L){t+=r;let a=0n;const next=Array(t+1).fill(0n);for(let k=1;k<=t;k++){a=prev?a+(prev[k-1]||0n):1n;if(r===1){if(k===t)next[k]=a;}else if(k<=t-r+1)next[k]=a*bin(t-k-1,r-2);}prev=next;}return prev.reduce((a,b)=>a+b,0n);}
function profile(S,L,verify){let t=S;const T=L.map(r=>t+=r),A=L.map(()=>0n),Z=L.map((r,j)=>r===1?1n:bin(T[j]-2,r-2));let school=0,charge=0,shifts=0,terms=0,peak=0,hits=0;const used=new Set();
for(let k=1;k<=t;k++)for(let j=L.length-1;j>=0;j--){const r=L[j],end=T[j],p=j?A[j-1]:1n;if(r===1?k!==end:k>end-r+1)continue;const z=Z[j];if(p){let f=r===1?{parts:[],shift:0,charge:0}:factors(end-k-1,r-2);const key=(end-k-1)*8192+r-2;if(used.has(key))hits++;used.add(key);const q=verify?mul(p,f):p*z;if(q!==p*z)throw Error("factor product");school+=B(p)*B(z);charge+=B(p)*f.charge;shifts+=f.shift?B(q):0;peak=Math.max(peak,f.parts.length);terms++;A[j]+=q;}
if(r>1)Z[j]=k<end-r+1?z*BigInt(end-r-k+1)/BigInt(end-k-1):0n;}
const value=A.at(-1);if(verify&&value!==row(S,L))throw Error("independent row mismatch");return {S,m:L.length,total:t,bits:value.toString(2).length,school,charge,shifts,terms,peakFactors:peak,distinct:used.size,repeated:hits};}
let checks=0;for(let n=0;n<=80;n++)for(let k=0;k<=n;k++){const x=(1n<<257n)-1n;if(mul(x,factors(n,k))!==x*bin(n,k))throw Error("binomial factor mismatch");checks++;}
let rows=0;for(let s=0;s<=4;s++)for(let a=1;a<=5;a++)for(let b=1;b<=5;b++)for(let c=1;c<=5;c++){profile(s,[a,b,c],true);rows++;}
const cases=[profile(0,Array(47).fill(6),true),profile(2000,Array(30).fill(123),false),profile(0,[...Array(46).fill(123),120],false)];
if(cases[2].bits!==31483||cases[2].school!==24584889737||cases[2].terms!==131929)throw Error("pinned trace");
return {checks,rows,cases,scope:"factor multiply exact on small cases, full profiles use BigInt baseline; charge uses initial input width only, excludes growth, shifts, factor generation, addition, addressing and all caller work; not cycles or native fit"};}
if(require.main===module)console.log('HOST_V32_FACTORIZED_PROFILE='+JSON.stringify(suite()));
module.exports={suite};
