# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምስክር በበክፍል ለKaratsuba ወNTT ወምምላሰ N።"""
import json
import subprocess
import sys
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from sm83_v32_crt_sweep import PROJECT, cases, check, powers, source
from sm83_v32_crt_profile import reconstruct
from sm83_v32_hierarchy_tiny import event_count
from sm83_v32_inverse_join import frontier, tables
from sm83_v32_join_plan import geometry, schedule, selection
from sm83_v32_share_tiny import cases as tiny_cases


TRACE = '7908736dde91268ad2e0d411990cf11a5dcbc501e8d8602af76238e3f8908bdd'
PRIOR = '3505ff6564b3405a5612315173814b5659ed29508512b77557c2ac7885b53ae8'


def expand(data):
    # ሠለስቱ ቃላት ዘ16 ቢት ለነፍስ ወከፍ ክፍል።
    buf = bytearray(len(data)*3)
    buf[0::6], buf[1::6] = data[0::2], data[1::2]
    return int.from_bytes(buf, 'little')


def chunks(binary, jobs):
    for start in range(0, len(jobs), 64):
        batch = jobs[start:start+64]
        lines = (map(str, [case['S'], len(case['L']), u, p, *case['L']])
                 for case, u, p, _, _ in batch)
        data = ''.join(' '.join(t)+'\n' for t in lines).encode('ascii')
        proc = subprocess.run([str(binary.resolve())], input=data, check=True,
                              stdout=subprocess.PIPE, timeout=40)
        stream = BytesIO(proc.stdout)
        for case, cut, p, expected, verify in batch:
            cells, a, b = geometry(case, cut)
            n = a+b-1
            words, spare, _, _, _ = schedule(a, b)
            values = list(map(int, stream.readline().split()))
            check(values == [p, cut, a, b, cells, cells-a-b, words, spare, expected, expected],
                  ('E_DATA', cut, p, values))
            left, right, got = stream.read(2*a), stream.read(2*b), stream.read(6*n)
            check(len(got) == 6*n and min(a, b)*(p-1)**2 < 1 << 48, 'E_ENCODING')
            # ብዜት ምሉእ ዘእንበለ ምግዓዘ አኃዝ ማእከለ ክፍላት።
            check(expand(left)*expand(right) == int.from_bytes(got, 'little'), 'E_COEFF')
            if verify:
                verify_sides(case, cut, p, left, right)
            yield values, n, sha256(left+right+got).hexdigest()
        check(not stream.read(1), 'E_TAIL')


def verify_sides(case, u, p, left, right):
    s, v = case['S'], [t-1 for t in case['L']]
    f, g = tables(s+sum(v), p)
    for init, side, raw in [(s, v[:u], left), (0, v[u:][::-1], right)]:
        row, y, _ = frontier(init, side, p, f, g)
        expected = b''.join((c*g[y-d] % p).to_bytes(2, 'little') for d, c in enumerate(row))
        check(raw == expected, 'E_FRONT')


def small(binary):
    jobs, inputs = [], 0
    for s, L in tiny_cases():
        if len(L) < 2:
            continue
        inputs += 1
        expected = event_count(s, L, s+sum(L))
        for u in range(1, len(L)):
            for p in (5779, 65521):
                jobs.append((dict(S=s, L=L), u, p, expected % p, True))
    digest, total = sha256(), 0
    for values, n, h in chunks(binary, jobs):
        total += n
        digest.update((str(values)+' '+h+'\n').encode('ascii'))
    return dict(inputs=inputs, checks=len(jobs), coefficients=total, sha256=digest.hexdigest())


def full(binary, tag, case, prior, plan, pp, ref, out):
    check(tag == prior['tag'] == plan['tag'], 'E_TAG')
    B, M, small_moduli, large = selection(case, pp)
    check(plan['largeAtLeast'] == len(large) and plan['Mbits'] == M.bit_length(), 'E_PLAN')
    by_p = {p: i for i, (p, e, q) in enumerate(pp) if e == 1}
    # ለp≤5778 ይተርፍ ቀዳሚ ፍሬ ዘኃይለ p።
    fallback = []
    for p, e, q in small_moduli:
        r, r2 = map(int, ref[pp.index((p, e, q))].split()[:2])
        check(0 <= r == r2 < q, 'E_POWER')
        fallback.append(dict(p=p, e=e, q=q, r=r))
    cuts = range(1, len(case['L']))
    best = prior['bestCut']
    check(best == plan['best']['cells']['cut'], 'E_CUT')
    sample = sorted(set(prior['primes']) | {12289, 18433, 61441})
    tasks = {(u, p) for p in sample for u in cuts} | {(best, p) for p in large}
    jobs = []
    for u, p in sorted(tasks):
        r, r2 = map(int, ref[by_p[p]].split()[:2])
        check(0 <= r == r2 < p, 'E_REF')
        jobs.append((case, u, p, r, p in sample))
    chosen = set(large)
    residues, total = [], 0
    digest = sha256()
    for values, n, h in chunks(binary, jobs):
        p, u, a, b, cells, reads, traffic, spare, r, rn = values
        row = plan['rows'][u-1]
        check(row['cut'] == u and row['frontWords'] == 2*cells+reads
              and row['karaWords'] == traffic and row['tempWords'] == spare
              and row['a'] == a and row['b'] == b and r == rn, 'E_PLAN_MATCH')
        if u == best and p in chosen:
            residues.append(dict(p=p, e=1, q=p, r=r))
        line = (' '.join(map(str, [tag, *values, h]))+'\n').encode('ascii')
        out.write(line)
        digest.update(line)
        total += n
    check(len(residues) == len(large) and {a['p'] for a in residues} == chosen, 'E_SET')
    # ተሣነዩ ክልኤቱ ትራፋት በበp። አሐተ ጊዜ መልስ እምእኩል ምእትው።
    terms = fallback+residues
    N, crt = reconstruct(B, terms, case)
    check(0 < N <= B < M and crt['buffersBytes'] == plan['crtB'] and
          all(N % item['q'] == item['r'] for item in terms), 'E_CRT')
    print(tag, len(jobs), total, len(terms), crt['countSHA256'], flush=True)
    return dict(tag=tag, checks=len(jobs), coefficients=total, cuts=len(cuts),
                sampledPrimes=sample, frontierPairs=len(sample)*len(cuts), best=best,
                fallback=len(fallback), newPrimes=len(residues), moduli=len(terms),
                boundBits=B.bit_length(), crt=crt, rowsSHA256=digest.hexdigest())


def main():
    binary, base, skew, prior, trace, costs, transcript, output = map(Path, sys.argv[1:])
    old, raw = source(prior, PRIOR), trace.read_bytes()
    plan = json.loads(costs.read_bytes())
    check(old['result'] == 'PASS' and old['traceSHA256'] == TRACE == sha256(raw).hexdigest()
          and plan['projectID'] == PROJECT and plan['schema'] == 'sm83-v32-join-plan-v1'
          and plan['result'] == 'PASS', 'E_SOURCE')
    pp, lines = powers(), raw.splitlines()
    check(len(lines) == 8*len(pp), 'E_SIZE')
    tiny = small(binary)
    check(tiny['inputs'] == old['tiny']['inputs'] and tiny['checks'] == old['tiny']['cutPrimePairs'],
          'E_SMALL')
    print(tiny['inputs'], tiny['checks'], tiny['coefficients'], flush=True)
    with transcript.open('wb') as out:
        rows = [full(binary, tag, case, old['rows'][i], plan['inputs'][i], pp,
                     lines[4*i*len(pp):(4*i+1)*len(pp)], out)
                for i, (tag, case) in enumerate(cases(base, skew))]
    result = dict(projectID=PROJECT, schema='sm83-v32-join-qa-v1', result='PASS',
                  inverseSHA256=TRACE, oldJoinSHA256=PRIOR, tiny=tiny, inputs=rows,
                  fields='tag p cut a b cells reads traffic spare rKara rNTT payloadSHA256'.split(),
                  transcriptSHA256=sha256(transcript.read_bytes()).hexdigest(),
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
