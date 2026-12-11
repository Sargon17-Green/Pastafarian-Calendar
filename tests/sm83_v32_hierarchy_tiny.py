# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ፍትነተ ኵሉ ዕፅ ዘንኡሳን ምእትዋት ወምምላሰ H በብዜተ መንገድ።"""
import json
import sys
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb, factorial, gcd, isqrt, prod
from pathlib import Path


def check(ok, code):
    if not ok:
        raise ArithmeticError(code)


def exact(x, y):
    q, r = divmod(x, y)
    check(r == 0 and q > 0, 'E_DIV')
    return q


def event_count(s, lengths, d):
    # ቀዳሚ ግብር ዘድኅራዊ ምልክት ይኹን በመካን ≤j+d እምዜሮ።
    sizes = (s, *lengths)
    latest = len(lengths)-1+d

    @lru_cache(None)
    def walk(counts):
        if counts == sizes:
            return 1
        if not counts[-1] and sum(counts) > latest:
            return 0
        total = 0
        for i, end in enumerate(sizes):
            if counts[i] >= end:
                continue
            if i >= 2 and not counts[i] and not counts[i-1]:
                continue
            if i and counts[i]+1 == end and counts[i-1] < sizes[i-1]:
                continue
            total += walk(counts[:i]+(counts[i]+1,)+counts[i+1:])
        return total

    return walk((0,)*len(sizes))


def witness(s, lengths, d):
    v = [r-1 for r in lengths]
    y = [s+sum(v[:i]) for i in range(len(v)+1)]
    h = []
    for j in range(len(v)):
        if y[j+1] <= d:
            continue
        u = event_count(s, lengths[:j+1], d)
        # ካልእ ስሌት በኵሉ d_0≤…≤d_j≤d።
        mass = 0
        for row in combinations_with_replacement(range(d+1), j+1):
            if all(t <= y[i] for i, t in enumerate(row)):
                mass += prod(comb(y[i]-t+v[i]-1, v[i]-1) for i, t in enumerate(row))
        check(u == mass, 'E_MASS')
        divisor = factorial(y[j+1]-d)*prod(map(factorial, v[j+1:]))
        h.append(u*exact(factorial(y[-1]-d), divisor))
    return h


def partitions(labels):
    # ቀዳሚ አባል ይወስን ሥርዓተ አካፍል።
    if not labels:
        yield ()
        return
    for groups in partitions(labels[:-1]):
        yield groups+(labels[-1:],)
        for i, group in enumerate(groups):
            yield groups[:i]+(group+labels[-1:],)+groups[i+1:]


def trees(labels):
    if len(labels) == 1:
        yield labels[0]
        return
    for groups in partitions(labels):
        if len(groups) >= 2:
            yield from product(*(trees(group) for group in groups))


def tree_count(n):
    # ለF(x) ዘቍጽረ ዕፅ፡ 2F=x+exp(F)−1። እንከ F′=1+(2F−x)F′።
    counts = [0, 1]
    for j in range(1, n):
        counts.append(sum(comb(j, i)*(2*counts[i]-(i == 1))*counts[j+1-i]
                          for i in range(1, j+1)))
    return counts[n]


def max_weight(h):
    # ኵሎ ዕፀወ ዘማእሰር በሥርዓተ Prüfer።
    n = len(h)
    if n == 1:
        return 0, 1
    weights = [[gcd(x, y).bit_length() for x in h] for y in h]
    best = count = 0
    for word in product(range(n), repeat=n-2):
        degree = [1+word.count(i) for i in range(n)]
        score = 0
        for i in word:
            j = degree.index(1)
            score += weights[i][j]
            degree[i] -= 1
            degree[j] -= 1
        a, b = (i for i, k in enumerate(degree) if k)
        best = max(best, score+weights[a][b])
        count += 1
    check(count == n**(n-2), 'E_PRUFER')
    return best, count


def labels_of(tree):
    if isinstance(tree, int):
        yield tree
    else:
        for child in tree:
            yield from labels_of(child)


def encodings(tree, h, parent, path, all_divisors):
    if isinstance(tree, int):
        q = exact(h[tree], parent)
        check(path*q == h[tree], 'E_PATH')
        yield q.bit_length(), 0
        return
    common = gcd(*(h[i] for i in labels_of(tree)))
    top = exact(common, parent)
    choices = {top}
    if all_divisors:
        for i in range(1, isqrt(top)+1):
            if top % i == 0:
                choices.update((i, top//i))
    for q in sorted(choices):
        group = parent*q
        children = [encodings(c, h, group, path*q, all_divisors) for c in tree]
        for parts in product(*children):
            cost = q.bit_length()+sum(x for x, _ in parts)
            discount = (len(tree)-1)*group.bit_length()+sum(y for _, y in parts)
            yield cost, discount


def audit(s, lengths, d):
    h = witness(s, lengths, d)
    n = len(h)
    weight, edges = max_weight(h)
    raw = sum(x.bit_length() for x in h)
    count = checked = 0
    best = None
    labels = tuple(range(n))
    seen = set()
    for tree in trees(labels):
        check(tree not in seen and tuple(sorted(labels_of(tree))) == labels, 'E_LABELS')
        seen.add(tree)
        count += 1
        for cost, discount in encodings(tree, h, 1, 1, n <= 4):
            check(raw-weight <= raw-discount <= cost, 'E_BOUND')
            best = cost if best is None else min(cost, best)
            checked += 1
    check(count == tree_count(n) and checked >= count, 'E_TREES')
    return dict(S=s, L=lengths, d=d, H=h, hierarchies=count, allDivisors=n <= 4,
                encodings=checked, pathProducts=n*checked, spanningTrees=edges,
                rawBits=raw, maximumWeight=weight, lowerBits=raw-weight,
                smallestTestedBits=best)


def main():
    output, = map(Path, sys.argv[1:])
    cases = [(1,[4],0), (2,[4,4],1), (1,[3,4,5],1), (3,[4,4,5,4],2),
             (0,[2,3,2,4,3,4],2), (2,[4]*6,2), (0,[2]*7,0)]
    rows = [audit(*args) for args in cases]
    check([len(r['H']) for r in rows] == list(range(1,8)), 'E_COVERAGE')
    totals = {k: sum(r[k] for r in rows)
              for k in ('hierarchies','encodings','pathProducts','spanningTrees')}
    report = dict(projectID='PC-BRANCH-SM83-ASSEMBLY-GEEZ', result='PASS',
                  schema='sm83-v32-hierarchy-tiny-v1', cases=rows, totals=totals,
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8')
    print(json.dumps(totals))


if __name__ == '__main__':
    main()
