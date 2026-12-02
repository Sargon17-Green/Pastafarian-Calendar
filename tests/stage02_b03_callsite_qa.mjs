import assert from 'node:assert/strict';
import fs from 'node:fs';
import { createHash } from 'node:crypto';

const [wasmPath, expectedPath, auditPath, eventsPath] = process.argv.slice(2);
assert(wasmPath && expectedPath && auditPath && eventsPath, 'usage: node stage02_b03_callsite_qa.mjs <wasm> <expected.json> <audit.json> <events.jsonl>');
const expected = JSON.parse(fs.readFileSync(expectedPath, 'utf8'));
const audit = JSON.parse(fs.readFileSync(auditPath, 'utf8'));
assert.equal(audit.project_id, 'PC-BRANCH-WAT-SPANISH');
assert.equal(audit.source_git_blob, '70267bb5730678f81d6138a2224d6b8d9a193eb8');
assert.equal(audit.callsite_count, 16);
assert.deepEqual(audit.alias_conflicts, [5]);

const { instance } = await WebAssembly.instantiate(fs.readFileSync(wasmPath));
const e = instance.exports;
e.qa_log_reset();
assert.equal(e.memory.buffer.byteLength, 160 * 1024 * 1024, 'QA snapshot memory was not grown to 160 MiB');
const M = (1n << 127n) - 1n;
const B = 1n << 30n;
const TMP1 = 4224;
const TMP8 = 4672;
const TMP8_END = 4736;
const LOG_BASE = 100663296;
const RECORD_BYTES = 272;

function view() { return new DataView(e.memory.buffer); }
function bytesAt(pointer, length = 64) {
  return Buffer.from(new Uint8Array(e.memory.buffer, pointer, length));
}
function decodeCell(pointer) {
  const d = view();
  const length = d.getUint32(pointer, true);
  assert(length >= 1 && length <= 5, 'noncanonical residue length ' + length + ' at ' + pointer);
  let value = 0n;
  for (let i = length - 1; i >= 0; i -= 1) {
    const limb = d.getUint32(pointer + 4 + 4 * i, true);
    assert(BigInt(limb) < B, 'limb outside base 2^30 at ' + pointer);
    if (i === length - 1) assert(limb !== 0, 'zero top limb at ' + pointer);
    value = (value << 30n) + BigInt(limb);
  }
  if (length === 5) assert(d.getUint32(pointer + 20, true) <= 127, 'top limb exceeds M');
  assert(value >= 1n && value <= M, 'residue outside 1..M at ' + pointer);
  return { value, bytes: bytesAt(pointer, 64) };
}
function readResidue(pointer) { return decodeCell(pointer).value.toString(); }
function readBowls() {
  return Array.from({ length: 6 }, (_, i) => readResidue(28672 + 64 * i));
}
function readOrder46() {
  const d = view();
  return Array.from({ length: 6 }, (_, i) => d.getUint32(30784 + 4 * i, true));
}
function wide(value) { return e.wide_day_from_i64(BigInt(value)); }
function makeYear(record) {
  return e.qa_year_new(
    wide(record.year), wide(record.open_index), wide(record.close_index),
    wide(record.open_day), wide(record.close_day)
  );
}
function assertYear(pointer, record, label) {
  const ok = e.qa_year_matches(
    pointer, wide(record.year), wide(record.open_index), wide(record.close_index),
    wide(record.open_day), wide(record.close_day)
  );
  assert.equal(ok, 1, 'five-field year-record mismatch: ' + label);
}
function emit(kind, detail) {
  console.log(JSON.stringify({ kind, ...detail }));
}

// Four ordered input probes.
assert.equal(expected.input_probes.length, 4);
for (const probe of expected.input_probes) {
  e.qa_prepare_initial_bowls_fixture(BigInt(probe.work_day), BigInt(probe.asked_day));
  const actual = readBowls();
  assert.deepEqual(actual, probe.initial_bowls, 'initial bowl mismatch: ' + probe.label);
  emit('ORDERED_INPUT_PROBE_PASS', { label: probe.label, bowls: actual });
}

// Full six-bowl sauce and visible-drop order.
const foundationDay = BigInt(expected.work_day);
e.qa_prepare_initial_bowls_fixture(foundationDay, foundationDay);
const initialBowls = readBowls();
assert.deepEqual(initialBowls, expected.foundation_sauce.initial_bowls, 'six initial bowls mismatch');
e.qa_apply_drops();
e.qa_post_stir12();
const finalBowls = readBowls();
const order46 = readOrder46();
assert.deepEqual(finalBowls, expected.foundation_sauce.final_bowls, 'six final bowls mismatch');
assert.deepEqual(order46, expected.foundation_sauce.order46, 'ORDER46 mismatch');
emit('COMPLETE_FINAL_SAUCE_PASS', { initial_bowls: initialBowls, final_bowls: finalBowls, order46 });

// All selector call sites in ask().
assert.equal(expected.selector_probes.length, 8);
for (const probe of expected.selector_probes) {
  const result = e.qa_selector_probe(probe.bowl_id, probe.seal, probe.n);
  assert.equal(result[0], probe.direction, 'selector direction mismatch');
  assert.equal(result[1], probe.rank, 'selector rank mismatch');
  const first = readResidue(e.qa_first_ptr());
  const next = e.qa_next46(probe.bowl_id);
  assert.equal(first, probe.first, 'selector first residue mismatch');
  assert.equal(next, probe.next_bowl, 'next46 mismatch');
  emit('ORDERED_SELECTOR_PROBE_PASS', {
    bowl_id: probe.bowl_id, seal: probe.seal, n: probe.n,
    next_bowl: next, first, direction: result[0], rank: result[1]
  });
}

// Exercise the wide-day path, all three ask() calls, and the ring-step call site.
e.qa_sauce_wide(foundationDay, foundationDay + 1n);
const askDirection = e.qa_ask(1, 1);
assert(askDirection === 1 || askDirection === -1);
const ringResult = e.qa_ring_step(17);
assert.equal(ringResult, 18, 'ring-step residue increment mismatch');
emit('WIDE_CALLCHAIN_AND_RING_STEP_PASS', { ask_direction: askDirection, ring_step_17_to_18: ringResult });

// Native anchor 5000 plus independently generated signed-year transitions.
const yearBounds = expected.year_boundaries;
const years = yearBounds.records;
const foundation = wide(expected.work_day);
const anchorExpected = yearBounds.anchor;
assert.deepEqual(anchorExpected, {
  year: 5000, open_index: -4, close_index: 4,
  open_day: -15057703, close_day: -15053459, length: 4244
});
const anchorNative = e.wide_year5000(foundation);
assertYear(anchorNative, anchorExpected, 'Native year-5000 anchor');
let boundaryWitnessSets = 0;

function checkBoundaryWitnesses(pointer, record, label, direction) {
  const open = BigInt(record.open_day);
  const close = BigInt(record.close_day);
  const witnesses = [
    ['open-1', open - 1n, 0],
    ['open', open, 0],
    ['open+1', open + 1n, 1],
    ['close-1', close - 1n, 1],
    ['close', close, 1],
    ['close+1', close + 1n, 0],
  ];
  const results = witnesses.map(([name, day, expectedValue]) => {
    const actual = e.qa_year_contains(pointer, wide(day));
    assert.equal(actual, expectedValue,
      direction + ' ' + label + ' interval witness ' + name);
    return { witness: name, day: String(day), contains: Boolean(actual) };
  });
  boundaryWitnessSets += 1;
  emit('YEAR_INTERVAL_BOUNDARY_WITNESSES_PASS', {
    direction, label, year: record.year, results,
    normative_interval: '(open, close]'
  });
}

checkBoundaryWitnesses(anchorNative, anchorExpected, 'anchor-5000', 'native-anchor');
emit('ANCHOR_5000_NATIVE_DIFFERENTIAL_PASS', {
  record: anchorExpected,
  native_export: 'wide_year5000',
  all_five_fields: true
});

// Year 1 is independently seeded; previous seal 12 then derives years 0 and -1.
const year1 = makeYear(years['1']);
checkBoundaryWitnesses(year1, years['1'], 'year-1-source', 'independent-seed');
const backward = yearBounds.backward_seal12;
assert.deepEqual(Object.keys(backward).sort(), ['0', '1']);
const previousResults = {};
let previousSource = year1;
for (const sourceYear of ['1', '0']) {
  const probe = backward[sourceYear];
  const target = probe.record;
  assert.equal(probe.seal, 12, 'previous direction must use seal 12');
  assert(probe.rank_1based >= 1 && probe.rank_1based <= probe.candidate_count);
  const actual = e.wide_previous_year(foundation, previousSource);
  assertYear(actual, target, 'previous seal 12 from ' + sourceYear);
  assertYear(actual, years[String(target.year)], 'sequential previous-chain year ' + target.year);
  assertYear(previousSource, years[sourceYear], 'previous source unchanged ' + sourceYear);
  assert.equal(e.qa_wide_equal(e.qa_year_close_idx_ptr(actual),
    e.qa_year_open_idx_ptr(previousSource)), 1,
    'previous target close index must equal source open index');
  assert.equal(e.qa_wide_equal(e.qa_year_close_day_ptr(actual),
    e.qa_year_open_day_ptr(previousSource)), 1,
    'previous target close day must equal source open day');
  assert(target.length >= 252 && target.length <= 5778);
  assert(target.close_index - target.open_index >= 6);
  checkBoundaryWitnesses(actual, target,
    'previous-' + sourceYear + '-to-' + target.year, 'backward-seal12');
  previousResults[String(target.year)] = { pointer: actual, record: target };
  previousSource = actual;
}
const year0 = previousResults['0'].pointer;
const yearMinus1 = previousResults['-1'].pointer;

// Forward seal 11 is independently enumerated; it is not asserted to invert seal 12.
const forward = yearBounds.forward_seal11;
assert.deepEqual(Object.keys(forward).sort(), ['-1', '0', '1']);
const sourceRecords = { '1': year1, '0': year0, '-1': yearMinus1 };
const forwardResults = {};
for (const sourceYear of ['1', '0', '-1']) {
  const source = sourceRecords[sourceYear];
  const probe = forward[sourceYear];
  const target = probe.record;
  assert.equal(probe.seal, 11, 'next direction must use seal 11');
  assert(probe.rank_1based >= 1 && probe.rank_1based <= probe.candidate_count);
  assert.equal(target.year, years[sourceYear].year + 1);
  assert(target.length >= 252 && target.length <= 5778);
  assert(target.close_index - target.open_index >= 6);
  const actual = e.wide_next_year(foundation, source);
  assertYear(actual, target, 'forward seal 11 from ' + sourceYear);
  assertYear(source, years[sourceYear], 'forward source unchanged ' + sourceYear);
  assert.equal(e.qa_wide_equal(e.qa_year_open_idx_ptr(actual),
    e.qa_year_close_idx_ptr(source)), 1,
    'forward target open index must equal source close index');
  assert.equal(e.qa_wide_equal(e.qa_year_open_day_ptr(actual),
    e.qa_year_close_day_ptr(source)), 1,
    'forward target open day must equal source close day');
  checkBoundaryWitnesses(actual, target,
    'forward-' + sourceYear + '-to-' + target.year, 'forward-seal11');
  forwardResults[sourceYear] = { pointer: actual, record: target };
  emit('FORWARD_SEAL11_DIFFERENTIAL_PASS', {
    source_year: sourceYear, seal: 11,
    candidate_count: probe.candidate_count,
    rank_1based: probe.rank_1based,
    all_five_fields: true,
    record: target
  });
}

// Report same-target-year comparisons in each direction; diagnostic only, never inverse.
const sameRecord = (a, b) => {
  if (!a || !b) return null;
  return ['year', 'open_index', 'close_index', 'open_day', 'close_day', 'length']
    .every(key => BigInt(a[key]) === BigInt(b[key]));
};
const forwardOverlap = Object.entries(forward).map(([sourceYear, probe]) => {
  const targetYear = String(probe.record.year);
  const backwardChain = years[targetYear];
  return {
    source_year: sourceYear, target_year: targetYear,
    matches_backward_chain: backwardChain ? sameRecord(probe.record, backwardChain) : null
  };
});
const backwardOverlap = Object.entries(backward).map(([sourceYear, probe]) => {
  const targetYear = String(probe.record.year);
  const forwardSourceYear = String(Number(targetYear) - 1);
  const forwardProbe = forward[forwardSourceYear];
  return {
    source_year: sourceYear, target_year: targetYear,
    forward_source_year: forwardSourceYear,
    matches_forward_chain: forwardProbe ? sameRecord(probe.record, forwardProbe.record) : null
  };
});
emit('FORWARD_OVERLAP_DIAGNOSTIC', { seal: 11, comparisons: forwardOverlap });
emit('BACKWARD_OVERLAP_DIAGNOSTIC', { seal: 12, comparisons: backwardOverlap });

assert.equal(boundaryWitnessSets, 7, 'anchor + year-1 + two backward + three forward boundary sets');
emit('B05_NATIVE_BOUNDARY_DIFFERENTIAL_PASS', {
  anchor_year: 5000,
  signed_years: [1, 0, -1],
  backward_seal12_transitions: 2,
  forward_seal11_transitions: 3,
  boundary_witnesses_per_record: 6,
  boundary_witness_sets: boundaryWitnessSets,
  exact_fields: ['year', 'open_index', 'close_index', 'open_day', 'close_day'],
  open_excluded_close_included: true,
  inverse_required: false
});

// Verify every instrumented call, including in-place and out-of-place semantics.
const count = e.qa_log_count();
const base = e.qa_log_base();
assert.equal(base, LOG_BASE);
assert(count > 0 && count <= 131072, 'invalid QA event count ' + count);
const siteStats = Array.from({ length: 17 }, () => ({
  count: 0, in_place: 0, out_of_place: 0, source_immutable: 0, sample: null
}));
const eventLines = [];
let tmp1AliasEvents = 0;
for (let i = 0; i < count; i += 1) {
  const record = base + i * RECORD_BYTES;
  const d = view();
  const site = d.getUint32(record, true);
  const dst = d.getUint32(record + 4, true);
  const src = d.getUint32(record + 8, true);
  const delta = d.getUint32(record + 12, true);
  assert(site >= 1 && site <= 16, 'unknown call-site id ' + site);
  assert(dst % 64 === 0 && src % 64 === 0, 'unaligned cell pointer at site ' + site);
  assert(!(dst < TMP8_END && dst + 64 > TMP8), 'destination overlaps TMP8 at site ' + site);
  assert(!(src < TMP8_END && src + 64 > TMP8), 'source overlaps TMP8 at site ' + site);
  if (dst !== src) assert(Math.abs(dst - src) >= 64, 'partial cell overlap at site ' + site);

  const beforeSrc = decodeCell(record + 16);
  const beforeDstBytes = bytesAt(record + 80);
  const afterSrc = decodeCell(record + 144);
  const afterDst = decodeCell(record + 208);
  const inPlace = dst === src;
  const siteContract = audit.call_sites[site - 1];
  assert.equal(siteContract.site_id, site);
  assert.equal(inPlace, siteContract.in_place_expression,
    'runtime alias mode differs from static expression at site ' + site);
  const expectedResult = ((beforeSrc.value + BigInt(delta) - 1n) % M) + 1n;
  if (audit.residue_implementation) {
    assert(afterDst.bytes.subarray(24).equals(beforeDstBytes.subarray(24)), 'Option B wrote beyond first 24 bytes at site ' + site);
    const outputLen = afterDst.bytes.readUInt32LE(0);
    for (let k = outputLen; k < 5; k += 1) assert.equal(afterDst.bytes.readUInt32LE(4 + 4 * k), 0, 'inactive destination limb not zero');
  }
  assert.equal(afterDst.value, expectedResult,
    'independent BigInt residue oracle mismatch at site ' + site + ' event ' + i);

  let sourceImmutable = null;
  if (inPlace) {
    assert(afterSrc.bytes.equals(afterDst.bytes), 'in-place source/destination diverged at site ' + site);
  } else {
    sourceImmutable = beforeSrc.bytes.equals(afterSrc.bytes);
    assert(sourceImmutable, 'out-of-place source mutated at site ' + site + ' event ' + i);
  }
  if (site === 5) {
    assert.equal(src, TMP1, 'site 5 did not exercise the TMP1 alias');
    assert.notEqual(dst, src);
    tmp1AliasEvents += 1;
  }

  const stats = siteStats[site];
  stats.count += 1;
  if (inPlace) stats.in_place += 1;
  else {
    stats.out_of_place += 1;
    stats.source_immutable += 1;
  }
  if (!stats.sample) {
    stats.sample = {
      dst, src, delta,
      source_before: beforeSrc.value.toString(),
      destination_before_sha256: createHash('sha256').update(beforeDstBytes).digest('hex'),
      destination_after: afterDst.value.toString(),
      source_byte_identical: sourceImmutable
    };
  }
  eventLines.push(JSON.stringify({
    event: i, site_id: site, line: siteContract.line, caller: siteContract.caller,
    dst, src, delta, in_place: inPlace,
    source_before: beforeSrc.value.toString(),
    expected_destination: expectedResult.toString(),
    destination_after: afterDst.value.toString(),
    source_before_sha256: createHash('sha256').update(beforeSrc.bytes).digest('hex'),
    source_after_sha256: createHash('sha256').update(afterSrc.bytes).digest('hex'),
    source_byte_identical: sourceImmutable
  }));
}
for (let site = 1; site <= 16; site += 1) {
  assert(siteStats[site].count > 0, 'call site not executed: ' + site);
  const expectedInPlace = audit.call_sites[site - 1].in_place_expression;
  assert.equal(siteStats[site].in_place > 0, expectedInPlace,
    'expected in-place coverage mismatch at site ' + site);
}
assert(tmp1AliasEvents > 0, 'the sole TMP1 alias call site was not dynamically exercised');
fs.writeFileSync(eventsPath, eventLines.join('\n') + '\n', 'utf8');
const summary = siteStats.slice(1).map((s, i) => ({
  site_id: i + 1, line: audit.call_sites[i].line, caller: audit.call_sites[i].caller,
  count: s.count, in_place: s.in_place, out_of_place: s.out_of_place,
  source_immutable_events: s.source_immutable, sample: s.sample
}));
for (const item of summary) emit('CALLSITE_ALIAS_IMMUTABILITY_PASS', item);
emit('B03_CALLSITE_ALIAS_QA_PASS', {
  source_git_blob: audit.source_git_blob,
  call_sites: 16, call_events: count, tmp1_alias_site: 5,
  tmp1_alias_events: tmp1AliasEvents, scratch_cell: audit.residue_implementation ? null : 'TMP8@4672',
  residue_implementation: audit.residue_implementation ?? 'TMP8_BASELINE',
  independent_bigint_residue_oracle: true,
  all_out_of_place_sources_byte_identical: true,
  all_in_place_results_exact: true,
  five_year_record_fields: true,
  original_normative_wat_modified: false,
  production_source_modified: false,
  stage02_accepted: false
});
