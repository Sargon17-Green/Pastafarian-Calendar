# B03 signed-calendar feasibility audit — 2026-11-29

Project PC-BRANCH-WAT-SPANISH. Frozen input HEAD 6529f8a55e3ff12da239f40a448bdaa7fca780b5, oracle blob 70267bb5730678f81d6138a2224d6b8d9a193eb8, existing host QA blob 3954bb2c53d3305ab289485dfddba0c8e63aa53f. No production edits.

## Evidence and normative scope
The branch's authoritative traceability audit identifies Scroll lines 773–824 and footnote 13: years are contiguous (open,close], include zero and negative ordinals, and length is 252..5778 days. The pinned source-repository commit was not accessible under this implementation repository (404); this audit uses the existing normative traceability record, not a fresh Scroll-source verification. WAT previous_year_wide enumerates >=6 gaps, length 252..5778, and decrements the year; find_target_year_wide starts from year5000_wide and steps one year at a time. The existing QA anchor is c=-15055671 and its target radius is 10000.

## Independent mathematical envelope
For y<=4999 let n=5000-y and d=c-target. Since c lies in (open5000,close5000], c-open5000 lies in [1,5778]. The close of y equals open5000 minus the sum of n-1 intervening year lengths, so d>=1+(n-1)*252. The excluded opening boundary adds n year lengths, so d<=(n+1)*5778-1. These are conservative necessary bounds, NOT exact offsets or sufficient membership tests. For negative offsets t the external day number is -2t. The source-specific anchor and bounds are checked with BigInt; no WAT results are used as expected values.

```json
{
  "scope": "ANALYTIC_ENVELOPE_ONLY",
  "source": "6529f8a55e3ff12da239f40a448bdaa7fca780b5",
  "cases": [
    {
      "year": "0",
      "steps": "5000",
      "minDistance": "1259749",
      "maxDistance": "28895777",
      "earliestOffset": "-43951448",
      "latestOffset": "-16315420",
      "earliestDayId": "87902896",
      "latestDayId": "32630840",
      "minHeapEnd": "67200000",
      "minPages": "1026"
    },
    {
      "year": "-1",
      "steps": "5001",
      "minDistance": "1260001",
      "maxDistance": "28901555",
      "earliestOffset": "-43957226",
      "latestOffset": "-16315672",
      "earliestDayId": "87914452",
      "latestDayId": "32631344",
      "minHeapEnd": "67203840",
      "minPages": "1026"
    }
  ],
  "checkedYears": 5020,
  "fullCalendarExecutions": 0,
  "native": false,
  "differential": false
}
```

## Static memory lower bound
Oracle memory starts at 1024 pages (64 MiB), W_HEAP starts at 48,000,000. Each previous_year_wide unconditionally allocates a 3840-byte candidate table; gate_table_store allocates copied wide values and year_new allocates a record. w_alloc is monotonic for these persistent allocations. The sauce and backward-gap functions restore their own temporary marks, not the outer candidate table. Ignoring all other allocations yields heap end >= 48,000,000+3840*n; even this exceeds the initial 64 MiB at n=5000. Memory must grow, but this does not establish failure or an upper RSS bound. JS --max-old-space-size does not bound WebAssembly linear memory or total RSS.

## Bounded next Native diagnostic (not executed)
Use an exact-source fresh instance; call exported wide_year5000 then wide_previous_year in batches of 1, 10, 100 (separate process per batch, 60s watchdog, external total RSS/address-space enforcement, record elapsed time, peak RSS and memory.buffer.byteLength at each step). Input c unchanged. Inspect private QA year record fields (number/open/close); verify independently y=5000-i, close[i]=open[i-1], 252<=close-open<=5778, endpoints strict/inclusive. No fabricated fixed year records. If a batch exceeds a budget, emit explicit resource failure and preserve partial evidence; do not report a date. Measure actual per-step allocations, identify a bounded full-traversal budget before raising target radius in a separate QA-only adapter. Exact offsets for 0/-1 must be derived with an independent normative gate/selector oracle, not copied from WAT output; compare the year-boundary neighbors (open, open+1, close, close+1) and then all five date fields. A traversal trace alone is a partial diagnostic, not an independent five-field oracle. Synthetic codec evidence remains separate.

Static arithmetic selftest executed 5020 year envelopes in JS; no new Native, no full calendar executions, no CI rerun, no new Stage02 acceptance. Existing B03 isolated PASS preserved. Historical Patch01/digest not inferred. No production, src/main, merge, Stage03, public ABI, SAVE(M) change.