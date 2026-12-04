#!/usr/bin/env python3
"""Independent arbitrary-precision reference for the 12 final bowl stirs.

This deliberately uses Python integers and its own factoradic unranker. It does
not import Lua production code or the normative Lua oracle.
"""

MODULUS = 170141183460469231731687303715884105727
FACTORIAL_BLOCKS = (120, 24, 6, 2, 1, 1)

VECTORS = (
    (
        (1, 2, 3, 4, 5, 6),
        (
            141132694112953656784802743599690311793,
            136632892414948082655633411464102794505,
            134404201440819867177248219965286133396,
            114290835991731114228285355792902410488,
            133747246005993698450862842763676230984,
            38641804819033612619357638081595297714,
        ),
    ),
    (
        tuple(MODULUS - i for i in range(6)),
        (
            84065979668192736449062654737808026251,
            70472506057778362932314375543125972341,
            22823815200116691257141527849208083212,
            114086716519950432128018273832807300116,
            121346419682622124142587816780792762679,
            123689375669887229614327900707348108979,
        ),
    ),
    (
        (17, 19, 23, 29, 31, 37),
        (
            96204404811462190804268557080293461368,
            44317044798080865053088884497079416751,
            158937052172343466809483374816040107577,
            123333636523177510324760481465041637446,
            15065544770587236671726501933619785656,
            77600947917572836702378305055293287890,
        ),
    ),
    (
        tuple(MODULUS - x for x in (20, 30, 40, 50, 60, 70)),
        (
            131876404325417473722251473094662574561,
            131252544904592833968079182223550774140,
            166771782707541664124184273094662574561,
            164924989109155883544828024227534069683,
            60353757608754436100955581153439463587,
            93826373172231662258097888481975976644,
        ),
    ),
    (
        (1, MODULUS, 2, MODULUS - 1, 3, MODULUS - 2),
        (
            124351642915574612105488320655158173358,
            160153833137361053329002231608642135230,
            167203079337975070850459614697556527286,
            57779916309299525861635554658636635810,
            32800817217348349215860717555339561107,
            15073945759331907726821251163335665572,
        ),
    ),
    (
        (MODULUS,) * 6,
        (
            118711611973959147398066957618065279347,
            68681099124130692617726754186190047786,
            166919369426147838398535778128271044336,
            122873304040457792562001736503154841609,
            11401415815579080788172623766402584930,
            16074621286376611820119817925793550722,
        ),
    ),
)


def save(value: int) -> int:
    return (value - 1) % MODULUS + 1


def permutation_unrank_one_based(rank: int) -> tuple[int, ...]:
    if not 1 <= rank <= 720:
        raise ValueError("rank must be in 1..720")
    remainder = rank - 1
    available = [1, 2, 3, 4, 5, 6]
    order = []
    for block in FACTORIAL_BLOCKS:
        digit, remainder = divmod(remainder, block)
        if digit >= len(available):
            raise AssertionError("factoradic digit outside available IDs")
        order.append(available.pop(digit))
    if remainder or available:
        raise AssertionError("factoradic unrank did not consume the rank")
    return tuple(order)


def post_stir_12(initial: tuple[int, ...]) -> tuple[int, ...]:
    if len(initial) != 6 or any(not 1 <= x <= MODULUS for x in initial):
        raise ValueError("exactly six SAVE-range bowls are required")
    bowls = tuple(initial)
    for stir in range(1, 13):
        old = bowls
        saved = save(sum(old) + 149 * stir)
        rank = (saved - 1) % 720 + 1
        order = permutation_unrank_one_based(rank)
        next_bowls = [None] * 6
        for position, bowl_id in enumerate(order, start=1):
            previous_id = order[(position - 2) % 6]
            next_id = order[position % 6]
            s = (
                old[bowl_id - 1]
                + 3 * old[previous_id - 1]
                + 5 * old[next_id - 1]
                + saved
                + stir
                + position * position
            )
            next_bowls[bowl_id - 1] = save(
                s * s + 7 * old[previous_id - 1] * old[next_id - 1]
            )
        if any(value is None for value in next_bowls):
            raise AssertionError("permutation did not assign all six bowls")
        bowls = tuple(next_bowls)
    return bowls


def main() -> None:
    for index, (initial, expected) in enumerate(VECTORS, start=1):
        actual = post_stir_12(initial)
        if actual != expected:
            raise SystemExit(
                f"VECTOR_{index}_FAIL expected={expected!r} actual={actual!r}"
            )
        if len(actual) != 6 or any(not 1 <= x <= MODULUS for x in actual):
            raise SystemExit(f"VECTOR_{index}_RANGE_FAIL")
    print("POSTSTIR12_INDEPENDENT_ORACLE=PASS vectors=6 rounds=12")
    print("POSTSTIR12_OUTPUT_RANGE=PASS vectors=6 bowls=36")


if __name__ == "__main__":
    main()
