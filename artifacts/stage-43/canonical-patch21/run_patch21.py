#!/usr/bin/env python3
"""கட்டம் 43. சோதனைத் தரவுத்தளத்தில் மட்டுமே திருத்தத்தை ஏற்றுக."""
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import zipfile

D = Path(__file__).resolve().parent
ROOT = D.parents[2]
sys.path.insert(0,str(ROOT/'artifacts/stage-42/canonical-discovery21'))
import run_discovery21 as harness

query, check = harness.query, harness.check
PROD, TEST = harness.PROD, harness.TEST
OUT = Path(os.environ['RUNNER_TEMP'])/'stage43-evidence'
harness.OUT = OUT
harness.BOX = 'sql-tamil-stage43'


def test_schema(db, tag, expected):
    sql = """SELECT json_build_array(
        to_regnamespace('stage43_patch') IS NOT NULL,
        (SELECT count(*) FROM pg_proc WHERE pronamespace=to_regnamespace('stage43_patch')),
        (SELECT count(*) FROM pg_proc WHERE pronamespace=to_regnamespace('stage43_patch')
         AND ((proname='partition_at' AND provolatile='i' AND NOT proisstrict)
          OR (proname='select_partition' AND provolatile='s' AND proisstrict))));"""
    n = 2 if expected else 0
    check(json.loads(query(db,tag,sql))==[expected,n,n],tag)


def legacy(tag):
    sql = """SELECT pg_get_functiondef(oid) FROM pg_proc
    WHERE pronamespace=to_regnamespace('stage42_legacy') ORDER BY proname;"""
    out = query(TEST, tag, sql, save=tag+'.sql')
    check(out.count('CREATE OR REPLACE FUNCTION')==3,tag)
    return out


def choice(i):
    params = dict(fixture=harness.FIXTURE,i=i)
    raw = query(TEST, f'choice-{i:02}', (D/'test_choice43.sql').read_text(),params)
    check(len(raw.splitlines())==1, i)
    return json.loads(raw)


def main():
    before = harness.setup()
    # முதல் ஏற்றத்தில் பாதுகாக்கப்பட்ட கோப்புகள் துணைப் பாதையில் தனித்து இருக்கின்றன.
    sub = OUT/'stage42'
    sub.mkdir()
    for name in ('CONTRACT.md','fixtures.json','provenance.json','source-locks.txt',
                 'legacy_partition.sql','test_selection.sql','test_rank.sql',
                 'audit_rank.py','audit_selection.py','derive_inputs.py','run_discovery21.py'):
        (OUT/name).rename(sub/name)
    for f in D.iterdir():
        if f.is_file():
            (OUT/f.name).write_bytes(f.read_bytes())
    with zipfile.ZipFile(OUT.parent/'stage42.zip') as z:
        for db in ('candidate_prod','isolated_qa'):
            snap = db+'-before.sql'
            check((OUT/snap).read_bytes()==z.read(snap),snap)
        for f in sub.iterdir():
            check(f.read_bytes()==z.read(f.name),f.name)
    test_schema(PROD,'prod-initial',False)
    test_schema(TEST,'qa-initial',False)
    old = legacy('legacy-before')
    query(TEST,'patch21',(D/'patch21.sql').read_text())
    test_schema(TEST,'qa-installed',True)
    query(TEST,'ranks43',(D/'test_rank43.sql').read_text(),save='rank43.csv')
    with ThreadPoolExecutor(max_workers=2) as pool, (OUT/'choices43.jsonl').open('w') as out:
        for row in pool.map(choice,range(24)):
            print(json.dumps(row,sort_keys=True),file=out,flush=True)
    check(old==legacy('legacy-after'),'பழைய செயல்பாடு மாறியது')
    test_schema(TEST,'qa-final',True)
    test_schema(PROD,'prod-final',False)
    check(harness.snapshot(TEST,'after',True)==before,'சோதனை வரையறை மாறியது')
    check(harness.snapshot(PROD,'after',False)==before,'உற்பத்தி வரையறை மாறியது')
    receipts = [json.loads(l) for l in (OUT/'receipts.jsonl').read_text().splitlines()]
    check(len(receipts)==len({r['tag'] for r in receipts})==67,len(receipts))
    print('STAGE43_RECEIPTS=67/67')


if __name__=='__main__':
    main()
