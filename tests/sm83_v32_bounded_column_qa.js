// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host QA only: exact column streaming with fixed-width slot capacity proof.
// Count phase only; BigInt execution is not a byte-array allocator or Native timing.
// No full temporary product is needed in a proposed schoolbook multiply-add:
// accumulate nonnegative partial products directly in the destination slot.
"use strict";
function boundedSuite(prior, actual) {
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const bytes=x=>x===0n?0:Math.ceil(x.toString(16).length/2);
 const C=(n,k)=>{if(k<0||k>n)return 0n;k=Math.min(k,n-k);let x=1n;for(let i=1;i<=k;i++)x=x*BigInt(n-k+i)/BigInt(i);return x};
 function capacity(m){
   const started=47-m;let S=123*started,B=1n,A=0,Z=0,P=1n;
   for(let j=1;j<=started;j++)P*=C(123*j-1,122);
   for(let j=0;j<m;j++){S+=123;B*=C(S-1,122);A+=bytes(B);Z+=bytes(C(S-2,121))+2}
   // Two 4012-byte values: parent total and mutable residual rank.
   // Prefix P bound uses at most 47-m started labels, each <=123.
   // 1024-byte metadata/short scratch allowance is a DESIGN allocation,
   // not an implementation proof; no full temporary product in count phase.
   return {m,A,Z,prefix:bytes(P),total:A+Z+bytes(P)+8024+1024};
 }
 const capacities=Array.from({length:48},(_,m)=>capacity(m));
 const peak=capacities.reduce((a,b)=>a.total>b.total?a:b);
 const payload=11*8192+(8192-4028)+(8192-4334);
 assert(peak.total<=payload,"count-phase capacity envelope");
 function stream(S,L,stats){
   assert(L.length<=47&&S>=0&&S<=123*(47-L.length)&&L.every(r=>Number.isInteger(r)&&r>=1&&r<=123)&&S+L.reduce((a,b)=>a+b,0)<=5778,"domain");
   if(!L.length)return 1n;
   let T=S,bound=1n;const a=L.map(r=>{const start=T;T+=r;bound*=C(T-1,r-1);const z=r===1?0n:C(T-2,r-2);return {start,T,r,z,v:0n,w:bytes(bound),zw:bytes(z)+2}});
   stats.calls=(stats.calls||0)+1;stats.slotBytes=Math.max(stats.slotBytes||0,a.reduce((n,x)=>n+x.w+x.zw,0));
   for(let k=1;k<=T;k++)for(let j=a.length-1;j>=0;j--){
     const x=a[j],p=j?a[j-1].v:1n;
     if(x.r===1){if(k===x.T)x.v+=p;continue}
     if(k>x.start+1)continue;
     if(p!==0n){
       x.v+=p*x.z;
       stats.products=(stats.products||0)+1;
       // Dense schoolbook byte-pair workload, not an algorithm-independent lower bound.
       stats.bytePairs=(stats.bytePairs||0)+bytes(p)*bytes(x.z);
     }
     if(k<x.start+1){const n=x.z*BigInt(x.start+1-k),d=BigInt(x.T-1-k);assert(n%d===0n,"coefficient division");x.z=n/d}
   }
   for(const x of a)assert(bytes(x.v)<=x.w&&bytes(x.z)<=x.zw,"slot bound");
   return a[a.length-1].v;
 }
 let checks=0;
 for(let m=1;m<=5;m++){function gen(L){if(L.length<m){for(let r=1;r<=3;r++)gen([...L,r]);return}
 for(let S=0;S<=5;S++){const x=stream(S,L,{}),y=prior.suffix(S,L,0,{ops:0,slots:0});assert(x===y,"small count");checks++}}gen([])}
 const cases=[];
 for(const [i,x] of actual.entries()){const st={};const n=stream(0,x.monthLengths,st);assert(n===BigInt(x.v32Count),"AC1 count "+i);cases.push({path:i+1,L:x.monthLengths.reduce((a,b)=>a+b,0),...st})}
 for(const [S,L] of [[0,[...Array(46).fill(123),120]],[123*24,Array(23).fill(123)],[0,Array(47).fill(6)]]){
   // Middle case uses 24 started labels and 23 pending; cap last length at 120.
   if(S+L.reduce((a,b)=>a+b,0)>5778)L[L.length-1]=120;
   const st={},n=stream(S,L,st),y=prior.suffix(S,L,0,{ops:0,slots:0});assert(n===y,"boundary count");cases.push({S,L:L.reduce((a,b)=>a+b,0),...st});
 }
 return {checks,cases,peak,payload,slack:payload-peak.total,cycleLimit:120000*70224,scope:"count-phase slots and dense byte-pair workload; not complete unrank/Native allocation or timing"};
}
if(typeof require!=="undefined"&&require.main===module){
 const fs=require("fs"),path=require("path");
 const prior=new Function(fs.readFileSync(path.join(__dirname,"sm83_v32_shared_prefix_qa.js"),"utf8")+"\nreturn optimizedSuite(true);")();
 const actual=fs.readFileSync(process.argv[2],"utf8").split(/\r?\n/).filter(l=>l.includes("HOST_AC1_STRUCTURE=")).map(l=>JSON.parse(l.split("HOST_AC1_STRUCTURE=")[1]));
 if(actual.length!==6)throw Error("six AC1 structures required");
 console.log("HOST_V32_BOUNDED_COLUMN="+JSON.stringify(boundedSuite(prior,actual)));
}
