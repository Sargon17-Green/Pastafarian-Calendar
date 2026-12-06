// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Host research: transpose of insertion recurrence, descending columns.
// H[j] before k = completions using labels j..m-1 with first insertion >k.
// Update j ascending so H[j+1] still refers to the previous column.
// Prune insertion positions below the earliest possible preceding chain.
// This is not the reverse/relabel distribution cache; no runtime changes.
"use strict";
function suite(oracle){
 const B=x=>x===0n?0:Math.ceil(x.toString(16).length/2);
 const memo=new Map();
 function cost(a,b){
  if(a<b)[a,b]=[b,a];if(!b)return 0;if(b<=4)return a*b;
  const key=a*8192+b;if(memo.has(key))return memo.get(key);
  let c=a*b;
  if(a>2*b)c=Math.min(c,Math.floor(a/b)*cost(b,b)+cost(a%b,b));
  else {const h=Math.ceil(a/2),lo=Math.min(b,h),hi=Math.max(0,b-h);
   c=Math.min(c,cost(h,lo)+cost(a-h,hi)+cost(h,Math.max(lo,hi)));}
  memo.set(key,c);return c;
 }
 function transpose(S,L){
  if(!L.length)return {count:1n,terms:0,school:0,rect:0,peak:0,updates:0};
  let t=S,lower=0,terms=0,school=0,rect=0,peak=0,updates=0;
  const T=[],min=[],max=[],Z=L.map(()=>0n),H=[...L.map(()=>0n),1n];
  for(const r of L){const end=t+r;lower=r===1?end:lower+1;min.push(lower);max.push(r===1?end:t+1);T.push(end);t=end;}
  let hb=1,zb=0;
  for(let k=t;k>=1;k--)for(let j=0;j<L.length;j++){
   if(k<min[j]||k>max[j])continue;
   const r=L[j],end=T[j],p=H[j+1],z=k===max[j]?1n:Z[j];
   if(p){const q=p*z,v=H[j]+q;peak=Math.max(peak,hb+zb+B(z)+B(q)+B(v)+6*L.length);
    school+=B(p)*B(z);rect+=cost(B(p),B(z));terms++;hb+=B(v)-B(H[j]);H[j]=v;}
   const next=k>min[j]&&r>1?z*BigInt(end-k)/BigInt(end-k-r+2):0n;
   if(k>min[j]&&r>1)updates++;zb+=B(next)-B(Z[j]);Z[j]=next;
  }
  return {count:H[0],terms,school,rect,peak,updates};
 }
 function verify(S,L){const start=Date.now(),q=transpose(S,L),expected=oracle(S,L,0,{slots:0,ops:0});
  if(q.count!==expected)throw Error("transpose mismatch "+JSON.stringify({S,L}));
  const {count,...metrics}=q;return {S,m:L.length,total:S+L.reduce((a,b)=>a+b,0),bits:count.toString(2).length,...metrics,ms:Date.now()-start};}
 let checks=0;
 function gen(S,L,n){if(!n){verify(S,L);checks++;return;}for(let r=1;r<=5;r++)gen(S,[...L,r],n-1);}
 for(let S=0;S<=4;S++)for(let m=0;m<=4;m++)gen(S,[],m);
 const cases=[verify(0,Array(47).fill(6)),verify(2000,Array(30).fill(123)),verify(0,[...Array(46).fill(123),120])];
 return {checks,cases,scope:"exact pinned row oracle; full integer comparison; rectangular charge is same leaf-width model, not measured cycles; peak sampled payload excludes arithmetic temporaries, caller, leases, scrub and allocator"};
}
function main(){
 const fs=require("fs"),vm=require("vm"),path=require("path"),crypto=require("crypto");
 const src=fs.readFileSync(path.join(__dirname,"sm83_v32_shared_prefix_qa.js"));
 const hash=crypto.createHash("sha1").update("blob "+src.length+"\0").update(src).digest("hex");
 if(hash!=="25ba632e849c71428dcb068b6176a0289bab2e7b")throw Error("oracle blob changed");
 const oracle=vm.runInNewContext(src.toString()+"\noptimizedSuite(true).suffix");
 console.log("HOST_V32_TRANSPOSE_COLUMN="+JSON.stringify(suite(oracle)));
}
if(require.main===module)main();
module.exports={suite};
