// Afzonderlijke canonieke ratio-QA; geen productie-aanvaarding.
import fs from 'node:fs';
import {getHeapStatistics} from 'node:v8';

// Optionele meetpunten buiten de logische kernmeter. Geen geforceerde GC.
const meetpad=process.env.PC_RATIO_MEETPAD;
const begintijd=process.hrtime.bigint();
function meet(fase){
 if(!meetpad)return;
 const m=process.memoryUsage(),v=getHeapStatistics();
 const rij={fase,ns:String(process.hrtime.bigint()-begintijd),
  rss:m.rss,heapUsed:m.heapUsed,heapTotal:m.heapTotal,
  external:m.external,arrayBuffers:m.arrayBuffers,
  heap_size_limit:v.heap_size_limit,maxRSS_KiB:process.resourceUsage().maxRSS};
 fs.appendFileSync(meetpad,JSON.stringify(rij)+"\n",{encoding:"utf8"});
}
import {createHash} from 'node:crypto';
import {maakMeter,grensproef} from './discovery24_levensduur.mjs';
import {gekoppeldeRatioAanroep} from './discovery24_gekoppelde_ratio_precharge.mjs';
import {scalarControle} from './discovery24_scalaire_controle.mjs';
import {ratioProef} from './discovery24_ratio_precharge_component.mjs';

const eis=(b,m)=>{if(!b)throw Error(m)};
const sha=s=>createHash('sha256').update(s).digest('hex');
const exact={S:5147975n,T:1557913564107n,DP:703318n,L:623670480n};
const ratioWExact=17431;
const hashes=[
 "2d44e8c3ba6770c498098be3a463df3941d1079ee8c0bfbdd9c2010b87be8e1a",
 "3408b680fac534e4c34ef0d123b6f09e05314be31210d82f14d2a61e84d8c219",
 "65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b"
];

// Vooraf gereserveerde logische envelop; geen meting van V8-interne arbeid.
const boekingen=[
 {naam:"invoerbuffer",S:65537n,T:524296n,L:524296n},
 {naam:"parserenvelop",S:65536n,T:1048576n,L:65536n*128n},
 {naam:"uitvoerenvelop",S:16384n,T:262144n,L:16384n*128n}
];
const envelop=Object.fromEntries(["S","T","L"].map(k=>[k,boekingen.reduce((a,b)=>a+b[k],0n)]));

function meter(grenzen){
 const stand={S:0n,T:0n,L:0n};
 return {
  boek(b){
   for(const k of Object.keys(stand)){
    if(stand[k]+b[k]>grenzen[k]){
     throw Object.assign(Error("envelopweigering"),{metric:k,spent:String(stand[k]),next:String(b[k]),numeric_witness:null});
    }
   }
   for(const k of Object.keys(stand))stand[k]+=b[k];
  },
  stand:()=>Object.fromEntries(Object.entries(stand).map(([k,v])=>[k,String(v)]))
 };
}
function envelopProef(){
 const m=meter(envelop);
 for(const b of boekingen)m.boek(b);
 const weigeringen=[];
 for(const k of Object.keys(envelop)){
  const cap=envelop[k]-1n,z=meter({...envelop,[k]:cap});
  let geweigerd=false;
  try{for(const b of boekingen)z.boek(b)}
  catch(e){
   eis(e.metric===k&&e.numeric_witness===null&&BigInt(e.spent)<=cap&&BigInt(e.spent)+BigInt(e.next)>cap,"envelopgrens");
   weigeringen.push(k);geweigerd=true;
  }
  eis(geweigerd,"envelopweigering ontbreekt");
 }
 return {exact:m.stand(),weigeringen};
}
function wProef(){
 const ruim={S:550000000000n,T:65000000000000000000000n,L:1000000000n,W:85722n};
 let aantal=0;
 for(const n of [0,1,16,32]){
  const t=Array(n).fill(3692),d=Array(n).fill(3691);
  const B=d.reduce((a,b)=>a*BigInt(b),10n**100n);
  const verwacht=t.reduce((a,b)=>a*BigInt(b),10n**100n).toString();
  const r=ratioProef(String(B),t,d,ruim),W=BigInt(r.metrics.W);
  eis(r.waarde===verwacht&&ratioProef(String(B),t,d,{...ruim,W}).waarde===verwacht,"W exact");
  let geweigerd=false;
  try{ratioProef(String(B),t,d,{...ruim,W:W-1n})}
  catch(e){
   eis(e.metric==="W"&&e.numeric_witness===null&&BigInt(e.next)>W-1n,"W grens");
   geweigerd=true;
  }
  eis(geweigerd,"W weigering ontbreekt");aantal++;
 }
 return aantal;
}

try{
 meet("begin");
 const ep=envelopProef(),m=meter(envelop);
 m.boek(boekingen[0]);
 const buf=Buffer.alloc(65537);let n=0;
 while(n<buf.length){const k=fs.readSync(0,buf,n,buf.length-n,null);if(!k)break;n+=k}
 eis(n<=65536,"invoergrens");
 meet("invoer");
 m.boek(boekingen[1]);
 const a=JSON.parse(buf.subarray(0,n).toString("utf8"));
 meet("parser");
 eis(a.project_id==="PC-BRANCH-CLOJURE-DUTCH"&&a.source_sha==="f7bdac4b655942e05a240c2f3277403f0862e675","bron");
 eis(Array.isArray(a.profile)&&a.profile.length===33&&a.profile.every(k=>Number.isInteger(k)&&k>=2&&k<=123)&&a.profile.reduce((x,y)=>x+y,0)===3569,"profiel");
 eis(typeof a.weaving_rank==="string"&&/^[1-9][0-9]{0,5999}$/.test(a.weaving_rank)&&typeof a.weaving_total==="string"&&/^[1-9][0-9]{0,5999}$/.test(a.weaving_total),"getallen");

 // Reserveer ook de maximale uitvoerenvelop vóór de kernfase: conservatief gedeeld budget.
 m.boek(boekingen[2]);
 const geboekt=m.stand();
 const precharge={
  S:BigInt(ep.exact.S),
  T:BigInt(ep.exact.T),
  DP:0n,
  L:BigInt(ep.exact.L)
 };
 const gecombineerdeExact={
  S:exact.S+precharge.S,
  T:exact.T+precharge.T,
  DP:exact.DP,
  L:exact.L+precharge.L
 };
 const kernLimieten={
  S:gecombineerdeExact.S-precharge.S,
  T:gecombineerdeExact.T-precharge.T,
  DP:gecombineerdeExact.DP,
  L:gecombineerdeExact.L-precharge.L,
  ratioW:ratioWExact
 };
 const levenspad=process.env.PC_RATIO_LEVENSPAD;
 const proef=grensproef(a.profile.length,520);
 const lm=maakMeter(proef.cap,a.profile.length,520);
 const volg=(id,lim)=>{
  try{return gekoppeldeRatioAanroep(a.profile,a.weaving_rank,520,lim,{meter:lm,id})}
  catch(e){lm.mislukt(id,e);throw e}
  finally{if(id!=="hoofd")lm.vrij(id)}
 };
 function geintegreerdeLevensduurWeigering(){
  const cap=proef.cap-1,s=proef.exact.specificatie,im=maakMeter(cap,a.profile.length,520);
  const basis=gekoppeldeRatioAanroep(a.profile,a.weaving_rank,520,kernLimieten,{meter:im,id:"basis"});
  eis(basis.root===BigInt(a.weaving_total)&&basis.numeric_witness===null,"geintegreerde basis");
  let weigering=null,tweede=null;
  try{tweede=gekoppeldeRatioAanroep(a.profile,a.weaving_rank,520,kernLimieten,{meter:im,id:"een-onder"})}
  catch(e){
   im.mislukt("een-onder",e);
   weigering={metric:e.metric,cap,spent:Number(e.spent),next:Number(e.next),numeric_witness:e.numeric_witness};
  }
  if(tweede)im.vrij("een-onder");
  const voor=im.bewijs(),compact=voor.observaties.find(o=>o.id==="een-onder"&&o.fase==="compact");
  const exact=voor.observaties.find(o=>o.id==="een-onder"&&o.fase==="exact");
  const exacteBoeking=voor.gebeurtenissen.some(r=>r.actie==="boek"&&r.sleutel==="een-onder/x");
  const behouden=s.gedeeld+s.x,spent=behouden+s.gedeeld+s.h;
  eis(weigering&&weigering.metric==="LEVENS_L"&&weigering.cap===cap&&weigering.spent===spent&&weigering.next===s.x&&weigering.numeric_witness===null,"geintegreerde levensduurweigering");
  eis(compact&&!exact&&!exacteBoeking,"weigering vóór exacte fase");
  eis(voor.stand===behouden&&voor.piek===spent&&voor.eigenaars.join(",")==="basis/gedeeld,basis/x","levensduur na weigering");
  im.vrij("basis");
  const na=im.bewijs();
  eis(na.stand===0&&na.eigenaars.length===0&&na.piek===spent,"geintegreerde vrijgave");
  return {cap,weigering,compacte_fase_uitgevoerd:true,compacte_observatie:compact,exacte_fase_begonnen:false,exacte_boeking:false,
   voor_vrijgave:{stand:voor.stand,piek:voor.piek,eigenaars:voor.eigenaars},na_vrijgave:na};
 }
 meet("kern_voor");
 const x=volg("hoofd",kernLimieten);
 const geintegreerdeLevensduur=geintegreerdeLevensduurWeigering();
 meet("kern_na");
 eis(x.root===BigInt(a.weaving_total)&&x.numeric_witness===null&&x.legacy.join(",")==="82,4995675,5002652","wortel/legacy");
 for(const k of Object.keys(exact))eis(BigInt(x.metrics[k])===exact[k],"quotum "+k);
 eis(x.exact.ratioCalls===945&&x.exact.ratioW===ratioWExact&&x.exact.maxW===17566&&x.exact.ratioPeak==="35438","geïntegreerde ratio-W exact");
 eis(x.compact.rowsAfter===0&&x.compact.cacheAfter===0&&x.exact.rowsAfter===0&&x.exact.cacheAfter===0,"overdracht");

 meet("scalair_voor");
 const controle=scalarControle(a.profile,a.weaving_rank,x);
 meet("scalair_na");
 eis(controle.vragen===8035&&controle.uniekeVragen===504&&controle.blokken===8031&&controle.controlepunten===3,"scalaire controle");

 // Vier één-onder-proeven op het gecombineerde budget, inclusief de vooraf geboekte envelop.
 const grenzen=[];
 for(const k of Object.keys(exact)){
  const cap=gecombineerdeExact[k]-1n;
  const kernCap=cap-precharge[k];
  let geweigerd=false;
  try{volg(k,{...kernLimieten,[k]:kernCap})}
  catch(e){
   const spent=BigInt(e.spent)+precharge[k],next=BigInt(e.next);
   eis(e.metric===k&&e.numeric_witness===null&&spent<=cap&&spent+next>cap,"gecombineerde weigering "+k);
   grenzen.push({metric:k,cap:String(cap),spent:String(spent),next:String(next)});
   geweigerd=true;
  }
  eis(geweigerd,"gecombineerde weigering ontbreekt "+k);
  meet("weigering_"+k);
 }

 // Dezelfde geïntegreerde aanroep slaagt op ratioW=17431 en weigert op 17430.
 meet("ratio_W_voor");
 let geintegreerdeW=null;
 try{
  volg("W",{...kernLimieten,ratioW:ratioWExact-1});
 }catch(e){
  const cap=BigInt(ratioWExact-1),spent=BigInt(e.spent),next=BigInt(e.next);
  eis(e.metric==="W"&&e.numeric_witness===null&&spent<=cap&&spent+next>cap,"geïntegreerde W-weigering");
  geintegreerdeW={metric:"W",exact_cap:ratioWExact,cap:String(cap),spent:String(spent),next:String(next)};
 }
 eis(geintegreerdeW!==null,"geïntegreerde W-weigering ontbreekt");
 meet("ratio_W_na");

 const w=wProef();
 meet("component_W_na");
 const voorvoegsels=[81,82,520].map(p=>({
  p,sha256:sha(x.prefix.slice(0,p).join(",")),
  label:x.prefix[p-1],dag:x.prefix.slice(0,p).filter(v=>v===x.prefix[p-1]).length
 }));
 eis(voorvoegsels.every((v,i)=>v.sha256===hashes[i]),"voorvoegselhash");
 eis(voorvoegsels.map(v=>v.label+"/"+v.dag).join(",")==="20/4,20/5,10/18","label/dag");
 const wortel=sha(x.root.toString(16));
 eis(wortel==="e691b2b2e4b0d847a8cb62fb74357d6a7adf1cefeed7f3f9cb90daa637b8c336","wortelhash");

 const gedeeldeMetrics={
  S:String(BigInt(x.metrics.S)+precharge.S),
  T:String(BigInt(x.metrics.T)+precharge.T),
  DP:x.metrics.DP,
  L:String(BigInt(x.metrics.L)+precharge.L)
 };
 const voorraadModel="conservatief: invoer-, parser- en uitvoerenvelop vooraf gereserveerd tijdens de kernfase; L is logische voorraad, geen RSS- of V8-meting";
 const bewijs={
  status:"QA_RATIO_CANONIEK_CLI_PASS",
  invoer_bytes:n,
  wortel_sha256:wortel,
  voorvoegsels,
  metrics:x.metrics,
  gedeelde_metrics:gedeeldeMetrics,
  gedeelde_voorraad:{precharge:ep.exact,metrics:gedeeldeMetrics,model:voorraadModel},
  ratioW_exact_cap:ratioWExact,
  ratioW_max:x.exact.ratioW,
  maxW:x.exact.maxW,
  ratioPeak_bits:x.exact.ratioPeak,
  geintegreerde_W_weigering:geintegreerdeW,
  controle,
  grenzen,
  w_component_exact_en_een_onder:w,
  envelop:ep,
  geboekt,
  legacy:x.legacy,
  numeric_witness:null,
  stage2_accepted:false
 };
 const uitvoer=JSON.stringify(bewijs)+"\n";
 eis(Buffer.byteLength(uitvoer)<=16384,"uitvoergrens");
 // Het resultaat is na serialisatie niet meer nodig; aliassen naar zijn velden in bewijs
 // blijven tot de uitvoer bestaan, dus de reservering blijft tot na stdout.write.
 meet("einde");
 process.stdout.write(uitvoer);
 lm.vrij("hoofd");
 const werkelijk=lm.bewijs();
 eis(werkelijk.piek===proef.cap&&werkelijk.stand===0&&werkelijk.eigenaars.length===0,"werkelijke levensduur");
 if(levenspad)fs.writeFileSync(levenspad,JSON.stringify({status:"QA_LEVENSDUUR_PASS",proef,werkelijk,geintegreerde_weigering:geintegreerdeLevensduur,oracle_buiten_meter:true,oude_L_ongewijzigd:true})+"\n",{flag:"wx"});
}catch(e){
 process.stderr.write(String(e.stack??e).slice(0,4096)+"\n");
 process.exitCode=1;
}
