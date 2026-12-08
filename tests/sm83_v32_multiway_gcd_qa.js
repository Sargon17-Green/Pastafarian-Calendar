// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፈተና፡ ዕፅ GCD ዘብዙኃን ቅርንጫፋት፡ ልክዕ ዘፍጻሜ ባሕቲታ።
'use strict';
function multi(B){
 const bytes=n=>Math.ceil(n.toString(16).length/2),gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
 const n=B.length;if(n>47||B.some(z=>z<=0n))throw Error("E_DOMAIN");if(!n)return {cost:0,nodes:0,maxArity:0,probes:0};
 const G=Array.from({length:n},()=>Array(n+1)),D=Array.from({length:n},()=>Array(n+1)),K=Array.from({length:n},()=>Array(n+1));
 for(let i=0;i<n;i++){G[i][i+1]=B[i];D[i][i+1]=0;for(let j=i+2;j<=n;j++)G[i][j]=gcd(G[i][j-1],B[j-1])}
 let probes=0;
 for(let w=2;w<=n;w++)for(let i=0;i+w<=n;i++){
  const j=i+w,g=G[i][j],p=Array(w+1).fill(Infinity),r=Array(w+1);p[0]=0;
  for(let b=i+1;b<=j;b++)for(let a=i;a<b;a++){
   if(a===i&&b===j)continue;
   const q=G[a][b]/g;const c=p[a-i]+3+bytes(q)+D[a][b];probes++;
   if(c<p[b-i]){p[b-i]=c;r[b-i]=a}
  }
  D[i][j]=p[w];let v=[];for(let b=j;b>i;){let a=r[b-i];v.unshift([a,b]);b=a}K[i][j]=v;
 }
 const p=Array(n+1).fill(Infinity),r=Array(n+1);p[0]=0;
 for(let b=1;b<=n;b++)for(let a=0;a<b;a++){let c=p[a]+3+bytes(G[a][b])+D[a][b];if(c<p[b]){p[b]=c;r[b]=a}}
 let nodes=0,maxArity=0,cost=0;
 function decode(a,b,parent){let q=G[a][b]/parent,g=q*parent;if(g!==G[a][b])throw Error("E_RATIO");cost+=3+bytes(q);nodes++;if(b-a===1){if(g!==B[a])throw Error("E_LEAF");return}maxArity=Math.max(maxArity,K[a][b].length);for(const [i,j] of K[a][b])decode(i,j,g)}
 for(let b=n;b>0;){let a=r[b];decode(a,b,1n);b=a}
 if(cost!==p[n])throw Error("E_COST");return {cost,nodes,maxArity,probes};
}
function brute(B){
 const bytes=n=>Math.ceil(n.toString(16).length/2),gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a};
 function partitions(a,b){if(a===b)return [[]];let out=[];for(let k=a+1;k<=b;k++)for(const tail of partitions(k,b))out.push([[a,k],...tail]);return out}
 function tree(a,b,parent){let g=B.slice(a,b).reduce(gcd),c=3+bytes(g/parent);if(b-a===1)return c;return c+Math.min(...partitions(a,b).filter(p=>p.length>1).map(p=>p.reduce((s,[i,j])=>s+tree(i,j,g),0)))}
 return Math.min(...partitions(0,B.length).map(p=>p.reduce((s,[a,b])=>s+tree(a,b,1n),0)));
}
function small(){let checks=0;function rec(B){if(multi(B).cost!==brute(B))throw Error("E_OPTIMAL");checks++;if(B.length<4)for(const z of [1n,6n,12n,65536n,131072n])rec([...B,z])}rec([]);return checks}
if(require.main===module){
 const seed=require('./sm83_v32_diagonal_qa.js').seed,tree=require('./sm83_v32_gcd_tree_qa.js').treeAudit;
 const cases=[[0,Array(47).fill(6)],[2000,Array(30).fill(123)],[0,[...Array(46).fill(123),120]]];
 const records=cases.map(([S,L])=>{const B=seed(S,L).B,r=multi(B),binary=tree(B).chosen;if(r.cost>binary)throw Error("E_BINARY");return {S,L:S+L.reduce((a,b)=>a+b,0),binary,...r}});
 console.log('HOST_V32_MULTIWAY_GCD='+JSON.stringify({checks:small(),records,scope:'FINAL_ONLY_MODELED_3_BYTE_HEADER'}));
}
module.exports={multi,brute,small};
