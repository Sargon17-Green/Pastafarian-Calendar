// QA-onderzoek: interne overdracht en cumulatieve deelmetrieken, geen productietoelating.
import {compactPhase} from './discovery24_compact_phase_bounded.mjs';
import {exactPhase} from './discovery24_exact_phase_bounded.mjs';
function gekoppeldeAanroep(profiel,rang,doel,grenzen={}){
  // Onderzoekscontract: één eigenaar van de overdracht; cumulatieve DEELmetrieken.
  // De vaste toeslag is alleen voor de koppelingslaag, niet voor alle interne besturing.
  const eis=(b,m)=>{if(!b)throw Error(m)};
  eis(Array.isArray(profiel)&&profiel.length>=1&&profiel.length<=33&&typeof rang==="string"&&rang.length>=1&&rang.length<=6000&&Number.isSafeInteger(doel)&&doel>=1&&doel<=520,"invoergrens");
  const lim={S:550000000000n,T:65000000000000000000000n,DP:5000000n,L:1000000000n};
  for(const k of Object.keys(lim)){if(grenzen[k]!==undefined){const x=grenzen[k];eis(typeof x==="bigint"&&x>=0n&&x<=lim[k],"quotum");lim[k]=x}}
  const m=profiel.length,d=rang.length;
  const toeslag={S:BigInt(128+8*m+4*d+8*doel),T:BigInt(8192+512*m+256*d+512*doel),DP:0n,L:BigInt(65536+64*(4*m+4*doel)+16*d)};
  const weiger=(metric,spent,next)=>{throw Object.assign(Error("quotumweigering"),{metric,spent:String(spent),next:String(next),numeric_witness:null})};
  for(const k of Object.keys(lim))if(toeslag[k]>lim[k])weiger(k,0n,toeslag[k]);
  const p=profiel.slice();eis(p.every(k=>Number.isSafeInteger(k)&&k>=2&&k<=123)&&p.reduce((x,y)=>x+y,0)<=3569&&doel<=p.reduce((x,y)=>x+y,0)&&/^[1-9][0-9]*$/.test(rang),"invoer");
  const restant={};for(const k of Object.keys(lim))restant[k]=lim[k]-toeslag[k];
  function fase(werk,offset){try{return werk()}catch(e){if(e.metric&&e.spent!==undefined&&e.next!==undefined)weiger(e.metric,BigInt(e.spent)+offset[e.metric],BigInt(e.next));throw e}}
  // Geen publieke parameter of callback voor overdracht; uitsluitend dit lokale object.
  const h=fase(()=>compactPhase(p,rang,doel,4096,2048,restant),toeslag);
  eis(h.numeric_witness===null&&h.metrics.rowsAfter===0&&h.metrics.cacheAfter===0&&h.prefix.length===doel,"interne overdracht");
  const offset={...toeslag};for(const k of ["S","T","DP"]){offset[k]+=BigInt(h.metrics[k]);restant[k]=lim[k]-offset[k]}
  const x=fase(()=>exactPhase(p,rang,h,Math.min(20,m),2048,restant),offset);
  eis(x.numeric_witness===null&&x.metrics.rowsAfter===0&&x.metrics.cacheAfter===0,"vrijgave");
  const resultaat={};for(const k of ["S","T","DP"])resultaat[k]=String(offset[k]+BigInt(x.metrics[k]));
  resultaat.L=String(toeslag.L+(BigInt(h.metrics.peakL)>BigInt(x.metrics.peakL)?BigInt(h.metrics.peakL):BigInt(x.metrics.peakL)));
  return {prefix:h.prefix,root:x.root,checkpoints:x.checkpoints,legacy:h.first,numeric_witness:null,metrics:resultaat,compact:h.metrics,exact:x.metrics,scope:"GEKOPPELDE_DEELMETRIEKEN_QA"};
}
export {gekoppeldeAanroep};
