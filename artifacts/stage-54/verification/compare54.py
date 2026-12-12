"""கட்டம் 54. வாயில், ஆண்டு, பகிர்வு, நெசவு முதல் ஐந்து புலங்கள் வரை சுயாதீன மறுகணக்கு."""
from pathlib import Path
import collections
import hashlib
import json
import re
import sys
import zipfile

sys.path[:0]=['artifacts/stage-42/canonical-discovery21','artifacts/stage-54/integration']
from derive_inputs import F
from years54 import years
from model54 import structure
from weave54 import weave

def names():
    src=next(Path('sql').glob('01_*.sql')).read_text().replace('::text','')
    rows=re.findall(r"\('(CUTLET|MONTH)',(\d+),'([^']+)'\)",src)
    book={(family,int(i)):name for family,i,name in rows}
    if len(rows)!=64 or len(book)!=64:
        raise ValueError('பெயர் அட்டவணை')
    return book

def encoded(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()

def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()

def evaluate(c,year,gate_days):
    data=structure(c,year,gate_days)
    count,q,word=weave(data['month_lengths'],data.pop('sauce'))
    if not (1<=q<=count and len(word)==gate_days[-1]-gate_days[0]
            and [word.count(j) for j in range(1,data['month_count']+1)]==data['month_lengths']):
        raise ValueError('நெசவு')
    data['month_weaving']=word
    return data,count,q

def answer(t,y,gates,data,book):
    if not gates[0]<t<=gates[-1]:
        raise ValueError('ஆண்டின் எல்லை')
    cur=0
    pieces=[]
    for i,size in enumerate(data['cutlet_partition']):
        pieces.append((gates[cur],gates[cur+size],data['cutlet_name_indices'][i]))
        cur+=size
    [(op,cl,k)]=[pair for pair in pieces if pair[0]<t<=pair[1]]
    prefix=data['month_weaving'][:t-gates[0]]
    m=prefix[-1]
    return dict(year_number=y,cutlet_name=book['CUTLET',k],day_in_cutlet=t-op,
                month_name=book['MONTH',data['month_name_indices'][m-1]],day_in_month=prefix.count(m))

def main(path=None):
    golden=next(Path('sql/test').glob('151_*.jsonl'))
    if hashlib.sha256(golden.read_bytes()).hexdigest()!='2570522f5f94cc490bc70a0b49ca5eaa0d55b8989eac0bf06e2f0b1ad480036f':
        raise ValueError('மூலத்தின் அடையாளம்')
    expected={r['case_id']:r for r in map(json.loads,golden.read_text().splitlines())}
    result={}
    if path:
        with zipfile.ZipFile(path) as z:
            raw=list(map(json.loads,z.read('actual.jsonl').splitlines()))
            result={r['case_id']:r for r in raw}
            if len(result)!=len(raw) or set(result)!=set(expected)|{'cold','warm','retry1','retry2'}:
                raise ValueError('முழுமையற்ற காப்பகம்')
    if len(expected)!=29 or {r['calculation_day'] for r in expected.values()}!={F}:
        raise ValueError('உள்ளீட்டு நாள்')
    trace={}
    table,gaps=years(F,trace=trace)
    book=names()
    records={}
    for y,item in sorted(table.items()):
        gates=item['gates']
        selected=[(k,r) for k,r in expected.items() if gates[0]<r['target_day']<=gates[-1]]
        if not selected:
            continue
        data,count,q=evaluate(F,y,gates)
        for k,r in selected:
            if k in records:
                raise ValueError('ஒரே தேர்வு இரு ஆண்டுகளில்')
            t=r['target_day']
            value=answer(t,y,gates,data,book)
            if value!=r['expected']:
                raise ValueError((k,value,r['expected']))
            if path and result[k]!=dict(case_id=k,calculation_day=F,target_day=t,answer=value):
                raise ValueError((k,result[k],value))
            records[k]=value
        print(json.dumps(dict(year=y,oi=item['oi'],ci=item['ci'],days=len(data['month_weaving']),
            candidates=len(trace[y]['candidates']),rank=trace[y]['rank'],cutlets=data['cutlet_count'],
            months=data['month_count'],cases=len(selected),weaving_digits=len(str(count)),
            winding_rank_sha256=digest(q),structure_sha256=digest(data)),sort_keys=True),flush=True)
    if records.keys()!=expected.keys():
        raise ValueError('விடுபட்ட கணக்கு')
    print(json.dumps(dict(cases=len(records),fields=5*len(records),differences=0,
          years=len({x['year_number'] for x in records.values()}),answers_sha256=digest(records),
          native=bool(path)),sort_keys=True))

if __name__=='__main__':
    sys.set_int_max_str_digits(30000)
    main(*sys.argv[1:])
