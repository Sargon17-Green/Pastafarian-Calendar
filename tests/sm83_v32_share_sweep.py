# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ተራ ዘሕብረ ሠለስቱ ወአርባዕቱ በኵሉ p^e።"""
import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

from sm83_v32_crt_sweep import PROJECT, check, cases, powers


FIELDS = ('r cells distinct saved zero empty unit products pairs adds fill reads writes '
          'peakC slots peakLive peakTogether').split()


def main():
    binary, base, skew, sweep, pair, out = map(Path, sys.argv[1:])
    first, second = sweep.read_bytes(), pair.read_bytes()
    check(sha256(first).hexdigest() == '2e163e593eabdd2a43f88b4408b63658107f6781a8c7d8edad09c1f4ed330442'
          and sha256(second).hexdigest() == '543452eded204c739161c74e24aecb67669ae314512dc4b9ce3578310ba316c9',
          'E_ORIGIN')
    pp = powers()
    prior, other = first.splitlines(), second.splitlines()
    check(len(prior) == len(other) == 4*len(pp), 'E_PRIOR_SIZE')
    new = sha256()
    inputs = sha256()
    count = 0
    examples = []
    with out.open('wb') as stream:
        for tag, data in cases(base, skew):
            lengths = data['L']
            for rev in (1, 0):
                for size in (3, 4):
                    req = ''.join(' '.join(map(str, (data['S'], len(lengths), rev, p, e,
                                                     size, *lengths)))+'\n' for p, e, _ in pp)
                    raw = req.encode('ascii')
                    inputs.update(raw)
                    proc = subprocess.run([str(binary.resolve())], input=raw,
                                          stdout=subprocess.PIPE, check=True, timeout=80)
                    lines = proc.stdout.splitlines()
                    check(len(lines) == len(pp), 'E_OUTPUT_SIZE')
                    for i, line in enumerate(lines):
                        x, y, z = line.split(), prior[count+i].split(), other[count+i].split()
                        check(len(x) == len(FIELDS) and x[:2]+x[4:10] == z[:8] == y[:4]+y[5:9],
                              ('E_DIFF', tag, rev, size, pp[i]))
                        check(int(x[1]) == int(x[2])+int(x[3]) and int(x[15]) <= int(x[14]),
                              'E_SHARE')
                    stream.write(proc.stdout)
                    new.update(proc.stdout)
                    examples.append([tag, rev, size, len(lines)])
                count += len(pp)
    check(count == len(prior), 'E_COUNT')
    print(json.dumps(dict(projectID=PROJECT, result='PASS', checks=2*count, groups=examples,
                          requestSHA256=inputs.hexdigest(), resultSHA256=new.hexdigest())))


if __name__ == '__main__':
    main()
