# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምስክር ለተራ d↑ ወj↑ ወምምላሰ N በምሕባረ ክልኤ ክልኤ።"""
import json
import sys
from hashlib import sha256
from itertools import accumulate
from math import comb, prod
from pathlib import Path
from struct import Struct

from sm83_v32_crt_sweep import PROJECT, cases, check, powers, source


QA = 'c92559af4439f03e32a7ed2275262f15b54852eab9461e15eec34e74c66b05da'
ACTIVE = '3f1e3dc9bebdb44395564d212a9797481f2f638146e5208d95cd3a4e3f6ce35c'
READ = Struct('<8H').pack
LINK = Struct('<5H').pack


def side(initial, lengths, rev, samples, records, reads, links):
    # አሐተ ጊዜ ቍጽር C በምልኡ ቅድመ ምንሣአ ትራፍ ለበበp።
    y = list(accumulate((t-1 for t in lengths), initial=initial))[:-1]
    k = [t-2 for t in lengths]
    m = len(y)
    bank = {}
    for level, limit in zip(k, y, strict=True):
        values = bank.setdefault(level, [])
        values.extend(comb(x+level, level) for x in range(len(values), limit+1))
    total = distinct = carried = zeros = 0
    for p in samples:
        table = {a: [v % p for v in vals] for a, vals in bank.items()}
        rows = [table[level] for level in k]
        counts = [[0, 0, 0] for _ in y]
        prefixes = [0]*m
        seen = set()
        start = 0
        for d in range(y[-1]+1):
            while y[start] < d:
                start += 1
            prev = 0
            for j in range(start, m):
                old = prefixes[j]
                stats = counts[j]
                stats[2] += bool(old and prev)
                prefix = (old+prev) % p if j else 1
                prefixes[j] = prefix
                x = y[j]-d
                c = rows[j][x]
                if prefix > 1 and c > 1:
                    stats[0] += 1
                    stats[1] += (1+(prefix >> 8 != 0))*(1+(c >> 8 != 0))
                    reads.update(READ(p, rev, j, d, k[j], x, prefix, c))
                    seen.add((k[j], x))
                if j and d < y[j-1]:
                    if prefix:
                        links.update(LINK(p, rev, j, d, prefix))
                        carried += 1
                    else:
                        zeros += 1
                prev = prefix*c % p
        check(counts == records[p][rev*m:(rev+1)*m], ('E_FRONT', p, rev))
        total += sum(row[0] for row in counts)
        distinct += len(seen)
    check(carried+zeros == len(samples)*sum(y[:-1]), 'E_LINKS')
    return dict(rows=len(samples)*m, cells=len(samples)*(sum(y)+m),
                activeReads=total, distinct=distinct, duplicates=total-distinct,
                prefixLinks=carried, zeroLinksSkipped=zeros)


def profile(case, qa, active, pp, lines):
    fields = [p for p, _, _ in pp if p > 5778]
    samples = qa['sampledPrimes']
    lengths = case['L']
    m = len(lengths)-1
    check(len(samples) == len(set(samples)) == 11 and sorted(samples) == samples
          and len(fields) == active['primes'] and m == active['cuts'] == qa['cuts'], 'E_SIZE')
    records = {}
    for p in fields:
        raw = next(lines).split()
        check(int(raw[0]) == p and len(raw) == 1+6*m, 'E_PRIME')
        if p in samples:
            records[p] = [list(map(int, raw[i:i+3])) for i in range(1, len(raw), 3)]
    check(list(records) == samples, 'E_SAMPLE')
    reads, links = sha256(), sha256()
    left = side(case['S'], lengths[:-1], 0, samples, records, reads, links)
    right = side(0, lengths[:0:-1], 1, samples, records, reads, links)
    ok = left['rows']+right['rows']
    check(ok == active['verifiedRows'] == 2*qa['frontierPairs'], 'E_ROWS')
    return dict(primes=samples, matchedTriples=ok, left=left, right=right,
                readsSHA256=reads.hexdigest(), linksSHA256=links.hexdigest())


def balanced(terms):
    widths = [len(terms)]
    while len(terms) > 1:
        layer = []
        for i in range(0, len(terms)-1, 2):
            (m, a), (n, b) = terms[i:i+2]
            # e ≡ 1 (mod m) ወ e ≡ 0 (mod n)። ይትሐበሩ በእኩል ደረጃ።
            e = n*pow(n, -1, m)
            c = (a*e+b*(1-e)) % (m*n)
            check(c % m == a and c % n == b, 'E_MERGE')
            layer.append((m*n, c))
        if len(terms) & 1:
            layer.append(terms[-1])
        terms = layer
        widths.append(len(terms))
    return *terms[0], widths


def reconstruct(tag, case, qa, pp, inverse, joined):
    # ለነፍስ ወከፍ ኃይለ p አጽንዕ አርባዕተ ምርጫት በክልኤቱ ስሌት።
    residues, small = {}, {}
    for group in range(4):
        for p, _, q in pp:
            r, other, _ = next(inverse).split(maxsplit=2)
            value = int(r)
            check(0 <= value < q and value == int(other) == residues.setdefault(q, value),
                  ('E_RESIDUE', tag, group, q))
            if not group and p <= 5778:
                small[p] = max(q, small.get(p, 0))
    check(len(small) == qa['fallback'] == 757 and len(residues) == len(pp), 'E_SMALL')
    bound, top = 1, case['S']
    for length in case['L']:
        top += length
        bound *= comb(top, length)
    modulus = prod(small.values())
    large = []
    for p, _, _ in reversed(pp):
        if modulus > bound:
            break
        check(p > 5778, 'E_LARGE')
        large.append(p)
        modulus *= p
    check(len(large) == qa['newPrimes'] and bound.bit_length() == qa['boundBits'], 'E_BOUND')
    tasks = {(u, p) for u in range(1, len(case['L'])) for p in qa['sampledPrimes']}
    tasks.update((qa['best'], p) for p in large)
    check(len(tasks) == qa['checks'], 'E_TASKS')
    digest, selected = sha256(), {}
    for u, p in sorted(tasks):
        line = next(joined)
        digest.update(line)
        fields = line.split()
        check(len(fields) == 12 and fields[0].decode('ascii') == tag and
              (int(fields[2]), int(fields[1])) == (u, p), 'E_TAG')
        r, other = map(int, fields[9:11])
        check(r == other == residues[p], ('E_JOIN', tag, u, p))
        if u == qa['best']:
            selected[p] = r
    check(digest.hexdigest() == qa['rowsSHA256'], 'E_ROWS_SHA')
    terms = [(q, residues[q]) for q in small.values()]+[(p, selected[p]) for p in large]
    M, N, levels = balanced(terms)
    count = sha256(format(N, 'x').encode('ascii')).hexdigest()
    product = sha256(format(M, 'x').encode('ascii')).hexdigest()
    check(0 < N <= bound < M == modulus and len(terms) == qa['moduli']
          and N.bit_length() == case['Nbits'] == qa['crt']['Nbits']
          and count == case['countSHA256'] == qa['crt']['countSHA256']
          and product == qa['crt']['modulusSHA256'], 'E_CRT')
    check(all(N % q == r for q, r in residues.items()), 'E_ALL')
    return dict(joinPairs=len(tasks), inverseGroups=4, fallback=len(small),
                fromJoin=len(large), widths=levels, merges=len(terms)-1,
                matchedPowers=len(residues), boundBits=bound.bit_length(),
                Mbits=M.bit_length(), Nbits=N.bit_length(), countSHA256=count,
                modulusSHA256=product)


def main():
    base, skew, qa_path, active_path, inv, join, front, out = map(Path, sys.argv[1:])
    qa, active = source(qa_path, QA), source(active_path, ACTIVE)
    raw = [path.read_bytes() for path in (inv, join, front)]
    hashes = [sha256(buf).hexdigest() for buf in raw]
    check(qa['result'] == active['result'] == 'PASS'
          and qa['inverseSHA256'] == active['inverseSHA256']
          and hashes == [qa['inverseSHA256'], qa['transcriptSHA256'], active['frontSHA256']],
          'E_TRACES')
    inverse, joined, profiles = (iter(buf.splitlines(keepends=True)) for buf in raw)
    pp, reports = powers(), []
    for (tag, case), q, a in zip(cases(base, skew), qa['inputs'], active['inputs'], strict=True):
        check(tag == q['tag'] == a['tag'], 'E_INPUT')
        crt = reconstruct(tag, case, q, pp, inverse, joined)
        verified = profile(case, q, a, pp, profiles)
        reports.append(dict(tag=tag, front=verified, crt=crt))
        print(tag, verified['matchedTriples'], crt['joinPairs'], crt['matchedPowers'],
              crt['countSHA256'], flush=True)
    check(all(next(it, None) is None for it in (inverse, joined, profiles)), 'E_END')
    result = dict(projectID=PROJECT, schema='sm83-v32-reuse-check-v1', result='PASS',
                  qaSHA256=QA, activeSHA256=ACTIVE, inverseSHA256=hashes[0],
                  joinSHA256=hashes[1], frontSHA256=hashes[2], inputs=reports,
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
