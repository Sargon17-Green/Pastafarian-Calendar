// Stage12 DISCOVERY06 PRIOR_HISTORY_HIDDEN, preflight only, 2026-11-29.
// Independent model from canonical README 56bc4173aae4975ded019ef5ab5a36249f1424df §§B-G, AC.
// Base fdac7a5abd41b5c3c3c55acdb50fe157c4245927; Stage11 stays accepted.
// Input: ordered signed arbitrary-precision days. Output: exact prior values at i-1,i-3,i-7;
// for p<=0 use hidden h[1-p], for p>=1 use completed visible drop p.
// 11 hidden reads per pair (1+3+7), 127 visible reads over 46 rows.
// All 46 visible calculations are supporting model evidence, not later-stage acceptance.
// Bounded lineage: src/PastafariCalendar.pas at 52d36b0079b3b48c1bd297abae1c7ad04347d8c0,
// 18f9650c27593ccd99b4a2b9b22ca9df8477b918, a4e47ee359031412f6dd93676c82524d4c207efa,
// 8753406f4999464421fe60e0ea927f97143c6dbd: no production prior consumer.
// test/NormativeOracle.pas blob cccddafdf05bc2eb409b060e6f873331b9e24d49 unchanged at all four;
// TimelinePrior uses Slot=I-Back, positive -> Visible[Slot], otherwise Hidden[1-Slot], statically normative.
// Stage10 historical seeded order defect is a separate accepted gate, not a new Stage12 defect.
// No genuine expected RED identified within this bounded audit; no injected fault, no Native or CI claim.
// Result of JS execution: {"pairs":144,"priorChecks":19872,"hiddenReads":1584,"visibleReads":18288,"doughChecks":6624,"grindChecks":72864,"visibleChecks":6624,"anchorChecks":9,"failures":0}.
// Gate EXPECTED_RED_AND_LIVE_LEGACY_PATH remains OPEN. No Stage13, merge, main or release.
function preflight() {
  "use strict";
  const F=-15055671n,M=(1n<<127n)-1n;
  const save=x=>((x-1n)%M+M)%M+1n;
  const tag=d=>d>=F?2n*(d-F)+1n:2n*(F-d);
  const coeff=[[3n,5n,7n,11n],[5n,7n,11n,13n],[7n,11n,13n,17n],[11n,13n,17n,19n],[13n,17n,19n,23n],[17n,19n,23n,29n],[19n,23n,29n,31n],[23n,29n,31n,37n],[29n,31n,37n,41n],[31n,37n,41n,43n],[37n,41n,43n,47n]];
  const stones=[[17n,29n,43n,71n,101n]];
  for(let i=2;i<=46;i++){const s=stones[i-2];stones.push([save(s[0]**2n+3n*s[1]+BigInt(i)),save(s[1]**2n+5n*s[2]+s[0]),save(s[2]**2n+7n*s[3]+s[1]),save(s[3]**2n+11n*s[4]+s[2]),save(s[4]**2n+13n*s[0]+s[3])]);}
  const days=[F-1n,F,F+1n,F-500n,F+500n,-278522n,0n,1n,F-M,F+M,F-(1n<<255n),F+(1n<<255n)];
  const counts={pairs:0,priorChecks:0,hiddenReads:0,visibleReads:0,doughChecks:0,grindChecks:0,visibleChecks:0,anchorChecks:0,failures:0};
  const eq=(a,b,msg)=>{if(a!==b){counts.failures++;throw Error(msg)}};
  for(const c of days)for(const t of days){
    counts.pairs++;const a=tag(c),b=tag(t),d=(c>t?c-t:t-c)+1n,s=a+b,q=t<c?1n:t===c?2n:3n;
    const weights=[[3n,4n,6n,8n],[5n,7n,10n,12n],[7n,10n,14n,16n],[9n,13n,18n,20n],[11n,16n,22n,24n],[13n,19n,26n,28n],[15n,22n,30n,32n]];
    const h=weights.map((w,j)=>{let x=save(a+w[0]*b+w[1]*d+w[2]*s+w[3]*q+stones[j].reduce((u,v)=>u+v,0n));for(let r=0;r<7;r++)x=save(x*x+3n*x+stones[j][r%5]+BigInt(r+1));return x});
    // Normative signed coordinate vs independent seven-element sliding queue.
    const timeline=new Map(h.map((v,j)=>[-j,v]));
    const queue=h.slice().reverse();
    for(let i=1;i<=46;i++){
      const p=[1,3,7].map(back=>timeline.get(i-back));
      const alt=[queue[6],queue[4],queue[0]];
      for(let j=0;j<3;j++){eq(p[j],alt[j],"prior "+i+"/"+j);counts.priorChecks++; if(i-[1,3,7][j]<=0)counts.hiddenReads++;else counts.visibleReads++;}
      const stone=stones[i-1], terms=[a,b,d,s,q];let x=save(stone.reduce((sum,v,j)=>sum+v*terms[j],0n)+p[0]+3n*p[1]+5n*p[2]+BigInt(i));
      let y=save(BigInt(i)+alt[0]+3n*alt[1]+5n*alt[2]+stone[0]*a+stone[1]*b+stone[2]*d+stone[3]*s+stone[4]*q);
      eq(x,y,"dough "+i);counts.doughChecks++;
      for(let r=0;r<11;r++){const [aa,bb,cc,dd]=coeff[r];x=save(x*x+aa*x+bb*p[0]+cc*p[1]+dd*p[2]+stone[r%5]);y=save((y+aa)*y+alt[0]*bb+alt[1]*cc+alt[2]*dd+stone[r%5]);eq(x,y,"grind "+i+"/"+r);counts.grindChecks++;}
      timeline.set(i,x);queue.shift();queue.push(y);eq(x,y,"drop "+i);counts.visibleChecks++;
    }
    if(c===F&&t===F){const anchors=[119390830530032782664128530203002080344n,11877236279154673426874867061566696749n,24217814924229232987463457533828175476n,166629231917547214614573522551290204247n,81202913407267092008896220686064041568n,73551520026920072430116213847585486272n,6164285870955721082771365327359496898n];anchors.forEach((v,j)=>{eq(h[j],v,"canonical hidden");counts.anchorChecks++});eq(timeline.get(1),56644603826892212324764499696091907135n,"canonical visible1");eq(timeline.get(46),141872771689426650819909896585756512282n,"canonical visible46");counts.anchorChecks+=2;}
  }
  return counts;
}
console.log(JSON.stringify(preflight()));
