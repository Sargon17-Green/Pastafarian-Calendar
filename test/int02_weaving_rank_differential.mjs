// Independent direct residual-state enumeration, no production factor/DP formulas.
// node test/int02_weaving_rank_differential.mjs --oracle-only
// node test/int02_weaving_rank_differential.mjs /absolute/path/to/driver [--max-year]
import { spawnSync } from "node:child_process";
import { performance } from "node:perf_hooks";
const L=[123,123,6], memo=new Map();
function legal(r,i){
  return r[i]>0 && !(r[i]===L[i]&&i>0&&r[i-1]===L[i-1])
    && !(r[i]===1&&r.slice(0,i).some(x=>x>0));
}
function child(r,i){const t=r.slice();t[i]--;return t;}
function count(r){
  if(r.every(x=>x===0))return 1n;
  const key=r.join(",");
  if(memo.has(key))return memo.get(key);
  let n=0n;
  for(let i=0;i<r.length;i++)if(legal(r,i))n+=count(child(r,i));
  memo.set(key,n);return n;
}
function unrank(k){
  let r=L.slice(), w=[];
  while(r.some(Boolean)){
    let found=false;
    for(let i=0;i<r.length;i++)if(legal(r,i)){
      const t=child(r,i),n=count(t);
      if(k>n)k-=n;else{w.push(i+1);r=t;found=true;break;}
    }
    if(!found)throw Error("oracle rank out of range");
  }
  return w;
}
function rank(w){
  let r=L.slice(), k=1n;
  for(const a of w){
    if(!legal(r,a-1))throw Error("invalid oracle word");
    for(let i=0;i<a-1;i++)if(legal(r,i))k+=count(child(r,i));
    r=child(r,a-1);
  }
  if(r.some(Boolean))throw Error("incomplete oracle word");
  return k;
}
const n=count(L);
if(n!==10833957994079260705755737601438586150242245131059118829223333146120866657711848624n)throw Error("count mismatch");
const cases=[];
function add(label,op,lengths,k,w,status=0,padding=0,lengthPadding=0){
  cases.push({label,op,lengths,k,w,status,padding,lengthPadding});
}
for(const k of [1n,2n,(n+1n)/2n,n-1n,n]){
  const w=unrank(k);
  if(rank(w)!==k)throw Error("oracle inverse mismatch");
  add("rank-"+k,"R",L,k,w);
  add("unrank-"+k,"U",L,k,w);
}
const first=unrank(1n);
let bad=first.slice();bad[0]=2;bad[123]=1;
add("first-order","R",L,1n,bad,22);
bad=first.slice();[bad[122],bad[245]]=[bad[245],bad[122]];
add("last-order","R",L,1n,bad,22);
bad=first.slice();bad[1]=0;
add("zero-symbol","R",L,1n,bad,22);
add("word-padding","R",L,1n,first,22,1);
add("length-padding","U",L,1n,first,22,0,1);
add("rank-zero","U",L,0n,first,22);
add("rank-overflow","U",L,n+1n,first,22);
add("rank-negative","U",L,-1n,first,22);
function encode(list){
  const lines=[String(list.length)];
  for(const c of list){
    const lens=Array(47).fill(0);c.lengths.forEach((v,i)=>lens[i]=v);
    if(c.lengthPadding)lens[46]=c.lengthPadding;
    lines.push(c.label,c.op,String(c.lengths.length),...lens.map(String),
      String(c.status),String(c.k),...c.w.map(String),String(c.padding));
  }
  return lines.join("\n")+"\n";
}
console.log(JSON.stringify({verdict:"ORACLE_ONLY_NOT_NATIVE",states:memo.size,count:String(n),cases:cases.length}));
function native(list,timeout,label){
  const start=performance.now();
  const p=spawnSync(process.argv[2],[],{input:encode(list),encoding:"utf8",timeout,maxBuffer:2*1024*1024});
  process.stdout.write(p.stdout||"");process.stderr.write(p.stderr||"");
  const passLines=(p.stdout||"").split(/\r?\n/).filter(s=>s.startsWith("PASS "));
  if(p.error||p.status!==0||passLines.length!==list.length||!(p.stdout||"").includes("WEAVING_RANK_NATIVE_PASS"))
    throw Error(label+" failed: "+String(p.error||p.signal||p.status));
  console.log(JSON.stringify({label,cases:list.length,elapsedMs:Math.round(performance.now()-start),verdict:"NATIVE_DIFFERENTIAL_PASS"}));
}
if(process.argv[2]==="--oracle-only")process.exit(0);
if(!process.argv[2])throw Error("driver path required, or --oracle-only");
native(cases,300000,"three-month");
if(process.argv.includes("--max-year")){
  // Lexicographic minimum is the concatenation of ordered month blocks.
  // No decimal serialization of the 9478-digit total count.
  const lengths=[...Array(44).fill(123),122,122,122];
  const w=lengths.flatMap((v,i)=>Array(v).fill(i+1));
  if(w.length!==5778)throw Error("max-year fixture length");
  native([{label:"max-year-rank-1",op:"R",lengths,k:1n,w,status:0,padding:0},
          {label:"max-year-unrank-1",op:"U",lengths,k:1n,w,status:0,padding:0}],600000,"maximum-year");
}
