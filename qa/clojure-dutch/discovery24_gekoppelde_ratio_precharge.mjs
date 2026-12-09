import {compactPhase} from './discovery24_compact_phase_bounded.mjs';
// QA-only exact phase, independent of production admission. See compact phase for handoff.
function exactPhase(p,rankText,h,cut=Math.min(20,p.length),C=2048,limits={},ratioWLimit=85722){
 // QA component; S/T cover represented bigint primitives, DP represented mutations;
 // L is gereserveerde logische voorraad, geen RSS; de CLI boekt parser/uitvoer vooraf.
 const m=p.length,s=[0];for(const k of p)s.push(s.at(-1)+k);
 const n=s[m],W=85722,U=6*n+1,P=4096;
 const require=(v,msg)=>{if(!v)throw Error(msg)};
 require(Number.isSafeInteger(ratioWLimit)&&ratioWLimit>=1&&ratioWLimit<=W,"ratio W");
 require(m>=1&&m<=33&&n<=3569&&p.every(k=>Number.isSafeInteger(k)&&k>=2&&k<=123),"profile");
 require(Number.isInteger(cut)&&cut>=1&&cut<=m&&Number.isInteger(C)&&C>=1&&C<=2048,"parameters");
 require(h.scope==="COMPACT_COMPONENT_ONLY"&&h.numeric_witness===null&&h.metrics.rowsAfter===0&&h.metrics.cacheAfter===0&&h.prefix.length<=Math.min(n,520)&&h.prefix.length>0,"handoff");
 require(/^[1-9][0-9]{0,5999}$/.test(rankText),"rank");
 const cap={S:BigInt(limits.S??550000000000n),T:BigInt(limits.T??65000000000000000000000n),DP:BigInt(limits.DP??5000000),L:BigInt(limits.L??1000000000)};
 let S=0n,T=0n,DP=0n,L=0n,peakL=0n,maxW=0,maxCoef=0,maxCache=0,hits=0,misses=0,evictions=0,reverseCells=0;
 const width=x=>Math.max(1,(x<0n?-x:x).toString(2).length);
 function refusal(metric,spent,next){throw Object.assign(Error("refusal"),{metric,spent:String(spent),next:String(next),numeric_witness:null,logicalL:{live:String(L),peak:String(peakL),cap:String(cap.L)}})}
 function charge(ds,dt,dd=0n){for(const [k,v,d] of [["S",S,ds],["T",T,dt],["DP",DP,dd]])if(v+d>cap[k])refusal(k,v,d);S+=ds;T+=dt;DP+=dd}
 function reserve(delta){if(L+delta>cap.L)refusal("L",L,delta);L+=delta;if(L>peakL)peakL=L;require(L>=0n,"inventory")}
 function op(k,x,y){const u=width(x),v=width(y),z=k==="mul"?u+v:k==="add"||k==="sub"?Math.max(u,v)+1:u;maxW=Math.max(maxW,u,v,z);require(maxW<=W,"W");charge(1n,BigInt(k==="mul"||k==="div"||k==="mod"?u*v:Math.max(u,v)+1));return k==="mul"?x*y:k==="div"?x/y:k==="mod"?x%y:k==="add"?x+y:k==="sub"?x-y:x<y?-1:x>y?1:0}
 const add=(a,b)=>op("add",a,b),sub=(a,b)=>op("sub",a,b),mul=(a,b)=>op("mul",a,b),div=(a,b)=>op("div",a,b),mod=(a,b)=>op("mod",a,b),cmp=(a,b)=>op("cmp",a,b);
 const shared=BigInt(4*65536*8+8*6000*4+64*(4*m+h.prefix.length+256)+128*W+3*(4*P+64*(m+16)));
 reserve(shared);
 const cache=new Map(),cacheSlot=BigInt(12*122+64*3);
 function choose(a,k){require(Number.isInteger(a)&&Number.isInteger(k)&&k>=0&&k<=a&&a<=n+123,"choose");k=Math.min(k,a-k);require(k<=122,"choose width");const key=a+","+k;if(cache.has(key)){hits++;let v=cache.get(key);charge(0n,0n,2n);cache.delete(key);cache.set(key,v);return v}misses++;let v=1n;for(let j=1;j<=k;j++)v=div(mul(v,BigInt(a-j+1)),BigInt(j));require(width(v)<=12*122,"cache payload");if(cache.size===C){charge(0n,0n,1n);cache.delete(cache.keys().next().value);reserve(-cacheSlot);evictions++}reserve(cacheSlot);charge(0n,0n,1n);cache.set(key,v);maxCache=Math.max(maxCache,cache.size);return v}
 const rows=new Map();let child=null,reverseReserve=0n;
 // Bound each row via monotonicity and the hockey-stick upper bound.
 // For k-1 rather than k-2 the bound binomial is computed without caching.
 function boundChoose(a,k){let v=1n;for(let j=1;j<=k;j++)v=div(mul(v,BigInt(a-j+1)),BigInt(j));return v}
 for(let i=m-1;i>=cut;i--){let k=p[i],z=1n,t=s[i];for(let j=i;j<m;j++){z=mul(z,boundChoose(t+p[j]-1,p[j]-1));t+=p[j]-1}let bound=width(z),slot=BigInt(bound+64),size=s[i]+1;reserve(slot*BigInt(size));reverseReserve+=slot*BigInt(size);let row=[],w=1n,acc=0n;for(let t=0;t<size;t++){if(t)w=div(mul(w,BigInt(t+k-2)),BigInt(t));acc=add(acc,mul(w,child?child[t+k-1]:1n));require(width(acc)<=bound,"reverse bound");charge(0n,0n,1n);row.push(acc);reverseCells++}charge(0n,0n,1n);rows.set(i,row);child=row}
 // A stored coefficient must be nonnegative and fit the declared U-bit slot.
 // The dynamic check is necessary; it does not by itself prove extension injectivity.
 // Ratio's delen de S/T/L-voorraad van de exacte fase; W blijft de vaste grens.
// De vaste gedeelde voorraad dekt B en de ontvangende coëfficiënt.
let ratioCalls=0,ratioPeak=0n,ratioW=0;
function ratioIntern(B,a,idx,nn){
 let tijdelijk=0n;
 function nieuw(w,dt,werk){
  const delta=BigInt(w+64);
  if(w>ratioWLimit)refusal("W",0n,BigInt(w));
  if(S+1n>cap.S)refusal("S",S,1n);
  if(T+dt>cap.T)refusal("T",T,dt);
  if(L+delta>cap.L)refusal("L",L,delta);
  charge(1n,dt);reserve(delta);tijdelijk+=delta;
  if(tijdelijk>ratioPeak)ratioPeak=tijdelijk;
  ratioW=Math.max(ratioW,w);maxW=Math.max(maxW,w);
  return {v:werk(),w,delta};
 }
 function los(x){reserve(-x.delta);tijdelijk-=x.delta}
 const klein=x=>{require(Number.isSafeInteger(x)&&x>=1&&x<=3692,"ratiofactor");return nieuw(12,12n,()=>BigInt(x))};
 function product(x,y){return nieuw(x.w+y.w,BigInt(x.w)*BigInt(y.w),()=>x.v*y.v)}
 let num=klein(a[idx]),den=klein(nn-1);
 for(let i=idx+1;i<a.length-1;i++){
  let x=klein(a[i]),y=klein(a[i]-1);
  let p=product(num,x);los(num);los(x);num=p;
  let q=product(den,y);los(den);los(y);den=q;
 }
 let v=product({v:B,w:width(B)},num);los(num);
 let r=nieuw(den.w,BigInt(v.w)*BigInt(den.w),()=>v.v%den.v);
 charge(1n,BigInt(r.w));require(r.v===0n,"integrality");los(r);
 let q=nieuw(v.w,BigInt(v.w)*BigInt(den.w),()=>v.v/den.v);
 los(v);los(den);
 // Controle vóór vrijgave; de bestemming valt onder de vaste gedeelde voorraad.
 let result=coef(q.v);los(q);require(tijdelijk===0n,"ratio-vrijgave");ratioCalls++;
 return result;
}

 function coef(x){require(cmp(x,0n)>=0&&width(x)<=U,"coefficient inventory");maxCoef=Math.max(maxCoef,width(x));return x}
 const slot=BigInt(U+64),qslot=BigInt(U+64*5);
 function evaluate(qs){const inj=new Map();let total=0n,allocated=0n;
 function vector(i){let size=s[i]+1,delta=slot*BigInt(size);reserve(delta);allocated+=delta;charge(0n,0n,BigInt(size));return Array(size).fill(0n)}
 function release(v){let d=slot*BigInt(v.length);reserve(-d);allocated-=d}
 for(const [i,t,b] of qs){coef(b);if(!b)continue;if(i===m){total=add(total,b);continue}require(i>=1&&i<m&&t>=0&&t<=s[i],"query");if(i>=cut){total=add(total,mul(b,rows.get(i)[t]));continue}if(!inj.has(i))inj.set(i,vector(i));let v=inj.get(i);charge(0n,0n,1n);v[t]=coef(add(v[t],b))}
 if(inj.size){let start=Math.min(...inj.keys()),v=inj.get(start);inj.delete(start);for(let i=start;i<cut;i++){let k=p[i],top=s[i],j=i+1,next=inj.get(j)??vector(j);inj.delete(j);let running=0n,w=choose(top+k-2,k-2);for(let u=top;u>=0;u--){running=coef(add(running,v[u]));if(running){let idx=u+k-1;charge(0n,0n,1n);next[idx]=coef(add(next[idx],mul(running,w)))}if(u)w=div(mul(w,BigInt(u)),BigInt(u+k-2))}release(v);v=next}
 for(let t=0;t<v.length;t++)if(v[t])total=add(total,mul(v[t],cut===m?1n:rows.get(cut)[t]));release(v)}
 require(allocated===0n&&inj.size===0,"vector release");return total}
 let root=evaluate([[1,p[0]-1,1n]]),rank=0n;for(const ch of rankText)rank=add(mul(rank,10n),BigInt(ch));require(cmp(rank,1n)>=0&&cmp(rank,root)<=0,"rank range");
 function contains(a,x){require(Array.isArray(a)&&a.length===3&&Number.isInteger(a[2])&&a[2]>=0&&a[2]<=W,"interval");let [lo,hi,e]=a;require(width(lo)+e<=W&&width(hi)+e<=W,"interval width");charge(2n,BigInt(width(lo)+width(hi)+2*e+2));return cmp(lo<<BigInt(e),x)<=0&&cmp(x,hi<<BigInt(e))<=0}
 require(contains(h.root,root),"root interval");
 let rest=p.slice(),o=0,c=0,B=1n,weighted=[],checkpoints={};
 for(let pos=1;pos<=h.prefix.length;pos++){let j=h.prefix[pos-1]-1;require(Number.isInteger(j)&&j>=c&&j<=o&&j<m&&rest[j]>0,"prefix");if(c===o){require(j===o,"first unopened");B=1n;o++}else{let a=[],nn=0;for(let i=c;i<o;i++){nn+=rest[i];a.push(nn)}function cumulative(k){if(k<c)return 0n;if(k>=o-1)return B;return ratioIntern(B,a,k-c,nn)}
 let before=cumulative(j-1);if(before){reserve(qslot);charge(0n,0n,1n);weighted.push([o,nn-1,before])}if(j===o){B=coef(mul(B,choose(nn+p[j]-2,p[j]-2)));o++}else{B=coef(sub(cumulative(j),before));require(B>0n,"active block");if(rest[j]===1){require(j===c,"last order");c++}}}
 rest[j]--;let ck=h.checks[pos];if(ck){require(ck.o===o&&ck.c===c&&rest.every((x,i)=>x===ck.rest[i]),"checkpoint state");let q=c===m?[m,0,1n]:c===o?[c+1,rest[c]-1,1n]:[o,rest.slice(c,o).reduce((a,b)=>a+b,0),B];reserve(qslot);charge(0n,0n,1n);checkpoints[pos]=[weighted.length,q]}}
 require(checkpoints[h.prefix.length]!==undefined,"target checkpoint");
 let previous=0,skipped=0n,out={};
 for(const [pos,[stop,q]] of Object.entries(checkpoints)){skipped=add(skipped,evaluate(weighted.slice(previous,stop)));previous=stop;let r=sub(rank,skipped),suffix=evaluate([q]);require(cmp(r,1n)>=0&&cmp(r,suffix)<=0&&contains(h.checks[pos].rank_i,r)&&contains(h.checks[pos].suffix_i,suffix),"checkpoint exact interval");out[pos]={rank:r,suffix}}
 const queryCount=weighted.length;charge(0n,0n,BigInt(rows.size+cache.size));rows.clear();child=null;reserve(-reverseReserve);reserve(-BigInt(cache.size)*cacheSlot);cache.clear();reserve(-BigInt(queryCount+Object.keys(checkpoints).length)*qslot);require(L===shared,"phase release");
 return {root,checkpoints:out,numeric_witness:null,scope:"EXACT_COMPONENT_ONLY",metrics:{S:String(S),T:String(T),DP:String(DP),peakL:String(peakL),handoffL:String(L),maxW,maxCoef,maxCache,hits,misses,evictions,reverseCells,ratioCalls,ratioPeak:String(ratioPeak),ratioW,weightedQueries:queryCount,rowsAfter:rows.size,cacheAfter:cache.size}};
}


// QA-onderzoek: interne overdracht en cumulatieve deelmetrieken, geen productietoelating.
function gekoppeldeRatioAanroep(profiel,rang,doel,grenzen={},qaLevensduur=null){
  // Onderzoekscontract: één eigenaar van de overdracht; cumulatieve DEELmetrieken.
  // De vaste toeslag is alleen voor de koppelingslaag, niet voor alle interne besturing.
  const eis=(b,m)=>{if(!b)throw Error(m)};
  eis(Array.isArray(profiel)&&profiel.length>=1&&profiel.length<=33&&typeof rang==="string"&&rang.length>=1&&rang.length<=6000&&Number.isSafeInteger(doel)&&doel>=1&&doel<=520,"invoergrens");
  const lim={S:550000000000n,T:65000000000000000000000n,DP:5000000n,L:1000000000n};
  for(const k of Object.keys(lim)){if(grenzen[k]!==undefined){const x=grenzen[k];eis(typeof x==="bigint"&&x>=0n&&x<=lim[k],"quotum");lim[k]=x}}
  // QA-injectie voor de geïntegreerde ratio-W-grens; de vaste hoofdgrens blijft 85722.
  const ratioWLimit=grenzen.ratioW??85722;
  eis(Number.isSafeInteger(ratioWLimit)&&ratioWLimit>=1&&ratioWLimit<=85722,"ratio W");
  const m=profiel.length,d=rang.length;
  const toeslag={S:BigInt(128+8*m+4*d+8*doel),T:BigInt(8192+512*m+256*d+512*doel),DP:0n,L:BigInt(65536+64*(4*m+4*doel)+16*d)};
  const weiger=(metric,spent,next,details={})=>{throw Object.assign(Error("quotumweigering"),{metric,spent:String(spent),next:String(next),numeric_witness:null,...details})};
  for(const k of Object.keys(lim))if(toeslag[k]>lim[k])weiger(k,0n,toeslag[k]);
  const p=profiel.slice();eis(p.every(k=>Number.isSafeInteger(k)&&k>=2&&k<=123)&&p.reduce((x,y)=>x+y,0)<=3569&&doel<=p.reduce((x,y)=>x+y,0)&&/^[1-9][0-9]*$/.test(rang),"invoer");
  const restant={};for(const k of Object.keys(lim))restant[k]=lim[k]-toeslag[k];
  function fase(naam,werk,offset){try{return werk()}catch(e){if(e.metric&&e.spent!==undefined&&e.next!==undefined)weiger(e.metric,BigInt(e.spent)+(offset[e.metric]??0n),BigInt(e.next),{fase:naam,logicalL:e.logicalL??null});throw e}}
  // Alleen QA-eigenaarsregistratie; geen injectie of terugmelding van het overdrachtsobject naar de aanroeper.
  const lm=qaLevensduur?.meter,id=qaLevensduur?.id;
  let gelukt=false;
  if(lm)lm.start(id);
  try{
  const h=fase("compact",()=>compactPhase(p,rang,doel,4096,2048,restant),toeslag);
  eis(h.numeric_witness===null&&h.metrics.rowsAfter===0&&h.metrics.cacheAfter===0&&h.prefix.length===doel,"interne overdracht");
  if(lm)lm.controleH(h,id);
  const offset={...toeslag};for(const k of ["S","T","DP"]){offset[k]+=BigInt(h.metrics[k]);restant[k]=lim[k]-offset[k]}
  if(lm)lm.voorExact(id);
  const x=fase("exact",()=>exactPhase(p,rang,h,Math.min(20,m),2048,restant,ratioWLimit),offset);
  eis(x.numeric_witness===null&&x.metrics.rowsAfter===0&&x.metrics.cacheAfter===0,"vrijgave");
  const resultaat={};for(const k of ["S","T","DP"])resultaat[k]=String(offset[k]+BigInt(x.metrics[k]));
  resultaat.L=String(toeslag.L+(BigInt(h.metrics.peakL)>BigInt(x.metrics.peakL)?BigInt(h.metrics.peakL):BigInt(x.metrics.peakL)));
  const uit={prefix:h.prefix,root:x.root,checkpoints:x.checkpoints,legacy:h.first,numeric_witness:null,metrics:resultaat,compact:h.metrics,exact:x.metrics,scope:"GEKOPPELDE_RATIO_QA"};
  if(lm){lm.controleX(uit,h,id);lm.klaar(id)}
  gelukt=true;return uit;
  }finally{if(lm&&!gelukt)lm.vrij(id)}
}
export {gekoppeldeRatioAanroep};
