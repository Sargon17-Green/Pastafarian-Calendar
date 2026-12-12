#!/usr/bin/env python3
"""கட்டம் 42 — ஏற்கப்பட்ட இரு காப்பகங்களுடன் உறையவைத்த உள்ளீடுகளைச் சரிபார்.

பயன்பாடு: python -B verify_sources.py st23.zip st40.zip
இயக்கம், பணி, காப்பக எண்களின் மூலம் DEVELOPMENT_STAGE.md.
ZIP கோப்புகளின் பைட்டுகள், வெளியீட்டு மதிப்புகள், மூலப் பூட்டுகள் தனியாகச் சரிபார்க்கப்படும்.
"""
import csv
import hashlib
import io
import itertools
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

from derive_inputs import derive

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROJECT = 'PC-BRANCH-SQL-TAMIL'
ARCHIVES = {
    23: ('c4c477610bf46fdd464a3e23186e3f73aeff9205', 47566628315, 145819747684,
         15952436600, 2751363, 74, '386238b4520543b08e63abf37218cc52968c08e1ffa828e37ae8fc3407a3023b'),
    40: ('c039d00098538316fe2c439587032256151fcefb', 48766395624, 149919095021,
         16513548783, 13965, 18, 'dba3b1178594d0fe304c934de1623f20de01ce0d13ab221b1d254c0f39519855'),
}
INPUTS = {
    'sql/test/96_stage02_sauce_native.sql': '999272785a2a17a44d778357fc5c190dd029c0f89535da42b5094069ab040708',
    'sql/test/142_stage02_year_structure_cases.sql': '9db4ab8c87393f2a2b052398b0be7f828c8c6c8c6ea01744eefbedc5e3797f2d',
    'sql/test/152_stage25_selector_locked_years.jsonl': '6673c2a6a10c516e33d92613cf442cdf635c12447970df884fc7e23e6be6b058',
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def manifest(raw):
    result = {}
    for line in raw.decode().splitlines():
        m = re.fullmatch(r'([0-9a-f]{64})  \./([^/]+)', line)
        check(m and m[2] not in result, 'தவறான அல்லது நகல் பட்டியல் வரி')
        result[m[2]] = m[1]
    return result


def verify_archive(stage, path, history):
    sha, run, job, artifact, size, total, checksum = ARCHIVES[stage]
    prefix = 'CI_' if stage == 23 else ''
    metadata = {'STATUS': 'ACCEPTED_GREEN', 'TESTED_SHA': sha, prefix+'RUN_ID': run,
                prefix+'JOB_ID': job, 'ARTIFACT_ID': artifact, 'ARTIFACT_SIZE': size,
                'ARTIFACT_SHA256': checksum, 'ARTIFACT_CRC': f'{total}/{total}',
                'ARTIFACT_MANIFEST': f'{total-1}/{total-1}'}
    for name, value in metadata.items():
        key = f'STAGE{stage}_{name}='
        check([s for s in history if s.startswith(key)] == [key+str(value)], key)
    check(path.stat().st_size == size, 'காப்பக அளவு மாறியுள்ளது')
    raw = path.read_bytes()
    check(digest(raw) == checksum, 'காப்பக SHA256 மாறியுள்ளது')
    with ZipFile(io.BytesIO(raw)) as z:
        check(len(z.namelist()) == len(set(z.namelist())) == total, 'நகல் அல்லது விடுபட்ட கோப்பு')
        check(z.testzip() is None, 'காப்பக CRC பொருந்தவில்லை')
        data = {k: z.read(k) for k in z.namelist()}
    index = 'artifact-sha256.txt'
    listed = manifest(data[index])
    check(listed == {k: digest(v) for k, v in data.items() if k != index}, 'முழுப் பட்டியல் பொருந்தவில்லை')
    versions = data['versions.txt'].decode().splitlines()
    check(f'PROJECT_ID={PROJECT}' in versions and any('17.12 ' in s for s in versions), 'திட்டம் அல்லது பதிப்பு')
    if stage == 23:
        check('BRANCH=SQL+தமிழ்' in versions and 'CHECKOUT='+sha in versions, 'கட்டம் 23 அடையாளம்')
        check(b'STAGE23_PATCH11_LATCH_GREEN=PASS' in data['acceptance-summary.txt'].splitlines(), 'PATCH11')
        for label in ('candidate', 'reference'):
            check(data[label+'-exit.txt'].decode().strip() == label.upper()+'_EXIT=0', label)
        locks = 'stage23-source-git-locks.txt'
    else:
        check('TESTED_SHA='+sha in versions and f'RUN_ID={run}' in versions, 'கட்டம் 40 அடையாளம்')
        check(b'DISCOVERY20_CLASSIFICATION=ACCEPTED_GREEN' in data['audit.txt'].splitlines(), 'DISCOVERY20')
        locks = 'source-git-locks.txt'
    items = data[locks].decode().splitlines()
    check(len(items) == len(set(items)) == (7 if stage == 23 else 22), 'மூலப் பூட்டுகளின் எண்ணிக்கை')
    current = (HERE / 'source-locks.txt').read_text(encoding='utf-8').splitlines()
    for line in items:
        blob, name = line.split()
        src = (ROOT / name).read_bytes()
        check(line in current and hashlib.sha1(f'blob {len(src)}\0'.encode()+src).hexdigest() == blob, name)
    return data, dict(tested_sha=sha, run=run, job=job, artifact=artifact, bytes=size,
                      sha256=checksum, crc=len(data), manifest=len(listed),
                      manifest_sha256=digest(data[index]), source_locks=len(items))


def read_csv(data, name):
    return list(csv.DictReader(io.StringIO(data[name].decode(), newline='')))


def check_inputs(fixture):
    for name, sha in INPUTS.items():
        check(digest((ROOT / name).read_bytes()) == sha, name)
    test, years, locked = [(ROOT / name).read_text(encoding='utf-8') for name in INPUTS]
    pairs = re.findall(r"\('(\w+)',(-?\d+)::numeric,(-?\d+)::numeric\)", test)
    check([(name, int(c), int(t)) for name, c, t in pairs] ==
          [(s['id'], s['calculation_day'], s['target_day']) for s in fixture['sauces']], '96 நாள் இணைகள்')
    rows = [json.loads(line) for line in locked.splitlines()]
    check(len(rows) == len({r['year_id'] for r in rows}) == 8, '152 ஆண்டு அடையாளங்கள்')
    bounds = {}
    for name, y in zip(('prev_2', 'anchor'), fixture['years'], strict=True):
        days = y['gate_days']
        lo = y['open_gate_index']
        hi = lo + y['g']
        fields = [y['year_number'], lo, hi, days[0], days[-1]]
        record = ','.join(map(str, fields))
        check(years.count(f"('{name}',-15055671,ROW({record})::pastafari_sql_tamil.year_rec)") == 1, '142 '+name)
        row, = [r for r in rows if r['year_id'] == name]
        keys = ('year_number', 'open_gate_index', 'close_gate_index', 'open_gate_day', 'close_gate_day')
        check(row['year_data'] == dict(zip(keys, fields)) and row['calculation_day'] == -15055671
              and row['oracle_text_year_number'] == y['year_number'] and row['target_day'] == days[0]+1,
              '152 '+name)
        bounds[name] = fields
    return bounds


def array(value):
    check(re.fullmatch(r'\{\d+(,\d+){5}\}', value), 'ஆறு உறுப்புகள் தேவை')
    return [int(x) for x in value[1:-1].split(',')]


def check_sauces(data, fixture):
    mapping = {'foundation': 'foundation_equal', 'offset': 'before_after'}
    drops = read_csv(data, 'discovery11_input.csv')
    cases = {'after_before', 'before_after', 'foundation_equal', 'modulus_gap'}
    check(len(drops) == 184 and {(r['case_id'], int(r['drop_index'])) for r in drops}
          == set(itertools.product(cases, range(1, 47))), 'துளிப் பதிவுகள்')
    orders = list(itertools.permutations(range(1, 7)))
    files = ('patch11_expected.csv', 'patch11_actual.csv')
    check(data[files[0]] == data[files[1]], 'கட்டம் 23 பதிவுகள் வேறுபடுகின்றன')
    for name in files:
        rows = read_csv(data, name)
        check(len(rows) == 4 and {r['case_id'] for r in rows} == cases, name)
        for s in fixture['sauces']:
            case = mapping[s['id']]
            row, = [r for r in rows if r['case_id'] == case]
            drop, = [r for r in drops if r['case_id'] == case and r['drop_index'] == '46']
            order = list(orders[(int(drop['raw_drop'])-1) % 720])
            trace = json.loads(row['trace'])
            check(len(trace) == 58 and [r['step'] for r in trace] == list(range(1, 59)), case)
            for step, r in enumerate(trace, 1):
                expected = ('DROP', step) if step <= 46 else ('STIR', step-46)
                check((r['source_kind'], r['source_index']) == expected, 'சுற்று அடையாளம்')
                check(r['order_at_46_latch'] == (None if step < 46 else order), '46வது வரிசை')
            check(s['order'] == order == trace[45]['order_memory'] == array(row['order_at_46_latch']), case)
            check(s['bowls'] == trace[-1]['bowls'] == array(row['final_bowls']), case)
            check(array(row['queried_order']) == trace[-1]['order_memory'] != order, 'பொது நினைவு')
    return dict(cases=mapping, files={f: digest(data[f]) for f in files},
                bowls_per_file=12, order_elements_per_file=12, trace_steps_per_file=116)


def check_gates(data, fixture):
    # கட்டம் 40 இல் பாதுகாக்கப்பட்ட கட்டம் 39 பதிவுகள் மட்டுமே.
    # கட்டம் 39 மூல ZIP இங்கே மீண்டும் சரிபார்க்கப்படவில்லை.
    old = manifest(data['stage39-manifest.txt'])
    check(len(old) == 23, 'கட்டம் 39 பட்டியல்')
    file = 'stage39-finite-results.csv'
    for name, key in [(file, 'finite_results.csv'), ('stage39-acceptance-summary.txt', 'acceptance-summary.txt'),
                      ('discovery18_years.csv', 'discovery18_years.csv'), ('source-git-locks.txt', 'source-git-locks.txt')]:
        check(digest(data[name]) == old[key], name)
    rows = read_csv(data, file)
    check(len(rows) == len({r['target'] for r in rows}) == 12, 'இடைவெளிகள்')
    known = {}
    for row in rows:
        values = []
        for src in ('reference_', 'production_'):
            check(row[src+'status'] == 'OK' and row[src+'exit_code'] == '0' and not row[src+'stderr'], src)
            value = [int(row[src+k]) for k in ('index', 'previous_gate_day', 'next_gate_day')]
            check(row[src+'stdout'] == '|'.join(map(str, value)), src)
            values.append(value)
        i, lower, upper = values[0]
        check(values[0] == values[1] and lower <= int(row['target']) < upper, 'இடைவெளி முரண்பாடு')
        for index, day in ((i, lower), (i+1, upper)):
            check(known.setdefault(index, day) == day, 'முரண்பட்ட வாயில்')
    computed = {y['open_gate_index']+j: d for y in fixture['years'] for j, d in enumerate(y['gate_days'])}
    overlap = sorted(known.keys() & computed.keys())
    check(len(computed) == 17 and overlap == [-13, -12, -4, -3, 3, 4], 'ஒப்பிடக்கூடிய வாயில்கள்')
    check(all(known[i] == computed[i] for i in overlap), 'வாயில் நாள் பொருந்தவில்லை')
    return dict(stage39_finite_sha256=old['finite_results.csv'], intervals=len(rows),
                overlap=[[i, computed[i]] for i in overlap], derived_days=len(computed),
                stage39_raw_zip_rechecked=False)


def main():
    check(len(sys.argv) == 3, 'verify_sources.py st23.zip st40.zip')
    history = (ROOT / 'DEVELOPMENT_STAGE.md').read_text(encoding='utf-8').splitlines()
    a, stage23 = verify_archive(23, Path(sys.argv[1]), history)
    b, stage40 = verify_archive(40, Path(sys.argv[2]), history)
    fixture = derive()
    raw = (HERE / 'fixtures.json').read_bytes()
    check(raw == (json.dumps(fixture, ensure_ascii=False)+'\n').encode(), 'உள்ளீடுகள் மாறியுள்ளன')
    result = dict(project_id=PROJECT, stage23=stage23, stage40=stage40, input_sha256=INPUTS,
                  fixtures_sha256=digest(raw), years=check_inputs(fixture),
                  sauces=check_sauces(a, fixture), gates=check_gates(b, fixture))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
