"""ஆண்டு எண் இல்லாத உள்ளீடுகளுக்கு அடித்தளத்திலிருந்து துல்லிய முழு எண் நடை."""
import sys
from pathlib import Path
import hashlib
import json
sys.path.insert(0,'artifacts/stage-54/verification')
from years54 import years,F,check
from compare54 import names,evaluate,answer,digest
sys.set_int_max_str_digits(30000)
FAR=[('one',F,-36375945),('zero',F,-36378305),('negative',F,-36387500)]
NEAR=[('prior',F,-15057703),('first',F,-15057702),('inside',F,-15056944),
      ('self',F,F),('close',F,-15053459),('next',F,-15053458),
      ('left',F-1,F-1),('across',F-1,F+1),('right',F+1,F+1),('back',F+1,F-1)]

def checksum(rows):
    return hashlib.sha256(''.join(','.join(map(str,row))+'\n' for row in rows).encode('ascii')).hexdigest()

def expected(table,cases):
    book=names()
    records={}
    for c,items in sorted(table.items()):
        for y,item in items.items():
            gates=item['gates']
            selected=[(name,t) for name,calc,t in cases if calc==c and gates[0]<t<=gates[-1]]
            if not selected:
                continue
            data,count,rank=evaluate(c,y,gates)
            for name,t in selected:
                check(name not in records,'நகல் கால எல்லை')
                records[name]=dict(c=c,t=t,answer=answer(t,y,gates,data,book),
                  steps=abs(y-5000),structure=digest(data),weaving_count_sha256=digest(count),
                  weaving_rank_sha256=digest(rank))
    check(len(records)==len(cases),'முழுமையற்ற நாள் நடை')
    return records

def compute():
    table,gaps=years(F,last=-1,top=5000)
    yr=checksum((y,r['oi'],r['ci'],r['gates'][0],r['gates'][-1]) for y,r in table.items())
    gs=checksum(gaps.items())
    check(len(gaps)==42510 and len(table)==5002,'தேடல் எண்ணிக்கை')
    check(gs=='51b864d612f603c98946d3d8ed850cbc23c6a41a5bd2f5f8ad675f5d40a0d889','வாயில் நடை')
    check(yr=='38378624c1678187d4b46a7ce4367edb081d38d60616ef65cdd1bc3f7c13d69a','ஆண்டு நடை')
    near={c:years(c,4999,5001)[0] for c in (F-1,F,F+1)}
    records=expected({F:table},FAR)|expected(near,NEAR)
    check([records[name]['answer']['year_number'] for name,_,_ in FAR]==[1,0,-1],'தொலை ஆண்டுகள்')
    return dict(years=yr,gaps=gs,ordered_gaps=checksum(sorted(gaps.items())),answers=records)

if __name__=='__main__':
    print(json.dumps(compute(),ensure_ascii=False,sort_keys=True,indent=2))
