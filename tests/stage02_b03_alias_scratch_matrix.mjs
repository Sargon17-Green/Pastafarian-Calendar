import assert from 'node:assert/strict';
import fs from 'node:fs';
import { createHash } from 'node:crypto';
const bytes = fs.readFileSync(process.argv[2]);
const digest = createHash('sha256').update(bytes).digest('hex');
assert.equal(digest, '93a8afdcdfb876669edad7aa0c832a9a19c1f5a141c56d2bee746ad40de1925b');
const { instance } = await WebAssembly.instantiate(bytes);
const e = instance.exports, anchor = -15055671n, M = (1n << 127n) - 1n;
const id = d => d < 0n ? -2n*d : 2n*d+1n;
const keep = x => (x-1n)%M+1n;
function expected(w,t) {
  const a=id(w), b=id(t), d=(w>t?w-t:t-w)+1n, v=t<w?1n:t===w?2n:3n;
  return [17n,19n,23n,29n,31n,37n].map((p,i)=>keep((2n*a+(BigInt(i)+2n)*b+d+v+p*p)**2n+BigInt(i)+1n).toString());
}
function actual(w,t) {
  e.qa_prepare_initial_bowls_fixture(anchor+w,anchor+t);
  const d=new DataView(e.memory.buffer);
  return Array.from({length:6},(_,i)=>{
    const p=28672+64*i, n=d.getUint32(p,true); assert(n>=1&&n<=5);
    let x=0n; for(let j=n-1;j>=0;j--) {const limb=d.getUint32(p+4+4*j,true); assert(limb<2**30); x=(x<<30n)+BigInt(limb);}
    return x.toString();
  });
}
const offsets=[-1073741824n,-5778n,-963n,-31n,0n,31n,963n,5778n,1073741824n];
let count=0;
for(const w of offsets) for(const t of offsets) {
  const a=actual(w,t), b=expected(w,t); assert.deepEqual(a,b,`work=${w}, target=${t}`);
  console.log(JSON.stringify({work_offset:String(w),target_offset:String(t),bowls:a})); count++;
}
console.log(JSON.stringify({scope:'TEMPORARY_QA_WASM_INITIAL_BOWLS_ONLY',digest,pairs:count,bowls:count*6,production:false,stage02_accepted:false}));
