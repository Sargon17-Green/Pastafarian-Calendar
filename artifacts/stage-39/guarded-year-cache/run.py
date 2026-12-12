"""தனிமைப்படுத்திய வழிகளை அளந்து, மாறாத வரையறைகளைச் சரிபார்."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'stage-44/canonical-discovery22'))
from isolated import D,TEST,FIXTURE,query,start,finish,snapshot,check
base=start(22)
old=root/'stage-38/year-cache'
query(TEST,'legacy19',(old/'legacy19.sql').read_text())
before=snapshot(TEST,'before','stage38_legacy')
query(TEST,'patch19',(D/'patch19.sql').read_text())
snapshot(TEST,'patch','stage39_patch')
query(TEST,'ranks',(D/'test_ranks.sql').read_text(),{'fixture':FIXTURE},save='ranks.csv')
query(TEST,'actual',(D/'test_actual.sql').read_text(),{'fixture':FIXTURE},save='actual.jsonl')
check(snapshot(TEST,'after','stage38_legacy')==before,'பழைய வரையறை மாறியது')
finish(base,['stage38_legacy','stage39_patch'])
