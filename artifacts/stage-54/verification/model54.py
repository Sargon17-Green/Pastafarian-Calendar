"""கட்டம் 54. நெசவுக்கு முந்தைய ஆண்டு அமைப்பை முழு எண்களில் மீள்கணக்கிடு."""
import re
import sys
from itertools import pairwise
from math import comb, perm
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents
            if (p / 'sql/01_source_language_catalog.sql').is_file())
sys.path.insert(0, str(ROOT / 'artifacts/stage-42/canonical-discovery21'))
sys.path.insert(0, str(ROOT / 'artifacts/stage-54/integration'))
from derive_inputs import sauce
from audit54 import check, pick


def catalog():
    table = (ROOT / 'sql/01_source_language_catalog.sql').read_text(encoding='utf-8')
    pairs = re.findall(r"\('(CUTLET|MONTH)'(?:::text)?,(\d+),'([^']+)'(?:::text)?\)", table)
    names = {'CUTLET': {}, 'MONTH': {}}
    for category, key, value in pairs:
        check(int(key) not in names[category], ('பெயர் எண் நகல்', category, key))
        names[category][int(key)] = value
    for group, n in (('CUTLET', 17), ('MONTH', 47)):
        check(set(names[group]) == set(range(1, n+1)) and len(set(names[group].values())) == n,
              ('பெயர்ப் பட்டியல் பிழை', group))
    return names


NAMES = catalog()
CUTLETS, MONTHS = NAMES['CUTLET'], NAMES['MONTH']


def partition(g, k, fixed, q):
    # ஒரு கட்டாயப் பிரிப்பானைத் தனியே வைத்தால் மற்ற இடங்களில் தேர்வு
    # செய்ய வேண்டியவை k−2. எதிர்வரிசை எண்ணை ஈருறுப்புக் கெழுக்களாகப் பிரி.
    sites = [i for i in range(1, g) if i != fixed]
    count = k-1-int(fixed is not None)
    size = len(sites)
    reverse = comb(size, count)-q
    check(0 <= reverse < comb(size, count), 'துண்டு வரிசை எண்')
    cuts = [0, g] if fixed is None else [0, fixed, g]
    upper = size
    for j in range(count, 0, -1):
        low, high = j-1, upper
        while high-low > 1:
            mid = (low+high)//2
            if comb(mid, j) <= reverse:
                low = mid
            else:
                high = mid
        reverse -= comb(low, j)
        cuts.append(sites[size-1-low])
        upper = low
    parts = [b-a for a, b in pairwise(sorted(cuts))]
    check(reverse == 0 and len(parts) == k and min(parts) > 0 and sum(parts) == g,
          'துண்டுப் பிரிப்பு')
    return parts


def distinct(n, k, q):
    # வலப்புறத்திலிருந்து மாறும் அடிமானங்களில் இலக்கங்களைப் பிரித்தெடுக்கிறோம்.
    number = q-1
    digits = []
    for radix in range(n-k+1, n+1):
        number, last = divmod(number, radix)
        digits.append(last)
    check(number == 0, 'பெயர் வரிசை எண்')
    unused = list(range(1, n+1))
    return [unused.pop(i) for i in reversed(digits)]


def at_most(n, t):
    # ஒவ்வொரு மாதத்திலும் நான்கைக் கழித்தால் மீதிகள் 0 முதல் 119 வரை.
    # மொத்தம் t வரை அனுமதிக்கும் வரிசைகளின் எண்ணிக்கைக்குச் சேர்த்தல்,
    # விலக்கல் சூத்திரம். மேல் பாதியில் இலக்கங்களின் பூர்ப்பை எடுக்கிறோம்.
    if t < 0:
        return 0
    if t >= 119*n:
        return 120**n
    if 2*t >= 119*n:
        return 120**n-at_most(n, 119*n-t-1)
    return sum((-1)**i * comb(n, i) * comb(n+t-120*i, n) for i in range(t//120+1))


def lengths(days, months, q):
    rest = days-4*months
    check(1 <= q <= at_most(months, rest)-at_most(months, rest-1), 'மாத நீள வரிசை எண்')
    answer = []
    for n in range(months-1, -1, -1):
        # முதல் இலக்கம் x ஐ விடச் சிறிய எல்லா வரிசைகளுக்கும்
        # rest−x < பின்னொட்டின் கூட்டுத்தொகை ≤ rest.
        base = at_most(n, rest)
        a, b = 0, 120
        while b-a > 1:
            x = (a+b)//2
            if base-at_most(n, rest-x) < q:
                a = x
            else:
                b = x
        rest -= a
        q -= base-at_most(n, rest)
        answer.append(a+4)
    check(q == 1 and rest == 0 and sum(answer) == days, 'மாத நீளப் பிரிப்பு')
    return answer


def structure(c, yr, gates):
    check(type(c) is int and type(yr) is int and 7 <= len(gates) <= 138
          and all(type(day) is int for day in gates)
          and all(42 <= y-x <= 963 for x, y in pairwise(gates))
          and 252 <= gates[-1]-gates[0] <= 5778, ('ஆண்டு வாயில்கள்', yr))
    g, days = len(gates)-1, gates[-1]-gates[0]
    bowls, order = sauce(c, gates[0]+1)
    s = dict(bowls=bowls, order=order)
    fixed = next((i for i in range(1, g) if gates[i] == c), None)
    k = 5+pick(s, 2, 20, min(g, 17)-5)
    offset = 1+int(fixed is not None)
    parts = partition(g, k, fixed, pick(s, 2, 21, comb(g-offset, k-offset)))
    first = (days+122)//123
    m = first-1+pick(s, 3, 30, 48-first)
    rem = days-4*m
    size = at_most(m, rem)-at_most(m, rem-1)
    return dict(cutlet_count=k, cutlet_partition=parts,
                cutlet_name_indices=distinct(17, k, pick(s, 5, 22, perm(17, k))),
                month_count=m, month_lengths=lengths(days, m, pick(s, 3, 31, size)),
                month_name_indices=distinct(47, m, pick(s, 5, 33, perm(47, m))), sauce=s)
