"""PC-BRANCH-LOGO-IDO. Un tempolimo por la tota serio di izolita kalkuli."""
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

def require(ok, label):
    if not ok:
        raise RuntimeError(label)

def main():
    exe, d = sys.argv[1], Path(sys.argv[2])
    t0 = time.monotonic()
    va = 2**31
    resource.setrlimit(resource.RLIMIT_AS, (va, va))
    def measure(base, start, cpu, code):
        stat = resource.getrusage(resource.RUSAGE_CHILDREN)
        m = dict(wall=time.monotonic()-start, cpu=stat.ru_utime+stat.ru_stime-cpu,
                 rss=stat.ru_maxrss, code=code, va=va)
        (d/(base+'.json')).write_text(json.dumps(m)+'\n')
        require(m['wall'] <= 2400 and code == 0, 'tempo o ekiro ne valida')

    def invoke(src, out):
        left = 2396 - (time.monotonic()-t0)
        require(left > 0, 'tempolimo')
        with out.open('wb') as stream:
            result = subprocess.run([exe, str(src)], stdout=stream,
                                    stderr=subprocess.STDOUT, timeout=left)
        return result.returncode

    code = invoke(d/'tiny.logo', d/'tiny.log')
    measure('tiny', t0, 0, code)
    require((d/'tiny.log').read_bytes().endswith(b'WF_FIN\n'), 'mankas mikra fino')
    lines = (d/'full.logo').read_text().splitlines(keepends=True)
    require(lines[3].startswith('make "ps [') and lines[3].endswith(']\n'), 'listo di primi')
    ps = lines[3].split('[',1)[1].split(']',1)[0].split()
    require(len(ps)==879 and len(set(ps))==879, 'primi ne unika')
    stat = resource.getrusage(resource.RUSAGE_CHILDREN)
    base_cpu = stat.ru_utime+stat.ru_stime
    start = time.monotonic()
    src = d/'part.logo'
    out = d/'part.log'
    with (d/'full.log').open('wb') as f, (d/'series.jsonl').open('w') as audit:
        for i in range(0,len(ps),2):
            piece = ps[i:i+2]
            src.write_text(''.join(lines[:3])+ 'make "ps [' + ' '.join(piece) + ']\n' + ''.join(lines[4:]))
            t = time.monotonic()
            code = invoke(src, out)
            raw = out.read_bytes()
            records = raw.splitlines(keepends=True)
            require(code==0 and len(records)==4*len(piece)+1 and records[-1]==b'WF_FIN\n', 'parto ne kompleta')
            for j,p in enumerate(piece):
                first = 'WF_G '+p+' '
                require(records[4*j].startswith(first.encode()),'primo ne konkordas')
                for o in range(3):
                    prefix = 'WF_B '+p+' '+str(o)+' '
                    require(records[4*j+o+1].startswith(prefix.encode()),'bloko ne konkordas')
            f.writelines(records[:-1])
            f.flush()
            audit.write(json.dumps(dict(offset=i, primes=piece, code=code, wall=time.monotonic()-t))+'\n')
            audit.flush()
            if i%40==0 or i+2>=len(ps):
                print('WF_SERIO',i+len(piece),round(time.monotonic()-t0,3),flush=True)
        f.write(records[-1])
    measure('full', start, base_cpu, code)
    measure('series', t0, 0, code)
    print('WF_SERIO_FIN')

if __name__ == '__main__':
    main()
