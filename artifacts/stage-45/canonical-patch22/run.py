"""இரண்டு தனித்த பெயர்த் தேர்வுகளையும் அதே தரவுத்தளத்தில் சரிபார்."""
from pathlib import Path
import sys
old=Path(__file__).resolve().parents[2]/'stage-44/canonical-discovery22'
sys.path.insert(0,str(old))
from isolated import D,TEST,FIXTURE,query,start,finish,snapshot,check
base=start(21)
query(TEST,'legacy22',(old/'legacy22.sql').read_text())
before=snapshot(TEST,'before','stage44_legacy')
query(TEST,'patch22',(D/'patch22.sql').read_text())
snapshot(TEST,'patch','stage45_patch')
query(TEST,'ranks',(D/'test_ranks.sql').read_text(),save='ranks.csv')
query(TEST,'actual',(D/'test_actual.sql').read_text(),{'fixture':FIXTURE},save='actual.jsonl')
check(snapshot(TEST,'after','stage44_legacy')==before,'பழைய வரையறை மாறியது')
finish(base,['stage44_legacy','stage45_patch'])
