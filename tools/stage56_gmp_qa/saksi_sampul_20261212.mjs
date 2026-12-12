import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const { ReferenceCalendar, ReferenceGateTable } = await import(pathToFileURL(
  resolve(process.argv[2], 'verification/reference-oracle/reference.mjs')).href);
const gateTable = new ReferenceGateTable();
const hasil = [];
for (const j of [-1, 1]) {
  for (const delta of [-1n, 0n, 1n]) {
    const c = gateTable.position(j) + delta;
    const cal = new ReferenceCalendar(c, { gateTable });
    const a = cal.anchorEvidence.year;
    const years = {};
    for (const y of [cal.previousYear(a), a, cal.nextYear(a)]) {
      years[y.number] = {
        number: Number(y.number), openGateIndex: y.openGateIndex, closeGateIndex: y.closeGateIndex,
        openGateDay: Number(y.openingGate), closeGateDay: Number(y.closingGate)
      };
    }
    const gate_positions = {};
    for (let i = years[4999].openGateIndex; i <= years[5001].closeGateIndex; i++) {
      gate_positions[i] = Number(gateTable.position(i));
    }
    hasil.push({ calculation_jdn: Number(c), source_commit: 'cc2cf0b422757a5e7c33218ce30cffa8f99c6786', years, gate_positions });
  }
}
console.log(JSON.stringify(hasil));
