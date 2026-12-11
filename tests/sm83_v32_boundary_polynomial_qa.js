// PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
// ቍጽረ A_j(1) ወምርመራ ዘነፍስ ወከፍ ክፍል።
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const root = path.resolve(__dirname, '..');
const digest = () => crypto.createHash('sha256');
const hash = data => digest().update(data).digest('hex');
const bytes = z => z === 0n ? 0 : Math.ceil(z.toString(16).length / 2);
const sum = a => a.reduce((t, v) => t + v, 0);
const limit = {bytes:98134, T:8426880000, frames:120000};

function domain(S,L) {
  assert(Number.isInteger(S) && S>=0 && Array.isArray(L) && L.length<=47 &&
    L.every(r=>Number.isInteger(r) && r>=2 && r<=123) && S+sum(L)<=5778, 'E_DOMAIN');
}
function exact(z, q) {
  const b=BigInt(q);
  assert(b>0n && z>=0n && z%b===0n, 'E_DIV');
  return z/b;
}

// ብዙኅ ክፍል በግልጽ። ዘኢኮኑ ዜሮ ባሕቲቶሙ ይትዐቀቡ።
function sparse(S,L) {
  domain(S,L);
  let A=new Map(), N=1n, n=S, divisions=0, cancellations=0;
  const rows=[];
  for (const [j,r] of L.entries()) {
    const B=new Map();
    if (j===0) B.set(0,1n);
    else for (const [k,f] of A) B.set(k+1,f);
    assert(!B.has(n+1));
    B.set(n+1,-N);
    let B1=0n, derivative=0n;
    for (const [k,f] of B) { B1+=f; derivative+=BigInt(k)*f; }
    assert.equal(B1,0n);
    const P=new Map();
    let prefix=0n, P1=0n;
    for (let k=0;k<=n+1;k++) {
      prefix+=B.get(k)??0n;
      if (prefix) P.set(k,prefix);
      P1+=prefix;
    }
    assert.equal(prefix,0n);
    assert.equal(P1,-derivative);
    assert(!P.has(n+1));
    cancellations++;
    A=new Map();
    for (const [k,z] of P) {
      let f=z;
      for (let q=1;q<=r-2;q++) {
        f=exact(f*BigInt(n+q-k),q);
        divisions++;
      }
      assert(f>0n);
      A.set(k,f);
    }
    N=0n;
    for (const f of A.values()) N+=f;
    assert.equal(A.size,n-j+1);
    assert.equal(A.get(n),-B.get(n+1));
    const coefficients=Array.from({length:n+1},(_,k)=>(A.get(k)??0n).toString(16));
    rows.push(hash(coefficients.join(',')));
    n+=r;
  }
  return {N,rows,divisions,cancellations};
}

// ስሌት በd=k−j። አንዱ ሕዋስ ይቀበል ድምረ ቀዳሚ ክፍላት።
function stream(S,L) {
  domain(S,L);
  const m=L.length, y=[S], U=Array(m).fill(0n), C=[], rows=[];
  const traces=[], moments=[], pSum=[], support=[], rowBytes=[];
  const stats={cells:0,divisions:0,wideProducts:0,bytePairs:0,peakU:0,
    peakWeights:0,peakLivePayload:0,peakWithScratch:0,peakAt:null,peakMaterialized:0,
    coefficientSteps:0,peakScratch:0};
  let live=0,weights=0;
  function peak(d,j,temp) {
    stats.peakU=Math.max(stats.peakU,live);
    stats.peakWeights=Math.max(stats.peakWeights,weights);
    stats.peakLivePayload=Math.max(stats.peakLivePayload,live+weights);
    stats.peakScratch=Math.max(stats.peakScratch,temp);
    if (live+weights+temp>stats.peakWithScratch) {
      stats.peakWithScratch=live+weights+temp;
      stats.peakAt={d,j,live,weights,temp};
    }
  }
  for (let j=0;j<m;j++) {
    y.push(y[j]+L[j]-1);
    let c=1n;
    for (let q=1;q<=L[j]-2;q++) {
      const t=c*BigInt(y[j]+q);
      peak(-1,j,bytes(c)+bytes(t));
      c=exact(t,q);
      stats.divisions++;
    }
    C.push(c); weights+=bytes(c);
    traces.push(digest().update('0,'.repeat(j)));
    moments.push(0n); pSum.push(0n); support.push(0); rowBytes.push(0);
  }
  let a=0;
  for (let d=0;m && d<=y[m-1];d++) {
    while (d>y[a]) {
      if (a>0) { live-=bytes(U[a-1]); U[a-1]=0n; }
      a++;
    }
    for (let j=a;j<m;j++) {
      const k=j+d, x=y[j]-d, p=j===0?1n:U[j-1], c=C[j];
      assert(x>=0 && p>0n && c>0n);
      const f=p*c, hex=f.toString(16), size=Math.ceil(hex.length/2);
      if (p>1n && c>1n) { stats.bytePairs+=bytes(p)*bytes(c); stats.wideProducts++; }
      // ድምር በመካኑ ይትሐደስ። ብዜት በካልእ መካን ይነብር።
      const before=bytes(U[j]);
      U[j]+=f;
      live+=bytes(U[j])-before;
      peak(d,j,size);
      if (x) {
        const t=c*BigInt(x);
        peak(d,j,bytes(t));
        C[j]=exact(t,x+L[j]-2);
        stats.divisions++;stats.coefficientSteps++;
      } else {
        assert.equal(c,1n);
        C[j]=0n;
      }
      weights+=bytes(C[j])-bytes(c);
      // ሰማዕት ባሕቲቱ። ኢይትካተት በዝክረ ቍጽር።
      traces[j].update(hex);
      if (x) traces[j].update(',');
      pSum[j]+=p; moments[j]+=BigInt(k)*f;
      support[j]++; stats.cells++; rowBytes[j]+=size;
      if (!x) {
        const n=y[j]+j;
        assert.equal(f,j?U[j-1]:1n);
        assert.equal(pSum[j],j?BigInt(n)*U[j-1]-moments[j-1]:BigInt(S+1));
        assert.equal(support[j],n-j+1);
        assert.equal(rows.length,j);
        rows.push({j,degree:n,support:support[j],firstPositionMassSHA256:traces[j].digest('hex'),
          payloadBytes:rowBytes[j],atOneSHA256:hash(U[j].toString(16))});
        stats.peakMaterialized=Math.max(stats.peakMaterialized,rowBytes[j]);
      }
    }
  }
  assert.equal(weights,0);
  assert.equal(rows.length,m);
  assert(Number.isSafeInteger(stats.bytePairs*4));
  stats.schoolbook4TLower=stats.bytePairs*4;
  return {N:U.at(-1)??1n,rows,stats};
}

function run(reference,outPath) {
  const start=Date.now(),raw=fs.readFileSync(reference),base=JSON.parse(raw);
  const checkTime=()=>assert(Date.now()-start<180000,'E_WALL');
  assert.equal(hash(raw),'40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94');
  const counts={sparseRows:0,sparseExactDivisions:0,fullRows:0,fullSupport:0,fullExactDivisions:0};
  function tiny({S,L,N,exhaustive}) {
    checkTime();
    const x=sparse(S,L),y=stream(S,L);
    assert.equal(x.N,y.N);assert.equal(y.N.toString(),N);
    if (exhaustive) assert.equal(y.N,BigInt(exhaustive.accepted));
    assert.deepEqual(x.rows,y.rows.map(r=>r.firstPositionMassSHA256));
    counts.sparseRows+=x.cancellations;counts.sparseExactDivisions+=x.divisions;
    return {S,L,N:x.N.toString(),rows:x.cancellations,divisions:x.divisions};
  }
  const small=base.small.map(tiny),medium=base.medium.map(tiny);
  const full=base.full.map(ref=>{
    checkTime();
    const {S,L,tag}=ref, {N,rows,stats}=stream(S,L);
    const countSHA256=hash(N.toString(16)),Nbits=N.toString(2).length;
    assert.equal(countSHA256,ref.countSHA256);assert.equal(Nbits,ref.Nbits);
    assert.equal(rows.length,ref.rows.length);
    for (const [j,r] of rows.entries()) {
      const old=ref.rows[j];
      assert.equal(r.firstPositionMassSHA256,old.firstPositionMassSHA256);
      assert.equal(r.payloadBytes,old.payloadBytes);assert.equal(r.support,old.positive);
      assert.equal(r.degree,old.oldEvents);
    }
    assert.equal(stats.bytePairs,ref.coefficientProductBytePairs);
    assert.equal(stats.peakMaterialized,ref.peakSingleRowPayloadBytes);
    counts.fullRows+=rows.length;counts.fullSupport+=stats.cells;counts.fullExactDivisions+=stats.divisions;
    console.log('POLYNOMIAL_CASE=PASS '+JSON.stringify({tag,Nbits,...stats}));
    return {tag,S,L,Nbits,countSHA256,rows,stats};
  });
  const paths=['tests/sm83_v32_boundary_polynomial_qa.js','tests/sm83_v32_boundary_polynomial_audit.py','tests/evidence/sm83_v32_event_poset_20261211.json'];
  const report={schema:'sm83-v32-boundary-polynomial-v1',projectID:'PC-BRANCH-SM83-ASSEMBLY-GEEZ',result:'PASS',
    sourceSHA:process.env.GITHUB_SHA||require('node:child_process').execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),
    sourceSHA256:Object.fromEntries(paths.map(p=>[p,hash(fs.readFileSync(path.join(root,p)))])),
    small,medium,full,counts,limit,arithmetic:'EXACT_STREAMED_COEFFICIENTS',memory:'VARIABLE_INTEGER_PAYLOAD_IN_PLACE_PLUS_ONE_TEMP_EXCLUDES_AUDIT_AND_LAYOUT',
    targetNativeExecuted:false,fullStageAccepted:false,elapsedMS:Date.now()-start};
  checkTime();
  fs.writeFileSync(outPath,JSON.stringify(report,null,2)+'\n');
  console.log('HOST_V32_BOUNDARY_POLYNOMIAL=PASS '+JSON.stringify({...counts,elapsedMS:report.elapsedMS}));
}
if(require.main===module)run(process.argv[2],process.argv[3]);
module.exports={sparse,stream};
