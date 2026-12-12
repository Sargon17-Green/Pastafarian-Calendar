# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""አነጻጽር ትራፋተ ዘክልኤ መስመር ምስለ ቀዳሚ ስሌት።"""
import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

from sm83_v32_crt_sweep import PROJECT, cases, check, powers


def main():
    binary, base, skew, first, out = map(Path, sys.argv[1:])
    pp = powers()
    lines = []
    for tag, case in cases(base, skew):
        L = case['L']
        for rev in (1, 0):
            for p, e, q in pp:
                lines.append(' '.join(map(str, [case['S'], len(L), rev, p, e, *L])))
    req = ('\n'.join(lines)+'\n').encode('ascii')
    qa = subprocess.run([str(binary.resolve())], input=req, check=True, timeout=205,
                        stdout=subprocess.PIPE)
    prior = first.read_bytes().splitlines()
    current = qa.stdout.splitlines()
    check(len(prior) == len(current) == len(lines), 'E_SIZE')
    for a, b in zip(prior, current, strict=True):
        x, y = a.split(), b.split()
        check(len(x) == 13 and len(y) == 11 and x[:4]+x[5:9] == y[:8], 'E_COMPARE')
    out.write_bytes(qa.stdout)
    print(json.dumps(dict(projectID=PROJECT, result='PASS', checks=len(current),
                          traceSHA256=sha256(qa.stdout).hexdigest())))


if __name__ == '__main__':
    main()
