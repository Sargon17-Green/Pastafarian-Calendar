# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ስፍሐተ ክፍል ወምግዓዘ ሠንጠረዥ ለአሐዱ ድምር በክልኤቱ ተራ።"""
from hashlib import sha256
from math import comb, prod
from pathlib import Path
import json
import sys

from sm83_v32_crt_sweep import PROJECT, cases, check, powers, source


PLAN = '0ed57e5ec22b22ac70812e1ecf34f3f6a94dcb62fd1a33ab061ac654438d3359'
BLOCKS = (1, 2, 4, 8, 16, 32)
CAP = 98134


def reads(x, y, block):
    # x ውስጣዊ፡ y አፍአዊ። በበክፍል እምድኅረ መነሻ አሐዱ ሐዲስ ቃል በበዙር።
    check(min(x, y, block) > 0, 'E_LENGTH')
    groups = (y+block-1)//block
    return y, x*groups, y+(x-1)*groups


def words(x, y, block):
    return sum(reads(x, y, block))


def window(left, right, f, block, p):
    # ከመ ምስክር ቈጽር ንባበ ሐዲስ ቃል በምንሣአ ዘተዐቀበ እምዘይትሎ።
    z = len(f)-1
    total = outer = inner = factors = 0
    for start in range(0, len(right), block):
        stop = min(len(right), start+block)
        held, sums = {}, [0]*(stop-start)
        for i, a in enumerate(left):
            inner += 1
            needed = {z-i-j for j in range(start, stop)}
            missing = needed-held.keys()
            check(len(missing) == (1 if i else len(sums)) and min(needed) >= 0, 'E_INDEX')
            factors += len(missing)
            held = {k: f[k] if k in missing else held[k] for k in needed}
            for j in range(start, stop):
                sums[j-start] = (sums[j-start]+a*held[z-i-j]) % p
        for j in range(start, stop):
            outer += 1
            total = (total+right[j]*sums[j-start]) % p
    check((outer, inner, factors) == reads(len(left), len(right), block), 'E_READS')
    return total


def small():
    # ለተራ ዘተወሰነ ፈትን ኵሎ ምርጫ ዘድኅራዊ ክፍል ምስለ ውሑድ ዋጋ ዘቀደመ።
    limit = 65
    shapes = candidates = windows = 0
    for x in range(1, limit+1):
        for block in BLOCKS:
            dp = [0]
            for y in range(1, limit+1):
                opts = []
                for take in range(1, min(y, block)+1):
                    opts.append(dp[y-take]+take+x+(x+take-1))
                dp.append(min(opts))
                check(dp[y] == words(x, y, block), 'E_DP')
                candidates += len(opts)
                shapes += 1
    digest = sha256()
    for p in (5779, 65521):
        for x in (1, 2, 4, 7, 16, 33, 65):
            for y in (1, 3, 4, 5, 8, 15, 17, 31, 32, 33):
                left = [(i*i+17*i-1) % p for i in range(x)]
                right = [(j*j*j+5*j) % p for j in range(y)]
                top = x+y+1
                f = [1]
                for i in range(1, top+1):
                    f.append(f[-1]*i % p)
                ref = sum(a*b*f[top-i-j] for i, a in enumerate(left)
                          for j, b in enumerate(right)) % p
                for block in BLOCKS:
                    check(window(left, right, f, block, p) == ref ==
                          window(right, left, f, block, p), 'E_WINDOW')
                    windows += 2
                    digest.update(f'{p} {x} {y} {block} {ref}\n'.encode('ascii'))
    return dict(through=limit, dpShapes=shapes, candidates=candidates,
                windowChecks=windows, residuesSHA256=digest.hexdigest())


def measure(tag, case, plan, maxima, any_crt):
    lengths, s = case['L'], case['S']
    check(tag == plan['tag'] and len(lengths) == 47 and len(plan['rows']) == 46, 'E_PLAN')
    top, bound = s, 1
    for t in lengths:
        top += t
        bound *= comb(top, t)
    top -= len(lengths)
    # አጽንዕ M ለመፍለጢያት ዘJOIN። እምድኅረዚ ወስክ ስፍሐተ ዝክር ለኵሉ ምርጫ።
    modulus = prod(q for p, q in maxima.items() if p <= 5778)
    count = 0
    for p in sorted(maxima, reverse=True):
        if modulus > bound:
            break
        check(p > 5778, 'E_PRIMES')
        modulus *= p
        count += 1
    crt = 2*((modulus.bit_length()+7)//8)
    check(modulus > bound and count == plan['largeAtLeast'] and crt == plan['crtB']
          and modulus.bit_length() == plan['Mbits'] and bound.bit_length() == plan['Bbits'], 'E_CRT')
    rows = []
    for cut, prior in enumerate(plan['rows'], 1):
        a = s+sum(lengths[:cut-1])-cut+2
        b = sum(lengths[cut+1:])-(len(lengths)-cut-1)+1
        check((cut, a, b, a+b-1) == tuple(prior[k] for k in ('cut', 'a', 'b', 'terms')),
              'E_GEOMETRY')
        x, y = max(a, b), min(a, b)
        check(top-(x-1)-(y-1) == lengths[cut-1]+lengths[cut]-2, 'E_FACTORIAL')
        keep = crt+2*(top+1+a+b)
        front = keep+2*(top+1+x)
        # ድምራት B ወመስኮት B ወአሐዱ ድምር ዘኵሉ። ተው ጊዜያዊ ዝክረ ብዜት ወመለያት።
        join = [keep+2*(2*t+1) for t in BLOCKS]
        check(front == prior['frontB'] and max(front, max(join))+any_crt-crt <= CAP, 'E_MEMORY')
        short = [words(x, y, t) for t in BLOCKS]
        other = [words(y, x, t) for t in BLOCKS]
        least = list(map(min, short, other))
        check(all(z == sorted(z, reverse=True) for z in (short, other, least)), 'E_ORDER')
        outer, inner, factors = reads(x, y, 4)
        block4 = dict(outerReads=outer, innerReads=inner, factorialReads=factors,
                      words=outer+inner+factors, joinB=join[BLOCKS.index(4)])
        rows.append(dict(cut=cut, a=a, b=b, x=x, y=y, frontB=front, keepB=keep,
                         block4=block4, shortWords=short, otherWords=other,
                         minWords=least, joinB=join))
    preferred = [sum(r['shortWords'][i] > r['otherWords'][i] for r in rows)
                 for i in range(len(BLOCKS))]
    peak = max(max(r['frontB'], max(r['joinB'])) for r in rows)
    b4 = max(r['block4']['joinB'] for r in rows)
    print(tag, len(rows), crt, b4, peak, peak+any_crt-crt, preferred)
    return dict(tag=tag, top=top, crtB=crt, otherOrderCheaper=preferred,
                peakB=peak, block4PeakJoinB=b4, peakAnyCRT_B=peak+any_crt-crt, rows=rows)


def main():
    base, skew, prior, output = map(Path, sys.argv[1:])
    plan = source(prior, PLAN)
    check(plan['schema'] == 'sm83-v32-join-plan-v1' and plan['result'] == 'PASS'
          and plan['budgetB'] == CAP, 'E_SOURCE')
    tiny = small()
    maxima = {p: q for p, _, q in powers()}
    any_crt = 2*((prod(maxima.values()).bit_length()+7)//8)
    reports = [measure(tag, case, item, maxima, any_crt)
               for (tag, case), item in zip(cases(base, skew), plan['inputs'], strict=True)]
    data = dict(projectID=PROJECT, schema='sm83-v32-dot-plan-v1', result='PASS', planSHA256=PLAN,
                budgetB=CAP, wordT=16, blocks=BLOCKS, anyCRT_B=any_crt, arraysOnly=True,
                includesControlAndMulScratch=False, tiny=tiny, inputs=reports,
                targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(data, separators=(',', ':'))+'\n', encoding='utf-8')
    print(tiny['dpShapes'], tiny['candidates'], tiny['windowChecks'], any_crt)


if __name__ == '__main__':
    main()
