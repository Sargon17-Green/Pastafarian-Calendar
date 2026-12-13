import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const [modulo,archivo]=process.argv.slice(2);
const m=await WebAssembly.instantiate(fs.readFileSync(modulo));
const e=m.instance.exports;
const tsv=fs.readFileSync('catalog/source_language_catalog.tsv','utf8').trim().split(/\r?\n/).slice(1).map(r=>r.split('\t'));
assert.equal(tsv.length,64);
const resultados=JSON.parse(fs.readFileSync(archivo)).respuestas;
const total=[];
const lector=new TextDecoder('utf-8',{fatal:true});
for(const [tipo,n,campo] of [['cutlet',17,1],['month',47,3]]){
  const f=e['catalog_'+tipo+'_ptr'];
  assert.equal(f(0),0);
  assert.equal(f(n+1),0);
  const filas=tsv.filter(x=>x[0]===tipo);
  assert.equal(filas.length,n);
  const ids=Array.from({length:n},(_,i)=>i+1);
  const nombre=i=>lector.decode(new Uint8Array(e.memory.buffer,f(i),e.catalog_strlen(f(i))));
  assert.equal(new Set(ids.map(f)).size,n);
  assert.equal(new Set(ids.map(nombre)).size,n);
  for(const i of ids){
    const linea=filas.filter(x=>+x[1]===i);
    assert.equal(linea.length,1);
    assert.equal(linea[0][2],tipo.toUpperCase()+'_'+String(i).padStart(2,'0'));
    assert.equal(linea[0][3],nombre(i));
  }
  const colacion=[...ids].sort((i,j)=>nombre(i).localeCompare(nombre(j),'es'));
  assert.notDeepEqual(colacion,ids);
  const antes=JSON.stringify(resultados);
  for(const orden of [ids,ids.slice().reverse(),colacion,ids.map(i=>(i*7)%n+1)]){
    const registro=new Map(orden.map(i=>[i,nombre(i)]));
    assert.deepEqual([...registro.keys()].sort((a,b)=>a-b),ids);
    for(const r of resultados){
      const i=r.campos[campo];
      assert.equal(registro.get(i),nombre(i));
      const vista=r.campos.slice();
      vista[campo]=registro.get(i);
      assert.notEqual(vista[campo],i);
      vista[campo]=i;
      assert.deepEqual(vista,r.campos);
    }
  }
  assert.equal(antes,JSON.stringify(resultados));
  total.push({tipo,n,ordenes:4,consultas:resultados.length,sha256:createHash('sha256').update(JSON.stringify(ids.map(nombre))).digest('hex')});
}
console.log(JSON.stringify(total));
