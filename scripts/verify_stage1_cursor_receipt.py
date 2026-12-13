"""Misiliinerup inerneri RTL-imik aallartitsinani misissoqqikkit."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path
from bisect import bisect_left, bisect_right


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(path):
    require(sha(path.read_bytes()) == 'f6183b2b79dba0b5399c8f5e4355b85d6362e3a3a3490f5a2e7717702d22843a', 'ZIP')
    with zipfile.ZipFile(path) as archive:
        require(len(set(archive.namelist())) == len(archive.namelist()) == 12, '12')
        require(archive.testzip() is None, 'CRC')
        files = {k: archive.read(k) for k in archive.namelist()}
    require(files['checked-head.txt'].strip() == b'ad4b14cd8d0fa4975ed2765b9bfa7a79ae7eb932', 'HEAD')
    root = Path(__file__).resolve().parents[1]
    pairs = [s.split() for s in files['sources.txt'].decode().splitlines()]
    require(len({n for digest,n in pairs}) == 13, 'SHA')
    for digest, name in pairs:
        require(sha((root/name).read_bytes()) == digest, name)
    for mode in ('base','memo'):
        for suffix in ('.log','-compile.log'):
            log = files[mode+suffix].decode().splitlines()
            require([s.strip() for s in log if 'Exit status:' in s] == ['Exit status: 0'], mode)
    require(sha(files['cursor.sv']) == '8cefdac6152e183aa751aa6e86b918bcd9b52b8f2e0b27de3d9c8e64aaed0f59','RTL')
    days = list(map(int,files['gates.txt'].splitlines()))
    f = -15055671
    require(len(days)==265 and days[132]==f and all(42<=b-a<=963 for a,b in zip(days,days[1:])), 'G')
    limits = (bisect_left(days,f-61556)-133,bisect_right(days,f+61556)-132)
    require(limits == (-123,116), 'G_min/G_max')
    # Ullut c tamarmik. Killiliussat avataanniittut marluk ilanngullugit.
    windows = [(bisect_left(days,c-5778)-1, bisect_right(days,c+5778))
               for c in range(f-50000,f+50001)]
    maximum = max(b-a+1 for a,b in windows)
    require(min(a for a,b in windows)>=9 and max(b for a,b in windows)<=248 and maximum<=278,'CAP')
    def rows(mode, label):
        return [list(map(int, row.split()[1:])) for row in files[mode+'.log'].decode().splitlines()
                if row.startswith(label+' ')]
    steps = rows('memo','GATE')
    visited = set()
    index = 0
    hits = 0
    for ix, day, started in steps:
        require(abs(index-ix)==1 and abs(ix)<=132 and days[132+ix]==day,'ingerlaarneq')
        k = max((index,ix),key=abs)
        require(started == int(k not in visited), 'toqqorsivik')
        hits += 1-started
        visited.difference_update([k-256,k+256])
        visited.add(k)
        index=ix
    require(len(steps)==792 and index==0 and hits==519,'792')
    require(rows('memo','RESET_DONE') == [[1,1]],'reset')
    a,b = (rows(mode,'YEAR') for mode in ('base','memo'))
    expected = [list(map(int,row.split())) for row in files['years.txt'].splitlines()]
    require(len(a)==len(b)==len(expected)==6,'6')
    for mode in ('base','memo'):
        require(rows(mode,'QA_DONE')==[[6,2]],mode)
    for j,(old,new,record) in enumerate(zip(a,b,expected),1):
        require(old[:8]==new[:8]==[j]+record and old[9]==new[9]==old[10],str(j))
        require(old[8]-new[8]==240*(new[9]-new[10])-new[9], 'nikinnerit')
        require(days[132+old[4]]==old[6] < old[2] <= old[7]==days[132+old[5]],'ukioq')
    return dict(transitions=len(steps),hits=hits,creations=len(windows),max_window=maximum,
                cycles=[sum(row[8] for row in cases) for cases in (a,b)],
                calculations=[sum(row[10] for row in cases) for cases in (a,b)])


if __name__ == '__main__':
    print(json.dumps(check(Path(sys.argv[1])),sort_keys=True))
