"""Export verified SQLite events to Gregorian birth-year JSON files without recomputing."""
import datetime as dt
import hashlib
import itertools
import json
import pathlib
import sqlite3
import sys

OFFSET = 1721425
FIELDS = ["date", "flags", "cutlet", "cutlet_day", "month", "month_day"]
QUERY = """SELECT e.birth,e.day,e.flags,a.cutlet,a.cutlet_day,a.month,a.month_day
FROM events e JOIN actions a ON a.day=e.day ORDER BY e.birth,e.day"""

def iso(n):
    return dt.date.fromordinal(n-OFFSET).isoformat()

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_json(path, obj):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')

def export(dbpath, out):
    dbpath = dbpath.resolve()
    out.mkdir(exist_ok=True, parents=True)
    with sqlite3.connect(dbpath.as_uri()+'?mode=ro&immutable=1', uri=True) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
        meta = dict(db.execute('SELECT key,value FROM meta'))
        counts = db.execute('SELECT count(*),count(distinct birth) FROM events').fetchone()
        actions = db.execute('SELECT count(*) FROM actions').fetchone()[0]
        files = []
        birth_count = event_count = 0
        rows = ((iso(b), [iso(d), flags, cutlet, cd, month, md])
                for b,d,flags,cutlet,cd,month,md in db.execute(QUERY))
        for year, year_rows in itertools.groupby(rows, key=lambda x:x[0][:4]):
            by_date = {}
            for birthday, event in year_rows:
                by_date.setdefault(birthday, []).append(event)
            n = sum(map(len, by_date.values()))
            path = out/(year+'.json')
            write_json(path, {"year":int(year), "fields":FIELDS, "birthdays":by_date})
            files.append({"year":int(year),"file":path.name,"birth_dates":len(by_date),
                          "events":n,"bytes":path.stat().st_size,"sha256":sha(path)})
            birth_count += len(by_date)
            event_count += n
        assert (event_count,birth_count)==counts
        def readback():
            for file in files:
                obj=json.loads((out/file['file']).read_text(encoding='utf-8'))
                assert obj['fields']==FIELDS and obj['year']==file['year']
                for birth, events in obj['birthdays'].items():
                    for row in events:
                        yield (birth,row)
        expected = ((iso(b), [iso(d),flags,cutlet,cd,month,md])
                    for b,d,flags,cutlet,cd,month,md in db.execute(QUERY))
        checked=0
        sentinel=object()
        for a,b in itertools.zip_longest(readback(),expected,fillvalue=sentinel):
            if a!=b:
                raise RuntimeError(f'Readback mismatch at record {checked}')
            checked+=1
        assert checked==event_count
        manifest={"schema":1,"source_sha256":sha(dbpath),"source_meta":meta,
                  "date_system":"proleptic Gregorian ISO 8601",
                  "source_action_days":actions, "birth_dates":birth_count,
                  "events":event_count,"fields":FIELDS,"years":files}
        write_json(out/'manifest.json',manifest)
        print(f'PASS: {checked} records, {birth_count} birth dates, {len(files)} year files, {sum(f["bytes"] for f in files)} bytes')

if __name__=='__main__':
    export(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]))
