"""கட்டம் 55. செயற்கை ஆண்டு எல்லைகளும் நேரடித் தரவரிசைச் சோதனைகளும்."""
import json
import sys
from collections import Counter
from itertools import combinations
from math import comb, perm
from pathlib import Path

if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(30000)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'stage-54/verification'))
from model54 import at_most, check, distinct, lengths, partition, structure
from weave54 import weave
from audit54 import parse

# தொடக்கம், இடைவெளிகளின் எண்ணிக்கை, துண்டுகள், மாதங்கள்.
# இரண்டிலும் கணக்கு நாள் முதல் உள் வாயில். இவை இயல்பான வாயில் தேடலின்
# சான்றுகளாகப் பயன்படுத்தப்படுவதில்லை. கடைசி இடைவெளி முறையே 42, 66.
CASES = {252: (126, 6, 6, 3), 5778: (15, 137, 17, 47)}


def probes(size):
    return sorted({0, 1, (size+1)//2, size, size+1})


def tests():
    for g, k, r in [(6, 6, None), (17, 6, None), (17, 6, 8), (17, 17, 1),
                    (137, 17, None), (137, 17, 1), (137, 17, 136)]:
        shift = 1 + int(r is not None)
        size = comb(g-shift, k-shift)
        for q in probes(size):
            sql = f"""(SELECT jsonb_build_array(family_size,parts)
                FROM stage54.partition_at({g},{k},{r or 'NULL'},{q}))"""
            yield ['part', g, k, r, q], sql, (
                [size, partition(g, k, r, q)] if 1 <= q <= size else None)
    for n, k in [(17, 6), (17, 17), (47, 3), (47, 47)]:
        size = perm(n, k)
        for q in probes(size):
            call = (f'cutlet_names_unrank(17,{k},{q})' if n == 17 else
                    f'month_names_ranked({k},NULL,{q})')
            yield ['name', n, k, q], 'pastafari_sql_tamil.'+call, (
                distinct(n, k, q) if 1 <= q <= size else None)
    for d in (252, 253, 5778):
        low = (d+122)//123
        for q in probes(48-low):
            yield ['months', d, q], f'pastafari_sql_tamil.month_count_by_rank({d},{q})', (
                low+q-1 if 1 <= q <= 48-low else None)
    for d, m in [(252, 3), (252, 47), (253, 4), (5778, 47)]:
        rem = d-4*m
        size = at_most(m, rem)-at_most(m, rem-1)
        yield ['size', d, m], f'stage47_patch.virtuallegacylist({d},{m})', size
        for q in probes(size):
            yield ['lengths', d, m, q], f'stage47_patch.itemat1({d},{m},{q})', (
                lengths(d, m, q) if 1 <= q <= size else None)
    # இரண்டு மாதங்களின் ஒவ்வொரு சாத்தியமான நெசவையும் நேரடியாக எண்ணுக.
    words = sorted([1 if j in ones else 2 for j in range(8)]
                   for ones in combinations(range(8), 4) if 0 in ones and 7 not in ones)
    yield ['ways'], 'stage49_patch.ways(ARRAY[4,4])', len(words)
    for q in range(len(words)+2):
        yield ['word', q], f'pastafari_sql_tamil.month_weaving_ranked(ARRAY[4,4],NULL,{q})', (
            words[q-1] if 1 <= q <= len(words) else None)
    # ஒரே மாதம் இடைவிட்டு வரும்போதும் முன்னொட்டின் நிகழ்வெண் மட்டும் நாள்.
    for pos in range(14):
        sql = f"""(SELECT jsonb_build_array(guess,patched) FROM
          stage51_patch.resolve_day(-6,{pos-7},ARRAY[1,2,3,1,2,3,1,2,3,1,2,3]))"""
        yield ['day', pos], sql, ([pos, (pos+2)//3] if 1 <= pos <= 12 else None)
    # 5779..5781 நாள்களுக்கும் இடைவெளிகள் அனைத்தும் தனித்தனியே செல்லும்.
    # ஆகவே 5778 என்ற மொத்த நாள் எல்லையை மீறியதே மறுப்புக்குக் காரணம்.
    for d in range(5779, 5782):
        sql = f"""jsonb_build_array(stage54.build_structure(42,1,
          ROW(5000,0,137,0,{d})::pastafari_sql_tamil.year_rec,
          ARRAY(SELECT (42*i)::numeric FROM generate_series(0,136) i)||ARRAY[{d}::numeric]),
          pastafari_sql_tamil.month_count_by_rank({d},1),
          stage47_patch.virtuallegacylist({d},47),
          stage49_patch.ways(array_fill(123,ARRAY[46])||ARRAY[{d-5658}]))"""
        yield ['rejected', d], sql, [None]*4


def annual_sql(d):
    start, g, k, m = CASES[d]
    # முழு அமைப்பை ஒரே முறை உருவாக்கி அதிலிருந்தே மீதிச் சோதனைகளைச் செய்.
    return f"""
    WITH inputs AS MATERIALIZED (
      SELECT ROW(5000,0,{g},{start},{start+d})::pastafari_sql_tamil.year_rec AS y,
        ARRAY(SELECT ({start}+42*i)::numeric FROM generate_series(0,{g-1}) i)
          ||ARRAY[{start+d}::numeric] AS gates, {start+42}::numeric AS c
    ), built AS MATERIALIZED (
      SELECT *,stage54.build_structure(c,{start+d},y,gates) AS st FROM inputs
    ), counted AS MATERIALIZED (
      SELECT *,stage49_patch.ways((st).month_lengths) AS n FROM built
    )
    SELECT jsonb_build_object('structure',st,'gates',gates,'c',c,
      'n',n,'q',stage54.pick(stage54.sauceWithScars(c,{start+1}),4,32,n),
      'valid',stage54.valid_structure(y,gates,c,st),
      'duplicate_cutlets',stage54.valid_structure(y,gates,c,jsonb_populate_record(st,
        jsonb_build_object('cutlet_name_indices',array_fill(1,ARRAY[{k}])))),
      'duplicate_months',stage54.valid_structure(y,gates,c,jsonb_populate_record(st,
        jsonb_build_object('month_name_indices',array_fill(1,ARRAY[{m}])))),
      'wrong_word',stage54.valid_structure(y,gates,c,jsonb_populate_record(st,
        jsonb_build_object('month_weaving',array_fill(1,ARRAY[{d}])))),
      'missing_gate',stage54.valid_structure(y,gates,c,jsonb_populate_record(st,
        jsonb_build_object('cutlet_partition',ARRAY[{g-k+1}]||array_fill(1,ARRAY[{k-1}])))),
      'days',(SELECT jsonb_agg(jsonb_build_array(j,a.guess,a.patched) ORDER BY j)
        FROM generate_series(1,{d}) j CROSS JOIN LATERAL
          stage51_patch.resolve_day({start+1},{start}+j,(st).month_weaving) a
        WHERE j<=16 OR j>{d-16} OR j%97=0))
    FROM counted;"""


def run(query, db):
    values = []
    for i, (key, expr, _) in enumerate(tests()):
        values.append(f"({i},jsonb_build_array('{json.dumps(key)}'::jsonb,{expr}))")
    sql = "SELECT item FROM (VALUES "+",\n".join(values)+") v(i,item) ORDER BY i;"
    query(db, 'edges', sql, save='edges.jsonl')
    for d in CASES:
        query(db, f'edges-{d}', annual_sql(d), save=f'edges-{d}.jsonl')


def equal(actual, expected, key):
    # JSON இல் true மற்றும் 1 ஒன்றாக ஏற்கப்படக் கூடாது.
    check(json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True),
          ('எல்லைச் சோதனையில் வேறுபாடு', key))


def verify(read):
    rows = list(map(parse, read('edges.jsonl').splitlines()))
    expected = list(tests())
    check(len(rows) == len(expected), 'எல்லைச் சோதனை எண்ணிக்கை')
    stats = Counter()
    for row, (key, _, answer) in zip(rows, expected):
        equal(row, [key, answer], key)
        stats[key[0]] += 1
    years = []
    for d, (start, g, k, m) in CASES.items():
        lines = read(f'edges-{d}.jsonl').splitlines()
        check(len(lines) == 1, ('ஆண்டு அமைப்புகளின் எண்ணிக்கை', d))
        row = parse(lines[0])
        gates = [start+42*i for i in range(g)]+[start+d]
        st = structure(start+42, 5000, gates)
        check((st['cutlet_count'], st['month_count']) == (k, m), ('எல்லை எண்ணிக்கை', d))
        check(st['cutlet_partition'][0] == 1 and len(set(st['cutlet_name_indices'])) == k
              and len(set(st['month_name_indices'])) == m, ('உள் வாயில் அல்லது பெயர்கள்', d))
        n, q, word = weave(st['month_lengths'], st.pop('sauce'))
        st['month_weaving'] = word
        st['year_data'] = dict(year_number=5000, open_gate_index=0, close_gate_index=g,
                               open_gate_day=start, close_gate_day=start+d)
        seen = Counter()
        days = []
        for j, month in enumerate(word, 1):
            seen[month] += 1
            if j <= 16 or j > d-16 or j % 97 == 0:
                days.append([j, j, seen[month]])
        check([seen[i] for i in range(1, m+1)] == st['month_lengths'], ('மாத எண்ணிக்கை', d))
        # ஆறு இடைவெளிக்கும் ஆறு துண்டுக்கும் ஒரே பிரிப்பு மட்டுமே உண்டு.
        want = dict(structure=st, gates=gates, c=start+42, n=n, q=q, valid=True,
                    duplicate_cutlets=False, duplicate_months=False, wrong_word=False,
                    missing_gate=(g == k), days=days)
        check(type(row) is dict and row.keys() == want.keys(), ('ஆண்டு புலங்கள்', d))
        for key in want:
            equal(row[key], want[key], (d, key))
        years.append(dict(days=d, gaps=g, cutlets=k, months=m, positions=len(days),
                          count_digits=len(str(n)), rank_digits=len(str(q))))
    return dict(tests=dict(stats), synthetic=years)
