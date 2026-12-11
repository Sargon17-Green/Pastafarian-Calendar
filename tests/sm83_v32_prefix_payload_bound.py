# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ወሰነ ዝክር ለቍጽራተ U_0,...,U_(m−1) ባሕቲቶሙ።

U_(j−1)(d) ክፍለ ድምር ዘF_(j−1) ውእቱ። እስመ F_(j−1)(k)≥0፡
U_(j−1)(d) ≤ N_j ቍጽረ ሕጋውያን ሥርዓታት
ዘቀዳማይ j ምልክታት። ለm=0 አልቦ U።

r_i=L_(i−1) ለ1≤i≤m፡ r_0=5778−Σ L_i ≥ S። ወስክ r_0−S
ግብራተ ሰንሰለተ S በጥንተ ነፍስ ወከፍ ሥርዓት። በመንሥኦቶሙ ይትመለስ
ቀዳሚ ሥርዓት፡ እንከ ቍጽሩ ኢይንእስ።

h_i=Σ_(k<i)r_k፡ T_i=Σ_(k≤i)p_k። በዘእንበለ ሕገ ቀዳሚ ግብር
ቍጽረ ምርጫ ለምትህብራ ሰንሰለተ i ውእቱ C(h_i+r_i,r_i)።
ለi≥2 ድኅራዊ ግብር ዘi ይኹን ድኅረ ኵሉ፡ እንከ ክፍለ ምርጫ
r_i/(h_i+r_i) ባሕቲቱ ይተርፍ። ለi=1 ንኅድግ ዝንተ ገድበ።

አብዝኅ C(h_i+r_i,r_i) በ(T_(i−1)/T_i)^h_i · (p_i/T_i)^r_i።
ፍሬሁ ኢይዓቢ እም1፡ ወበብዝኅ ይበጽሕ B(h_i,r_i) ሶበ
p_i/T_i=r_i/(h_i+r_i)። ለh,r>0 ይንእስ B እንዘ ይበዝኅ h፡
B(h+1,r)/B(h,r)=(1+1/h)^h / (1+1/(h+r))^(h+r) < 1።
ለi≥2 እስመ h_i≥5778−123(48−i)≥120 ይበቅዕ B(120,r_i)።
በብዜተ እሉ እም1 እስከj ይትሠረዙ T_1,...,T_(j−1)፡

N_j ≤ ∏_(i=0..j)(T_j/p_i)^r_i · ∏_(i=2..j)[B(120,r_i)·r_i/(123i−3)]።

ወሰን ዘነፍስ ወከፍ U ይኹን 1+floor(log2 N_j / 8)። ድምረ
እሉ ኢይዓቢ እም m+floor(Σ_j log2 N_j / 8)።
"""

import json
import sys
from fractions import Fraction
from functools import lru_cache
from itertools import accumulate
from math import comb, prod
from pathlib import Path


PROJECT = "PC-BRANCH-SM83-ASSEMBLY-GEEZ"
TOTAL, MAX_M, MIN_L, MAX_L = 5778, 47, 2, 123
SCALE = 32
# p_i>0 ባሕቲቱ ይደልዎ። እሉ ሚዛናት ኢኮኑ ገድበ ምእትዋት።
P = [1265] + [123]*34 + [113, 82, 56, 35, 20, 10, 4] + [2]*6
T = list(accumulate(P))
H = TOTAL - MAX_L * (MAX_M - 1)


def lower(a, b):
    """floor(32 log2(a/b)) ለa≥b>0 በቍጽር ምሉእ።"""
    if not a >= b > 0:
        raise ArithmeticError("E_RATIO")
    return (a**SCALE // b**SCALE).bit_length() - 1


def upper(q):
    """ceil(32 log2 q) ለq>0።"""
    a, b = q.numerator, q.denominator
    if a < b:
        return -lower(b, a)
    return ((a**SCALE - 1) // b**SCALE).bit_length()


@lru_cache(None)
def binomial_loss(r):
    # floor(32 log2(1/B(H,r)))።
    return lower((H+r)**(H+r), comb(H+r, r) * H**H * r**r)


def loss(i, r):
    if i == 1:
        return 0
    # h_i+r_i ≥ 5778−123(47−i)።
    return binomial_loss(r) + lower(TOTAL - MAX_L * (MAX_M-i), r)


def bound(m):
    # A_i=∏_(j=max(1,i)..m)(T_j/p_i)። በr_0=5778−Σ_(i≥1)r_i
    # ∏ A_i^r_i = A_0^5778 · ∏_(i≥1)(A_i/A_0)^r_i።
    factors = []
    for i in range(m+1):
        totals = T[max(1, i):m+1]
        factors.append(Fraction(prod(totals), P[i]**len(totals)))
    baseline = TOTAL * upper(factors[0])
    value = baseline
    choices = []
    for i in range(1, m+1):
        # ለነፍስ ወከፍ i ንኅረይ ዘይዓቢ። ኢይደሉ እሉ ምርጫት
        # በአሐዱ ምእትው ከመ ይትረከቡ። ክፍለ i ይትደገም m−i+1 ጊዜ።
        rate = upper(factors[i] / factors[0])
        best, length = max((r*rate - (m-i+1)*loss(i, r), r)
                           for r in range(MIN_L, MAX_L+1))
        value += best
        choices.append(length)
    return dict(m=m, baselineScaled=baseline, maximizingLengths=choices,
                sumLog2UpperScaled=value, prefixPayloadUpperBytes=m + value//(8*SCALE))


def main():
    output, = map(Path, sys.argv[1:])
    if len(P) != MAX_M+1 or min(P) < 1 or H <= 0:
        raise ValueError("E_WEIGHTS")
    rows = [bound(m) for m in range(MAX_M+1)]
    peak = max(rows, key=lambda row: row["prefixPayloadUpperBytes"])
    if rows[0]["prefixPayloadUpperBytes"] != 0 or (
            peak["m"], peak["sumLog2UpperScaled"], peak["prefixPayloadUpperBytes"]
    ) != (47, 24836640, 97065):
        raise ArithmeticError("E_BOUND")
    report = dict(schema="sm83-v32-prefix-payload-bound-v1", projectID=PROJECT,
                  result="PASS", scope="U_VALUES_ONLY", totalLimit=TOTAL,
                  maxM=MAX_M, minL=MIN_L, maxL=MAX_L, weights=P, log2Scale=SCALE,
                  binomialPriorLower=H, bounds=rows, peakM=peak["m"],
                  prefixPayloadUpperBytes=peak["prefixPayloadUpperBytes"],
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("result", "scope", "peakM",
                                             "prefixPayloadUpperBytes")}))


if __name__ == "__main__":
    main()
