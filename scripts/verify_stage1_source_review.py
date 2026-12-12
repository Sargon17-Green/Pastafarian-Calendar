"""Stage1-imi nalunaarsuiffiup najoqqutassallu ataqatigiinnerat misissoruk."""
import csv
import hashlib
import io
import json
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / 'catalog/STAGE1_SOURCE_ONLY_REVIEW_LEDGER_20261211.json'
STATES = ('SOURCE_VERIFIED', 'UNRESOLVED', 'RESEARCH_PENDING', 'SOURCE_UNAVAILABLE')
FILES = {
    'witness_blob': ('NORMATIVE_NAME_WITNESS.csv', '75cd85927188cece31b7a0712d472644a630d550'),
    'queue_blob': ('catalog_review_queue.csv', '8ca7ebc9ded65eb4bc0ce5193d10f0309c3f2410'),
    'memo_blob': ('STAGE1_KALAALLISUT_INDIVIDUAL_REVIEW_MEMO_20261211.md', 'cb428f5656e1134daa6f2ba11630df8af128f13c'),
}


def require(condition, why):
    if not condition:
        raise ValueError(why)


def pinned(name, ledger):
    filename, sha = FILES[name]
    raw = (ROOT / 'catalog' / filename).read_bytes()
    actual = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    require(actual == sha == ledger[name], filename)
    return raw.decode('utf-8')


def verify(d):
    require(d['project_id'] == 'PC-BRANCH-SYSTEMVERILOG-KALAALLISUT', 'project_id')
    require(d['owner_decision'] == '2026-12-11_NO_PERSON_OR_INSTITUTION_CONTACT', 'owner_decision')
    witness = list(csv.DictReader(io.StringIO(pinned('witness_blob', d))))
    queue = list(csv.DictReader(io.StringIO(pinned('queue_blob', d))))
    pinned('memo_blob', d)
    expected = [f'{k}:{i}' for k, count in [('cutlet', 17), ('month', 47)] for i in range(1, count+1)]
    require(len(witness) == len(queue) == len(d['entries']) == 64, '64')
    latest = d['last_review']
    corpus = latest['source_crosscheck_20261212']['dictionary']
    blobs = set(corpus['blobs'])
    require(len(blobs) == 23 and corpus['entries_checked'] == 64, 'ODS')
    totals = Counter()
    forms = set()
    pending = []
    matches = 0
    for key, w, q, row in zip(expected, witness, queue, d['entries']):
        require(key == row['key'] == w['kind']+':'+w['canonical_index']
                == q['catalog']+':'+q['canonical_index'], key)
        require(row['normative_maltese_witness'] == w['normative_maltese_witness'], key)
        require(q['native_review_status'] == 'PENDING' and not q['reviewer'] and not q['decision'], key)
        status = row['source_review_status']
        require(status in STATES and row['assessment'].strip(), key)
        totals[status] += 1
        if status != 'SOURCE_VERIFIED':
            pending.append(key)
        term = row['source_review_candidate']
        require(term and term == term.strip() and term not in forms, key)
        require(row['source_review_candidate_nfc'] is True and unicodedata.normalize('NFC', term) == term, key)
        forms.add(term)
        matches += bool(row['chicago_2018_matches'])
        for ref in row['chicago_2018_matches']:
            require(ref['blob'] in blobs and ref['sheet'] and ref['row'] > 0, key)
        links = set()
        for field in ('semantic_evidence', 'orthography_evidence', 'usage_evidence'):
            require(status != 'SOURCE_VERIFIED' or row[field], key+' '+field)
            for r in row[field]:
                require(all(r[x].strip() for x in ('publisher','location','excerpt','title','assessment')), key)
                require(date.fromisoformat(r['access_date']) <= date.fromisoformat(row['review_date']), key)
                u = urlsplit(r['url'])
                require(u.scheme in ('http', 'https') and u.hostname, key)
                links.add((u.hostname, u.path, u.query))
        require(status != 'SOURCE_VERIFIED' or len(links) >= 2, key)
    require(corpus['keys_with_matches'] == matches, 'ODS')
    require(latest['followup_keys'] == pending, 'followup_keys')
    counts = {s: totals[s] for s in STATES}
    require(latest['status_counts'] == counts, 'status_counts')
    require(all(d[k.lower()] == n for k,n in counts.items()), 'status')
    require(d['native_approved'] == 0, 'native_approved')
    summary = f"STAGE1_SOURCE_REVIEW_LEDGER={totals['SOURCE_VERIFIED']}_SOURCE_VERIFIED_{totals['UNRESOLVED']}_UNRESOLVED"
    require([s for s in (ROOT/'DEVELOPMENT_STAGE.md').read_text(encoding='utf-8').splitlines()
             if s.startswith('STAGE1_SOURCE_REVIEW_LEDGER=')] == [summary], 'DEVELOPMENT_STAGE.md')
    return dict(counts, NFC=len(forms), ODS=matches, APPROVED=0)


if __name__ == '__main__':
    print(json.dumps(verify(json.loads(LEDGER.read_text(encoding='utf-8'))), sort_keys=True))
