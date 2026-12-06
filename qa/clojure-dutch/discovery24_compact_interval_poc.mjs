// QA only: compact interval arithmetic; no whole-call precharge or exact fallback claim.
import {readFileSync} from 'node:fs';
// QA-only: positive dyadic interval [lo*2^e, hi*2^e]; no expanded stored endpoints.
// Bounds cover mantissas only; exact input conversion and independent QA comparisons are external.
function arithmetic(bits){
 const B=BigInt(bits),bl=x=>x===0n?0:x.toString(2).length;
 let ops=0,peak=0,peakTransient=0,alignments=0;
 function observe(x){peakTransient=Math.max(peakTransient,bl(x));return x}
 function down(x,s){return s>=bl(x)?0n:x>>BigInt(s)}
 function up(x,s){if(!x||!s)return x;if(s>=bl(x))return 1n;let q=x>>BigInt(s);return q+NumberBig(x!==(q<<BigInt(s)))}
 const NumberBig=x=>x?1n:0n;
 function norm(l,h,e){if(l<0n||h<l||e<0)throw Error("interval");observe(h);while(bl(h)>bits){let s=bl(h)-bits;l=down(l,s);h=up(h,s);e+=s}if(h===0n)e=0;peak=Math.max(peak,bl(h));return [l,h,e]}
 const from=x=>norm(x,x,0);
 function align(x,e){let s=e-x[2];if(s<0)throw Error("alignment");alignments++;return [down(x[0],s),up(x[1],s)]}
 function add(a,b){ops++;let e=Math.max(a[2],b[2]),x=align(a,e),y=align(b,e);return norm(x[0]+y[0],x[1]+y[1],e)}
 function mul(a,b){ops++;return norm(a[0]*b[0],a[1]*b[1],a[2]+b[2])}
 function sub(a,b){ops++;let e=Math.max(a[2],b[2]),x=align(a,e),y=align(b,e);return norm(x[0]>y[1]?x[0]-y[1]:0n,x[1]>y[0]?x[1]-y[0]:0n,e)}
 function cmp(x,e,y,f){if(x===0n||y===0n)return x===y?0:x===0n?-1:1;let u=bl(x)+e,v=bl(y)+f;if(u!==v)return Math.sign(u-v);if(e>f)x=observe(x<<BigInt(e-f));else if(f>e)y=observe(y<<BigInt(f-e));return x===y?0:x<y?-1:1}
 const lowerGreater=(a,b)=>cmp(a[0],a[2],b[1],b[2])>0;
 const upperLE=(a,b)=>cmp(a[1],a[2],b[0],b[2])<=0;
 const contains=(a,v)=>cmp(a[0],a[2],v,0)<=0&&cmp(a[1],a[2],v,0)>=0;
 const exact=a=>a[0]===a[1];
 const widthBits=a=>bl(a[1]-a[0])+(a[1]===a[0]?0:a[2]);
 return {from,add,mul,sub,lowerGreater,upperLE,contains,exact,widthBits,stats:()=>({ops,peak,peakTransient,alignments})};
}

function experiment(d){
 const ensure=(x,m)=>{if(!x)throw Error(m)};
 function model(p,rank,target,bits){
  const m=p.length,sums=[0];for(const k of p)sums.push(sums.at(-1)+k);
  const A=arithmetic(bits), {from,add,mul,sub,lowerGreater,upperLE,contains,exact:singleton}=A;
  const one=from(1n),rows=Array(m+1);for(let i=m-1;i>=1;i--){let w=1n,acc=from(0n),row=[];const k=p[i];for(let t=0;t<=sums[i];t++){if(t)w=w*BigInt(t+k-2)/BigInt(t);acc=add(acc,mul(from(w),i===m-1?one:rows[i+1][t+k-1]));row.push(acc)}rows[i]=row}
  const cache=new Map();function choose(n,k){k=Math.min(k,n-k);let key=n*124+k;if(cache.has(key))return cache.get(key);let v=1n;for(let j=1;j<=k;j++)v=v*BigInt(n-j+1)/BigInt(j);cache.set(key,v);return v}
  function count(rest,o,c){if(c===m)return one;let n=rest[c],v=one;const factor=(n,i,constrained)=>i===m?one:rows[i][n-Number(constrained)];if(o===c)return factor(n,c+1,true);for(let i=c+1;i<o;i++){n+=rest[i];let w=choose(n-1,rest[i]-1);v=mul(v,from(w))}return mul(v,factor(n,o,false))}
  const root=count(p,0,0);let r=from(rank),rest=p.slice(),o=1,c=0,prefix=[1],legacy=0,firstRefusal=null,ambiguous=null,checkpoints={};rest[0]--;
  ensure(rank>=1n&&!lowerGreater(from(rank),root),"rank range");
  function bill(cost){if(!firstRefusal&&legacy+cost>5000000)firstRefusal={position:prefix.length+1,before:legacy,required:legacy+cost};legacy+=cost}
  function snap(){let suffix=count(rest,o,c);checkpoints[prefix.length]={rootExact:singleton(root),rankExact:singleton(r),suffixExact:singleton(suffix),legacy};}
  if(target===1)snap();
  if(!upperLE(from(rank),root))ambiguous={position:1,reason:"root admission"};
  outer:while(!ambiguous&&prefix.length<target){let n=rest.reduce((a,b)=>a+b,0),active=false,found=false;for(let i=0;i<Math.min(m,o+1);i++){if(!rest[i]||(rest[i]===1&&i!==c))continue;if(i<o&&!active){bill(1+(m-o)*n);active=true}if(i===o)bill(1+(m-o-1)*n);
   let child=rest.slice();child[i]--;let no=Math.max(o,i+1),nc=c+Number(rest[i]===1),b=count(child,no,nc);
   if(lowerGreater(r,b)){r=sub(r,b);continue}
   if(upperLE(r,b)){rest=child;o=no;c=nc;prefix.push(i+1);found=true;break}
   ambiguous={position:prefix.length+1,reason:"overlap"};break outer;
  }ensure(found,"no suffix");if([81,82,520,target].includes(prefix.length))snap()}
  let exact=!ambiguous&&singleton(root)&&singleton(r)&&singleton(count(rest,o,c));return {root,rank:r,prefix,checkpoints,firstRefusal,ambiguous,stats:A.stats(),exact,emitted:exact?prefix:null};
 }
 function brute(p){let a=p.slice(),out=[],w=[],n=a.reduce((x,y)=>x+y,0);function visit(){if(w.length===n){for(let i=1;i<a.length;i++)if(w.indexOf(i)>w.indexOf(i+1)||w.lastIndexOf(i)>w.lastIndexOf(i+1))return;out.push(w.slice());return}for(let i=0;i<a.length;i++)if(a[i]){a[i]--;w.push(i+1);visit();w.pop();a[i]++}}visit();return out}
 let tiny=0,ambiguousTiny=0;for(const p of [[2,2],[2,3],[3,2],[3,3],[4,4],[2,2,2],[3,3,2],[2,2,2,2]]){const b=brute(p);for(let i=0;i<b.length;i++){for(let pos=1;pos<=b[i].length;pos++){let x=model(p,BigInt(i+1),pos,64);ensure(x.exact&&String(x.emitted)===String(b[i].slice(0,pos))&&arithmetic(64).contains(x.root,BigInt(b.length)),"tiny exact");tiny++;let y=model(p,BigInt(i+1),pos,2);ensure(arithmetic(2).contains(y.root,BigInt(b.length)),"tiny enclosure");ensure(String(y.prefix)===String(b[i].slice(0,y.prefix.length)),"tiny certified prefix");if(!y.exact){ensure(y.emitted===null,"leak");ambiguousTiny++}}}}
 const canonical=[];for(const bits of [64,256,1024,4096]){let x=model(d.profile,BigInt(d.weaving_rank),520,bits);ensure(arithmetic(bits).contains(x.root,BigInt(d.weaving_total)),"root enclosure");ensure(!x.exact&&x.emitted===null,"unexpected exact witness");canonical.push({bits,certifiedPrefixLength:x.prefix.length,rootWidthBits:arithmetic(bits).widthBits(x.root),ambiguous:x.ambiguous,checkpoints:x.checkpoints,firstRefusal:x.firstRefusal,stats:x.stats,prefix:x.prefix,numericWitness:false})}
 return {status:"COMPACT_INTERVAL_QA_ONLY",tiny,ambiguousTiny,canonical,wholeCallMetered:false,legacyEquivalence:false,exactFallback:"NOT_IMPLEMENTED",stage2Accepted:false};
}
const d=JSON.parse(readFileSync(process.argv[2],'utf8'));
if(d.project_id!=='PC-BRANCH-CLOJURE-DUTCH'||d.source_sha!=='f7bdac4b655942e05a240c2f3277403f0862e675')throw Error('input identity');
console.log(JSON.stringify(experiment(d)));
