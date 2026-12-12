#!/usr/bin/env python3
"""கட்டம் 54. உண்மை வாயில் நாட்களிலிருந்து ஆண்டுகளைத் தனியே மீள்கணக்கிடுக."""
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / 'artifacts'
_inputs = runpy.run_path(str(SRC / 'stage-42/canonical-discovery21/derive_inputs.py'))
_audit = runpy.run_path(str(SRC / 'stage-54/integration/audit54.py'))
F = _inputs['F']
gap = _inputs['gap']
sauce = _inputs['sauce']
pick = _audit['pick']


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def years(c, last=4996, top=5004, trace=None):
    """5000ஆம் ஆண்டிலிருந்து இரு பக்கங்களுக்கும் நடந்து எல்லைகளையும் இடைவெளிகளையும் தருக."""
    check(all(type(x) is int for x in (c, last, top)) and last <= 5000 <= top,
          'கணக்கீட்டு நாள் முழு எண்ணாகவும் ஆண்டு வரம்பு 5000ஐ உள்ளடக்கியதாகவும் வேண்டும்')
    check(trace is None or isinstance(trace, dict), 'பதிவுக்கு அகராதி தேவை')
    results = {}
    gaps = {}
    days = {0: F}
    low = high = 0

    def extend(index, direction):
        # அடித்தளத்திலிருந்து விலகி மட்டும் புதிய வாயில் நாட்களை உருவாக்குகிறோம்.
        check(index not in days and index * direction > 0, ('வாயில் குறியீடு', index))
        length = gap(index)
        check(42 <= length <= 963, ('இடைவெளி', index, length))
        gaps[index] = length
        days[index] = days[index-direction] + direction * length

    def reach(lower=None, upper=None):
        nonlocal low, high
        while lower is not None and days[low] > lower:
            low -= 1
            extend(low, -1)
        while upper is not None and days[high] < upper:
            high += 1
            extend(high, 1)

    def record(year, pairs, centre, seal):
        # நியம வரம்பையும் வரிசையையும் நேரடியாகப் பயன்படுத்துகிறோம்.
        # பழைய வேட்பாளர்களில் 5779..5781 நாட்கள் தரவரிசையை மாற்றக்கூடாது.
        ordered = sorted((days[b]-days[a], days[a], a, b) for a, b in pairs
                         if b-a >= 6 and 252 <= days[b]-days[a] <= 5778)
        check(ordered and len(ordered) == len(set(ordered)), ('வேட்பாளர் தொகுப்பு', year))
        bowls, order = sauce(c, centre)
        q = pick({'bowls': bowls, 'order': order}, 1, seal, len(ordered))
        check(1 <= q <= len(ordered), ('ஆண்டுத் தரவரிசை', year, q))
        _, _, a, b = ordered[q-1]
        results[year] = {'oi': a, 'ci': b, 'gates': [days[i] for i in range(a, b+1)]}
        if trace is not None:
            trace[year] = {'candidates': [[i, j] for _, _, i, j in ordered], 'rank': q}

    # முதலில் முழுச் சாளரத்தைக் கட்டமைத்துவிட்டுப் பொருத்தமான முனைகளை மட்டும் இணைக்கிறோம்.
    reach(c-5781, c+5781)
    openings = [i for i, d in days.items() if c-5781 <= d < c]
    closings = [i for i, d in days.items() if c <= d <= c+5781]
    record(5000, ((a, b) for a in openings for b in closings), c, 10)
    check(results[5000]['gates'][0] < c <= results[5000]['gates'][-1], '5000ஆம் ஆண்டு')

    # அண்டை ஆண்டுக்குக் குறைந்தது ஆறு இடைவெளிகள். ஒவ்வொன்றும் 42 நாட்களாவது.
    # ஏற்கெனவே கடந்த வாயில்களைப் புதியதாகக் கணக்கிடுவதில்லை.
    for year in range(4999, last-1, -1):
        pivot = results[year+1]['oi']
        reach(lower=days[pivot]-5781)
        record(year, ((pivot-j, pivot) for j in range(6, min(pivot-low, 5781//42)+1)),
               days[pivot], 12)
        check(results[year]['ci'] == results[year+1]['oi'], ('பின்னோக்கிய இணைப்பு', year))
    for year in range(5001, top+1):
        pivot = results[year-1]['ci']
        reach(upper=days[pivot]+5781)
        record(year, ((pivot, pivot+j) for j in range(6, min(high-pivot, 5781//42)+1)),
               days[pivot], 11)
        check(results[year]['oi'] == results[year-1]['ci'], ('முன்னோக்கிய இணைப்பு', year))
    check(len(results) == top-last+1 and len(gaps) == high-low, 'முழுமையற்ற ஆண்டு நடை')
    return results, gaps


def check_frozen():
    """உறைந்த விடைகளின் ஆண்டு மற்றும் ஏற்கெனவே சரிபார்க்கப்பட்ட வாயில் முனைகள்."""
    trace = {}
    found, gaps = years(F, trace=trace)
    cases = _audit['expected']()
    for tag in _audit['MODES']:
        del cases[tag]
    check(len(cases) == 29, 'விடைகள் 29 தேவை')
    for label, row in cases.items():
        day = row['target_day']
        matched = [n for n, y in found.items() if y['gates'][0] < day <= y['gates'][-1]]
        check(row['calculation_day'] == F and matched == [row['expected']['year_number']], label)
    path = ROOT / 'sql/test/152_stage25_selector_locked_years.jsonl'
    locked = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
    check(len(locked) == 8, 'உறைந்த ஆண்டுகள் எட்டு தேவை')
    for row in locked:
        y = row['year_data']
        r = found[y['year_number']]
        check((r['oi'], r['ci'], r['gates'][0], r['gates'][-1]) ==
              (y['open_gate_index'], y['close_gate_index'], y['open_gate_day'], y['close_gate_day']),
              row['year_id'])
    for c in (F-1, F+1, found[5000]['gates'][0]+1):
        log = {}
        records, extra = years(c, trace=log)
        check(all(gaps[i] == extra[i] for i in gaps.keys() & extra.keys()), c)
        for n, r in records.items():
            entry = log[n]
            check(entry['candidates'][entry['rank']-1] == [r['oi'], r['ci']], (c, n))
            check(r['gates'][0] < c <= r['gates'][-1] if n == 5000
                  else not r['gates'][0] < c <= r['gates'][-1], (c, n))
    return {'year_answers': len(cases), 'locked_years': len(locked),
            'nearby_calculation_days': 3, 'gap_count': len(gaps),
            'anchor_candidates': len(trace[5000]['candidates']), 'anchor_rank': trace[5000]['rank']}


if __name__ == '__main__':
    print(json.dumps(check_frozen(), ensure_ascii=False, sort_keys=True))
