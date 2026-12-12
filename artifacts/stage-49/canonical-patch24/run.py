"""தனிமைப்படுத்திய வழிகளை அளந்து, மாறாத வரையறைகளைச் சரிபார்."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'stage-44/canonical-discovery22'))
from isolated import D,TEST,FIXTURE,query,start,finish,snapshot,check
base=start(24)
old=root/'stage-48/canonical-discovery24'
query(TEST,'legacy24',(old/'legacy24.sql').read_text())
before=snapshot(TEST,'before','stage48_legacy')
query(TEST,'patch24',(D/'patch24.sql').read_text())
snapshot(TEST,'patch','stage49_patch')
query(TEST,'ranks',(D/'test_ranks.sql').read_text(),save='ranks.csv')
query(TEST,'actual',(D/'test_actual.sql').read_text(),{'fixture':FIXTURE},save='actual.jsonl')
check(snapshot(TEST,'after','stage48_legacy')==before,'பழைய வரையறை மாறியது')
finish(base,['stage48_legacy','stage49_patch'])
