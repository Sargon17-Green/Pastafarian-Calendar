"""தனிமைப்படுத்திய வழிகளை அளந்து, மாறாத வரையறைகளைச் சரிபார்."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'stage-44/canonical-discovery22'))
from isolated import D,TEST,FIXTURE,query,start,finish,snapshot,check
base=start(24)
old=root/'stage-50/canonical-discovery25'
query(TEST,'legacy25',(old/'legacy25.sql').read_text())
before=snapshot(TEST,'before','stage50_legacy')
query(TEST,'patch25',(D/'patch25.sql').read_text())
snapshot(TEST,'patch','stage51_patch')
import csv,json,hashlib
def fixture(file,expected):
    raw=(old/file).read_bytes()
    check(hashlib.sha256(raw).hexdigest()==expected,'கட்டம் 49 வரிசைகள் மாறின')
    data=raw.decode().splitlines()
    if file.endswith('csv'):
        words=[list(map(int,r['patched'].split(':'))) for r in csv.DictReader(data)]
    else:
        words=[json.loads(line)['patched'] for line in data]
    return json.dumps([dict(i=i,word=w) for i,w in enumerate(words,1)],separators=(',',':'))
SMALL=fixture('small49.csv','380f7205bc041558ba6d4f100ae0cdac3292f0c5c8ead77bc1a1308c617afd4b')
LARGE=fixture('full49.jsonl','c24ed5a49c533e9a5049b30d6762bff163c4022adf82f0c3bdd40d7c2e8c72ac')
query(TEST,'ranks',(D/'test_ranks.sql').read_text(),{'rows':SMALL},save='ranks.csv')
query(TEST,'actual',(D/'test_actual.sql').read_text(),{'rows':LARGE},save='actual.jsonl')
check(snapshot(TEST,'after','stage50_legacy')==before,'பழைய வரையறை மாறியது')
finish(base,['stage50_legacy','stage51_patch'])
