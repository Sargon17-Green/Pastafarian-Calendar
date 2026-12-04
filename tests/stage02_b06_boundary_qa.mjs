import assert from 'node:assert/strict';
import fs from 'node:fs';
import { createHash } from 'node:crypto';

const mode = process.argv[2];

function readExpected(path) {
  return JSON.parse(fs.readFileSync(path, 'utf8'));
}

function readTrace(e, memory) {
  const ptr = e.qa_trace_ptr();
  assert(ptr > 0 && ptr + 80 <= memory.buffer.byteLength, 'trace header pointer outside memory');
  const d = new DataView(memory.buffer);
  return Array.from({ length: 20 }, (_, i) => d.getUint32(ptr + 4 * i, true));
}

function readTraceEvents(e, memory, count) {
  const ptr = e.qa_trace_ptr() + 80;
  assert(Number.isInteger(count) && count >= 0 && count <= 256, 'trace event count outside capacity');
  assert(ptr + count * 32 <= memory.buffer.byteLength, 'trace event range outside memory');
  const d = new DataView(memory.buffer);
  return Array.from({ length: count }, (_, i) => {
    const p = ptr + i * 32;
    return {
      sequence: d.getUint32(p, true),
      function_id: d.getUint32(p + 4, true),
      index: d.getUint32(p + 8, true),
      base: d.getUint32(p + 12, true),
      address: d.getUint32(p + 16, true),
      value: d.getUint32(p + 20, true),
      extra: d.getUint32(p + 24, true),
      old_capacity: d.getUint32(p + 28, true),
    };
  });
}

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

async function diagnose(variant, wasmPath, expectedPath) {
  const expected = readExpected(expectedPath);
  const case5001 = expected.cases.find(c => c.label === 'next-open+1');
  assert(case5001, 'missing closing+1 case');
  const module = await WebAssembly.compile(fs.readFileSync(wasmPath));
  const instance = await WebAssembly.instantiate(module);
  const e = instance.exports;
  e.qa_log_reset();
  e.qa_reset_trace();
  const calculationDay = e.wide_day_from_i64(BigInt(expected.calculation_day));
  const targetDay = e.wide_day_from_i64(BigInt(case5001.target));
  const yearPtr = e.wide_find_target_year(calculationDay, targetDay);
  assert(yearPtr > 0, 'find-target-year did not return a year pointer');
  let success = false;
  let structurePtr = 0;
  let error = null;
  let stack = null;
  try {
    structurePtr = e.wide_build_year_structure(calculationDay, yearPtr);
    success = structurePtr > 0;
  } catch (err) {
    error = String(err);
    stack = String(err?.stack ?? '').slice(0, 3000);
  }
  const trace = readTrace(e, e.memory);
  const traceEvents = readTraceEvents(e, e.memory, trace[16]);
  assert.equal(trace[17], 0, 'trace event buffer overflow flag');
  assert.equal(trace[18], 1, 'trace format version');
  assert.equal(trace[19], 256, 'trace event capacity header');
  const callsiteEventCount = e.qa_log_count();
  const outputBytes = trace[3] * 4;
  const suffixBytes = trace[1] * 4;
  const metrics = {
    year_length: trace[3],
    month_count: trace[4],
    closure_b: trace[0],
    closure_suffix_slots: trace[1],
    closure_pos: trace[2],
    output_base: trace[7],
    counts_base: trace[8],
    output_required_bytes: outputBytes,
    output_stride_before_counts: trace[8] - trace[7],
    output_overlap_bytes: trace[8] >= trace[7] ? Math.max(0, outputBytes - (trace[8] - trace[7])) : 0,
    slots_a_base: trace[5],
    slots_b_base: trace[6],
    slots_required_bytes: suffixBytes,
    slots_a_to_b_stride_bytes: trace[6] - trace[5],
    slots_a_to_b_overlap_bytes: Math.max(0, suffixBytes - (trace[6] - trace[5])),
    ct_q_base: trace[11],
    slots_b_to_q_stride_bytes: trace[11] - trace[6],
    slots_b_to_q_overlap_bytes: trace[11] >= trace[6] ? Math.max(0, suffixBytes - (trace[11] - trace[6])) : 0,
    trace_cell_bytes: trace[14],
    max_year_length: trace[15],
  };
  console.log(JSON.stringify({ variant, success, structure_ptr: structurePtr, error, stack, trace, trace_events: traceEvents, metrics, callsite_event_count: callsiteEventCount }));
}

async function fullRun(wasmPath, expectedPath, layoutPath) {
  const expected = readExpected(expectedPath);
  const candidateLayout = layoutPath ? readExpected(layoutPath) : null;
  const expectedAddresses = candidateLayout?.expected_addresses ?? {
    s_WF_OUT: 49000000,
    s_WF_COUNTS: 233000,
    s_WF_FIRSTPOS: 234000,
    s_WF_LASTPOS: 235000,
    s_CT_SLOTS_A: 49040000,
    s_CT_SLOTS_B: 49064000,
    s_CT_Q: 1040000,
    s_CT_PREFIX_BASE: 1100000,
  };
  const candidateId = candidateLayout?.candidate_id ?? null;
  const layoutKind = candidateLayout?.layout_kind ?? 'FULL_RELOCATION';
  const module = await WebAssembly.compile(fs.readFileSync(wasmPath));
  let totalWeaveBytes = 0;
  for (const testCase of expected.cases) {
    const year = expected.years.find(y => y.year === testCase.year);
    assert(year, `missing independent year ${testCase.year}`);
    const instance = await WebAssembly.instantiate(module);
    const e = instance.exports;
    const memory = e.memory;
    e.qa_log_reset();
    e.qa_reset_guards();

    const calculationDay = e.wide_day_from_i64(BigInt(expected.calculation_day));
    const targetDay = e.wide_day_from_i64(BigInt(testCase.target));
    const status = e.wide_calendar_date(calculationDay, targetDay);
    assert(status > 0, `${testCase.label}: calendar_date status`);

    const actualFields = [
      readYearNumber(memory, e.wide_calendar_result_year()),
      e.wide_calendar_result_cutlet(),
      e.wide_calendar_result_day_in_cutlet(),
      e.wide_calendar_result_month(),
      e.wide_calendar_result_day_in_month(),
    ];
    const expectedFields = [String(testCase.expected[0]), ...testCase.expected.slice(1).map(Number)];
    assert.deepEqual(actualFields, expectedFields, `${testCase.label}: five public accessors`);

    const callsiteEventCount = e.qa_log_count();
    assert(callsiteEventCount > 0 && callsiteEventCount <= 131072, `${testCase.label}: callsite event log count`);
    const structurePtr = e.qa_structure_ptr();
    const structure = readStructure(memory, structurePtr, year);
    assert.equal(e.qa_output_ptr(), structure.weave_ptr, `${testCase.label}: output pointer identity`);
    const guardsOk = candidateLayout?.guarded_buffers?.includes('s_CT_SLOTS_A')
      ? e.qa_slots_guards_ok()
      : e.qa_guards_ok();
    assert.equal(guardsOk, 1, `${testCase.label}: active candidate guard zones intact`);

    const trace = readTrace(e, memory);
    const traceEvents = readTraceEvents(e, memory, trace[16]);
    const outputBytes = trace[3] * 4;
    const outputStrideBytes = expectedAddresses.s_WF_COUNTS - expectedAddresses.s_WF_OUT;
    const outputScratchOverlapBytes = outputStrideBytes > 0
      ? Math.max(0, outputBytes - outputStrideBytes)
      : 0;
    assert(traceEvents.length > 0, `${testCase.label}: no actual store trace events`);
    assert.equal(trace[17], 0, `${testCase.label}: trace event buffer overflow`);
    assert.equal(trace[18], 1, `${testCase.label}: trace format version`);
    assert.equal(trace[19], 256, `${testCase.label}: trace event capacity`);
    assert.equal(trace[3], year.length, `${testCase.label}: closure year length`);
    assert.equal(trace[4], year.month_lengths.length, `${testCase.label}: closure month count`);
    assert.equal(trace[1] + trace[2], trace[3], `${testCase.label}: suffix length identity`);
    assert(trace[1] > 0 && trace[2] < trace[3], `${testCase.label}: nonempty closure suffix and valid position`);
    assert(trace[1] <= expected.max_year_length, `${testCase.label}: suffix exceeds contract bound`);
    assert.equal(trace[13], trace[1] * 4, `${testCase.label}: suffix byte count`);
    assert(trace[13] <= expected.max_year_length * 4, `${testCase.label}: suffix bytes exceed contract bound`);
    assert.equal(trace[14], 4416, `${testCase.label}: big-integer cell size`);
    assert.equal(trace[15], expected.max_year_length, `${testCase.label}: instrumented capacity`);
    assert.equal(trace[12], expectedAddresses.s_CT_PREFIX_BASE, `${testCase.label}: prefix table base`);
    assert.equal(trace[11], expectedAddresses.s_CT_Q, `${testCase.label}: CT_Q base`);
    assert.equal(trace[5], expectedAddresses.s_CT_SLOTS_A, `${testCase.label}: slots A base`);
    assert.equal(trace[6], expectedAddresses.s_CT_SLOTS_B, `${testCase.label}: slots B base`);
    assert.equal(trace[7], expectedAddresses.s_WF_OUT, `${testCase.label}: weave output base`);
    assert.equal(trace[8], expectedAddresses.s_WF_COUNTS, `${testCase.label}: counts base`);
    assert.equal(trace[9], expectedAddresses.s_WF_FIRSTPOS, `${testCase.label}: first-position table base`);
    assert.equal(trace[10], expectedAddresses.s_WF_LASTPOS, `${testCase.label}: last-position table base`);
    if (testCase.label === 'next-open+1') {
      const crossing = traceEvents.find(ev => ev.function_id === 3 && ev.index === 5000);
      assert(crossing, 'year5001: no instrumented s_ct_finish_closure output store at index 5000');
      assert.equal(crossing.base, expectedAddresses.s_WF_OUT, 'year5001: candidate weave output base');
      assert.equal(crossing.address, expectedAddresses.s_WF_OUT + 5000 * 4, 'year5001: candidate weave output address at old capacity boundary');
      assert.equal(crossing.old_capacity, 5000, 'year5001: recorded historical output capacity');
    }

    totalWeaveBytes += structure.weave_word.length * 4;
    console.log(JSON.stringify({
      candidate_id: candidateId,
      layout_kind: layoutKind,
      case: testCase.label,
      target: testCase.target,
      year: testCase.year,
      expected_fields: expectedFields,
      actual_fields: actualFields,
      all_five_accessors_match: true,
      cutlet_partition_match: true,
      cutlet_names_match: true,
      month_lengths_match: true,
      month_names_match: true,
      full_weave_match: true,
      full_weave_positions: structure.weave_word.length,
      full_weave_sha256: hashWord(structure.weave_word),
      closure_trace: trace,
      trace_events: traceEvents,
      callsite_event_count: callsiteEventCount,
      guard_zones_intact: true,
      output_bytes: outputBytes,
      output_scratch_overlap_bytes: outputScratchOverlapBytes,
      year_length_bound_5778: true,
    }));
    if (typeof global.gc === 'function') global.gc();
  }
  console.log(JSON.stringify({
    gate: 'B06_BOUNDARY_FULL_WEAVE_AND_FIVE_FIELD_PASS',
    candidate_id: candidateId,
    layout_kind: layoutKind,
    cases: expected.cases.length,
    unique_years: expected.years.length,
    full_weave_bytes_compared: totalWeaveBytes,
    max_year_length: expected.max_year_length,
    temporary_qa_only: true,
    production_source_modified: false,
    stage02_accepted: false,
  }));
}

try {
  if (mode === 'diagnostic') {
    await diagnose(process.argv[3], process.argv[4], process.argv[5]);
  } else if (mode === 'full') {
    await fullRun(process.argv[3], process.argv[4], process.argv[5]);
  } else {
    throw new Error(`unknown mode: ${mode}`);
  }
} catch (error) {
  console.error(error?.stack ?? String(error));
  process.exitCode = 1;
}
