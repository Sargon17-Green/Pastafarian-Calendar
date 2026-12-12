use BigInteger;
use ExactMath only FOUNDATION_DAY;
use Patch18YearWalk;
use Discovery26ClosedOpening;

proc main() {
  var route: AnchoredRoute;
  var years: [4998..5002] HistoricalYear;
  years[5000] = route.beginRoute(FOUNDATION_DAY);
  for i in 1..2 {
    years[5000-i] = route.step(years[5001-i], -1);
    years[5000+i] = route.step(years[4999+i], 1);
  }
  var id = 0, wrong = 0;
  for s in 4999..5002 do for b in 4999..5002 do for delta in -1..1 {
    id += 1;
    const t = years[b].openGateDay + delta;
    const r = legacyClosedWalk(route, years[s], t);
    const y = r.year;
    var matches = 0;
    for z in years {
      if z.openGateDay < t && t <= z.closeGateDay {
        matches += 1;
        if y.number != z.number then wrong += 1;
        writeln("WALK|",id,"|",s,"|",t,"|",y.number,"|",y.openGateIndex,"|",
                y.closeGateIndex,"|",y.openGateDay,"|",y.closeGateDay,"|",
                r.nextCalls,"|",r.previousCalls,"|",z.number);
      }
    }
    if matches != 1 then halt("Неоднозначні контрольні дані.");
  }
  if id != 48 || wrong != 10 then halt("Гіпотеза про подвійне включення воріт не підтвердилася.");
  writeln("STAGE_52_DISCOVERY26_EXPECTED_RED");
}
