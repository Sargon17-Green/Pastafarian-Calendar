"""முந்தைய பதிவுகளின் பைட்டு அடையாளம், தரவரிசை மற்றும் மீள்பயன்பாட்டைச் சரிபார்."""
from pathlib import Path
import csv,sys,hashlib,json,io
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'stage-44/canonical-discovery22'))
from audit22 import check,parse,ranks,choices
fx,table,source=map(Path,sys.argv[1:])
def verify(row):
    a,b,p,u=(row[k] for k in ('legacy','prod','patched','reused'))
    check(p==b and u is (a==b),'மீள்பயன்பாட்டுப் பிழை')
    return int(u)
buf=io.StringIO()
w=csv.writer(buf,lineterminator='\n')
w.writerow(['n','k','q','legacy','prod'])
total=0
with table.open(newline='') as f:
    rows=csv.DictReader(f)
    check(rows.fieldnames==['n','k','q','legacy','prod','patched','reused'],'தலைப்பு')
    for row in rows:
        check(None not in row and row['reused'] in ('t','f'),'வகை')
        row['reused']=row['reused']=='t'
        total+=verify(row)
        w.writerow([row[x] for x in ['n','k','q','legacy','prod']])
check(total==38,'மீள்பயன்பாட்டு எண்ணிக்கை')
check(hashlib.sha256(buf.getvalue().encode()).hexdigest()=='47a7aea5e0ea107a429c09fb154f004ae281da1f86c12dbf516d28934672cb13','முந்தைய வரிசை')
buf.seek(0)
r=ranks(buf)
lines=[]
for text in source.read_text().splitlines():
    row=parse(text)
    check(row.pop('corrected')==row['prod'] and verify(row)==0,'சரியான தேர்வு')
    row.pop('patched')
    row.pop('reused')
    lines.append(json.dumps(row))
result=choices(fx.read_bytes(),lines)
check(result['rows']==result['differences']==24 and result['legacy_repeated_rows']==23,'முந்தைய வேறுபாடுகள்')
print(json.dumps(dict(rank=r['all'],reused=total,changed=16148-total,
                      actual=24,actual_reused=0,patched_errors=0)))
