"""முந்தைய மூலங்களைப் பூட்டி, சோதனையைத் தனி தரவுத்தளத்தில் அளக்க உதவும் செயல்கள்."""
import json
import os
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'artifacts/stage-42/canonical-discovery21'))
import run_discovery21 as h
from run_discovery21 import check, query, PROD, TEST, FIXTURE, FX

D=ROOT/os.environ['D']
OUT=Path(os.environ['RUNNER_TEMP'])/(os.environ['BOX'].split('-')[-1]+'-evidence')
h.OUT=OUT
h.BOX=os.environ['BOX']


def snapshot(db,phase,nsp):
    name=db+'-'+phase+'-'+nsp
    raw=query(db,name,f"""SELECT pg_get_functiondef(oid) FROM pg_proc
        WHERE pronamespace=to_regnamespace('{nsp}') AND prokind='f'
        ORDER BY proname,pg_get_function_identity_arguments(oid);""",save=name+'.sql')
    check(raw and ('stage4' not in raw and 'pastafari_sql_tamil_test' not in raw
                   if nsp==h.SCHEMA else True),name)
    return raw


def protect(db,phase):
    raw=query(db,db+'-'+phase+'-schemas',"""
       SELECT json_build_array(current_database(),current_setting('server_version_num'),
         (SELECT setting FROM pg_settings WHERE name='statement_timeout'),
         ARRAY(SELECT nspname FROM pg_namespace WHERE nspname !~ '^pg_'
               AND nspname NOT IN ('public','information_schema','pastafari_sql_tamil') ORDER BY nspname));""")
    return json.loads(raw)


def start(last):
    check(not sys.flags.optimize and h.derive()==FX,'உறையவைத்த உள்ளீட்டில் வேறுபாடு')
    paths=[Path(l.split()[1]) for l in (D/'locks.txt').read_text().splitlines()]
    src=paths[:21]+paths[29:31]+[next(Path('sql').glob(f'{n:02}_*.sql')) for n in range(21,last+1)]
    check(set(src)<=set(paths) and len(src)==last+3,'பூட்டப்படாத மூலம்')
    for i,file in enumerate(src):
        query(PROD,'load-'+str(i),file.read_text())
        if i==8:
            patch=src[4].read_text()
            restore=patch[patch.index('CREATE OR REPLACE FUNCTION pastafari_sql_tamil.save_value('):]
            check(len(restore.splitlines())==5,'சேமிப்பு வரையறை')
            query(PROD,'restore',restore)
    base=snapshot(PROD,'before',h.SCHEMA)
    query('postgres','clone',f'CREATE DATABASE {TEST} TEMPLATE {PROD};')
    check(snapshot(TEST,'before',h.SCHEMA)==base,'தொடக்க வேறுபாடு')
    for db in [PROD,TEST]:
        check(protect(db,'before')==[db,'170012','120000',[]],db)
    for p in D.iterdir():
        if p.is_file():
            (OUT/p.name).write_bytes(p.read_bytes())
    (OUT/'fixtures.json').write_text(FIXTURE+'\n')
    return base


def finish(base,namespaces):
    for db in [PROD,TEST]:
        check(snapshot(db,'after',h.SCHEMA)==base,db)
        check(protect(db,'after')==[db,'170012','120000',sorted(namespaces) if db==TEST else []],db)
    receipts=[json.loads(line) for line in (OUT/'receipts.jsonl').read_text().splitlines()]
    check(len({r['tag'] for r in receipts})==len(receipts),'நகல் அழைப்பு')
    print('RECEIPTS',len(receipts),'MAX_MS',max(r['elapsed_ms'] for r in receipts))
