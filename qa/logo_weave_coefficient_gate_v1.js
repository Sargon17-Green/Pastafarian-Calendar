'use strict';
// PC-BRANCH-LOGO-IDO | Konservar la binomiali di la neapertita etiketi.
// La reala testo traktas FP_V kom konocata trairo nur por kontrolar
// la koeficienti. Nula pretendo pri nova desrango o retro-rango.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
const [mode,dir,kind]=process.argv.slice(2);
assert(/^[a-zA-Z0-9_-]+$/.test(dir)&&['mikra','reala'].includes(kind));
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
function exact(p,h){const data=fs.readFileSync(p,'utf8');assert.equal(sha(data),h);return data;}
exact('qa/logo_weave_coefficient_v1.logo','2fc6e21e88e34d296b6393539c240e52fca191eb7ddeca7395c90a4bc070aeaa');
const lib='load "qa/logo_weave_coefficient_v1.logo\n';
let src='',want='',counts={};
if(kind==='mikra'){
  const ref=exact('fhligo/walk.logo','87cfe000c88cdfdb62bea12d283bc249721987379ccfaa4efdddd38463c75b88');
  want=exact('fhligo/walk.log','8dcdb6ef7e11f094e1831410f170743b36cd02446003b0985c9420d662bf0cb4');
  exact('proof/bi-optimized.logo','3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
  const edits=[
    ['to qa.fj.walk ',lib+'to qa.fj.walk '],
    ['  localmake "rest :v\n','  localmake "rest :v\n  localmake "coeff qa.fc.start :v\n'],
    ['qa.fx.mul :w (qa.fw.bin :s :m)','qa.fx.mul :w (item (:o + 1) :coeff)'],
    ['make "gs qa.fj.lower :gs :rest :s','make "gs qa.fc.lower :gs :rest :s :coeff :o']
  ];
  src=ref;
  for(const [a,b] of edits){assert.equal(src.split(a).length,2);src=src.replace(a,b);}
  let back=src;for(const [a,b] of edits.reverse())back=back.replace(b,a);
  assert.equal(back,ref);counts={checks:2145};
}else{
  exact(dir+'/bi-optimized.logo','3b495f61ba46544f5adde632b596df6d7972f24a17c5bfae9b30d1fc0a3067e7');
  const log=exact('fp/walk.log','9f2d481e88e04d74faa94e4fb16b21645546b6366401f851c9d674124334acc2');
  const diag=exact('wf/diagnostic.log','be98b8efee51d7c572c0576a709b86c723123b003eb4c362775aeeba4c3b804e');
  const v=diag.match(/^WX_ASK_LENGTHS (.+)$/m)[1].split(' ').map(Number);
  const p=log.match(/^FP_V (.+)$/m)[1].split(' ').map(Number);
  assert.equal(v.length,45);assert.equal(p.length,255);
  src='load "'+dir+'/bi-optimized.logo\nload "qa/logo_weave_factor_walk_v1.logo\n'+lib;
  src+=`to fc.trace :v :p
  localmake "coeff qa.fc.start :v
  localmake "o 0
  localmake "s 0
  localmake "i 0
  localmake "pos 0
  localmake "t 0
  localmake "m 0
  localmake "j 0
  repeat (count :v) [print (sentence [FC_INI] repcount (item repcount :coeff))]
  repeat (count :p) [
    make "pos repcount
    make "j item :pos :p
    if :s > 0 [print (sentence [FC_CHEFA] :pos (item (:o + 1) :coeff))]
    ifelse :j > :o [
      make "o (:o + 1)
      make "s (:s + (item :o :v) - 1)
    ] [
      make "i :o
      make "t :s
      repeat ((count :v) - :o) [
        make "i (:i + 1)
        make "m item :i :v
        setitem :i :coeff (qa.fc.previous (item :i :coeff) :t :m)
        print (sentence [FC_POS] :pos :i (item :i :coeff))
        make "t (:t + :m - 1)
      ]
      make "s (:s - 1)
    ]
  ]
  print (sentence [FC_FIN] :o :s)
end
`;
  src+='fc.trace ['+v.join(' ')+'] ['+p.join(' ')+']\nbye\n';
  function bi(n){
    const a=[];assert(n>0n);
    while(n){a.push(n%10000n);n/=10000n;}
    return '1 ['+a.join(' ')+']';
  }
  function bin(s,m){
    let x=1n;
    for(let i=1;i<=m-2;i++)x=x*BigInt(s+i)/BigInt(i);
    return bi(x);
  }
  const d=[0];for(const m of v)d.push(d.at(-1)+m-1);
  let old=0,initial=0,updates=0,heads=0,o=0;
  v.forEach((m,j)=>{
    initial+=Math.min(d[j],m-2);
    want+='FC_INI '+(j+1)+' '+bin(d[j],m)+'\n';
  });
  p.forEach((j,i)=>{
    assert(j>=1&&j<=o+1&&o<v.length);
    const used=i-o;
    if(d[o]>used){
      old+=Math.min(d[o]-used,v[o]-2);heads++;
      want+='FC_CHEFA '+(i+1)+' '+bin(d[o]-used,v[o])+'\n';
    }
    if(j===o+1){o++;return;}
    assert(d[o]>used);
    for(let h=o;h<v.length;h++){
      old+=Math.min(d[h]-used,v[h]-2);updates++;
      want+='FC_POS '+(i+1)+' '+(h+1)+' '+bin(d[h]-used-1,v[h])+'\n';
    }
  });
  assert.equal(o,45);assert.equal(updates,1174);assert.equal(heads,254);
  want+='FC_FIN 45 3989\n';
  counts={coefficients:v.length,heads,updates,oldRatios:old,newRatios:initial+updates};
}
if(mode==='preti')fs.writeFileSync(dir+'/walk.logo',src,{flag:'wx'});
else{
  assert.equal(mode,'kontrolo');
  exact(dir+'/walk.logo',sha(src));exact(dir+'/walk.log',sha(want));
  const m=JSON.parse(fs.readFileSync(dir+'/walk.json','utf8'));
  assert(m.code===0&&m.cpu>0&&m.wall>0&&m.wall<=180&&m.va===2147483648&&m.rss>0&&m.rss<2097152);
  console.log(JSON.stringify({kind,counts,metrics:m,driver:sha(src),log:sha(want)}));
  console.log('FC_KOEFICIENTI_PASIS');
}
