// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host-only amortized descriptor coefficients. No Native or full-storage claim.
// Z_j(k+1)=Z_j(k)*(T_j-r_j-k+1)/(T_j-k-1).
// Cache Z for each active descriptor; update even if predecessor is zero.
// r=1 is a spike, not a binomial ratio. Descending j preserves old prefix.
// Metric includes both old/new accumulator at addition, but excludes arithmetic
// internals, caller, lease, scrub and coefficient-update temporaries.
"use strict";
function fast(S,L){
 if(!Number.isInteger(S)||S<0||!Array.isArray(L)||L.length>47||
 L.some(r=>!Number.isInteger(r)||r<1||r>123)||S+L.reduce((a,b)=>a+b,0)>5778)throw Error("domain");
 const T=[],A=L.map(()=>0n),Z=[];
 let t=S,ops=0,pairs=0,peak=0,terms=0;
 const b=x=>x===0n?0:Math.ceil(x.toString(16).length/2);
 for(const r of L){t+=r;T.push(t);let z=1n;
 if(r>1)for(let i=1;i<=r-2;i++){z=z*BigInt(t-r+i)/BigInt(i);ops+=2}Z.push(z)}
 let ab=0,zb=Z.reduce((n,z)=>n+b(z),0);
 for(let k=1;k<=t;k++)for(let j=L.length-1;j>=0;j--){
 let r=L[j],end=T[j],p=j?A[j-1]:1n;
 if(r===1){if(k!==end||!p)continue}else if(k>end-r+1)continue;
 let z=Z[j];
 if(p){const q=p*z,v=A[j]+q;
 peak=Math.max(peak,ab+zb+b(q)+b(v)+4*L.length);
 ab+=b(v)-b(A[j]);A[j]=v;pairs+=b(p)*b(z);terms++}
 if(r>1){const n=k<end-r+1?z*BigInt(end-r-k+1)/BigInt(end-k-1):0n;
 if(k<end-r+1)ops+=2;zb+=b(n)-b(z);Z[j]=n}
 }
 return {count:L.length?A.at(-1):1n,ops,pairs,peak,terms};
}
function main(){
 const fs=require("fs"),vm=require("vm"),path=require("path"),crypto=require("crypto");
 const src=fs.readFileSync(path.join(__dirname,"sm83_v32_shared_prefix_qa.js"));
 const hash=crypto.createHash("sha1").update("blob "+src.length+"\0").update(src).digest("hex");
 if(hash!=="25ba632e849c71428dcb068b6176a0289bab2e7b")throw Error("oracle blob changed");
 const oracle=vm.runInNewContext(src.toString()+"\noptimizedSuite(true).suffix");
 function verify(S,L){const t=Date.now(),r=fast(S,L),q=oracle(S,L,0,{slots:0,ops:0});
 if(r.count!==q)throw Error("differential "+JSON.stringify({S,L}));
 const {count,...metrics}=r;return {S,m:L.length,total:S+L.reduce((a,b)=>a+b,0),bits:count.toString(2).length,...metrics,ms:Date.now()-t}}
 let checks=0;
 for(let m=0;m<=7;m++)for(let seed=0;seed<80;seed++){
 const L=Array.from({length:m},(_,j)=>1+(seed*13+j*7+j*j+Math.floor(seed/5))%9);
 verify(seed%17,L);checks++}
 const cases=[verify(0,Array(47).fill(6))];
 if(process.argv.includes("--stress"))cases.push(verify(2000,Array(30).fill(123)),verify(0,[...Array(46).fill(123),120]));
 console.log(JSON.stringify({status:"HOST_AMORTIZED_COUNT_ONLY",checks,cases,native:"NOT_EXECUTED",storageGate:"NOT_PROVEN",cycleGate:"NOT_PROVEN"}));
}
if(require.main===module)main();
module.exports={fast};
