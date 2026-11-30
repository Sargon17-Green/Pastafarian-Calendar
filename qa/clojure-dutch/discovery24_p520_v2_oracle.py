#!/usr/bin/env python3
"""Canonical p520 v2 independent gap-convolution gate; not Stage2 acceptance."""
import json, os, sys
from pathlib import Path
from hashlib import sha256
import discovery24_alternative_date_p81_oracle as oracle

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(25000)
root = Path("qa/clojure-dutch")
data = json.loads((root / "discovery24_canonical_dp_input.json").read_text())
assert data["project_id"] == "PC-BRANCH-CLOJURE-DUTCH"
assert data["source_sha"] == os.environ["GITHUB_SHA"]
assert all(data["production_" + x + "_matches_normative"] for x in ("year", "profile", "rank"))
profile = tuple(data["profile"])
rank_text = str(data["weaving_rank"])
assert sha256(",".join(map(str, profile)).encode()).hexdigest() == "98310189ef3a442f6bfb35a632a736efbf5e5d4ba3ff78572740428238b5f9ff"
assert sha256(rank_text.encode()).hexdigest() == "a5ee76ac92a58289a3c518c7939ff0e50846db4260718778552b34e7f942fcd4"
cap = 5218257
success = oracle.rank_trace_convolution_budget(profile, int(rank_text), 520, cap)
under = oracle.rank_trace_convolution_budget(profile, int(rank_text), 520, cap - 1)
assert success["status"] == "PREFIX_CERTIFIED"
assert success["production_shared_cost"] == cap
assert success["prefix_sha256"] == "65c683810ee69f740e38334bbc67969d4ac429bc7d7943646a2a02aa14d8ae0b"
assert (success["month_id"], success["day_in_month"]) == (10, 18)
assert under["status"] == "PRODUCTION_BUDGET_REFUSAL" and under["required_next"] == cap
payload = {"project_id": data["project_id"], "source_sha": data["source_sha"],
           "profile": list(profile), "rank_sha256": sha256(rank_text.encode()).hexdigest(),
           "oracle_method": "independent-gap-convolution", "success": success,
           "minus_one": under, "stage2_accepted": False}
(root / "discovery24_p520_v2_oracle.edn").write_text(oracle._edn(payload) + "\n")
print("P520_V2_ORACLE", success["prefix_sha256"], cap)
