'use strict';
// §O–R. Ukiumut killeqarfiit pillugit QA. Qaammatit H-lu naatsorsorneqassanngillat.
const fs = require('node:fs');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const read = f => fs.readFileSync(f, 'utf8');
const hash = s => crypto.createHash('sha256').update(s).digest('hex');
const raw = read('scripts/stage1_multivector_full_oracle.js');
assert.equal(hash(raw),'32eb98c463b2b455ee2093392dcfb7ae0b04ef422c5ab84fd7cdbe86920c76c4');
const core = raw.slice(0,raw.indexOf('function check(')).replace(/^#!.*\n/,'');
const {sauce,choose,F} = Function(core+'\nreturn {sauce,choose,F}')();
const gates = new Map([[0,F]]);
const G = i => {assert(gates.has(i), 'G('+i+')');return gates.get(i)};
const rank = (c,t,z,n) => Number(choose(sauce(c,t),1,z,BigInt(n)));
for (const s of [-1,1]) for(let k=1;k<=132;k++){
  const i=s*k, gap=41+rank(F,F+i,1,922);
  assert(gap>=42 && gap<=963);
  gates.set(i,G(i-s)+s*gap);
}
const csv=read('docs/FOUNDATION_22_SIGNED_GATE_GAPS.csv');
assert.equal(hash(csv),'04cf32baf9dab9f91edf52cadc02e888357c8d1ad898c594f894cdac44fdabd9');
for(const line of csv.trim().split('\n').slice(1)){
  const [direction,...values]=line.split(',');
  const [k,c,t,gap,cum,g]=values.map(Number), s=direction==='positive'?1:-1, i=k*s;
  assert.deepEqual([c,t,gap,cum,g],[F,F+i,s*(G(i)-G(i-s)),s*(G(i)-F),G(i)]);
}
// Ukioq kingulleq t-mit ±5778 iluaniippoq. EXT_ADD-imi killeqarfiup avataaniittoq siulleq aamma pisariaqarpoq.
const R=55778+5778;
assert.deepEqual([-123,-122,115,116].map(i=>G(i)-F),[-61826,-61100,60757,61566]);
assert(G(-123)<F-R && G(-122)>F-R && G(115)<F+R && G(116)>F+R);
assert.equal(new Set([...gates.keys()].filter(i=>i>=-123&&i<=116&&i!==0).map(i=>i&255)).size,239);
assert.equal(Math.floor(11556/42)+3,278);
assert.equal(Math.floor(5778/42)+1,138);
const limit=220000000000000000n;
for(const endpoint of [-(1n<<63n),(1n<<63n)-1n]){
  const d=endpoint>0n?endpoint-BigInt(F):BigInt(F)-endpoint;
  assert((d+5778n)/42n+1n < limit);
}
assert(limit*963n-BigInt(F)<(1n<<68n));
assert(limit-BigInt(F)<(1n<<63n));
// Gap 42 tamatigut atuuppat ±1400 naammassanngilaq. Assersuut taanna G piviusuunngilaq.
assert(1465*42>1400*42 && 1465*42<=R && 1328*42<55778 && 1465-1328===137);
function year(c,t) {
  const pairs=[];
  for(let a=-122;G(a)<c;a++){
    for(let b=a+6;b<=115 && G(b)-G(a)<=5778;b++)
      if(c<=G(b))pairs.push([a,b,G(b)-G(a)]);
  }
  pairs.sort((u,v)=>u[2]-v[2]||u[0]-v[0]);
  let [a,b]=pairs[rank(c,c,10,pairs.length)-1], y=5000;
  while(t>G(b)||t<=G(a)){
    const s=t>G(b)?1:-1, fixed=s>0?b:a, options=[];
    for(let k=6;s*(G(fixed+s*k)-G(fixed))<=5778;k++)options.push(fixed+s*k);
    const u=options[rank(c,G(fixed),s>0?11:12,options.length)-1];
    [a,b]=s>0?[fixed,u]:[u,fixed];y+=s;
    assert(Math.abs(y-5000)<=421);
  }
  assert(a>=-122 && b<=115 && b-a>=6 && b-a<=137 && G(a)<t && t<=G(b));
  return [c,t,y,a,b,G(a),G(b)];
}
const days=Array.from({length:265},(_,j)=>G(j-132));
const cases=[[-50000,55778],[50000,-55778],[50000,55778],[-50000,-55778],[73,-55555],[73,-55555]];
const records=cases.map(([c,t])=>year(F+c,F+t));
const fmt=rows=>rows.join('\n')+'\n';
const fixture=fmt(days), years=fmt(records.map(r=>r.join(' ')));
const dir=process.argv[2];
assert(dir);
if(process.argv[3]==='--prepare'){
  fs.writeFileSync(dir+'/gates.txt',fixture,{flag:'wx'});
  fs.writeFileSync(dir+'/years.txt',years,{flag:'wx'});
  console.log(JSON.stringify({G:hash(fixture),Y:hash(years),records,lo:G(-123),hi:G(116)}));
}else{
  assert.equal(read(dir+'/gates.txt'),fixture);
  assert.equal(read(dir+'/years.txt'),years);
  function rows(file,key){
    return read(dir+'/'+file+'.log').split('\n').filter(l=>l.startsWith(key+' ')).map(l=>{
      assert(/^[A-Z_]+(?: -?\d+)+$/.test(l));return l.split(' ').slice(1).map(Number);
    });
  }
  const steps=rows('memo','GATE'), tags=new Map();
  let i=0,hit=0,miss=0,alias=0;
  for(const goal of [-132,132,-132,0]){
    while(i!==goal){
      const next=i+Math.sign(goal-i), k=Math.abs(next)>Math.abs(i)?next:i;
      const prev=tags.get(k&255), found=prev===k;
      const row=steps[hit+miss];
      assert.deepEqual(row,[next,G(next),found?0:1]);
      if(found)hit++;else{miss++;if(prev!==undefined)alias++;tags.set(k&255,k)}
      i=next;
    }
  }
  assert.equal(steps.length,792);assert(alias>0 && hit>0);
  const base=rows('base','YEAR'), memo=rows('memo','YEAR');
  assert.equal(base.length,6);assert.equal(memo.length,6);
  let totals=[0,0,0,0];
  for(let j=0;j<6;j++){
    const r=records[j],a=base[j],b=memo[j];
    for(const q of [a,b]){
      assert.equal(q.length,11);
      assert.deepEqual(q.slice(0,8),[j+1,...r]);
      assert(q[8]>0 && q[8]<1500000 && q[9]>0 && q[10]>=0 && q[10]<=q[9]);
    }
    assert.equal(a[9],a[10]);assert.equal(a[9],b[9]);assert(b[10]<a[10] && b[8]<a[8]);
    totals=totals.map((sum,k)=>sum+[a[8],b[8],a[10],b[10]][k]);
  }
  assert.equal(memo[5][10],0);assert(totals[3]<=239);
  for(const f of ['base','memo'])assert.deepEqual(rows(f,'QA_DONE'),[[6,2]]);
  assert.deepEqual(rows('memo','RESET_DONE'),[[1,1]]);
  console.log(JSON.stringify({hit,miss,alias,totals,years:records.length,gate_count:steps.length}));
}
