# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ውሑድ ምግዓዝ ለበበወገን በወሰነ ዕቀት ዘድምር ወዘc በአሐዱ ዝክር።"""
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate

from sm83_v32_crt_sweep import check


class Curve:
    """Σ min(R,x) ለብዙኅ R።"""

    def __init__(self, values):
        count = Counter(values)
        self.keys = sorted(count)
        self.sums = list(accumulate((v*count[v] for v in self.keys), initial=0))
        self.counts = list(accumulate((count[v] for v in self.keys), initial=0))

    def __call__(self, r):
        i = bisect_right(self.keys, r)
        return self.sums[i]+r*(self.counts[-1]-self.counts[i])


def widths(s, lengths):
    return tuple(accumulate((a-1 for a in lengths[:-1]), initial=s))


class Space:
    def __init__(self, s, lengths):
        y = widths(s, lengths)
        self.y = y
        # በወሰን d ማእከለ d ወd+1፡ ድምር j ይሐልፍ እመ d < y[j-1]።
        demand = [len(y)-1-bisect_right(y, d) for d in range(y[-1])]
        self.prefix = Curve(demand)
        groups = defaultdict(list)
        for j, t in enumerate(lengths):
            if j and t > 2:
                groups[t-1].append(y[j])
        self.buckets = []
        for g in sorted(groups):
            levels = groups[g]
            if len(levels) == 1:
                continue
            lo, hi, top = levels[0], levels[-2], levels[-1]
            # አሐዱ ግብር ዘቀደመ ወካልእ ዘይትሎ ለx ሶበ lo−x≤d<top−x።
            cap = [max(0, min(hi, top-d-1)-max(1, lo-d)+1) for d in range(top)]
            # ለነፍስ ወከፍ ትራፍ b ይሠየም ወሰን d≡b በበዕቀት ዘc።
            self.buckets.append((g, [
                (Curve(a+c for a, c in zip(demand[b:top:g], cap[b::g], strict=True)),
                 Curve(demand[b:top:g])) for b in range(g)]))
        check(len(self.buckets) <= 2, 'E_GROUP_LIMIT')

    def at(self, r):
        check(r >= 0, 'E_R')
        hits = [min(full(r)-reserved(r) for full, reserved in curves)
                for g, curves in self.buckets]
        return (self.prefix(r), *(hits+[0]*(2-len(hits))))


def trace(s, lengths, stats):
    # እምቍጽረ ብዜት አንሥእ ለበበk ዘይዐቢ ቍጽረ ብዜት በአሐዱ መስመር።
    lengths = tuple(lengths)
    y = widths(s, lengths)
    counts, first = Counter(), Counter()
    p = a = arithmetic = 0
    for j, (length, (products, pairs, adds)) in enumerate(zip(lengths, stats, strict=True)):
        g = length-1
        check(0 <= products <= (y[j] if j and g > 1 else 0)
              and products <= pairs <= 4*products
              and 0 <= adds <= (y[j-1] if j else 0), 'E_COUNTS')
        if j and g > 1:
            counts[g] += products
            first[g] = max(first[g], products)
        p += products
        a += adds
        arithmetic += 4*pairs+8*adds
        hits = [counts[k]-first[k] for k in repeated(lengths[:j+1])]
        check(len(hits) <= 2, 'E_HITS')
        yield (arithmetic, p, a, *(hits+[0]*(2-len(hits))))


@lru_cache(None)
def repeated(lengths):
    return sorted(g for g, n in Counter(t-1 for t in lengths[1:] if t > 2).items() if n > 1)


def transfers(data, room):
    _, products, adds, c1, c2 = data
    u, h1, h2 = room
    # ነፍስ ወከፍ ድምር ዘኢተዐቀበ ይሰጥ በብዙኅ አሐደ መካነ ለበበክፍል።
    extra = max(0, u-adds)
    hits = min(c1, h1+extra)+min(c2, h2+extra)
    return products-hits, max(0, adds-u)


def charge(data, room):
    reads, spills = transfers(data, room)
    return data[0]+16*reads+32*spills


def kara(x, y):
    # ለ2^k≤y<2^(k+1) በመስመር ርቱዕ አሐብር ክልኤ ወሰን ዘ2·(3/2)^k።
    if x < y:
        x, y = y, x
    k = y.bit_length()-1
    return (x*3**k*(y+2**k)+4**k-1)//4**k
