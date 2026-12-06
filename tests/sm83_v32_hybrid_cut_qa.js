// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Exact column cut: unique number of insertion indices <=cut; dot product of prefix/suffix counts.
// Host research only; no Native or runtime change.
"use strict";
function suite(oracle){
 const B=x=>x===0n?0:Math.ceil(x.toString(16).length/2),memo=new Map();
 function cost(a,b){if(a<b)[a,b]=[b,a];if(!b)return 0;if(b<=4)return a*b;const key=a*8192+b;if(memo.has(key))return memo.get(key);let c=a*b;if(a>2*b)c=Math.min(c,Math.floor(a/b)*cost(b,b)+cost(a%b,b));else{const h=Math.ceil(a/2),lo=Math.min(b,h),hi=Math.max(0,b-h);c=Math.min(c,cost(h,lo)+cost(a-h,hi)+cost(h,Math.max(lo,hi)))}memo.set(key,c);return c}
 function C(n,k){if(k<0||k>n)return 0n;k=Math.min(k,n-k);let z=1n;for(let i=1;i<=k;i++)z=z*BigInt(n-k+i)/BigInt(i);return z}
 function hybrid(S,L,cut){
  let t=S,lower=0;const T=[],min=[],max=[],m=L.length;
  for(const r of L){const end=t+r;lower=r===1?end:lower+1;min.push(lower);max.push(r===1?end:t+1);T.push(end);t=end}
  const P=Array(m+1).fill(0n),H=Array(m+1).fill(0n),Z=Array(m).fill(0n);P[0]=H[m]=1n;
  let live=2,peak=live,rect=0,school=0,terms=0,updates=0,joinTerms=0;
  const set=(A,j,x)=>{live+=B(x)-B(A[j]);A[j]=x};
  function muladd(A,j,p,z){if(!p||!z)return;const q=p*z,v=A[j]+q;peak=Math.max(peak,live+B(z)+B(q)+B(v));rect+=cost(B(p),B(z));school+=B(p)*B(z);terms++;set(A,j,v)}
  for(let k=1;k<=cut;k++)for(let j=m-1;j>=0;j--){if(k<min[j]||k>max[j])continue;const r=L[j],end=T[j],z=k===min[j]?C(end-k-1,r-2):Z[j];const w=r===1?1n:z;muladd(P,j+1,P[j],w);const next=k<max[j]&&r>1?z*BigInt(end-k-r+1)/BigInt(end-k-1):0n;peak=Math.max(peak,live+B(w)+B(next));set(Z,j,next);if(k<max[j]&&r>1)updates++}
  for(let j=0;j<m;j++)set(Z,j,0n);
  // Only forward states with a nonempty feasible remaining suffix can contribute.
  for(let j=0;j<m;j++)if(max[j]<=cut)set(P,j,0n);
  for(let k=t;k>cut;k--)for(let j=0;j<m;j++){if(k<min[j]||k>max[j])continue;const r=L[j],end=T[j],z=k===max[j]?1n:Z[j];muladd(H,j,H[j+1],z);const next=k>Math.max(cut+1,min[j])&&r>1?z*BigInt(end-k)/BigInt(end-k-r+2):0n;peak=Math.max(peak,live+B(z)+B(next));set(Z,j,next);if(next)updates++}
  let count=0n;
  for(let j=0;j<=m;j++){const p=P[j],h=H[j];if(p&&h){const q=p*h,v=count+q;peak=Math.max(peak,live+B(count)+B(q)+B(v));rect+=cost(B(p),B(h));school+=B(p)*B(h);joinTerms++;count=v}set(P,j,0n);set(H,j,0n)}
  if(live!==0)throw Error("live accounting");
  return {count,rect,school,terms,updates,joinTerms,peakPayload:peak+6*m};
 }
 let checks=0;
 function gen(S,L,n){if(n){for(let r=1;r<=4;r++)gen(S,[...L,r],n-1);return}const t=S+L.reduce((a,b)=>a+b,0),expected=oracle(S,L);for(const cut of new Set([0,Math.floor(t/2),t])){if(hybrid(S,L,cut).count!==expected)throw Error("mismatch "+JSON.stringify({S,L,cut}));checks++}}
 for(let S=0;S<=4;S++)for(let m=0;m<=4;m++)gen(S,[],m);
 const profiles=[];
 for(const [S,L] of [[0,Array(47).fill(6)],[2000,Array(30).fill(123)],[0,[...Array(46).fill(123),120]]]){
  const t=S+L.reduce((a,b)=>a+b,0),expected=oracle(S,L),runs=[];
  for(const f of [0,.125,.25,.5,.75,1]){const cut=Math.floor(t*f),q=hybrid(S,L,cut);if(q.count!==expected)throw Error("full mismatch");const {count,...metrics}=q;runs.push({cut,...metrics})}
  profiles.push({S,total:t,bits:expected.toString(2).length,runs})
 }
 return {checks,profiles,scope:"exact count only; sampled live integer payload plus 6 bytes per label; excludes full arithmetic/metadata/lease/caller; rectangular pair charge is not measured cycles"};
}
function main(){const fs=require("fs"),vm=require("vm"),path=require("path"),crypto=require("crypto");const src=fs.readFileSync(path.join(__dirname,"sm83_v32_shared_prefix_qa.js"));const hash=crypto.createHash("sha1").update("blob "+src.length+"\0").update(src).digest("hex");if(hash!=="25ba632e849c71428dcb068b6176a0289bab2e7b")throw Error("oracle blob changed");const suffix=vm.runInNewContext(src.toString()+"\noptimizedSuite(true).suffix");console.log("HOST_V32_HYBRID_CUT="+JSON.stringify(suite((S,L)=>suffix(S,L,0,{slots:0,ops:0}))));}
if(require.main===module)main();
module.exports={suite};
