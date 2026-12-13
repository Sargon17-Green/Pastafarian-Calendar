"""Taaguutit allakkamut saqqummersinneqarsimasumullu sanilliukkit."""
import hashlib
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from verify_stage1_source_review import LEDGER, require, verify


def read_file(directory, name, blob):
    data = (directory / name).read_bytes()
    git_blob = b'blob ' + str(len(data)).encode() + b'\0' + data
    require(hashlib.sha1(git_blob).hexdigest() == blob, name)
    return data


def check(directory):
    d = json.loads(LEDGER.read_text(encoding='utf8'))
    report = verify(d)
    audit = d['last_review']['semantic_crosscheck_20261213']
    src = audit['source']
    raw = read_file(directory, 'source.txt', src['sha'])
    require(hashlib.sha256(raw).hexdigest() == src['sha256'], 'SHA256')
    lines = raw.decode('utf8').split('\n')
    originals = lines[855:872] + lines[961:1008]
    require(all(x.startswith('- ') for x in originals), '17+47')
    forms = {}
    for name, key in [('semantic', 'master'), ('en', 'en'), ('da', 'da')]:
        html = read_file(directory, name+'.html', src[key+'_blob']).decode('utf8')
        forms[key] = re.findall(r'<summary>([^<>]+)</summary>', html)
        require(len(forms[key]) == 64, name)
    require(forms['master'] == [x[2:] for x in originals], '64')
    data = {e['key']: e for e in d['entries']}
    indices = list(data)
    require(len(audit['reviewed_keys']) == len(set(audit['reviewed_keys'])) == 11, '11')
    for key in audit['reviewed_keys']:
        row = data[key]
        n = indices.index(key)
        references = [r for r in row['semantic_evidence'] if r['url'].startswith(src['en']+'#L')]
        require(len(references) == 1 and references[0]['excerpt'] == forms['en'][n], key)
        expected = 'SOURCE_VERIFIED' if key in audit['source_verified_keys'] else 'UNRESOLVED'
        require(row['source_review_status'] == expected, key)
    labels = {13:'qissit', 26:'nuannaarneq', 27:'paarnarsuaq-qaqortoq',
              40:'peqqissimineq', 46:'pisisseq'}
    require(audit['source_verified_keys'] == ['month:'+str(k) for k in labels], '5')
    for k, word in labels.items():
        require(data['month:'+str(k)]['source_review_candidate'] == word, word)
    ods = d['last_review']['source_crosscheck_20261212']['dictionary']
    files = {v:k for k,v in ods['files'].items()}
    checks = {'P.ods': [('Sheet2', i, labels[k]) for i,k in [(293,40),(919,46),(1566,27)]],
              'N.ods': [('Sheet1',1371,labels[26])],
              'T.ods': [('Sheet1',166,'tallimararterut'),('Sheet2',313,'tallimararterut')]}
    for name, targets in checks.items():
        read_file(directory, name, files[name])
        with zipfile.ZipFile(directory / name) as z:
            root = ET.fromstring(z.read('content.xml'))
        tables = {t.attrib['{urn:oasis:names:tc:opendocument:xmlns:table:1.0}name']:t
                  for t in root.findall('.//{*}table')}
        for sheet, i, word in targets:
            cells = tables[sheet].findall('.//{*}table-row')[i-1].findall('{*}table-cell')
            require(''.join(cells[0].itertext()).strip() == word, name+str(i))
            if word == 'peqqissimineq':
                require(''.join(cells[2].itertext()).strip() == 'regret', word)
                require(data['month:40']['chicago_2018_matches'] ==
                        [dict(blob=files[name], sheet=sheet, row=i)], word)
    report.update(HEADINGS=64, REVIEW=11, ADDITIONS=5, ODS_ROWS=6)
    return report


if __name__ == '__main__':
    print(json.dumps(check(Path(sys.argv[1])), sort_keys=True))
