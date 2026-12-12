"""கட்டம் 54 காப்பகத்தின் விரிவான நிபந்தனைகளைத் தனியாக ஒப்பிடுக."""
from pathlib import Path
import json, re, sys, zipfile
sys.path.insert(0,'artifacts/stage-42/canonical-discovery21')
from derive_inputs import gap

def check(x,why):
    if not x:
        raise ValueError(why)

def validate(read):
    rows=[json.loads(x) for x in read('receipts.jsonl').splitlines()]
    r={x['tag']:x for x in rows}
    check(len(rows)==len(r) and all(x['exit_code']==0 for x in rows),'அழைப்புகள்')
    check(read('isolated_qa-before-stage54.sql')==read('isolated_qa-after-stage54.sql'),'செயலிகள்')
    src=next(Path('sql').glob('01_*.sql')).read_text().replace('::text','')
    names=re.findall(r"\('(CUTLET|MONTH)',(\d+),'([^']+)'\)",src)
    wanted=''.join('|'.join(row)+'\n' for row in names)
    check(len(names)==64 and wanted==read('names-before.txt')==read('names-after.txt'),'மூலப் பெயர்கள்')
    check(r['controls']['stdout'].strip()=='4|6|P5401|5000|5000|5000','காவல்கள்')
    # திருத்தப்பட்ட அடியின் எண்ணிக்கையும் விடையும் தனியாகச் சரிபார்.
    m=2**127-1
    wanted=[]
    for v,sign in [(1,1),(2,-1)]:
        for space in (m,m*m):
            n=(space+1)//2
            x=m-177
            ticket=x if space==m else x+(x+sign-1)*m
            steps=space+1-ticket if sign==1 else ticket-n
            check(steps>0 and (ticket+steps*sign-1)%space+1==(1 if sign==1 else n),'எல்லை')
            wanted.append(dict(v=v,n=n,sample=[1 if sign==1 else n,steps,sign,ticket,space]))
    check(list(map(json.loads,read('jumps.jsonl').splitlines()))==wanted,'வளைய அடி எண்ணிக்கை')
    pairs=[tuple(map(int,l.split('|'))) for l in read('gaps.txt').splitlines()]
    check(pairs==[(i,gap(i)) for i in range(-64,65) if i],'இடைவெளி')
    check(r['case-0']['elapsed_ms']>0 and r['gaps-check']['stdout'].strip()=='128','முன்கணிப்பு')
    for tag,attempts,hit in [('cold',1,False),('warm',1,True),('retry1',2,False),('retry2',3,False)]:
        t=json.loads(r['trace-'+tag]['stdout'])
        pcs=[10,20]+([] if hit else [30])+[40,50,60,70,80]
        check(t['trace']==['BOOTSTRAP_ENTER','BOOTSTRAP_VALIDATE']+['H'+str(i) for i in pcs],tag)
        check(t['case']==tag and t['attempts']==attempts and t['hit'] is hit and
              t['metrics']['cache'] is hit and t['metrics']['steps']==4,tag)
    print('வாயில்கள் 128/128, நூல் 64/64, மறுப்புகள் 4/4, சேமிப்பு 6/6, மீட்பு 4/4, P5401, தனிமை 3/3')

if __name__=='__main__':
    p=Path(sys.argv[1])
    if p.is_dir():
        validate(lambda k:(p/k).read_text())
    else:
        with zipfile.ZipFile(p) as z:
            validate(lambda k:z.read(k).decode())
