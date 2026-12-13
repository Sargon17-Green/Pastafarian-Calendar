"""§§O–R. Ukiut tulleriinnerisa killingi aamma gate-it eqimattat QA-mi."""
import hashlib
import itertools
import json
import sys
import zipfile
from pathlib import Path
from verify_stage1_cursor_receipt import check, require

MINLEN, MAXLEN = 6*42, 6*963
F = -15055671
MIN, MAX = -(1 << 63), (1 << 63)-1


def bounds(c, t, shortest=MINLEN, longest=MAXLEN):
    d = abs(t-c)
    return d//longest, (d+shortest-1)//shortest


def exhaustive():
    count = 0
    for lengths in itertools.product(range(2, 6), repeat=5):
        ends = tuple(itertools.accumulate(lengths, initial=-7))
        # Ullut tamaasa (a,b] malillugu immikkoortillugit, immikkoortup normua 0-miit.
        labels = {t:j for j,(a,b) in enumerate(zip(ends, ends[1:])) for t in range(a+1,b+1)}
        require(len(labels) == sum(lengths), 'ullut')
        for c,t in itertools.product(labels, repeat=2):
            low,high = bounds(c,t,2,5)
            require(low <= abs(labels[c]-labels[t]) <= high, 'ukiut')
            count += 1
    for s in (-1,1):
        for length in (MINLEN,MAXLEN):
            for pos in (1, length//2, length):
                c = F+pos
                for n in (0,1,2,100,1000000000000):
                    for edge in (-1,0,1):
                        t = F+s*n*length+edge
                        actual = abs((t-F-1)//length)
                        lo,hi = bounds(c,t)
                        require(lo<=actual<=hi, 'killeqarfik')
                        count += 1
    require(bounds(1,MAXLEN)[0] == 0 and bounds(1,MAXLEN+1)[0] == 1, 'aallartiffik')
    return count


def commit_block(cursor, day, direction, results):
    # Tulleriinneq aatsaat tamarmi katersorneqareerpat atorneqassaaq.
    slots = {}
    for ix, gap in results:
        require(ix not in slots and 42<=gap<=963, 'eqimattaq')
        slots[ix] = gap
    trail = []
    for _ in range(len(results)):
        nxt = cursor+direction
        ix = cursor if abs(cursor)>abs(nxt) else nxt
        require(ix in slots, 'indeksi')
        day += direction*slots[ix]
        trail.append((nxt,day))
        cursor = nxt
    return trail


def replay(path):
    check(path)
    with zipfile.ZipFile(path) as z:
        fixture = z.read('gates.txt')
        require(hashlib.sha256(fixture).hexdigest() ==
                '090a0317d21b768a5b14bb1e11272bb9b1d761b6f52155e159fcdb525f3a35c8', 'G')
        src = [tuple(map(int,s.split()[1:3])) for s in z.read('memo.log').decode().splitlines()
               if s.startswith('GATE ')]
    days = dict(enumerate(map(int,fixture.splitlines()),-132))
    require(days[0]==F, 'F')
    gaps = {i:abs(day-days[i-(1 if i>0 else -1)]) for i,day in days.items() if i}
    require(len(gaps)==264, '264')
    counts = {}
    for width in (1,2,4,8,16):
        trail, index, day, blocks = [],0,F,0
        for goal in (-132,132,-132,0):
            sign = (1 if goal>index else -1)
            while index!=goal:
                n = min(width,abs(goal-index))
                # Naammassinerit paarlattuanik tikipput. Siumut utimullu 0 aqqusaarneqartarpoq.
                items = []
                for k in reversed(range(n)):
                    a = index+sign*k
                    b = a+sign
                    ix = a if abs(a)>abs(b) else b
                    items.append((ix,gaps[ix]))
                part = commit_block(index,day,sign,items)
                trail.extend(part)
                index,day = part[-1]
                blocks += 1
        require(trail==src, 'tulleriinneq')
        counts[width] = blocks
    require(counts == {1:792, 2:396, 4:198, 8:100, 16:52}, 'amerlassuseq')
    for wrong in ([(1,345),(1,345)],[(2,345)],[(1,41)],[(1,964)],[(-1,503)]):
        try:
            commit_block(0,F,1,wrong)
        except ValueError:
            continue
        raise AssertionError('itigartinneqanngilaq')
    return counts


def main():
    checked = exhaustive()
    require(checked == 320180, 'misissukkat')
    lower,upper = bounds(MIN,MAX)
    require((lower,upper)==(3192582913414598,73201365371863301), 'killingi')
    require(bounds(MAX,MIN)==(lower,upper), 'sammivik')
    require((lower*MAXLEN <= MAX-MIN < (lower+1)*MAXLEN), 'annikinnerpaaq')
    require(((upper-1)*MINLEN < MAX-MIN <= upper*MINLEN), 'annerpaaq')
    require(5000+upper<=MAX and 5000-upper>=MIN, 'signed64')
    return dict(synthetic=checked, spans=[lower,upper], from_F=[bounds(F,MIN),bounds(F,MAX)],
                per_cycle_lower=(lower+1499999)//1500000,
                blocks=replay(Path(sys.argv[1])), negative=5)


if __name__ == '__main__':
    print(json.dumps(main(), sort_keys=True))
