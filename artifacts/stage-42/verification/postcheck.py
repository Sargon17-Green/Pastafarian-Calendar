from pathlib import Path
import json, sys, zipfile, io, csv
from review42 import selections, ranks, parse, review
from receipt_check import checked_zip,measure

def reject(f,*args):
    try:
        f(*args)
    except (AssertionError,ValueError,KeyError,TypeError):
        return 1
    raise RuntimeError('தவறான தொகுப்பு ஏற்கப்பட்டது')

path,sha,head,run=sys.argv[1:]
d=checked_zip(path,sha)
measure(d,head,run,'artifacts/stage-42/canonical-discovery21')
verified=review(path)
rank=d['rank.csv'].decode().splitlines()
sx=d['selection.jsonl'].decode().splitlines()
fx=parse(d['fixtures.json'])
proof=parse(d['counterexample.json'])
c=0
for bad in [rank[:-1],rank+[rank[1]],rank[:-1]+[rank[1]],rank+['13,6,1,999,1:1:1:1:1:8'],rank[:1]+[rank[1]+':1']+rank[2:]]:
    c+=reject(ranks,'\n'.join(bad),proof)
for bad in [sx[:-1],sx+[sx[0]],sx[:-1]+[sx[1]],[sx[0].replace('"day":','"day":0,"day":',1)]+sx[1:]]:
    c+=reject(selections,'\n'.join(bad),fx)
for field,value in [('legacy_parts',[1]),('production_parts',[False]),('k',True),('legacy_rank',1.0),('gate',999),('x',None)]:
    bad=dict(json.loads(sx[0]))
    bad[field]=value
    c+=reject(selections,'\n'.join([json.dumps(bad)]+sx[1:]),fx)
assert c==15
verified['bad_inputs_rejected']=c
verified['max_runtime_ms']=max(json.loads(s)['elapsed_ms'] for s in d['receipts.jsonl'].splitlines())
verified['artifact_sha256']=sha
verified['byte_size']=Path(path).stat().st_size
verified['crc_entries']=len(d)
verified['manifest_entries']=len(d)-1
verified['run_id']=int(run)
verified['tested_sha']=head
print(json.dumps(verified,ensure_ascii=False,indent=2))
Path('verified42.json').write_text(json.dumps(verified,ensure_ascii=False,indent=2)+'\n')
