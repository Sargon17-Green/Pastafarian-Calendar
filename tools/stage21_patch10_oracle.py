"""PATCH10: xam Rust nəticələrinin müstəqil tam-ədəd oracle yoxlaması."""
import itertools
import sys
from pathlib import Path

MODULUS = (1 << 127) - 1
STONES = (2, 3, 5, 7, 11)
BOWLS = (11, 23, 37, 53, 71, 97)


def save(value):
    return 1 + (value - 1) % MODULUS


def corrected_pours(drop, ordinal, stones, bowls, alias):
    ids = [value - 1 for value in alias]
    active = tuple(
        save(drop * drop + stones[position] * bowls[ids[position]] + (2 * position + 3) * ordinal)
        for position in range(3)
    )
    return active + (0, 0, 0)


def snapshot_model(drop, ordinal, stones, bowls, alias):
    pours = corrected_pours(drop, ordinal, stones, bowls, alias)
    old = tuple(bowls)
    pending = []
    q = (0, 1, 2, 3, 4, 0)
    for position, physical_id in enumerate(alias):
        bowl = physical_id - 1
        left = alias[(position - 1) % 6] - 1
        right = alias[(position + 1) % 6] - 1
        total = (
            old[bowl]
            + 2 * old[left]
            + 3 * old[right]
            + pours[position]
            + drop
            + stones[q[position]]
        )
        raw = total * total + 5 * old[left] * old[right] + ordinal * (position + 1)
        pending.append(save(raw))
    after = list(old)
    for position, physical_id in enumerate(alias):
        after[physical_id - 1] = pending[position]
    return pours, tuple(pending), tuple(after)


def legacy_in_place_model(drop, ordinal, stones, bowls, alias):
    pours = corrected_pours(drop, ordinal, stones, bowls, alias)
    working = list(bowls)
    positions = []
    q = (0, 1, 2, 3, 4, 0)
    for position, physical_id in enumerate(alias):
        bowl = physical_id - 1
        left = alias[(position - 1) % 6] - 1
        right = alias[(position + 1) % 6] - 1
        total = (
            working[bowl]
            + 2 * working[left]
            + 3 * working[right]
            + pours[position]
            + drop
            + stones[q[position]]
        )
        raw = total * total + 5 * working[left] * working[right] + ordinal * (position + 1)
        value = save(raw)
        working[bowl] = value
        positions.append(value)
    return pours, tuple(positions), tuple(working)


def parse_fields(line, marker, expected):
    parts = line.split(marker, 1)[1].split()
    pairs = [part.split("=", 1) for part in parts]
    if len(pairs) != len(expected) or set(key for key, _ in pairs) != set(expected):
        raise ValueError("Sətir sahələri müqaviləyə uyğun deyil")
    return dict(pairs)


def array(fields, key):
    return tuple(int(value) for value in fields[key].split(","))


def verify(path):
    rows = {}
    boundaries = set()
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if "STAGE21_RAW " in line:
            fields = parse_fields(
                line,
                "STAGE21_RAW ",
                ("rank", "alias", "pours", "snapshot", "physical", "legacy"),
            )
            rank = int(fields["rank"])
            if rank in rows:
                raise ValueError("Təkrar matris sırası")
            rows[rank] = fields
        elif "STAGE21_BOUNDARY " in line:
            fields = parse_fields(
                line,
                "STAGE21_BOUNDARY ",
                ("drop", "ordinal", "stones", "bowls", "alias", "pours", "snapshot", "physical"),
            )
            drop, ordinal = int(fields["drop"]), int(fields["ordinal"])
            key = (drop, ordinal)
            wide = 1 << 300
            expected_stones = (-wide, wide, 0, 7, -wide)
            expected_bowls = (wide, -wide, 0, 1, 2, 3)
            expected_alias = (6, 1, 5, 2, 4, 3)
            if key in boundaries:
                raise ValueError("Təkrar sərhəd girişi")
            if (
                array(fields, "stones"),
                array(fields, "bowls"),
                array(fields, "alias"),
            ) != (expected_stones, expected_bowls, expected_alias):
                raise ValueError("Sərhəd girişi müqaviləyə uyğun deyil")
            expected = snapshot_model(
                drop, ordinal, expected_stones, expected_bowls, expected_alias
            )
            actual = tuple(array(fields, name) for name in ("pours", "snapshot", "physical"))
            if actual != expected:
                raise ValueError("Sərhəd nəticəsi oracle ilə uyğun deyil")
            boundaries.add(key)

    if set(rows) != set(range(1, 721)):
        raise ValueError("720 permutasiya sırası tam deyil")
    wide = 1 << 300
    if boundaries != set(itertools.product((-wide, 0, wide), (1, 46))):
        raise ValueError("Altı sərhəd halı tam deyil")

    differences = [0] * 6
    unique_raw = set()
    unique_physical = set()
    for rank, alias in enumerate(itertools.permutations(range(1, 7)), 1):
        fields = rows[rank]
        expected_pours, expected_snapshot, expected_physical = snapshot_model(
            rank, 46, STONES, BOWLS, alias
        )
        _, expected_legacy, legacy_physical = legacy_in_place_model(
            rank, 46, STONES, BOWLS, alias
        )
        actual = tuple(
            array(fields, name)
            for name in ("alias", "pours", "snapshot", "physical", "legacy")
        )
        expected = (
            alias,
            expected_pours,
            expected_snapshot,
            expected_physical,
            expected_legacy,
        )
        if actual != expected:
            raise ValueError(f"Matris sırası {rank} oracle ilə uyğun deyil")
        if expected_physical == legacy_physical:
            raise ValueError(f"Fiziki nəticə Stage20-dən fərqlənmir: {rank}")
        for position in range(6):
            differences[position] += int(expected_legacy[position] != expected_snapshot[position])
            unique_raw.add(expected_snapshot[position])
        unique_physical.add(expected_physical)

    if differences != [0, 720, 720, 720, 720, 720]:
        raise ValueError("Stage20 ilə mövqe fərqləri uyğun deyil")
    if len(unique_raw) != 4181:
        raise ValueError("Xam mövqe nəticələrinin unikal sayı uyğun deyil")
    if len(unique_physical) != 720:
        raise ValueError("Fiziki son massivlərin unikal sayı uyğun deyil")

    print(
        "STAGE21_PYTHON=PASS ROWS=720 VALUES=4320 "
        "DIFFERENT_FROM_STAGE20=3600 EQUAL=720 PHYSICAL=720 BOUNDARIES=6"
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("İstifadə: python3 stage21_patch10_oracle.py stdout.txt")
    verify(sys.argv[1])
