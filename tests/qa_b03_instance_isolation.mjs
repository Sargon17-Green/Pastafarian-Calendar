// QA-only B03. No production ABI or normative calendar claims.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';

const MASK=(1n<<30n)-1n, BASE=1n<<30n;
const ANCHOR=-15055671n, DIGITS=128, TARGET_RADIUS=10000n;
const decoder=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true});
const sha=x=>createHash('sha256').update(x).digest('hex');
const emit=(name,detail={})=>console.log(JSON.stringify({name,...detail}));
class Rejection extends Error {
  constructor(status){super(status);this.status=status;}
}
function parseDay(s){
  if(typeof s!=='string'||!/^[1-9][0-9]*$/u.test(s)||s.endsWith('\n')||s.endsWith('\r'))
    throw new Rejection('invalid input');
  if(s.length>DIGITS)throw new Rejection('resource limit');
  return BigInt(s);
}
function offset(n){return n%2n===0n?-(n/2n):(n-1n)/2n;}
function limbs(n){
  const sign=n<0n?-1:n>0n?1:0, a=[];
  for(let m=n<0n?-n:n;m;m>>=30n)a.push(Number(m&MASK));
  return {sign,a};
}
function bytes(e,p,n){
  assert(Number.isInteger(p)&&p>0&&Number.isInteger(n)&&n>=0&&p+n<=e.memory.buffer.byteLength,'memory bounds');
  return new Uint8Array(e.memory.buffer,p,n);
}
function wideRead(e,p){
  const h=new DataView(bytes(e,p,12).buffer,p,12);
  const sign=h.getInt32(0,true),n=h.getUint32(4,true),cap=h.getUint32(8,true);
  assert([-1,0,1].includes(sign)&&cap>=n&&cap>=1&&cap<=1024,'wide header');
  assert.equal(sign===0,n===0,'zero normalization');
  const d=new DataView(bytes(e,p+12,cap*4).buffer,p+12,cap*4);
  let v=0n;
  for(let i=n-1;i>=0;i--){
    const x=d.getUint32(i*4,true);
    assert(x<Number(BASE)&&(i!==n-1||x!==0),'canonical limb');
    v=v*BASE+BigInt(x);
  }
  return BigInt(sign)*v;
}
function wideWrite(e,n){
  const {sign,a}=limbs(n),p=e.wide_day_new(Math.max(1,a.length));
  a.forEach((x,i)=>e.wide_day_set_limb(p,i,x));
  e.wide_day_set_header(p,sign,a.length);
  assert.equal(wideRead(e,p),n);
  return p;
}
function catalogName(e,kind,index){
  assert(Number.isInteger(index)&&index>=1&&index<=(kind==='cutlet'?17:47),'catalog index');
  const p=e['catalog_'+kind+'_ptr'](index);
  const b=bytes(e,p,64),end=b.indexOf(0);
  assert(end>0,'bounded NUL');
  const copy=Uint8Array.from(b.subarray(0,end));
  const s=decoder.decode(copy);
  assert.deepEqual(Buffer.from(s,'utf8'),Buffer.from(copy),'UTF8 roundtrip');
  return s;
}
function same(a,b){
  assert.deepEqual(a,b);
  for(const k of ['cutlet','month'])assert.deepEqual(Buffer.from(a[k]),Buffer.from(b[k]));
}
// Internal handles are branded by instance, not raw transferable i32s.
function handle(owner,p){return Object.freeze({owner,p});}
function owned(owner,h){assert(h&&h.owner===owner,'foreign instance handle');return h.p;}
function adapter(oracleModule,catalogModule){
  const e=new WebAssembly.Instance(oracleModule).exports;
  const c=new WebAssembly.Instance(catalogModule).exports;
  const owner=Symbol('oracle owner'), retained=[];
  const verify=()=>{for(const x of retained)assert.deepEqual(Buffer.from(bytes(e,owned(owner,x.h),x.snapshot.length)),x.snapshot,'input object mutated');};
  function allocate(n){
    const p=wideWrite(e,n), h=handle(owner,p);
    const cap=new DataView(e.memory.buffer,p,12).getUint32(8,true);
    retained.push({h,snapshot:Buffer.from(bytes(e,p,12+cap*4))});
    return h;
  }
  function calculate(work,asked){
    let w,t;
    try{
      // Both lexical validations and explicit resource bounds precede any wasm mutation.
      const wid=parseDay(work),tid=parseDay(asked);
      w=offset(wid);t=offset(tid);
      if(t<ANCHOR-TARGET_RADIUS||t>ANCHOR+TARGET_RADIUS)throw new Rejection('resource limit');
    }catch(err){
      if(err instanceof Rejection)return Object.freeze({status:err.status});
      throw err;
    }
    try{
      const a=allocate(w),b=allocate(t);
      assert.notEqual(e.wide_calendar_date(owned(owner,a),owned(owner,b)),0);
      const year=wideRead(e,e.wide_calendar_result_year()).toString();
      // The actual oracle returns canonical IDs; resolve in a separate catalog memory.
      const cutlet=catalogName(c,'cutlet',e.wide_calendar_result_cutlet());
      const month=catalogName(c,'month',e.wide_calendar_result_month());
      const dc=e.wide_calendar_result_day_in_cutlet(),dm=e.wide_calendar_result_day_in_month();
      assert(dc>=1&&dc<=963&&dm>=1&&dm<=123,'ordinal bounds');
      verify();
      return Object.freeze({status:'success',result:Object.freeze({year,cutlet,day_in_cutlet:dc,month,day_in_month:dm})});
    }catch(err){
      // No partly populated date is returned. The harness treats this as failure.
      emit('internal_failure',{message:String(err)});
      return Object.freeze({status:'internal failure'});
    }
  }
  // All raw memory access stays in this QA closure.
  return {calculate,verify,digest:()=>[sha(new Uint8Array(e.memory.buffer)),sha(new Uint8Array(c.memory.buffer))],
    checkForeign(other){const h=other.testHandle();assert.throws(()=>owned(owner,h),/foreign instance handle/);},
    testHandle:()=>handle(owner,0), // opaque test token, never dereferenced
    codecTest(){
      for(const n of [0n,-1n,-(1n<<90n),1n<<90n,10n**120n])
        assert.equal(wideRead(e,wideWrite(e,n)),n);
      assert.equal(catalogName(c,'cutlet',3),'Riñón');
      assert.equal(catalogName(c,'month',28),'Nínive');
    }};
}
const [oraclePath,catalogPath]=process.argv.slice(2);
assert(oraclePath&&catalogPath,'usage: node tests/qa_b03_instance_isolation.mjs ORACLE.wasm CATALOG.wasm');
const oracle=new WebAssembly.Module(readFileSync(oraclePath)),catalog=new WebAssembly.Module(readFileSync(catalogPath));
for(const [id,o] of [['1',0n],['2',-1n],['3',1n],['4',-2n'],['5',2n],[(2n**100n+1n).toString(),2n**99n]])
  assert.equal(offset(parseDay(id)),o);
emit('ordered_day_codec_pass');
const A=['30111342','30111342'],B=['30111342','30111340'];
function fresh(){return adapter(oracle,catalog);}
function success(a,p,label){
  const r=a.calculate(...p);assert.equal(r.status,'success',label);
  assert(Object.isFrozen(r)&&Object.isFrozen(r.result));
  assert.deepEqual(Object.keys(r.result).sort(),['cutlet','day_in_cutlet','day_in_month','month','year']);
  emit(label,{input:p,result:r.result});return r.result;
}
let isolatedA=fresh();const a=success(isolatedA,A,'isolated_A');
assert.deepEqual(a,{year:'5000',cutlet:'Escorpión',day_in_cutlet:949,month:'Codo',day_in_month:54});
isolatedA=null;
let isolatedB=fresh();const b=success(isolatedB,B,'isolated_B');isolatedB=null;
const test=fresh(),other=fresh();
test.checkForeign(other);other.checkForeign(test);emit('foreign_handle_rejected');
other.codecTest();emit('signed_wide_and_UTF8_codec_pass');
const a1=success(test,A,'A1'),a1Copy=JSON.stringify(a1);
const b1=success(test,B,'B1');same(b1,b);same(a1,a);assert.equal(JSON.stringify(a1),a1Copy);test.verify();
const before=test.digest();
for(const invalid of ['0','-1','01','+1','1.0','1e2',' 1','1 ','١','1\0','1\n',1,null]){
  for(const pair of [[invalid,A[1]],[A[0],invalid]])
    assert.deepEqual(test.calculate(...pair),{status:'invalid input'});
}
assert.deepEqual(test.calculate('1'.repeat(DIGITS+1),A[1]),{status:'resource limit'});
assert.deepEqual(test.calculate(A[0],(2n**100n+1n).toString()),{status:'resource limit'});
assert.deepEqual(test.digest(),before,'invalid/resource request altered memory');test.verify();
assert.equal(JSON.stringify(a1),a1Copy);emit('invalid_resource_atomicity_pass');
const a2=success(test,A,'A2');same(a1,a2);same(a2,a);same(b1,b);
test.verify();emit('B03_QA_PASS',{scope:'oracle+catalog host isolation only',year_codec:'synthetic signed wide values; no full negative/zero-year calendar run',target_radius:String(TARGET_RADIUS),max_decimal_digits:DIGITS});
