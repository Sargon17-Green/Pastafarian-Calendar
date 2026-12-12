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
catalog='SELECT category,canonical_index,source_text_tamil FROM pastafari_sql_tamil.source_language_catalog ORDER BY category COLLATE "C",canonical_index;'
frozen=query(TEST,'names-before',catalog,save='names-before.txt')
check(len(frozen.splitlines())==64,'பெயர் நூல்')
query(TEST,'ranks',(D/'test_ranks.sql').read_text(),{'fixture':FIXTURE},save='ranks.csv')
query(TEST,'observe',(D/'observe.sql').read_text())
# முதலாவது எல்லையை இடைவெளி நினைவகமின்றி வாசிக்கிறோம்.
# பிறகு ஒரு ஆண்டின் வேறு நாள்களுக்கும் அதே அமர்வில் முதன்மை அழைப்பு.
from itertools import groupby
groups=[[data[0]]]+[list(rows) for _,rows in groupby(data[1:],lambda x:x['year_id'])]
check(len(groups)==9 and sum(map(len,groups))==29,'தனித்த ஆண்டுகள்')
for i,cases in enumerate(groups):
    if i==1:
        check(query(TEST,'gaps-minus','SELECT stage54.prime_gaps(-1,-64);')=='64','எதிர்த் திசை')
        check(query(TEST,'gaps-plus','SELECT stage54.prime_gaps(1,64);')=='64','நேர்த் திசை')
        check(query(TEST,'gaps-check','SELECT count(*) FROM stage54.gap_memo;')=='128','சேமிப்பு எண்ணிக்கை')
        query(TEST,'gaps','SELECT idx, gap FROM stage54.gap_memo ORDER BY idx;',save='gaps.txt')
        check(query(TEST,'controls',(D/'controls.sql').read_text())=='4|6|P5401|5000|5000|5000','மறுப்பும் மீட்பும்')
        query(TEST,'jump-trace','SELECT to_jsonb(j) FROM stage54.jump_trace j ORDER BY v,n;',save='jumps.jsonl')
        query(TEST,'drop-probe','DROP TABLE stage54.jump_trace; DROP FUNCTION stage54.probe(pastafari_sql_tamil.sauce_result,integer,integer,numeric);')
    params={}
    commands=[]
    for j,case in enumerate(cases):
        params.update({f'tag{j}':case['case_id'],f'c{j}':case['calculation_day'],f't{j}':case['target_day']})
        commands.append(f"""INSERT INTO stage54.measured
          VALUES(:'tag{j}',:c{j},:t{j},stage54.calendarDateSpaghetti(:c{j},:t{j}))
          RETURNING to_jsonb(measured);""")
    actual=query(TEST,'case-'+str(i),'\n'.join(commands),params)
    check(len(actual.splitlines())==len(cases),'விடை எண்ணிக்கை')
for tag,n,w in [('cold',0,'false'),('warm',0,'true'),('retry1',1,'false'),('retry2',2,'false')]:
    query(TEST,'trace-'+tag,"SELECT stage54.exercise(:'tag',:c,:t,:n,:w);",
          dict(tag=tag,c=data[0]['calculation_day'],t=data[0]['target_day'],n=n,w=w))
query(TEST,'actual','SELECT to_jsonb(a) FROM stage54.measured a ORDER BY case_id;',save='actual.jsonl')
query(TEST,'clear','DROP FUNCTION stage54.exercise(text,numeric,numeric,integer,boolean); DROP TABLE stage54.measured;')
check(snapshot(TEST,'after','stage54')==before,'முதன்மை வரையறை மாறியது')
check(query(TEST,'names-after',catalog,save='names-after.txt')==frozen,'மூலப் பெயர்கள் மாறின')
finish(base,schemas+['stage54'])

from check_controls import validate
from isolated import OUT
validate(lambda k:(OUT/k).read_text())
