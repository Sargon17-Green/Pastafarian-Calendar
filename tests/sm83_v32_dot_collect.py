# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""አንብር ተራ ዘስሌት በበመፍለጢያ ወበበቀዳማዊ ቍጽር።"""
import sys
import subprocess
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path

from sm83_v32_crt_sweep import cases, check, powers


JOIN = 'a502a09a98200179398ad4f213b8ec5dcc54a802125ed9bd7b50cc1851845f2a'


def run(binary, jobs):
    def execute(batch):
        lines = [' '.join(map(str, (s, len(L), p, u, rev, *L))) for s, L, p, u, rev in batch]
        result = subprocess.run([str(binary.resolve())], input=('\n'.join(lines)+'\n').encode('ascii'),
                                stdout=subprocess.PIPE, timeout=100, check=True)
        rows = result.stdout.splitlines(keepends=True)
        check(len(rows) == len(batch), 'E_SIZE')
        for line, (s, L, p, u, rev) in zip(rows, batch, strict=True):
            check(line.startswith(f'{p} {u} {rev} '.encode('ascii')) and line.endswith(b'\n'), 'E_ORDER')
        return rows

    with ThreadPoolExecutor(2) as pool:
        batches = (jobs[k:k+64] for k in range(0, len(jobs), 64))
        for results in pool.map(execute, batches):
            yield from results


def save(binary, jobs, path):
    digest = sha256()
    with path.open('wb') as dest:
        for line in run(binary, jobs):
            digest.update(line)
            dest.write(line)
    print(len(jobs), digest.hexdigest(), flush=True)


def main():
    binary, base, skew, joined, dot, counts = map(Path, sys.argv[1:])
    raw = joined.read_bytes()
    check(sha256(raw).hexdigest() == JOIN, 'E_PRIOR')
    inputs = dict(cases(base, skew))
    jobs = []
    for line in raw.decode('ascii').splitlines():
        tag, p, u, a, b, *_ = line.split()
        c = inputs[tag]
        jobs.append((c['S'], c['L'], int(p), int(u), int(int(a) < int(b))))
    check(len(jobs) == 3715, 'E_JOIN')
    save(binary, jobs, dot)
    large = [p for p, e, q in powers() if p > 5778]
    save(binary, [(c['S'], c['L'], p, 0, 0) for c in inputs.values() for p in large], counts)


if __name__ == '__main__':
    main()
