"""Independent arbitrary-precision oracle for Stage10 Discovery05; no Fortran imports."""
from pathlib import Path
import subprocess
import sys

M = 2**127 - 1
SEED = (17, 29, 43, 71, 101)
NEAR_COEFF = (
    (3, 4, 6, 8),
    (5, 7, 10, 12),
    (7, 10, 14, 16),
    (9, 13, 18, 20),
    (11, 16, 22, 24),
    (13, 19, 26, 28),
    (15, 22, 30, 32),
)
GRIND_STONE = (0, 1, 2, 3, 4, 0, 1)
COUNTS = (
    (1, 1, 1, 1, 1),
    (3, 5, 7, 11, 13),
    (M, M - 1, 1, 2, 3),
)
FROZEN_NEAR = (
    (
        34015777145935519754652691106231511819,
        585069674461541535398415644144226425,
        7205679893249093138103514992811237954,
        92104979006173623312215138233716304771,
        101227750310496807537515929955734163737,
        76924422440954573374562274399442206328,
        68442471034451437728174950392635839179,
    ),
    (
        103707341126151553192972190534862003935,
        164928463549524674192400653563518103963,
        161173652204428286902991763409978548176,
        57377816860273687368956247278783710043,
        98160939019247284568652958800103400223,
        163845307921303768235703793249710526842,
        99067107598116032713535956766602418619,
    ),
    (
        85742293372198355516660096410921573983,
        46632031261529318594309528155009252811,
        49060841964455404309927888806248358180,
        160819603378139453362280268700971930205,
        50013947593904765102726382305717494754,
        159305557795364865626149818107814234313,
        159713014440913753766406640034330332937,
    ),
)


def save(value):
    return (value - 1) % M + 1


def patch04_step(index, old):
    w, b, s, m, r = old
    return (
        save(w * w + 3 * b + index),
        save(b * b + 5 * s + w),
        save(s * s + 7 * m + b),
        save(m * m + 11 * r + s),
        save(r * r + 13 * w + m),
    )


def independent_stones():
    rows = [SEED]
    for row_index in range(2, 8):
        rows.append(patch04_step(row_index, rows[-1]))
    return tuple(rows)


def hidden_near(k, counts, stones):
    action, target, distance, connection, direction = counts
    a, b, c, d = NEAR_COEFF[k - 1]
    x = (
        action + a * target + b * distance + c * connection + d * direction
        + sum(stones[k - 1])
    )
    x = save(x)
    for grind, stone_index in enumerate(GRIND_STONE, start=1):
        x = save(x * x + 3 * x + stones[k - 1][stone_index] + grind)
    return x


def expected_near(counts, stones):
    return tuple(hidden_near(k, counts, stones) for k in range(1, 8))


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def parse_records(lines, prefix, fields):
    found = {}
    for line in lines:
        if not line.startswith(prefix + "|"):
            continue
        parts = line.split("|")
        require(len(parts) == fields + 1, f"{prefix}: malformed record: {line}")
        key = tuple(int(value) for value in parts[1:-1])
        value = int(parts[-1])
        require(1 <= value <= M, f"{prefix}: value outside [1,M]")
        require(key not in found, f"{prefix}: duplicate key {key}")
        found[key] = value
    return found


def parse_vectors(lines, prefix, vector_length):
    found = {}
    for line in lines:
        if not line.startswith(prefix + "|"):
            continue
        parts = line.split("|")
        require(len(parts) == vector_length + 2, f"{prefix}: malformed vector: {line}")
        key = int(parts[1])
        values = tuple(int(value) for value in parts[2:])
        require(all(1 <= value <= M for value in values), f"{prefix}: value outside [1,M]")
        require(key not in found, f"{prefix}: duplicate vector {key}")
        found[key] = values
    return found


def self_test():
    stones = independent_stones()
    require(len(stones) == 7, "independent Stage09 stone row count")
    for case_id, counts in enumerate(COUNTS):
        near = expected_near(counts, stones)
        require(near == FROZEN_NEAR[case_id], f"frozen near anchor mismatch case {case_id + 1}")
        require(len(set(near)) == 7, f"near values not distinct case {case_id + 1}")
        raw = tuple(reversed(near))
        red = sum(raw[index] != near[index] for index in range(7))
        require(red == 6, f"expected six RED slots case {case_id + 1}")
    require((M, save(M), save(2 * M), save(3 * M), save(M + 1)) == (M, M, M, M, 1),
            "SAVE boundary identities")
    print("STAGE10_ORACLE_SELFTEST=3/3 CASES; FROZEN_ANCHORS=21/21; EXPECTED_RED=18/21; EXPECTED_MATCH=3/21")
    print("STAGE10_DISCOVERY05_ORACLE_SELFTEST_PASS")


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        self_test()
        return
    require(len(sys.argv) == 2, "usage: stage10_discovery05_oracle.py NATIVE_EXE")
    evidence = Path("evidence")
    evidence.mkdir(parents=True, exist_ok=True)
    run = subprocess.run([sys.argv[1]], text=True, capture_output=True, timeout=25)
    (evidence / "native.stdout").write_text(run.stdout, encoding="utf-8")
    (evidence / "native.stderr").write_text(run.stderr, encoding="utf-8")
    (evidence / "native-exit.txt").write_text(f"{run.returncode}\n", encoding="utf-8")
    require(run.returncode == 0, f"Native exit={run.returncode}")
    require(run.stderr == "", "Native stderr is not empty")

    lines = run.stdout.splitlines()
    require(lines.count("NATIVE_INPUT_ISOLATION=3/3") == 1, "Native input isolation marker")
    require(lines.count("NATIVE_REPEAT=3/3") == 1, "Native repeat marker")
    require(lines.count("NATIVE_CHANGED_INPUT=3/3") == 1, "Native changed-input marker")
    require(lines.count("SAVE_BOUNDARIES=4/4") == 1, "Native SAVE boundary marker")
    require(lines.count("STAGE10_DISCOVERY05_NATIVE_PROBE_COMPLETE") == 1, "Native completion marker")

    stones_expected = independent_stones()
    stone_records = parse_vectors(lines, "STONE", 5)
    require(len(stone_records) == 7, f"STONE row count={len(stone_records)}")
    actual_stones = tuple(stone_records[row_index] for row_index in range(1, 8))
    require(actual_stones == stones_expected, "Native Stage09 builder stones differ from independent Patch04 recurrence")

    count_records = parse_vectors(lines, "COUNTS", 5)
    require(len(count_records) == 3, f"COUNTS case count={len(count_records)}")
    for case_id, counts in enumerate(COUNTS, start=1):
        require(count_records[case_id] == counts, f"Native counts mismatch case {case_id}")

    raw_records = parse_records(lines, "RAW", 3)
    direct_records = parse_records(lines, "DIRECT", 3)
    repeat_records = parse_records(lines, "REPEAT", 3)
    changed_records = parse_records(lines, "CHANGED", 3)
    changed_direct_records = parse_records(lines, "CHANGED_DIRECT", 3)
    expected_record_count = 3 * 7
    for name, records in (
        ("RAW", raw_records), ("DIRECT", direct_records), ("REPEAT", repeat_records),
        ("CHANGED", changed_records), ("CHANGED_DIRECT", changed_direct_records),
    ):
        require(len(records) == expected_record_count, f"{name} record count={len(records)}")

    red_count = match_count = 0
    for case_id, counts in enumerate(COUNTS, start=1):
        near = expected_near(counts, stones_expected)
        require(near == FROZEN_NEAR[case_id - 1], f"frozen anchor changed case {case_id}")
        expected_raw = tuple(reversed(near))
        actual_raw = tuple(raw_records[(case_id, slot)] for slot in range(1, 8))
        actual_direct = tuple(direct_records[(case_id, index)] for index in range(1, 8))
        actual_repeat = tuple(repeat_records[(case_id, slot)] for slot in range(1, 8))
        require(actual_raw == expected_raw, f"physical reversed storage mismatch case {case_id}")
        require(actual_direct == actual_raw, f"direct reader is not actual raw storage case {case_id}")
        require(actual_repeat == actual_raw, f"repeat determinism mismatch case {case_id}")
        require(len(set(near)) == 7, f"near values not distinct case {case_id}")
        for index in range(7):
            if actual_direct[index] == near[index]:
                match_count += 1
            else:
                red_count += 1

        changed_counts = (counts[0] + 1,) + counts[1:]
        changed_near = expected_near(changed_counts, stones_expected)
        expected_changed_raw = tuple(reversed(changed_near))
        actual_changed = tuple(changed_records[(case_id, slot)] for slot in range(1, 8))
        actual_changed_direct = tuple(changed_direct_records[(case_id, index)] for index in range(1, 8))
        require(actual_changed == expected_changed_raw, f"changed-input storage mismatch case {case_id}")
        require(actual_changed_direct == actual_changed, f"changed-input direct reader mismatch case {case_id}")
        require(actual_changed != actual_raw, f"changed input did not isolate state case {case_id}")

    require((red_count, match_count) == (18, 3), f"divergence census {(red_count, match_count)}")
    require(lines.count("NATIVE_INPUT_ISOLATION=3/3") == 1, "input isolation")
    require(lines.count("NATIVE_REPEAT=3/3") == 1, "repeat")
    require(lines.count("NATIVE_CHANGED_INPUT=3/3") == 1, "changed input")
    require(tuple(save(x) for x in (M, 2 * M, 3 * M, M + 1)) == (M, M, M, 1),
            "independent SAVE boundaries")

    print("STAGE10_DISCOVERY05_NATIVE=3/3 CASES; STONES=7/7; STORAGE=21/21; DIRECT=21/21")
    print("EXPECTED_RED=18/21; EXPECTED_MATCH=3/21; REPEAT=3/3; INPUT_ISOLATION=3/3; CHANGED_INPUT=3/3; SAVE_BOUNDARIES=4/4")
    print("STAGE10_DISCOVERY05_NATIVE_OBSERVATION_PASS_NOT_PATCH")


if __name__ == "__main__":
    main()
