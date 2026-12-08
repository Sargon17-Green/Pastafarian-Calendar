// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፈተና፡ ዕፅ GCD ዘኢይትሐበር በተራ፡ መለለዪ ቅጠል ወልክዕ።
'use strict';
function grouped(B){
 const bytes=n=>Math.ceil(n.toString(16).length/2),gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
 if(B.some(z=>z<=0n)||B.length>47)throw Error("E_DOMAIN");
 const roots=B.map((g,i)=>({g,i,id:i})),cache=new Map();let next=B.length;
 const edge=(g,p)=>{if(g%p)throw Error("E_RATIO");return 3+bytes(g/p)};
 let merges=0,probes=0;
 while(true){let best=0,ai=-1,bi=-1,bg=0n;
 for(let i=0;i<roots.length;i++)for(let j=i+1;j<roots.length;j++){const a=roots[i],b=roots[j],key=[a.id,b.id].sort((x,y)=>x-y).join(":");let r=cache.get(key);if(!r){const g=gcd(a.g,b.g);r={g,saving:edge(a.g,1n)+edge(b.g,1n)-edge(g,1n)-edge(a.g,g)-edge(b.g,g)};cache.set(key,r);++probes}if(r.saving>best){best=r.saving;ai=i;bi=j;bg=r.g}}
 if(ai<0)break;const a=roots[ai],b=roots[bi];roots.splice(bi,1);roots[ai]={g:bg,a,b,id:next++};++merges;
 }
 const out=Array(B.length),seen=new Set();let cost=1,depth=0,nodes=0;
 function read(t,p,d){const q=t.g/p;if(q*p!==t.g)throw Error("E_RATIO");const g=q*p;cost+=3+bytes(q);depth=Math.max(depth,d);++nodes;if(t.i!==undefined){cost++;if(seen.has(t.i))throw Error("E_DUP");seen.add(t.i);out[t.i]=g;}else{read(t.a,g,d+1);read(t.b,g,d+1)}}
 roots.forEach(t=>read(t,1n,1));if(out.some((x,i)=>x!==B[i])||seen.size!==B.length)throw Error("E_DECODE");
 return {cost,merges,probes,depth,nodes,raw:1+B.reduce((s,z)=>s+4+bytes(z),0)};
}
function suite(){let checks=0;function rec(B){const r=grouped(B);if(r.cost>r.raw)throw Error("E_GROW");checks++;if(B.length<4)for(const x of [1n,6n,12n,65536n,131072n])rec([...B,x])}rec([]);const x=2n**512n*3n**64n,y=5n**400n;const test=grouped([x*11n,y*13n,x*17n,y*19n]);if(test.merges!==2)throw Error("E_NONCONTIG");return {checks,test};}
if(require.main===module){const fs=require('node:fs'),assert=require('node:assert/strict');const d=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));assert.equal(d.schema,'sm83-v32-byte-bank-input-v1');assert.equal(d.pinnedOracleBlob,'25ba632e849c71428dcb068b6176a0289bab2e7b');assert.equal(d.actualPaths.length,6);const seed=require('./sm83_v32_diagonal_qa.js').seed;const cases=[[0,Array(47).fill(6)],[2000,Array(30).fill(123)],[0,[...Array(46).fill(123),120]],...d.actualPaths.map(r=>[0,r.lengths])];const records=cases.map(([S,L],i)=>{const t=seed(S,L);if(i>=3)assert.equal(t.N,BigInt(d.actualPaths[i-3].count));const r=grouped(t.B);assert(r.cost<=r.raw);return {S,L:S+L.reduce((a,b)=>a+b,0),...r}});console.log('HOST_V32_GROUPED_GCD='+JSON.stringify({...suite(),records,scope:'FINAL_ONLY'}));}
module.exports={grouped,suite};
