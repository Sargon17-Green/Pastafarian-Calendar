import assert from 'node:assert/strict';
import fs from 'node:fs';

const [wasmPath, expectedPath] = process.argv.slice(2);
assert(wasmPath && expectedPath, 'usage: node stage02_b03_alias_safe_qa.mjs <module.wasm> <expected.json>');
const expected = JSON.parse(fs.readFileSync(expectedPath, 'utf8'));
const { instance } = await WebAssembly.instantiate(fs.readFileSync(wasmPath));
const e = instance.exports;
const view = () => new DataView(e.memory.buffer);

function readResidue(pointer) {
  const d = view();
  const n = d.getUint32(pointer, true);
  assert(n <= 5, `unexpected residue limb count ${n}`);
  let value = 0n;
  for (let i = n - 1; i >= 0; i -= 1) value = (value << 30n) + BigInt(d.getUint32(pointer + 4 + 4 * i, true));
  return value.toString();
}
function readBowls() { return Array.from({ length: 6 }, (_, i) => readResidue(28672 + 64 * i)); }
function readOrder46() { const d = view(); return Array.from({ length: 6 }, (_, i) => d.getUint32(30784 + 4 * i, true)); }
function wide(x) { return e.wide_day_from_i64(BigInt(x)); }
function makeYear(r) {
  return e.qa_year_new(wide(r.year), wide(r.open_index), wide(r.close_index), wide(r.open_day), wide(r.close_day));
}
function assertYear(record, r, label) {
  const ok = e.qa_year_matches(record, wide(r.year), wide(r.open_index), wide(r.close_index), wide(r.open_day), wide(r.close_day));
  assert.equal(ok, 1, `five-field Native mismatch for year ${label}`);
}
function emit(kind, detail) { console.log(JSON.stringify({ kind, ...detail })); }

assert.equal(expected.scope, 'INDEPENDENT_FIXED_WORK_DAY_SAUCE_SELECTOR_AND_YEAR_BOUNDARIES');
assert.equal(expected.input_probes.length, 4);
assert.equal(expected.selector_probes.length, 8);

// Ordered work/asked input probes: asked-before, equal, asked-after, and swapped arguments.
for (const p of expected.input_probes) {
  e.qa_prepare_initial_bowls_fixture(BigInt(p.work_day), BigInt(p.asked_day));
  const actual = readBowls();
  assert.deepEqual(actual, p.initial_bowls, `initial bowl mismatch: ${p.label}`);
  emit('ORDERED_INPUT_PROBE_PASS', { label: p.label, work_day: p.work_day, asked_day: p.asked_day, bowls: actual });
}

// Full fixed-foundation sauce, evaluated by the independent Python oracle.
const c = BigInt(expected.work_day);
e.qa_prepare_initial_bowls_fixture(c, c);
const initial = readBowls();
assert.deepEqual(initial, expected.foundation_sauce.initial_bowls, 'six normative initial bowls mismatch');
e.qa_apply_drops();
e.qa_post_stir12();
const finalBowls = readBowls();
const order46 = readOrder46();
assert.deepEqual(finalBowls, expected.foundation_sauce.final_bowls, 'six final sauce bowls mismatch');
assert.deepEqual(order46, expected.foundation_sauce.order46, 'final visible-drop order46 mismatch');
emit('COMPLETE_FINAL_SAUCE_PASS', { initial_bowls: initial, final_bowls: finalBowls, order46 });

// Selector probes cover every bowl ID and several N boundaries.
for (const p of expected.selector_probes) {
  const [direction, rank] = e.qa_selector_probe(p.bowl_id, p.seal, p.n);
  const first = readResidue(e.qa_first_ptr());
  const next = e.qa_next46(p.bowl_id);
  assert.equal(next, p.next_bowl, `next46 mismatch for bowl ${p.bowl_id}`);
  assert.equal(first, p.first, `selector first residue mismatch for bowl ${p.bowl_id}`);
  assert.equal(direction, p.direction, `selector direction mismatch for bowl ${p.bowl_id}`);
  assert.equal(rank, p.rank, `selector rank mismatch for bowl ${p.bowl_id}, N=${p.n}`);
  emit('ORDERED_SELECTOR_PROBE_PASS', { bowl_id: p.bowl_id, seal: p.seal, n: p.n, next_bowl: next, first, direction, rank, rejection_steps: p.rejection_steps });
}

// Native year 1 -> 0 -> -1, comparing all five fields and adjacent boundaries.
const years = expected.year_boundaries.records;
const foundation = wide(expected.work_day);
const year1 = makeYear(years['1']);
const year0 = e.wide_previous_year(foundation, year1);
assertYear(year0, years['0'], '0');
const yearMinus1 = e.wide_previous_year(foundation, year0);
assertYear(yearMinus1, years['-1'], '-1');
assert.equal(e.qa_wide_equal(e.qa_year_close_idx_ptr(year0), e.qa_year_open_idx_ptr(year1)), 1, 'year 0 close index != year 1 open index');
assert.equal(e.qa_wide_equal(e.qa_year_close_idx_ptr(yearMinus1), e.qa_year_open_idx_ptr(year0)), 1, 'year -1 close index != year 0 open index');
assert.equal(e.qa_wide_equal(e.qa_year_close_day_ptr(year0), e.qa_year_open_day_ptr(year1)), 1, 'year 0 close day != year 1 open day');
assert.equal(e.qa_wide_equal(e.qa_year_close_day_ptr(yearMinus1), e.qa_year_open_day_ptr(year0)), 1, 'year -1 close day != year 0 open day');
for (const [record, label] of [[year0, '0'], [yearMinus1, '-1']]) {
  assert.equal(e.qa_year_contains(record, e.qa_year_open_day_ptr(record)), 0, `year ${label} opening day must be excluded`);
  assert.equal(e.qa_year_contains(record, e.qa_year_close_day_ptr(record)), 1, `year ${label} closing day must be included`);
}
emit('SIGNED_YEAR_ZERO_MINUS_ONE_DIFFERENTIAL_PASS', {
  year_1: years['1'], year_0: years['0'], year_minus1: years['-1'],
  previous_transitions: 2, all_five_fields: true,
  open_excluded_close_included: true, adjacent_open_close_indices_and_days: true,
});
// Directional contracts: compare next() against the independent seal-11 oracle,
 // never against a record selected via seal 12. Preserve mismatch as diagnostic.
const forward = expected.year_boundaries.forward_seal11;
assert.deepEqual(Object.keys(forward).sort(), ['-1','0','1']);
for (const [label, source] of [['1',year1],['0',year0],['-1',yearMinus1]]) {
  const probe = forward[label], target = probe.record;
  assert.equal(probe.seal,11);
  assert(probe.rank_1based >= 1 && probe.rank_1based <= probe.candidate_count);
  assert.equal(target.year, years[label].year + 1);
  assert(target.length >= 252 && target.length <= 5778 && target.close_index-target.open_index >= 6);
  const actual = e.wide_next_year(foundation,source);
  assertYear(actual,target,`${label} forward seal11`);
  assertYear(source,years[label],`${label} forward source unchanged`);
  assert.equal(e.qa_wide_equal(e.qa_year_open_idx_ptr(actual),e.qa_year_close_idx_ptr(source)),1);
  assert.equal(e.qa_wide_equal(e.qa_year_open_day_ptr(actual),e.qa_year_close_day_ptr(source)),1);
  assert.equal(e.qa_year_contains(actual,e.qa_year_open_day_ptr(actual)),0);
  assert.equal(e.qa_year_contains(actual,e.qa_year_close_day_ptr(actual)),1);
  const reverseChainTarget = years[String(target.year)];
  const matchesReverseChain = reverseChainTarget ? Boolean(e.qa_year_matches(actual,wide(reverseChainTarget.year),wide(reverseChainTarget.open_index),wide(reverseChainTarget.close_index),wide(reverseChainTarget.open_day),wide(reverseChainTarget.close_day))) : null;
  emit('FORWARD_SEAL11_DIFFERENTIAL_PASS',{source_year:label,seal:11,candidate_count:probe.candidate_count,rank_1based:probe.rank_1based,all_five_fields:true,record:target,matches_reverse_chain:matchesReverseChain});
}
emit('B03_ALIAS_SAFE_QA_PASS', {
  scope: 'TEMPORARY_QA_COPY_ONLY', original_locked_wat_modified: false,
  initial_bowls: 6, final_bowls: 6, order46: 6, selector_probes: 8,
  signed_years: [1, 0, -1], previous_transitions: 2, forward_transitions: 3, inverse_required: false, full_stage02_accepted: false,
});
