// PC-BRANCH-LOGO-IDO independent DP oracle; no candidate code or fixture import.
function geometry() {
  const assert=(x,msg)=>{if(!x)throw Error(msg)};
  const maxL=5781,maxK=47,dp=[Array(maxL+1).fill(0n)];dp[0][0]=1n;
  for(let k=1;k<=maxK;k++){let row=Array(maxL+1).fill(0n),w=0n,p=dp[k-1];for(let s=0;s<=maxL;s++){if(s>=4)w+=p[s-4];if(s>=124)w-=p[s-124];row[s]=w}dp.push(row)}
  const count=(s,k)=>s<0||s>maxL||k<0||k>maxK?0n:dp[k][s];
  const bounds=L=>{let a=[];for(let k=1;k<=47;k++)if(count(L,k)>0n)a.push(k);return a.length?[a[0],a[a.length-1]]:[]};
  function unrank(s,k,r){assert(r>=1n&&r<=count(s,k),"rank domain");let a=[];while(k){let found=false;for(let x=4;x<=123;x++){let n=count(s-x,k-1);if(r>n)r-=n;else{a.push(x);s-=x;k--;found=true;break}}assert(found,"unrank");}assert(s===0&&r===1n,"residue");return a}
  function rank(s,k,a){assert(a.length===k,"length");let r=1n;for(let x of a){assert(x>=4&&x<=123,"part");for(let y=4;y<x;y++)r+=count(s-y,k-1);s-=x;k--}assert(s===0&&k===0,"sum");return r}
  function* literal(s,k,p=[]){if(!k){if(!s)yield p;return}for(let x=4;x<=Math.min(123,s);x++)yield* literal(s-x,k-1,[...p,x])}
  let literalChecks=0;for(let L=4;L<=24;L++)for(let k=1;k<=3;k++){let a=[...literal(L,k)];assert(BigInt(a.length)===count(L,k),"literal count");literalChecks++;for(let i=0;i<a.length;i++){let r=BigInt(i+1);assert(String(a[i])===String(unrank(L,k,r))&&rank(L,k,a[i])===r,"literal rank");literalChecks++}}
  let boundChecks=0;for(let L=0;L<=5782;L++){const want=L<4||L>5781?[]:[Math.ceil(L/123),Math.min(47,Math.floor(L/4))];assert(String(bounds(L))===String(want),"bounds");boundChecks++}
  const bi=n=>{if(n===0n)return "[0 [0]]";let d=[],sgn=n<0n?-1:1;if(n<0n)n=-n;while(n){d.push(n%10000n);n/=10000n}return `[${sgn} [${d.join(" ")}]]`};
  const list=a=>`[${a.join(" ")}]`;
  const shards={};
  function driver(name){let lines=['load "src/exact_integer.logo','load "src/stage02_context.logo','load "qa/logo_cutlet_partition_candidate.logo','load "qa/logo_month_geometry_candidate_v1.logo'];let n=0;return {check(expr,expected,tag){n++;lines.push(`if not (equalp (${expr}) ${expected}) [print [MG_FAIL ${name} ${n} ${tag}] bye]`);},phase(tag){lines.push(`print [MG_PHASE ${tag}]`)},finish(){lines.push(`print [MG_NATIVE_CHECKS ${n}]`,'print [MG_NATIVE_PASIS]','bye');shards[name]={checks:n,driver:lines.join("\n")+"\n"}}}}
  let d=driver("small");
  for(let L of [0,3,4,5,7,8,12,123,124,187,188,189,246,247,4244,5780,5781,5782])d.check(`qa.ml.month.count.bounds ${L}`,list(bounds(L)),"bounds");
  for(let s of ['-1','4.5','"bad','[]'])d.check(`qa.ml.month.count.bounds ${s}`,'[]',"invalid-bounds");
  for(let [L,k] of [[4,1],[8,2],[11,2],[12,3],[15,3],[123,1],[124,2],[245,2],[246,2],[247,3],[5781,47]]){let n=count(L,k);d.check(`qa.ml.count ${L} ${k}`,bi(n),"count");let ranks=[...new Set([1n,(n+1n)/2n,n])];if(L<=15)ranks=Array.from({length:Number(n)},(_,i)=>BigInt(i+1));for(let r of ranks){let a=unrank(L,k,r);assert(rank(L,k,a)===r,"small");d.check(`qa.ml.unrank ${L} ${k} ${bi(r)}`,list(a),"unrank");d.check(`qa.ml.rank ${L} ${k} ${list(a)}`,bi(r),"rank")}}
  for(let expr of ['qa.ml.count 4 0','qa.ml.count 124 1','qa.ml.count 4 1.5','qa.ml.count 4 "bad','qa.ml.count 5782 47','qa.ml.rank 8 2 [4]','qa.ml.rank 8 2 [3 5]','qa.ml.rank 8 2 [4 5]','qa.ml.rank 8 2 [4.5 3.5]','qa.ml.rank 8 2 [4 bad]','qa.ml.rank 8 2 "bad','qa.ml.unrank 8 2 [0 [0]]','qa.ml.unrank 8 2 [-1 [1]]','qa.ml.unrank 8 2 [1 [2]]','qa.ml.unrank 8 2 [1 [1 0]]','qa.ml.unrank 8 2 [1 [10000]]','qa.ml.unrank 8 2 []'])d.check(expr,'[]',"invalid");
  d.finish();
  let real=0;
  for(let k=35;k<=47;k++){let L=4244,n=count(L,k);let d=driver(String(k));d.check(`qa.ml.month.count.bounds ${L}`,'[35 47]',"bounds");d.check(`qa.ml.count ${L} ${k}`,bi(n),"count");let prior=null;for(let r of [1n,(n+1n)/2n,n]){d.phase(`K${k}_R${++real}`);let a=unrank(L,k,r);assert(rank(L,k,a)===r,"real inverse");if(prior){let i=a.findIndex((v,i)=>v!==prior[i]);assert(i>=0&&a[i]>prior[i],"order")}prior=a;d.check(`qa.ml.unrank ${L} ${k} ${bi(r)}`,list(a),"real-unrank");d.check(`qa.ml.rank ${L} ${k} ${list(a)}`,bi(r),"real-rank")}d.check(`qa.ml.unrank ${L} ${k} ${bi(n+1n)}`,'[]',"above-count");d.finish()}
  return {literalChecks,boundChecks,real,shards};
}
const fs=require("node:fs");
const r=geometry(); const shard=process.argv[2], dir=process.argv[3];
if(!Object.hasOwn(r.shards,shard)||!dir)throw Error("usage: node oracle.js SHARD OUTPUT_DIR");
fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(dir+"/driver.logo",r.shards[shard].driver);fs.writeFileSync(dir+"/checks.txt",String(r.shards[shard].checks)+"\n"); console.log(JSON.stringify({literalChecks:r.literalChecks,boundChecks:r.boundChecks,real:r.real,shard,checks:r.shards[shard].checks}));
