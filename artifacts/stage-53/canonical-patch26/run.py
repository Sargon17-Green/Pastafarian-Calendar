"""தனிமைப்படுத்திய வழிகளை அளந்து, மாறாத வரையறைகளைச் சரிபார்."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'stage-44/canonical-discovery22'))
from isolated import D,TEST,FIXTURE,query,start,finish,snapshot,check
base=start(24)
old=root/'stage-52/canonical-discovery26'
query(TEST,'legacy26',(old/'legacy26.sql').read_text())
before=snapshot(TEST,'before','stage52_legacy')
query(TEST,'patch26',(D/'patch26.sql').read_text())
snapshot(TEST,'patch','stage53_patch')
import csv,json,hashlib
source=root/'stage-37/canonical-patch18/discovery18_years.csv'
check(hashlib.sha256(source.read_bytes()).hexdigest()=='0447c2e163d0bc3172f3c8704b18b337c4e7e0218c05aded14f6111bf42b8eba','ஆண்டு எல்லைகள் மாறின')
with source.open() as f:
    records=[dict(label=r['label'],yr=int(r['yr']),o=int(r['o']),k=int(r['k'])) for r in csv.DictReader(f)]
SMALL=LARGE=json.dumps(records)
query(TEST,'ranks',(D/'test_ranks.sql').read_text(),{'rows':SMALL},save='ranks.csv')
query(TEST,'actual',(D/'test_actual.sql').read_text(),{'rows':LARGE},save='actual.jsonl')
check(snapshot(TEST,'after','stage52_legacy')==before,'பழைய வரையறை மாறியது')
finish(base,['stage52_legacy','stage53_patch'])
