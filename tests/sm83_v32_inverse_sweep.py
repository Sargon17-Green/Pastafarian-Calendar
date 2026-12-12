# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""አነጻጽሮ ምስለ ምስክር ዘሕብረ መስመራት በበትራፍ።"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import json
import subprocess
import sys

from sm83_v32_crt_sweep import PROJECT, check, cases, powers


COLUMNS = ('r stream cells zero empty unit products pairs adds reads writes invMax '
           'termRed wrap div fill peak initPairs initRed initBytes '
           'tablePairs tableRed tableBytes stepPairs stepRed stepBytes').split()
ORIGIN = 'a16c7eed5f6853ad17a6500729baa41a8b1fab8c1a6e4178ac898b36b2fa43ec'


def plan(case, rev):
    s = case['S']
    order = case['L'][::-1] if rev else case['L']
    y = list(accumulate((l-1 for l in order), initial=0 if rev else s))
    lengths = [a for a, l in zip(y[:-1], order, strict=True) if l > 2]
    if rev and s:
        lengths.append(y[-1])
    return max(lengths, default=0), sum(order)+s-len(order)


def main():
    binary, base, skew, prior, trace, out = map(Path, sys.argv[1:])
    src = prior.read_bytes()
    check(sha256(src).hexdigest() == ORIGIN, 'E_ORIGIN')
    rows, pp = src.splitlines(), powers()
    n = len(pp)
    check(len(rows) == 8*n, 'E_SIZE')
    tasks = [(tag, c, rev, b) for tag, c in cases(base, skew)
             for rev in (1, 0) for b in (3, 4)]

    def run(task):
        _, c, rev, b = task
        data = ''.join(' '.join(map(str, (c['S'], len(c['L']), rev, p, e, b, *c['L'])))+'\n'
                       for p, e, _ in pp).encode('ascii')
        proc = subprocess.run([str(binary.resolve())], input=data, check=True,
                              stdout=subprocess.PIPE, timeout=185)
        return data, proc.stdout

    groups = []
    inputs, outputs = sha256(), sha256()
    with ThreadPoolExecutor(2) as pool, trace.open('wb') as file:
        for i, (data, raw) in enumerate(pool.map(run, tasks)):
            tag, c, rev, size = tasks[i]
            last, top = plan(c, rev)
            lines = raw.splitlines()
            check(len(lines) == n, 'E_LENGTH')
            large = 0
            for j, ((p, e, q), line) in enumerate(zip(pp, lines, strict=True)):
                a = list(map(int, line.split()))
                b = list(map(int, rows[i*n+j].split()))
                check(len(a) == len(COLUMNS) and len(b) == 17 and min(a) >= 0, 'E_FORMAT')
                check(a[0] == a[1] == b[0] and a[2:9] == b[1:2]+b[4:10]
                      and a[9:11] == b[11:13] and a[15:17] == [b[10], b[13]],
                      ('E_MATCH', tag, rev, size, p, e))
                check(a[12] <= a[6] and a[13] <= a[8], 'E_REDUCE')
                if p > 5778:
                    large += 1
                    check(a[11] == last and a[14] == max(0, last-1)
                          and a[19] == 2*(last+a[14]), 'E_INVERSE')
                else:
                    width = 1 if q <= 256 else 2
                    check(a[11] == a[14] == 0 and
                          a[19] == (2*width+2)*(top+1)+width*e, 'E_POWER')
            inputs.update(data)
            outputs.update(raw)
            file.write(raw)
            groups.append(dict(tag=tag, reverse=rev, block=size, large=large, small=n-large,
                               invMax=last, sha256=sha256(raw).hexdigest()))
            print(tag, rev, size, n, large, last, flush=True)
    report = dict(projectID=PROJECT, schema='sm83-v32-inverse-sweep-v1', result='PASS',
                  columns=COLUMNS, shareSHA256=ORIGIN, requestSHA256=inputs.hexdigest(),
                  traceSHA256=outputs.hexdigest(), groups=groups, cases=len(rows),
                  residues=2*len(rows), targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(report['traceSHA256'], report['residues'])


if __name__ == '__main__':
    main()
