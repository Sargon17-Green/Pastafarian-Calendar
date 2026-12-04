#!/usr/bin/env python3
"""Independent ascending first-position insertion oracle; no production imports.

A word has prescribed multiplicities and ordered first and last occurrences.
For a fixed old word, insert k copies of the next label after a old symbols,
where a >= index of the old last label's first occurrence (one-based).
The last new copy must follow the last old symbol. For a<n and k>=2,
there are C(n-a+k-2,k-2) insertions; for a=n exactly one; for k=1
and a<n none. The first new occurrence is at a+1. The ascending prefix
sum over old first indices is independent of the descending in-place code.
Appending omitted labels as consecutive blocks injects every partial word
into the full word family. For reachable suffix states prepend their fixed
legal prefix; the same append injection covers partial suffix words.
"""
import hashlib
import itertools
import math
import json
import sys
sys.set_int_max_str_digits(7000)

PROFILE = (115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,97,115,96,107,61,106,115,119,39,84,103,115,107,55,119,97,50,122,110,81,54,101,83,88,40,25,77,98,122,105)
P = 2122


def insertion(profile, root_bound=None):
    n = profile[0]
    dp = {1: 1}
    for k in profile[1:]:
        next_dp = {}
        prefix = subtotal = 0
        for a in range(n+1):
            prefix += dp.get(a, 0)
            t = n-a
            ways = 1 if t == 0 else (math.comb(t+k-2,k-2) if k >= 2 else 0)
            cell = prefix * ways
            subtotal += cell
            if root_bound is not None:
                assert max(prefix, cell, subtotal) <= root_bound
            if cell:
                next_dp[a+1] = cell
        dp = next_dp
        n += k
    return sum(dp.values())


def brute(profile):
    symbols = tuple(i for i,k in enumerate(profile) for _ in range(k))
    count = 0
    for w in set(itertools.permutations(symbols)):
        first = [w.index(i) for i in range(len(profile))]
        last = [len(w)-1-w[::-1].index(i) for i in range(len(profile))]
        count += first == sorted(first) and last == sorted(last)
    return count


def legal(state):
    counts, opened, closed = state
    for i, c in enumerate(counts[:opened+1]):
        if c and (c != 1 or i == closed):
            nxt = list(counts)
            nxt[i] -= 1
            yield tuple(nxt), max(opened,i+1), closed+(c==1)


def state_checks(profile):
    from functools import lru_cache
    @lru_cache(None)
    def count(state):
        return sum(map(count,legal(state))) if sum(state[0]) else 1
    root = (profile,0,0)
    T = count(root)
    visited = set()
    stack = [root]
    while stack:
        state = stack.pop()
        if state in visited:
            continue
        visited.add(state)
        stack.extend(legal(state))
        counts,opened,closed = state
        assert count(state) <= T
        if closed == len(counts):
            continue
        active = counts[closed:opened]
        future = counts[opened:]
        if not active:
            assert insertion(counts[closed:], T) == count(state)
            continue
        n,base = active[0],1
        for k in active[1:]:
            n += k
            base *= math.comb(n-1,k-1)
            assert base <= T
        # Already-open active skeleton: no constraint on first insertion.
        dp = {0: 1}
        for k in future:
            prefix = subtotal = 0
            nxt = {}
            for a in range(n+1):
                prefix += dp.get(a,0)
                t = n-a
                ways = 1 if not t else (math.comb(t+k-2,k-2) if k >= 2 else 0)
                v = prefix*ways
                subtotal += v
                assert max(prefix,v,subtotal,base*subtotal) <= T
                if v:
                    nxt[a+1] = v
            dp,n = nxt,n+k
        assert base*sum(dp.values()) == count(state), state
    return len(visited)


def main():
    cases = states = 0
    for m in range(2,5):
        for profile in itertools.product(range(1,4), repeat=m):
            if sum(profile) <= 8:
                assert insertion(profile) == brute(profile), profile
                cases += 1
                states += state_checks(profile)
    assert len(PROFILE) == 45 and sum(PROFILE) == 4244
    assert hashlib.sha256(','.join(map(str,PROFILE)).encode()).hexdigest() == '6d64022344c04935e6423aa6f96b285098d35b9b5ecb4b8c57a4c7149773a134'
    T = insertion(PROFILE)
    W = T.bit_length()
    B = len(str(T))
    assert (W,B) == (22470,6765)
    assert insertion(PROFILE,T) == T
    # Every positive numerator/denominator prefix <= final full product.
    # All k<=121, n<=4243; maximum is attained at maximal n,k.
    numerator = math.prod(range(4243-121+1,4244))
    denominator = math.factorial(121)
    # Tail weights and pre-division products: C(t+k-2,k-2) <= 2^4364,
    # multiplied by at most 4364 (<2^13) before the exact division.
    weight_intermediate_bits = 4364+13+1
    assert max(numerator.bit_length(),denominator.bit_length(),weight_intermediate_bits) < W
    m,n,p=len(PROFILE),sum(PROFILE),P
    Q=1+(p-1)*m
    scalar=256*(Q*((m+1)*(n+1)+n+m+1)+p*(m+1)**2+n+p+1)
    chars=4*B+8*m+8*p+256
    bit=16*(W+1)**2*scalar+32*chars*(W+1)**2
    payload_original_shape=W*(3*(n+1)+4*m+p+128)+8*chars+16*(W+1)
    # Add an explicit conservative cache-key numeric payload term.
    key_bits=2*(2048+1)*(m+3)*13
    payload=payload_original_shape+key_bits
    # Core numeric value slots: old/new DP arrays + both LRU caches,
    # including one transient insertion in each cache.
    assert 2*(n+1)+2*(2048+1) <= 3*(n+1)
    print(json.dumps(dict(small_bruteforce_cases=cases,small_reachable_states=states,root_sha256=hashlib.sha256(str(T).encode()).hexdigest(),B=B,W=W,Q=Q,scalar=scalar,chars=chars,bit=bit,payload=payload,payload_original_shape=payload_original_shape,key_bits=key_bits,numerator_bits=numerator.bit_length(),denominator_bits=denominator.bit_length(),weight_intermediate_bits=weight_intermediate_bits,verdict='PASS_NUMERICAL_CHECKS_ONLY'),indent=2))


if __name__ == '__main__':
    main()
