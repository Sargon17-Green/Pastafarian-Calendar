import fs from 'node:fs';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
const [ruta,modo,referencia]=process.argv.slice(2);
const bytes=fs.readFileSync(ruta);
const sha256=createHash("sha256").update(bytes).digest('hex');
const {instance:{exports:e}}=await WebAssembly.instantiate(bytes);
const M=(1n<<127n)-1n;
let v=new DataView(e.memory.buffer);
const u=p=>v.getUint32(p,true);
function natural(p){
  let x=0n;
  for(let n=u(p);n;n--){
    const w=u(p+4*n);
    assert(w<2**30);
    x=(x<<30n)+BigInt(w);
  }
  return x;
}
function escribir(p,x){
  let n=0;
  while(x){n++;v.setUint32(p+4*n,Number(x%1073741824n),true);x>>=30n;}
  v.setUint32(p,n,true);
}
function entero(p){
  let x=0n;
  for(let i=u(p+4);i>0;i--)x=(x<<30n)+BigInt(u(p+8+4*i));
  return BigInt(v.getInt32(p,true))*x;
}
if(modo==='division'){
  e.iniciar();
  const casos=new Set([0n,1n,M-1n,M,M+1n,2n*M-1n,2n*M,2n*M+1n,M*M,M*M+1n]);
  for(const k of [29n,30n,31n,60n,63n,64n,90n,120n,126n,127n,128n,150n,180n,210n,240n,253n,254n,255n,300n])
    for(const d of [-1n,0n,1n])casos.add((1n<<k)+d);
  let t=131n;
  for(let i=0;i<1024;i++){
    t=(t*0x3a29f352478d6e21n+0x761293n)%((1n<<254n)-123n);
    casos.add(t);
  }
  for(const n of casos){
    escribir(47000000,n);
    for(const f of [e.antes,e.ahora]){
      f(47000128,47000256,47000000,4096);
      assert.equal(natural(47000128),n/M);
      assert.equal(natural(47000256),n%M);
      assert.equal(natural(47000000),n);
    }
  }
  console.log(JSON.stringify({sha256,divisiones:casos.size,comprobaciones:casos.size*2}));
}else{
  const r=JSON.parse(fs.readFileSync(referencia));
  const inicio=performance.now();
  assert.equal(e.calendar_status(),0);
  assert.equal(e.calendar_date(BigInt(r.c),BigInt(r.t)),1);
  assert.equal(e.calendar_status(),2);
  v=new DataView(e.memory.buffer);
  const campos=[String(entero(e.wide_calendar_result_year())),e.wide_calendar_result_cutlet(),
    e.wide_calendar_result_day_in_cutlet(),e.wide_calendar_result_month(),e.wide_calendar_result_day_in_month()];
  assert.deepEqual(campos,r.campos);
  assert.equal(u(34088),r.registros.length);
  assert.equal(u(34036),u(34032)*46);
  assert.equal(u(34084),u(34032)*12);
  assert.equal(u(34016),0);
  assert.equal(u(34096)|u(34100),0);
  const s=e.calendar_structure_ptr();
  const tejido=Array.from(new Uint32Array(e.memory.buffer,u(s+20),u(s+32)));
  assert.deepEqual(tejido,r.tejido);
  const resultado={sha256,campos,c:r.c,t:r.t,dias:tejido.length,salsas:u(34032),gotas:u(34036),
    agitaciones:u(34084),registros:u(34088),aciertos:u(34040),milisegundos:performance.now()-inicio};
  if(modo==='traza'){
    const copia=r.registros.map((_,i)=>Array.from({length:5},(_,j)=>Number(entero(47000000+160*i+32*j))));
    assert.deepEqual(copia,r.registros);
    resultado.copia=copia;
  }else assert.equal(modo,'publica');
  console.log(JSON.stringify(resultado));
}
