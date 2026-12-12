function ensaio49() {
  // Investigação isolada: não é a implementação Object Pascal nem a aceitação.
  const limite=200000;
  function exigir(ok,msg){if(!ok)throw Error(msg)}
  function investigar(l) {
    const k=l.length, bases=l.map(x=>x+1), s=[1];
    for(let i=1;i<k;i++)s.push(s[i-1]*bases[i-1]);
    const tamanho=s[k-1]*bases[k-1];
    exigir(Number.isSafeInteger(tamanho)&&tamanho<=limite,"Limite de estados");
    const estado=p=>bases.map((b,i)=>Math.floor(p/s[i])%b);
    function permitido(x,i){
      return x[i]<l[i]&&(i===0||((x[i]!==0||x[i-1]>0)&&(x[i]!==l[i]-1||x[i-1]===l[i-1])));
    }
    const d=Array(tamanho).fill(0n);d[tamanho-1]=1n;
    for(let p=tamanho-2;p>=0;p--){
      const x=estado(p);for(let i=0;i<k;i++)if(permitido(x,i))d[p]+=d[p+s[i]];
    }
    // Verificação por propagação anterior em estados com ordens de abertura e fecho válidas.
    const f=Array(tamanho).fill(0n);f[0]=1n;
    function valido(x){for(let i=1;i<k;i++){if(x[i]>0&&x[i-1]===0)return false;if(x[i]===l[i]&&x[i-1]!==l[i-1])return false}return true}
    for(let p=1;p<tamanho;p++){
      const x=estado(p);if(!valido(x))continue;
      for(let i=0;i<k;i++)if(x[i]>0){x[i]--;if(valido(x))f[p]+=f[p-s[i]];x[i]++}
    }
    exigir(d[0]===f[tamanho-1],"Contagem anterior diverge");
    function unrank(r){
      exigir(r>=1n&&r<=d[0],"Rank inválido");let p=0,v=[];
      while(p<tamanho-1){const x=estado(p);let escolhido=false;
        for(let i=0;i<k;i++)if(permitido(x,i)){const q=p+s[i],n=d[q];if(r>n)r-=n;else{v.push(i+1);p=q;escolhido=true;break}}
        exigir(escolhido,"Unrank sem continuação");
      }return v;
    }
    function rank(v){
      let p=0,r=1n;
      for(const j of v){const i=j-1,x=estado(p);exigir(permitido(x,i),"Tecedura inválida");
        for(let a=0;a<i;a++)if(permitido(x,a))r+=d[p+s[a]];
        p+=s[i];
      }exigir(p===tamanho-1,"Tecedura incompleta");return r;
    }
    const ranks=[1n,(d[0]+1n)/2n,d[0]];if(d[0]>2n**64n)ranks.push(2n**64n+1n);
    for(const r of ranks)exigir(rank(unrank(r))===r,"Rank inverso diverge");
    for(const r of [0n,d[0]+1n]){let recusado=false;try{unrank(r)}catch{recusado=true}exigir(recusado,"Rank indevido aceite")}
    let enumerados=0, legais=0;
    if(l.join(",")==="4,4,4"){
      // Enumeração integral de multiconjuntos, sem poda pelas duas ordens.
      const v=[],rem=l.slice();
      function listar(){if(v.length===12){enumerados++;const pri=l.map((_,i)=>v.indexOf(i+1)),ult=l.map((_,i)=>v.lastIndexOf(i+1));if(pri.every((x,i)=>!i||x>pri[i-1])&&ult.every((x,i)=>!i||x>ult[i-1])){legais++;exigir(unrank(BigInt(legais)).join(",")===v.join(","),"Enumeração diverge")};return}for(let i=0;i<3;i++)if(rem[i]){rem[i]--;v.push(i+1);listar();v.pop();rem[i]++}}
      listar();exigir(BigInt(legais)===d[0],"Cardinalidade enumerada diverge");
    }
    return {comprimentos:l,celulas:tamanho,contagem:String(d[0]),ranks:ranks.map(String),enumerados,legais,recusas:2};
  }
  return {limite_celulas:limite,casos:[investigar([4,4,4]),investigar([6,123,123])],limite_inferior_perfil_47x6:String(5n**47n),conclusao:"QA local exato; domínio integral não demonstrado"};
}
console.log(JSON.stringify(ensaio49(),null,2));
