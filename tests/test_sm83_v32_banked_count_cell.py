#!/usr/bin/env python3
"""ፍትነተ count cell በarena፤ አኮ ሙሉ Native V32።"""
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
import tempfile
from pyboy import PyBoy
from test_rom import check_header
from test_sm83_v32_resource_trace import calibration, graph, stack_bound, symbols

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/v32_banked_count_cell_qa"
SOURCES = ["tests/v32_banked_count_cell_qa.asm", "tests/test_sm83_v32_banked_count_cell.py",
           "tests/test_sm83_v32_resource_trace.py", "tests/test_rom.py", "tests/test_sm83_v32_count_cell_oracle.py"] + [
    "src/runtime/" + x + ".asm" for x in ("mbc5", "sram_lease", "sram_owner",
    "v32_arena_locate", "v32_arena_dispatch", "v32_banked_mersenne_div_small", "v32_byte_suffix_chunk", "v32_banked_mersenne_add", "v32_banked_mersenne_mul_small", "v32_banked_count_cell")]
OWNER_BANKS = {41: [3, 5], 42: [4, 6], 43: list(range(7, 16))}


def check(value, token):
    if not value:
        raise AssertionError(token)


def source_sha():
    return os.environ.get("GITHUB_SHA") or subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def source_hashes():
    return {s: sha256((ROOT / s).read_bytes()).hexdigest() for s in SOURCES}


def build(rgbds):
    if OUT.exists():
        OUT.rename(OUT.with_name(OUT.name + "_previous_" + str(time.time_ns())))
    OUT.mkdir(parents=True)
    stem = str(OUT.relative_to(ROOT) / "qa")
    commands = [["rgbasm", "-Wall", "-Werror", "-o", stem + ".o", SOURCES[0]],
                ["rgblink", "-n", stem + ".sym", "-m", stem + ".map", "-o", stem + ".gb", stem + ".o"],
                ["rgbfix", "-v", "-p", "0", "-m", "0x1a", "-r", "0x04", "-t", "V32-COUNT-CELL", stem + ".gb"]]
    if rgbds or shutil.which("rgbasm"):
        log = ""
        for c in commands:
            if rgbds:
                c[0] = str(Path(rgbds).resolve() / c[0])
            p = subprocess.run(c, cwd=ROOT, text=True, capture_output=True, timeout=60)
            log += p.stdout + p.stderr
            (OUT / "rgbds.log").write_text(log)
            check(p.returncode == 0, "E_BUILD")
    else:
        p = subprocess.run(["docker", "run", "--rm", "--memory", "256m", "--cpus", "1",
            "--pids-limit", "64", "--user", f"{os.getuid()}:{os.getgid()}", "--mount",
            f"type=bind,src={ROOT},dst=/work", "-w", "/work", "ghcr.io/gbdev/rgbds:v1.0.4",
            "sh", "-c", " && ".join(" ".join(c) for c in commands)],
            cwd=ROOT, text=True, capture_output=True, timeout=180)
        (OUT / "rgbds.log").write_text(p.stdout + p.stderr)
        check(p.returncode == 0, "E_BUILD")
    receipt = {"sourceSHA": source_sha(), "sourceSHA256": source_hashes(),
               "products": {n: sha256((OUT / n).read_bytes()).hexdigest() for n in ("qa.gb", "qa.map", "qa.sym")}}
    (OUT / "BUILD.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print("V32_BANKED_COUNT_CELL_BUILD=PASS", flush=True)


from test_sm83_v32_count_cell_oracle import suffix, enumerate_words, scaled_suffix, schedule_profile


def layouts():
    yield 'PLAIN', [(43, 0, 6000)], [0,1200,2400,3600,4800]
    yield 'BANK', [(41,8191,1200),(42,8191,1200),(43,8191,1200),(43,16383,1200),(43,24575,1200)], [0,1200,2400,3600,4800]
    sizes = [1,255,944,255,1,944,256,944,1,256,943,255,1,944]
    yield 'ROWS14', [(43,17+2048*i,n) for i,n in enumerate(sizes)], [0,1200,2400,3600,4800]
    yield 'CURSOR24', [(43,0,65536),(41,0,1200),(41,8191,1200),(42,0,1200),(42,8191,1200),(43,65536,1200)], [65536+i*1200 for i in range(5)]


def positions(rows, cursor, size):
    result = []
    for owner, offset, length in rows:
        if cursor >= length:
            cursor -= length
            continue
        n = min(size - len(result), length - cursor)
        for i in range(n):
            bank_index, address = divmod(offset + cursor + i, 8192)
            result.append((OWNER_BANKS[owner][bank_index], address))
        cursor = 0
        if len(result) == size: break
    check(len(result) == size and len(set(result)) == size, 'E_LAYOUT')
    return result


def calibrate_add_hl(template):
    totals=[]
    with tempfile.TemporaryDirectory(prefix='sm83-add-hl-') as tmp:
        for repetitions in (16,32):
            rom=bytearray(template)
            rom[0x100:0x104]=bytes.fromhex('00 c3 50 01')
            prefix=bytes.fromhex('f3 31 ff df 21 01 00')
            begin=0x150+len(prefix);end=begin+repetitions
            rom[0x150:end+4]=prefix+bytes([0x29])*repetitions+bytes.fromhex('00 00 18 fe')
            p=Path(tmp)/'qa.gb';p.write_bytes(rom)
            emu=PyBoy(str(p),window='null',cgb=False);emu.set_emulation_speed(0)
            marks={};clock=[-1,0]
            def mark(key):
                t=emu._cycles();clock[1]=clock[1]+1 if clock[0]==t else 0;clock[0]=t
                if clock[1]>=32:os._exit(1)
                marks.setdefault(key,t)
            try:
                emu.hook_register(0,begin,mark,0);emu.hook_register(0,end,mark,1)
                for _ in range(120):
                    emu.tick(1,False,False)
                    if 1 in marks:break
                check(1 in marks and marks[1]-marks[0]==8*repetitions,'E_ADD_HL_CALIBRATION')
                totals.append({'instructions':repetitions,'T':marks[1]-marks[0]})
            finally:emu.stop(save=False)
    return {'opcode':'29','instruction':'ADD HL,HL','T':8,'traces':totals}


def run(wall):
    start = time.monotonic()
    receipt = json.loads((OUT / 'BUILD.json').read_text())
    check(receipt['sourceSHA'] == source_sha() and receipt['sourceSHA256'] == source_hashes(), 'E_BUILD_SOURCE')
    for n,h in receipt['products'].items(): check(sha256((OUT/n).read_bytes()).hexdigest()==h, 'E_BUILD_PRODUCT')
    rom=(OUT/'qa.gb').read_bytes(); check_header(rom)
    sym=symbols(OUT/'qa.sym'); at=lambda name:sym[name][1]
    code=graph(rom,at('BeforeCall')); code[at('AfterCall')]=(0x76,[])
    proof=stack_bound(code,at('BeforeCall')); cals=[calibration(rom,False),calibration(rom,True)]
    emu=PyBoy(str(OUT/'qa.gb'),window='null',cgb=False); emu.set_emulation_speed(0)
    records,marks,trace,fault=[],[],[],{}
    def put(name,data): emu.memory[at(name):at(name)+len(data)]=data
    def get(name,n): return bytes(emu.memory[at(name):at(name)+n])
    clock=[-1,0]
    def mark(which):
        t=emu._cycles();clock[1]=clock[1]+1 if clock[0]==t else 0;clock[0]=t
        if clock[1]>=32:
            (OUT/'FAIL.json').write_text('{"result":"FAIL","error":"E_CLOCK_STALL"}\n');os._exit(1)
        marks.append((which,t,emu.register_file.SP))
    def op(which): trace.append((which,emu._cycles()))
    def stale(_):
        if fault:
            put('wLeaseEpoch',fault['epoch']);fault['fired']=True
    baseline=[bytes((bank*17+i*5)&255 for i in range(8192)) for bank in range(16)]
    words=[];counts=[]
    try:
        for boot in range(1200):
            emu.tick(1,False,False)
            if get('wResult',1)!=b'\0': break
        check(get('wResult',1)==b'\1','E_BOOT')
        check(list(get('wV32ArenaBankMap',13))==[3,5,4,6,*range(7,16)],'E_FRAGMENT_MAP')
        lease_at,lease_end=at('wLeaseTable'),at('wOwnerSelectedBank')+1
        lease=bytes(emu.memory[lease_at:lease_end]); epoch=get('wLeaseEpoch',2)
        emu.hook_register(0,at('BeforeCall'),mark,0); emu.hook_register(0,at('AfterCall'),mark,1)
        emu.hook_register(0,at('V32BankCountCell.beforePublish'),stale,None)
        for name in ('V32BankMersenneMulSmall','V32BankMersenneDivSmall','V32BankMersenneAdd'):
            emu.hook_register(0,at(name),op,name)

        def case(layout,rows,cursors,bits,x,y,coeff,error=None,inplace=False):
            check(time.monotonic()-start<wall,'E_WALL')
            width,m=(bits+7)//8,(1<<bits)-1
            cursors=list(cursors)
            if inplace:cursors[2]=cursors[0]
            points=[positions(rows,c,width+(2 if i>=3 else 0)) for i,c in enumerate(cursors)]
            expected=[bytearray(v) for v in baseline]
            def overlay(index,data):
                for (bank,p),v in zip(points[index],data):expected[bank][p]=v
            overlay(0,x.to_bytes(width,'little'));overlay(1,y.to_bytes(width,'little'))
            for bank,data in enumerate(expected):
                emu.memory[0x4000]=bank;emu.memory[0xA000:0xC000]=data
            table=b''.join(bytes([o])+p.to_bytes(3,'little')+n.to_bytes(3,'little') for o,p,n in rows)
            put('wQATable',table);put('wV32ArenaTablePtr',at('wQATable').to_bytes(2,'little'));put('wV32ArenaRows',bytes([len(rows)]))
            restore=len(records)%3
            args=b''.join(c.to_bytes(3,'little') for c in cursors)+width.to_bytes(2,'little')+bytes([(1<<((bits-1)%8+1))-1])+b''.join(c.to_bytes(2,'little') for c in coeff)+bytes([restore])
            put('wV32CellOld',args);fault.clear();status=0
            if error=='WIDTH':put('wV32CellLength',(1001).to_bytes(2,'little'));status=2
            if error=='MASK':put('wV32CellMask',b'\xff');status=2
            if error=='N0_HIGH':put('wV32CellN0',(5779).to_bytes(2,'little'));status=2
            if error=='N1_HIGH':put('wV32CellN1',(65535).to_bytes(2,'little'));status=2
            if error=='D0_ZERO':put('wV32CellD0',b'\0\0');status=2
            if error=='D1_ZERO':put('wV32CellD1',b'\0\0');status=2
            if error=='D1_HIGH':put('wV32CellD1',(5779).to_bytes(2,'little'));status=2
            if error=='CAPACITY':put('wV32CellWork1',(sum(r[2] for r in rows)-width-1).to_bytes(3,'little'));status=2
            if error=='EPOCH':put('wLeaseEpoch',((int.from_bytes(epoch,'little')+1)%65536).to_bytes(2,'little'));status=3
            if error=='TAG':emu.memory[lease_at+7]=0;status=3
            if error=='PUBLISH_EPOCH':fault.update(epoch=((int.from_bytes(epoch,'little')+1)%65536).to_bytes(2,'little'),fired=False);status=3
            frozen_args=get('wV32CellOld',27);frozen_lease=bytes(emu.memory[lease_at:lease_end]);frozen_epoch=get('wLeaseEpoch',2)
            n0,d0,n1,d1=coeff
            z0=x*n0*pow(d0,-1,m)%m;z1=y*n1*pow(d1,-1,m)%m;answer=(z0+z1)%m
            if not error or error=='PUBLISH_EPOCH':
                overlay(3,answer.to_bytes(width,'little'));overlay(4,z1.to_bytes(width,'little'))
                for i,n,d in ((3,n0,d0),(4,n1,d1)):
                    if n!=d and n and d!=1:
                        for bank,p in points[i][width:]:expected[bank][p]=0
                if not error:overlay(2,answer.to_bytes(width,'little'))
            emu.memory[0xDF00:0xDFFF]=[255]*255
            emu.memory[at('wV32ArenaStage')+256:at('wV32ArenaStage')+272]=[165]*16
            marks.clear();trace.clear();put('wResult',b'\0');put('wCommand',b'\1')
            for frames in range(1,513):
                emu.tick(1,False,False)
                if get('wResult',1)!=b'\0':break
            check(get('wResult',1)==b'\1' and len(marks)==2,'E_COMPLETION_'+str(len(records)))
            check(get('wV32CellStatus',1)==bytes([status]),'E_STATUS_'+str(len(records)))
            if fault:check(fault['fired'],'E_INJECTION');frozen_epoch=fault['epoch']
            check(get('wV32CellOld',27)==frozen_args,'E_INPUT')
            check(bytes(emu.memory[lease_at:lease_end])==frozen_lease and get('wLeaseEpoch',2)==frozen_epoch,'E_LEASE')
            check(emu.memory[0xA000]==baseline[restore][0] and get('wV32ArenaLastBank',1)==b'\xff','E_BANK')
            check(marks[0][2]==marks[1][2]==emu.register_file.SP==0xDFFF,'E_SP')
            depth=max([0xDFFF-q for q in range(0xDF00,0xDFFF) if emu.memory[q]!=255],default=0)
            check(depth<=proof['upperBoundBytes'],'E_STACK')
            check(get('wV32ArenaStage',272)[256:]==bytes([165])*16,'E_STAGE_GUARD')
            for bank,data in enumerate(expected):
                emu.memory[0x4000]=bank
                check(bytes(emu.memory[0xA000:0xC000])==data,f'E_SRAM_{len(records)}_{bank}')
            actual=bytearray()
            for bank,p in points[2]:emu.memory[0x4000]=bank;actual.append(emu.memory[0xA000+p])
            result=int.from_bytes(actual,'little')
            if not error:check(result==answer,'E_ORACLE')
            records.append({'layout':layout,'bits':bits,'coefficients':coeff,'errorCase':error,'inplace':inplace,'status':status,
                'inputSHA256':sha256(x.to_bytes(width,'little')+y.to_bytes(width,'little')).hexdigest(),
                'outputSHA256':sha256(actual).hexdigest(),'T':marks[1][1]-marks[0][1],'frames':frames,'stackBytes':depth,
                'operations':[{'name':name,'offsetT':t-marks[0][1]} for name,t in trace]})
            emu.memory[lease_at:lease_end]=lease;put('wLeaseEpoch',epoch)
            return result

        rng=random.Random(0x43454C4C)
        for layout,rows,cursors in layouts():
            for bits in (7927,7949,7993,8009):
                m=(1<<bits)-1
                for coeff in ((0,1,0,1),(1,1,1,1),(1,2,1,3),(5778,5777,5777,5778),(255,256,257,255),(5778,1,0,5778)):
                    for x,y in ((0,m-1),(m-1,m-1),(rng.randrange(m),rng.randrange(m))):
                        case(layout,rows,cursors,bits,x,y,coeff)
        layout,rows,cursors=next(layouts())
        for error in ('WIDTH','MASK','N0_HIGH','N1_HIGH','D0_ZERO','D1_ZERO','D1_HIGH','CAPACITY','EPOCH','TAG','PUBLISH_EPOCH'):
            case('REJECT',rows,cursors,8009,(1<<8009)-3,(1<<8009)-7,(257,255,5777,5778),error)
        for lengths in ((2,2),(2,3),(3,2,2)):
            n=enumerate_words(lengths);check(n==suffix(0,lengths),'E_ENUMERATION');words.append({'lengths':lengths,'words':n})
        for bits in (7927,7949,7993,8009):
            for S,lengths in ((0,[2,2]),(1,[2,3]),(2,[3,2,2])):
                v=[r-1 for r in lengths];y=[S]
                for r in v:y.append(y[-1]+r)
                active=len(v)-1;B=[0]*len(v);first=len(records)
                for diagonal in range(y[-2],-1,-1):
                    while active and y[active-1]>=diagonal:active-=1
                    base=y[active]-diagonal or v[active]
                    for j in range(len(v)-1,active-1,-1):
                        x=y[j]-diagonal
                        if j==len(v)-1:
                            old,right,co=(1,0,(1,1,0,1)) if x==0 else (B[j],0,(x+v[j],base,0,1))
                        else:old,right,co=B[j],B[j+1],(x,base,v[j],x+v[j])
                        B[j]=case('COUNT',rows,cursors,bits,old,right,co,inplace=True)
                        check(B[j]==scaled_suffix(S,lengths,diagonal,active,j),'E_INDEPENDENT_CELL')
                check(B[0]==suffix(S,lengths),'E_INDEPENDENT_COUNT')
                counts.append({'bits':bits,'S':S,'lengths':lengths,'N':str(B[0]),'cells':len(records)-first,'T':sum(r['T'] for r in records[first:])})
        put('wResult',b'\0');put('wCommand',b'\3')
        for frames in range(1200):
            emu.tick(1,False,False)
            if get('wResult',1)==b'\4':break
        check(get('wResult',1)==b'\4','E_RELEASE')
        for bank in range(16):
            emu.memory[0x4000]=bank
            check(bytes(emu.memory[0xA000:0xC000])==(baseline[bank] if bank<3 else bytes(8192)),'E_SCRUB')
        check(get('wLeaseTable',16)==bytes([2,2,2]+[0]*13),'E_RELEASE_TAGS')
    finally:emu.stop(save=False)
    instruction_receipt=calibrate_add_hl(rom)
    profile=schedule_profile(instruction_receipt['T'])
    return {'schema':'sm83-v32-count-cell-v1','result':'PASS','checks':len(records),'sourceSHA':source_sha(),'sourceSHA256':source_hashes(),
        'workingTreeModified':bool(subprocess.check_output(['git','status','--porcelain','--',*SOURCES],cwd=ROOT)),
        'buildReceiptSHA256':sha256((OUT/'BUILD.json').read_bytes()).hexdigest(),'romSHA256':sha256(rom).hexdigest(),
        'pyboyVersion':version('pyboy'),'calibration':cals,'kernelROMBytes':at('V32BankCountCellEnd')-at('V32BankCountCell'),
        'addedWRAMBytes':at('wV32CellStateEnd')-at('wV32CellOld'),'sharedArenaStageBytes':256,'stackStaticProof':proof,
        'maxStackWritten':max(r['stackBytes'] for r in records),'maxT':max(r['T'] for r in records),'maxFrames':max(r['frames'] for r in records),
        'allSRAMBanksCheckedPerCase':16,'scrubBanks':13,'records':records,'exhaustiveWords':words,'smallCounts':counts,
        'scheduleAndFrontier':'HOST','countCellArithmetic':'SM83','instructionCalibration':instruction_receipt,'budgetAnalysis':profile,'fullV32Executed':False,'stage1Accepted':False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--phase', choices=['build', 'run', 'all'], default='all')
    parser.add_argument('--rgbds')
    parser.add_argument('--wall-seconds', type=float, default=240)
    args = parser.parse_args()
    try:
        if args.phase != 'run': build(args.rgbds)
        if args.phase == 'build': return
        result = run(args.wall_seconds)
        (OUT / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n')
        (OUT / 'SOURCE_SHA').write_text(source_sha() + '\n')
        for s in SOURCES: shutil.copy2(ROOT / s, OUT / Path(s).name)
        names = ['qa.gb', 'qa.map', 'qa.sym', 'BUILD.json', 'RESULT.json', 'SOURCE_SHA', 'rgbds.log', *(Path(s).name for s in SOURCES)]
        (OUT / 'SHA256SUMS').write_text(''.join(sha256((OUT / n).read_bytes()).hexdigest() + '  ' + n + '\n' for n in names))
        print('V32_BANKED_COUNT_CELL=' + json.dumps({k: v for k, v in result.items() if k != 'records'}), flush=True)
    except Exception as exc:
        OUT.mkdir(parents=True, exist_ok=True)
        failure = {'result': 'FAIL', 'sourceSHA': source_sha(), 'phase': args.phase, 'error': repr(exc), 'stage1Accepted': False}
        for name in ('FAIL.json', 'RESULT.json'): (OUT / name).write_text(json.dumps(failure) + '\n')
        raise


if __name__ == '__main__':
    main()
