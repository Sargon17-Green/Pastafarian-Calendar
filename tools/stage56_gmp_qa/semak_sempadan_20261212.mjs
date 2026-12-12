import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [fail, akar] = process.argv.slice(2);
const { ReferenceGateTable, referenceYear5000, discoverYearCandidates, selectYearCandidate } =
  await import(pathToFileURL(resolve(akar, 'verification/reference-oracle/reference.mjs')).href);
const jadual = new ReferenceGateTable();
const posisi = i => jadual.position(i);
const nombor = n => {
  assert(Number.isSafeInteger(Number(n)));
  return Number(n);
};

// Semua input untuk oracle datang daripada indeks tetap dan Scroll.
function jangkaan(j, ofset) {
  const c = posisi(j) + BigInt(ofset);
  const sauh = referenceYear5000(c, { gateTable: jadual });
  assert.equal(sauh.containingGateIndex, ofset === 1 ? j : j - 1);
  function jiran(mode, fixedGateIndex) {
    const discovery = discoverYearCandidates({ mode, fixedGateIndex, gateAt: posisi });
    const selection = selectYearCandidate({
      calculationJdn: c, discovery, selectionTargetJdn: posisi(fixedGateIndex)
    });
    return { discovery, selection };
  }
  const semua = [jiran('previous', sauh.year.openGateIndex), sauh, jiran('next', sauh.year.closeGateIndex)];
  return {
    gate_index: j, offset: ofset, calculation_jdn: nombor(c), interval: sauh.containingGateIndex,
    selection: semua.map(({ discovery, selection }, t) => {
      const y = selection.selectedCandidate;
      return {
        year: {
          number: 4999 + t, openGateIndex: y.openGateIndex, closeGateIndex: y.closeGateIndex,
          openGateDay: nombor(y.openingGate), closeGateDay: nombor(y.closingGate)
        },
        candidate_count: discovery.cardinality,
        rank: selection.selectedOneBased,
        candidates: discovery.afterFiltering.map(x => [x.openGateIndex, x.closeGateIndex])
      };
    })
  };
}
const rujukan = [-1, 1].flatMap(j => [-1, 0, 1].map(o => jangkaan(j, o)));
const sebenar = JSON.parse(readFileSync(fail, 'utf8'));
const indeks = Object.keys(sebenar.gate_positions).map(Number).sort((a, b) => a - b);
assert(indeks.length >= 3 && indeks.length <= 600 && indeks.includes(0));
const peta = {};
for (const [n, i] of indeks.entries()) {
  assert(Number.isSafeInteger(i) && Math.abs(i) < 600);
  if (n) assert.equal(i, indeks[n - 1] + 1);
  peta[i] = nombor(posisi(i));
  if (n) assert(peta[i] - peta[i - 1] >= 42 && peta[i] - peta[i - 1] <= 963);
}

function semak(data) {
  assert.equal(data.project_id, 'PC-BRANCH-PHP-MALAY');
  assert.equal(data.stage56_accepted, false);
  assert.deepEqual(data.gate_positions, peta, 'PETA_PINTU');
  assert.equal(data.contexts.length, rujukan.length, 'BIL_KONTEKS');
  for (const [n, r] of rujukan.entries()) {
    const a = data.contexts[n];
    for (const k of ['gate_index', 'offset', 'calculation_jdn']) assert.equal(a[k], r[k], 'KONTEKS');
    assert.equal(a.interval, r.interval, 'SELANG');
    assert(peta[a.interval] < a.calculation_jdn && a.calculation_jdn <= peta[a.interval + 1]);
    assert.equal(a.selection.length, 3);
    for (const [t, e] of r.selection.entries()) {
      const s = a.selection[t];
      assert.equal(s.candidate_count, e.candidate_count, 'BIL_CALON');
      assert.deepEqual(s.candidates, e.candidates, 'SUSUNAN_CALON');
      assert.equal(s.rank, e.rank, 'PANGKAT');
      assert.deepEqual(s.year, e.year, 'TAHUN');
      assert.deepEqual(s.candidates[s.rank - 1], [s.year.openGateIndex, s.year.closeGateIndex]);
      for (const [i, j] of s.candidates) {
        const d = peta[j] - peta[i];
        assert(j - i >= 6 && d >= 252 && d <= 5778);
      }
    }
    const y = a.selection.map(s => s.year);
    for (const t of [0, 1]) {
      assert.equal(y[t].closeGateIndex, y[t + 1].openGateIndex);
      assert.equal(y[t].closeGateDay, y[t + 1].openGateDay);
    }
    // Tuntut bukti bahawa carian di kedua-dua sisi sudah melepasi had.
    assert(y[1].openGateDay - peta[indeks[0]] > 5778);
    assert(peta[indeks.at(-1)] - y[1].closeGateDay > 5778);
  }
  for (const n of [0, 3]) {
    const j = data.contexts[n].gate_index;
    const [kiri, tepat, kanan] = data.contexts.slice(n, n + 3).map(a => a.selection[1].candidates);
    assert.deepEqual(kiri, tepat);
    assert(tepat.some(([, b]) => b === j) && kanan.some(([a]) => a === j));
    assert.deepEqual(tepat.filter(([, b]) => b !== j), kanan.filter(([a]) => a !== j));
  }
}
semak(sebenar);
const kawalan = [
  ['PETA_PINTU', d => d.gate_positions[indeks.at(-1)]++],
  ['BIL_KONTEKS', d => d.contexts.pop()],
  ['KONTEKS', d => d.contexts[3].calculation_jdn++],
  ['SELANG', d => d.contexts[1].interval++],
  ['BIL_CALON', d => d.contexts[4].selection[0].candidate_count++],
  ['SUSUNAN_CALON', d => {
    const s = d.contexts[2].selection[1];
    const [i, j] = [0, 1, 2].filter(k => k !== s.rank - 1);
    [s.candidates[i], s.candidates[j]] = [s.candidates[j], s.candidates[i]];
  }],
  ['PANGKAT', d => {
    const s = d.contexts[5].selection[1];
    assert(s.candidate_count > 1);
    s.rank = s.rank % s.candidate_count + 1;
  }],
  ['TAHUN', d => d.contexts[4].selection[2].year.openGateDay++]
];
for (const [sebab, rosak] of kawalan) {
  const salinan = structuredClone(sebenar);
  rosak(salinan);
  assert.throws(() => semak(salinan), e => e.code === 'ERR_ASSERTION' && e.message.startsWith(sebab));
}
const pilihan = rujukan.flatMap(r => r.selection);
console.log(JSON.stringify({
  project_id: sebenar.project_id, stage56_accepted: false, status: 'SEMPADAN_QA_PASS',
  gate_positions_checked: indeks.length, contexts_checked: rujukan.length,
  years_checked: pilihan.length, year_fields_checked: pilihan.length * 5, seams_checked: rujukan.length * 2,
  candidate_pairs_checked: pilihan.reduce((n, s) => n + s.candidate_count, 0),
  ranks_checked: pilihan.length, negative_controls: kawalan.length,
  contexts: rujukan.map(r => [r.calculation_jdn, r.interval, r.selection.map(s => [s.candidate_count, s.rank])])
}, null, 2));
