# Stage 18 — DISCOVERY09 delta

State: IMPLEMENTED_CI_PENDING.

## Pre-run hypothesis

The new legacy layer interprets a canonical zero-based rank as a reverse ordinal from the end of the lexicographic permutation list:

reverseRank0 = 719 - rank0.

This should preserve a valid six-ID permutation while producing a different order from the normative lexicographic rank.

## Implemented layer

Discovery09Adapter and Discovery09Dispatcher consume the valid PATCH08 rank and apply the reverse-rank interpretation. PATCH08 and the historical unranker are unchanged.

## Evidence

Native and independent-oracle observations are pending the exact-head CI run. Do not pre-fill the discovered result or call the expected-red accepted before its evidence is audited.

## What they thought

PENDING_NATIVE_EVIDENCE.

## What was discovered

PENDING_NATIVE_EVIDENCE.

## What they bypassed

PENDING_NATIVE_EVIDENCE.

## Why this is normatively equivalent

Not applicable to this DISCOVERY stage: the reverse-rank path is intentionally non-equivalent and is expected to be corrected only by the subsequent PATCH09 stage.
