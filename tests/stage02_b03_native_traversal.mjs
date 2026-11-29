// QA-only traversal; not an independent calendar oracle.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {performance} from 'node:perf_hooks';
const [path,countText]=process.argv.slice(2);
const count=Number(countText);
assert([1,10,100].includes(count));
const start=performance.now();
const e=new WebAssembly.Instance(new WebAssembly.Module(readFileSync(path))).exports;
const anchor=-15055671n;
function read(p){
  const b=e.memory.buffer;
  assert(Number.isInteger(p)&&p>0&&p+12<=b.byteLength);
  const d=new DataView(b),s=d.getInt32(p,true),n=d.getUint32(p+4,true),c=d.getUint32(p+8,true);
  assert([-1,0,1].includes(s)&&n<=c&&c>=1&&c<=1024&&p+12+4*c<=b.byteLength);
  assert.equal(s===0,n===0);
  let x=0n;
  for(let i=n-1;i>=0;i--){
    const v=d.getUint32(p+12+4*i,true);
    assert(v<2**30&&(i!==n-1||v!==0));
    x=(x<<30n)+BigInt(v);
  }
  return BigInt(s)*x;
}
function record(p){
  assert(Number.isInteger(p)&&p>0&&p+20<=e.memory.buffer.byteLength);
  const d=new DataView(e.memory.buffer);
  return Array.from({length:5},(_,i)=>read(d.getUint32(p+4*i,true)));
}
function emit(step,r,ms){
  const [year,oi,ci,od,cd]=r;
  assert(cd-od>=252n&&cd-od<=5778n&&ci-oi>=6n);
  console.log(JSON.stringify({step,year:String(year),open_index:String(oi),close_index:String(ci),open_day:String(od),close_day:String(cd),length:String(cd-od),elapsed_ms:ms,total_ms:performance.now()-start,wasm_bytes:e.memory.buffer.byteLength,rss_bytes:process.memoryUsage.rss()}));
}
const c=e.wide_day_from_i64(anchor);
let t=performance.now(),p=e.wide_year5000(c),r=record(p);
assert.equal(r[0],5000n);assert(r[3]<anchor&&anchor<=r[4]);
assert.deepEqual([r[1],r[2],r[4]-r[3]],[-5n,6n,4922n]);
emit(0,r,performance.now()-t);
for(let i=1;i<=count;i++){
  t=performance.now();
  const q=e.wide_previous_year(c,p),next=record(q);
  assert.equal(next[0],5000n-BigInt(i));
  assert.equal(next[2],r[1]);assert.equal(next[4],r[3]);
  assert.deepEqual(record(p),r);assert.equal(read(c),anchor);
  emit(i,next,performance.now()-t);p=q;r=next;
}
console.log(JSON.stringify({scope:'actual WAT traversal, not independent oracle',batch:count,completed:true}));
