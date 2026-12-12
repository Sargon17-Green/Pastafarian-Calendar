import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const [actualPath,witnessPath,root]=process.argv.slice(2);
const baca=p=>JSON.parse(readFileSync(p,'utf8'));
const actual=baca(actualPath), witness=baca(witnessPath);
const c=-13334246;
assert.equal(witness.calculation_jdn,c);
assert.equal(witness.project_id,'PC-BRANCH-PHP-MALAY');
assert.equal(witness.source_commit,'cc2cf0b422757a5e7c33218ce30cffa8f99c6786');
const {ReferenceGateTable,referenceYear5000}=await import(pathToFileURL(resolve(root,'verification/reference-oracle/reference.mjs')).href);
const oracle=new ReferenceGateTable();
const expected={};
const keys=Object.keys(actual.gate_positions).map(Number).sort((a,b)=>a-b);
assert(keys.length>=27 && keys.length<=600);
assert(keys[0]<=-12 && keys.at(-1)>=14);
for(let k=0;k<keys.length;k++){
  const i=keys[k];
  assert(Number.isSafeInteger(i));
  if(k) assert.equal(i,keys[k-1]+1);
  expected[i]=Number(oracle.position(i));
  assert(Number.isSafeInteger(expected[i]));
}
const lima=y=>Object.fromEntries(['number','openGateIndex','closeGateIndex','openGateDay','closeGateDay'].map(k=>[k,y[k]]));
const ref=referenceYear5000(BigInt(c),{gateTable:oracle}).year;
assert.deepEqual(lima(witness.years[1]),{number:Number(ref.number),openGateIndex:Number(ref.openGateIndex),closeGateIndex:Number(ref.closeGateIndex),openGateDay:Number(ref.openingGate),closeGateDay:Number(ref.closingGate)});
function semak(a){
  assert.equal(a.project_id,'PC-BRANCH-PHP-MALAY');
  assert.equal(a.calculation_jdn,c);
  assert.equal(a.stage56_accepted,false);
  assert.deepEqual(a.gate_positions,expected,'PETA_PINTU');
  assert.deepEqual(a.years,witness.years.map(lima),'IDENTITI_TAHUN');
  for(const [i,v] of Object.entries(witness.gate_positions)) assert.equal(a.gate_positions[i],v,'SAKSI_PIN');
  assert.equal(Object.keys(witness.gate_positions).length,27);
  assert.equal(a.years[0].closeGateDay,a.years[1].openGateDay);
  assert.equal(a.years[1].closeGateDay,a.years[2].openGateDay);
  assert.equal(a.years[0].closeGateIndex,a.years[1].openGateIndex);
  assert.equal(a.years[1].closeGateIndex,a.years[2].openGateIndex);
  for(const s of a.selection) assert(Number.isSafeInteger(s.rank)&&s.rank>=1&&s.rank<=s.candidate_count);
}
semak(actual);
let salah=structuredClone(actual); salah.gate_positions['0']++;
assert.throws(()=>semak(salah),/PETA_PINTU/);
salah=structuredClone(actual); salah.years[1].openGateDay++;
assert.throws(()=>semak(salah),/IDENTITI_TAHUN/);
console.log(JSON.stringify({project_id:actual.project_id,status:'PETA_SAUH_JIRAN_QA_PASS',calculation_jdn:c,gate_positions_checked:keys.length,pinned_gate_positions:27,years_checked:3,negative_controls:2,stage56_accepted:false},null,2));
