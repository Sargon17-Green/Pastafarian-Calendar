// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ኪዳነ event-poset፡ ሰማዕተ treewidth ወቍጽረ linear extensions።
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),hash=x=>crypto.createHash('sha256').update(x).digest('hex'),sum=a=>a.reduce((x,y)=>x+y,0);
const bytes=x=>x===0n?0:Math.ceil(x.toString(16).length/2);
function domain(S,L){assert(Number.isInteger(S)&&S>=0&&Array.isArray(L)&&L.length<=47&&L.every(x=>Number.isInteger(x)&&x>=2&&x<=123)&&S+sum(L)<=5778,'E_DOMAIN');}
function graph(S,L){
 domain(S,L);const vertices=[],chains=[],edges=[],order=[];
 const chain=(label,n)=>{const ids=[];for(let r=0;r<n;r++){ids.push(vertices.length);vertices.push([label,r]);if(r)edges.push([ids[r-1],ids[r]]);}return ids;};
 const initial=chain(-1,S);for(let j=0;j<L.length;j++)chains.push(chain(j,L[j]));
 if(S&&L.length)edges.push([initial.at(-1),chains[0].at(-1)]);
 for(let j=1;j<L.length;j++){edges.push([chains[j-1][0],chains[j][0]]);edges.push([chains[j-1].at(-1),chains[j].at(-1)]);}
 order.push(...initial);for(const c of chains)order.push(...c.slice(1,-1));for(const c of chains)order.push(c[0],c.at(-1));
 const rank=new Map(order.map((v,i)=>[v,i])),adj=vertices.map(()=>new Set());for(const [a,b]of edges){adj[a].add(b);adj[b].add(a);}
 const bags=[],parents=[];
 for(const v of order){const near=[...adj[v]].sort((a,b)=>rank.get(a)-rank.get(b));assert(near.length<=2,'E_WIDTH');bags.push([v,...near]);parents.push(near.length?rank.get(near[0]):order.length);
  for(const x of near)adj[x].delete(v);if(near.length===2){adj[near[0]].add(near[1]);adj[near[1]].add(near[0]);}adj[v].clear();}
 bags.push([]);parents.push(-1);return {S,L,vertices,edges,order,bags,parents};
}
// ምርመራ በbags ባሕቲቶሙ፤ ኢይጥቀም ግብረ elimination።
function verify(c){
 const n=c.vertices.length;assert.equal(c.order.length,n);assert.equal(new Set(c.order).size,n);assert(c.order.every(v=>Number.isInteger(v)&&v>=0&&v<n));assert.equal(c.bags.length,n+1);assert.equal(c.parents.length,n+1);
 const occurrences=Array.from({length:n},()=>[]),covered=new Set();let width=0;
 c.bags.forEach((b,i)=>{assert.equal(new Set(b).size,b.length);assert(b.length<=3);width=Math.max(width,b.length-1);for(const v of b){assert(v>=0&&v<n);occurrences[v].push(i);}for(const a of b)for(const d of b)if(a<d)covered.add(a+','+d);if(i<n)assert(c.parents[i]>i&&c.parents[i]<=n);else assert.equal(c.parents[i],-1);});
 for(const [a,b]of c.edges)assert(covered.has(Math.min(a,b)+','+Math.max(a,b)));
 for(const list of occurrences){assert(list.length);const set=new Set(list);let links=0;for(const i of list)if(set.has(c.parents[i]))links++;assert.equal(links,list.length-1,'E_CONNECTED_BAGS');}
 return {vertices:n,edges:c.edges.length,bags:c.bags.length,width,certificateSHA256:hash(JSON.stringify(c))};
}
function choose(n,k){assert(n>=0&&k>=0&&k<=n);k=Math.min(k,n-k);let z=1n;for(let i=1;i<=k;i++)z=z*BigInt(n-k+i)/BigInt(i);return z;}
function permutations(a){if(!a.length)return [[]];return a.flatMap((v,i)=>permutations(a.filter((_,j)=>j!==i)).map(p=>[v,...p]));}
const key=(p,g)=>p.join(',')+'|'+g.join(','),decode=k=>{const [p,g]=k.split('|');return [p?p.split(',').map(Number):[],g.split(',').map(Number)];};
function add(t,p,g,n){const k=key(p,g);t.set(k,(t.get(k)||0n)+n);}
function introduce(t,v){const out=new Map();for(const [k,n]of t){const [p,g]=decode(k);for(let i=0;i<=p.length;i++)for(let a=0;a<=g[i];a++)add(out,[...p.slice(0,i),v,...p.slice(i)],[...g.slice(0,i),a,g[i]-a,...g.slice(i+1)],n);}return out;}
function forget(t,v){const out=new Map();for(const [k,n]of t){const [p,g]=decode(k),i=p.indexOf(v);assert(i>=0);add(out,p.filter(x=>x!==v),[...g.slice(0,i),g[i]+g[i+1]+1,...g.slice(i+2)],n);}return out;}
function join(a,b,stats){const by=new Map(),out=new Map();for(const [k,n]of b){const [p,g]=decode(k),pk=p.join(',');if(!by.has(pk))by.set(pk,[]);by.get(pk).push([g,n]);}
 for(const [k,x]of a){const [p,g]=decode(k);for(const [h,y]of by.get(p.join(','))||[]){const d=g.map((v,i)=>v+h[i]);let ways=x*y;for(let i=0;i<g.length;i++)ways*=choose(d[i],g[i]);add(out,p,d,ways);stats.joins++;}}
 return out;
}
function separatorCount(c){
 assert(c.vertices.length<=24,'E_QA_SIZE');const children=c.bags.map(()=>[]),messages=new Map(),stats={joins:0,peakEntries:0,peakPayloadBytes:0};for(let i=0;i<c.order.length;i++)children[c.parents[i]].push(i);
 const record=t=>{stats.peakEntries=Math.max(stats.peakEntries,t.size);stats.peakPayloadBytes=Math.max(stats.peakPayloadBytes,[...t.values()].reduce((a,n)=>a+bytes(n),0));};
 for(let i=0;i<c.bags.length;i++){
  const bag=c.bags[i],t0=new Map();for(const p of permutations(bag))if(c.edges.every(([a,b])=>!bag.includes(a)||!bag.includes(b)||p.indexOf(a)<p.indexOf(b)))add(t0,p,Array(bag.length+1).fill(0),1n);
  let t=t0;for(const child of children[i]){let m=messages.get(child);const sep=c.bags[child].filter(v=>v!==c.order[child]);for(const v of bag)if(!sep.includes(v)){m=introduce(m,v);record(m);}t=join(t,m,stats);record(t);messages.delete(child);}
  if(i<c.order.length)t=forget(t,c.order[i]);record(t);messages.set(i,t);
 }
 const end=messages.get(c.order.length);assert.equal(end.size,1);const [k,N]=[...end][0];assert.equal(k,'|'+c.vertices.length);return {N,stats};
}
// ኵሎሙ multiset words ቅድመ ሕግ፤ ሕግ ይፈትን በfirst/last ባሕቲቱ።
function exhaustive(S,L,c){
 const counts=[S,...L],left=counts.slice(),word=[],accepted=[],eventOrders=[],eventMap=new Map(c.vertices.map(([j,r],v)=>[j+','+r,v]));let visited=0;
 function go(){if(word.length===S+sum(L)){
  visited++;const first=L.map((_,j)=>word.indexOf(j)),last=L.map((_,j)=>word.lastIndexOf(j));
  const valid=first.every((x,j)=>!j||first[j-1]<x)&&last.every((x,j)=>!j||last[j-1]<x)&&(!S||!L.length||word.lastIndexOf(-1)<last[0]);
  const seen=new Map(),ev=word.map(j=>{const r=seen.get(j)||0;seen.set(j,r+1);return eventMap.get(j+','+r);}),pos=[];ev.forEach((v,i)=>pos[v]=i);const legal=c.edges.every(([a,b])=>pos[a]<pos[b]);assert.equal(legal,valid);
  if(valid){accepted.push(word.join(','));eventOrders.push(ev.join(','));}return;}
  for(let i=0;i<left.length;i++)if(left[i]){left[i]--;word.push(i-1);go();word.pop();left[i]++;}}
 go();assert.equal(new Set(eventOrders).size,accepted.length);return {N:BigInt(accepted.length),visited,accepted:accepted.length,wordsSHA256:hash(accepted.join('\n')),eventsSHA256:hash(eventOrders.join('\n'))};
}
// ዘboundary ትርጕም፡ k ቀዳማይ events ቅድመ first_j፤ last_j ውእቱ ድኅራይ።
function boundaryCount(S,L){
 domain(S,L);let previous=[],total=1n,size=S,peak=0,peakBoth=0,pairs=0,cells=0;const rows=[];
 for(let j=0;j<L.length;j++){
  const r=L[j],out=Array(size+1).fill(0n);let prefix=total,c=1n,next=0n,payload=0;
  for(let k=size;k>=0;k--){
   if(j)prefix-=previous[k]||0n;
   const z=prefix*c;out[k]=z;next+=z;payload+=bytes(z);cells++;if(prefix>1n&&c>1n)pairs+=bytes(prefix)*bytes(c);
   if(k){const tail=size-k;c=c*BigInt(tail+r-1)/BigInt(tail+1);}
  }
  const oldBytes=previous.reduce((a,z)=>a+bytes(z),0);peak=Math.max(peak,payload);peakBoth=Math.max(peakBoth,payload+oldBytes);
  rows.push({j,oldEvents:size,positive:out.filter(x=>x>0n).length,payloadBytes:payload,Nbits:next.toString(2).length,firstPositionMassSHA256:hash(out.map(x=>x.toString(16)).join(','))});
  previous=out;total=next;size+=r;
 }
 return {N:total,rows,stats:{cells,coefficientProductBytePairs:pairs,peakSingleRowPayloadBytes:peak,peakTwoRowPayloadBytes:peakBoth}};
}
function run(inputPath,outPath,certificatePath){
 const start=Date.now(),deadline=()=>assert(Date.now()-start<240000,'E_WALL'),inputRaw=fs.readFileSync(inputPath),input=JSON.parse(inputRaw),oracleRaw=fs.readFileSync(path.join(__dirname,'sm83_v32_shared_prefix_qa.js'));
 assert.equal(crypto.createHash('sha1').update('blob '+oracleRaw.length+'\0').update(oracleRaw).digest('hex'),input.pinnedOracleBlob);
 const oracle=new Function(oracleRaw+'\nreturn optimizedSuite(true);')(),small=[],certificates=[];let allWords=0,legalWords=0;
 function tiny(L){for(let S=0;S<=3;S++){if(S+sum(L)>10)continue;deadline();const c=graph(S,L),proof=verify(c),d=separatorCount(c),e=exhaustive(S,L,c),b=boundaryCount(S,L),o=oracle.suffix(S,L,0,{slots:0,ops:0});assert.equal(d.N,e.N);assert.equal(b.N,e.N);assert.equal(o,e.N);allWords+=e.visited;legalWords+=e.accepted;small.push({S,L,N:e.N.toString(),proof,separator:d.stats,exhaustive:{...e,N:undefined},boundary:b.stats});}if(L.length<3)for(let r=2;r<=4;r++)tiny([...L,r]);}
 tiny([]);
 const medium=[];for(const [S,L]of [[0,[6,6,6]],[3,[5,4,6]],[0,[2,2,2,2,2,2]],[7,[4,5]]]){deadline();const c=graph(S,L),proof=verify(c),a=separatorCount(c),b=boundaryCount(S,L);assert.equal(a.N,b.N);assert.equal(a.N,oracle.suffix(S,L,0,{slots:0,ops:0}));medium.push({S,L,N:a.N.toString(),proof,separator:a.stats});}
 const cases=[{tag:'L282',S:0,L:Array(47).fill(6)},{tag:'S2000L5690',S:2000,L:Array(30).fill(123)},{tag:'L5778',S:0,L:[...Array(46).fill(123),120]},...input.actual.map(a=>({tag:'actual'+a.path,S:0,L:a.lengths,count:a.count})),{tag:'EMPTY',S:0,L:[]},{tag:'S5778',S:5778,L:[]},{tag:'MIN47',S:0,L:Array(47).fill(2)},{tag:'S5655L123',S:5655,L:[123]}],full=[];
 for(const a of cases){deadline();const c=graph(a.S,a.L),proof=verify(c),b=boundaryCount(a.S,a.L),N=oracle.suffix(a.S,a.L,0,{slots:0,ops:0});assert.equal(b.N,N);if(a.count)assert.equal(b.N.toString(),a.count);certificates.push({tag:a.tag,...c});const row={tag:a.tag,S:a.S,L:a.L,proof,Nbits:N.toString(2).length,countSHA256:hash(N.toString(16)),...b.stats,rows:b.rows};full.push(row);console.log('EVENT_POSET_CASE=PASS '+JSON.stringify({tag:a.tag,vertices:proof.vertices,width:proof.width,Nbits:row.Nbits,payload:row.peakSingleRowPayloadBytes,pairs:row.coefficientProductBytePairs}));}
 const invalid=[[-1,[]],[0,[1]],[0,[124]],[0,Array(48).fill(2)],[5777,[2]],[0,[2.5]],[NaN,[]]];for(const [S,L]of invalid)assert.throws(()=>graph(S,L),/E_DOMAIN/);
 const raw=Buffer.from(JSON.stringify(certificates)+'\n'),packed=zlib.gzipSync(raw,{level:9});fs.writeFileSync(certificatePath,packed);
 const sources=['tests/sm83_v32_event_poset_qa.js','tests/sm83_v32_shared_prefix_qa.js','tests/evidence/sm83_v32_unscaled_inputs_20261211.json'];
 const report={schema:'sm83-v32-event-poset-v1',projectID:'PC-BRANCH-SM83-ASSEMBLY-GEEZ',result:'PASS',sourceSHA:process.env.GITHUB_SHA||require('node:child_process').execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),sourceSHA256:Object.fromEntries(sources.map(p=>[p,hash(fs.readFileSync(path.join(root,p)))])),
  small,medium,allWords,legalWords,full,invalidCases:invalid.length,certificates:{count:certificates.length,plainBytes:raw.length,plainSHA256:hash(raw),gzipBytes:packed.length,gzipSHA256:hash(packed)},
  graphWidthKind:'UNDIRECTED_COVER_GRAPH_TREEWIDTH_NOT_POSET_WIDTH',separatorArithmetic:'PERMUTATION_GAP_TABLE;INTRODUCE;FORGET;BINOMIAL_SHUFFLE_JOIN',fullCountArithmetic:'BOUNDARY_FIRST_POSITION_DISTRIBUTION',fullGenericSeparatorExecuted:false,targetNativeExecuted:false,fullStageAccepted:false,elapsedMS:Date.now()-start};
 fs.writeFileSync(outPath,JSON.stringify(report,null,2)+'\n');console.log('HOST_V32_EVENT_POSET=PASS '+JSON.stringify({small:small.length,medium:medium.length,allWords,legalWords,full:full.length,elapsedMS:report.elapsedMS}));
}
if(require.main===module)run(process.argv[2],process.argv[3],process.argv[4]);
module.exports={graph,verify,separatorCount,boundaryCount};
