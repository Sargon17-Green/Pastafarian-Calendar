#!/usr/bin/env node
// Host-only arena segment planning; based on createArena at 18a69258.
// Offsets are owner-relative; exclude rank and published output. No lease/timing proof.
function suite(){
const B=8192,ok=(x,m)=>{if(!x)throw Error(m)};
function arena(r,o){let end=0;const rows=[[41,0,r],[41,2*r,B-2*r],[42,o,B-o],...Array.from({length:11},(_,i)=>[43,i*B,B])].filter(x=>x[2]>0).map(([owner,offset,n])=>{const start=end;end+=n;return {owner,offset,n,start}});return {rows,capacity:end}}
function locate(a,p){ok(Number.isInteger(p)&&p>=0&&p<a.capacity,"cursor");const s=a.rows.find(x=>p>=x.start&&p<x.start+x.n);const d=p-s.start;return {owner:s.owner,offset:s.offset+d,remain:s.n-d}}
function plan(a,s,d,n){ok([s,d,n].every(Number.isInteger)&&s>=0&&d>=0&&n>=0&&s+n<=a.capacity&&d+n<=a.capacity,"range");ok(s===d||s+n<=d||d+n<=s||n===0,"overlap");const out=[];while(n){const x=locate(a,s),y=locate(a,d),k=Math.min(n,256,x.remain,y.remain,B-x.offset%B,B-y.offset%B);ok(k>0,"progress");out.push([x.owner,x.offset,y.owner,y.offset,k]);s+=k;d+=k;n-=k}return out}
function oracle(r,o){const out=[];for(const [owner,count] of [[41,B],[42,B],[43,11*B]])for(let i=0;i<count;i++){if(owner===41&&i>=r&&i<2*r||owner===42&&i<o)continue;out.push(owner*131072+i)}return out}
const key=(owner,offset)=>owner*131072+offset;
let addresses=0,plans=0,chunks=0,rejects=0,maxChunks=0;
let seed=0x8a69258;function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed}
for(const [r,o] of [[0,0],[1,1],[2809,3183],[2573,3095],[3769,4176],[4028,4334],[4096,8192],[4096,0],[0,8192]]){
const a=arena(r,o),ref=oracle(r,o);ok(a.capacity===ref.length&&a.capacity===13*B-r-o,"capacity");
for(let p=0;p<ref.length;p++){const x=locate(a,p);ok(key(x.owner,x.offset)===ref[p],"address");addresses++}
const edges=[0,a.capacity,...a.rows.flatMap(s=>[s.start,s.start+s.n])],cases=[[0,0,a.capacity],[0,0,0]];
for(const e of edges)for(const delta of [-257,-256,-1,0,1]){const p=e+delta;if(p>=0&&p<a.capacity){const n=Math.min(513,a.capacity-p);cases.push([p,p,n]);if(p>=n)cases.push([0,p,n])}}
for(let i=0;i<100;i++){const n=1+rnd()%1024,s=rnd()%(a.capacity-n+1),d=rnd()%(a.capacity-n+1);if(s===d||s+n<=d||d+n<=s)cases.push([s,d,n])}
for(const [s,d,n] of cases){const q=plan(a,s,d,n);let p=0;for(const [so,sx,doo,dx,k] of q){ok(k>=1&&k<=256&&sx%B+k<=B&&dx%B+k<=B,"chunk bound");for(let i=0;i<k;i++)ok(key(so,sx+i)===ref[s+p+i]&&key(doo,dx+i)===ref[d+p+i],"chunk mapping");p+=k}ok(p===n,"coverage");plans++;chunks+=q.length;maxChunks=Math.max(maxChunks,q.length)}
for(const bad of [[-1,0,1],[0,a.capacity,1],[0,1,2],[0,0,-1],[0,0,a.capacity+1]]){let rejected=false;try{plan(a,...bad)}catch{rejected=true}ok(rejected,"invalid accepted");rejects++}
}
return {addresses,plans,chunks,rejects,maxChunks,layouts:9,native:"NOT_EXECUTED"};
}
console.log('HOST_V32_ARENA_SEGMENT_PLAN=PASS '+JSON.stringify(suite()));
