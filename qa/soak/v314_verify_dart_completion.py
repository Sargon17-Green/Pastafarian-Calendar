#!/usr/bin/env python3
"""Read-only validation of previously completed Dart receipts, not a new converter run."""
import collections
import hashlib
import io
import json
import subprocess
import zipfile
from pathlib import Path

DIR = Path("qa/soak/archive/v314-dart-completion")
CURRENT = "136dff4f442f245245709af51352253892e20c2c"
CANON = "077fbb60732a4ec3fb8c03f7421020519d35124e"
MODERN = "31587670324fe158aa8e0f6dff180cd20184815c"
STREAM = "efc3d328a4e3223278eab72f5c94135e9d4e32f2"
ARTIFACTS = {
    "canonical.zip": (15333095707, 46317417436, "ed1943a9da77995af00f76eb305a16c0b62a6557e59c99a62f1222bf674b9434", CANON),
    "modern.zip": (15424709402, 46517883517, "2ad2c92ae3ca5413380e93eb41b5026dc528b3810773f9412b779dc8ff5e2e86", MODERN),
    "distribution.zip": (15431899622, 46532224101, "f540094033ca4799895b2adfb521834d8815d1354f75bc8022fbffea31b0f578", CURRENT),
    "streaming-q.zip": (15279389772, 46187149054, "5b0e984355c3e8c4e331f7ae051a1c0a5ee182784dffd228766eaf2ad72a710d", STREAM),
    "inverse-previous.zip": (15280835519, 46187149054, "72028ed92cd7d890b2c9b01bcaa989454bae59c263899f458cb036b02b371737", STREAM),
    "gregorian-fixed-c.zip": (15426218947, 46517883517, "66e49f2ee4916187695a008750c5ed4c5e5d30e8683988fc0ab2e67b92191e70", MODERN),
}
sha = lambda data: hashlib.sha256(data).hexdigest()
def git(*args):
    return subprocess.check_output(["git", *args])
def j(z, name):
    return json.loads(z.read(name))
def open_verified(path, digest):
    raw = path.read_bytes()
    assert sha(raw) == digest, path
    z = zipfile.ZipFile(io.BytesIO(raw))
    assert z.testzip() is None, path
    assert len(z.namelist()) == len(set(z.namelist())), path
    return z

archives = {}
for name, (aid, run, digest, ref) in ARTIFACTS.items():
    z = open_verified(DIR / name, digest)
    archives[name] = {"artifact": aid, "run": run, "sha256": digest,
                      "source_sha": ref, "bytes": (DIR/name).stat().st_size,
                      "members": sorted(z.namelist())}
    z.close()

# Verify the complete production lib tree and public CLI across all receipts.
for old in (CANON, MODERN, STREAM):
    assert git("rev-parse", old + ":lib") == git("rev-parse", CURRENT + ":lib")
    for path in ("bin/pastafari_calendar_cli.dart", "pubspec.yaml"):
        assert git("rev-parse", old + ":" + path) == git("rev-parse", CURRENT + ":" + path)
# The historically tested QA drivers must still be identical for the relevant gates.
for old, paths in (
    (CANON, ("bin/production_weave_canonical_tests.dart", "qa/weave_reverse_oracle.cjs", "qa/weave_rank_factor_oracle.cjs")),
    (MODERN, ("bin/production_weave_modern_tests.dart", "bin/production_inverse_fixed_c_tests.dart", "bin/production_gregorian_tests.dart", "qa/weave_reverse_oracle.cjs", "qa/weave_rank_factor_oracle.cjs")),
    (STREAM, ("bin/production_streaming_q_tests.dart", "bin/production_inverse_previous_tests.dart")),
):
    for path in paths:
        assert git("rev-parse", old + ":" + path) == git("rev-parse", CURRENT + ":" + path), path

def check_geometry(name, ref, months, days, marker):
    with zipfile.ZipFile(DIR / name) as z:
        assert z.read("source-sha.txt").decode().strip() == ref
        p = j(z, "production.json")
        i = j(z, "rank-input.json")
        r = j(z, "rank-output.json")
        c = j(z, "full-count-output.json")
        assert len(p["lengths"]) == months and sum(p["lengths"]) == days
        assert p["lengths"] == i["lengths"] == j(z,"full-count-input.json")["lengths"]
        assert p["word"] == i["word"]
        assert p["count"] == r["count"] == c["count"]
        assert p["rank"] == r["rank"] and 1 <= int(p["rank"]) <= int(p["count"])
        assert len(p["word"]) == days
        assert collections.Counter(p["word"]) == dict(enumerate(p["lengths"], 1))
        first = [p["word"].index(k) for k in range(1, months+1)]
        last = [days - 1 - p["word"][::-1].index(k) for k in range(1, months+1)]
        assert all(a < b for a,b in zip(first,first[1:]))
        assert all(a < b for a,b in zip(last,last[1:]))
        assert marker in z.read("results.log").decode()
        selftest = j(z, "rank-oracle-self-test-output.json")
        assert selftest["self_test"] == "PASS" and selftest["ranks"] == 1594
        if name == "modern.zip":
            assert j(z,"normative-lengths.json")["lengths"] == p["lengths"]
            nr = j(z,"normative-rank.json")
            assert nr["rank"] == p["rank"] and nr["count"] == p["count"]
        result = {"months": months, "days": days,
                  "count_digits": len(p["count"]), "rank_digits": len(p["rank"]),
                  "count_sha256": sha(p["count"].encode()), "rank_sha256": sha(p["rank"].encode()),
                  "word_sha256": sha(("\n".join(map(str,p["word"]))+"\n").encode()),
                  "results_log": z.read("results.log").decode().strip()}
        return p, result

# Python normally limits decimal integer conversion to 4300 digits; these
# pinned inputs contain up to 6904 digits, hence an explicit finite limit.
import sys
sys.set_int_max_str_digits(10000)
canonical, cr = check_geometry("canonical.zip", CANON, 45, 4244, "CANONICAL_WEAVE_DIFFERENTIAL_PASS")
modern, mr = check_geometry("modern.zip", MODERN, 42, 4392, "MODERN_WEAVE_DIFFERENTIAL_PASS")
with open_verified(Path("qa/soak/archive/v306-completed-evidence/v304-original-rank.zip"),
                   "7f50930c0952228a311678f7c1d254f32859653eb3ddbd1416a1adf669ab04f7") as z:
    p = j(z, "inputs.json")
    assert p["lengths"] == canonical["lengths"]
    assert p["root"] == canonical["count"] and p["rank"] == canonical["rank"]
    assert p["word"] == canonical["word"]
    word = ("\n".join(map(str, canonical["word"]))+"\n").encode()
    assert z.read("actual-word.txt") == z.read("expected-word.txt") == word
    assert sha(word) == "3065c15930db1827ddaa95e5f986994de8a11015ab29f34ebef263f64414340a"
    assert j(z,"result.json")["real_word_pass"] is True

with zipfile.ZipFile(DIR/"distribution.zip") as z:
    inner = z.read("pastafari-calendar-dart-hebrew-win-x64.zip")
    inner_digest = sha(inner)
    assert inner_digest == z.read("pastafari-calendar-dart-hebrew-win-x64.sha256").decode().strip().lower()
    assert inner_digest == "42ef0cbc1ccbd6dc7dbf1128b088ad17f5e57ef70a25a3aa2e80fd2c0c407ee0"
    forward = j(z,"distribution/forward.json")
    inverse = j(z,"distribution/inverse.json")
    components = forward["pastafarian_date"]["canonical_components"]
    assert components == ["5000",15,420,26,89]
    assert inverse["pastafarian_date"]["canonical_components"] == components
    assert forward["requested_serial_day"] == inverse["serial_day"] == "739948"
    assert forward["requested_date"] == inverse["gregorian_date"] == {"year":"2026","month":11,"day":28}
    with zipfile.ZipFile(io.BytesIO(inner)) as iz:
        assert iz.testzip() is None
        members = iz.namelist()
        assert "pastafari-calendar.exe" in members and iz.read("pastafari-calendar.exe")[:2] == b"MZ"
        assert "RUN.cmd" in members and "test_support/normative_reference.dart" in members
        source_members = [n for n in members if n.endswith(".dart") or n=="pubspec.yaml"]
        for path in source_members:
            # Packaging may normalize CRLF without changing text.
            assert iz.read(path).replace(b"\r\n",b"\n") == git("show",CURRENT+":"+path).replace(b"\r\n",b"\n"),path
        readme = iz.read("README.md").decode()
        example = next(line for line in readme.splitlines() if "inverse --calculation-date=2026-11-28" in line)
        assert "--cutlet-index=10 --day-in-cutlet=503 --month-index=20 --day-in-month=56" in example

result = {
    "schema": "SOAK_V314_DART_COMPLETION_AND_CROSS_COMPONENT_RECEIPT/1",
    "dart_branch_work_status": "COMPLETED_WITHIN_ACCEPTED_BOUNDED_CONTRACT",
    "dart_head": CURRENT, "production_lib_tree": git("rev-parse",CURRENT+":lib").decode().strip(),
    "production_sources_identical_across_receipts": True,
    "archives": archives,
    "canonical_geometry": cr, "modern_geometry": mr,
    "v304_cross_component": {"same_45_lengths": True,"same_exact_count": True,"same_exact_rank": True,"all_4244_positions_equal": True},
    "distribution": {"inner_sha256": inner_digest,"members":len(members),"source_members_compared":len(source_members),
                     "fixed_c": "2026-11-28","forward_components":components,"inverse_serial_day":"739948"},
    "documentation_defect": {"file":"README.md","example_components":["5000",10,503,20,56],
                             "actual_components":components,"production_code_changed":False},
    "lineage_note":"Dart forward color insertion and reverse-word QA DP are useful component comparisons, but active-only binomial products and suffix factorization share mathematical structure with other engines. No independent-engine credit.",
    "STOP_NEW_NATIVE_SOAK_DISPATCH":True, "native_date_calls":0, "annual_credit":0, "independent_engine_credit":0,"admitted_engines":0,
}
(DIR/"manifest.json").write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
print("V314_DART_RECEIPTS_PASS canonical=4244 modern=4392 cross_component=4244 archives=6 new_F=0")
