// Afzonderlijke QA-component voor vooraf geboekte tijdelijke teller/noemerproducten.
// S/T/L/W zijn conservatieve logische eenheden, geen gemeten V8-geheugen of volledige aanroep.
// DP is niet van toepassing: deze component schrijft geen DP-cellen. Legacy 5M blijft onaangeroerd.
function maakMeter(grenzen){
 const lim={S:BigInt(grenzen.S),T:BigInt(grenzen.T),L:BigInt(grenzen.L),W:BigInt(grenzen.W)};
 let S=0n,T=0n,L=0n,piek=0n,maxW=0n;
 const weiger=(metric,spent,next)=>{throw Object.assign(Error("quotumweigering"),{metric,spent:String(spent),next:String(next),numeric_witness:null})};
 function boek(s,t,l,w=0n){for(const [k,v,d] of [["S",S,s],["T",T,t],["L",L,l],["W",0n,w]])if(v+d>lim[k])weiger(k,v,d);S+=s;T+=t;L+=l;if(L>piek)piek=L;if(w>maxW)maxW=w;}
 function vrij(l){if(l<0n||l>L)throw Error("voorraad");L-=l}
 const cel=w=>w+64n;
 function nieuw(w,werk,s,t){boek(s,t,cel(w),w);return {v:werk(),w}}
 function los(a){vrij(cel(a.w))}
 function verm(a,b){const w=a.w+b.w;return nieuw(w,()=>a.v*b.v,1n,a.w*b.w)}
 function deel(a,b){const w=a.w;return nieuw(w,()=>a.v/b.v,1n,a.w*b.w)}
 function rest(a,b){const w=b.w;return nieuw(w,()=>a.v%b.v,1n,a.w*b.w)}
 function dec(tekst){const n=BigInt(tekst.length);boek(n,n*16n,0n);if(!/^[1-9][0-9]*$/.test(tekst))throw Error("decimaal");return nieuw(4n*n,()=>BigInt(tekst),1n,16n*n*n)}
 return {boek,vrij,nieuw,los,verm,deel,rest,dec,stand:()=>({S:String(S),T:String(T),L:String(piek),W:String(maxW),levend:String(L)})};
}

function ratioProef(B,tellers,noemers,grenzen){
 if(typeof B!=="string"||B.length<1||B.length>6000||!Array.isArray(tellers)||!Array.isArray(noemers)||tellers.length!==noemers.length||tellers.length>32)throw Error("vorm");
 // Invoer is reeds aanwezig; reserveer de logische tekst- en verwijzingsvoorraad.
 const m=maakMeter(grenzen),invoer=128n+16n*BigInt(B.length)+256n*BigInt(tellers.length);
 m.boek(1n,1n,invoer);
 const klein=x=>{m.boek(1n,32n,0n);if(!Number.isInteger(x)||x<1||x>3692)throw Error("factor");return m.nieuw(12n,()=>BigInt(x),1n,12n)};
 let a=m.dec(B),d=m.nieuw(1n,()=>1n,1n,1n);
 for(let i=0;i<tellers.length;i++){
  m.boek(1n,32n,0n);
  let x=klein(tellers[i]),y=klein(noemers[i]);
  let p=m.verm(a,x);m.los(a);m.los(x);a=p;
  let q=m.verm(d,y);m.los(d);m.los(y);d=q;
 }
 let r=m.rest(a,d);m.boek(1n,r.w,0n);if(r.v!==0n)throw Error("niet integraal");m.los(r);
 let q=m.deel(a,d);m.los(a);m.los(d);
 // Conservatieve uitvoerbuffer vóór decimale conversie; geen V8-heapmeting.
 const uit=16n*(q.w+1n);m.boek(1n,q.w*q.w,uit);const waarde=q.v.toString(10);m.los(q);m.vrij(uit);m.vrij(invoer);
 return {waarde,metrics:m.stand(),numeric_witness:null};
}

function zelfproef(){
 const ruim={S:550000000000n,T:65000000000000000000000n,L:1000000000n,W:85722n};
 let gelijk=0,weigeringen=0,nietIntegraal=0;
 for(let n=0;n<=32;n++)for(let k=1;k<=12;k++){
  const t=Array.from({length:n},(_,i)=>1+(i*37+k*11)%3692),d=Array.from({length:n},(_,i)=>1+(i*19+k*7)%3692);
  const B=d.reduce((a,b)=>a*BigInt(b),BigInt(k));const verwacht=t.reduce((a,b)=>a*BigInt(b),BigInt(k)).toString();
  const r=ratioProef(B.toString(),t,d,ruim);if(r.waarde!==verwacht||r.metrics.levend!=="0")throw Error("differentieel");
  const exact=Object.fromEntries(["S","T","L","W"].map(x=>[x,BigInt(r.metrics[x])]));
  if(ratioProef(B.toString(),t,d,exact).waarde!==verwacht)throw Error("exact");
  gelijk++;
  for(const x of Object.keys(exact)){try{ratioProef(B.toString(),t,d,{...exact,[x]:exact[x]-1n});throw Error("geen weigering")}catch(e){if(e.metric!==x||BigInt(e.spent)+BigInt(e.next)<=exact[x]-1n||e.numeric_witness!==null)throw e;weigeringen++}}
 }
 try{ratioProef("1",[1],[2],ruim);throw Error("geen integriteitsweigering")}catch(e){if(e.message!=="niet integraal")throw e;nietIntegraal++}
 return {gelijk,weigeringen,nietIntegraal};
}
export {ratioProef,zelfproef};
