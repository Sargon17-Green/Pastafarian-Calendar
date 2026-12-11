# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
# ቍጽረ ሥርዓታት በምክንያተ ዘተፈጸሙ ግብራት።
import hashlib
import json
import sys
from functools import lru_cache
from pathlib import Path


BASE_SHA256 = "40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94"
PROJECT = "PC-BRANCH-SM83-ASSEMBLY-GEEZ"


def check(ok, where):
    if not ok:
        raise ValueError(where)


def extensions(s, lengths):
    # ለሰንሰለት ዘS አልቦ ሕገ first። ድኅራዊ ግብሩ ይቀድም last_0።
    sizes = (s, *lengths)

    @lru_cache(None)
    def count(done):
        if done == sizes:
            return 1
        total = 0
        for i, (used, size) in enumerate(zip(done, sizes)):
            if used == size:
                continue
            if i > 1 and used == 0 and done[i - 1] == 0:
                continue
            if i and used + 1 == size and done[i - 1] != sizes[i - 1]:
                continue
            total += count(done[:i] + (used + 1,) + done[i + 1:])
        return total

    result = count((0,) * len(sizes))
    count.cache_clear()
    return result


def cases(data, group):
    out = {}
    for case in data[group]:
        s, lengths = case["S"], case["L"]
        check(type(s) is int and type(lengths) is list and
              all(type(x) is int for x in lengths), group)
        key = case["tag"] if group == "full" else (s, tuple(lengths))
        check(key not in out, (group, key))
        out[key] = case
    return out


def audit(report, base):
    totals = {}
    for group in ("small", "medium"):
        current, prior = cases(report, group), cases(base, group)
        check(current.keys() == prior.keys(), group)
        totals[group] = len(prior)
        for key, ref in prior.items():
            exact = extensions(*key)
            check(str(current[key]["N"]) == ref["N"] == str(exact), key)
            if group == "small":
                check(exact == ref["exhaustive"]["accepted"], key)

    current, prior = cases(report, "full"), cases(base, "full")
    check(current.keys() == prior.keys(), "full")
    totals["full"] = len(prior)
    rows = support = 0
    for tag, ref in prior.items():
        case = current[tag]
        for field in ("S", "L", "Nbits", "countSHA256"):
            check(case[field] == ref[field], (tag, field))
        n = ref["S"]
        check(len(case["rows"]) == len(ref["rows"]) == len(ref["L"]), tag)
        for j, length in enumerate(ref["L"]):
            # ቀዳሚ j ምልክታት ይቀድሙ first_j። ኵሉ k እምj እስከn ይክል።
            row, old = case["rows"][j], ref["rows"][j]
            for field, value in (("j", j), ("degree", n), ("support", n - j + 1)):
                check(type(row[field]) is int and row[field] == value, (tag, j, field))
            check(n == old["oldEvents"] and old["positive"] == row["support"], (tag, j))
            check(row["firstPositionMassSHA256"] == old["firstPositionMassSHA256"],
                  (tag, j, "firstPositionMassSHA256"))
            support += row["support"]
            rows += 1
            n += length
    return dict(schema="sm83-v32-boundary-polynomial-audit-v1", projectID=PROJECT,
                result="PASS", referenceSHA256=BASE_SHA256, cases=totals,
                orderIdealCounts=totals["small"] + totals["medium"],
                rows=rows, nonzeroCoefficients=support, rowHashesMatched=rows)


def main():
    source, reference, output = map(Path, sys.argv[1:])
    raw = reference.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == BASE_SHA256, "E_REFERENCE_SHA256")
    result = audit(json.loads(source.read_bytes()), json.loads(raw))
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
