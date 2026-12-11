// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// Exact finite-window inverse kernel፤ አልቦ degree truncation።
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {choose,fresh}=require('./sm83_v32_unscaled_frontier_qa.js');
const root=path.resolve(__dirname,'..'),sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const abs=x=>x<0n?-x:x,bytes=x=>x===0n?0:Math.ceil(abs(x).toString(16).length/2),sum=a=>a.reduce((s,x)=>s+x,0);
function ordinaryChoose(n,k){if(n<k)return 0n;let z=1n;for(let i=1;i<=k;i++)z=z*BigInt(n-i+1)/BigInt(i);return z;}
function dimensions(S,L){assert(Number.isInteger(S)&&S>=0&&L.length<=47&&S+sum(L)<=5778&&L.every(x=>Number.isInteger(x)&&x>=2&&x<=123));const v=L.map(x=>x-1),y=[S];for(const x of v)y.push(y.at(-1)+x);return {v,y};}
function stats(){return {coefficient:fresh(),kernelMultiplies:0,kernelPairs:0,kernelAdds:0,kernelAddBytes:0,applyMultiplies:0,applyPairs:0,applyAdds:0,applyAddBytes:0,
 kernels:0,extensions:0,applications:0,rows:0,statePeak:0,aliasStatePeak:0,kernelPeak:0,moduleLivePeak:0,maxKernelBits:0,checkpoints:0,checkpointBytesWritten:0,traceEvents:0};}
class Ledger{
 constructor(m,B){this.m=m;this.B=B;this.s=stats();this.state=0;this.kernel=0;this.metadata=12*m+66+8*sum(Array.from({length:m},(_,j)=>Math.min(B,m-j)));this.trace=crypto.createHash('sha256');}
 live(...temp){this.s.statePeak=Math.max(this.s.statePeak,this.state);this.s.kernelPeak=Math.max(this.s.kernelPeak,this.kernel);this.s.moduleLivePeak=Math.max(this.s.moduleLivePeak,this.state+this.kernel+this.metadata+sum(temp.map(bytes)));}
 mul(a,b,kind){if(abs(a)>1n&&abs(b)>1n){this.s[kind+'Multiplies']++;this.s[kind+'Pairs']+=bytes(a)*bytes(b);}const z=a*b;this.live(a,b,z);return z;}
 add(a,b,kind){this.s[kind+'Adds']++;this.s[kind+'AddBytes']+=Math.max(bytes(a),bytes(b));const z=a+b;this.live(a,b,z);return z;}
 mark(tag,fields){this.trace.update(JSON.stringify([tag,...fields,this.state,this.kernel,this.s.moduleLivePeak])+'\n');this.s.traceEvents++;}
 stateNow(U,a,boundary){this.state=sum(U.map(bytes));const alias=boundary&&a<U.length-1&&U[a]===U[a+1]?bytes(U[a]):0;this.s.aliasStatePeak=Math.max(this.s.aliasStatePeak,this.state-alias);this.live();}
 finish(){return {...this.s,metadataBytes:this.metadata,orderedTraceSHA256:this.trace.digest('hex')};}
}
class Kernel{
 constructor(v,y,d,a,B,ledger){this.v=v;this.y=y;this.d=d;this.a=a;this.B=B;this.l=ledger;this.h=0;this.H=v.map((_,j)=>Array(Math.min(B,v.length-j)+1).fill(0n));this.weights=[];ledger.kernel=0;ledger.s.kernels++;}
 extend(){
  assert(this.h<this.B);const {v,y,d,l}=this,t=this.h,weights=Array(v.length).fill(0n);
  // K_(t+1)=B_(d+t)*K_t፤ ascending j ይዕቀብ ቀዳሚ right row።
  for(let j=this.a;j<v.length;j++){
   const x=y[j]-d-t;assert(x>=0);const c=choose(x+v[j]-1,v[j]-1,l.s.coefficient);weights[j]=c;l.live(c,c,5778n);
   for(let k=1;k<=Math.min(t+1,v.length-j);k++){
    const right=k===1?1n:this.H[j+1][k-1],old=this.H[j][k],p=l.mul(c,right,'kernel'),z=l.add(old,p,'kernel');
    this.H[j][k]=z;l.kernel+=bytes(z)-bytes(old);l.live(c,p,z);l.s.maxKernelBits=Math.max(l.s.maxKernelBits,z===0n?0:z.toString(2).length);
   }
  }
  this.weights.push(weights);this.h++;l.s.extensions++;l.mark('EXTEND',[d,this.h,this.a]);
  // Hockey-stick በoracle ዘርእሱ፤ አኮ የtarget coefficient generation።
  for(let j=this.a;j<v.length;j++){const x=y[j]-d;assert.equal(this.H[j][1],ordinaryChoose(x+v[j],v[j])-ordinaryChoose(x-this.h+v[j],v[j]));}
 }
 ensure(h){while(this.h<h)this.extend();assert.equal(this.h,h);return this;}
 drop(j){for(const x of this.H[j])this.l.kernel-=bytes(x);this.H[j].fill(0n);this.a=j+1;}
 row(U,j,solve=false,terminal=1n){
  const l=this.l;let z=U[j];
  for(let k=1;k<=Math.min(this.h,this.v.length-j);k++){
   const right=j+k===this.v.length?terminal:U[j+k],c=this.H[j][k],p=l.mul(c,right,'apply');
   const sign=(k%2?-1:1)*(solve?-1:1);z=l.add(z,BigInt(sign)*p,'apply');
  }
  l.s.rows++;l.mark(solve?'SOLVE':'ROW',[this.d,this.h,j,bytes(z),sha(z.toString(16))]);return z;
 }
 apply(U,solve=false,terminal=1n){
  const out=U.slice(),order=Array.from({length:U.length-this.a},(_,k)=>this.a+k);if(solve)order.reverse();
  for(const j of order){const z=this.row(out,j,solve,terminal);this.l.state+=bytes(z)-bytes(out[j]);out[j]=z;this.l.live();}
  this.l.s.applications++;return out;
 }
}
function rawStep(U,weights,a,inverse,terminal=1n){const out=U.slice(),order=Array.from({length:U.length-a},(_,k)=>a+k);if(!inverse)order.reverse();for(const j of order)out[j]+=(inverse?-1n:1n)*weights[j]*(j===U.length-1?terminal:out[j+1]);return out;}
function seed(S,L,B=2){
 const {v,y}=dimensions(S,L),l=new Ledger(L.length,B);let U=L.map(()=>0n),a=L.length-1,blocks=0;
 for(let start=L.length?y.at(-2):-1;start>=0;){
  while(a&&y[a-1]>=start)a--;const end=Math.max(0,start-B+1,a?y[a-1]+1:0),h=start-end+1;
  const old=U.slice(),K=new Kernel(v,y,end,a,B,l).ensure(h);U=K.apply(U,true);
  let ref=old;for(let t=h-1;t>=0;t--)ref=rawStep(ref,K.weights[t],a,false);assert.deepEqual(U,ref);
  // ዳግም inverse ለQA ባሕቲቱ፤ አኮ target operation count።
  let back=U;for(let t=0;t<h;t++)back=rawStep(back,K.weights[t],a,true);assert.deepEqual(back,old);
  l.stateNow(U,a,y[a]===end);l.kernel=0;l.s.checkpoints++;l.s.checkpointBytesWritten+=l.state;blocks++;start=end-1;
 }
 return {L,v,y,U,N:U[0]??1n,ledger:l,blocks};
}
function unrank(t,rank,B=2){
 const {L,v,y,N}=t;assert(rank>=1n&&rank<=N);const original=rank,l=new Ledger(L.length,B),rem=L.map(()=>0),word=[];
 let cp=t.U.slice(),expected=t.U.slice(),d0=0,offset=0,u=0,P=1n,K=new Kernel(v,y,0,0,B,l);l.stateNow(cp,u,y[u]===0);
 let prefixDivisions=0,lazyQueries=0,retired=0;
 function exact(a,b){assert(a>=0n&&b>0n&&a%b===0n);prefixDivisions++;return a/b;}
 while(word.length<sum(L)){
  const d=d0+offset,S=y[u]-d;let F=0n;
  if(S>0){if(u===L.length)F=1n;else{
   K.ensure(offset+1);F=K.row(cp,u);lazyQueries++;
   const c=ordinaryChoose(y[u]-d+v[u]-1,v[u]-1),right=u===L.length-1?1n:expected[u+1];assert.equal(F,expected[u]-c*right);assert(F>=0n);
  }}
  const continuations=P*F;
  if(rank>continuations){assert(u<L.length);rank-=continuations;P*=choose(S+v[u]-1,v[u]-1,l.s.coefficient);cp[u]=0n;expected[u]=0n;K.drop(u);rem[u]=v[u];word.push(u++);retired++;l.stateNow(cp,u,false);
  }else{
   let mass=continuations,prefix=P,total=S,selected=-1;
   for(let j=u-1;j>=0;j--){const r=rem[j];if(!r)continue;
    const left=total===r?0n:exact(mass*BigInt(total-r),BigInt(total-1)),lp=total===r?0n:exact(prefix*BigInt(total-r),BigInt(total-1));
    if(rank>left){rank-=left;P=prefix-lp;selected=j;break;}mass=left;prefix=lp;total-=r;
   }
   assert(selected>=0&&P>0n);rem[selected]--;word.push(selected);
   if(u<L.length){
    const weights=Array(L.length).fill(0n);for(let j=u;j<L.length;j++)weights[j]=ordinaryChoose(y[j]-d+v[j]-1,v[j]-1);
    expected=rawStep(expected,weights,u,true);assert.equal(expected[u],F);
   }
   offset++;
   if(offset===B){if(u<L.length){cp=K.apply(cp);assert.deepEqual(cp,expected);l.s.checkpoints++;l.s.checkpointBytesWritten+=sum(cp.map(bytes));}
    d0+=offset;offset=0;K=new Kernel(v,y,d0,u,B,l);l.stateNow(cp,u,false);
   }
  }
 }
 assert.equal(u,L.length);assert.equal(rank,1n);assert.equal(P,1n);assert.equal(sum(rem),0);assert.equal(d0+offset,y.at(-1));
 return {rank:original.toString(),word,wordSHA256:sha(Buffer.from(word)),frontierStats:l.finish(),prefixDivisions,lazyQueries,retired};
}
function probe(t,h){
 const {L,v,y}=t,a=y.slice(0,-1).findIndex(x=>x>=h);if(a<0)return null;
 const l=new Ledger(L.length,h),U=t.U.map((x,j)=>j<a?0n:x);l.stateNow(U,a,false);const K=new Kernel(v,y,0,a,h,l).ensure(h);
 const moved=K.apply(U);let ref=U;for(let i=0;i<h;i++)ref=rawStep(ref,K.weights[i],a,true);assert.deepEqual(moved,ref);
 const saved=l.state;const restored=K.apply(moved,true);assert.deepEqual(restored,U);l.state=saved;
 const maxWeight=K.weights.flat().reduce((a,x)=>a>x?a:x,0n);
 for(let j=a;j<L.length;j++)for(let k=1;k<=Math.min(h,L.length-j);k++)assert(K.H[j][k]<=ordinaryChoose(h,k)*maxWeight**BigInt(k));
 return {h,active:a,...l.finish()};
}
function run(inputPath,outPath){
 const started=Date.now(),deadline=()=>assert(Date.now()-started<480000,'E_WALL'),inputRaw=fs.readFileSync(inputPath),input=JSON.parse(inputRaw);
 const raw=fs.readFileSync(path.join(__dirname,'sm83_v32_shared_prefix_qa.js'));assert.equal(crypto.createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex'),input.pinnedOracleBlob);
 const oracle=new Function(raw.toString()+'\nreturn optimizedSuite(true);')();
 const counts={smallCounts:0,exhaustiveWords:0,basisTransfers:0,actualWords:0,syntheticWords:0,largeWindows:0};
 for(const B of [2,4,8])for(let m=1;m<=6;m++){
  const L=Array.from({length:m},(_,j)=>j+2),{v,y}=dimensions(12,L);
  for(let basis=0;basis<=m;basis++){
   const l=new Ledger(m,B),K=new Kernel(v,y,0,0,B,l).ensure(B),U=L.map((_,j)=>j===basis?1n:0n),terminal=basis===m?1n:0n;l.stateNow(U,0,false);
   const out=K.apply(U,false,terminal);let ref=U;for(let i=0;i<B;i++)ref=rawStep(ref,K.weights[i],0,true,terminal);assert.deepEqual(out,ref);assert.deepEqual(K.apply(out,true,terminal),U);counts.basisTransfers++;
  }
 }
 function small(L){
  for(const B of [2,4,8])for(let S=0;S<=3;S++){deadline();const t=seed(S,L,B);assert.equal(t.N,oracle.suffix(S,L,0,{slots:0,ops:0}));counts.smallCounts++;}
  if(sum(L)<=9){const t=seed(0,L),words=oracle.oracle(L);assert.equal(t.N,BigInt(words.length));for(let i=0;i<words.length;i++){assert.deepEqual(unrank(t,BigInt(i+1)).word,words[i]);counts.exhaustiveWords++;}}
  if(L.length<3)for(let n=2;n<=4;n++)small([...L,n]);
 }small([]);
 const cases=[{tag:'L282',S:0,L:Array(47).fill(6)},{tag:'S2000L5690',S:2000,L:Array(30).fill(123)},
  {tag:'L5778',S:0,L:[...Array(46).fill(123),120]},...input.actual.map(a=>({tag:'actual'+a.path,S:0,L:a.lengths,actual:a}))];
 const suites=[];
 for(const c of cases){deadline();const t=seed(c.S,c.L,2),expected=oracle.suffix(c.S,c.L,0,{slots:0,ops:0});assert.equal(t.N,expected);
  const r={tag:c.tag,S:c.S,lengths:c.L,Nbits:t.N.toString(2).length,countSHA256:sha(t.N.toString(16)),blocks:t.blocks,countStats:t.ledger.finish(),windows:[],words:[]};
  for(const h of [2,4,8]){const p=probe(t,h);if(p){r.windows.push(p);counts.largeWindows++;}}
  const jobs=c.actual?[{rank:BigInt(c.actual.rank),hash:c.actual.wordSHA256}]:c.S===0?
   [1n,(t.N+1n)/2n,t.N].map((rank,i)=>({rank,hash:input.synthetic.find(z=>z.total===sum(c.L)).wordSHA256[i]})):[];
  if(c.actual)assert.equal(t.N.toString(),c.actual.count);
  for(const j of jobs){deadline();const q=unrank(t,j.rank,2);assert.equal(q.wordSHA256,j.hash);const {word,...w}=q;r.words.push(w);if(c.actual)counts.actualWords++;else counts.syntheticWords++;}
  r.applySchoolbook4TLower=r.countStats.applyPairs*4;r.budgetT=8426880000;r.scratchLimit=98134;suites.push(r);
  console.log('TEMPORAL_KERNEL_CASE=PASS '+JSON.stringify({tag:r.tag,blocks:r.blocks,state:r.countStats.statePeak,alias:r.countStats.aliasStatePeak,kernel:r.countStats.kernelPeak,live:r.countStats.moduleLivePeak,pairs:r.countStats.applyPairs,words:r.words.length}));
 }
 const sources=['tests/sm83_v32_temporal_kernel_qa.js','tests/sm83_v32_unscaled_frontier_qa.js','tests/sm83_v32_shared_prefix_qa.js','tests/evidence/sm83_v32_unscaled_inputs_20261211.json'];
 const report={schema:'sm83-v32-temporal-kernel-v1',projectID:'PC-BRANCH-SM83-ASSEMBLY-GEEZ',result:'PASS',
  sourceSHA:process.env.GITHUB_SHA||require('node:child_process').execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),sourceSHA256:Object.fromEntries(sources.map(p=>[p,sha(fs.readFileSync(path.join(root,p)))])),
  kernel:'PRODUCT_OF_H_BIDIAGONAL_INVERSE_STEPS_EXACT_BANDWIDTH_H',largeSchedule:'B2_COUNT_AND_LAZY_CHECKPOINT_UNRANK',counts,suites,
  polynomialTruncation:false,frontierDivisionUsed:false,rebaseDivisionUsed:false,prefixDivisionRetained:true,
  liveTraceScope:'FRONTIER_AND_KERNEL_MODULE_COPY_OUT;EXCLUDES_PREFIX_RANK_WORD_NATIVE_ALLOCATOR',targetNativeExecuted:false,fullStageAccepted:false,elapsedMS:Date.now()-started};
 fs.writeFileSync(outPath,JSON.stringify(report,null,2)+'\n');console.log('HOST_V32_TEMPORAL_KERNEL=PASS '+JSON.stringify(counts));
}
if(require.main===module)run(process.argv[2],process.argv[3]);
module.exports={Kernel,Ledger,dimensions,seed,unrank,rawStep};
