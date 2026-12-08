// QA-onderzoek, geen productietoelating. Uitvoeren: node discovery24_coefficientbewijs.mjs
// Bewijs bij discovery24_exact_phase_bounded.mjs (basis de098a3f070bd203a5ef635ba60d666fe4c61f3e).
//
// Een geldig woord heeft vaste multipliciteiten p_i en strikt geordende eerste
// EN laatste voorkomens. n=sum(p), m<=33. Na een vast voorvoegsel bestaat het
// actieve restant uit de reeds geopende, nog niet gesloten letters c..o-1.
// B telt actieve restantwoorden met geordende laatste voorkomens. Invoegen
// van de hoogste actieve letter: haar laatste voorkomen ligt vast aan het
// einde; de overige r_i-1 worden tussen de S_(i-1) oude letters verweven.
// Daarom B=product binom(S_i-1,r_i-1). De fractie waarvan de eerste letter
// uit de oude groep komt is S_(i-1)/(S_i-1). Herhaald toepassen geeft voor
// c<=j<o-1 de cumulatieve factor S_j/(S_(o-1)-1) maal
// product_{h=j+1..o-2} S_h/(S_h-1); voor j=o-1 is de fractie 1.
// Dit bewijst de cumulatieve formule en haar gehele, niet-negatieve uitkomst.
//
// Voor een vast actief restant van lengte t, met het vorige eerste voorkomen
// reeds in het voorvoegsel, voeg de volgende letter (multipliciteit k) in:
// kies t-u oude letters voor haar eerste voorkomen, zet haar laatste na
// alle oude letters en verweef k-2 identieke letters met de u resterende
// oude letters. Er zijn binom(u+k-2,k-2) keuzes. De nieuwe toestand heeft
// u+k-1 letters na het nieuwe eerste voorkomen. Verwijderen van de nieuwe
// letter herstelt uniek het oude restant en alle invoegkeuzes. Herhaling
// geeft R_i(t)=sum_{u=0..t} binom(u+p_i-2,p_i-2)*R_(i+1)(u+p_i-1),
// R_m(t)=1. Iedere toestand heeft minstens één voltooiing (u=0 kan altijd).
//
// Een overgeslagen blok bij positie l is de verzameling volledige woorden
// met hetzelfde eerdere voorvoegsel en een kleinere letter op l. Blokken
// van verschillende posities zijn disjunct: de eerste afwijkende positie
// is uniek. De cumulatieve B-factor groepeert alleen zulke blokken met
// dezelfde resterende toestand. Wortel- en checkpointaanroepen bevatten
// elk één afzonderlijke verzameling. In evaluate worden enkel disjuncte
// blokken uit één checkpointsegment tegelijk ingevoegd.
// Voor een gedeeltelijke invoeggeschiedenis kan men alle nog ongeopende
// letters als opeenvolgende volledige blokken achteraan toevoegen. Dit is
// een geldige voltooiing. Terugwinning: bepaal de eerste afwijkende positie
// (of het vaste wortel/checkpointvoorvoegsel), verwijder alle na de huidige
// rij ingevoegde letters, en verwijder de reeds ingevoegde letters in
// omgekeerde volgorde. Dit herstelt het actieve restant en de invoegkeuzes.
// Dus uitbreiding is injectief binnen één evaluatie, ook na samenvoeging.
//
// Equivalent algebraïsch: de niet-negatieve potentiaal
// M=directe som + sum_{i,t} V_i(t)R_i(t) blijft gelijk tijdens een volledige
// rijoverdracht door de recursie. Omdat R>=1 is elke opgeslagen coefficient
// en iedere lopende som van nog niet verwerkte gewichten <=M. Ook ieder
// product lopend*binom en iedere toevoeging aan een volgende cel is <=M,
// aangezien alle bijdragen niet-negatief zijn. M<=aantal geldige woorden
// <=m^n<=33^n<2^(6n). De gekozen U=6n+1 bits is dus voldoende voor
// opgeslagen gewichten, lopende sommen en overdrachtsresultaten.
// Dit is GEEN grensbewijs voor tijdelijke teller/noemerproducten, W,
// parser/uitvoer, totale S/T/DP/L of werkelijk geheugen. Voor de injectie
// is een geldig, intern geproduceerd compact voorvoegsel vereist; de
// handoff-interface bewijst die herkomst niet voor willekeurige invoer.
// Onderstaande kleine onafhankelijke enumeratie controleert de formules,
// niet de canonieke archiefbytes of de volledige aanroep.

function bewijsproef(){
 const eis=(b,m)=>{if(!b)throw Error(m)};
 const kies=(n,k)=>{let v=1n;for(let j=1;j<=k;j++)v=v*BigInt(n-j+1)/BigInt(j);return v};
 let profielen=0,woorden=0,voorvoegsels=0,blokken=0,contracties=0,overgangen=0;
 for(const p of [[2],[2,2],[2,3],[3,2],[3,3],[2,2,2],[3,3,2],[2,2,2,2]]){
  const m=p.length,n=p.reduce((a,b)=>a+b,0),s=[0];for(const k of p)s.push(s.at(-1)+k);
  const lijst=[],rest=p.slice(),w=[];
  function bezoek(){if(w.length===n){for(let i=0;i<m-1;i++)if(w.indexOf(i)>=w.indexOf(i+1)||w.lastIndexOf(i)>=w.lastIndexOf(i+1))return;lijst.push(w.slice());return}
   for(let j=0;j<m;j++)if(rest[j]){rest[j]--;w.push(j);bezoek();w.pop();rest[j]++}}
  bezoek();profielen++;woorden+=lijst.length;
  const R=Array.from({length:m+1},()=>[]);R[m]=Array(s[m]+1).fill(1n);
  for(let i=m-1;i>=1;i--)for(let t=0;t<=s[i];t++){let z=0n;for(let u=0;u<=t;u++)z+=kies(u+p[i]-2,p[i]-2)*R[i+1][u+p[i]-1];R[i][t]=z}
  eis(R[1][p[0]-1]===BigInt(lijst.length),"wortel");
  for(const gekozen of lijst){
   let r=p.slice(),o=0,c=0,B=1n,qs=[],massa=0n,groep=lijst;
   for(let pos=0;pos<n;pos++){
    const j=gekozen[pos];voorvoegsels++;
    const lager=BigInt(groep.filter(v=>v[pos]<j).length);
    if(c===o){eis(j===o&&lager===0n,"onverplichte opening");B=1n;o++}
    else{
     const a=[];let t=0;for(let i=c;i<o;i++){t+=r[i];a.push(t)}
     function cumulatief(k){if(k<c)return 0n;if(k>=o-1)return B;let num=BigInt(a[k-c]),den=BigInt(t-1);for(let i=k-c+1;i<a.length-1;i++){num*=BigInt(a[i]);den*=BigInt(a[i]-1)}eis(B*num%den===0n,"deelbaarheid");return B*num/den}
     for(let k=c-1;k<o;k++){const werkelijk=BigInt(groep.filter(v=>v[pos]<=k).length);eis(cumulatief(k)*R[o][t-1]===werkelijk,"cumulatief blok");blokken++}
     let b=cumulatief(j-1);eis(b*R[o][t-1]===lager,"overgeslagen blok");if(b)qs.push([o,t-1,b]);
     if(j===o){B*=kies(t+p[j]-2,p[j]-2);o++}else{B=cumulatief(j)-b;if(r[j]===1)c++}
    }
    r[j]--;massa+=lager;groep=groep.filter(v=>v[pos]===j);
    const suffix=c===m?1n:c===o?R[c+1][r[c]-1]:B*R[o][r.slice(c,o).reduce((a,b)=>a+b,0)];
    eis(suffix===BigInt(groep.length),"suffix");
    let v=Array.from({length:m+1},(_,i)=>Array(s[i]+1).fill(0n));for(const [i,t,b] of qs)v[i][t]+=b;
    const potentieel=()=>v.reduce((z,rij,i)=>z+rij.reduce((a,b,t)=>a+(b?b*R[i][t]:0n),0n),0n);
    eis(potentieel()===massa,"initiele massa");
    for(let i=1;i<m;i++){let lopend=0n;for(let u=s[i];u>=0;u--){lopend+=v[i][u];eis(lopend<=massa,"lopende grens");v[i+1][u+p[i]-1]+=lopend*kies(u+p[i]-2,p[i]-2);eis(v[i+1][u+p[i]-1]<=massa,"coefficientgrens")}v[i].fill(0n);eis(potentieel()===massa,"massabehoud");overgangen++}
    eis(potentieel()===massa&&massa<=BigInt(lijst.length),"totale grens");contracties++;
   }
  }
 }
 return {profielen,woorden,voorvoegsels,blokken,contracties,overgangen};
}
console.log(JSON.stringify(bewijsproef()));
