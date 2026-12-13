'use strict';
// QA kisimi. §O-mi indeksit immikkoortillugit naatsorsorpavut. §R-imut allannguutaanngilaq.
const {Worker, isMainThread, parentPort, workerData} = require('node:worker_threads');
const {readFileSync} = require('node:fs');
const {createHash} = require('node:crypto');
const assert = require('node:assert/strict');
const sha = data => createHash('sha256').update(data).digest('hex');
function pinned(path, expected) {
  const b = readFileSync(path);
  assert.equal(sha(b), expected, path);
  return b.toString('utf8');
}
const raw = pinned('scripts/stage1_multivector_full_oracle.js',
                   '32eb98c463b2b455ee2093392dcfb7ae0b04ef422c5ab84fd7cdbe86920c76c4');
const core = raw.slice(0, raw.indexOf('function check(')).replace(/^#!.*\n/,'');
const {sauce,choose,F} = Function(core+'\nreturn {sauce,choose,F}')();
const cap = 1400, lanes = 4;
function partition(lane) {
  const out = [];
  for (let p = lane; p < cap*2; p += lanes) {
    const i = (p%2 ? -1 : 1) * (1+Math.floor(p/2));
    const g = 41 + Number(choose(sauce(F,F+i),1,1,922n));
    out.push([i,g]);
  }
  return out;
}
function join(rows) {
  const gaps = new Map(), G = new Map([[0,F]]);
  for (const [i,g] of rows) {
    assert(Number.isSafeInteger(i) && i!==0 && Math.abs(i)<=cap && !gaps.has(i));
    assert(Number.isSafeInteger(g) && g>=42 && g<=963);
    gaps.set(i,g);
  }
  assert.equal(gaps.size,cap*2);
  for (const s of [-1,1]) for (let j=1; j<=cap; ++j) {
    const i = j*s;
    G.set(i, G.get(i-s)+s*gaps.get(i));
  }
  return Array.from({length:2*cap+1},(_,k)=>G.get(k-cap));
}
async function check(dir) {
  const controls = pinned(dir+'/gates.txt','090a0317d21b768a5b14bb1e11272bb9b1d761b6f52155e159fcdb525f3a35c8')
    .trim().split('\n').map(Number);
  const steps = pinned(dir+'/memo.log','073fcca454ce362dace01c78a1acaedce7fdf9caf4af8934fde7e269dc46f07b')
    .split('\n').filter(s=>s.startsWith('GATE ')).map(s=>s.split(' ').slice(1,3).map(Number));
  const pool = [];
  try {
    const chunks = await Promise.all(Array.from({length:lanes}, (_,lane)=>new Promise((resolve,reject)=>{
      const w = new Worker(__filename,{workerData:lane,resourceLimits:{maxOldGenerationSizeMb:64}});
      pool.push(w);
      let rows;
      w.once('message',r=>{rows=r});
      w.once('error',reject);
      w.once('exit',rc=>rc===0 && rows?.length===700 ? resolve(rows) : reject(Error('Inernera amigarpoq')));
    })));
    const list=chunks.flat(), A=join(list);
    assert.deepEqual(join(list.slice().reverse()),A);
    assert.deepEqual(A.slice(cap-132,cap+133), controls);
    assert.equal(steps.length,792);
    for(const [i,day] of steps) assert.equal(A[cap+i],day);
    for(const bad of [null,list[1],[0,42],[cap+1,42],[1,41],[1,964],[1,42.5]]) {
      const mut=list.slice(1);
      if(bad) mut.push(bad);
      assert.throws(()=>join(mut),assert.AssertionError);
    }
    const digest=sha(A.join('\n')+'\n');
    assert.equal(digest,'d71da3f2eafa5e2c72bc403c22f6e887344d3a80c09c1525b8602ddb95941013');
    console.log(JSON.stringify({lanes, gaps:list.length, control:controls.length,
      steps:steps.length, negatives:7, endpoints:[A[0]-F,A.at(-1)-F],sha256:digest}));
  } finally {
    await Promise.all(pool.map(w=>w.terminate()));
  }
}
if (isMainThread) {
  const watchdog=setTimeout(()=>process.exit(124),30000);
  check(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1}).finally(()=>clearTimeout(watchdog));
} else {
  parentPort.postMessage(partition(workerData));
}
