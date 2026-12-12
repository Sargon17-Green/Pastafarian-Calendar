# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ኃይለ p ወትራፈ C(x+k,k) በክፍለተ p^e።"""
import json
import sys
from functools import lru_cache
from hashlib import sha256
from math import comb, isqrt
from pathlib import Path
from struct import Struct


LIMIT = 65535
TOP = 5778 - 2
INPUT = Struct('<HBHH')
OUTPUT = Struct('<BHH')


def require(ok, detail):
    if not ok:
        raise ArithmeticError(detail)


def powers():
    sieve = bytearray([1]) * (LIMIT + 1)
    for p in range(2, isqrt(LIMIT) + 1):
        if sieve[p]:
            for j in range(p*p, LIMIT + 1, p):
                sieve[j] = 0
    for p in range(2, LIMIT + 1):
        if sieve[p]:
            q, e = p, 1
            while q <= LIMIT:
                yield p, e, q
                q *= p
                e += 1


def step(t, u, a, b, p, q):
    # አንሥእ ኃይለ p ቅድመ ክፍለት። ዕቀብ u ወእመኒ ዜሮ ውእቱ ትራፍ።
    while a % p == 0:
        a //= p
        t += 1
    while b % p == 0:
        b //= p
        t -= 1
    return t, (u * a % q) * pow(b, -1, q) % q


def legendre(n, p):
    v = 0
    while n >= p:
        n //= p
        v += n
    return v


@lru_cache(maxsize=26000)
def exact(x, k):
    return comb(x+k, k)


def main(out):
    inputs, outputs = sha256(), sha256()
    counts = dict(tiny=0, edge=0, witness=0, descending=0, terminal=0)
    boundaries = [0, 0, 0]
    zero = restored = primes = moduli = 0
    for p, e, q in powers():
        primes += (e == 1)
        moduli += 1

        def verify(x, k, t, u, group):
            nonlocal zero
            n = exact(x, k)
            v = legendre(x+k, p) - legendre(k, p) - legendre(x, p)
            unit, rem = divmod(n, p**v)
            residue = 0 if t >= e else (p**t * u) % q
            if not (t == v and rem == 0 and unit % p and u == unit % q
                    and residue == n % q and (residue == 0) == (v >= e)):
                raise ArithmeticError(('E_CRT', p, e, x, k, t, u, v))
            inputs.update(INPUT.pack(p, e, x, k))
            outputs.update(OUTPUT.pack(t, u, residue))
            counts[group] += 1
            zero += (residue == 0)
            return residue

        # ዕደው በዘይዓቢ k፡ ለኵሉ p^e ምስለ x=0 ወx+k=5776።
        for x in (*range(9), TOP-121):
            t, u = 0, 1
            for k in range(9 if x < 9 else 122):
                if k:
                    t, u = step(t, u, x+k, k, p, q)
                verify(x, k, t, u, 'tiny' if x < 9 else 'edge')

        # v_p(C(n,k)) ≤ ⌊log_p n⌋ እስመ ነፍስ ወከፍ ክፍል ዘLegendre 0 ወይ 1 ውእቱ።
        # C(p^v,1) ይሁብ ኃይለ v ለኵሉ ዘይከሀል።
        for i, v in enumerate((e-1, e, e+1)):
            n = p**v
            if n <= TOP:
                t, u = step(0, 1, n, 1, p, q)
                verify(n-1, 1, t, u, 'witness')
                require(t == v and u == 1, ('E_BOUNDARY', p, e, v))
                boundaries[i] += 1

        # በዘይንእስ x ተመለስ እስከ 0፡ ለS1252 እም5778−1252−47።
        if p in (2, 3, 5, 11, 127, 251, 257, 5653, 65521) and (e <= 2 or q*p > LIMIT):
            for k in (118, 121, 1252):
                top = 5778-1252-47 if k == 1252 else TOP-k
                t, u = 0, 1
                for j in range(1, k+1):
                    t, u = step(t, u, top+j, j, p, q)
                prior = None
                for x in range(top, -1, -1):
                    r = verify(x, k, t, u, 'terminal' if k == 1252 else 'descending')
                    restored += (prior == 0 and r != 0)
                    prior = r
                    if x:
                        t, u = step(t, u, x, x+k, p, q)
                require((t, u) == (0, 1), ('E_ORIGIN', p, e, k))

    require(primes == 6542 and moduli > primes and all(boundaries)
            and restored > 0 and zero > restored, 'E_COVERAGE')
    report = dict(schema='sm83-v32-crt-valuation-v1',
                  projectID='PC-BRANCH-SM83-ASSEMBLY-GEEZ', result='PASS',
                  maxModulus=LIMIT, maxTop=TOP, primes=primes, primePowers=moduli,
                  groups=counts, checks=sum(counts.values()), zero=zero,
                  zeroToNonzero=restored, valuationOffsets=[-1, 0, 1],
                  reachable=boundaries, inputFormat='p,e,x,k:<HBHH',
                  inputSHA256=inputs.hexdigest(), outputFormat='t,u,r:<BHH',
                  outputSHA256=outputs.hexdigest(), targetNativeExecuted=False,
                  fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
