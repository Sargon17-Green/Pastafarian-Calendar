import assert from 'node:assert/strict';
import fs from 'node:fs';
import { createHash } from 'node:crypto';

const bytes = fs.readFileSync(process.argv[2]);
const digest = createHash('sha256').update(bytes).digest('hex');
const module = new WebAssembly.Module(bytes);
assert.deepEqual(WebAssembly.Module.imports(module), []);
assert.deepEqual(
  WebAssembly.Module.exports(module).map(x => x.name).sort(),
  ['memory', 'residue_add_u32']
);

const { instance } = await WebAssembly.instantiate(module);
const e = instance.exports;
const memory = e.memory;
assert.equal(memory.buffer.byteLength, 65536);

const B = 1n << 30n;
const MASK = B - 1n;
const M = (1n << 127n) - 1n;
const CELL = 24;
const dv = () => new DataView(memory.buffer);
const snapshot = (ptr, size = CELL) =>
  Array.from(new Uint8Array(memory.buffer, ptr, size));

function writeRaw(ptr, len, limbs) {
  const d = dv();
  d.setUint32(ptr, len >>> 0, true);
  for (let i = 0; i < 5; i++) d.setUint32(ptr + 4 + 4 * i, (limbs[i] ?? 0) >>> 0, true);
}

function writeValue(ptr, value) {
  assert(value >= 1n && value <= M);
  const limbs = [];
  let rest = value;
  while (rest > 0n) {
    limbs.push(Number(rest & MASK));
    rest >>= 30n;
  }
  writeRaw(ptr, limbs.length, limbs);
}

function readValue(ptr) {
  const d = dv();
  const len = d.getUint32(ptr, true);
  assert(len >= 1 && len <= 5, 'invalid output length');
  const limbs = [];
  for (let i = 0; i < 5; i++) {
    const limb = d.getUint32(ptr + 4 + 4 * i, true);
    assert(BigInt(limb) < B, 'output limb outside base');
    if (i >= len) assert.equal(limb, 0, 'unused output limb must be zero');
    limbs.push(limb);
  }
  assert.notEqual(limbs[len - 1], 0, 'output must have no leading zero limb');
  if (len === 5) assert(limbs[4] <= 127, 'output exceeds M');
  let value = 0n;
  for (let i = len - 1; i >= 0; i--) value = value * B + BigInt(limbs[i]);
  assert(value >= 1n && value <= M, 'output outside residue domain');
  return value;
}

function expected(value, delta) {
  return (value + BigInt(delta) - 1n) % M + 1n;
}

function exercise(value, delta) {
  const src = 1024;
  const dst = 2048;
  writeValue(src, value);
  const sourceBefore = snapshot(src);
  writeRaw(dst, 1, [77, 0, 0, 0, 0]);
  const outStatus = e.residue_add_u32(dst, src, delta);
  assert.equal(outStatus, 0, 'out-of-place status');
  assert.equal(readValue(dst), expected(value, delta), 'out-of-place result');
  assert.deepEqual(snapshot(src), sourceBefore, 'out-of-place must preserve source');

  writeValue(src, value);
  const inStatus = e.residue_add_u32(src, src, delta);
  assert.equal(inStatus, 0, 'in-place status');
  assert.equal(readValue(src), expected(value, delta), 'in-place result');
}

const boundaryValues = [
  1n, 2n, B - 1n, B, B + 1n,
  B ** 2n - 1n, B ** 2n,
  B ** 4n - 1n, B ** 4n,
  M - 4294967295n, M - 1n, M
];
const deltas = [0, 1, 2, Number(B - 1n), Number(B), Number(B + 1n), 2147483648, 4294967295];
let cases = 0;
for (const value of boundaryValues) {
  for (const delta of deltas) {
    exercise(value, delta);
    cases++;
  }
}

let state = 0x123456789abcdefn;
for (let i = 0; i < 256; i++) {
  state = (state * 6364136223846793005n + 1442695040888963407n) % M;
  const value = state + 1n;
  const delta = Number((state ^ BigInt(i * 2654435761)) & 0xffffffffn);
  exercise(value, delta);
  cases++;
}

const invalidSources = [
  { name: 'length-zero', len: 0, limbs: [0, 0, 0, 0, 0] },
  { name: 'length-six', len: 6, limbs: [1, 0, 0, 0, 0] },
  { name: 'zero-value', len: 1, limbs: [0, 0, 0, 0, 0] },
  { name: 'leading-zero', len: 2, limbs: [1, 0, 0, 0, 0] },
  { name: 'unused-limb', len: 1, limbs: [1, 1, 0, 0, 0] },
  { name: 'limb-equals-base', len: 1, limbs: [Number(B), 0, 0, 0, 0] },
  { name: 'top-limb-over-M', len: 5, limbs: [Number(MASK), Number(MASK), Number(MASK), Number(MASK), 128] }
];
let invalidSourceCases = 0;
for (const item of invalidSources) {
  const src = 8192;
  const dst = 12288;
  writeRaw(src, item.len, item.limbs);
  writeValue(dst, 987654321n);
  const srcBefore = snapshot(src);
  const dstBefore = snapshot(dst);
  const status = e.residue_add_u32(dst, src, 17);
  assert.equal(status, 2, item.name + ' status');
  assert.deepEqual(snapshot(src), srcBefore, item.name + ' source atomicity');
  assert.deepEqual(snapshot(dst), dstBefore, item.name + ' destination atomicity');
  invalidSourceCases++;
}

writeRaw(8192, 1, [0, 0, 0, 0, 0]);
const invalidInPlaceBefore = snapshot(8192);
assert.equal(e.residue_add_u32(8192, 8192, 1), 2, 'invalid in-place source status');
assert.deepEqual(snapshot(8192), invalidInPlaceBefore, 'invalid in-place source atomicity');

const good = 4096;
writeValue(good, 123456789n);
const goodBefore = snapshot(good);
const invalidPointerCalls = [
  [0, good],
  [1025, good],
  [65513, good],
  [good, 0],
  [good, 65513]
];
for (const [dst, src] of invalidPointerCalls) {
  assert.equal(e.residue_add_u32(dst, src, 1), 1, 'invalid pointer status');
  assert.deepEqual(snapshot(good), goodBefore, 'invalid pointer must not mutate valid source');
}

const overlap = 16384;
writeValue(overlap, 12345n);
const overlapBefore = snapshot(overlap, 32);
assert.equal(e.residue_add_u32(overlap + 4, overlap, 1), 1, 'partial overlap status');
assert.deepEqual(snapshot(overlap, 32), overlapBefore, 'partial overlap atomicity');

const edge = 65512;
writeValue(edge, M);
assert.equal(e.residue_add_u32(edge, edge, 1), 0, 'last valid cell status');
assert.equal(readValue(edge), 1n, 'last valid cell wrap');

const second = (await WebAssembly.instantiate(module)).instance;
const secondMemory = second.exports.memory;
const secondView = new DataView(secondMemory.buffer);
writeValue(1024, 7n);
secondView.setUint32(1024, 1, true);
secondView.setUint32(1028, 99, true);
for (let i = 1; i < 5; i++) secondView.setUint32(1028 + 4 * i, 0, true);
const secondBefore = Array.from(new Uint8Array(secondMemory.buffer, 1024, CELL));
assert.equal(e.residue_add_u32(1024, 1024, 1), 0, 'first instance independent call');
assert.deepEqual(
  Array.from(new Uint8Array(secondMemory.buffer, 1024, CELL)),
  secondBefore,
  'second instance memory must remain independent'
);
assert.equal(secondMemory.buffer.byteLength, 65536);
assert.equal(memory.buffer.byteLength, 65536);

console.log(JSON.stringify({
  project_id: 'PC-BRANCH-WAT-SPANISH',
  scope: 'OPTION_B_BOUNDED_ALIAS_SAFE_RESIDUE_PRIMITIVE',
  wasm_sha256: digest,
  base: '1073741824',
  modulus: M.toString(),
  cell_bytes: CELL,
  successful_value_delta_pairs: cases,
  in_place_cases: cases,
  out_of_place_cases: cases,
  invalid_source_cases: invalidSourceCases + 1,
  invalid_pointer_cases: invalidPointerCalls.length,
  partial_overlap_cases: 1,
  independent_instances: 2,
  memory_bytes_per_instance: 65536,
  production_integrated: false,
  oracle_linked: false,
  stage02_accepted: false
}));
