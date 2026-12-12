"""முதன்மை அழைப்புக்கு உள்ளீடுகள் மட்டுமே அனுப்பப்படுகின்றன."""
from pathlib import Path
import sys,json,hashlib
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'stage-44/canonical-discovery22'))
from isolated import D,TEST,FIXTURE,query,start,finish,snapshot,check

gold=Path('sql/test/151_stage25_calendar_date_locked_goldens_44701320191.jsonl')
check(hashlib.sha256(gold.read_bytes()).hexdigest()=='2570522f5f94cc490bc70a0b49ca5eaa0d55b8989eac0bf06e2f0b1ad480036f','முன்தரவு மாறியது')
data=[json.loads(x) for x in gold.read_text().splitlines()]
check(len(data)==29,'தேர்வு எண்ணிக்கை')
base=start(27)
schemas=[]
for line in (D/'dependencies.txt').read_text().splitlines():
    schema,path=line.split()
    check(path in (D/'locks.txt').read_text(),'மூலப் பூட்டு')
    query(TEST,'install-'+schema,Path(path).read_text())
    schemas.append(schema)
query(TEST,'create-core','CREATE SCHEMA stage54;')
for name in ['10_sauce','20_year','30_structure','40_calendar']:
    query(TEST,'install-'+name,(D/(name+'.sql')).read_text())
before=snapshot(TEST,'before','stage54')
query(TEST,'ranks',(D/'test_ranks.sql').read_text(),{'fixture':FIXTURE},save='ranks.csv')
query(TEST,'observe',(D/'observe.sql').read_text())
for i,case in enumerate(data):
    params=dict(tag=case['case_id'],c=case['calculation_day'],t=case['target_day'])
    query(TEST,'case-'+str(i),"""INSERT INTO stage54.measured
        VALUES(:'tag',:c,:t,stage54.calendarDateSpaghetti(:c,:t))
        RETURNING to_jsonb(measured);""",params)
for tag,n,w in [('cold',0,'false'),('warm',0,'true'),('retry1',1,'false'),('retry2',2,'false')]:
    query(TEST,'trace-'+tag,"SELECT stage54.exercise(:'tag',:c,:t,:n,:w);",
          dict(tag=tag,c=data[0]['calculation_day'],t=data[0]['target_day'],n=n,w=w))
query(TEST,'actual','SELECT to_jsonb(a) FROM stage54.measured a ORDER BY case_id;',save='actual.jsonl')
query(TEST,'clear','DROP FUNCTION stage54.exercise(text,numeric,numeric,integer,boolean); DROP TABLE stage54.measured;')
check(snapshot(TEST,'after','stage54')==before,'முதன்மை வரையறை மாறியது')
finish(base,schemas+['stage54'])
