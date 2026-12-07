#!/usr/bin/env python3
"""QA-only exact model of the INT02 one-pass suffix-cache snapshot identity."""
import hashlib, itertools, json, random, time, sys

ORACLE = "c753a38d7b6df8d65d41ef6ba02d8cd61c43d9221903d27c0d742c45dcf81cc2"

def transform(v, n):
    old = len(v) - 1
    newlim = old - n + 1
    if n < 2 or newlim < 0: raise ValueError((n, old))
    out = [0] * (newlim + 1)
    c = 1
    acc = 0
    for s in range(newlim + 1):
        if s:
            c, rem = divmod(c * (n + s - 2), s)
            if rem: raise AssertionError("non-integral binomial recurrence")
        acc += c * v[n + s - 1]
        out[s] = acc
    return out, len(out)

def rebuild(lengths, opened):
    active = lengths[opened - 1] - 1 if opened else 0
    old = active + sum(n - 1 for n in lengths[opened:])
    v = [1] * (old + 1)
    trace = []
    for k in range(len(lengths) - 1, opened - 1, -1):
        v, cells = transform(v, lengths[k])
        trace.append((k + 1, cells))
    return v, trace

def snapshot_all(lengths):
    v = [1] * (sum(n - 1 for n in lengths) + 1)
    rows, trace = {}, []
    for k in range(len(lengths) - 1, -1, -1):
        n = lengths[k]
        rows[k + 1] = v[:n]
        v, cells = transform(v, n)
        trace.append((k + 1, cells))
    assert len(v) == 1
    return v[0], rows, trace

def brute(lengths):
    m, total = len(lengths), sum(lengths)
    rem, first, last = list(lengths), [None]*len(lengths), [None]*len(lengths)
    out = 0
    def visit(pos):
        nonlocal out
        if pos == total:
            if all(first[i-1] < first[i] and last[i-1] < last[i] for i in range(1,m)):
                out += 1
            return
        for i in range(m):
            if not rem[i]: continue
            is_first = rem[i] == lengths[i]
            prev = last[i]
            rem[i] -= 1
            if is_first: first[i] = pos
            last[i] = pos
            visit(pos+1)
            rem[i] += 1
            if is_first: first[i] = None
            last[i] = prev
    visit(0)
    return out

def run():
    t0 = time.perf_counter()
    exhaustive = 0
    for m in range(1,5):
        for tup in itertools.product(range(2,6), repeat=m):
            ls = list(tup)
            _, rows, _ = snapshot_all(ls)
            for j in range(1,m+1):
                expected, _ = rebuild(ls,j)
                assert rows[j] == expected, ("exhaustive",ls,j)
            exhaustive += 1
    rng = random.Random(20261207)
    for _ in range(200):
        m = rng.randint(2,8)
        ls = [rng.randint(2,20) for _ in range(m)]
        _, rows, _ = snapshot_all(ls)
        for j in range(1,m+1):
            expected, _ = rebuild(ls,j)
            assert rows[j] == expected, ("random",ls,j)
    brute_cases = [[2],[2,2],[2,3],[2,2,2],[2,3,2],[3,2,3],[2,2,2,2],[3,3,2]]
    for ls in brute_cases:
        count, _, _ = snapshot_all(ls)
        assert count == brute(ls), ("brute",ls,count,brute(ls))
    stress = [123]*44 + [122]*3
    count, rows, trace = snapshot_all(stress)
    digest = hashlib.sha256(str(count).encode("ascii")).hexdigest()
    assert digest == ORACLE, ("stress oracle",digest)
    baseline_cells = baseline_rows = 0
    for opened in range(len(stress)):
        expected, tr = rebuild(stress, opened)
        baseline_cells += sum(c for _,c in tr)
        baseline_rows += len(tr)
        if opened == 0: assert expected == [count]
        else: assert rows[opened] == expected, ("stress",opened)
    optimized_cells = sum(c for _,c in trace)
    cache_values = [x for row in rows.values() for x in row]
    chunks = sum((len(str(x))+8)//9 for x in cache_values if x)
    max_row_chunks = max(sum((len(str(x))+8)//9 for x in row if x) for row in rows.values())
    max_digits = max(len(str(x)) for x in cache_values)
    safe_digits = len(str(47**5778))
    safe_chunks = (safe_digits+8)//9
    safe_cells = 47*123
    capacity = safe_cells*safe_chunks
    baseline_calls = 8*baseline_cells - 6*baseline_rows
    optimized_calls = 8*optimized_cells - 6*len(trace) + 2*sum(len(r) for r in rows.values())
    result = {
      "status":"PASS",
      "exhaustive_snapshot_vectors":exhaustive,
      "random_snapshot_vectors":200,
      "brute_force_count_cases":len(brute_cases),
      "stress_snapshot_rows_equal":47,
      "stress_count_digits":len(str(count)),
      "stress_count_sha256":digest,
      "baseline_rebuild_cell_updates":baseline_cells,
      "one_pass_snapshot_cell_updates":optimized_cells,
      "cell_update_reduction_factor":round(baseline_cells/optimized_cells,4),
      "cell_update_reduction_percent":round(100*(1-optimized_cells/baseline_cells),3),
      "baseline_transform_rows":baseline_rows,
      "one_pass_transform_rows":len(trace),
      "snapshot_bigint_values":len(cache_values),
      "snapshot_total_base1e9_chunks":chunks,
      "snapshot_actual_packed_bytes":chunks*4,
      "largest_month_row_chunks":max_row_chunks,
      "largest_snapshot_value_digits":max_digits,
      "safe_upper_count_digits":safe_digits,
      "safe_chunks_per_value":safe_chunks,
      "safe_snapshot_cells":safe_cells,
      "safe_packed_chunk_capacity":capacity,
      "safe_packed_bytes_capacity":capacity*4,
      "metadata_bytes_8byte_offset_8byte_count":safe_cells*16,
      "baseline_estimated_service_calls":baseline_calls,
      "optimized_estimated_service_calls_including_export_import":optimized_calls,
      "estimated_service_call_reduction_factor":round(baseline_calls/optimized_calls,4),
      "native_executed":False,
      "production_source_changed":False,
      "elapsed_seconds":round(time.perf_counter()-t0,3)
    }
    print(json.dumps(result,indent=2,sort_keys=True))
    return result

if __name__ == "__main__":
    if hasattr(sys,"set_int_max_str_digits"): sys.set_int_max_str_digits(20000)
    run()
