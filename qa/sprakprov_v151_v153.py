#!/usr/bin/env python3
"""Låst Native-matrise for V151–V153; uavhengig heiltalskontroll."""
import hashlib, json, os, re, resource, subprocess, sys, time
from collections import Counter
from pathlib import Path

if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(20000)
M = (1 << 127) - 1
BRANCH = 'qa/awk-sprakrevisjon-v151-v153-20261213'
SOURCE = 'tests/awk_boundary_regression.awk'
OUTPUT = Path('sprakprov_v151_v153')
MANIFEST = 'qa/sprakprov_v151_v153_pinnar.json'
SCRIPT = 'qa/sprakprov_v151_v153.py'
WORKFLOW = '.github/workflows/sprakprov-v151-v153.yml'
BASE_TREE = '520b399032b39c8770e31fd6885c6816dbbb22fd'
BASE_FILES = {'src/bigint.awk': '8fe3803e6a2c4c6c7e9608bcb70db89b526e060f', 'src/normative_oracle.awk': 'aa8d40ecc1fb01bb12dba29850890ae479462458', 'CANONICAL_NAMES_LOCK.sha256': '84dd7a63cc4c4dfb6a2a2a44e735bc283ae52200'}
ORDER = ('B', 'C153', 'D153', 'C152', 'D152', 'C151', 'D151')
ROW_SHA = {'D': '8a5e2d368119a5d60e389a8f36994c042ac3b506444e9fabd232e5fde520488d', 'C153': '3fe2485718fcbe32f241825cec023cccc6bf10a72de4ea05b94728491d0eabe3', 'C152': '722d5f7818250081cc98361f23697835762bc5b9c65bdef897f815f7a36b3700', 'C151': 'c9adc5eb4873aed083b5a1f3189a44e230f88a1796516272b2286379d1c840fb'}
SUFFIXES = 'FIFTIETH FIFTY_FIRST FIFTY_SECOND FIFTY_THIRD FIFTY_FOURTH FIFTY_FIFTH FIFTY_SIXTH FIFTY_SEVENTH FIFTY_EIGHTH FIFTY_NINTH SIXTIETH SIXTY_FIRST SIXTY_SECOND SIXTY_THIRD SIXTY_FOURTH SIXTY_FIFTH SIXTY_SIXTH SIXTY_SEVENTH SIXTY_EIGHTH SIXTY_NINTH SEVENTIETH SEVENTY_FIRST SEVENTY_SECOND SEVENTY_THIRD SEVENTY_FOURTH SEVENTY_FIFTH SEVENTY_SIXTH'.split()

def krev(ok, melding):
    if not ok:
        raise ValueError(melding)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def git(*args):
    return subprocess.check_output(['git', *args], timeout=60)

def once(s, old, new):
    krev(s.count(old) == 1, 'Ikkje eintydig anker: ' + old[:100])
    return s.replace(old, new, 1)

def routes(source):
    out = {v: int(x) for v, x in re.findall(r'^function sprakveg_v(\d+)\(\) \{\n    return ([02])\n\}', source, re.M)}
    for f, tag in [('spraktillegg_v161', 'tillegg161'), ('sprakplass_v161', 'plass161')]:
        krev(source.count('function '+f+'() {\n    return 2\n}') == 1, 'Uventa særveg ' + f)
        out[tag] = 2
    return out

def route_marker(source, fn, tag, marker=True):
    pat = re.compile(r'^([ \t]*)if \(' + re.escape(fn) + r'\(\) == 1\) \{\n', re.M)
    matches = list(pat.finditer(source))
    krev(len(matches) == 1, 'Ikkje eintydig veg ' + fn)
    m = matches[0]; ind = m.group(1)
    prefix = ind + f'printf "VEG|{tag}|%d\\n", {fn}()\n' if marker else ''
    return source[:m.start()] + prefix + m.group() + ind + f'    print "GAMAL|{tag}"\n' + source[m.end():]

def instrument(source):
    values = routes(source)
    s = once(source, '    CASES++\n', '    CASES++\n    printf "PROV|%s|%s|%s\\n", label, actual, expected\n')
    for tag in values:
        if tag.isdecimal():
            s = route_marker(s, 'sprakveg_v'+tag, tag)
    s = route_marker(s, 'spraktillegg_v161', 'tillegg161')
    s = route_marker(s, 'sprakplass_v161', 'plass161', False)
    # Plassmerket må liggje på den aktive vegen, ikkje inne i eit inaktivt tillegg.
    anchor = 'function spraktilleggny_v161() {\n'
    s = once(s, anchor, anchor + '    printf "VEG|plass161|%d\\n", sprakplass_v161()\n')
    for tag, val in values.items():
        fn = {'tillegg161': 'spraktilleggny_v161', 'plass161': 'sprakflytt_v161'}.get(tag, 'sprakny_v'+tag)
        anchor = 'function '+fn+'() {\n'
        if anchor in s:
            s = once(s, anchor, anchor+f'    print "NY|{tag}"\n')
        else:
            krev(val == 0, 'Manglar aktiv funksjon ' + fn)
    powers = ''.join(f'    printf "POTENS|{n}|%s\\n", WIDE_HUNDRED_{suffix}\n' for n,suffix in zip(range(150,177),SUFFIXES))
    return once(s, '    if (FAILURES) {\n', powers+'    if (FAILURES) {\n')

def labels(p):
    if p <= 173:
        return [f'brei grense ved opphavleg M^{p} ({p} siffer)', f'brei avvising framover ved opphavleg M^{p}+1 ({p+1} siffer)', f'brei godkjenning bakover ved opphavleg M^{p}+1 ({p+1} siffer)', f'brei omslag framover ved opphavleg M^{p}+1 ({p+1} siffer)']
    return [f'vid opphavleg {p}-siffergrense', f'vid opphavleg {p+1}-siffer avvising framover', f'vid opphavleg {p+1}-siffer godkjenning bakover', f'vid opphavleg {p+1}-siffer omslag framover']

def horner(cs):
    acc = 0
    for c in reversed(cs):
        acc = acc*M+c
    return acc

def expected_window():
    result = []
    for p in range(150,177):
        values = (horner([i-p for i in range(p)]+[1]), 1, horner([p+1,-2]+[-i for i in range(2,p)]+[1]), horner([1-p,1]+[i-1 for i in range(2,p)]))
        result.extend((label,str(x),str(x)) for label,x in zip(labels(p),values))
    return result

def verify_output(name, source, raw):
    lines = raw.decode('utf-8','strict').splitlines()
    n = 727 if name.startswith('C') else 731
    krev(lines and lines[-1] == f'BESTÅTT: {n} innebygde AWK-grensepåstandar', 'Feil sluttlinje')
    rows, rowbytes, found, powers, new, old = [], [], {}, {}, [], []
    for line in lines[:-1]:
        fields = line.split('|')
        kind = fields[0]
        if kind == 'PROV':
            krev(len(fields)==4 and fields[2]==fields[3], 'Avvik i påstand')
            rows.append(tuple(fields[1:])); rowbytes.append((line+'\n').encode())
        elif kind in ('VEG','POTENS'):
            dest = found if kind=='VEG' else powers
            krev(len(fields)==3 and fields[1] not in dest, 'Ugyldig eller duplisert merke')
            dest[fields[1]] = int(fields[2]) if kind=='VEG' else fields[2]
        elif kind in ('NY','GAMAL'):
            krev(len(fields)==2, 'Ugyldig hjelpemerke')
            (new if kind=='NY' else old).append(fields[1])
        else:
            raise ValueError('Uventa utskrift: '+line[:100])
    digest = sha(b''.join(rowbytes))
    krev(len(rows)==n and digest==ROW_SHA[name if name.startswith('C') else 'D'], 'Heile påstandsrekkja avvik frå låst D157')
    window = expected_window(); all_labels = {r[0] for r in window}
    removed = set(labels(int(name[1:])-1)) if name.startswith('C') else set()
    wanted = [r for r in window if r[0] not in removed]
    krev([r for r in rows if r[0] in all_labels]==wanted, 'Uavhengig Horner-vindauge avvik')
    route = routes(source)
    expected_count = 19 + sum(int(name[1:]) <= v for v in (156,155,154,153,152,151))
    krev(len(route)==expected_count and found==route, 'Vegmerka avvik')
    krev(not old and Counter(new)==Counter(k for k,v in route.items() if v==2), 'Utførte hjelpevegar avvik')
    krev(powers=={str(p):str(M**p) for p in range(150,177)}, 'Potensrekkja avvik')
    return {'assertions':n,'ordered_rows_sha256':digest,'horner_rows':len(wanted),'powers':len(powers),'route_markers':len(found),'new_path_markers':len(new),'old_path_markers':len(old),'transcript_lines':len(lines),'final':lines[-1]}

def check_sources(pins):
    krev(tuple(pins)==ORDER, 'Feil manifestrekkje')
    b = pins['B']['commit']; d = pins['D151']['commit']; head=git('rev-parse','HEAD').decode().strip()
    krev(git('rev-parse',b+'^{tree}').decode().strip()==BASE_TREE, 'Grunnlagstreet avvik')
    krev(git('rev-parse',head+'^').decode().strip()==d, 'QA-forelder avvik')
    changed=git('diff','--name-only',d,head).decode().splitlines()
    krev(set(changed)=={MANIFEST,SCRIPT,WORKFLOW}, 'QA-filene avvik')
    krev(not git('status','--porcelain','--untracked-files=all'), 'Arbeidstreet er ikkje reint')
    for path,blob in BASE_FILES.items():
        krev(git('rev-parse',head+':'+path).decode().strip()==blob, 'Låst blob avvik '+path)
        krev(Path(path).read_bytes()==git('show',b+':'+path), 'Låst fil avvik '+path)
    for line in Path('CANONICAL_NAMES_LOCK.sha256').read_text().splitlines():
        if line.strip():
            digest,path=line.split(maxsplit=1)
            krev(sha(git('show',head+':'+path))==digest, 'Namnelås avvik '+path)
    previous=None; sources={}
    for name,pin in pins.items():
        rev=pin['commit']; raw=git('show',rev+':'+SOURCE)
        krev(len(raw)==pin['bytes'] and sha(raw)==pin['sha256'] and git('rev-parse',rev+':'+SOURCE).decode().strip()==pin['blob'], 'Kjeldepinne avvik '+name)
        if previous:
            krev(git('rev-list','--parents','-n','1',rev).decode().split()==[rev,previous], 'Forelder avvik '+name)
            krev(git('diff','--name-only',previous,rev).decode().splitlines()==[SOURCE], 'Endra fil avvik '+name)
        sources[name]=raw.decode('utf-8','strict');previous=rev
    return sources

def main():
    name=os.environ['QA_CANDIDATE']; head=os.environ['GITHUB_SHA']; run=int(os.environ['GITHUB_RUN_ID'])
    krev(name in ORDER[1:] and os.environ['GITHUB_REF_NAME']==BRANCH and run>0, 'Feil køyreidentitet')
    krev(git('rev-parse','HEAD').decode().strip()==head, 'HEAD avvik')
    pins=json.loads(Path(MANIFEST).read_text()); sources=check_sources(pins)
    source=sources[name]; inst=instrument(source).encode(); OUTPUT.mkdir(exist_ok=False)
    (OUTPUT/(name+'.source.awk')).write_bytes(source.encode()); path=OUTPUT/(name+'.instrumented.awk'); path.write_bytes(inst)
    def limit(): resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    start=time.monotonic()
    try:
        p=subprocess.run(['awk','-f','src/bigint.awk','-f','src/normative_oracle.awk','-f',str(path)],input=b'',capture_output=True,timeout=8400,preexec_fn=limit,env={**os.environ,'LC_ALL':'C'})
        out,err,code=p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired as e:
        out,err,code=e.stdout or b'',e.stderr or b'',124
    seconds=round(time.monotonic()-start,3); rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    (OUTPUT/(name+'.ut.txt')).write_bytes(out); (OUTPUT/(name+'.feil.txt')).write_bytes(err)
    record={'revision':pins[name]['commit'],'source_sha256':sha(source.encode()),'instrumented_sha256':sha(inst),'stdout_sha256':sha(out),'stderr_sha256':sha(err),'exit_code':code,'seconds':seconds,'max_child_rss_kib':rss}
    report={'schema':'awk-v151-v153-native-qa-v001-matrix','run_id':run,'workflow_sha':head,'branch':BRANCH,'candidate':name,'pins':pins,'candidates':{name:record},'status':'NOT_ACCEPTED'}
    def save(): (OUTPUT/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    save(); krev(code==0 and not err and seconds<=8400 and rss<=2097152,'AWK-prosess eller ressursgrense avvik')
    record.update(verify_output(name,source,out)); krev(git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain','--untracked-files=no'),'Arbeidstreet vart endra')
    report['status']='PASS';save();print(name,'BESTÅTT',seconds,'sekund',flush=True)

if __name__=='__main__':
    try: main()
    except Exception as e:
        OUTPUT.mkdir(exist_ok=True);(OUTPUT/'feil.txt').write_text(str(e)+'\n');raise
