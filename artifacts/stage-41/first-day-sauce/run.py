"""தனிமைப்படுத்திய வழிகளை அளந்து, மாறாத வரையறைகளைச் சரிபார்."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'stage-44/canonical-discovery22'))
from isolated import D,TEST,FIXTURE,query,start,finish,snapshot,check
base=start(22)
old=root/'stage-40/target-sauce'
query(TEST,'legacy20',(old/'legacy20.sql').read_text())
before=snapshot(TEST,'before','stage40_legacy')
query(TEST,'patch20',(D/'patch20.sql').read_text())
snapshot(TEST,'patch','stage41_patch')
query(TEST,'sample',(D/'observe.sql').read_text(),{'fixture':FIXTURE})
query(TEST,'ranks',(D/'test_ranks.sql').read_text(),{'fixture':FIXTURE},save='ranks.csv')
query(TEST,'actual',(D/'test_actual.sql').read_text(),{'fixture':FIXTURE},save='actual.jsonl')
query(TEST,'drop-sample','DROP TABLE stage40_legacy.observed;')
check(snapshot(TEST,'after','stage40_legacy')==before,'பழைய வரையறை மாறியது')
finish(base,['stage40_legacy','stage41_patch'])
