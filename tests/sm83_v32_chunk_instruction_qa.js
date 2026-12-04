'use strict';
// Source-semantic QA only; not RGBDS/PyBoy or real lease execution.
function qa(source) {
  const check=(x,m)=>{if(!x)throw Error(m)};
  const routines={};let name;
  for(let line of source.split(/\r?\n/)){line=line.split(";")[0].trim().toLowerCase();if(!line||line.startsWith("section"))continue;if(/^v32(add|sub)chunk::$/.test(line)){name=line.slice(0,-2);routines[name]=[];continue}check(name,"unexpected source "+line);routines[name].push(line);}
  function exec(kind,mem,h,d,n,carry) {
    const code=routines["v32"+kind+"chunk"];check(code&&n>=1&&n<=256,"ABI");let a=0,b=n&255,c=0,z=false,pc=0,t=0;let limit=16*n+4;
    while(limit-->0){let op=code[pc++];let v;
      switch(op){
        case ".loop:":break;
        case "ld a, [de]":a=mem[d];t+=8;break;
        case "adc a, [hl]":v=a+mem[h]+carry;a=v&255;carry=+(v>255);z=a===0;t+=8;break;
        case "ld [hli], a":mem[h++]=a;t+=8;break;
        case "inc de":d++;t+=8;break;
        case "dec b":b=(b-1)&255;z=b===0;t+=4;break;
        case "jr nz, .loop":if(!z){pc=code.indexOf(".loop:");t+=12}else t+=8;break;
        case "ld c, a":c=a;t+=4;break;
        case "ld a, [hl]":a=mem[h];t+=8;break;
        case "sbc a, c":v=a-c-carry;carry=+(v<0);a=v&255;z=a===0;t+=4;break;
        case "ret":return {h,d,b,carry,t:t+16};
        default:throw Error("unsupported opcode "+op);
      }
    }throw Error("instruction watchdog");
  }
  const big=x=>{let r=0n;for(let i=x.length-1;i>=0;i--)r=r*256n+BigInt(x[i]);return r};
  const expected=(kind,x,y,c)=>{const m=1n<<BigInt(8*x.length);const v=big(x)+(kind==="add"?1n:-1n)*(big(y)+BigInt(c));return {v:(v%m+m)%m,c:+(v<0n||v>=m)}};
  let rng=0x19283746;const rand=()=>{rng^=rng<<13;rng^=rng>>>17;rng^=rng<<5;return rng&255};
  function data(n,pattern){return Uint8Array.from({length:n},(_,i)=>pattern===0?0:pattern===1?255:pattern===2?(i&1?255:0):rand());}
  let contiguous=0,segmented=0,maxChunks=0;
  for(const kind of ["add","sub"])for(const n of [1,2,3,4,7,15,16,31,32,63,64,127,128,255,256])for(let p=0;p<8;p++)for(const c of [0,1])for(const alias of [false,true]){
    const h=2,d=alias?h:n+5,mem=new Uint8Array(2*n+10).fill(0xA7);
    mem.set(data(n,p%4),h);if(!alias)mem.set(data(n,(p+1)%4),d);
    const before=mem.slice(),e=expected(kind,mem.slice(h,h+n),mem.slice(d,d+n),c),r=exec(kind,mem,h,d,n,c);
    check(big(mem.slice(h,h+n))===e.v&&r.carry===e.c,"contiguous oracle");check(r.h===h+n&&r.d===d+n&&r.b===0&&r.t===(kind==="add"?48:56)*n+12,"ABI/cycles");
    for(let i=0;i<mem.length;i++)if(i<h||i>=h+n)check(mem[i]===before[i],"guard/source changed");contiguous++;
  }
  // Model caller-side staging and differently aligned segment limits; no claim of
  // actual SRAM controller, owner/lease code, assembled ROM or hardware timing.
  for(const kind of ["add","sub"])for(const n of [257,511,512,513,1025,4096,8193])for(const [doff,soff] of [[0,0],[255,1],[8191,8190],[8065,8127]])for(let p=0;p<4;p++)for(const cin of [0,1]){
    const x=data(n,p),y=data(n,(p+1)%4),origY=y.slice(),e=expected(kind,x,y,cin);let off=0,carry=cin,chunks=0,t=0;
    while(off<n){const len=Math.min(n-off,256,8192-((doff+off)%8192),8192-((soff+off)%8192));check(len>0,"split");const mem=new Uint8Array(2*len+4).fill(0xD3);mem.set(x.subarray(off,off+len),1);mem.set(y.subarray(off,off+len),len+3);const before=mem.slice();const r=exec(kind,mem,1,len+3,len,carry);x.set(mem.subarray(1,len+1),off);for(let i=0;i<mem.length;i++)if(i<1||i>=len+1)check(mem[i]===before[i],"staging/guard");carry=r.carry;off+=len;chunks++;t+=r.t;}
    check(big(x)===e.v&&carry===e.c,"multi-chunk oracle");check(y.every((v,i)=>v===origY[i]),"source changed");check(t===(kind==="add"?48:56)*n+12*chunks,"chunk cycles");maxChunks=Math.max(maxChunks,chunks);segmented++;
  }
  return {contiguous,segmented,maxChunks,assembly:"source interpreter only",bankLease:"NOT_EXECUTED"};
}
const fs=require('node:fs');
const path=require('node:path');
const result=qa(fs.readFileSync(path.join(__dirname,'../src/runtime/v32_byte_suffix_chunk.asm'),'utf8'));
console.log('HOST_V32_CHUNK_INSTRUCTION_QA=PASS '+JSON.stringify(result));
