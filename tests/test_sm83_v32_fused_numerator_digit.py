#!/usr/bin/env python3
"""ፍትነተ ብዜት ወfused numerator digit፤ አኮ ሙሉ count።"""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import time
from pyboy import PyBoy
from test_rom import check_header
from test_sm83_v32_resource_trace import calibration, graph, stack_bound, symbols

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/v32_fused_numerator_digit_qa'
SOURCES = ['tests/v32_fused_numerator_digit_qa.asm',
    'src/runtime/v32_fused_numerator_digit.asm',
    'tests/test_sm83_v32_fused_numerator_digit.py',
    'tests/test_sm83_v32_resource_trace.py', 'tests/test_rom.py']


def check(value, token):
    if not value: raise AssertionError(token)


def source_sha():
    return os.environ.get('GITHUB_SHA') or subprocess.check_output(
        ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()


def hashes():
    return {s:sha256((ROOT/s).read_bytes()).hexdigest() for s in SOURCES}


def build(rgbds):
    if OUT.exists(): OUT.rename(OUT.with_name(OUT.name+'_previous_'+str(time.time_ns())))
    OUT.mkdir(parents=True)
    stem=str(OUT.relative_to(ROOT)/'qa')
    commands=[['rgbasm','-Wall','-Werror','-o',stem+'.o',SOURCES[0]],
        ['rgblink','-n',stem+'.sym','-m',stem+'.map','-o',stem+'.gb',stem+'.o'],
        ['rgbfix','-v','-p','0','-m','0x1a','-r','0x04','-t','V32-FUSED-DIGIT',stem+'.gb']]
    log=''
    if rgbds or shutil.which('rgbasm'):
        for cmd in commands:
            if rgbds: cmd[0]=str(Path(rgbds).resolve()/cmd[0])
            p=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True,timeout=60)
            log+=p.stdout+p.stderr;(OUT/'rgbds.log').write_text(log)
            check(p.returncode==0,'E_BUILD')
    else:
        p=subprocess.run(['docker','run','--rm','--memory','256m','--cpus','1','--pids-limit','64',
            '--user',f'{os.getuid()}:{os.getgid()}','--mount',f'type=bind,src={ROOT},dst=/work',
            '-w','/work','ghcr.io/gbdev/rgbds:v1.0.4','sh','-c',
            ' && '.join(' '.join(c) for c in commands)],cwd=ROOT,text=True,capture_output=True,timeout=180)
        (OUT/'rgbds.log').write_text(p.stdout+p.stderr);check(p.returncode==0,'E_BUILD')
    receipt={'sourceSHA':source_sha(),'sourceSHA256':hashes(),
        'products':{n:sha256((OUT/n).read_bytes()).hexdigest() for n in ('qa.gb','qa.map','qa.sym')}}
    (OUT/'BUILD.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('V32_FUSED_DIGIT_BUILD=PASS',flush=True)


def run(wall):
    start=time.monotonic();receipt=json.loads((OUT/'BUILD.json').read_text())
    check(receipt['sourceSHA']==source_sha() and receipt['sourceSHA256']==hashes(),'E_BUILD_SOURCE')
    for n,h in receipt['products'].items():check(sha256((OUT/n).read_bytes()).hexdigest()==h,'E_PRODUCT')
    rom=(OUT/'qa.gb').read_bytes();check_header(rom);sym=symbols(OUT/'qa.sym');at=lambda n:sym[n][1]
    proofs={}
    for key in ('Multiply','Fused','Unit'):
        g=graph(rom,at('Before'+key));g[at('After'+key)]=(0x76,[])
        proofs[key]=stack_bound(g,at('Before'+key))
    cals=[calibration(rom,False),calibration(rom,True)]
    table=rom[at('V32QSLo'):at('V32QSHi')]+rom[at('V32QSHi'):at('V32QSTablesEnd')]
    check(len(table)==1024 and all(table[i]+256*table[512+i]==i*i//4 for i in range(512)),'E_TABLE')
    emu=PyBoy(str(OUT/'qa.gb'),window='null',cgb=False);emu.set_emulation_speed(0)
    get=lambda n,k:bytes(emu.memory[at(n):at(n)+k])
    def put(n,v):emu.memory[at(n):at(n)+len(v)]=v
    marks=[];clock=[-1,0];records=[];batches=[];units=[];max_depth=0
    def mark(which):
        t=emu._cycles();clock[1]=clock[1]+1 if t==clock[0] else 0;clock[0]=t
        if clock[1]>=32:os._exit(1)
        marks.append((which,t,emu.register_file.SP))
    try:
        for _ in range(1200):
            emu.tick(1,False,False)
            if get('wResult',1)==b'\1':break
        check(get('wResult',1)==b'\1','E_BOOT')
        for key in proofs:
            for when in ('Before','After'):emu.hook_register(0,at(when+key),mark,when+key)
        def execute(command,key):
            nonlocal max_depth
            check(time.monotonic()-start<wall,'E_WALL')
            marks.clear();emu.memory[0xDF00:0xDFFF]=[255]*255
            put('wResult',b'\0');put('wCommand',bytes([command]))
            for frames in range(1,9):
                emu.tick(1,False,False)
                if get('wResult',1)==b'\1':break
            check(get('wResult',1)==b'\1' and len(marks)==2,'E_COMPLETE')
            check(marks[0][0]=='Before'+key and marks[1][0]=='After'+key,'E_TRACE')
            check(marks[0][2]==marks[1][2]==emu.register_file.SP==0xDFFF,'E_SP')
            depth=max((0xDFFF-q for q in range(0xDF00,0xDFFF) if emu.memory[q]!=255),default=0)
            max_depth=max(max_depth,depth);check(depth<=proofs[key]['upperBoundBytes'],'E_STACK')
            return {'T':marks[1][1]-marks[0][1],'frames':frames,'stackBytes':depth}
        for x in range(256):
            put('wQAInput',bytes([x]));r=execute(1,'Multiply');raw=get('wQAOutput',512)
            check(raw==b''.join((x*y).to_bytes(2,'little') for y in range(256)),'E_EXHAUSTIVE')
            batches.append({'x':x,'sha256':sha256(raw).hexdigest(),**r})
        for x,y in [(0,0),(0,255),(255,0),(255,255),(127,128),(128,127),(128,128),(1,1)]:
            put('wQAInput',bytes([x,y]));r=execute(3,'Unit')
            check(int.from_bytes(get('wQAOutput',2),'little')==x*y,'E_UNIT')
            check(r['T']==24+152+(4 if x<y else 0),'E_QS_TIMING')
            units.append({'x':x,'y':y,'routineT':r['T']-24,**r})
        rng=random.Random(0xF032);cases=[]
        for c0,c1 in [(0,0),(1,1),(255,256),(65535,65536),(16777215,16777216),(33554431,33554431)]:
            for lift in [-67108863,-1,0,1,67108863]:
                for carry in [-134217727,-1,0,1,134217727]:
                    for x,y,m in [(0,0,0),(255,255,255),(1,254,127)]:cases.append((x,y,m,c0,c1,lift,carry))
        for _ in range(512):
            cases.append((rng.randrange(256),rng.randrange(256),rng.randrange(256),
                rng.randrange(1<<25),rng.randrange(1<<25),rng.randrange(-(1<<26)+1,1<<26),
                rng.randrange(-(1<<27)+1,1<<27)))
        for x,y,m,c0,c1,lift,carry in cases:
            data=bytes([x,y,m])+c0.to_bytes(4,'little')+c1.to_bytes(4,'little')+lift.to_bytes(4,'little',signed=True)+carry.to_bytes(4,'little',signed=True)
            put('wV32FDX',data);r=execute(2,'Fused')
            s=carry+c0*x+c1*y+lift*m;digit=s%256;nextcarry=s//256
            check(get('wV32FDX',15)==data[:15],'E_INPUT')
            check(get('wV32FDDigit',1)==bytes([digit]) and int.from_bytes(get('wV32FDCarry',4),'little',signed=True)==nextcarry,'E_FUSED')
            check(int.from_bytes(get('wV32FDTotal',5),'little',signed=True)==s,'E_TOTAL')
            records.append({'x':x,'y':y,'mask':m,'c0':c0,'c1':c1,'lift':lift,'carry':carry,
                'digit':digit,'nextCarry':nextcarry,**r})
        report={'schema':'sm83-v32-fused-numerator-digit-v1','projectID':'PC-BRANCH-SM83-ASSEMBLY-GEEZ',
            'sourceSHA':source_sha(),'sourceSHA256':hashes(),'workingTreeModified':bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True)),
            'result':'PASS','pyboy':version('pyboy'),'multiplyPairs':65536,'fusedCases':len(records),
            'quarterSquareRoutineT':[152,156],'maxFusedT':max(r['T'] for r in records),
            'codeBytes':at('V32FDCodeEnd')-at('V32QSMul8'),'tableBytes':1024,
            'stateBytes':at('wV32FDStateEnd')-at('wV32FDX'),'stackProof':proofs,
            'stackHighWaterBytes':max_depth,'calibration':cals,'units':units,'batches':batches,'records':records,
            'romSHA256':receipt['products']['qa.gb'],'nativeQuotientExecuted':False,'nativeFullCountExecuted':False}
        (OUT/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
        for s in SOURCES:shutil.copyfile(ROOT/s,OUT/Path(s).name)
        (OUT/'SOURCE_SHA').write_text(source_sha()+'\n')
        names=['BUILD.json','RESULT.json','SOURCE_SHA','qa.gb','qa.map','qa.sym','rgbds.log']+[Path(s).name for s in SOURCES]
        (OUT/'SHA256SUMS').write_text(''.join(sha256((OUT/n).read_bytes()).hexdigest()+'  '+n+'\n' for n in names))
        print('V32_FUSED_DIGIT=PASS '+json.dumps({k:report[k] for k in ('multiplyPairs','fusedCases','maxFusedT','codeBytes','tableBytes','stateBytes','stackHighWaterBytes','romSHA256')}),flush=True)
    finally:emu.stop(save=False)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--build',action='store_true');p.add_argument('--rgbds-dir');p.add_argument('--wall-seconds',type=int,default=120);a=p.parse_args()
    try:
        if a.build:build(a.rgbds_dir)
        else:run(a.wall_seconds)
    except Exception as e:
        OUT.mkdir(parents=True,exist_ok=True);(OUT/'FAIL.json').write_text(json.dumps({'result':'FAIL','error':str(e)})+'\n');raise
