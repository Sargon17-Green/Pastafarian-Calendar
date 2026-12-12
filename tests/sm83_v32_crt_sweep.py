# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ትራፋት ለኵሉ ኃይለ ቀዳምያን ቍጽራት በክልኤቱ ተራ።"""
import json
import subprocess
import sys
from hashlib import sha256
from math import isqrt
from pathlib import Path


PROJECT = 'PC-BRANCH-SM83-ASSEMBLY-GEEZ'
LIMIT = 65535
FIELDS = 'r cells zeros empty annihilated unit products pairs nonzero interior rows advances restores'.split()


def check(ok, code):
    if not ok:
        raise ValueError(code)


def source(path, digest):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == digest, 'E_SHA')
    obj = json.loads(raw)
    check(obj['projectID'] == PROJECT, 'E_PROJECT')
    return obj


def cases(base, skew):
    a = source(base, '40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94')
    b = source(skew, 'd37d71a14d7d9ee97d693eac1c04dc0352c3a3298b42ce1cf9fb07dd16fa7dd0')
    full, = [x for x in a['full'] if x['tag'] == 'L5778']
    return [('S1252', b), ('L5778', full)]


def powers():
    result = []
    for p in range(2, LIMIT+1):
        if any(p % i == 0 for i in range(2, isqrt(p)+1)):
            continue
        q, e = p, 1
        while q <= LIMIT:
            result.append((p, e, q))
            q *= p
            e += 1
    check(len(result) == 6634 and len({p for p, e, q in result}) == 6542, 'E_POWERS')
    return result


def main():
    binary, base, skew, out = map(Path, sys.argv[1:])
    pp = powers()
    inputs = []
    for tag, case in cases(base, skew):
        s, lengths = case['S'], case['L']
        for rev in (1, 0):
            for p, e, q in pp:
                inputs.append(' '.join(map(str, (s, len(lengths), rev, p, e, *lengths))))
    data = ('\n'.join(inputs)+'\n').encode('ascii')
    run = subprocess.run([str(binary.resolve())], input=data, stdout=subprocess.PIPE,
                         check=True, timeout=205)
    lines = run.stdout.splitlines()
    check(len(lines) == len(inputs) and all(len(x.split()) == len(FIELDS) for x in lines),
          'E_TRANSCRIPT')
    out.write_bytes(run.stdout)
    print(json.dumps(dict(records=len(lines), inputSHA256=sha256(data).hexdigest(),
                          outputSHA256=sha256(run.stdout).hexdigest())))


if __name__ == '__main__':
    main()
