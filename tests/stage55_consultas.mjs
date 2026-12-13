import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const [ruta,archivo,modo]=process.argv.slice(2);
const hash=b=>createHash('sha256').update(b).digest('hex');
const bytes=fs.readFileSync(ruta);
const datos=fs.readFileSync(archivo);
const {casos,pasos}=JSON.parse(datos);
const modulo=await WebAssembly.compile(bytes);
assert.deepEqual(WebAssembly.Module.imports(modulo),[]);
const instancia=()=>new WebAssembly.Instance(modulo).exports;
const accesos=e=>Object.keys(e).filter(k=>k.startsWith('wide_calendar_result_')||k==='calendar_structure_ptr');
function sinResultado(e){
  assert.equal(accesos(e).length,6);
  for(const k of accesos(e))assert.throws(()=>e[k](),WebAssembly.RuntimeError);
}
function verificar(e,r){
  assert.equal(e.calendar_status(),2);
  const v=new DataView(e.memory.buffer);
  const u=p=>v.getUint32(p,true);
  function entero(p){
    let x=0n;
    assert(u(p+4)<=u(p+8));
    for(let i=u(p+4);i;i--){
      const dig=u(p+8+4*i);
      assert(dig<2**30);
      x=(x<<30n)+BigInt(dig);
    }
    const signo=v.getInt32(p,true);
    assert([-1,0,1].includes(signo));
    assert.equal(x===0n,signo===0);
    return Number(BigInt(signo)*x);
  }
  const y=u(34012);
  const anio=Array.from({length:5},(_,i)=>entero(u(y+4*i)));
  const campos=[String(entero(e.wide_calendar_result_year())),e.wide_calendar_result_cutlet(),
    e.wide_calendar_result_day_in_cutlet(),e.wide_calendar_result_month(),e.wide_calendar_result_day_in_month()];
  assert.deepEqual(campos,r.campos);
  assert.deepEqual(anio,r.anio);
  const s=e.calendar_structure_ptr();
  for(const [campo,p,k] of [['particion',4,0],['chuletas',8,0],['longitudes',16,12],['meses',24,12],['tejido',20,32]]){
    const real=Array.from(new Uint32Array(v.buffer,u(s+p),u(s+k)));
    assert.deepEqual(real,r[campo],campo);
  }
  assert.equal(u(34016),0);
  assert.equal(u(34096)|u(34100),0);
  assert.equal(u(34024),1);
  assert.equal(u(34028),4095);
  assert.equal(u(34088),1+Math.abs(5000-anio[0]));
  assert.equal(u(34036),46*u(34032));
  assert.equal(u(34084),12*u(34032));
  assert.equal(u(34052),1);
  return {campos,anio,dias:u(s+32),tejido:hash(new Uint8Array(v.buffer,u(s+20),4*u(s+32))),
    registros:u(34088),salsas:u(34032),aciertos:u(34040),reservas:u(34044),memoria:v.byteLength};
}
const respuestas=[];
function ejecutar(e,r){
  assert.equal(e.calendar_status(),0);
  sinResultado(e);
  const t=performance.now();
  assert.equal(e.calendar_date(BigInt(r.c),BigInt(r.t)),1);
  const ms=performance.now()-t;
  const resultado=verificar(e,r);
  assert.throws(()=>e.calendar_date(0n,1n),WebAssembly.RuntimeError);
  assert.deepEqual(verificar(e,r),resultado);
  respuestas.push({c:r.c,t:r.t,ms,...resultado});
}
if(modo==='cercanas'){
  assert.equal(casos.length,6);
  for(const caso of casos)ejecutar(instancia(),caso);
}else if(modo==='alternadas'){
  const a=instancia(),b=instancia();
  assert.notEqual(a.memory.buffer,b.memory.buffer);
  sinResultado(b);
  ejecutar(b,casos[5]);
  const f=verificar(b,casos[5]);
  ejecutar(a,casos[4]);
  assert.deepEqual(verificar(b,casos[5]),f);
  assert.deepEqual(verificar(a,casos[4]).anio,casos[4].anio);
}else if(['1','0','-1'].includes(modo)){
  assert.equal(pasos.length,5002);
  const r=casos.find(x=>x.campos[0]===modo);
  assert.deepEqual(r.anio,pasos[5000-Number(modo)]);
  ejecutar(instancia(),r);
}else if(modo==='fiabilidad'){
  for(const [nivel,n,registro,contar,dano] of [
    [0,0,1,0,0],[0,0,0,0,0],[0,0,1,1,0],
    [0,1,1,0,0],[0,2,1,0,0],[1,1,1,0,0],[1,2,1,0,0],
    [0,4,1,0,0],[1,3,1,0,0],[0,0,1,0,1],[0,0,1,0,2]]){
    const e=instancia(), r=casos[0];
    for(const [k,v] of Object.entries({nivel,pendientes:n,registro,contar,dano}))e[k].value=v;
    const u=p=>new DataView(e.memory.buffer).getUint32(p,true);
    const limite=nivel?2:3;
    const prueba={nivel,n,registro,contar,dano};
    if(dano||n>limite){
      assert.throws(()=>e.calendar_date(BigInt(r.c),BigInt(r.t)),WebAssembly.RuntimeError);
      sinResultado(e);
      assert.equal(e.calendar_status(),1);
      assert.equal(e.residente.value,0);
      assert.equal(e.confirmaciones.value,0);
      assert.equal(u(34020),0);
      assert.throws(()=>e.calendar_date(0n,0n),WebAssembly.RuntimeError);
      respuestas.push({...prueba,error:true,accesosRechazados:6});
    }else{
      ejecutar(e,r);
      const ultima=respuestas.at(-1);
      Object.assign(ultima,prueba);
      assert.equal(e.confirmaciones.value,1);
      assert.equal(e.residente.value,e.calendar_structure_ptr());
      assert.equal(ultima.salsas,respuestas[0].salsas+100*contar);
      assert.equal(ultima.tejido,respuestas[0].tejido);
      assert.equal(u(34060)===0,registro===0);
      if(!n&&registro&&!contar){
        for(const i of [0,4,5]){
          const a=casos[i];
          assert(e.interna(BigInt(a.c),BigInt(a.t)));
          verificar(e,a);
          assert.equal(e.caliente.value,1);
          assert.equal(e.confirmaciones.value,i?i-2:1);
        }
        ultima.caliente=e.caliente.value;
        ultima.confirmaciones=e.confirmaciones.value;
      }
    }
    assert.equal(e.pendientes.value,0);
    assert.equal(u(34056),Math.min(n,limite));
    respuestas.at(-1).recuperaciones=u(34056);
  }
}else throw new Error('Seleccione las consultas de auditoría.');
console.log(JSON.stringify({sha256:hash(bytes),referencia:hash(datos),modo,respuestas}));
