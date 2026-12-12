import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
const selepas = args.at(-1) === 'selepas';
if (selepas) args.pop();
const [mod, akar, fail, pilihan] = args;
assert((mod === 'saksi' && args.length === 2) ||
       (mod === 'semak' && args.length === 4 && ['4999', '5000', '5001'].includes(pilihan)),
       'ARGUMEN_TIDAK_SAH');
const sumber = 'cc2cf0b422757a5e7c33218ce30cffa8f99c6786';
const laluan = resolve(akar, 'verification/reference-oracle/reference.mjs');
assert.equal(createHash('sha256').update(readFileSync(laluan)).digest('hex'),
  '21c103d3540eb5481445a190cef98f2628de7eb90b7240879fede0d519cf4a95', 'SUMBER_SCROLL');
const { ReferenceCalendar, ReferenceGateTable, CUTLET_NAMES, MONTH_NAMES, materializeReferenceTuple } =
  await import(pathToFileURL(laluan).href);

// Kedua-dua mod mendapatkan hari dan sauh terus daripada Scroll.
const gateTable = new ReferenceGateTable();
const c = gateTable.position(1) + (selepas ? 1n : 0n);
assert.equal(c, selepas ? -13333900n : -13333901n, 'HARI_PINTU_SATU');
const kalendar = new ReferenceCalendar(c, { gateTable });
const sauh = kalendar.anchorEvidence.year;
assert.equal(kalendar.anchorEvidence.containingGateIndex, selepas ? 1 : 0, 'SELANG_PINTU');
assert.equal(1 - sauh.openGateIndex, selepas ? 7 : 6, 'JARAK_POTONGAN');
assert(sauh.closeGateIndex > 1, 'PINTU_DALAMAN');
const nombor = nilai => {
  assert(Number.isSafeInteger(Number(nilai)), 'INTEGER_LUAR_JULAT');
  return Number(nilai);
};
const lima = y => ({
  number: nombor(y.number), openGateIndex: y.openGateIndex, closeGateIndex: y.closeGateIndex,
  openGateDay: nombor(y.openingGate), closeGateDay: nombor(y.closingGate)
});
function indeks(katalog, nama) {
  const i = katalog.indexOf(nama);
  assert(i >= 0, 'NAMA_TIADA');
  return i + 1;
}
const idPotongan = nama => indeks(CUTLET_NAMES, nama);
const idBulan = nama => indeks(MONTH_NAMES, nama);

// Bentuk lapan medan buildVerified. Indeks tenunan Scroll bermula pada sifar.
function strukturPhp(y, s) {
  let pintu = y.openGateIndex;
  const cutlets = s.cutletGaps.map((bilangan, i) => {
    const buka = pintu;
    pintu += bilangan;
    return {
      canonicalIndex: idPotongan(s.cutletNames[i]), openGateIndex: buka, closeGateIndex: pintu,
      firstDay: nombor(y.startJdn) + s.cutletStartOffsets[i],
      lastDay: nombor(y.startJdn) + s.cutletEndOffsets[i]
    };
  });
  assert.equal(pintu, y.closeGateIndex, 'LIPUTAN_PINTU');
  return {
    cutletCount: s.cutletCount, cutletPartition: s.cutletGaps,
    cutletNameIndices: s.cutletNames.map(idPotongan), cutlets,
    monthCount: s.monthCount, monthLengths: s.monthLengths,
    monthWeaving: s.monthWeave.map(i => i + 1), monthNameIndices: s.monthNames.map(idBulan)
  };
}

function semakTahun(y) {
  const tahun = lima(y);
  assert.equal(tahun.number, Number(pilihan), 'TAHUN_DIPILIH');
  const s = kalendar.structure(y);
  assert.equal(s.mandatoryCut, !selepas && tahun.number === 5000 ? 6 : null, 'POTONGAN_WAJIB');
  const struktur = strukturPhp(y, s);
  if (s.mandatoryCut !== null) {
    assert(struktur.cutlets.some(b => b.closeGateIndex === 1 && b.lastDay === nombor(c)),
      'HUJUNG_POTONGAN_WAJIB');
  }
  const tuple = Array.from({ length: nombor(y.length) }, (_, i) => {
    const t = materializeReferenceTuple(y, s, y.startJdn + BigInt(i));
    return [nombor(t.year), idPotongan(t.cutletName), t.dayInCutlet, idBulan(t.monthName), t.dayInMonth];
  });
  function semak(a) {
    assert.equal(a.project_id, 'PC-BRANCH-PHP-MALAY', 'PROJEK');
    assert.equal(a.stage56_accepted, false, 'STATUS_TAHAP');
    assert.equal(a.calculation_jdn, nombor(c), 'KONTEKS');
    assert.deepEqual(a.year, tahun, 'IDENTITI_TAHUN');
    assert.equal(a.candidate_sha256, '6049794adbc4785a0c5b5495ed04048f9d6262fe9c3c1f8e761d8ef9835971f8', 'CAP_CALON');
    assert.equal(a.rank_roundtrip, true, 'ULANG_ALIK');
    assert.equal(a.rank, String(s.weaveChoice.choice), 'PANGKAT_TENUNAN');
    assert.equal(a.count, String(s.weaveWays), 'BIL_TENUNAN');
    assert.deepEqual(a.structure, struktur, 'STRUKTUR_TAHUN');
    assert(Array.isArray(a.tuples) && a.tuples.length === tuple.length, 'BIL_TUPLE');
    for (const [i, t] of tuple.entries()) assert.deepEqual(a.tuples[i], t, 'TUPLE_HARI_' + (i + 1));
  }
  const data = JSON.parse(readFileSync(fail, 'utf8'));
  semak(data);
  const kawalan = [
    ['IDENTITI_TAHUN', a => a.year.openGateDay++],
    ['STRUKTUR_TAHUN', a => {
      const i = Math.floor(tuple.length / 2);
      a.structure.monthWeaving[i] = a.structure.monthWeaving[i] % s.monthCount + 1;
    }],
    ['TUPLE_HARI_' + tuple.length, a => a.tuples.at(-1)[4]++]
  ];
  for (const [sebab, rosak] of kawalan) {
    const salinan = structuredClone(data);
    rosak(salinan);
    assert.throws(() => semak(salinan), e => e.code === 'ERR_ASSERTION' && e.message.startsWith(sebab));
  }
  return {
    project_id: data.project_id, source_commit: sumber, calculation_jdn: nombor(c),
    status: 'STRUKTUR_TUPLE_QA_PASS', year: tahun.number, days: tuple.length,
    first_day: nombor(y.startJdn), last_day: nombor(y.endJdn), mandatory_cut: s.mandatoryCut,
    structure_fields_checked: Object.keys(struktur).length, cutlets: s.cutletCount, months: s.monthCount,
    tuples_checked: tuple.length, tuple_components_checked: 5 * tuple.length,
    negative_controls: kawalan.length, stage56_accepted: false
  };
}

if (mod === 'saksi') {
  const years = [kalendar.previousYear(sauh), sauh, kalendar.nextYear(sauh)].map(lima);
  const gate_positions = {};
  for (let i = years[0].openGateIndex; i <= years[2].closeGateIndex; i++) {
    gate_positions[i] = nombor(gateTable.position(i));
  }
  console.log(JSON.stringify({ calculation_jdn: nombor(c), source_commit: sumber, years, gate_positions }));
} else {
  const tahun = pilihan === '4999' ? kalendar.previousYear(sauh) :
    pilihan === '5001' ? kalendar.nextYear(sauh) : sauh;
  console.log(JSON.stringify(semakTahun(tahun)));
}
