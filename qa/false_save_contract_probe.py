#!/usr/bin/env python3
"""قياس غير تعديلي لدالة الحفظ على القفل الجديد. لا اختيار لعقد الصفر."""
import hashlib, json, os, resource, signal, subprocess, sys, time, re
from pathlib import Path

PIN='09b43bec1afab26d2a9c42dedfd50d73063fa7d4'
BIN='a514687e12a8b400a678319b019edd59d98aa82ec3f41303ed67c3f2e78e2c0f'
LOCK={'src/bigint.false':'6f33aa5732ed20b5b783918b6910c83955684f531670ee7e692650ff588017f3',
      'src/monster_bootstrap.false':'71c50735f6476656317a89dc6f9c8e38e834b372523e7475a449364a0c6ef518',
      'test/normative_reference.false':'465e7b14224de68f8720aa62fabc26fcbff656e4f1861d59ffec9bf3a310ccf6'}
M=2**127-1
DOMAIN=[0,1,M-1,M,2*M,3*M,M+1]
LIMIT=2**31
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def record(x):
    n=max(1,(x.bit_length()+8)//9)
    return [int(x>0),n]+[x//(512**j)%512 for j in range(n)]


def emit(expr):
    return expr+'r:r;0<["PROBE_RANGE"0 0/]?r;0=["0"]?[r;0>][r;2/s:r;s;2*-0=["0"]?r;s;2*-1=["1"]?s;r:]#","'


def body(ref):
    # كل قراءة مطلقة تتم دون قيمة مؤقتة تحت العنوان.
    if ref:
        setup=['z;b:0a;!b;21o;!c:','0 22o;!v:']
        ops=['v;a;!b;30o;!', 'b;36o;!']
    else:
        setup=['z;b:0a;!b;19h;!!v:']
        ops=['v;a;!b;16h;!!', 'b;25h;!!']
    lines=setup+[emit(str(x)) for x in (0,1,511,512)]+['";"']
    for x in DOMAIN:
        raw=record(x)
        lines.append('z;x:'+''.join(str(u)+'a;!' for u in raw))
        for fn in ops:
            lines+=['z;b:x;a;!'+fn+'y:', 'y;1+g;!n:n;1<["PROBE_LEN"0 0/]?n;15>["PROBE_LEN"0 0/]?',
                    '0i:[n;2+i;>]['+emit('y;i;+g;!')+'i;1+i:]#";"']
            lines+=['x;'+str(i)+'+g;!'+str(v)+'=~["PROBE_INPUT"0 0/]?' for i,v in enumerate(raw)]
            lines+=['k;1_=~["PROBE_FRAME"0 0/]?','§z;=~["PROBE_DEPTH"0 0/]?']
    lines+=[emit('z;'),'"END"','[z;0>][%z;1-z:]#','§0=~["PROBE_STACK"0 0/]?']
    return ('\n'.join(lines)+'\n').encode()


def decode(buf):
    parts=buf.decode('ascii').split(';')
    assert len(parts)==16 and parts[-1].endswith(',END')
    def numbers(row):
        assert re.fullmatch(r'(?:[01]+,)+',row)
        v=[int(i[::-1],2) for i in row[:-1].split(',')]
        assert row==''.join(format(x,'b')[::-1]+',' for x in v)
        return v
    assert numbers(parts[0])==[0,1,511,512]
    heap,=numbers(parts[-1][:-3])
    assert heap>0
    vals=[]
    for p in parts[1:-1]:
        row=numbers(p)
        x=sum(v<<(9*i) for i,v in enumerate(row[2:]))
        assert row==record(x)
        vals.append(x)
    return vals,heap


def limits():
    resource.setrlimit(resource.RLIMIT_AS,(LIMIT,LIMIT))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))


def main():
    if not __debug__:
        raise RuntimeError('يلزم تفعيل التأكيدات')
    src,exe,dst=map(lambda v:Path(v).resolve(),sys.argv[1:])
    assert subprocess.check_output(['git','-C',str(src),'rev-parse','HEAD'],timeout=5).decode().strip()==PIN
    assert sha(exe.read_bytes())==BIN
    source={k:(src/k).read_bytes() for k in LOCK}
    assert {k:sha(v) for k,v in source.items()}==LOCK
    dst.mkdir(parents=True,exist_ok=False)
    runs={}
    for name,key in [('op25','src/monster_bootstrap.false'),('op36','test/normative_reference.false')]:
        program=source['src/bigint.false']+b'\n'+source[key]+b'\n'+body(name=='op36')
        path=dst/(name+'.false')
        path.write_bytes(program)
        start=time.monotonic()
        with subprocess.Popen([str(exe),'-e',path.name],cwd=dst,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                              preexec_fn=limits,start_new_session=True,env={'LC_ALL':'C.UTF-8'}) as p:
            try:
                out,err=p.communicate(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid,signal.SIGKILL)
                p.wait(timeout=5)
                raise
        seconds=time.monotonic()-start
        path.with_suffix('.stdout').write_bytes(out)
        path.with_suffix('.stderr').write_bytes(err)
        path.with_suffix('.exit').write_text(str(p.returncode)+'\n')
        assert p.returncode==0 and not err and seconds<=30,(name,out[-120:],err[:180])
        vals,heap=decode(out)
        assert vals[::2]==[x%M for x in DOMAIN]
        runs[name]=dict(program_sha256=sha(program),exit_code=p.returncode,seconds=seconds,heap=heap,
                        stdout_sha256=sha(out),stderr_sha256=sha(err),values=vals[1::2],modulo=vals[::2])
    rows=[dict(input=str(x),regular_mod=str(x%M),appendix=str(1+(x-1)%M),branch=str(0 if x==0 else 1+(x-1)%M),
               op25=str(runs['op25']['values'][i]),op36=str(runs['op36']['values'][i])) for i,x in enumerate(DOMAIN)]
    for values in runs.values():
        del values['values'],values['modulo']
    receipt=dict(project_id='PC-BRANCH-FALSE-ARABIC',source_pin=PIN,sources=LOCK,runtime_sha256=BIN,
                 runtime_pin='eb3135565a8670cced3f6bbca4dbf7b014c45634',probe_sha256=sha(Path(__file__).read_bytes()),
                 address_space_limit=LIMIT,timeout_seconds=30,native_local=True,ci=False,stage_acceptance=False,
                 runs=runs,rows=rows)
    (dst/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    print(rows)


if __name__=='__main__':
    main()
