import assert from 'node:assert/strict';
import fs from 'node:fs';
import { createHash } from 'node:crypto';

function readArray(memory, ptr, length, label) {
  assert(Number.isInteger(ptr) && ptr > 0, `${label}: invalid pointer`);
  assert(Number.isInteger(length) && length >= 0, `${label}: invalid length`);
  assert(ptr + length * 4 <= memory.buffer.byteLength, `${label}: range outside linear memory`);
  const d = new DataView(memory.buffer);
  return Array.from({ length }, (_, i) => d.getUint32(ptr + 4 * i, true));
}

function readYearNumber(memory, ptr) {
  assert(ptr > 0 && ptr + 32 <= memory.buffer.byteLength, 'year-number pointer outside memory');
  const d = new DataView(memory.buffer);
  const sign = d.getInt32(ptr, true);
  const length = d.getUint32(ptr + 4, true);
  const capacity = d.getUint32(ptr + 8, true);
  assert([-1, 0, 1].includes(sign), 'invalid year sign');
  assert(length >= 1 && length <= capacity && length <= 4, 'invalid year limb length');
  let magnitude = 0n;
  for (let i = length - 1; i >= 0; i--) {
    const limb = d.getUint32(ptr + 12 + 4 * i, true);
    assert(limb < 2 ** 30, 'year limb outside base');
    magnitude = magnitude * (1n << 30n) + BigInt(limb);
  }
  assert(sign !== 0 || magnitude === 0n, 'zero sign with nonzero magnitude');
  return (BigInt(sign) * magnitude).toString();
}

function hashWord(word) {
  const bytes = Buffer.alloc(word.length * 4);
  const d = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  word.forEach((value, index) => d.setUint32(index * 4, value, true));
  return createHash('sha256').update(bytes).digest('hex');
}

function readStructure(memory, structurePtr, expectedYear) {
  assert(structurePtr > 0 && structurePtr + 40 <= memory.buffer.byteLength, 'structure pointer outside memory');
  const d = new DataView(memory.buffer);
  const cutletCount = d.getUint32(structurePtr, true);
  const cutletPartitionPtr = d.getUint32(structurePtr + 4, true);
  const cutletNamesPtr = d.getUint32(structurePtr + 8, true);
  const monthCount = d.getUint32(structurePtr + 12, true);
  const monthLengthsPtr = d.getUint32(structurePtr + 16, true);
  const weavePtr = d.getUint32(structurePtr + 20, true);
  const monthNamesPtr = d.getUint32(structurePtr + 24, true);
  const gateCount = d.getUint32(structurePtr + 28, true);
  const yearLength = d.getUint32(structurePtr + 32, true);
  const required = d.getInt32(structurePtr + 36, true);

  const actual = {
    cutlet_partition: readArray(memory, cutletPartitionPtr, cutletCount, 'cutlet partition'),
    cutlet_names: readArray(memory, cutletNamesPtr, cutletCount, 'cutlet names'),
    month_lengths: readArray(memory, monthLengthsPtr, monthCount, 'month lengths'),
    month_names: readArray(memory, monthNamesPtr, monthCount, 'month names'),
    weave_word: readArray(memory, weavePtr, yearLength, 'weave word'),
    gate_count: gateCount,
    year_length: yearLength,
    required,
    cutlet_count: cutletCount,
    month_count: monthCount,
    weave_ptr: weavePtr,
  };

  assert.equal(actual.cutlet_count, expectedYear.cutlet_partition.length, 'cutlet count');
  assert.equal(actual.month_count, expectedYear.month_lengths.length, 'month count');
  assert.equal(actual.year_length, expectedYear.length, 'year length');
  assert.equal(actual.gate_count, expectedYear.close_index - expectedYear.open_index, 'gate count');
  const expectedRequired = expectedYear.open_index < 0 && expectedYear.close_index > 0
    ? -expectedYear.open_index : -1;
  assert.equal(actual.required, expectedRequired, 'required crossing gate');
  assert.deepEqual(actual.cutlet_partition, expectedYear.cutlet_partition, 'cutlet partition');
  assert.deepEqual(actual.cutlet_names, expectedYear.cutlet_names, 'cutlet names');
  assert.deepEqual(actual.month_lengths, expectedYear.month_lengths, 'month lengths');
  assert.deepEqual(actual.month_names, expectedYear.month_names, 'month names');
  assert.deepEqual(actual.weave_word, expectedYear.weave_word, 'full month weave');
  assert.equal(hashWord(actual.weave_word), expectedYear.weave_word_sha256, 'full weave SHA256');
  return actual;
}


const expected = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const module = await WebAssembly.compile(fs.readFileSync(process.argv[2]));
assert.deepEqual(WebAssembly.Module.imports(module), []);
const exportNames = WebAssembly.Module.exports(module).map(e=>e.name).sort();
assert.deepEqual(exportNames, ["memory","calendar_status","calendar_date","calendar_structure_ptr","wide_calendar_result_year","wide_calendar_result_cutlet","wide_calendar_result_day_in_cutlet","wide_calendar_result_month","wide_calendar_result_day_in_month"].sort());
const guards = [48999936,49023112,49039936,49063112,49063936,49087112];
let bytes=0;
for (const test of expected.cases) {
  const e=(await WebAssembly.instantiate(module)).exports;
  assert.equal(e.calendar_status(),0);
  assert.throws(()=>e.wide_calendar_result_year(),WebAssembly.RuntimeError);
  for(const p of guards) new Uint8Array(e.memory.buffer,p,64).fill(0xa5);
  assert.equal(e.calendar_date(BigInt(expected.calculation_day),BigInt(test.target)),1);
  assert.equal(e.calendar_status(),2);
  const fields=[readYearNumber(e.memory,e.wide_calendar_result_year()),e.wide_calendar_result_cutlet(),e.wide_calendar_result_day_in_cutlet(),e.wide_calendar_result_month(),e.wide_calendar_result_day_in_month()];
  assert.deepEqual(fields,test.expected,test.label);
  const year=expected.years.find(y=>y.year===test.year);
  const structure=readStructure(e.memory,e.calendar_structure_ptr(),year);
  assert.equal(structure.weave_ptr,49000000);
  for(const p of guards) assert(new Uint8Array(e.memory.buffer,p,64).every(x=>x===0xa5),'guard overwritten');
  assert.throws(()=>e.calendar_date(BigInt(expected.calculation_day),BigInt(test.target)),WebAssembly.RuntimeError);
  assert.equal(e.calendar_status(),2);
  bytes+=4*structure.weave_word.length;
  console.log(JSON.stringify({case:test.label,target:test.target,fields,full_weave_sha256:hashWord(structure.weave_word),weave_bytes:4*structure.weave_word.length,guards:true,pre_result_refused:true,reuse_refused:true,memory_bytes:e.memory.buffer.byteLength}));
}
console.log(JSON.stringify({status:"PRODUCTION_ENTRYPOINT_BOUNDED_PASS_NOT_STAGE02_ACCEPTANCE",cases:expected.cases.length,full_weave_bytes:bytes,stage02_accepted:false}));
