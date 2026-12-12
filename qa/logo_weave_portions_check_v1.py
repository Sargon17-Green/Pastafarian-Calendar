"""Kontrolar la reala etiketi e la kunligo di la intervali rekte de la ZIP-pruvi."""
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import re
import sys
from zipfile import ZipFile

if not __debug__:
    raise SystemExit('Uzez Python sen -O.')
sys.set_int_max_str_digits(10000)
D = Path(__file__).resolve().parent / 'evidence'
P = D / 'weave-portions-20261212'
I = D / 'weave-inverse-20261212'

def sha(data):
    return sha256(data).hexdigest()

def digest(n):
    return sha(str(n).encode('ascii'))

def archive(path, expected, n):
    assert sha(path.read_bytes()) == expected
    with ZipFile(path) as z:
        assert z.testzip() is None
        names = set(z.namelist())
        assert len(names) == len(z.namelist()) == n + 1
        names.remove('manifest.sha256')
        entries = {}
        for line in z.read('manifest.sha256').decode().splitlines():
            h, key = line.split('  ', 1)
            key = key.removeprefix('./')
            names.remove(key)
            entries[key] = z.read(key)
            assert sha(entries[key]) == h
        assert not names
        return entries

def take(lines, tag):
    values = [x[len(tag)+1:] for x in lines if x.startswith(tag+' ')]
    assert len(values) == 1
    return values[0]

def digits(s):
    fields = list(map(int, s.split(' ')))
    assert fields and fields[-1] > 0 and all(0 <= x < 10000 for x in fields)
    total = 0
    for x in reversed(fields):
        total = total * 10000 + x
    return total

def bi(lines, tag):
    a = re.fullmatch(r'1 \[([0-9 ]+)\]', take(lines, tag))
    assert a
    return digits(a[1])

def labels(s):
    return list(map(int, s.split(' ')))

def native(data, key, marker):
    m = json.loads(data[key+'/walk.json'])
    assert m['code'] == 0 and 0 < m['wall'] <= 2400 and m['cpu'] > 0
    assert 0 < m['rss'] < 2097152 and m['va'] == 2147483648
    info, end = data[key+'/verify.log'].decode().splitlines()
    assert end == marker
    summary = json.loads(info)
    assert m == summary['metrics']
    assert summary['raw'] == sha(data[key+'/walk.log'])
    assert summary['driver'] == sha(data[key+'/walk.logo'])
    return data[key+'/walk.log'].decode().splitlines()

def validate(lengths, total, rank, prefix, reverse, residual, n, lower, size, a, b, inside):
    assert len(prefix) == 255 and prefix == reverse
    assert a == b and len(a) == 3989
    assert n == size and 1 <= residual == inside <= n
    assert 1 <= lower <= rank <= lower+n-1 <= total
    assert rank == lower+inside-1
    word = prefix+a
    left = lengths.copy()
    starts, ends = [], []
    for i, label in enumerate(word):
        assert 1 <= label <= len(lengths)
        j = label-1
        if left[j] == lengths[j]:
            starts.append(label)
        left[j] -= 1
        assert left[j] >= 0
        if left[j] == 0:
            ends.append(label)
        if i == 254:
            assert label == 45 and 45 not in prefix[:-1]
            # Pos la aperturi, la lasta simbolo di singla grupo esas fiksita.
            s, ways = 0, 1
            for r in left:
                if r:
                    s += r
                    ways *= comb(s-1, r-1)
            assert s == 3989 and ways == size
    assert not any(left) and starts == ends == list(range(1, 46))
    h = sha(','.join(str(x-1) for x in word).encode('ascii'))
    assert h == 'b3447e63e36a9a66298c1b327a77f672a40127de1b57f2150992a27cfd07da5f'
    return h

def main():
    wf = archive(D/'weave-prefix-20261212'/'wf.zip','4c0116696dcd71ee40d36adf2670917af9f0ca2f7d04ea71cece47f7579c56c4',26)
    fp = archive(P/'fp.zip','140baf2b69446e223e8a9ab5ce9c7a0c21978a2d073dbce31ef1e04b5263b245',9)
    ft = archive(P/'sufixo.zip','f08bc26df65e14e0d0292d957fd256d6234aed519f4d7f11abfc2d3d61e9ab7e',5)
    fi = archive(I/'inversa.zip','ab397befc4828422fd3ede8b7a6f3cc4ac80ae1b2298d0e377184401f9ca2f0c',4)
    assert fp['source-sha.txt'].strip() == b'75e20dbdd786b6a2ec4f0d5e4d4ab3e86bdb6c3f'
    assert fp['native-exit.txt'].strip() == b'124' and b'Exit status: 124' in fp['resource.log']
    p = fp['walk.log'].decode().splitlines()
    assert len(p) == 25 and p[-1] == 'FP_PASO false 96' and 'FP_FIN' not in p
    f = native(fi,'inverse','FI_INVERSA_PASIS')
    t = native(ft,'tailfull','FT_PASIS')
    assert len(f) == 20 and f[-1] == 'FI_FIN' and len(t) == 3 and t[-1] == 'FT_FIN'
    one = re.fullmatch(r'FT_1 \[\[([0-9 ]+)\] \[1 \[1\]\] \[1 \[1\]\]\]', t[0])
    two = re.fullmatch(r'FT_2 \[\[([0-9 ]+)\] \[1 \[([0-9 ]+)\]\] \[1 \[1\]\]\]', t[1])
    assert one and two
    diag = wf['diagnostic.log'].decode().splitlines()
    v = labels(take(diag,'WX_ASK_LENGTHS'))
    assert len(v) == 45 and sum(v) == 4244
    N, rank = bi(diag,'WX_ASK_TOTAL'), bi(diag,'WX_ASK_RANK')
    first, step = bi(diag,'WX_ASK_STREAM_FIRST'), int(take(diag,'WX_ASK_STREAM_STEP'))
    M = 2**127-1
    assert M**176 < N <= M**177 and step == -1 and 1 <= first <= M
    raw = sum(((first-1+step*i) % M)*M**i for i in range(177))
    assert raw < M**177 - M**177 % N and 1+raw % N == rank
    args = dict(lengths=v,total=N,rank=rank,prefix=labels(take(p,'FP_V')),reverse=labels(take(f,'FI_V')),
                residual=bi(p,'FP_Q'),n=bi(p,'FP_N'),lower=bi(f,'FI_LO'),size=bi(f,'FI_N'),
                a=labels(one[1]),b=labels(two[1]),inside=digits(two[2]))
    word = validate(**args)
    changes = [dict(lower=args['lower']+1),dict(size=args['size']-1),
               dict(inside=args['inside']+1),dict(reverse=args['reverse'][:-1]),
               dict(b=args['b'][1:]),dict(a=args['a'][::-1],b=args['b'][::-1])]
    for mutation in changes:
        try:
            validate(**(args | mutation))
        except AssertionError:
            continue
        raise AssertionError('Akceptita falsa kunligo')
    print(json.dumps(dict(forwardExit=124,inverseExit=0,tailExit=0,labels=4244,
        word=word,rank=digest(rank),lower=digest(args['lower']),size=digest(args['size']),
        residual=digest(args['inside']),rankDigits=len(str(rank)),negative=len(changes)),sort_keys=True))
    print('APARTA_INTERVALI_KONKORDAS')

if __name__ == '__main__':
    main()
