// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፈተና፡ ዕፅ ዘGCD፡ ልክዐ መዝገበ ዝክር በፍጻሜ ባሕቲታ።
'use strict';
function treeAudit(B) {
 const bytes=n=>n===0n?0:Math.ceil(n.toString(16).length/2);
 const gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
 const n=B.length; if(!n)return {raw:0,chosen:0,nodes:0,depth:0,divisionCalls:0,fitFinalOnly:true};
 if(B.some(z=>z<=0n))throw Error("E_ZERO");
 const G=Array.from({length:n},()=>Array(n+1)),D=Array.from({length:n},()=>Array(n+1)),K=Array.from({length:n},()=>Array(n+1));
 let divisionCalls=0;const ratio=(x,y)=>{++divisionCalls;const q=x/y;if(q*y!==x)throw Error("E_RATIO");return q};
 for(let i=0;i<n;i++){G[i][i+1]=B[i];D[i][i+1]=0;for(let j=i+2;j<=n;j++)G[i][j]=gcd(G[i][j-1],B[j-1]);}
 for(let w=2;w<=n;w++)for(let i=0;i+w<=n;i++){const j=i+w,g=G[i][j];let best=Infinity,split=0;for(let k=i+1;k<j;k++){const c=6+bytes(ratio(G[i][k],g))+bytes(ratio(G[k][j],g))+D[i][k]+D[k][j];if(c<best){best=c;split=k}}D[i][j]=best;K[i][j]=split;}
 const P=Array(n+1).fill(Infinity),R=Array(n+1);P[0]=0;
 for(let i=0;i<n;i++)for(let j=i+1;j<=n;j++){const c=P[i]+3+bytes(G[i][j])+D[i][j];if(c<P[j]){P[j]=c;R[j]=i}}
 let nodes=0,depth=0,cost=0;function decode(i,j,parent,d){const q=ratio(G[i][j],parent),g=parent*q;cost+=3+bytes(q);++nodes;depth=Math.max(depth,d);if(j===i+1){if(g!==B[i])throw Error("E_LEAF");return}const k=K[i][j];decode(i,k,g,d+1);decode(k,j,g,d+1);}
 for(let j=n;j;){const i=R[j];decode(i,j,1n,1);j=i}if(cost!==P[n])throw Error("E_COST");
 return {raw:B.reduce((s,z)=>s+3+bytes(z),0),chosen:cost,nodes,depth,divisionCalls,fitFinalOnly:cost<=98134};
}
function brute(B){
 const bytes=n=>Math.ceil(n.toString(16).length/2),gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
 function trees(i,j,parent){let g=B[i];for(let k=i+1;k<j;k++)g=gcd(g,B[k]);let c=3+bytes(g/parent);if(j===i+1)return c;let best=Infinity;for(let k=i+1;k<j;k++)best=Math.min(best,trees(i,k,g)+trees(k,j,g));return c+best;}
 function forest(i){if(i===B.length)return 0;let b=Infinity;for(let j=i+1;j<=B.length;j++)b=Math.min(b,trees(i,j,1n)+forest(j));return b;}return forest(0);
}
function suite(seed,actual){
 let checks=0;function rec(B){if(treeAudit(B).chosen!==brute(B))throw Error("E_OPTIMAL");++checks;if(B.length<4)for(const z of [1n,6n,12n,65536n,131072n])rec([...B,z])}rec([]);
 const cases=[[0,Array(47).fill(6)],[2000,Array(30).fill(123)],[0,[...Array(46).fill(123),120]],...actual.map(r=>[0,r.lengths])];
 const records=cases.map(([S,L],i)=>{const t=seed(S,L);if(i>=3&&t.N!==BigInt(actual[i-3].count))throw Error("E_COUNT");return {S,L:S+L.reduce((a,b)=>a+b,0),...treeAudit(t.B)}});
 return {checks,records,scope:"FINAL_FRONTIER_ONLY; NO_LIVE_MEMORY_OR_T_VERDICT"};
}
if(require.main===module){const fs=require('node:fs'),assert=require('node:assert/strict');const data=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));assert.equal(data.schema,'sm83-v32-byte-bank-input-v1');assert.equal(data.pinnedOracleBlob,'25ba632e849c71428dcb068b6176a0289bab2e7b');assert.equal(data.actualPaths.length,6);const r=suite(require('./sm83_v32_diagonal_qa.js').seed,data.actualPaths);assert.equal(r.checks,781);console.log('HOST_V32_GCD_TREE=PASS '+JSON.stringify(r));}
module.exports={treeAudit,suite};
