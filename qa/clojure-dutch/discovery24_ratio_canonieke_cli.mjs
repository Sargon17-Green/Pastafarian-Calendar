// Afzonderlijke canonieke ratio-QA; geen productie-aanvaarding.
// Invoer: historisch canoniek JSON, bij voorkeur via de bestaande Python-archiefverificatie.
// Uitvoer: begrensd bewijs. Parser/uitvoer hebben een apart logisch envelopmodel,
// geen gemeten V8-werk, geen volledige interne boekhouding en geen nieuw toelatingscontract.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {gekoppeldeRatioAanroep} from './discovery24_gekoppelde_ratio_precharge.mjs';
import {scalarControle} from './discovery24_scalaire_controle.mjs';
import {ratioProef} from './discovery24_ratio_precharge_component.mjs';
const eis=(b,m)=>{if(!b)throw Error(m)};
const sha=s=>createHash('sha256').update(s).digest('hex');
const exact={S:5147975n,T:1557913564107n,DP:703318n,L:623670480n};
const hashes=["2d44e8c3ba6770c498098be3a463df3941d1079ee8c0bfbdd9c2010b87be8e1a","3408b680fac534e4c34ef0d123b6f09e05314be31210d82f14d2a61e84d8c219","65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b"];
// Een vaste, vooraf geboekte envelop per handeling, geen schatting van V8-interne arbeid.
// Invoerbuffer + tekst + abstracte parserplaatsen, elk hoogstens één per invoerbyte.
// Uitvoer: vaste bewijsvelden en maximale tekst; de onafhankelijke oracle valt buiten de kernmeter.
const boekingen=[
 {naam:"invoerbuffer",S:65537n,T:524296n,L:524296n},
 {naam:"parserenvelop",S:65536n,T:1048576n,L:65536n*128n},
 {naam:"uitvoerenvelop",S:16384n,T:262144n,L:16384n*128n}
];
const envelop=Object.fromEntries(["S","T","L"].map(k=>[k,boekingen.reduce((a,b)=>a+b[k],0n)]));
function meter(grenzen){
 const stand={S:0n,T:0n,L:0n};
 return {boek(b){for(const k of Object.keys(stand))if(stand[k]+b[k]>grenzen[k])throw Object.assign(Error("envelopweigering"),{metric:k,spent:String(stand[k]),next:String(b[k]),numeric_witness:null});
 for(const k of Object.keys(stand))stand[k]+=b[k]},stand:()=>Object.fromEntries(Object.entries(stand).map(([k,v])=>[k,String(v)]))};
}
function envelopProef(){
 const m=meter(envelop);for(const b of boekingen)m.boek(b);
 const weigeringen=[];for(const k of Object.keys(envelop)){const cap=envelop[k]-1n;const z=meter({...envelop,[k]:cap});let geweigerd=false;try{for(const b of boekingen)z.boek(b)}catch(e){eis(e.metric===k&&e.numeric_witness===null&&BigInt(e.spent)<=cap&&BigInt(e.spent)+BigInt(e.next)>cap,"envelopgrens");weigeringen.push(k);geweigerd=true}eis(geweigerd,"envelopweigering ontbreekt")}
 return {exact:m.stand(),weigeringen};
}
function wProef(){
 const ruim={S:550000000000n,T:65000000000000000000000n,L:1000000000n,W:85722n};let aantal=0;
 for(const n of [0,1,16,32]){
  const t=Array(n).fill(3692),d=Array(n).fill(3691),B=d.reduce((a,b)=>a*BigInt(b),10n**100n);
  const verwacht=t.reduce((a,b)=>a*BigInt(b),10n**100n).toString();
  const r=ratioProef(String(B),t,d,ruim),W=BigInt(r.metrics.W);
  eis(r.waarde===verwacht&&ratioProef(String(B),t,d,{...ruim,W}).waarde===verwacht,"W exact");
  let geweigerd=false;try{ratioProef(String(B),t,d,{...ruim,W:W-1n})}catch(e){eis(e.metric==="W"&&e.numeric_witness===null&&BigInt(e.next)>W-1n,"W grens");geweigerd=true}eis(geweigerd,"W weigering");aantal++;
 }
 return aantal;
}
try{
 const ep=envelopProef(),m=meter(envelop);
 m.boek(boekingen[0]);const buf=Buffer.alloc(65537);let n=0;
 while(n<buf.length){const k=fs.readSync(0,buf,n,buf.length-n,null);if(!k)break;n+=k}
 eis(n<=65536,"invoergrens");
 m.boek(boekingen[1]);const a=JSON.parse(buf.subarray(0,n).toString('utf8'));
 eis(a.project_id==="PC-BRANCH-CLOJURE-DUTCH"&&a.source_sha==="f7bdac4b655942e05a240c2f3277403f0862e675","bron");
 eis(Array.isArray(a.profile)&&a.profile.length===33&&a.profile.every(k=>Number.isInteger(k)&&k>=2&&k<=123)&&a.profile.reduce((x,y)=>x+y,0)===3569,"profiel");
 eis(typeof a.weaving_rank==="string"&&/^[1-9][0-9]{0,5999}$/.test(a.weaving_rank)&&typeof a.weaving_total==="string"&&/^[1-9][0-9]{0,5999}$/.test(a.weaving_total),"getallen");
 const x=gekoppeldeRatioAanroep(a.profile,a.weaving_rank,520,exact);
 eis(x.root===BigInt(a.weaving_total)&&x.numeric_witness===null&&x.legacy.join(",")==="82,4995675,5002652","wortel/legacy");
 for(const k of Object.keys(exact))eis(BigInt(x.metrics[k])===exact[k],"quotum "+k);
 eis(x.exact.ratioCalls===945&&x.compact.rowsAfter===0&&x.compact.cacheAfter===0&&x.exact.rowsAfter===0&&x.exact.cacheAfter===0,"overdracht");
 const controle=scalarControle(a.profile,a.weaving_rank,x);
 eis(controle.vragen===8035&&controle.uniekeVragen===504&&controle.blokken===8031&&controle.controlepunten===3,"scalaire controle");
 const grenzen=[];
 for(const k of Object.keys(exact)){const cap=exact[k]-1n;let geweigerd=false;try{gekoppeldeRatioAanroep(a.profile,a.weaving_rank,520,{...exact,[k]:cap})}catch(e){eis(e.metric===k&&e.numeric_witness===null&&BigInt(e.spent)<=cap&&BigInt(e.spent)+BigInt(e.next)>cap,"weigering "+k);grenzen.push({metric:k,cap:String(cap),spent:e.spent,next:e.next});geweigerd=true}eis(geweigerd,"ontbrekende weigering "+k)}
 const w=wProef();
 m.boek(boekingen[2]);
 const voorvoegsels=[81,82,520].map(p=>({p,sha256:sha(x.prefix.slice(0,p).join(",")),label:x.prefix[p-1],dag:x.prefix.slice(0,p).filter(v=>v===x.prefix[p-1]).length}));
 eis(voorvoegsels.every((v,i)=>v.sha256===hashes[i]),"voorvoegselhash");
 eis(voorvoegsels.map(v=>v.label+"/"+v.dag).join(",")==="20/4,20/5,10/18","label/dag");
 const wortel=sha(x.root.toString(16));eis(wortel==="e691b2b2e4b0d847a8cb62fb74357d6a7adf1cefeed7f3f9cb90daa637b8c336","wortelhash");
 const bewijs={status:"QA_RATIO_CANONIEK_CLI_PASS",invoer_bytes:n,wortel_sha256:wortel,voorvoegsels,metrics:x.metrics,controle,grenzen,w_component_exact_en_een_onder:w,envelop:ep,geboekt:m.stand(),legacy:x.legacy,numeric_witness:null,stage2_accepted:false};
 const uitvoer=JSON.stringify(bewijs)+"\n";eis(Buffer.byteLength(uitvoer)<=16384,"uitvoergrens");process.stdout.write(uitvoer);
}catch(e){process.stderr.write(String(e.stack??e).slice(0,4096)+"\n");process.exitCode=1}
