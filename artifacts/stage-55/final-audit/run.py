"""தனித் தரவுத்தளத்தில் உறைந்த முதன்மை வழி. விடைகள் எதுவும் உள்ளீட்டில் இல்லை."""
from pathlib import Path
import sys,json
sys.set_int_max_str_digits(30000)
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'stage-44/canonical-discovery22'))
from isolated import D,TEST,OUT,query,start,finish,snapshot,check
from distant import NEAR,FAR
import trace_sauce, choices, year_trace, edge_cases, reliability

core=D.parents[1]/'stage-54/integration'
base=start(27)
schemas=[]
for line in (D/'dependencies.txt').read_text().splitlines():
    schema,path=line.split()
    check(path in (D/'locks.txt').read_text(),'மூலப் பூட்டு')
    query(TEST,'install-'+schema,Path(path).read_text())
    schemas.append(schema)
query(TEST,'create-core','CREATE SCHEMA stage54; CREATE SCHEMA stage55;')
for name in ['10_sauce','20_year','30_structure','40_calendar']:
    query(TEST,'install-'+name,(core/(name+'.sql')).read_text())
before=snapshot(TEST,'before','stage54')

def read(name):
    return (OUT/name).read_text()

def exercise(suite):
    suite.run(query,TEST)
    print(suite.__name__,json.dumps(suite.verify(read),sort_keys=True,ensure_ascii=False))

exercise(choices)
exercise(trace_sauce)
exercise(edge_cases)
exercise(reliability)
# தொடர் இடைவெளிகள் எந்த அயல் நிரலிலிருந்தும் ஏற்றப்படுவதில்லை.
for i,(a,b) in enumerate([(1,10)]+[(-k,-min(k+511,42500)) for k in range(1,42501,512)]):
    result=query(TEST,'batch-'+str(i),'SELECT stage54.prime_gaps(:a,:b);',dict(a=a,b=b))
    check(int(result)==abs(b-a)+1,'வாயில் தொகுதி')
    if i==1:
        exercise(year_trace)
query(TEST,'gaps','COPY (SELECT idx,gap FROM stage54.gap_memo ORDER BY idx) TO STDOUT WITH (FORMAT CSV);',save='ranks.csv')

query(TEST,'measure','''CREATE UNLOGGED TABLE stage55.measured(
 case_id text PRIMARY KEY,c numeric NOT NULL,t numeric NOT NULL,
 answer pastafari_sql_tamil.calendar_result_text NOT NULL);''')
groups=[[v] for v in FAR]+[NEAR[0:1],NEAR[1:5],NEAR[5:6],NEAR[6:8],NEAR[8:]]
for i,group in enumerate(groups):
    sql=['BEGIN;', "SET LOCAL track_functions='pl';"]
    params={}
    for j,(name,c,t) in enumerate(group):
        params.update({f'id{j}':name,f'c{j}':c,f't{j}':t})
        sql.append(f"""INSERT INTO stage55.measured
          VALUES(:'id{j}',:c{j},:t{j},stage54.calendarDateSpaghetti(:c{j},:t{j}));""")
    sql.append("""SELECT jsonb_object_agg(funcname,calls) FROM pg_stat_xact_user_functions
        WHERE schemaname='stage54' AND funcname IN ('saucewithscars','dispatch','locate','build_structure','calendardatespaghetti');
        COMMIT;""")
    query(TEST,'calendar-'+str(i),'\n'.join(sql),params,save='metrics-'+str(i)+'.json')
query(TEST,'actual','SELECT to_jsonb(m) FROM stage55.measured m ORDER BY case_id;',save='actual.jsonl')
query(TEST,'clear','DROP TABLE stage55.measured;')
check(snapshot(TEST,'after','stage54')==before,'முதன்மை வரையறை மாறியது')
finish(base,schemas+['stage54','stage55'])
