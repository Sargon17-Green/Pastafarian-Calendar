#!/usr/bin/env python3
"""Generate a QA-only overlay; does not run Lua or modify the repository."""
import argparse, hashlib, pathlib, sys
LOCK='1c6241b9145bd434556f705801466fe7d778f963'
SHAPE='''local function assertSixKeys(actual, label)
    assert(type(actual) == "table", label .. ": expected table")
    local count = 0
    for key in next, actual do
        assert(type(key) == "number" and math.type(key) == "integer"
            and key >= 1 and key <= 6, label .. ": unexpected key")
        count = count + 1
    end
    assert(count == 6, label .. ": expected exactly six raw keys")
    for i = 1,6 do
        assert(rawget(actual, i) ~= nil, label .. ": missing raw key " .. i)
    end
end
'''
REPLACEMENTS=[
('''local function assertBigVector(actual, expected, label)
    assert(type(actual) == "table" and actual[7] == nil,
        label .. ": output must contain exactly six bowls")''', SHAPE+'\nlocal function assertBigVector(actual, expected, label)\n    assertSixKeys(actual, label)'),
('''    assert(type(actual) == "table" and #actual == 6 and actual[7] == nil,
        label .. ": order must contain six IDs")''','''    assertSixKeys(actual, label)'''),
('''    {[1]=1,[2]=2,[3]=3,[4]=4,[5]=5,[6]=6,extra=7}
}''','''    {[1]=1,[2]=2,[3]=3,[4]=4,[5]=5,[6]=6,extra=7},
    {1,2,3,4,5,1.5},
    {1,2,3,4,5,"not-a-decimal"},
    {[1]=1,[2]=2,[3]=3,[4]=4,[5]=5,[6]=6,[8]=7},
    {[1]=1,[2]=2,[3]=3,[4]=4,[6]=6}
}'''),
('''    for id = 1,6 do
        assert(BigInt.compare(oracle[id], fixture[2][id]) == 0,''','''    assertSixKeys(oracle, "normative fixture " .. index)
    for id = 1,6 do
        assert(BigInt.compare(oracle[id], fixture[2][id]) == 0,''')]
def git_blob(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def transform(source):
    for before, after in REPLACEMENTS:
        if source.count(before)!=1:
            raise ValueError('nonunique or missing QA anchor')
        source=source.replace(before,after,1)
    return source

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=pathlib.Path,help='exact test/post_stir_12_tests.lua from work HEAD cc31044a')
    p.add_argument('output',type=pathlib.Path,help='new QA overlay file outside repository; must not exist')
    args=p.parse_args()
    raw=args.source.read_bytes()
    if git_blob(raw)!=LOCK:
        raise SystemExit('ERROR: source Git blob mismatch; overlay not generated')
    candidate=transform(raw.decode('utf-8')).encode('utf-8')
    if args.source.resolve()==args.output.resolve():
        raise SystemExit('ERROR: in-place modification prohibited')
    with args.output.open('xb') as f:
        f.write(candidate)
    print('INPUT_GIT_BLOB='+LOCK)
    print('OVERLAY_SHA256='+hashlib.sha256(candidate).hexdigest())
    print('OVERLAY_PREPARED_ONLY=1; LUA_NOT_RUN=1')
if __name__=='__main__': main()
