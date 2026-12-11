// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ፍትነተ exact products፡ ወcost gate ዘfixed-width Karatsuba።
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const abs=x=>x<0n?-x:x,bytes=x=>x===0n?0:Math.ceil(abs(x).toString(16).length/2),sum=a=>a.reduce((s,x)=>s+x,0);
const thresholds=[1,2,4,8,16,32],Q=Array.from({length:512},(_,k)=>Math.floor(k*k/4));
const pow2=n=>{let p=1;while(p<n)p*=2;return p;},mask=n=>(1n<<BigInt(8*n))-1n;
function space(n,t){if(n<=t)return 8*n+32;return 2*n+32+Math.max(3*n+space(n/2,t),5*n+1);}
function equalPlan(n,t){if(n<=t)return {leafCalls:n*n,nodes:1,depth:1};const x=equalPlan(n/2,t);return {leafCalls:3*x.leafCalls,nodes:1+3*x.nodes,depth:1+x.depth};}
function plan(aw,bw,t){const a=Math.min(aw,bw),b=Math.max(aw,bw),p=pow2(a),blocks=Math.ceil(b/p),e=equalPlan(p,t);
 return {p,blocks,leafCalls:blocks*e.leafCalls,nodes:blocks*e.nodes,depth:e.depth,workspace:16+a+b+2*p+space(p,t)};}
class Arena{
 constructor(){this.live=0;this.peak=0;this.next=0;this.allocations=new Map();this.trace=crypto.createHash('sha256');this.leafCalls=0;this.nodes=0;this.depth=0;this.maxDepth=0;}
 alloc(size,kind){const id=this.next++;this.allocations.set(id,size);this.live+=size;this.peak=Math.max(this.peak,this.live);this.trace.update(JSON.stringify(['+',id,size,kind,this.live])+'\n');return id;}
 free(id){assert(this.allocations.has(id));this.live-=this.allocations.get(id);this.allocations.delete(id);this.trace.update(JSON.stringify(['-',id,this.live])+'\n');}
}
function equalMultiply(a,b,n,t,s){
 assert(a>=0n&&b>=0n&&a<=mask(n)&&b<=mask(n));s.nodes++;s.maxDepth=Math.max(s.maxDepth,++s.depth);
 const frame=s.alloc(32,'FRAME'),out=s.alloc(2*n,'OUTPUT');let value;
 if(n<=t){
  const work=s.alloc(6*n,'LEAF_U24'),acc=Array(2*n).fill(0),A=[],B=[];let x=a,y=b;
  for(let i=0;i<n;i++){A.push(Number(x&255n));B.push(Number(y&255n));x>>=8n;y>>=8n;}
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){acc[i+j]+=Q[A[i]+B[j]]-Q[Math.abs(A[i]-B[j])];s.leafCalls++;}
  let carry=0;value=0n;
  for(let i=0;i<acc.length;i++){const z=acc[i]+carry;assert(z<2**24);value|=BigInt(z&255)<<BigInt(8*i);carry=Math.floor(z/256);}
  assert.equal(carry,0);s.free(work);
 }else{
  const h=n/2,shift=BigInt(8*h),lo=mask(h),a0=a&lo,a1=a>>shift,b0=b&lo,b1=b>>shift;
  const z0=equalMultiply(a0,b0,h,t,s),z2=equalMultiply(a1,b1,h,t,s);
  const ad=s.alloc(h,'DIFF_A'),bd=s.alloc(h,'DIFF_B'),da=a1-a0,db=b1-b0;
  const zd=equalMultiply(abs(da),abs(db),h,t,s),mid=s.alloc(n+1,'MIDDLE');
  const signed=((da<0n)!==(db<0n)?-1n:1n)*zd.value,middle=z0.value+z2.value-signed;
  assert(middle>=0n&&middle<=mask(n+1));value=z0.value+(middle<<shift)+(z2.value<<(2n*shift));
  s.free(mid);s.free(zd.id);s.free(bd);s.free(ad);s.free(z2.id);s.free(z0.id);
 }
 s.free(frame);s.depth--;return {value,id:out};
}
function multiply(a,b,t){
 assert(a>=0n&&b>=0n&&thresholds.includes(t));
 if(a<=1n||b<=1n)return {value:a*b,leafCalls:0,nodes:0,peak:0,depth:0,traceSHA256:hash('FAST')};
 if(bytes(a)>bytes(b))[a,b]=[b,a];const aw=bytes(a),bw=bytes(b),p=pow2(aw),s=new Arena();
 const frame=s.alloc(16,'DISPATCH'),out=s.alloc(aw+bw,'WIDE_OUTPUT'),ap=s.alloc(p,'PAD_A'),bp=s.alloc(p,'PAD_B');
 let value=0n,remaining=b;
 for(let k=0;k<Math.ceil(bw/p);k++){const q=equalMultiply(a,remaining&mask(p),p,t,s);value+=q.value<<BigInt(8*p*k);remaining>>=BigInt(8*p);s.free(q.id);}
 assert.equal(remaining,0n);assert(value<=mask(aw+bw));s.free(bp);s.free(ap);s.free(out);s.free(frame);assert.equal(s.live,0);assert.equal(s.allocations.size,0);
 const expected=plan(aw,bw,t);assert.equal(s.leafCalls,expected.leafCalls);assert.equal(s.nodes,expected.nodes);assert.equal(s.peak,expected.workspace);assert.equal(s.maxDepth,expected.depth);
 return {value,leafCalls:s.leafCalls,nodes:s.nodes,peak:s.peak,depth:s.maxDepth,traceSHA256:s.trace.digest('hex')};
}
function pattern(n,kind){let z=0n;for(let i=0;i<n;i++){const b=kind===0?255:kind===1?(i%2?0:255):(17+73*i+29*n)%256;z|=BigInt(b)<<BigInt(8*i);}return z|(1n<<BigInt(8*(n-1)));}
function run(inputPath,outPath,widthPath){
 const started=Date.now(),deadline=()=>assert(Date.now()-started<480000,'E_WALL'),sourcePath=path.join(__dirname,'sm83_v32_unscaled_frontier_qa.js'),source=fs.readFileSync(sourcePath,'utf8');
 assert.equal(hash(source),'9c13ac6ae87ca23230f5ab870a2cc9f3c73f7587072d3de5c7bd78544648a3a5');
 const needle='p=product(c,right,s);';assert.equal(source.split(needle).length-1,2);
 const instrumented=source.replaceAll(needle,needle+'onProduct(c,right,p,d,j);');
 const inputRaw=fs.readFileSync(inputPath),input=JSON.parse(inputRaw),oracleRaw=fs.readFileSync(path.join(__dirname,'sm83_v32_shared_prefix_qa.js'));
 assert.equal(crypto.createHash('sha1').update('blob '+oracleRaw.length+'\0').update(oracleRaw).digest('hex'),input.pinnedOracleBlob);
 const oracle=new Function(oracleRaw.toString()+'\nreturn optimizedSuite(true);')();
 const nativePath=path.join(__dirname,'evidence/sm83_v32_fused_digit_20261211.json'),native=JSON.parse(fs.readFileSync(nativePath));
 assert.equal(native.result,'PASS');assert.equal(native.multiplyPairs,65536);assert.equal(native.romSHA256,'8b42f6b01adcd147bb601cd4a07b4f0c67806458a4dda28b3128bd6c4b5eeb3d');
 assert.equal(Math.min(...native.units.map(u=>u.routineT)),152);
 const products=[],profiles=[],costCache=new Map();let active=null;
 function cached(aw,bw,t){const k=[aw,bw,t].join('/');if(!costCache.has(k))costCache.set(k,plan(aw,bw,t));return costCache.get(k);}
 function start(tag){active={tag,calls:0,fast:0,schoolbookPairs:0,ordered:crypto.createHash('sha256'),widths:new Map(),sample:null,totals:Object.fromEntries(thresholds.map(t=>[t,{leafCalls:0,nodes:0,workspacePeak:0,maxDepth:0}]))};return active;}
 function onProduct(a,b,p,d,j){
  assert(active);active.calls++;const aw=bytes(a),bw=bytes(b),fast=a<=1n||b<=1n,key=[aw,bw,fast?1:0].join('/');active.widths.set(key,(active.widths.get(key)||0)+1);
  active.ordered.update(JSON.stringify([active.calls,d,j,aw,bw,fast])+'\n'+a.toString(16)+':'+b.toString(16)+':'+p.toString(16)+'\n');
  if(fast){active.fast++;return;}active.schoolbookPairs+=aw*bw;
  if(!active.sample||aw*bw>active.sample.area)active.sample={a,b,p,area:aw*bw,call:active.calls,d,j};
  for(const t of thresholds){const q=cached(aw,bw,t),z=active.totals[t];z.leafCalls+=q.leafCalls;z.nodes+=q.nodes;z.workspacePeak=Math.max(z.workspacePeak,q.workspace);z.maxDepth=Math.max(z.maxDepth,q.depth);}
 }
 const module={exports:{}};new Function('require','module','exports','__filename','__dirname','onProduct',instrumented)(require,module,module.exports,sourcePath,__dirname,onProduct);
 const api=module.exports;
 function productTest(a,b,tag,replay=null){for(const threshold of thresholds){deadline();const p=multiply(a,b,threshold);assert.equal(p.value,a*b);
  products.push({tag,replay,threshold,aBytes:bytes(a),bBytes:bytes(b),aSHA256:hash(a.toString(16)),bSHA256:hash(b.toString(16)),productSHA256:hash(p.value.toString(16)),leafCalls:p.leafCalls,nodes:p.nodes,workspacePeak:p.peak,depth:p.depth,allocationTraceSHA256:p.traceSHA256});}}
 const edges=[[1,1],[2,3],[7,31],[17,128],[65,105],[105,3936],[128,128],[3,4096]];
 for(const [a,b] of edges)for(let k=0;k<3;k++)productTest(pattern(a,k),pattern(b,(k+1)%3),'EDGE_'+a+'_'+b+'_'+k);
 for(const [a,b] of [[0n,0n],[0n,255n],[1n,1n],[1n,(1n<<800n)-1n]])productTest(a,b,'FAST');
 const edgeProducts=products.length,widthRows=['phase,a_bytes,b_bytes,fast,count'];
 function finish(p){
  for(const [key,count] of [...p.widths].sort((a,b)=>{const x=a[0].split('/').map(Number),y=b[0].split('/').map(Number);return x[0]-y[0]||x[1]-y[1]||x[2]-y[2];}))widthRows.push(p.tag+','+key.split('/').join(',')+','+count);
  if(p.sample)productTest(p.sample.a,p.sample.b,p.tag,{call:p.sample.call,d:p.sample.d,j:p.sample.j});
  for(const x of Object.values(p.totals)){assert(Number.isSafeInteger(x.leafCalls)&&Number.isSafeInteger(x.leafCalls*152));x.leafRoutine152TLower=x.leafCalls*152;x.budgetT=8426880000;}
  const r={tag:p.tag,calls:p.calls,fast:p.fast,schoolbookPairs:p.schoolbookPairs,widthBins:p.widths.size,orderedOperandsAndWidthsSHA256:p.ordered.digest('hex'),totals:p.totals};profiles.push(r);return r;
 }
 const cases=[{tag:'L282',S:0,L:Array(47).fill(6)},{tag:'S2000L5690',S:2000,L:Array(30).fill(123)},
  {tag:'L5778',S:0,L:[...Array(46).fill(123),120]},...input.actual.map(a=>({tag:'actual'+a.path,S:0,L:a.lengths,actual:a}))];
 const suites=[];
 for(const c of cases){deadline();const p=start(c.tag+'_COUNT'),t=api.seed(c.S,c.L);assert.equal(t.N,oracle.suffix(c.S,c.L,0,{slots:0,ops:0}));assert.equal(p.schoolbookPairs,t.stats.widePairs);const count=finish(p);
  const r={tag:c.tag,S:c.S,lengths:c.L,Nbits:t.N.toString(2).length,countSHA256:hash(t.N.toString(16)),frontierRawPeak:t.stats.frontierPeak,frontierAliasPeak:t.stats.aliasAdjustedFrontierPeak,countProfile:count.tag,words:[]};
  const jobs=c.actual?[{rank:BigInt(c.actual.rank),hash:c.actual.wordSHA256}]:c.S===0?
    [1n,(t.N+1n)/2n,t.N].map((rank,i)=>({rank,hash:input.synthetic.find(z=>z.total===sum(c.L)).wordSHA256[i]})):[];
  if(c.actual)assert.equal(t.N.toString(),c.actual.count);
  for(let i=0;i<jobs.length;i++){deadline();const j=jobs[i],p=start(c.tag+'_WORD_'+i),u=api.unrank(c.L,j.rank,t);assert.equal(u.wordSHA256,j.hash);assert.equal(p.schoolbookPairs,u.stats.widePairs);const q=finish(p);r.words.push({rankSHA256:hash(j.rank.toString()),wordSHA256:u.wordSHA256,profile:q.tag});}
  suites.push(r);console.log('KARATSUBA_GATE_CASE=PASS '+JSON.stringify({tag:r.tag,cells:count.calls,widthBins:count.widthBins,schoolbook:count.schoolbookPairs,leafT1:count.totals[1].leafCalls,T152:count.totals[1].leafRoutine152TLower,workspace:count.totals[1].workspacePeak,words:r.words.length}));
 }
 const widths=Buffer.from(widthRows.join('\n')+'\n'),packed=zlib.gzipSync(widths,{level:9});fs.writeFileSync(widthPath,packed);assert(zlib.gunzipSync(packed).equals(widths));
 const sources=['tests/sm83_v32_karatsuba_gate_qa.js','tests/sm83_v32_unscaled_frontier_qa.js','tests/sm83_v32_shared_prefix_qa.js','tests/evidence/sm83_v32_unscaled_inputs_20261211.json','tests/evidence/sm83_v32_fused_digit_20261211.json'];
 const report={schema:'sm83-v32-karatsuba-gate-v1',projectID:'PC-BRANCH-SM83-ASSEMBLY-GEEZ',result:'PASS',sourceSHA:process.env.GITHUB_SHA||require('node:child_process').execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),
  sourceSHA256:Object.fromEntries(sources.map(p=>[p,hash(fs.readFileSync(path.join(root,p)))])),thresholds,edgeProducts,actualOperandProducts:products.length-edgeProducts,products,profiles,suites,
  histogram:{rows:widthRows.length-1,plainBytes:widths.length,plainSHA256:hash(widths),gzipBytes:packed.length,gzipSHA256:hash(packed)},
  nativeLeaf:{routine:'V32QSMul8',minRoutineT:152,minCallInclusiveT:176,romSHA256:native.romSHA256,reusedAcceptedEvidence:true},
  algorithm:'PAD_SHORT_TO_POWER_OF_TWO;LONG_BLOCKS_SAME_WIDTH;SIGNED_DIFFERENCE_KARATSUBA;FIXED_LEAF_LOOPS_INCLUDE_ZERO_LIMBS',
  fullFrontierArithmetic:'PINNED_UNSCALED_BIGINT_REFERENCE_WITH_EXACT_OPERAND_WIDTH_COST_MODEL',allFrontierProductsExecutedByKaratsuba:false,
  representativeProductsExecutedByKaratsuba:true,workspaceModel:'EXPLICIT_COPY_OUT_ARENA_EXCLUDES_CALLER_FRONTIER_AND_PREFIX',
  targetNativeExecuted:false,fullStageAccepted:false,elapsedMS:Date.now()-started};
 fs.writeFileSync(outPath,JSON.stringify(report,null,2)+'\n');console.log('HOST_V32_KARATSUBA_GATE=PASS '+JSON.stringify({edgeProducts,actualOperandProducts:report.actualOperandProducts,profiles:profiles.length,histogram:report.histogram}));
}
if(require.main===module)run(process.argv[2],process.argv[3],process.argv[4]);
module.exports={multiply,plan,equalPlan,space};
