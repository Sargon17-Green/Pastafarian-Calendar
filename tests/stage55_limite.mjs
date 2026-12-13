import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const bytes=fs.readFileSync(process.argv[2]);
const sha256=createHash("sha256").update(bytes).digest("hex");
const e=(await WebAssembly.instantiate(bytes)).instance.exports;
const c=-15055671n;
const t=c-1600000n;
assert.equal(e.calendar_status(),0);
const inicio=performance.now();
let fallo;
try {
  e.calendar_date(c,t);
} catch(error) {
  assert(error instanceof WebAssembly.RuntimeError);
  fallo=error.stack;
}
const estado=e.calendar_status();
const contexto=Array.from(new Uint32Array(e.memory.buffer,34000,23));
const registro={sha256,c:Number(c),t:Number(t),estado,contexto,milisegundos:performance.now()-inicio};
if (fallo) {
  assert.equal(estado,1);
  for(const nombre of Object.keys(e).filter(k=>k.startsWith('wide_calendar_result_')||k==='calendar_structure_ptr'))
    assert.throws(()=>e[nombre](),WebAssembly.RuntimeError);
  registro.trampa=fallo;
  registro.accesos_rechazados=true;
  process.exitCode=2;
} else {
  assert.equal(estado,2);
  const v=new DataView(e.memory.buffer);
  const p=e.wide_calendar_result_year();
  let y=0n;
  for(let i=v.getUint32(p+4,true);i>0;i--)y=y*(1n<<30n)+BigInt(v.getUint32(p+8+4*i,true));
  registro.campos=[String(y*BigInt(v.getInt32(p,true))),e.wide_calendar_result_cutlet(),
     e.wide_calendar_result_day_in_cutlet(),e.wide_calendar_result_month(),e.wide_calendar_result_day_in_month()];
}
console.log(JSON.stringify(registro));
