'use strict';
// PC-BRANCH-LOGO-IDO. QA di rango/desrango; ne produkta kodo.
// Rangoj komencas ye 1; etiketi komencas ye 0. Du ordini obliganta.
// La extrema vorti esas konstruktita sen kalkular omna bloki.
// Por interna rango la nombri di restanta vorti esas exakta, ma la tempo
// por granda vektoro ne esas ankore qualifikita.
const {countResidual}=require('./logo_weave_residual_rolling_count_v1.js');
const ANCHOR=[115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,97,115,96,107,61,106,115,119,39,84,103,115,107,55,119,97,50,122,110,81,54,101,83,88,40,25,77,98,122,105];
function check(v){if(!Array.isArray(v)||!v.length||v.some(x=>!Number.isInteger(x)||x<1))throw Error('vektoro nevalida');}
function choices(r,o){const c=r.findIndex(x=>x>0);return r.map((n,j)=>j).filter(j=>r[j]>0&&j<=o&&(r[j]>1||j===c));}
function move(r,o,j){r[j]--;return Math.max(o,j+1);}
function extreme(v,last){check(v);const r=v.slice(),w=[];let o=0;while(w.length<v.reduce((a,b)=>a+b,0)){const cs=choices(r,o),j=last?cs[cs.length-1]:cs[0];w.push(j);o=move(r,o,j);}return w;}
function valid(v,w){if(!Array.isArray(w)||w.length!==v.reduce((a,b)=>a+b,0))return false;const n=v.map(()=>0),f=v.map(()=>-1),l=v.map(()=>-1);for(let p=0;p<w.length;p++){const j=w[p];if(!Number.isInteger(j)||j<0||j>=v.length)return false;n[j]++;if(f[j]===-1)f[j]=p;l[j]=p;}return n.every((x,j)=>x===v[j]&&(j===0||(f[j]>f[j-1]&&l[j]>l[j-1])));}
function equal(a,b){return a.length===b.length&&a.every((x,i)=>x===b[i]);}
function rank(v,w){check(v);if(!valid(v,w))throw Error('vorto nevalida');if(equal(w,extreme(v,false)))return 1n;if(equal(w,extreme(v,true)))return countResidual(v,0);const r=v.slice();let o=0,q=1n;for(const actual of w){for(const j of choices(r,o)){if(j===actual)break;r[j]--;q+=countResidual(r,Math.max(o,j+1));r[j]++;}o=move(r,o,actual);}return q;}
function unrank(v,q){check(v);if(typeof q!=='bigint'||q<1n)throw Error('rango nevalida');const total=countResidual(v,0);if(q>total)throw Error('rango nevalida');if(q===1n)return extreme(v,false);if(q===total)return extreme(v,true);const r=v.slice(),w=[];let o=0;while(w.length<v.reduce((a,b)=>a+b,0)){const cs=choices(r,o);let found=false;for(const j of cs){r[j]--;const next=Math.max(o,j+1);const n=countResidual(r,next);if(q<=n){w.push(j);o=next;found=true;break;}q-=n;r[j]++;}if(!found)throw Error('bloko mankanta');}if(q!==1n)throw Error('rango restanta');return w;}
// Oraklo literala: enumeras omna permutaji di la multinsiemo;
// la kontrolo uzas nur la finita vorto, ne la regulo choices.
function literal(v){const r=v.slice(),w=[],out=[],L=v.reduce((a,b)=>a+b,0);function go(){if(w.length===L){if(valid(v,w))out.push(w.slice());return;}for(let j=0;j<r.length;j++)if(r[j]){r[j]--;w.push(j);go();w.pop();r[j]++;}}go();return out;}
function selftest(){let vectors=0,words=0,checks=0;function test(v){const list=literal(v);if(countResidual(v,0)!==BigInt(list.length))throw Error('nombro');checks++;for(let i=0;i<list.length;i++){const q=BigInt(i+1);if(rank(v,list[i])!==q||!equal(unrank(v,q),list[i]))throw Error('rango '+v+' '+q);checks+=2;words++;}for(const q of [0n,BigInt(list.length+1)]){let rejected=false;try{unrank(v,q);}catch{rejected=true;}if(!rejected)throw Error('rango ne rejeita');checks++;}vectors++;}function gen(v,k,m){if(k===0){test(v);return;}for(let i=1;i<=m;i++)gen([...v,i],k-1,m);}for(let k=1;k<=3;k++)gen([],k,3);gen([],4,2);test([3,3]);return {vectors,words,checks};}
function anchorTest(){const v=ANCHOR.slice();if(v.length!==45||v.reduce((a,b)=>a+b,0)!==4244)throw Error('ankro');const total=countResidual(v,0);const lo=extreme(v,false),hi=extreme(v,true);if(!valid(v,lo)||!valid(v,hi)||equal(lo,hi)||rank(v,lo)!==1n||rank(v,hi)!==total||!equal(unrank(v,1n),lo)||!equal(unrank(v,total),hi))throw Error('extremi');const r=v.slice();r[0]--;if(countResidual(r,1)!==total)throw Error('unesma simbolo');let sum=0n;for(const j of choices(r,1)){r[j]--;sum+=countResidual(r,Math.max(1,j+1));r[j]++;}if(sum!==total)throw Error('partiso');return {K:v.length,L:4244,digits:total.toString().length,first:lo.slice(0,8),last:hi.slice(0,8),partition:true,total:total.toString()};}
if(require.main===module){console.log(JSON.stringify(selftest()));if(process.argv.includes('--anchor'))console.log(JSON.stringify(anchorTest()));}
module.exports={rank,unrank,valid,literal,selftest,anchorTest};
