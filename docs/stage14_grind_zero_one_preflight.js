// PC-BRANCH-OBJECT-PASCAL-PORTUGUESE | Stage14 DISCOVERY07 | 2026-12-01
// Independent model from pinned normative README 56bc4173aae4975ded019ef5ab5a36249f1424df, sections A,C,D,E,F,G and Appendix A.
// Canonical plan docs/CALENDAR_55_STAGES.csv at 0c2bad7393f4d66b77f884520f8ab6f5025feedd, blob baff773f512a58e17e33654b62c0a3439886090d.
// Stage13 exact tested SHA 30404198b7edf58bbf70c7471d446cd03a381c76; prior acceptance preserved; no Pascal source changes.
// Contract: 144 ordered pairs, 46 visible drops, 11 steps; logical r=1..11 maps to zero-based table r-1.
// First/second row sensitivity is a model comparison, NOT observed legacy RED, NOT fault injection into production.
// Source audit at base: src/PastafariCalendar.pas blob 9bd3bd553e22497fe5874866e5fc306b2aa66e43 ends with PriorHistoryRead; hidden loop r=1..7 exists; no production visible-grind loop.
// test/NormativeOracle.pas blob cccddafdf05bc2eb409b060e6f873331b9e24d49 has visible loop G=1..11, table indexed 1..11; test-only, not a live legacy defect.
// No claim of historical defect; Stage14 acceptance requires live legacy path + actual Native expected RED; Stage15 not started.
// Run: node docs/stage14_grind_zero_one_preflight.js
// Executed result: {"pairs":144,"hiddenCount":1008,"doughCount":6624,"steps":72864,"finalCount":6624,"firstRowVsSecondRowDifferent":6624,"firstRowVsSecondRowEqual":0,"checks":145739,"anchors":{"hidden":["119390830530032782664128530203002080344","11877236279154673426874867061566696749","24217814924229232987463457533828175476","166629231917547214614573522551290204247","81202913407267092008896220686064041568","73551520026920072430116213847585486272","6164285870955721082771365327359496898"],"visible1":"56644603826892212324764499696091907135","visible46":"141872771689426650819909896585756512282"},"unexpected":0,"classification":"MODEL_ONLY_NOT_NATIVE_NOT_EXPECTED_RED"}
function preflight(){
 const M=(1n<<127n)-1n,F=-15055671n;
 const save=x=>((x-1n)%M+M)%M+1n;
 const tag=d=>d<F?2n*(F-d):2n*(d-F)+1n;
 const rows=[[3,5,7,11,0],[5,7,11,13,1],[7,11,13,17,2],[11,13,17,19,3],[13,17,19,23,4],[17,19,23,29,0],[19,23,29,31,1],[23,29,31,37,2],[29,31,37,41,3],[31,37,41,43,4],[37,41,43,47,0]];
 const stones=[[17n,29n,43n,71n,101n]];
 for(let i=2;i<=46;i++){let [a,b,c,d,e]=stones.at(-1);stones.push([save(a*a+3n*b+BigInt(i)),save(b*b+5n*c+a),save(c*c+7n*d+b),save(d*d+11n*e+c),save(e*e+13n*a+d)])}
 const step=(x,p,q,s,st,row)=>{const [a,b,c,d,k]=row;return save(x*x+BigInt(a)*x+BigInt(b)*p+BigInt(c)*q+BigInt(d)*s+st[k])};
 const one=[null,...rows];let hiddenCount=0,doughCount=0,steps=0,finalCount=0,firstDiff=0,shiftMatches=0,checks=0;
 function check(condition,msg){checks++;if(!condition)throw Error(msg)}
 const offsets=[-10000000000000000000000000000000000000000n,-6000n,-500n,-7n,-3n,-1n,0n,1n,3n,7n,500n,10000000000000000000000000000000000000000n];
 let anchors;
 for(const a of offsets)for(const b of offsets){
  const c=F+a,t=F+b,n=tag(c),v=tag(t),distance=(t>=c?t-c:c-t)+1n,sum=n+v,dir=t<c?1n:t===c?2n:3n;
  const history=new Map(), hidden=[];
  for(let k=1;k<=7;k++){
   let x=save(n+BigInt(2*k+1)*v+BigInt(3*k+1)*distance+BigInt(4*k+2)*sum+BigInt(4*k+4)*dir+stones[k-1].reduce((u,w)=>u+w,0n));
   for(let r=1;r<=7;r++)x=save(x*x+3n*x+stones[k-1][(r-1)%5]+BigInt(r));
   hidden.push(x);history.set(1-k,x);hiddenCount++;
  }
  for(let i=1;i<=46;i++){
   const st=stones[i-1],p=history.get(i-1),q=history.get(i-3),s=history.get(i-7);
   let x=save(st[0]*n+st[1]*v+st[2]*distance+st[3]*sum+st[4]*dir+p+3n*q+5n*s+BigInt(i));doughCount++;
   // Two legitimate index adapters: zero-based storage and one-based logical step.
   let y=x;
   // Sensitivity check only: compare first and second canonical row on identical input.
   if(step(x,p,q,s,st,rows[0])!==step(x,p,q,s,st,rows[1]))firstDiff++;else shiftMatches++;
   for(let r=1;r<=11;r++){
    x=step(x,p,q,s,st,rows[r-1]);y=step(y,p,q,s,st,one[r]);
    check(x===y,"index equivalence "+i+"/"+r);check(x>=1n&&x<=M,"SAVE range");steps++;
   }
   history.set(i,x);finalCount++;
  }
  if(a===0n&&b===0n){
   const h=["119390830530032782664128530203002080344","11877236279154673426874867061566696749","24217814924229232987463457533828175476","166629231917547214614573522551290204247","81202913407267092008896220686064041568","73551520026920072430116213847585486272","6164285870955721082771365327359496898"];
   h.forEach((z,j)=>check(hidden[j]===BigInt(z),"hidden anchor "+j));
   check(history.get(1)===56644603826892212324764499696091907135n,"visible 1");
   check(history.get(46)===141872771689426650819909896585756512282n,"visible 46");
   anchors={hidden:h,visible1:String(history.get(1)),visible46:String(history.get(46))};
  }
 }
 check(steps===144*46*11,"count");check(firstDiff+shiftMatches===144*46,"sensitivity count");
 return {pairs:144,hiddenCount,doughCount,steps,finalCount,firstRowVsSecondRowDifferent:firstDiff,firstRowVsSecondRowEqual:shiftMatches,checks,anchors,unexpected:0,classification:"MODEL_ONLY_NOT_NATIVE_NOT_EXPECTED_RED"};
}
console.log(JSON.stringify(preflight(),null,2));
