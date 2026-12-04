#!/usr/bin/env node
"use strict";
// Stage16/DISCOVERY08 preflight; independent enumerative oracle, NOT Native.
// Source lock: c488f6b188f651eb628dc7f1e1510cb93f7ce66d.
// test/NormativeOracle.pas blob cccddafdf05bc2eb409b060e6f873331b9e24d49, lines 262-302.
// Frozen plan 0c2bad7393f4d66b77f884520f8ab6f5025feedd:docs/CALENDAR_55_STAGES.csv line 17.
// Production PastafariCalendar.pas blob 57319ab6de999f3c522121d6e67c1fe40cfe3429 has no bowl-order routine.
// Normative reference blob identical at 50db302e and dd3e5f2b. No historical defect demonstrated.
// No seeded variant, no Stage16 acceptance. Source model is not Pascal execution.
function* enumerate(prefix=[], remaining=[1,2,3,4,5,6]) {
  if (!remaining.length) { yield prefix; return; }
  for (const x of remaining) yield* enumerate([...prefix,x],remaining.filter(y=>y!==x));
}
const expected=[...enumerate()];
const rank=new Map(expected.map((p,i)=>[p.join(","),i+1]));
function factorial(n){let v=1;for(let i=2;i<=n;i++)v*=i;return v;}
function sourceModel(n){
  if(!Number.isInteger(n)||n<1||n>720)throw new RangeError("rank");
  const pool=[1,2,3,4,5,6], out=[];
  let r=n-1;
  while(pool.length){const block=factorial(pool.length-1),q=Math.floor(r/block);r%=block;out.push(pool.splice(q,1)[0]);}
  return out;
}
function dropModel(d){return Number(((d-1n)%720n+720n)%720n)+1;}
let ranks=0, drops=0, invalid=0;
function requireTrue(b,m){if(!b)throw new Error(m);}
requireTrue(expected.length===720&&rank.size===720,"enumeration uniqueness");
for(let n=1;n<=720;n++){
  const actual=sourceModel(n);
  requireTrue(actual.join(",")===expected[n-1].join(","),"rank "+n);
  requireTrue(rank.get(actual.join(","))===n,"inverse "+n);
  ranks++;
}
// Independent expected drop mapping: enumerate complete consecutive blocks anchored at 1.
const blocks=[-3n,-2n,-1n,0n,1n,2n,3n,10n**35n,-(10n**35n)];
for(const q of blocks)for(let n=1;n<=720;n++){
  const d=q*720n+BigInt(n);
  requireTrue(dropModel(d)===n,"drop "+d);
  requireTrue(sourceModel(dropModel(d)).join(",")===expected[n-1].join(","),"drop order "+d);
  drops++;
}
for(const n of [-1,0,721,722]){let rejected=false;try{sourceModel(n);}catch(e){rejected=e instanceof RangeError;}requireTrue(rejected,"invalid "+n);invalid++;}
const anchors=[1,2,120,121,719,720].map(n=>[n,expected[n-1].join("")]);
console.log(JSON.stringify({ranks,inverse:ranks,drops,invalid,anchors,unexpected:0,status:"MODEL_ONLY_NO_RED"}));
