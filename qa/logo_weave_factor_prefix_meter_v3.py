"""Exekutar la izolita kontrolo per la selektita UCBLogo."""
from pathlib import Path
import json
import resource
import subprocess
import sys
import time


def main():
    exe, dest = sys.argv[1], Path(sys.argv[2])
    start = time.monotonic()
    va = 2147483648
    resource.setrlimit(resource.RLIMIT_AS, (va, va))
    with (dest/'walk.log').open('wb') as stream:
        job = subprocess.run(['timeout', '-k', '5s', '2400s', 'stdbuf', '-oL', '-eL',
                              exe, str(dest/'walk.logo')], stdout=stream,
                             stderr=subprocess.STDOUT)
    stat = resource.getrusage(resource.RUSAGE_CHILDREN)
    data = dict(code=job.returncode, wall=time.monotonic()-start, rss=stat.ru_maxrss,
                cpu=stat.ru_utime+stat.ru_stime, va=va)
    (dest/'walk.json').write_text(json.dumps(data))
    if job.returncode != 0 or data['wall'] > 2400:
        raise SystemExit('La kontrolo ne finis interne dil limiti.')


if __name__ == '__main__':
    main()
