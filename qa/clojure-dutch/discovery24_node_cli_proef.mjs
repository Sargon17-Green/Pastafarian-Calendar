// Afzonderlijke Node-CLI voor QA; geen productietoelating of volledige boekhouding.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {gekoppeldeAanroep} from './discovery24_gekoppelde_deelmetrieken.mjs';
import {scalarControle} from './discovery24_scalaire_controle.mjs';
const eis=(b,m)=>{if(!b)throw Error(m)};
const sha=s=>createHash('sha256').update(s).digest('hex');
const exact={S:5117509n,T:1557146255976n,DP:703318n,L:623670480n};
try{
  // Begrensde invoerbuffer vóór lezen; geen volledig intern S/T/L-telmodel.
  const buf=Buffer.alloc(65537);let n=0;
  while(n<buf.length){const k=fs.readSync(0,buf,n,buf.length-n,null);if(!k)break;n+=k}
  eis(n<=65536,"invoer te groot");
  const a=JSON.parse(buf.subarray(0,n).toString('utf8'));
  eis(a.project_id==="PC-BRANCH-CLOJURE-DUTCH"&&a.source_sha==="f7bdac4b655942e05a240c2f3277403f0862e675","bronidentiteit");
  eis(Array.isArray(a.profile)&&a.profile.length===33&&a.profile.every(k=>Number.isInteger(k)&&k>=2&&k<=123)&&a.profile.reduce((x,y)=>x+y,0)===3569,"profiel");
  eis(typeof a.weaving_rank==="string"&&/^[1-9][0-9]{0,5999}$/.test(a.weaving_rank)&&typeof a.weaving_total==="string"&&/^[1-9][0-9]{0,5999}$/.test(a.weaving_total),"getallen");
  const x=gekoppeldeAanroep(a.profile,a.weaving_rank,520,exact);
  eis(x.numeric_witness===null&&x.root===BigInt(a.weaving_total),"wortel");
  eis(x.prefix.length===520&&x.legacy.join(",")==="82,4995675,5002652","legacy");
  for(const k of Object.keys(exact))eis(BigInt(x.metrics[k])===exact[k],"exacte grens "+k);
  const controle=scalarControle(a.profile,a.weaving_rank,x);
  eis(controle.vragen===8035&&controle.uniekeVragen===504&&controle.blokken===8031&&controle.controlepunten===3,"scalaire controle");
  const grenzen=[];
  for(const k of Object.keys(exact)){
    const cap=exact[k]-1n;let geweigerd=false;
    try{gekoppeldeAanroep(a.profile,a.weaving_rank,520,{...exact,[k]:cap})}
    catch(e){eis(e.metric===k&&e.numeric_witness===null&&BigInt(e.spent)<=cap&&BigInt(e.spent)+BigInt(e.next)>cap,"onjuiste weigering "+k);grenzen.push({metric:k,cap:String(cap),spent:e.spent,next:e.next});geweigerd=true}
    eis(geweigerd,"ontbrekende weigering "+k)
  }
  const bewijs={status:"QA_DEELMETRIEKEN_CLI_PASS",invoer_bytes:n,wortel_sha256:sha(x.root.toString(16)),voorvoegsels:[81,82,520].map(p=>({p,sha256:sha(x.prefix.slice(0,p).join(",")),label:x.prefix[p-1],dag:x.prefix.slice(0,p).filter(v=>v===x.prefix[p-1]).length})),metrics:x.metrics,controle,grenzen,legacy:x.legacy,numeric_witness:null,stage2_accepted:false};
  eis(bewijs.voorvoegsels.map(v=>[v.label,v.dag].join("/")).join(",")==="20/4,20/5,10/18","label/dag");
  eis(bewijs.wortel_sha256==="e691b2b2e4b0d847a8cb62fb74357d6a7adf1cefeed7f3f9cb90daa637b8c336","wortelhash");
  const uitvoer=JSON.stringify(bewijs)+"\n";
  eis(Buffer.byteLength(uitvoer)<=16384,"uitvoergrens");
  process.stdout.write(uitvoer);
}catch(e){process.stderr.write(String(e.stack??e).slice(0,4096)+"\n");process.exitCode=1}
