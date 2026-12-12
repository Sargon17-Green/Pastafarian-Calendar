"""தனிமைப்படுத்திய வழிகளை அளந்து, மாறாத வரையறைகளைச் சரிபார்."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'stage-44/canonical-discovery22'))
from isolated import D,TEST,FIXTURE,query,start,finish,snapshot,check
base=start(22)
old=root/'stage-46/canonical-discovery23'
query(TEST,'legacy23',(old/'legacy23.sql').read_text())
before=snapshot(TEST,'before','stage46_legacy')
query(TEST,'ranks',(D/'test_ranks.sql').read_text(),save='ranks.csv')
query(TEST,'actual',(D/'test_actual.sql').read_text(),{'fixture':FIXTURE},save='actual.jsonl')
check(snapshot(TEST,'after','stage46_legacy')==before,'பழைய வரையறை மாறியது')
finish(base,['stage46_legacy'])
