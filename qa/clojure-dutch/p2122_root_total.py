#!/usr/bin/env python3
"""Expose the independently checked P2122 root total for the normative oracle."""
import argparse
import hashlib
import json
from pathlib import Path

from p2122_admission_check import PROFILE, insertion

EXPECTED_ROOT_SHA = "c0c08ac89c8faaaf589d1b3e076fe1e96405f2ad7172a15efa9d028fb43fb6f8"
EXPECTED_PROFILE_SHA = "6d64022344c04935e6423aa6f96b285098d35b9b5ecb4b8c57a4c7149773a134"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--evidence", required=True)
    args = parser.parse_args()
    total = insertion(PROFILE)
    total_text = str(total)
    root_sha = hashlib.sha256(total_text.encode("ascii")).hexdigest()
    profile_sha = hashlib.sha256(",".join(map(str, PROFILE)).encode("ascii")).hexdigest()
    assert root_sha == EXPECTED_ROOT_SHA
    assert profile_sha == EXPECTED_PROFILE_SHA
    assert len(total_text) == 6765 and total.bit_length() == 22470
    Path(args.output).write_text(total_text + "\n", encoding="ascii")
    result = {
        "project_id": "PC-BRANCH-CLOJURE-DUTCH",
        "root_sha256": root_sha,
        "profile_sha256": profile_sha,
        "decimal_digits": len(total_text),
        "bit_length": total.bit_length(),
        "source": "p2122_admission_check.insertion(PROFILE)",
        "verdict": "PASS_INDEPENDENT_ROOT_TOTAL"
    }
    Path(args.evidence).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))

if __name__ == "__main__":
    main()

