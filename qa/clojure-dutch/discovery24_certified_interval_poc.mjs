// QA ONLY: directed integer rounding; expanded BigInt endpoints, NOT a compact mantissa implementation.
// No numeric witness on ambiguous admission, comparison, or non-singleton root/residual.
// Candidate arithmetic count excludes weight/cache/planning/transients; no whole-call cap claim.
import {readFileSync} from 'node:fs';
function experiment(d){
 const ensure=(x,m)=>{if(!x)throw Error(m)};
 function model(p,rank,target,bits){
  const m=p.length,sums=[0];for(const k of p)sums.push(sums.at(-1)+k);
  let rounds=0,ops=0;const R=(l,h)=>{ensure(l<=h,"inverted");const width=(h<0n?-l:h).toString(2).length;let shift=BigInt(Math.max(0,width-bits));if(!shift)return [l,h];let unit=1n<<shift;rounds++;return [(l>>shift)<<shift,((h+unit-1n)>>shift)<<shift]};
  const add=(a,b)=>{ops++;return R(a[0]+b[0],a[1]+b[1])};
  const mul=(a,b)=>{ops++;ensure(a[0]>=0n&&b[0]>=0n,"negative product");return R(a[0]*b[0],a[1]*b[1])};
  const one=[1n,1n],rows=Array(m+1);for(let i=m-1;i>=1;i--){let w=1n,acc=[0n,0n],row=[];const k=p[i];for(let t=0;t<=sums[i];t++){if(t)w=w*BigInt(t+k-2)/BigInt(t);acc=add(acc,mul([w,w],i===m-1?one:rows[i+1][t+k-1]));row.push(acc)}rows[i]=row}
  const cache=new Map();function choose(n,k){k=Math.min(k,n-k);let key=n*124+k;if(cache.has(key))return cache.get(key);let v=1n;for(let j=1;j<=k;j++)v=v*BigInt(n-j+1)/BigInt(j);cache.set(key,v);return v}
  function count(rest,o,c){if(c===m)return one;let n=rest[c],v=one;const factor=(n,i,constrained)=>i===m?one:rows[i][n-Number(constrained)];if(o===c)return factor(n,c+1,true);for(let i=c+1;i<o;i++){n+=rest[i];let w=choose(n-1,rest[i]-1);v=mul(v,[w,w])}return mul(v,factor(n,o,false))}
  const root=count(p,0,0);let r=[rank,rank],rest=p.slice(),o=1,c=0,prefix=[1],legacy=0,firstRefusal=null,ambiguous=null,checkpoints={};rest[0]--;
  ensure(rank>=1n&&rank<=root[1],"rank range");
  function bill(cost){if(!firstRefusal&&legacy+cost>5000000)firstRefusal={position:prefix.length+1,before:legacy,required:legacy+cost};legacy+=cost}
  function snap(){let suffix=count(rest,o,c);checkpoints[prefix.length]={rootExact:root[0]===root[1],rankExact:r[0]===r[1],suffixExact:suffix[0]===suffix[1],legacy};}
  if(target===1)snap();
  if(rank>root[0])ambiguous={position:1,reason:"root admission"};
  outer:while(!ambiguous&&prefix.length<target){let n=rest.reduce((a,b)=>a+b,0),active=false,found=false;for(let i=0;i<Math.min(m,o+1);i++){if(!rest[i]||(rest[i]===1&&i!==c))continue;if(i<o&&!active){bill(1+(m-o)*n);active=true}if(i===o)bill(1+(m-o-1)*n);
   let child=rest.slice();child[i]--;let no=Math.max(o,i+1),nc=c+Number(rest[i]===1),b=count(child,no,nc);
   if(r[0]>b[1]){r=R(r[0]-b[1],r[1]-b[0]);continue}
   if(r[1]<=b[0]){rest=child;o=no;c=nc;prefix.push(i+1);found=true;break}
   ambiguous={position:prefix.length+1,reason:"overlap"};break outer;
  }ensure(found,"no suffix");if([81,82,520,target].includes(prefix.length))snap()}
  let exact=!ambiguous&&root[0]===root[1]&&r[0]===r[1]&&count(rest,o,c).every((x,_,ar)=>x===ar[0]);return {root,rank:r,prefix,checkpoints,firstRefusal,ambiguous,ops,rounds,exact,emitted:exact?prefix:null};
 }
 function brute(p){let a=p.slice(),out=[],w=[],n=a.reduce((x,y)=>x+y,0);function visit(){if(w.length===n){for(let i=1;i<a.length;i++)if(w.indexOf(i)>w.indexOf(i+1)||w.lastIndexOf(i)>w.lastIndexOf(i+1))return;out.push(w.slice());return}for(let i=0;i<a.length;i++)if(a[i]){a[i]--;w.push(i+1);visit();w.pop();a[i]++}}visit();return out}
 let tiny=0,ambiguousTiny=0;for(const p of [[2,2],[2,3],[3,2],[3,3],[4,4],[2,2,2],[3,3,2],[2,2,2,2]]){const b=brute(p);for(let i=0;i<b.length;i++){for(let pos=1;pos<=b[i].length;pos++){let x=model(p,BigInt(i+1),pos,64);ensure(x.exact&&String(x.emitted)===String(b[i].slice(0,pos))&&x.root[0]===BigInt(b.length),"tiny exact");tiny++;let y=model(p,BigInt(i+1),pos,2);ensure(y.root[0]<=BigInt(b.length)&&BigInt(b.length)<=y.root[1],"tiny enclosure");ensure(String(y.prefix)===String(b[i].slice(0,y.prefix.length)),"tiny certified prefix");if(!y.exact){ensure(y.emitted===null,"leak");ambiguousTiny++}}}}
 const canonical=[];for(const bits of [64,256,1024,4096]){let x=model(d.profile,BigInt(d.weaving_rank),520,bits);ensure(x.root[0]<=BigInt(d.weaving_total)&&BigInt(d.weaving_total)<=x.root[1],"root enclosure");ensure(!x.exact&&x.emitted===null,"unexpected exact witness");canonical.push({bits,certifiedPrefixLength:x.prefix.length,rootWidthBits:(x.root[1]-x.root[0]).toString(2).length,ambiguous:x.ambiguous,checkpoints:x.checkpoints,firstRefusal:x.firstRefusal,ops:x.ops,rounds:x.rounds,numericWitness:false})}
 return {status:"CERTIFIED_INTERVAL_DECISION_QA_ONLY",tiny,ambiguousTiny,canonical,wholeCallMetered:false,legacyEquivalence:false,exactFallback:"NOT_IMPLEMENTED",stage2Accepted:false};
}
const d=JSON.parse(readFileSync(process.argv[2],'utf8'));
if(d.project_id!=='PC-BRANCH-CLOJURE-DUTCH'||d.source_sha!=='f7bdac4b655942e05a240c2f3277403f0862e675')throw Error('input identity');
console.log(JSON.stringify(experiment(d)));
