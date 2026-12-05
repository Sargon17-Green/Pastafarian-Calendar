// QA ONLY. Reverse cumulative gap transform, not production admission.
// Each row i gives F_i(t)=sum_{u=0}^t C(u+k_i-2,k_i-2)F_{i+1}(u+k_i-1).
// A new first symbol must follow the prior first: query F_i(n-1); otherwise F_i(n).
// Row limits are sum(profile[0:i]); all queried indices are within these bounds.
// Ledger counts table and binomial-cache entries before writing; separately counts
// bigint arithmetic and comparisons before doing them. Not production-equivalent
// or a whole-call scalar/bit/RSS ledger. Independent forward oracle is unmetered.
// Legacy group billing is tracked independently, never overridden; research trace
// past refusal is not an admitted production prefix. Only tiny tests weave fully.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
function check(ok,msg){if(!ok)throw Error(msg)}

function model(profile,rank,target,limit=5000000,scalarLimit=5000000){
 const m=profile.length,N=profile.reduce((a,b)=>a+b,0);check(m>=2&&m<=47&&profile.every(k=>Number.isInteger(k)&&k>=2&&k<=123)&&target>=1&&target<=N,"domain");
 let cells=0,ops=0,legacy=0,refusal=null;const charge=(n=1)=>{if(cells+n>limit)throw Error("aggregate-cell-budget");cells+=n};const op=(n=1)=>{if(ops+n>scalarLimit)throw Error("aggregate-scalar-budget");ops+=n};
 const sums=[0];for(const k of profile)sums.push(sums.at(-1)+k);
 const rows=Array(m+1);rows[m]=null;
 for(let i=m-1;i>=1;i--){const k=profile[i],row=[];let w=1n,acc=0n;for(let t=0;t<=sums[i];t++){charge();if(t){op(2);w=w*BigInt(t+k-2)/BigInt(t)}op(2);acc+=w*(i===m-1?1n:rows[i+1][t+k-1]);row.push(acc)}rows[i]=row}
 const factor=(n,i,constrained)=>i===m?1n:rows[i][n-(constrained?1:0)];
 // Cache exact binomial values, with all computed entries charged before insertion.
 const binoms=new Map();
 const choose=(n,k)=>{k=Math.min(k,n-k);const key=n*124+k;if(binoms.has(key))return binoms.get(key);charge();let v=1n;for(let j=1;j<=k;j++){op(2);v=v*BigInt(n-j+1)/BigInt(j)}binoms.set(key,v);return v};
 function count(rest,o,c){if(c===m)return 1n;let n=rest[c],v=1n;if(o===c)return factor(n,c+1,true);for(let i=c+1;i<o;i++){n+=rest[i];op();v*=choose(n-1,rest[i]-1)}op();return v*factor(n,o,false)}
 const total=count(profile,0,0);check(rank>=1n&&rank<=total,"rank");let rest=profile.slice();rest[0]--;let o=1,c=0,p=[1],snapshots={};
 function snap(){let label=p.at(-1),suffix=count(rest,o,c);return {prefix:p.slice(),month_id:label,day_in_month:p.filter(x=>x===label).length,legacy,cells,ops,rest:rest.slice(),opened:o,closed:c,rank:rank.toString(),suffix:suffix.toString()}}
 function bill(cost){if(!refusal&&legacy+cost>5000000)refusal={position:p.length+1,before:legacy,required:legacy+cost};legacy+=cost}
 if(target===1)snapshots[1]=snap();
 while(p.length<target){let n=rest.reduce((a,b)=>a+b,0),found=false;let active=false;
 for(let i=0;i<Math.min(m,o+1);i++){if(!rest[i]||(rest[i]===1&&i!==c))continue;if(i<o&&!active){bill(1+(m-o)*n);active=true}if(i===o)bill(1+(m-o-1)*n);
 let child=rest.slice();child[i]--;let no=Math.max(o,i+1),nc=c+Number(rest[i]===1);let block=count(child,no,nc);op();if(rank>block){op();rank-=block;continue}rest=child;o=no;c=nc;p.push(i+1);found=true;break}
 check(found,"no suffix");if([81,82,520,target].includes(p.length))snapshots[p.length]=snap()
 }
 return {total:total.toString(),prefix:p,snapshots,cells,ops,legacy,refusal,stage2_accepted:false,production_admission:false,full_weaving_computed:target===N}
}

function brute(profile){let a=profile.slice(),out=[],p=[],n=a.reduce((x,y)=>x+y,0);function visit(){if(p.length===n){for(let i=1;i<a.length;i++)if(p.indexOf(i)>p.indexOf(i+1)||p.lastIndexOf(i)>p.lastIndexOf(i+1))return;out.push(p.slice());return}for(let i=0;i<a.length;i++)if(a[i]){a[i]--;p.push(i+1);visit();p.pop();a[i]++}}visit();return out}

function forwardCount(rest,o,c){const m=rest.length;if(c===m)return 1n;let n=rest[c],base=1n;function choose(n,k){let v=1n;for(let j=1;j<=k;j++)v=v*BigInt(n-j+1)/BigInt(j);return v}for(let i=c+1;i<o;i++){n+=rest[i];base*=choose(n-1,rest[i]-1)}let hist=o===c?[0n,1n]:null,total=1n;for(let i=Math.max(o,c+1);i<m;i++){const k=rest[i],next=Array(n+k+1).fill(0n),weights=[1n];for(let t=1;t<=n;t++)weights.push(weights[t-1]*BigInt(t+k-2)/BigInt(t));let running=0n;total=0n;for(let gap=0;gap<=n;gap++){if(hist&&gap<hist.length)running+=hist[gap];let v=(hist?running:1n)*weights[n-gap];next[gap+1]=v;total+=v}hist=next;n+=k}return base*total}

function selftest(){let words=0,checks=0,refusals=0;for(const p of [[2,2],[2,3],[3,2],[3,3],[4,4],[4,5],[5,4],[2,2,2],[3,3,2],[2,2,2,2]]){const b=brute(p);words+=b.length;for(let i=0;i<b.length;i++)for(let pos=1;pos<=b[i].length;pos++){const a=model(p,BigInt(i+1),pos);check(a.total===String(b.length)&&String(a.prefix)===String(b[i].slice(0,pos)),"brute");let s=a.snapshots[pos];check(forwardCount(s.rest,s.opened,s.closed).toString()===s.suffix,"forward residual");checks++;if(a.cells>0){try{model(p,BigInt(i+1),pos,a.cells-1);throw Error("missing refusal")}catch(e){check(e.message==="aggregate-cell-budget","wrong refusal");refusals++}}}}return {words,checks,refusals}}
const small=selftest(); console.log(JSON.stringify({small}));
if(process.argv[2]){
const d=JSON.parse(readFileSync(process.argv[2],'utf8'));
check(d.project_id==='PC-BRANCH-CLOJURE-DUTCH'&&d.source_sha==='f7bdac4b655942e05a240c2f3277403f0862e675','pinned diagnostic input');
const a=model(d.profile,BigInt(d.weaving_rank),520);
const archived=JSON.parse(readFileSync(process.argv[3],'utf8'));
check(archived.project_id===d.project_id&&archived.source_sha===d.source_sha&&String(archived.profile)===String(d.profile)&&archived.weaving_rank===d.weaving_rank&&archived.production_weaving_total===d.weaving_total,'archived result identity');
check(a.total===d.weaving_total,'root');check(forwardCount(d.profile,0,0).toString()===a.total,'independent forward root');
for(const [p,hash,month,day,bill] of [[81,'2d44e8c3ba6770c498098be3a463df3941d1079ee8c0bfbdd9c2010b87be8e1a',20,4,4995675],[82,'3408b680fac534e4c34ef0d123b6f09e05314be31210d82f14d2a61e84d8c219',20,5,5002652],[520,'65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b',10,18,5218257]]){
const s=a.snapshots[p];check(createHash('sha256').update(s.prefix.join(',')).digest('hex')===hash,'independent archived gap prefix '+p);check(s.month_id===month&&s.day_in_month===day&&s.legacy===bill,'pilot '+p);check(forwardCount(s.rest,s.opened,s.closed).toString()===s.suffix,'forward suffix residual');}
check(a.refusal.position===82&&a.refusal.required===5002652,'legacy refusal');
const exact=model(d.profile,BigInt(d.weaving_rank),520,a.cells,a.ops);
check(JSON.stringify(exact)===JSON.stringify(a),'exact combined cap');
for(const [cellCap,scalarCap,expected] of [[a.cells-1,a.ops,'aggregate-cell-budget'],[a.cells,a.ops-1,'aggregate-scalar-budget']]){try{model(d.profile,BigInt(d.weaving_rank),520,cellCap,scalarCap);throw Error('missing canonical refusal')}catch(e){check(e.message===expected,'wrong canonical refusal: '+e.message)}}
console.log(JSON.stringify({...a,controls:{exact_combined:true,cell_one_under:true,scalar_one_under:true},status:'QA_AGGREGATE_MODEL_ONLY',source_sha:d.source_sha}));}
