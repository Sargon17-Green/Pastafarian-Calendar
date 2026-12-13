'use strict';
// PC-BRANCH-LOGO-IDO. Rekonstruktar la rango per ordinigita enmeto.
// La nombro di sufixi por singla simbolo venas de aparta dinamika programado.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {countResidual}=require('./logo_weave_residual_rolling_count_v1.js');
const {valid}=require('./logo_weave_lexicographic_rank_v1.js');
const cases=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
assert.equal(cases.length,5);
let blocks=0,positions=0;
for(const {v,N,q,w} of cases){
  assert(valid(v,w));
  let a=v.slice(),opened=0,n=BigInt(N),rank=BigInt(q),before=0n;
  assert.equal(countResidual(v,0),n);
  for(const now of w){
    let sum=0n,base=0n,part=0n;
    for(let i=0;i<=opened&&i<a.length;i++){
      if(!a[i])continue;
      if(a[i]===1&&a.slice(0,i).some(x=>x>0))continue;
      const rest=a.slice();
      rest[i]--;
      const weight=countResidual(rest,Math.max(opened,i+1));
      assert(weight>0n);
      if(i<now)base+=weight;
      if(i===now)part=weight;
      sum+=weight;
      blocks++;
    }
    assert.equal(sum,n);
    assert(base<rank&&rank<=base+part);
    before+=base;
    rank-=base;
    n=part;
    a[now]--;
    opened=Math.max(opened,now+1);
    positions++;
  }
  assert.equal(n,1n);
  assert.equal(rank,1n);
  assert.equal(before+1n,BigInt(q));
  console.log(JSON.stringify({k:v.length,dii:w.length,ciferi:N.length}));
}
assert.equal(positions,1016);
console.log('DG_DIFERENCIALO_PASIS',cases.length,positions,blocks);
