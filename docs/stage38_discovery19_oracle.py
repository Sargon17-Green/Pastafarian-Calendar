#!/usr/bin/env python3
"""Independent verifier and mathematical bound audit for Stage38 DISCOVERY19."""
import sys
import re
FOUNDATION = -15055671
GATE_INDEXES = {-768, 0, 768}
DELTAS = {-1, 0, 1}
MAX_TEST_STEPS = 128
EXPECTED_PRODUCTION_CAP = 1024

def trunc_div(a, b):
    return a // b if a >= 0 else -((-a) // b)

def block(source, marker):
    start = source.index(marker)
    end = source.index("\nend;", start)
    return source[start:end]

def audit_source(selection_path, limit_path):
    selection = open(selection_path, "r", encoding="utf-8").read()
    limits = open(limit_path, "r", encoding="utf-8").read()
    assert re.search(r"\bMAX_GATE_INDEX\s*=\s*4096\s*;", selection)
    assert "MAX_YEAR_STEPS = 1024" in selection
    locator = block(selection, "function TSelecaoAnosPatch16.LocateYear")
    assert "Year5000(C)" in locator
    assert "NextYear(C" in locator and "PreviousYear(C" in locator
    assert "365" not in locator, "365-day estimate must not control production selection"
    implementation = limits.split("\nimplementation\n", 1)[1]
    gate_filter = block(implementation, "function DistanciaPortoesValida")
    candidate_filter = block(implementation, "function CandidatoAnoLegacy")
    assert "BigFromInt64(6)" in gate_filter
    assert "DistanciaPortoesValida(C)" in candidate_filter

def verify_tsv(path):
    cases = []
    summary = None
    bound = None
    with open(path, "r", encoding="utf-8", newline="") as f:
        for raw in f:
            row = raw.rstrip("\n").split("\t")
            if row[0] == "BOUND":
                assert len(row) == 9, row
                bound = tuple(map(int, row[1:]))
            elif row[0] == "CASE" and row[1] == "case_no":
                continue
            elif row[0] == "CASE":
                assert len(row) == 16, row
                (_, case_no, gate_index, delta, gate_day, target_day, year_no,
                 open_index, close_index, open_day, close_day, steps,
                 next_steps, previous_steps, guess, guess_error) = row
                vals = list(map(int, (case_no, gate_index, delta, gate_day,
                    target_day, year_no, open_index, close_index, open_day,
                    close_day, steps, next_steps, previous_steps, guess,
                    guess_error)))
                (case_no, gate_index, delta, gate_day, target_day, year_no,
                 open_index, close_index, open_day, close_day, steps,
                 next_steps, previous_steps, guess, guess_error) = vals
                assert gate_index in GATE_INDEXES
                assert delta in DELTAS
                assert target_day == gate_day + delta
                assert open_index < close_index
                assert open_day < target_day <= close_day
                assert steps == next_steps + previous_steps
                assert steps == abs(year_no - 5000)
                assert steps <= MAX_TEST_STEPS
                if year_no > 5000:
                    assert next_steps == steps and previous_steps == 0
                elif year_no < 5000:
                    assert previous_steps == steps and next_steps == 0
                else:
                    assert steps == next_steps == previous_steps == 0
                expected_guess = 5000 + trunc_div(target_day - FOUNDATION, 365)
                assert guess == expected_guess
                assert guess_error == guess - year_no
                cases.append((case_no, gate_index, delta, year_no, steps, guess_error))
            elif row[0] == "SUMMARY":
                assert len(row) == 6, row
                summary = tuple(map(int, row[1:]))
            else:
                raise AssertionError(f"unexpected record: {row}")
    assert bound is not None
    anchor_open, anchor_close, max_gate, min_gap, forward_bound, backward_bound, theoretical, cap = bound
    assert (anchor_open, anchor_close) == (-4, 4)
    assert max_gate == 4096 and min_gap == 6 and cap == EXPECTED_PRODUCTION_CAP
    expected_forward = (max_gate - anchor_close) // min_gap
    expected_backward = (max_gate + anchor_open) // min_gap
    assert forward_bound == expected_forward == 682
    assert backward_bound == expected_backward == 682
    assert theoretical == max(forward_bound, backward_bound) == 682
    assert cap > theoretical
    assert len(cases) == 9
    assert [x[0] for x in cases] == list(range(1, 10))
    assert len({(x[1], x[2]) for x in cases}) == 9
    assert {(x[1], x[2]) for x in cases if x[1] == 0} == {(0, -1), (0, 0), (0, 1)}
    assert summary is not None
    count, total_next, total_previous, mismatches, max_steps = summary
    assert count == 9
    assert total_next == sum(x[4] for x in cases if x[3] > 5000)
    assert total_previous == sum(x[4] for x in cases if x[3] < 5000)
    assert mismatches == sum(x[5] != 0 for x in cases)
    assert mismatches > 0
    assert max_steps == max(x[4] for x in cases)
    assert 64 < max_steps <= MAX_TEST_STEPS
    print(f"STAGE38_DISCOVERY19_PASS cases={count} next_steps={total_next} "
          f"previous_steps={total_previous} telemetry_mismatches={mismatches} "
          f"max_steps={max_steps} theoretical_bound={theoretical} production_cap={cap}")

if __name__ == "__main__":
    assert len(sys.argv) == 4
    audit_source(sys.argv[2], sys.argv[3])
    verify_tsv(sys.argv[1])
