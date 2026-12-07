#!/usr/bin/env python3
"""Independent verifier and static source audit for Stage37 PATCH18."""
import sys

FOUNDATION = -15055671
GATE_INDEXES = {-240, -120, 0, 120, 240}
DELTAS = {-1, 0, 1}
MAX_STEPS = 64

def trunc_div(a, b):
    return a // b if a >= 0 else -((-a) // b)

def audit_source(path):
    source = open(path, "r", encoding="utf-8").read()
    marker = "function TSelecaoAnosPatch16.LocateYear"
    start = source.index(marker)
    end = source.index("\nend;", start)
    body = source[start:end]
    assert "Year5000(C)" in body
    assert "NextYear(C" in body
    assert "PreviousYear(C" in body
    assert "MAX_YEAR_STEPS" in body
    assert "365" not in body, "365-day guess must not control production selection"

def verify_tsv(path):
    cases = []
    summary = None
    with open(path, "r", encoding="utf-8", newline="") as f:
        for raw in f:
            row = raw.rstrip("\n").split("\t")
            if row[0] == "CASE" and row[1] == "case_no":
                continue
            if row[0] == "CASE":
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
                assert steps <= MAX_STEPS
                if year_no > 5000:
                    assert next_steps == steps and previous_steps == 0
                elif year_no < 5000:
                    assert previous_steps == steps and next_steps == 0
                else:
                    assert steps == next_steps == previous_steps == 0
                expected_guess = 5000 + trunc_div(target_day - FOUNDATION, 365)
                assert guess == expected_guess, (guess, expected_guess)
                assert guess_error == guess - year_no
                cases.append((case_no, gate_index, delta, year_no, steps, guess_error))
            elif row[0] == "SUMMARY":
                assert len(row) == 6, row
                summary = tuple(map(int, row[1:]))
            else:
                raise AssertionError(f"unexpected record: {row}")
    assert len(cases) == 15
    assert [x[0] for x in cases] == list(range(1, 16))
    assert len({(x[1], x[2]) for x in cases}) == 15
    assert {(x[1], x[2]) for x in cases if x[1] == 0} == {(0, -1), (0, 0), (0, 1)}
    assert summary is not None
    count, total_next, total_previous, mismatches, max_steps = summary
    assert count == 15
    assert total_next == sum(x[4] for x in cases if x[3] > 5000)
    assert total_previous == sum(x[4] for x in cases if x[3] < 5000)
    assert mismatches == sum(x[5] != 0 for x in cases)
    assert mismatches > 0
    assert max_steps == max(x[4] for x in cases)
    assert max_steps <= MAX_STEPS
    print(f"STAGE37_PATCH18_PASS cases={count} next_steps={total_next} "
          f"previous_steps={total_previous} telemetry_mismatches={mismatches} "
          f"max_steps={max_steps}")

if __name__ == "__main__":
    assert len(sys.argv) == 3
    audit_source(sys.argv[2])
    verify_tsv(sys.argv[1])
