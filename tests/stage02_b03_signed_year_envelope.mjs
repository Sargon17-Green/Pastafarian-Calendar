// PC-BRANCH-WAT-SPANISH — QA-only, independent arithmetic bounds.
// Normative interval (open,close], year lengths 252..5778, calculation day in year 5000.
// Source provenance: artifacts/stage02-option-b-authoritative-traceability-20261128.md.
// The allocator lower bound is implementation-specific, not normative.
// No exact boundary or date is inferred from these inequalities.
function envelope(y,c=-15055671n) {
  if(typeof y!=="bigint" || y>4999n) throw Error("expected year <= 4999");
  const steps=5000n-y, lo=1n+(steps-1n)*252n, hi=(steps+1n)*5778n-1n;
  const earliest=c-hi, latest=c-lo;
  const dayId=d=>d<0n?-2n*d:2n*d+1n;
  return {year:String(y),steps:String(steps),minDistance:String(lo),maxDistance:String(hi),earliestOffset:String(earliest),latestOffset:String(latest),earliestDayId:String(dayId(earliest)),latestDayId:String(dayId(latest)),minHeapEnd:String(48000000n+3840n*steps),minPages:String((48000000n+3840n*steps+65535n)/65536n)};
}
function selftest(){
  const a=envelope(0n),b=envelope(-1n);
  const eq=(x,y)=>{if(x!==y)throw Error(`${x} != ${y}`)};
  eq(a.minDistance,"1259749");eq(a.maxDistance,"28895777");
  eq(b.minDistance,"1260001");eq(b.maxDistance,"28901555");
  eq(a.steps,"5000");eq(b.steps,"5001");
  eq(a.minHeapEnd,"67200000");eq(b.minHeapEnd,"67203840");
  eq(a.minPages,"1026");eq(b.minPages,"1026");
  for(const v of [a,b]){if(BigInt(v.minDistance)<=10000n)throw Error("old radius admits target");if(BigInt(v.minHeapEnd)<=67108864n)throw Error("initial memory sufficient");}
  for(let y=4999n;y>=-20n;y--){let e=envelope(y);if(BigInt(e.minDistance)>BigInt(e.maxDistance))throw Error("empty envelope");eq(BigInt(e.earliestDayId),-2n*BigInt(e.earliestOffset));eq(BigInt(e.latestDayId),-2n*BigInt(e.latestOffset));}
  return {scope:"ANALYTIC_ENVELOPE_ONLY",source:"6529f8a55e3ff12da239f40a448bdaa7fca780b5",cases:[a,b],checkedYears:5020,fullCalendarExecutions:0,native:false,differential:false};
}
console.log(JSON.stringify(selftest(),null,2));
