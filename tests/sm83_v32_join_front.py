# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ብዜት ወድምር እምድኅረ ምኅዳገ ዜሮ ወአሐዱ።"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

from sm83_v32_crt_sweep import cases, check, powers


def main():
    binary, base, skew, dest = map(Path, sys.argv[1:])
    primes = [p for p, e, q in powers() if p > 5778]
    tasks = []
    for tag, case in cases(base, skew):
        for start in range(0, len(primes), 512):
            tasks.append((tag, case, primes[start:start+512]))

    def run(task):
        tag, c, batch = task
        s, L = c['S'], c['L']
        data = ''.join(' '.join(map(str, [s, len(L), p, *L]))+'\n' for p in batch)
        child = subprocess.run([str(binary.resolve())], input=data.encode('ascii'),
                               stdout=subprocess.PIPE, check=True, timeout=90)
        rows = child.stdout.splitlines()
        check(len(rows) == len(batch), 'E_LENGTH')
        for p, row in zip(batch, rows, strict=True):
            v = row.split()
            check(int(v[0]) == p and len(v) == 1+6*(len(L)-1), 'E_ORDER')
        return child.stdout

    digest = sha256()
    with ThreadPoolExecutor(2) as pool, dest.open('wb') as out:
        for data in pool.map(run, tasks):
            digest.update(data)
            out.write(data)
    print(2*len(primes), digest.hexdigest())


if __name__ == '__main__':
    main()
