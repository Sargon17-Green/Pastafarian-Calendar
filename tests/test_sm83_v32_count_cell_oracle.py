"""ሰማዕተ count ዘርእሱ፡ ድምረ ሕጋውያን ወrow recurrence።"""
from functools import lru_cache
from math import comb, factorial


def suffix(S, lengths):
    lengths = tuple(lengths)
    @lru_cache(None)
    def f(j, x):
        if j == len(lengths): return 1
        v = lengths[j] - 1
        return sum(comb(t + v - 1, v - 1) * f(j + 1, t + v) for t in range(x + 1))
    return f(0, S)


def enumerate_words(lengths):
    result = 0
    counts = [0] * len(lengths)
    def visit(first, last):
        nonlocal result
        if counts == list(lengths):
            result += 1
            return
        for j, limit in enumerate(lengths):
            if counts[j] == limit: continue
            if counts[j] == 0 and j != first: continue
            if counts[j] == limit - 1 and j != last: continue
            counts[j] += 1
            visit(first + (counts[j] == 1), last + (counts[j] == limit))
            counts[j] -= 1
    visit(0, 0)
    return result


def scaled_suffix(S, lengths, diagonal, active, j):
    v = [r - 1 for r in lengths]
    y = [S]
    for r in v: y.append(y[-1] + r)
    x = y[j] - diagonal
    coefficient = factorial(x) // factorial(y[active] - diagonal)
    for r in v[active:j]: coefficient //= factorial(r)
    return coefficient * suffix(x, lengths[j:])


def schedule_profile(add_hl_T=8):
    lengths = [123] * 46 + [120]
    v = [x - 1 for x in lengths]; y = [0]
    for x in v: y.append(y[-1] + x)
    active, cells, ratios, divisions = len(v) - 1, 0, 0, 0
    largest = 0
    suffix_cells = suffix_ratios = suffix_divisions = 0
    for diagonal in range(y[-2], -1, -1):
        while active and y[active - 1] >= diagonal: active -= 1
        base = y[active] - diagonal or v[active]
        for j in range(len(v) - 1, active - 1, -1):
            x = y[j] - diagonal; cells += 1
            if diagonal <= 2900: suffix_cells += 1
            if j == len(v) - 1:
                raw = [] if x == 0 else [(x + v[j], base)]
            else:
                raw = ([(x, base)] if x else []) + [(v[j], x + v[j])]
            for n, d in raw:
                largest = max(largest, n, d)
                if n != d:
                    ratios += 1
                    divisions += d != 1
                    if diagonal <= 2900:
                        suffix_ratios += 1
                        suffix_divisions += d != 1
    widths = [991, 994, 1000, 1002]
    # ነፍስ ወከፍ byte 8*ADD HL,HL፤ 8 T ለአሐዱ።
    assert add_hl_T == 8
    lower = ratios * sum(widths) * 8 * add_hl_T
    suffix_lower = suffix_ratios * sum(widths) * 8 * add_hl_T
    assert cells == 131929 and ratios == 252662 and largest <= 5778
    assert lower > 8426880000
    return {'S':0,'lengths':lengths,'cells':cells,'nonidentityRatios':ratios,
        'divisionCallsPerModulus':divisions,'largestScalar':largest,'widths':widths,
        'multiplyOnlyLowerT':lower,'budgetT':8426880000,
        'checkpoint2900':{'cells':suffix_cells,'nonidentityRatios':suffix_ratios,'divisionCallsPerModulus':suffix_divisions,'multiplyOnlyLowerT':suffix_lower,'scheduleFitsBudget':suffix_lower<=8426880000},
        'scheduleFitsBudget':False,'nativeFullCountExecuted':False,
        'scope':'FIXED_WIDTH_UNPAIRED_CURRENT_MULTIPLY_ONLY'}
