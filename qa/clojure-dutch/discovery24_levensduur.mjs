// Afzonderlijk logisch model voor blijvende QA-resultaten; geen fysieke heapmeting.
// Geen aftrek van bestaande L en geen optelling tot een bewezen globale bovengrens.
const eis=(b,m)=>{if(!b)throw Error(m)};
const P=4096,W=85722,veld=64,tekst=32*16,meta=512+32*(veld+tekst);
const interval=2*(P+veld)+veld,exactGetal=W+veld;
export function specificatie(m,doel){
 eis(Number.isInteger(m)&&m>=1&&m<=33&&Number.isInteger(doel)&&doel>=1&&doel<=520,"vorm");
 return {
  gedeeld:512+veld*(doel+3)+meta, // prefix, eerste weigering, compacte metrieken
  h:1024+interval+3*(2*interval+veld*(m+8)), // root, drie compacte controlepunten
  x:1024+7*exactGetal+2*meta // root, zes exacte waarden, twee metriekenobjecten
 };
}
const breedte=x=>typeof x==="bigint"&&x>=0n?x.toString(2).length:Infinity;
const getal=x=>Number.isSafeInteger(x)&&x>=0;
function metrieken(x){
 eis(x&&Object.getPrototypeOf(x)===Object.prototype&&Object.keys(x).length<=32,"metriekenvorm");
 for(const [k,v] of Object.entries(x))eis(k.length<=32&&(getal(v)||typeof v==="string"&&/^[0-9]{1,32}$/.test(v)),"metriekveld");
}
function intervalV(x){eis(Array.isArray(x)&&x.length===3&&breedte(x[0])<=P&&breedte(x[1])<=P&&getal(x[2])&&x[2]<=W,"intervalvorm")}
function gedeeld(h,m,doel){
 eis(Array.isArray(h.prefix)&&h.prefix.length===doel&&h.prefix.every(v=>getal(v)&&v>=1&&v<=m),"voorvoegsel");
 eis(h.first===null||Array.isArray(h.first)&&h.first.length===3&&h.first.every(getal),"eerste weigering");
 metrieken(h.metrics);
}
function hV(h,m,doel){
 gedeeld(h,m,doel);intervalV(h.root);
 const sleutels=Object.keys(h.checks);
 eis(sleutels.length<=3&&sleutels.includes(String(doel))&&sleutels.every(k=>[81,82,520,doel].includes(Number(k))&&Number(k)<=doel),"controlepunten");
 for(const q of Object.values(h.checks)){
  eis(Object.keys(q).sort().join(",")==="c,legacy,o,rank_i,rest,skips,suffix_i","controlepuntvelden");
  eis(Array.isArray(q.rest)&&q.rest.length===m&&q.rest.every(getal)&&[q.o,q.c,q.legacy,q.skips].every(getal),"toestand");
  intervalV(q.rank_i);intervalV(q.suffix_i);
 }
 eis(getal(h.skips),"overdrachtsmetadata");
}
function xV(x,h){
 eis(x.prefix===h.prefix&&x.legacy===h.first&&x.compact===h.metrics,"gedeelde referenties");
 eis(breedte(x.root)<=W,"exacte wortel");
 eis(Object.keys(x.checkpoints).sort().join(",")===Object.keys(h.checks).sort().join(","),"exacte controlepunten");
 for(const q of Object.values(x.checkpoints))eis(Object.keys(q).sort().join(",")==="rank,suffix"&&breedte(q.rank)<=W&&breedte(q.suffix)<=W,"exacte waarden");
 metrieken(x.metrics);metrieken(x.exact);
}
export function maakMeter(cap,m,doel){
 const s=specificatie(m,doel),actief=new Map(),gebeurtenissen=[],observaties=[];let stand=0,piek=0;
 eis(getal(cap),"levensduurgrens");
 function boek(id,k){
  const sleutel=id+"/"+k,delta=s[k];
  eis(!actief.has(sleutel),"dubbele eigenaar");
  if(stand+delta>cap)throw Object.assign(Error("levensduurweigering"),{metric:"LEVENS_L",spent:String(stand),next:String(delta),numeric_witness:null});
  actief.set(sleutel,delta);stand+=delta;piek=Math.max(piek,stand);gebeurtenissen.push({actie:"boek",sleutel,delta,stand});
 }
 function los(id,k){
  const sleutel=id+"/"+k;
  if(!actief.has(sleutel))return;
  const delta=actief.get(sleutel);actief.delete(sleutel);stand-=delta;gebeurtenissen.push({actie:"los",sleutel,delta,stand});
 }
 function vrij(id){for(const k of ["h","x","gedeeld"])los(id,k)}
 function start(id){
  try{boek(id,"gedeeld");boek(id,"h")}catch(e){vrij(id);throw e}
 }
 function controleH(h,id){
  hV(h,m,doel);
  const q=h.metrics;
  observaties.push({id,fase:"compact",peakL:String(q.peakL),handoffL:String(q.handoffL),rowCount:q.rowCount,maxCache:q.maxCache,hits:q.hits,misses:q.misses,evictions:q.evictions,rowsAfter:q.rowsAfter,cacheAfter:q.cacheAfter});
 }
 function controleX(x,h,id){
  xV(x,h);
  const q=x.exact;
  observaties.push({id,fase:"exact",peakL:String(q.peakL),handoffL:String(q.handoffL),ratioPeak:String(q.ratioPeak),ratioCalls:q.ratioCalls,maxW:q.maxW,maxCache:q.maxCache,weightedQueries:q.weightedQueries,rowsAfter:q.rowsAfter,cacheAfter:q.cacheAfter});
 }
 function mislukt(id,e){
  observaties.push({id,fase:e.fase??"levensduur",status:"weigering",metric:e.metric??null,spent:e.spent??null,next:e.next??null,logicalL:e.logicalL??null});
 }
 return {start,voorExact:id=>boek(id,"x"),controleH,controleX,mislukt,
  klaar:id=>los(id,"h"),vrij,
  bewijs:()=>({cap,specificatie:s,piek,stand,eigenaars:[...actief.keys()],gebeurtenissen:[...gebeurtenissen],observaties:[...observaties]})};
}
export function grensproef(m,doel){
 const s=specificatie(m,doel),cap=2*s.gedeeld+s.h+2*s.x;
 const goed=maakMeter(cap,m,doel);
 goed.start("hoofd");goed.voorExact("hoofd");goed.klaar("hoofd");
 goed.start("proef");goed.voorExact("proef");goed.vrij("proef");goed.vrij("hoofd");
 eis(goed.bewijs().piek===cap&&goed.bewijs().stand===0,"exacte levensduurgrens");
 const laag=maakMeter(cap-1,m,doel);let weigering=null,uitgevoerd=false;
 laag.start("hoofd");laag.voorExact("hoofd");laag.klaar("hoofd");laag.start("proef");
 try{laag.voorExact("proef");uitgevoerd=true}catch(e){
  eis(e.metric==="LEVENS_L"&&e.numeric_witness===null&&Number(e.spent)+Number(e.next)===cap,"levensduurgrens");
  weigering={metric:e.metric,cap:cap-1,spent:Number(e.spent),next:Number(e.next),werk_uitgevoerd:uitgevoerd};
 }finally{laag.vrij("proef");laag.vrij("hoofd")}
 eis(weigering!==null&&!uitgevoerd&&laag.bewijs().stand===0,"levensduurweigering");
 return {cap,exact:goed.bewijs(),weigering,na_weigering:laag.bewijs()};
}
