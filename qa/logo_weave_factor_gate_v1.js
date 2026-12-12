'use strict';
// PC-BRANCH-LOGO-IDO | QA izolita, sen chanjo dil pordego ASK.
// node qa/logo_weave_factor_gate_v1.js preti|mikra|reala|host <diagnostiko> <dosieruyo>
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const model = require('./logo_weave_factor_host_v1.js');
const {setupOracle} = require('./logo_weave_tail_oracle_v1.js');
const {countResidual} = require('./logo_weave_residual_rolling_count_v1.js');
const sha = x => crypto.createHash('sha256').update(x).digest('hex');
const read = x => fs.readFileSync(x,'utf8');
const [mode,source,dir] = process.argv.slice(2);
const file = name => path.join(dir,name);
const log = read(source);
assert.equal(sha(log),'be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
const value = name => log.split('\n').find(s => s.startsWith('WX_ASK_'+name+' ')).replace(/^WX_ASK_\S+ /,'');
const bi = name => value(name).match(/\[([0-9 ]+)\]/)[1].split(' ').reduceRight((a,b)=>a*10000n+BigInt(b),0n);
const v = value('LENGTHS').split(' ').map(Number);
const N = bi('TOTAL'), Q = bi('RANK');
const seq = n => Array.from({length:n}, (_,i)=>i);
const list = a => '[' + a.join(' ') + ']';
const primes = [];
for(let p=2**26-1;primes.length<879 && p>5778;p-=2) {
  let ok=true;
  for(let t=3;t*t<=p;t+=2) if(p%t===0){ok=false;break;}
  if(ok) primes.push(p);
}
assert.equal(primes.length,879);
const loads='load "qa/logo_weave_modular_crt_pilot.logo\nload "qa/logo_weave_factor_v1.logo\n';
function realDriver() {
  return loads+'make "v '+list(v)+'\nmake "ps '+list(primes)+'\n'+`foreach :ps [
  make "p ?
  make "tables qa.wx.mod.tables :p (qa.wx.mod.total :v)
  make "gs qa.wf.corners :v :p :tables
  print (sentence [WF_G] :p :gs)
  make "r :v
  repeat 3 [
    make "o (repcount - 1)
    print (sentence [WF_B] :p :o (qa.wf.blocks :r :o (item (:o + 1) :gs) (item (:o + 2) :gs) :p :tables))
    make "r qa.wx.mod.take :r (:o + 1)
  ]
]
print [WF_FIN]
bye
`;
}

// Rekursado sen koeficienti, DP di sufixo, o produkta funkciono.
function tiny() {
  let lines=[], driver=loads+'make "p '+primes[0]+'\nmake "tables qa.wx.mod.tables :p 17\n';
  let vectors=0, states=0, blocks=0, max=0;
  function test(a) {
    const memo=new Map();
    function visit(r,o) {
      const key=o+' '+r.join(' ');
      if(memo.has(key))return memo.get(key);
      const c=r.findIndex(Boolean), b=[];
      let n=c<0?1:0;
      for(let j=0;j<r.length;j++){
        if(j>o||!r[j]||(r[j]===1&&j!==c))continue;
        const rr=r.slice(); rr[j]--;
        const x=visit(rr,Math.max(o,j+1));
        b.push(j+1,x); n+=x; blocks++;
      }
      max=Math.max(n,max);
      assert(n<primes[0]);
      memo.set(key,n);
      states++;
      driver+='print (sentence [WF_S '+states+'] (qa.wf.state '+list(r)+' '+o+' :p :tables))\n';
      lines.push(['WF_S',states,n,...b].join(' '));
      return n;
    }
    visit(a,0); vectors++;
  }
  function gen(a,k){if(!k)return test(a);for(let m=1;m<=4;m++)gen([...a,m],k-1);}
  for(let k=1;k<=4;k++)gen([],k);
  assert.deepEqual([vectors,states,blocks],[340,8762,15982]);
  return {driver:driver+'print [WF_FIN]\nbye\n', expected:lines.join('\n')+'\nWF_FIN\n', vectors, states, blocks, max};
}

function measured(base) {
  const m=JSON.parse(read(file(base+'.json')));
  assert(m.code===0 && m.va===2147483648 && m.wall>0 && m.wall<=2400 && m.rss>0 && m.rss<2097152 && m.cpu>0);
  return m;
}

function inverse(a,p) {
  let x=1n,b=a;
  for(let e=p-2n;e;e>>=1n){if(e&1n)x=x*b%p;b=b*b%p;}
  assert.equal(x*a%p,1n);
  return x;
}
function recover(text) {
  const lines=text.split('\n');
  assert.equal(lines.length,4*primes.length+2);
  assert.equal(lines.at(-2),'WF_FIN'); assert.equal(lines.at(-1),'');
  const vals=Array(v.length+1+3+6).fill(0n);
  let M=1n, line=0;
  function row(prefix,n,p){
    const s=lines[line++];
    assert(s.startsWith(prefix+' '));
    const t=s.slice(prefix.length+1).split(' ');
    assert.equal(t.length,n);
    return t.map(x=>{assert(/^(0|[1-9][0-9]*)$/.test(x));const a=BigInt(x);assert(a<p);return a;});
  }
  for(const p0 of primes){
    const p=BigInt(p0), residues=row('WF_G '+p,v.length+1,p);
    for(let o=0;o<3;o++){
      const b=row('WF_B '+p+' '+o,3+o*2,p);
      residues.push(b[0]);
      let sum=0n;
      for(let j=0;j<=o;j++){
        assert.equal(b[j*2+1],BigInt(j+1));
        sum+=b[j*2+2];residues.push(b[j*2+2]);
      }
      assert.equal(sum%p,b[0]);
    }
    const inv=inverse(M%p,p);
    for(let j=0;j<vals.length;j++) {
      const t=(residues[j]+p-vals[j]%p)*inv%p;
      vals[j]+=M*t;
      assert(vals[j]>=0n && vals[j]<M*p && vals[j]%p===residues[j]);
    }
    M*=p;
  }
  // La multinomialo sen restrikti superas o egalas la nombro di vorti.
  let bound=1n,s=0;
  for(const m of v)for(let j=1;j<=m;j++)bound=bound*BigInt(++s)/BigInt(j);
  assert(M>bound && vals.every(x=>x>0n&&x<=bound));
  return {M,bound,vals};
}
function real() {
  assert.equal(read(file('full.logo')),realDriver());
  const measures=measured('full'), series=measured('series');
  const pieces=read(file('series.jsonl')).trim().split('\n').map(x=>JSON.parse(x));
  assert.equal(pieces.length,440);
  for(const [i,x] of pieces.entries()){
    assert.equal(x.offset,i*2); assert.equal(x.code,0); assert(x.wall>0);
    assert.deepEqual(x.primes,primes.slice(i*2,i*2+2).map(String));
  }
  assert(series.wall>=measures.wall && series.wall<=2400);
  const raw=read(file('full.log'));
  const {M,bound,vals}=recover(raw);
  const corners=vals.slice(0,v.length+1);
  let i=corners.length, q=Q, n=N, w=1n, s=0;
  const r=v.slice(), chosen=[], blocks=[];
  for(let o=0;o<=v.length;o++) {
    // Oraklo sen W/G por omna 46 extrema stati.
    assert.equal(corners[o]*w,countResidual(r,o));
    if(o<3) {
      assert.equal(vals[i++],n);
      let found=-1,sum=0n;
      for(let j=0;j<=o;j++) {
        const a=r.slice(); a[j]--;
        const b=countResidual(a,Math.max(o,j+1));
        assert.equal(vals[i++],b);
        sum+=b; blocks.push(sha(String(b)));
        if(found<0) {if(q<=b){found=j;n=b;}else q-=b;}
      }
      assert.equal(sum,corners[o]*w);
      assert.equal(found,o); chosen.push(found);
    }
    if(o<v.length){
      const m=--r[o];
      for(let j=1;j<m;j++)w=w*BigInt(s+j)/BigInt(j);
      s+=m;
    }
  }
  assert.equal(i,vals.length);
  assert.equal(corners[0],N);
  assert.equal(corners.at(-1),1n);
  // Provi kontre mankanta, duopla, permutita e chanjita datumi.
  const a=raw.split('\n');
  const reject=t=>assert.throws(()=>recover(t.join('\n')));
  reject(a.slice(1)); reject([a[0],...a]);
  reject([...a.slice(4,8),...a.slice(0,4),...a.slice(8)]);
  const x=a.slice(); x[1]=x[1].replace(/ [0-9]+$/,z=>' '+(Number(z)+1)); reject(x);
  fs.writeFileSync(file('corners.json'),JSON.stringify({v,G:corners.map(String)})+'\n');
  console.log(JSON.stringify({primes:primes.length, digitsM:String(M).length,digitsBound:String(bound).length,
    corners:corners.length,totals:3,blocks,chosen,negative:4,log:sha(raw),measures,series}));
  console.log('WF_REAL_PASIS');
}
function host(){
  const micro=model.literalTest(), d=model.diagnostic(source);
  const fast=model.setup(v), oracle=setupOracle(v);
  const r=v.slice(), w=fast.unrank(Q), actual=[];
  let n=N,q=Q,o=0,b=0,back=1n,openedAt=0;
  for(let i=0;i<w.length;i++){
    assert.equal(oracle(r,o),n);
    const got=fast(r,o);
    assert.equal(got.total,n);
    let sum=0n,selected=-1,next=0n,index=0;
    const c=r.findIndex(Boolean);
    for(let j=0;j<v.length;j++){
      if(j>o||!r[j]||(r[j]===1&&j!==c))continue;
      const a=r.slice(); a[j]--;
      const x=oracle(a,Math.max(o,j+1));
      assert.equal(got.blocks[index].j,j);
      assert.equal(got.blocks[index++].n,x); b++;
      if(j<w[i])back+=x;
      if(selected<0){if(q<=x){selected=j;next=x;}else q-=x;}
      sum+=x;
    }
    assert.equal(index,got.blocks.length); assert.equal(sum,n);
    assert.equal(selected,w[i]); actual.push(selected);
    r[selected]--;n=next;
    if(selected===o){o++;openedAt=i+1;}
  }
  assert.equal(b,185514); assert.equal(q,1n);assert.equal(n,1n);assert.equal(back,Q);
  assert.equal(oracle(r,o),1n);assert.equal(sha(actual.join(',')),d.weaveSHA256);
  console.log(JSON.stringify({micro,...d,blocks:b,openedAt}));
  console.log('WF_HOST_PASIS');
}
if(mode==='preti'){
  fs.mkdirSync(dir,{recursive:true});
  fs.writeFileSync(file('tiny.logo'),tiny().driver);
  fs.writeFileSync(file('full.logo'),realDriver());
} else if(mode==='mikra'){
  const t=tiny();
  assert.equal(read(file('tiny.logo')),t.driver);
  const a=read(file('tiny.log')); assert(sha(a)===sha(t.expected),'la mikra logi diferas');
  console.log(JSON.stringify({vectors:t.vectors,states:t.states,blocks:t.blocks,max:t.max,log:sha(a),measures:measured('tiny')}));
  console.log('WF_MIKRA_PASIS');
} else if(mode==='reala')real();
else if(mode==='host')host();
else throw Error('modo ne valida');
