"""இயக்கச் சான்றுகளை மீள்படித்து ஒவ்வொரு வகையையும் தனித்தனியாகச் சரிபார்."""
import hashlib,json,sys,zipfile
from pathlib import Path
sys.set_int_max_str_digits(30000)
from distant import FAR,NEAR,checksum
import choices, trace_sauce, year_trace, reliability, edge_cases
from audit54 import parse,check

def run():
    fixtures,ranks,actual=map(Path,sys.argv[1:])
    root=actual.parent
    archive=None if (root/'receipts.jsonl').exists() else zipfile.ZipFile('stage55.zip')
    def read(k):
        return (root/k).read_text() if archive is None else archive.read(k).decode()
    check(hashlib.sha256(fixtures.read_bytes()).hexdigest()=='de621f0fb52ef3436d4d9b30f6c084a2b011c8e20fe45a687b3c720fa73c0e05','உறைந்த தொகுதி')
    expected=parse(Path(__file__).with_name('expected.json').read_text())
    check(read('isolated_qa-before-stage54.sql')==read('isolated_qa-after-stage54.sql'),'வழி மாறியது')
    gaps=[tuple(map(int,row.split(','))) for row in ranks.read_text().splitlines()]
    check([i for i,d in gaps]==list(range(-42500,0))+list(range(1,11)) and
          all(42<=d<=963 for i,d in gaps) and checksum(gaps)==expected['ordered_gaps'],'இடைவெளி வேறுபாடு')
    g=dict(gaps)
    check(g[1]!=g[-1] and g[2]!=g[-2],'கட்டாய சமச்சீர்')
    result={}
    for suite in (choices,trace_sauce,edge_cases,reliability,year_trace):
        result[suite.__name__]=suite.verify(read)
    records=[parse(s) for s in actual.read_text().splitlines()]
    rows={s['case_id']:s for s in records}
    check(len(rows)==len(records)==len(expected['answers'])==13,'நாள் எண்ணிக்கை')
    for name,c,t in FAR+NEAR:
        r=rows[name]
        want=expected['answers'][name]
        check((c,t)==(want['c'],want['t']),'உள்ளீடு')
        check(json.dumps(r,sort_keys=True)==json.dumps(dict(case_id=name,c=c,t=t,answer=want['answer']),sort_keys=True),
              ('நாள் விடை மாறியது',name,r))
    measures=[]
    for i,n in enumerate([1,1,1,1,4,1,2,2]):
        m=parse(read('metrics-'+str(i)+'.json'))
        check(m['calendardatespaghetti']==m['dispatch']==m['locate']==n and m['build_structure']==1,('வழி',i,m))
        if i<3:
            # ஒவ்வொரு ஆண்டுக்கும் ஒன்று. ஆண்டின் முதல் நாளில் ஓர் அமைப்புச் சாறு.
            # இதர நாள்களில் இலக்கு மற்றும் முதல் நாள் என இரண்டு சாறுகள்.
            key=FAR[i][0]
            count=expected['answers'][key]['steps']+1+(1 if i==2 else 2)
            check(m['saucewithscars']==count,('அண்டை நடை',key,m,count))
        measures.append(m)
    result.update(gaps=len(gaps),gap_digest=checksum(gaps),pairs=[g[-2],g[-1],g[1],g[2]],
                  answers=len(rows),fields=5*len(rows),differences=0,
                  years=sorted({v['answer']['year_number'] for v in records}),
                  steps=[expected['answers'][name]['steps'] for name,c,t in FAR],metrics=measures)
    print(json.dumps(result,sort_keys=True,ensure_ascii=False))

if __name__=='__main__':
    run()
