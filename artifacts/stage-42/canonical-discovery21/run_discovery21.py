#!/usr/bin/env python3
"""கட்டம் 42. இரு தனித் தரவுத்தளங்கள். ஒவ்வொரு அளவீட்டுக்கும் தனி நேரக்காவல்."""
import csv
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from audit_selection import audit
from derive_inputs import derive, gap

D = Path(__file__).resolve().parent
BOX = 'sql-tamil-stage42'
OUT = Path(os.environ['RUNNER_TEMP']) / 'stage42-evidence'
SCHEMA = 'pastafari_sql_tamil'
MUTEX = threading.Lock()
FIXTURE = (D/'fixtures.json').read_text().strip()
FX = json.loads(FIXTURE)
SQL = (D/'test_selection.sql').read_text()
KEYS = {'seed', 'case', 'g', 'day'}
PROD = 'candidate_prod'
TEST = 'isolated_qa'


def check(test, detail):
    if not test:
        raise RuntimeError(detail)


def digest(data):
    return hashlib.sha256(data.encode()).hexdigest()


def write(name, data):
    (OUT/name).write_text(data, encoding='utf-8')


def query(db, tag, sql, params=None, save=None):
    opts = '-c statement_timeout=120000 -c max_parallel_workers_per_gather=0'
    cmd = ['docker','exec','-i','-u','postgres','-e','PGOPTIONS='+opts,BOX,
           'psql','-XqAt','-v','ON_ERROR_STOP=1','-d',db]
    for key, value in (params or {}).items():
        cmd.extend(['-v', f'{key}={value}'])
    start = time.monotonic()
    try:
        p = subprocess.run(cmd+['-f','-'], input=sql, capture_output=True,
                           encoding='utf-8', timeout=125)
        code, out, err = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        code, out, err = 124, '', 'வெளிப்புற நேரவரம்பு முடிந்தது'
    ms = round((time.monotonic()-start)*1000, 3)
    rec = dict(db=db,tag=tag,sql_sha256=digest(sql),exit_code=code,
               elapsed_ms=ms,stderr=err,stdout_sha256=digest(out),file=save,
               params={k:v for k,v in (params or {}).items() if k!='fixture'})
    if save:
        write(save, out)
    else:
        rec['stdout'] = out
    with MUTEX:
        with (OUT/'receipts.jsonl').open('a',encoding='utf-8') as log:
            print(json.dumps(rec, ensure_ascii=False),file=log)
        print(tag, db, code, ms, flush=True)
    check(code==0 and 0<=ms<125000, (tag,code,err))
    return out.strip()


def snapshot(db, phase, legacy):
    tag = db+'-'+phase
    checks = f"""
    WITH funcs AS MATERIALIZED (SELECT oid FROM pg_proc WHERE pronamespace=to_regnamespace('{SCHEMA}') AND prokind='f')
    SELECT json_build_array(current_database(),current_setting('server_version_num'),
      (SELECT setting FROM pg_settings WHERE name='statement_timeout'),to_regnamespace('pastafari_sql_tamil_test') IS NULL,
      to_regnamespace('stage42_legacy') IS NOT NULL,
      (SELECT count(*) FROM pg_proc WHERE pronamespace=to_regnamespace('stage42_legacy')),
      (SELECT count(*) FROM pg_proc WHERE pronamespace=to_regnamespace('{SCHEMA}')
        AND proname IN ('sauce','gate_day','exact_gate_index','choose_rank','ask_bowl',
          'choose_cutlet_count','choose_cutlet_partition') AND proisstrict),
      (SELECT count(*) FROM funcs WHERE pg_get_functiondef(oid) ~ '(stage42_legacy|pastafari_sql_tamil_test)'));
    """
    answer = json.loads(query(db, tag+'-properties',checks))
    check(answer==[db,'170012','120000',True,legacy,3 if legacy else 0,7,0],answer)
    sql = f"""SELECT pg_get_functiondef(oid) FROM pg_proc
    WHERE pronamespace=to_regnamespace('{SCHEMA}') AND prokind='f'
    ORDER BY proname,pg_get_function_identity_arguments(oid);"""
    data = query(db,tag+'-definitions',sql,save=tag+'.sql')
    check(data.count('CREATE OR REPLACE FUNCTION')>=35,tag)
    return data


def setup():
    check(sys.flags.optimize==0 and FX==derive(), 'உள்ளீட்டு மீள்கணக்கீடு தோல்வி')
    for name in ('fixtures.json','provenance.json','source-locks.txt','CONTRACT.md',
                 'legacy_partition.sql','test_rank.sql','test_selection.sql',
                 'audit_rank.py','audit_selection.py','derive_inputs.py','run_discovery21.py'):
        write(name, (D/name).read_text())
    files = [Path(line.split()[1]) for line in (D/'source-locks.txt').read_text().splitlines()]
    check(len(files)==len(set(files))==35, 'மூல எண்ணிக்கை')
    # கட்டம் 40 ஏற்ற வரிசையில் 21 மூலங்களும், கூடுதலாக 19,20.
    sources = files[:21] + files[29:31]
    check([p.name[:2] for p in sources] ==
          ['00','01','02','03','04']+[f'{i:02d}' for i in range(3,21)], sources)
    patch = sources[4].read_text()
    restore = patch[patch.index('CREATE OR REPLACE FUNCTION pastafari_sql_tamil.save_value('):]
    check(len(restore.splitlines())==5, 'சேமிப்பு வரையறை')
    for i,p in enumerate(sources):
        query(PROD, 'load-'+str(i), p.read_text())
        if p.name=='06_stage02_visible_drops.sql':
            query(PROD,'restore-patch01',restore)
    before = snapshot(PROD,'before',False)
    query('postgres','clone',f'CREATE DATABASE {TEST} TEMPLATE {PROD};')
    check(snapshot(TEST,'before',False)==before,'நகல் பொருந்தவில்லை')
    query(TEST,'legacy-schema',(D/'legacy_partition.sql').read_text())
    return before


def verify_inputs():
    for s in FX['sauces']:
        c,t = s['calculation_day'],s['target_day']
        sql = f"""WITH src AS MATERIALIZED (SELECT {SCHEMA}.sauce({c},{t}) AS v)
            SELECT json_build_array((v).bowls,(v).order_at_drop_46) FROM src;"""
        got = json.loads(query(PROD,'sauce-'+s['id'],sql))
        check(got==[s['bowls'],s['order']],s['id'])
    def measure(i):
        sql = f'SELECT trim_scale({SCHEMA}.gate_gap_signed({i}));'
        v = int(query(PROD,'gap'+str(i),sql))
        check(v==gap(i) and 42<=v<=963,i)
        return i,v
    with ThreadPoolExecutor(max_workers=2) as pool:
        gaps = dict(pool.map(measure, [*range(-19,0),*range(1,5)]))
    days = {0:int(query(PROD,'foundation',f'SELECT {SCHEMA}.foundation_day();'))}
    for sign, end in [(-1,19),(1,4)]:
        for j in range(1,end+1):
            i = sign*j
            days[i] = days[i-sign]+sign*gaps[i]
    for y in FX['years']:
        lo = y['open_gate_index']
        check([days[lo+j] for j in range(y['g']+1)]==y['gate_days'],y)
    write('measured-days.json',json.dumps(days,sort_keys=True)+'\n')


def phase(i, name, gate=None):
    params = dict(fixture=FIXTURE,i=i,phase=name)
    if name!='gate':
        params['gate'] = 'NULL' if gate is None else str(gate)
    raw = query(TEST, f'{name}-{i:02d}', SQL, params)
    check(len(raw.splitlines())==1, (name,i))
    return json.loads(raw)


def measure_case(j):
    # ஒவ்வொரு நாளுக்கும் வாயில் ஒருமுறை. இரு தேர்வுகளும் தாமே மீண்டும் தேடுகின்றன.
    probe = phase(j,'gate')
    check(set(probe)==KEYS|{'gate'},j)
    rows = []
    for i in (j,j+12):
        a = phase(i,'legacy',probe['gate'])
        b = phase(i,'production',probe['gate'])
        check(set(a)&set(b)==KEYS and all(a[k]==b[k] for k in KEYS),i)
        check(all(a[k]==probe[k] for k in KEYS-{'seed'}),i)
        check(a['seed']==FX['sauces'][i//12]['id'] and
              probe['seed']==FX['sauces'][0]['id'],i)
        rows.append(dict(a|b,gate=probe['gate']))
    return rows


def main():
    before = setup()
    verify_inputs()
    query(TEST,'rank',(D/'test_rank.sql').read_text(),save='rank.csv')
    with (OUT/'rank.csv').open(newline='') as f:
        first = [r for r in csv.DictReader(f) if
                 (r['g'],r['k'],r['r'],r['family_rank'])==('7','6','1','6')]
    check(len(first)==1 and first[0]['parts']=='2:1:1:1:1:1', first)
    write('counterexample.json',json.dumps(first[0])+'\n')
    rows = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        with (OUT/'selection.jsonl').open('w') as out:
            for pair in pool.map(measure_case,range(12)):
                for row in pair:
                    print(json.dumps(row,sort_keys=True),file=out,flush=True)
                    rows.append(row)
    summary = audit(FX, rows)
    check(snapshot(TEST,'after',True)==before,'சோதனையில் வரையறை மாறியது')
    check(snapshot(PROD,'after',False)==before,'உற்பத்தியில் வரையறை மாறியது')
    receipts = [json.loads(r) for r in (OUT/'receipts.jsonl').read_text().splitlines()]
    check(len(receipts)==len({r['tag'] for r in receipts})==121,len(receipts))
    print(json.dumps(summary),flush=True)


if __name__=='__main__':
    main()
