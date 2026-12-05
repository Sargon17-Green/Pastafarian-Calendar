// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Exact Host fallback prototype, NOT a Native implementation or resource acceptance.
// Store each binomial implicitly as (T_j-k-1, L_j-2), materialize only one.
// Descending j preserves A[j-1] from the preceding column.
// Payload metric excludes VM objects, arithmetic internals, caller, lease and scrub.
// Schoolbook pair metric is NOT a bound for Karatsuba or other algorithms.
"use strict";
function compressed(S,L){
 if(!Number.isInteger(S)||S<0||!Array.isArray(L)||L.length>47||
 L.some(r=>!Number.isInteger(r)||r<1||r>123)||S+L.reduce((a,b)=>a+b,0)>5778)throw Error("domain");
 const end=[],start=[];let T=S;for(const r of L){start.push(T);T+=r;end.push(T)}
 const A=L.map(()=>0n);let peak=0,terms=0,smallOps=0,mulBytePairs=0;
 const bytes=x=>x===0n?0:Math.ceil(x.toString(2).length/8);
 function C(n,k){k=Math.min(k,n-k);let z=1n;for(let i=1;i<=k;i++){z=z*BigInt(n-k+i)/BigInt(i);smallOps+=2}return z}
 for(let k=1;k<=T;k++){for(let j=L.length-1;j>=0;j--){
 let r=L[j],p=j?A[j-1]:1n;if(!p)continue;let z;
 if(r===1){if(k!==end[j])continue;z=1n}else{if(k>start[j]+1)continue;z=C(end[j]-k-1,r-2)}
 const product=p*z;mulBytePairs+=bytes(p)*bytes(z);A[j]+=product;terms++;
 peak=Math.max(peak,A.reduce((s,v)=>s+bytes(v),0)+bytes(z)+bytes(product)+4*L.length);
 }}
 return {count:L.length?A.at(-1):1n,peak,terms,smallOps,mulBytePairs};
}
// Pinned independent row oracle, unmodified branch source loaded in a VM.
function main(){
 const fs=require("fs"),vm=require("vm"),path=require("path"),crypto=require("crypto");
 const src=fs.readFileSync(path.join(__dirname,"sm83_v32_shared_prefix_qa.js"));
 const hash=crypto.createHash("sha1").update("blob "+src.length+"\0").update(src).digest("hex");
 if(hash!=="25ba632e849c71428dcb068b6176a0289bab2e7b")throw Error("oracle blob changed");
 const oracle=vm.runInNewContext(src.toString()+"\noptimizedSuite(true).suffix");
 function verify(S,L){const t=Date.now(),r=compressed(S,L),q=oracle(S,L,0,{slots:0,ops:0});
 if(r.count!==q)throw Error("differential "+JSON.stringify({S,L}));
 const {count,...metrics}=r;return {S,m:L.length,total:S+L.reduce((a,b)=>a+b,0),bits:count.toString(2).length,...metrics,ms:Date.now()-t};}
 let checks=0;
 for(let m=0;m<=7;m++)for(let seed=0;seed<80;seed++){
 const L=Array.from({length:m},(_,j)=>1+(seed*13+j*7+j*j+Math.floor(seed/5))%9);
 verify(seed%17,L);checks++;
 }
 const cases=[verify(0,Array(47).fill(6))];
 if(process.argv.includes("--stress")){
 cases.push(verify(2000,Array(30).fill(123)),verify(0,[...Array(46).fill(123),120]));
 }
 console.log(JSON.stringify({status:"HOST_EXACT_COUNT_ONLY",checks,cases,frameBudgetT:120000*70224,
 native:"NOT_EXECUTED",storageGate:"NOT_PROVEN",cycleGate:"NOT_PROVEN"}));
}
if(require.main===module)main();
module.exports={compressed};
