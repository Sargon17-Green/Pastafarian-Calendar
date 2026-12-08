# Native boundary regression for AWK+nynorsk normative oracle.
# Run: awk -f src/bigint.awk -f src/normative_oracle.awk -f tests/awk_boundary_regression.awk

function expect_exact(label, actual, expected) {
    CASES++
    # Prefix strings to prevent AWK's numeric-string comparisons from losing digits.
    if (("x" actual) != ("x" expected)) {
        printf "FAIL %s: got %s; expected %s\n", label, actual, expected
        FAILURES++
    }
}

# Vegval for den språklege rettinga av V174 (5878119912d0b11d36cd5f9e586d368bcc059de7).
function sprakveg_v174() {
    return 2
}
function sprakgrunnlag_v175(forrige, modulus) {
    if (sprakveg_v174() != 0) return WIDE_HUNDRED_SEVENTY_THIRD
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring med same rekkjefølgje og dei same heiltalsuttrykka.
function sprakny_v174() {
    WIDE_HUNDRED_SEVENTY_THIRD=bi_mul(WIDE_HUNDRED_SEVENTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"173"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTY_THIRD)
    EXPECTED_HUNDRED_SEVENTY_THIRD=WIDE_HUNDRED_SEVENTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<173;QA_I++) {
        EXPECTED_HUNDRED_SEVENTY_THIRD=bi_sub(EXPECTED_HUNDRED_SEVENTY_THIRD,bi_mul_small(QA_POWER,173-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("vid opphavleg 173-siffergrense", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("vid opphavleg 174-siffer avvising framover", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SEVENTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<173;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"174")
    expect_exact("vid opphavleg 174-siffer godkjenning bakover", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"172")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<173;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("vid opphavleg 174-siffer omslag framover", CHOSEN_RANK, EXPECTED_WRAP)
}

BEGIN {
    oracle_init()

    work_counts("999999999999999999999999999999999999", "-999999999999999999999999999999999999")
    expect_exact("large action", COUNT_ACTION, "2000000000000000000000000000030111341")
    expect_exact("large target", COUNT_TARGET, "1999999999999999999999999999969888656")
    expect_exact("large distance", COUNT_DISTANCE, "1999999999999999999999999999999999999")
    expect_exact("large connection", COUNT_CONNECTION, "3999999999999999999999999999999999997")
    expect_exact("large direction", COUNT_DIRECTION, "1")

    work_counts("-15055671", "-15055671")
    expect_exact("foundation count", COUNT_ACTION, "1")
    expect_exact("same-day distance", COUNT_DISTANCE, "1")
    expect_exact("same-day connection", COUNT_CONNECTION, "2")
    expect_exact("same-day direction", COUNT_DIRECTION, "2")

    work_counts("-15055672", "-15055670")
    expect_exact("before foundation", COUNT_ACTION, "2")
    expect_exact("after foundation", COUNT_TARGET, "3")
    expect_exact("cross-foundation distance", COUNT_DISTANCE, "3")
    expect_exact("cross-foundation direction", COUNT_DIRECTION, "3")

    STREAM_FIRST=M; STREAM_STEP=1
    choose_rank_short("720")
    expect_exact("real modulus short forward rejection", CHOSEN_RANK, "1")
    STREAM_STEP=-1
    choose_rank_short("720")
    expect_exact("real modulus short backward rejection", CHOSEN_RANK, "720")

    # A small test modulus forces both short and wide rejection edges.
    M="17"; STREAM_FIRST="17"; STREAM_STEP=1
    choose_rank_short("6")
    expect_exact("short forward wrap", CHOSEN_RANK, "1")
    STREAM_STEP=-1
    choose_rank_short("6")
    expect_exact("short backward acceptance", CHOSEN_RANK, "6")

    STREAM_FIRST="16"; STREAM_STEP=1
    choose_rank_wide("180")
    expect_exact("wide forward wrap", CHOSEN_RANK, "1")
    STREAM_FIRST="1"; STREAM_STEP=-1
    choose_rank_wide("180")
    expect_exact("wide backward acceptance", CHOSEN_RANK, "180")

    # At N=M+1=18, M^2 mod N = 1: limit=288.
    # With a legal unit-step stream the largest wide value is 288,
    # so the upper boundary is accepted. Rejection first appears at N=M+2.
    STREAM_FIRST="16"; STREAM_STEP=1
    choose_rank_wide("18")
    expect_exact("wide M+1 upper accepted boundary", CHOSEN_RANK, "18")
    STREAM_FIRST="17"; STREAM_STEP=1
    choose_rank_wide("18")
    expect_exact("wide M+1 forward digit wrap", CHOSEN_RANK, "17")
    STREAM_FIRST="1"; STREAM_STEP=-1
    choose_rank_wide("18")
    expect_exact("wide M+1 backward digit wrap", CHOSEN_RANK, "3")
    STREAM_FIRST="17"; STREAM_STEP=-1
    choose_rank_wide("18")
    expect_exact("wide M+1 backward nonwrap", CHOSEN_RANK, "2")
    STREAM_FIRST="16"; STREAM_STEP=1
    choose_rank_wide("19")
    expect_exact("wide M+2 first reachable rejection", CHOSEN_RANK, "1")

    # The exact 2-digit to 3-digit transition is N=M^2+1.
    # With M=17, N=289 uses two digits, N=290 uses three.
    STREAM_FIRST="15"; STREAM_STEP=1
    choose_rank_wide("289")
    expect_exact("wide square two-digit boundary", CHOSEN_RANK, "270")
    choose_rank_wide("290")
    expect_exact("wide square+1 three-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST="17"; STREAM_STEP=-1
    choose_rank_wide("290")
    expect_exact("wide square+1 three-digit backward acceptance", CHOSEN_RANK, "258")
    STREAM_STEP=1
    choose_rank_wide("290")
    expect_exact("wide square+1 three-digit forward wrap", CHOSEN_RANK, "16")

    # Original M=2^127-1, N=M+1. Both wide samples are accepted
    # under limit=M^2-1; these check full-width integer rank arithmetic.
    M="170141183460469231731687303715884105727"
    WIDE_N=bi_add(M,"1")
    STREAM_FIRST=bi_sub(M,"1"); STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original M+1 forward max rank", CHOSEN_RANK, WIDE_N)
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original M+1 backward rank two", CHOSEN_RANK, "2")

    # For N=M+2 at the original 127-bit modulus, M^2 mod N=4.
    # The stream (M-1,M) yields wide=M^2-1, three above limit=M^2-4.
    # A forward rejected rank must restart at 1, not reduce modulo N.
    WIDE_N=bi_add(M,"2")
    STREAM_FIRST=bi_sub(M,"1"); STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original M+2 forward rejection", CHOSEN_RANK, "1")

    # The same digit-count boundary at the original 127-bit modulus.
    WIDE_SQUARE=bi_square(M)
    STREAM_FIRST=bi_sub(M,"1"); STREAM_STEP=1
    choose_rank_wide(WIDE_SQUARE)
    expect_exact("wide original square two-digit boundary", CHOSEN_RANK, bi_sub(WIDE_SQUARE,"1"))

    WIDE_N=bi_add(WIDE_SQUARE,"1")
    STREAM_FIRST=bi_sub(M,"2"); STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original square+1 three-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original square+1 three-digit backward acceptance", CHOSEN_RANK, bi_add(bi_sub(WIDE_SQUARE,bi_mul_small(M,2)),"3"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original square+1 three-digit forward wrap", CHOSEN_RANK, bi_sub(M,"1"))


    # The three-digit to four-digit boundary at original M=2^127-1.
    # N=M^3 is within three digits, while N=M^3+1 requires four.
    WIDE_CUBE=bi_mul(WIDE_SQUARE,M)
    STREAM_FIRST=bi_sub(M,"3"); STREAM_STEP=1
    choose_rank_wide(WIDE_CUBE)
    expect_exact("wide original cube three-digit boundary", CHOSEN_RANK, bi_sub(bi_sub(bi_sub(WIDE_CUBE,WIDE_SQUARE),bi_mul_small(M,2)),"3"))

    WIDE_N=bi_add(WIDE_CUBE,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original cube+1 four-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original cube+1 four-digit backward acceptance", CHOSEN_RANK, bi_add(bi_sub(bi_sub(WIDE_CUBE,bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,2)),"4"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original cube+1 four-digit forward wrap", CHOSEN_RANK, bi_sub(bi_add(WIDE_SQUARE,M),"2"))

    # Four-digit to five-digit transition at the original M=2^127-1.
    # N=M^4 uses four digits; N=M^4+1 requires five.
    WIDE_FOURTH=bi_square(WIDE_SQUARE)
    STREAM_FIRST=bi_sub(M,"4"); STREAM_STEP=1
    choose_rank_wide(WIDE_FOURTH)
    expect_exact("wide original fourth four-digit boundary", CHOSEN_RANK, bi_sub(bi_sub(bi_sub(bi_sub(WIDE_FOURTH,WIDE_CUBE),bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,3)),"4"))

    WIDE_N=bi_add(WIDE_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fourth+1 five-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fourth+1 five-digit backward acceptance", CHOSEN_RANK, bi_add(bi_sub(bi_sub(bi_sub(WIDE_FOURTH,bi_mul_small(WIDE_CUBE,3)),bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,2)),"5"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fourth+1 five-digit forward wrap", CHOSEN_RANK, bi_sub(bi_add(bi_add(bi_mul_small(WIDE_CUBE,2),WIDE_SQUARE),M),"3"))

    # Five-digit to six-digit transition at the original M=2^127-1.
    # N=M^5 uses five digits; N=M^5+1 requires six.
    WIDE_FIFTH=bi_mul(WIDE_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"5"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTH)
    expect_exact("wide original fifth five-digit boundary", CHOSEN_RANK, bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_FIFTH,WIDE_FOURTH),bi_mul_small(WIDE_CUBE,2)),bi_mul_small(WIDE_SQUARE,3)),bi_mul_small(M,4)),"5"))

    WIDE_N=bi_add(WIDE_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifth+1 six-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifth+1 six-digit backward acceptance", CHOSEN_RANK, bi_add(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_FIFTH,bi_mul_small(WIDE_FOURTH,4)),bi_mul_small(WIDE_CUBE,3)),bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,2)),"6"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifth+1 six-digit forward wrap", CHOSEN_RANK, bi_sub(bi_add(bi_add(bi_add(bi_mul_small(WIDE_FOURTH,3),bi_mul_small(WIDE_CUBE,2)),WIDE_SQUARE),M),"4"))

    # Six-digit to seven-digit transition at the original M=2^127-1.
    # N=M^6 uses six digits; N=M^6+1 requires seven.
    WIDE_SIXTH=bi_square(WIDE_CUBE)
    STREAM_FIRST=bi_sub(M,"6"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTH)
    expect_exact("wide original sixth six-digit boundary", CHOSEN_RANK, bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_SIXTH,WIDE_FIFTH),bi_mul_small(WIDE_FOURTH,2)),bi_mul_small(WIDE_CUBE,3)),bi_mul_small(WIDE_SQUARE,4)),bi_mul_small(M,5)),"6"))

    WIDE_N=bi_add(WIDE_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixth+1 seven-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixth+1 seven-digit backward acceptance", CHOSEN_RANK, bi_add(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_SIXTH,bi_mul_small(WIDE_FIFTH,5)),bi_mul_small(WIDE_FOURTH,4)),bi_mul_small(WIDE_CUBE,3)),bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,2)),"7"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixth+1 seven-digit forward wrap", CHOSEN_RANK, bi_sub(bi_add(bi_add(bi_add(bi_add(bi_mul_small(WIDE_FIFTH,4),bi_mul_small(WIDE_FOURTH,3)),bi_mul_small(WIDE_CUBE,2)),WIDE_SQUARE),M),"5"))


    # Seven-digit to eight-digit transition at original M=2^127-1.
    # N=M^7 uses seven digits; N=M^7+1 requires eight.
    WIDE_SEVENTH=bi_mul(WIDE_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"7"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTH)
    expect_exact("wide original seventh seven-digit boundary", CHOSEN_RANK, bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_SEVENTH,WIDE_SIXTH),bi_mul_small(WIDE_FIFTH,2)),bi_mul_small(WIDE_FOURTH,3)),bi_mul_small(WIDE_CUBE,4)),bi_mul_small(WIDE_SQUARE,5)),bi_mul_small(M,6)),"7"))

    WIDE_N=bi_add(WIDE_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventh+1 eight-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventh+1 eight-digit backward acceptance", CHOSEN_RANK, bi_add(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_SEVENTH,bi_mul_small(WIDE_SIXTH,6)),bi_mul_small(WIDE_FIFTH,5)),bi_mul_small(WIDE_FOURTH,4)),bi_mul_small(WIDE_CUBE,3)),bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,2)),"8"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventh+1 eight-digit forward wrap", CHOSEN_RANK, bi_sub(bi_add(bi_add(bi_add(bi_add(bi_add(bi_mul_small(WIDE_SIXTH,5),bi_mul_small(WIDE_FIFTH,4)),bi_mul_small(WIDE_FOURTH,3)),bi_mul_small(WIDE_CUBE,2)),WIDE_SQUARE),M),"6"))


    # Eight-digit to nine-digit transition at original M=2^127-1.
    # N=M^8 uses eight digits; N=M^8+1 requires nine.
    # Expected ranks were checked independently with Python arbitrary integers.
    WIDE_EIGHTH=bi_square(WIDE_FOURTH)
    STREAM_FIRST=bi_sub(M,"8"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTH)
    EXPECTED_EIGHTH=bi_sub(WIDE_EIGHTH,WIDE_SEVENTH)
    EXPECTED_EIGHTH=bi_sub(EXPECTED_EIGHTH,bi_mul_small(WIDE_SIXTH,2))
    EXPECTED_EIGHTH=bi_sub(EXPECTED_EIGHTH,bi_mul_small(WIDE_FIFTH,3))
    EXPECTED_EIGHTH=bi_sub(EXPECTED_EIGHTH,bi_mul_small(WIDE_FOURTH,4))
    EXPECTED_EIGHTH=bi_sub(EXPECTED_EIGHTH,bi_mul_small(WIDE_CUBE,5))
    EXPECTED_EIGHTH=bi_sub(EXPECTED_EIGHTH,bi_mul_small(WIDE_SQUARE,6))
    EXPECTED_EIGHTH=bi_sub(EXPECTED_EIGHTH,bi_mul_small(M,7))
    EXPECTED_EIGHTH=bi_sub(EXPECTED_EIGHTH,"8")
    expect_exact("wide original eighth eight-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTH)

    WIDE_N=bi_add(WIDE_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighth+1 nine-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=bi_sub(WIDE_EIGHTH,bi_mul_small(WIDE_SEVENTH,7))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SIXTH,6))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FIFTH,5))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FOURTH,4))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_CUBE,3))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SQUARE,2))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(M,2))
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"9")
    expect_exact("wide original eighth+1 nine-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_mul_small(WIDE_SEVENTH,6)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SIXTH,5))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FIFTH,4))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FOURTH,3))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_CUBE,2))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,WIDE_SQUARE)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,M)
    EXPECTED_WRAP=bi_sub(EXPECTED_WRAP,"7")
    expect_exact("wide original eighth+1 nine-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Nine-digit to ten-digit transition at original M=2^127-1.
    # N=M^9 fits nine base-M digits; N=M^9+1 needs ten.
    # Expected ranks checked independently with Python arbitrary integers.
    WIDE_NINTH=bi_mul(WIDE_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"9"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINTH)
    EXPECTED_NINTH=bi_sub(WIDE_NINTH,WIDE_EIGHTH)
    EXPECTED_NINTH=bi_sub(EXPECTED_NINTH,bi_mul_small(WIDE_SEVENTH,2))
    EXPECTED_NINTH=bi_sub(EXPECTED_NINTH,bi_mul_small(WIDE_SIXTH,3))
    EXPECTED_NINTH=bi_sub(EXPECTED_NINTH,bi_mul_small(WIDE_FIFTH,4))
    EXPECTED_NINTH=bi_sub(EXPECTED_NINTH,bi_mul_small(WIDE_FOURTH,5))
    EXPECTED_NINTH=bi_sub(EXPECTED_NINTH,bi_mul_small(WIDE_CUBE,6))
    EXPECTED_NINTH=bi_sub(EXPECTED_NINTH,bi_mul_small(WIDE_SQUARE,7))
    EXPECTED_NINTH=bi_sub(EXPECTED_NINTH,bi_mul_small(M,8))
    EXPECTED_NINTH=bi_sub(EXPECTED_NINTH,"9")
    expect_exact("wide original ninth nine-digit boundary", CHOSEN_RANK, EXPECTED_NINTH)

    WIDE_N=bi_add(WIDE_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninth+1 ten-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=bi_sub(WIDE_NINTH,bi_mul_small(WIDE_EIGHTH,8))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SEVENTH,7))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SIXTH,6))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FIFTH,5))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FOURTH,4))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_CUBE,3))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SQUARE,2))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(M,2))
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"10")
    expect_exact("wide original ninth+1 ten-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_mul_small(WIDE_EIGHTH,7)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SEVENTH,6))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SIXTH,5))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FIFTH,4))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FOURTH,3))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_CUBE,2))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,WIDE_SQUARE)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,M)
    EXPECTED_WRAP=bi_sub(EXPECTED_WRAP,"8")
    expect_exact("wide original ninth+1 ten-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Ten-digit to eleven-digit transition at original M=2^127-1.
    # N=M^10 fits ten base-M digits; N=M^10+1 requires eleven.
    # Expected polynomial ranks independently checked with arbitrary-size integers.
    WIDE_TENTH=bi_mul(WIDE_NINTH,M)
    STREAM_FIRST=bi_sub(M,"10"); STREAM_STEP=1
    choose_rank_wide(WIDE_TENTH)
    EXPECTED_TENTH=bi_sub(WIDE_TENTH,WIDE_NINTH)
    EXPECTED_TENTH=bi_sub(EXPECTED_TENTH,bi_mul_small(WIDE_EIGHTH,2))
    EXPECTED_TENTH=bi_sub(EXPECTED_TENTH,bi_mul_small(WIDE_SEVENTH,3))
    EXPECTED_TENTH=bi_sub(EXPECTED_TENTH,bi_mul_small(WIDE_SIXTH,4))
    EXPECTED_TENTH=bi_sub(EXPECTED_TENTH,bi_mul_small(WIDE_FIFTH,5))
    EXPECTED_TENTH=bi_sub(EXPECTED_TENTH,bi_mul_small(WIDE_FOURTH,6))
    EXPECTED_TENTH=bi_sub(EXPECTED_TENTH,bi_mul_small(WIDE_CUBE,7))
    EXPECTED_TENTH=bi_sub(EXPECTED_TENTH,bi_mul_small(WIDE_SQUARE,8))
    EXPECTED_TENTH=bi_sub(EXPECTED_TENTH,bi_mul_small(M,9))
    EXPECTED_TENTH=bi_sub(EXPECTED_TENTH,"10")
    expect_exact("wide original tenth ten-digit boundary", CHOSEN_RANK, EXPECTED_TENTH)

    WIDE_N=bi_add(WIDE_TENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original tenth+1 eleven-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=bi_sub(WIDE_TENTH,bi_mul_small(WIDE_NINTH,9))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_EIGHTH,8))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SEVENTH,7))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SIXTH,6))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FIFTH,5))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FOURTH,4))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_CUBE,3))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SQUARE,2))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(M,2))
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"11")
    expect_exact("wide original tenth+1 eleven-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_mul_small(WIDE_NINTH,8)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_EIGHTH,7))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SEVENTH,6))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SIXTH,5))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FIFTH,4))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FOURTH,3))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_CUBE,2))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,WIDE_SQUARE)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,M)
    EXPECTED_WRAP=bi_sub(EXPECTED_WRAP,"9")
    expect_exact("wide original tenth+1 eleven-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Eleven-digit to twelve-digit transition at original M=2^127-1.
    # N=M^11 fits eleven base-M digits; N=M^11+1 requires twelve.
    # Four expected ranks independently checked with arbitrary-size integers.
    WIDE_ELEVENTH=bi_mul(WIDE_TENTH,M)
    STREAM_FIRST=bi_sub(M,"11"); STREAM_STEP=1
    choose_rank_wide(WIDE_ELEVENTH)
    EXPECTED_ELEVENTH=bi_sub(WIDE_ELEVENTH,WIDE_TENTH)
    EXPECTED_ELEVENTH=bi_sub(EXPECTED_ELEVENTH,bi_mul_small(WIDE_NINTH,2))
    EXPECTED_ELEVENTH=bi_sub(EXPECTED_ELEVENTH,bi_mul_small(WIDE_EIGHTH,3))
    EXPECTED_ELEVENTH=bi_sub(EXPECTED_ELEVENTH,bi_mul_small(WIDE_SEVENTH,4))
    EXPECTED_ELEVENTH=bi_sub(EXPECTED_ELEVENTH,bi_mul_small(WIDE_SIXTH,5))
    EXPECTED_ELEVENTH=bi_sub(EXPECTED_ELEVENTH,bi_mul_small(WIDE_FIFTH,6))
    EXPECTED_ELEVENTH=bi_sub(EXPECTED_ELEVENTH,bi_mul_small(WIDE_FOURTH,7))
    EXPECTED_ELEVENTH=bi_sub(EXPECTED_ELEVENTH,bi_mul_small(WIDE_CUBE,8))
    EXPECTED_ELEVENTH=bi_sub(EXPECTED_ELEVENTH,bi_mul_small(WIDE_SQUARE,9))
    EXPECTED_ELEVENTH=bi_sub(EXPECTED_ELEVENTH,bi_mul_small(M,10))
    EXPECTED_ELEVENTH=bi_sub(EXPECTED_ELEVENTH,"11")
    expect_exact("wide original eleventh eleven-digit boundary", CHOSEN_RANK, EXPECTED_ELEVENTH)

    WIDE_N=bi_add(WIDE_ELEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eleventh+1 twelve-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=bi_sub(WIDE_ELEVENTH,bi_mul_small(WIDE_TENTH,10))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_NINTH,9))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_EIGHTH,8))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SEVENTH,7))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SIXTH,6))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FIFTH,5))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FOURTH,4))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_CUBE,3))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SQUARE,2))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(M,2))
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"12")
    expect_exact("wide original eleventh+1 twelve-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_mul_small(WIDE_TENTH,9)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_NINTH,8))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_EIGHTH,7))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SEVENTH,6))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SIXTH,5))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FIFTH,4))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FOURTH,3))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_CUBE,2))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,WIDE_SQUARE)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,M)
    EXPECTED_WRAP=bi_sub(EXPECTED_WRAP,"10")
    expect_exact("wide original eleventh+1 twelve-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Twelve-digit to thirteen-digit transition at original M=2^127-1.
    # N=M^12 uses twelve base-M digits; N=M^12+1 needs thirteen.
    # Expected ranks checked independently with arbitrary-precision integers.
    WIDE_TWELFTH=bi_mul(WIDE_ELEVENTH,M)
    STREAM_FIRST=bi_sub(M,"12"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWELFTH)
    EXPECTED_TWELFTH=bi_sub(WIDE_TWELFTH,WIDE_ELEVENTH)
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,bi_mul_small(WIDE_TENTH,2))
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,bi_mul_small(WIDE_NINTH,3))
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,bi_mul_small(WIDE_EIGHTH,4))
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,bi_mul_small(WIDE_SEVENTH,5))
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,bi_mul_small(WIDE_SIXTH,6))
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,bi_mul_small(WIDE_FIFTH,7))
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,bi_mul_small(WIDE_FOURTH,8))
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,bi_mul_small(WIDE_CUBE,9))
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,bi_mul_small(WIDE_SQUARE,10))
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,bi_mul_small(M,11))
    EXPECTED_TWELFTH=bi_sub(EXPECTED_TWELFTH,"12")
    expect_exact("wide original twelfth twelve-digit boundary", CHOSEN_RANK, EXPECTED_TWELFTH)

    WIDE_N=bi_add(WIDE_TWELFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twelfth+1 thirteen-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=bi_sub(WIDE_TWELFTH,bi_mul_small(WIDE_ELEVENTH,11))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_TENTH,10))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_NINTH,9))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_EIGHTH,8))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SEVENTH,7))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SIXTH,6))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FIFTH,5))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FOURTH,4))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_CUBE,3))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SQUARE,2))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(M,2))
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"13")
    expect_exact("wide original twelfth+1 thirteen-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_mul_small(WIDE_ELEVENTH,10)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_TENTH,9))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_NINTH,8))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_EIGHTH,7))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SEVENTH,6))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SIXTH,5))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FIFTH,4))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FOURTH,3))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_CUBE,2))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SQUARE,1))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,M)
    EXPECTED_WRAP=bi_sub(EXPECTED_WRAP,"11")
    expect_exact("wide original twelfth+1 thirteen-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Thirteen-digit to fourteen-digit transition at original M=2^127-1.
    # N=M^13 fits thirteen base-M digits; N=M^13+1 needs fourteen.
    # Four expected ranks independently checked with arbitrary-precision integers.
    WIDE_THIRTEENTH=bi_mul(WIDE_TWELFTH,M)
    STREAM_FIRST=bi_sub(M,"13"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTEENTH)
    EXPECTED_THIRTEENTH=bi_sub(WIDE_THIRTEENTH,WIDE_TWELFTH)
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(WIDE_ELEVENTH,2))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(WIDE_TENTH,3))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(WIDE_NINTH,4))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(WIDE_EIGHTH,5))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(WIDE_SEVENTH,6))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(WIDE_SIXTH,7))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(WIDE_FIFTH,8))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(WIDE_FOURTH,9))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(WIDE_CUBE,10))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(WIDE_SQUARE,11))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,bi_mul_small(M,12))
    EXPECTED_THIRTEENTH=bi_sub(EXPECTED_THIRTEENTH,"13")
    expect_exact("wide original thirteenth thirteen-digit boundary", CHOSEN_RANK, EXPECTED_THIRTEENTH)

    WIDE_N=bi_add(WIDE_THIRTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirteenth+1 fourteen-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=bi_sub(WIDE_THIRTEENTH,bi_mul_small(WIDE_TWELFTH,12))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_ELEVENTH,11))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_TENTH,10))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_NINTH,9))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_EIGHTH,8))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SEVENTH,7))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SIXTH,6))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FIFTH,5))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FOURTH,4))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_CUBE,3))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SQUARE,2))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(M,2))
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"14")
    expect_exact("wide original thirteenth+1 fourteen-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_mul_small(WIDE_TWELFTH,11)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_ELEVENTH,10))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_TENTH,9))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_NINTH,8))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_EIGHTH,7))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SEVENTH,6))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SIXTH,5))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FIFTH,4))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FOURTH,3))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_CUBE,2))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,WIDE_SQUARE)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,M)
    EXPECTED_WRAP=bi_sub(EXPECTED_WRAP,"12")
    expect_exact("wide original thirteenth+1 fourteen-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Fourteen-digit to fifteen-digit transition at original M=2^127-1.
    # N=M^14 fits fourteen base-M digits; N=M^14+1 needs fifteen.
    # Four ranks cross-checked with independent BigInt arithmetic.
    WIDE_FOURTEENTH=bi_mul(WIDE_THIRTEENTH,M)
    STREAM_FIRST=bi_sub(M,"14"); STREAM_STEP=1
    choose_rank_wide(WIDE_FOURTEENTH)
    EXPECTED_FOURTEENTH=bi_sub(WIDE_FOURTEENTH,WIDE_THIRTEENTH)
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_TWELFTH,2))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_ELEVENTH,3))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_TENTH,4))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_NINTH,5))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_EIGHTH,6))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_SEVENTH,7))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_SIXTH,8))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_FIFTH,9))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_FOURTH,10))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_CUBE,11))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(WIDE_SQUARE,12))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,bi_mul_small(M,13))
    EXPECTED_FOURTEENTH=bi_sub(EXPECTED_FOURTEENTH,"14")
    expect_exact("wide original fourteenth fourteen-digit boundary", CHOSEN_RANK, EXPECTED_FOURTEENTH)

    WIDE_N=bi_add(WIDE_FOURTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fourteenth+1 fifteen-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=bi_sub(WIDE_FOURTEENTH,bi_mul_small(WIDE_THIRTEENTH,13))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_TWELFTH,12))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_ELEVENTH,11))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_TENTH,10))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_NINTH,9))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_EIGHTH,8))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SEVENTH,7))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SIXTH,6))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FIFTH,5))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FOURTH,4))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_CUBE,3))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SQUARE,2))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(M,2))
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"15")
    expect_exact("wide original fourteenth+1 fifteen-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_mul_small(WIDE_THIRTEENTH,12)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_TWELFTH,11))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_ELEVENTH,10))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_TENTH,9))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_NINTH,8))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_EIGHTH,7))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SEVENTH,6))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SIXTH,5))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FIFTH,4))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FOURTH,3))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_CUBE,2))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SQUARE,1))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,M)
    EXPECTED_WRAP=bi_sub(EXPECTED_WRAP,"13")
    expect_exact("wide original fourteenth+1 fifteen-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Fifteen-digit to sixteen-digit transition, original M = 2^127 - 1.
    # Independently evaluated 4 bounded BigInt ranks; no production oracle changes.
    WIDE_FIFTEENTH=bi_mul(WIDE_FOURTEENTH,M)
    STREAM_FIRST=bi_sub(M,"15"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTEENTH)
    EXPECTED_FIFTEENTH=bi_sub(WIDE_FIFTEENTH,WIDE_FOURTEENTH)
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_THIRTEENTH,2))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_TWELFTH,3))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_ELEVENTH,4))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_TENTH,5))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_NINTH,6))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_EIGHTH,7))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_SEVENTH,8))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_SIXTH,9))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_FIFTH,10))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_FOURTH,11))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_CUBE,12))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(WIDE_SQUARE,13))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,bi_mul_small(M,14))
    EXPECTED_FIFTEENTH=bi_sub(EXPECTED_FIFTEENTH,"15")
    expect_exact("wide original fifteenth fifteen-digit boundary", CHOSEN_RANK, EXPECTED_FIFTEENTH)
    WIDE_N=bi_add(WIDE_FIFTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifteenth+1 sixteen-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=bi_sub(WIDE_FIFTEENTH,bi_mul_small(WIDE_FOURTEENTH,14))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_THIRTEENTH,13))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_TWELFTH,12))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_ELEVENTH,11))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_TENTH,10))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_NINTH,9))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_EIGHTH,8))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SEVENTH,7))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SIXTH,6))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FIFTH,5))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_FOURTH,4))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_CUBE,3))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(WIDE_SQUARE,2))
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(M,2))
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"16")
    expect_exact("wide original fifteenth+1 sixteen-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_mul_small(WIDE_FOURTEENTH,13)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_THIRTEENTH,12))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_TWELFTH,11))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_ELEVENTH,10))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_TENTH,9))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_NINTH,8))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_EIGHTH,7))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SEVENTH,6))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_SIXTH,5))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FIFTH,4))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_FOURTH,3))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(WIDE_CUBE,2))
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,WIDE_SQUARE)
    EXPECTED_WRAP=bi_add(EXPECTED_WRAP,M)
    EXPECTED_WRAP=bi_sub(EXPECTED_WRAP,"14")
    expect_exact("wide original fifteenth+1 sixteen-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Sixteen-digit to seventeen-digit transition at original M=2^127-1.
    # All four expected ranks independently checked with direct 127-bit BigInt
    # positional expansion: boundary, rejection, backward, and forward wrap.
    WIDE_SIXTEENTH=bi_mul(WIDE_FIFTEENTH,M)
    STREAM_FIRST=bi_sub(M,"16"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTEENTH)
    EXPECTED_SIXTEENTH=WIDE_SIXTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<16;QA_I++) {
        EXPECTED_SIXTEENTH=bi_sub(EXPECTED_SIXTEENTH,bi_mul_small(QA_POWER,16-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixteenth sixteen-digit boundary", CHOSEN_RANK, EXPECTED_SIXTEENTH)

    WIDE_N=bi_add(WIDE_SIXTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixteenth+1 seventeen-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<16;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"17")
    expect_exact("wide original sixteenth+1 seventeen-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"15")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<16;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixteenth+1 seventeen-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Seventeen-digit to eighteen-digit transition at original M=2^127-1.
    # Independent direct BigInt positional checks: 4/4 agree with these
    # expected ranks; production oracle and previous test cases are unchanged.
    WIDE_SEVENTEENTH=bi_mul(WIDE_SIXTEENTH,M)
    STREAM_FIRST=bi_sub(M,"17"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTEENTH)
    EXPECTED_SEVENTEENTH=WIDE_SEVENTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<17;QA_I++) {
        EXPECTED_SEVENTEENTH=bi_sub(EXPECTED_SEVENTEENTH,bi_mul_small(QA_POWER,17-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventeenth seventeen-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTEENTH)

    WIDE_N=bi_add(WIDE_SEVENTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventeenth+1 eighteen-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<17;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"18")
    expect_exact("wide original seventeenth+1 eighteen-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"16")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<17;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventeenth+1 eighteen-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Eighteen-digit to nineteen-digit transition at original M=2^127-1.
    # Four independently verified 127-bit BigInt positional ranks:
    # boundary, forward rejection, backward acceptance, forward wrap.
    WIDE_EIGHTEENTH=bi_mul(WIDE_SEVENTEENTH,M)
    STREAM_FIRST=bi_sub(M,"18"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTEENTH)
    EXPECTED_EIGHTEENTH=WIDE_EIGHTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<18;QA_I++) {
        EXPECTED_EIGHTEENTH=bi_sub(EXPECTED_EIGHTEENTH,bi_mul_small(QA_POWER,18-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighteenth eighteen-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTEENTH)

    WIDE_N=bi_add(WIDE_EIGHTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighteenth+1 nineteen-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<18;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"19")
    expect_exact("wide original eighteenth+1 nineteen-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"17")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<18;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighteenth+1 nineteen-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Nineteen-digit to twenty-digit transition at original M=2^127-1.
    # Independent positional BigInt witnesses: boundary, forward rejection,
    # backward acceptance, and forward wrap (4/4 verified before commit).
    WIDE_NINETEENTH=bi_mul(WIDE_EIGHTEENTH,M)
    STREAM_FIRST=bi_sub(M,"19"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETEENTH)
    EXPECTED_NINETEENTH=WIDE_NINETEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<19;QA_I++) {
        EXPECTED_NINETEENTH=bi_sub(EXPECTED_NINETEENTH,bi_mul_small(QA_POWER,19-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original nineteenth nineteen-digit boundary", CHOSEN_RANK, EXPECTED_NINETEENTH)

    WIDE_N=bi_add(WIDE_NINETEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original nineteenth+1 twenty-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<19;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"20")
    expect_exact("wide original nineteenth+1 twenty-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"18")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<19;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original nineteenth+1 twenty-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Twenty-digit to twenty-one-digit transition at original M=2^127-1.
    # All four ranks cross-checked with independent direct BigInt positional oracle.
    WIDE_TWENTIETH=bi_mul(WIDE_NINETEENTH,M)
    STREAM_FIRST=bi_sub(M,"20"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTIETH)
    EXPECTED_TWENTIETH=WIDE_TWENTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<20;QA_I++) {
        EXPECTED_TWENTIETH=bi_sub(EXPECTED_TWENTIETH,bi_mul_small(QA_POWER,20-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twentieth twenty-digit boundary", CHOSEN_RANK, EXPECTED_TWENTIETH)

    WIDE_N=bi_add(WIDE_TWENTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twentieth+1 twenty-one-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_TWENTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<20;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"21")
    expect_exact("wide original twentieth+1 twenty-one-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"19")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<20;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twentieth+1 twenty-one-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Twenty-one-digit to twenty-two-digit transition, M = 2^127 - 1.
    # Four independent 127-bit BigInt positional witnesses verified before edit:
    # boundary, forward rejection, backward acceptance, and forward wrap.
    WIDE_TWENTY_FIRST=bi_mul(WIDE_TWENTIETH,M)
    STREAM_FIRST=bi_sub(M,"21"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_FIRST)
    EXPECTED_TWENTY_FIRST=WIDE_TWENTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<21;QA_I++) {
        EXPECTED_TWENTY_FIRST=bi_sub(EXPECTED_TWENTY_FIRST,bi_mul_small(QA_POWER,21-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-first twenty-one-digit boundary", CHOSEN_RANK, EXPECTED_TWENTY_FIRST)

    WIDE_N=bi_add(WIDE_TWENTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twenty-first+1 twenty-two-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_TWENTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<21;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"22")
    expect_exact("wide original twenty-first+1 twenty-two-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"20")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<21;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-first+1 twenty-two-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Twenty-two-digit to twenty-three-digit transition at original M=2^127-1.
    # Independently checked direct BigInt witnesses (4/4):
    # boundary, forward rejection, backward acceptance, and forward wrap.
    WIDE_TWENTY_SECOND=bi_mul(WIDE_TWENTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"22"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_SECOND)
    EXPECTED_TWENTY_SECOND=WIDE_TWENTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<22;QA_I++) {
        EXPECTED_TWENTY_SECOND=bi_sub(EXPECTED_TWENTY_SECOND,bi_mul_small(QA_POWER,22-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-second twenty-two-digit boundary", CHOSEN_RANK, EXPECTED_TWENTY_SECOND)

    WIDE_N=bi_add(WIDE_TWENTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twenty-second+1 twenty-three-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_TWENTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<22;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"23")
    expect_exact("wide original twenty-second+1 twenty-three-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"21")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<22;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-second+1 twenty-three-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Twenty-three-digit to twenty-four-digit transition at original M=2^127-1.
    # Four independent direct positional BigInt witnesses (4/4):
    # boundary, forward rejection, backward acceptance, and forward wrap.
    WIDE_TWENTY_THIRD=bi_mul(WIDE_TWENTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"23"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_THIRD)
    EXPECTED_TWENTY_THIRD=WIDE_TWENTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<23;QA_I++) {
        EXPECTED_TWENTY_THIRD=bi_sub(EXPECTED_TWENTY_THIRD,bi_mul_small(QA_POWER,23-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-third twenty-three-digit boundary", CHOSEN_RANK, EXPECTED_TWENTY_THIRD)

    WIDE_N=bi_add(WIDE_TWENTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twenty-third+1 twenty-four-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_TWENTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<23;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"24")
    expect_exact("wide original twenty-third+1 twenty-four-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"22")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<23;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-third+1 twenty-four-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Twenty-four-digit to twenty-five-digit transition at original M=2^127-1.
    # Four results cross-checked against independent direct positional BigInt oracle.
    WIDE_TWENTY_FOURTH=bi_mul(WIDE_TWENTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"24"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_FOURTH)
    EXPECTED_TWENTY_FOURTH=WIDE_TWENTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<24;QA_I++) {
        EXPECTED_TWENTY_FOURTH=bi_sub(EXPECTED_TWENTY_FOURTH,bi_mul_small(QA_POWER,24-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-fourth twenty-four-digit boundary", CHOSEN_RANK, EXPECTED_TWENTY_FOURTH)

    WIDE_N=bi_add(WIDE_TWENTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twenty-fourth+1 twenty-five-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_TWENTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<24;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"25")
    expect_exact("wide original twenty-fourth+1 twenty-five-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"23")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<24;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-fourth+1 twenty-five-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Twenty-five-digit to twenty-six-digit transition, M = 2^127 - 1.
    # Independent direct positional BigInt witnesses (4/4 verified):
    # boundary, forward rejection, backward acceptance, forward wrap.
    WIDE_TWENTY_FIFTH=bi_mul(WIDE_TWENTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"25"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_FIFTH)
    EXPECTED_TWENTY_FIFTH=WIDE_TWENTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<25;QA_I++) {
        EXPECTED_TWENTY_FIFTH=bi_sub(EXPECTED_TWENTY_FIFTH,bi_mul_small(QA_POWER,25-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-fifth twenty-five-digit boundary", CHOSEN_RANK, EXPECTED_TWENTY_FIFTH)

    WIDE_N=bi_add(WIDE_TWENTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twenty-fifth+1 twenty-six-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_TWENTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<25;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"26")
    expect_exact("wide original twenty-fifth+1 twenty-six-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"24")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<25;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-fifth+1 twenty-six-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Twenty-six-digit to twenty-seven-digit transition, M = 2^127 - 1.
    # Independently checked direct positional BigInt witnesses (4/4):
    # 995-digit boundary, forward rejection, 995-digit backward
    # acceptance, and 958-digit forward wrap (27 digit draws).
    WIDE_TWENTY_SIXTH=bi_mul(WIDE_TWENTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"26"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_SIXTH)
    EXPECTED_TWENTY_SIXTH=WIDE_TWENTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<26;QA_I++) {
        EXPECTED_TWENTY_SIXTH=bi_sub(EXPECTED_TWENTY_SIXTH,bi_mul_small(QA_POWER,26-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-sixth twenty-six-digit boundary", CHOSEN_RANK, EXPECTED_TWENTY_SIXTH)

    WIDE_N=bi_add(WIDE_TWENTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twenty-sixth+1 twenty-seven-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_TWENTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<26;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"27")
    expect_exact("wide original twenty-sixth+1 twenty-seven-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"25")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<26;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-sixth+1 twenty-seven-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Twenty-seven-digit to twenty-eight-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt preflight: 4/4 witnesses verified.
    # Boundary and backward acceptance are 1033 decimal digits; wrap is 996.
    WIDE_TWENTY_SEVENTH=bi_mul(WIDE_TWENTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"27"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_SEVENTH)
    EXPECTED_TWENTY_SEVENTH=WIDE_TWENTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<27;QA_I++) {
        EXPECTED_TWENTY_SEVENTH=bi_sub(EXPECTED_TWENTY_SEVENTH,bi_mul_small(QA_POWER,27-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-seventh twenty-seven-digit boundary", CHOSEN_RANK, EXPECTED_TWENTY_SEVENTH)

    WIDE_N=bi_add(WIDE_TWENTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twenty-seventh+1 twenty-eight-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_TWENTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<27;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"28")
    expect_exact("wide original twenty-seventh+1 twenty-eight-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"26")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<27;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-seventh+1 twenty-eight-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Twenty-eight-digit to twenty-nine-digit transition, M = 2^127 - 1.
    # Independently checked direct positional BigInt witnesses (4/4):
    # boundary/backward acceptance 1071 decimal digits; wrap 1034.
    WIDE_TWENTY_EIGHTH=bi_mul(WIDE_TWENTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"28"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_EIGHTH)
    EXPECTED_TWENTY_EIGHTH=WIDE_TWENTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<28;QA_I++) {
        EXPECTED_TWENTY_EIGHTH=bi_sub(EXPECTED_TWENTY_EIGHTH,bi_mul_small(QA_POWER,28-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-eighth twenty-eight-digit boundary", CHOSEN_RANK, EXPECTED_TWENTY_EIGHTH)

    WIDE_N=bi_add(WIDE_TWENTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twenty-eighth+1 twenty-nine-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_TWENTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<28;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"29")
    expect_exact("wide original twenty-eighth+1 twenty-nine-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"27")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<28;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-eighth+1 twenty-nine-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Twenty-nine-digit to thirty-digit transition, M = 2^127 - 1.
    # Four independently checked direct positional BigInt witnesses (4/4):
    # boundary/backward acceptance 1109 decimal digits; forward wrap 1072.
    WIDE_TWENTY_NINTH=bi_mul(WIDE_TWENTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"29"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_NINTH)
    EXPECTED_TWENTY_NINTH=WIDE_TWENTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<29;QA_I++) {
        EXPECTED_TWENTY_NINTH=bi_sub(EXPECTED_TWENTY_NINTH,bi_mul_small(QA_POWER,29-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-ninth twenty-nine-digit boundary", CHOSEN_RANK, EXPECTED_TWENTY_NINTH)

    WIDE_N=bi_add(WIDE_TWENTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original twenty-ninth+1 thirty-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_TWENTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<29;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"30")
    expect_exact("wide original twenty-ninth+1 thirty-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"28")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<29;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original twenty-ninth+1 thirty-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)



    # Thirty-digit to thirty-one-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt oracle checked 4/4:
    # boundary/backward acceptance 1147 decimal digits; forward wrap 1111.
    WIDE_THIRTIETH=bi_mul(WIDE_TWENTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"30"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTIETH)
    EXPECTED_THIRTIETH=WIDE_THIRTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<30;QA_I++) {
        EXPECTED_THIRTIETH=bi_sub(EXPECTED_THIRTIETH,bi_mul_small(QA_POWER,30-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirtieth thirty-digit boundary", CHOSEN_RANK, EXPECTED_THIRTIETH)

    WIDE_N=bi_add(WIDE_THIRTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirtieth+1 thirty-one-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_THIRTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<30;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"31")
    expect_exact("wide original thirtieth+1 thirty-one-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"29")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<30;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirtieth+1 thirty-one-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Thirty-one-digit to thirty-two-digit transition, M = 2^127 - 1.
    # Independently checked direct-positional BigInt witnesses (4/4):
    # boundary and backward acceptance 1186 digits; forward wrap 1149.
    WIDE_THIRTY_FIRST=bi_mul(WIDE_THIRTIETH,M)
    STREAM_FIRST=bi_sub(M,"31"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_FIRST)
    EXPECTED_THIRTY_FIRST=WIDE_THIRTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<31;QA_I++) {
        EXPECTED_THIRTY_FIRST=bi_sub(EXPECTED_THIRTY_FIRST,bi_mul_small(QA_POWER,31-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-first thirty-one-digit boundary", CHOSEN_RANK, EXPECTED_THIRTY_FIRST)

    WIDE_N=bi_add(WIDE_THIRTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirty-first+1 thirty-two-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_THIRTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<31;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"32")
    expect_exact("wide original thirty-first+1 thirty-two-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"30")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<31;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-first+1 thirty-two-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Thirty-two-digit to thirty-three-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses (4/4):
    # boundary/backward acceptance 1224 decimal digits; wrap 1187.
    WIDE_THIRTY_SECOND=bi_mul(WIDE_THIRTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"32"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_SECOND)
    EXPECTED_THIRTY_SECOND=WIDE_THIRTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<32;QA_I++) {
        EXPECTED_THIRTY_SECOND=bi_sub(EXPECTED_THIRTY_SECOND,bi_mul_small(QA_POWER,32-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-second thirty-two-digit boundary", CHOSEN_RANK, EXPECTED_THIRTY_SECOND)

    WIDE_N=bi_add(WIDE_THIRTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirty-second+1 thirty-three-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_THIRTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<32;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"33")
    expect_exact("wide original thirty-second+1 thirty-three-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"31")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<32;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-second+1 thirty-three-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Thirty-three-digit to thirty-four-digit transition, M = 2^127 - 1.
    # Direct positional BigInt oracle independently verified 4/4:
    # boundary/backward acceptance 1262 decimal digits; forward wrap 1225.
    WIDE_THIRTY_THIRD=bi_mul(WIDE_THIRTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"33"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_THIRD)
    EXPECTED_THIRTY_THIRD=WIDE_THIRTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<33;QA_I++) {
        EXPECTED_THIRTY_THIRD=bi_sub(EXPECTED_THIRTY_THIRD,bi_mul_small(QA_POWER,33-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-third thirty-three-digit boundary", CHOSEN_RANK, EXPECTED_THIRTY_THIRD)

    WIDE_N=bi_add(WIDE_THIRTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirty-third+1 thirty-four-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_THIRTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<33;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"34")
    expect_exact("wide original thirty-third+1 thirty-four-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"32")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<33;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-third+1 thirty-four-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Thirty-four-digit to thirty-five-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1300 decimal digits; forward wrap 1264.
    WIDE_THIRTY_FOURTH=bi_mul(WIDE_THIRTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"34"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_FOURTH)
    EXPECTED_THIRTY_FOURTH=WIDE_THIRTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<34;QA_I++) {
        EXPECTED_THIRTY_FOURTH=bi_sub(EXPECTED_THIRTY_FOURTH,bi_mul_small(QA_POWER,34-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-fourth thirty-four-digit boundary", CHOSEN_RANK, EXPECTED_THIRTY_FOURTH)

    WIDE_N=bi_add(WIDE_THIRTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirty-fourth+1 thirty-five-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_THIRTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<34;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"35")
    expect_exact("wide original thirty-fourth+1 thirty-five-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"33")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<34;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-fourth+1 thirty-five-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Thirty-five-digit to thirty-six-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1339 decimal digits; forward wrap 1302.
    WIDE_THIRTY_FIFTH=bi_mul(WIDE_THIRTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"35"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_FIFTH)
    EXPECTED_THIRTY_FIFTH=WIDE_THIRTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<35;QA_I++) {
        EXPECTED_THIRTY_FIFTH=bi_sub(EXPECTED_THIRTY_FIFTH,bi_mul_small(QA_POWER,35-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-fifth thirty-five-digit boundary", CHOSEN_RANK, EXPECTED_THIRTY_FIFTH)

    WIDE_N=bi_add(WIDE_THIRTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirty-fifth+1 thirty-six-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_THIRTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<35;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"36")
    expect_exact("wide original thirty-fifth+1 thirty-six-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"34")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<35;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-fifth+1 thirty-six-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Thirty-six-digit to thirty-seven-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1377 decimal digits; forward wrap 1340.
    WIDE_THIRTY_SIXTH=bi_mul(WIDE_THIRTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"36"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_SIXTH)
    EXPECTED_THIRTY_SIXTH=WIDE_THIRTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<36;QA_I++) {
        EXPECTED_THIRTY_SIXTH=bi_sub(EXPECTED_THIRTY_SIXTH,bi_mul_small(QA_POWER,36-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-sixth thirty-six-digit boundary", CHOSEN_RANK, EXPECTED_THIRTY_SIXTH)

    WIDE_N=bi_add(WIDE_THIRTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirty-sixth+1 thirty-seven-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_THIRTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<36;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"37")
    expect_exact("wide original thirty-sixth+1 thirty-seven-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"35")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<36;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-sixth+1 thirty-seven-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Thirty-seven-digit to thirty-eight-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1415 decimal digits; forward wrap 1378.
    WIDE_THIRTY_SEVENTH=bi_mul(WIDE_THIRTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"37"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_SEVENTH)
    EXPECTED_THIRTY_SEVENTH=WIDE_THIRTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<37;QA_I++) {
        EXPECTED_THIRTY_SEVENTH=bi_sub(EXPECTED_THIRTY_SEVENTH,bi_mul_small(QA_POWER,37-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-seventh thirty-seven-digit boundary", CHOSEN_RANK, EXPECTED_THIRTY_SEVENTH)

    WIDE_N=bi_add(WIDE_THIRTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirty-seventh+1 thirty-eight-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_THIRTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<37;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"38")
    expect_exact("wide original thirty-seventh+1 thirty-eight-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"36")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<37;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-seventh+1 thirty-eight-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Thirty-eight-digit to thirty-nine-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1453 decimal digits; forward wrap 1417.
    WIDE_THIRTY_EIGHTH=bi_mul(WIDE_THIRTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"38"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_EIGHTH)
    EXPECTED_THIRTY_EIGHTH=WIDE_THIRTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<38;QA_I++) {
        EXPECTED_THIRTY_EIGHTH=bi_sub(EXPECTED_THIRTY_EIGHTH,bi_mul_small(QA_POWER,38-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-eighth thirty-eight-digit boundary", CHOSEN_RANK, EXPECTED_THIRTY_EIGHTH)

    WIDE_N=bi_add(WIDE_THIRTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirty-eighth+1 thirty-nine-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_THIRTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<38;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"39")
    expect_exact("wide original thirty-eighth+1 thirty-nine-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"37")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<38;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-eighth+1 thirty-nine-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Thirty-nine-digit to forty-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1492 decimal digits; forward wrap 1455.
    WIDE_THIRTY_NINTH=bi_mul(WIDE_THIRTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"39"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_NINTH)
    EXPECTED_THIRTY_NINTH=WIDE_THIRTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<39;QA_I++) {
        EXPECTED_THIRTY_NINTH=bi_sub(EXPECTED_THIRTY_NINTH,bi_mul_small(QA_POWER,39-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-ninth thirty-nine-digit boundary", CHOSEN_RANK, EXPECTED_THIRTY_NINTH)

    WIDE_N=bi_add(WIDE_THIRTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original thirty-ninth+1 forty-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_THIRTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<39;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"40")
    expect_exact("wide original thirty-ninth+1 forty-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"38")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<39;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original thirty-ninth+1 forty-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Forty-digit to forty-one-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1530 decimal digits; forward wrap 1493.
    WIDE_FORTIETH=bi_mul(WIDE_THIRTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"40"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTIETH)
    EXPECTED_FORTIETH=WIDE_FORTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<40;QA_I++) {
        EXPECTED_FORTIETH=bi_sub(EXPECTED_FORTIETH,bi_mul_small(QA_POWER,40-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fortieth forty-digit boundary", CHOSEN_RANK, EXPECTED_FORTIETH)

    WIDE_N=bi_add(WIDE_FORTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fortieth+1 forty-one-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FORTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<40;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"41")
    expect_exact("wide original fortieth+1 forty-one-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"39")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<40;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fortieth+1 forty-one-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Forty-one-digit to forty-two-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1568 decimal digits; forward wrap 1531.
    WIDE_FORTY_FIRST=bi_mul(WIDE_FORTIETH,M)
    STREAM_FIRST=bi_sub(M,"41"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_FIRST)
    EXPECTED_FORTY_FIRST=WIDE_FORTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<41;QA_I++) {
        EXPECTED_FORTY_FIRST=bi_sub(EXPECTED_FORTY_FIRST,bi_mul_small(QA_POWER,41-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-first forty-one-digit boundary", CHOSEN_RANK, EXPECTED_FORTY_FIRST)

    WIDE_N=bi_add(WIDE_FORTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original forty-first+1 forty-two-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FORTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<41;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"42")
    expect_exact("wide original forty-first+1 forty-two-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"40")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<41;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-first+1 forty-two-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Forty-two-digit to forty-three-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1606 decimal digits; forward wrap 1570.
    WIDE_FORTY_SECOND=bi_mul(WIDE_FORTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"42"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_SECOND)
    EXPECTED_FORTY_SECOND=WIDE_FORTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<42;QA_I++) {
        EXPECTED_FORTY_SECOND=bi_sub(EXPECTED_FORTY_SECOND,bi_mul_small(QA_POWER,42-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-second forty-two-digit boundary", CHOSEN_RANK, EXPECTED_FORTY_SECOND)

    WIDE_N=bi_add(WIDE_FORTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original forty-second+1 forty-three-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FORTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<42;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"43")
    expect_exact("wide original forty-second+1 forty-three-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"41")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<42;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-second+1 forty-three-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Forty-three-digit to forty-four-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1644 decimal digits; forward wrap 1608.
    WIDE_FORTY_THIRD=bi_mul(WIDE_FORTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"43"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_THIRD)
    EXPECTED_FORTY_THIRD=WIDE_FORTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<43;QA_I++) {
        EXPECTED_FORTY_THIRD=bi_sub(EXPECTED_FORTY_THIRD,bi_mul_small(QA_POWER,43-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-third forty-three-digit boundary", CHOSEN_RANK, EXPECTED_FORTY_THIRD)

    WIDE_N=bi_add(WIDE_FORTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original forty-third+1 forty-four-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FORTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<43;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"44")
    expect_exact("wide original forty-third+1 forty-four-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"42")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<43;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-third+1 forty-four-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Forty-four-digit to forty-five-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1683 decimal digits; forward wrap 1646.
    WIDE_FORTY_FOURTH=bi_mul(WIDE_FORTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"44"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_FOURTH)
    EXPECTED_FORTY_FOURTH=WIDE_FORTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<44;QA_I++) {
        EXPECTED_FORTY_FOURTH=bi_sub(EXPECTED_FORTY_FOURTH,bi_mul_small(QA_POWER,44-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-fourth forty-four-digit boundary", CHOSEN_RANK, EXPECTED_FORTY_FOURTH)

    WIDE_N=bi_add(WIDE_FORTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original forty-fourth+1 forty-five-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FORTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<44;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"45")
    expect_exact("wide original forty-fourth+1 forty-five-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"43")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<44;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-fourth+1 forty-five-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Forty-five-digit to forty-six-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1721 decimal digits; forward wrap 1684.
    WIDE_FORTY_FIFTH=bi_mul(WIDE_FORTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"45"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_FIFTH)
    EXPECTED_FORTY_FIFTH=WIDE_FORTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<45;QA_I++) {
        EXPECTED_FORTY_FIFTH=bi_sub(EXPECTED_FORTY_FIFTH,bi_mul_small(QA_POWER,45-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-fifth forty-five-digit boundary", CHOSEN_RANK, EXPECTED_FORTY_FIFTH)

    WIDE_N=bi_add(WIDE_FORTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original forty-fifth+1 forty-six-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FORTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<45;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"46")
    expect_exact("wide original forty-fifth+1 forty-six-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"44")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<45;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-fifth+1 forty-six-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)



    # Forty-six-digit to forty-seven-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1759 decimal digits; forward wrap 1723.
    WIDE_FORTY_SIXTH=bi_mul(WIDE_FORTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"46"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_SIXTH)
    EXPECTED_FORTY_SIXTH=WIDE_FORTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<46;QA_I++) {
        EXPECTED_FORTY_SIXTH=bi_sub(EXPECTED_FORTY_SIXTH,bi_mul_small(QA_POWER,46-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-sixth forty-six-digit boundary", CHOSEN_RANK, EXPECTED_FORTY_SIXTH)

    WIDE_N=bi_add(WIDE_FORTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original forty-sixth+1 forty-seven-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FORTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<46;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"47")
    expect_exact("wide original forty-sixth+1 forty-seven-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"45")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<46;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-sixth+1 forty-seven-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)



    # Forty-seven-digit to forty-eight-digit transition, M = 2^127 - 1.
    # Independently verified direct-positional BigInt witnesses 4/4:
    # boundary/backward 1797 decimal digits; forward wrap 1761.
    WIDE_FORTY_SEVENTH=bi_mul(WIDE_FORTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"47"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_SEVENTH)
    EXPECTED_FORTY_SEVENTH=WIDE_FORTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<47;QA_I++) {
        EXPECTED_FORTY_SEVENTH=bi_sub(EXPECTED_FORTY_SEVENTH,bi_mul_small(QA_POWER,47-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-seventh forty-seven-digit boundary", CHOSEN_RANK, EXPECTED_FORTY_SEVENTH)

    WIDE_N=bi_add(WIDE_FORTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original forty-seventh+1 forty-eight-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FORTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<47;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"48")
    expect_exact("wide original forty-seventh+1 forty-eight-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"46")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<47;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-seventh+1 forty-eight-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Forty-eight-digit to forty-nine-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 1836 decimal digits; forward wrap 1799.
    WIDE_FORTY_EIGHTH=bi_mul(WIDE_FORTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"48"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_EIGHTH)
    EXPECTED_FORTY_EIGHTH=WIDE_FORTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<48;QA_I++) {
        EXPECTED_FORTY_EIGHTH=bi_sub(EXPECTED_FORTY_EIGHTH,bi_mul_small(QA_POWER,48-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-eighth forty-eight-digit boundary", CHOSEN_RANK, EXPECTED_FORTY_EIGHTH)

    WIDE_N=bi_add(WIDE_FORTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original forty-eighth+1 forty-nine-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FORTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<48;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"49")
    expect_exact("wide original forty-eighth+1 forty-nine-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"47")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<48;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-eighth+1 forty-nine-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Forty-nine-digit to fifty-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses checked 4/4:
    # boundary/backward acceptance 1874 decimal digits; forward wrap 1837.
    WIDE_FORTY_NINTH=bi_mul(WIDE_FORTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"49"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_NINTH)
    EXPECTED_FORTY_NINTH=WIDE_FORTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<49;QA_I++) {
        EXPECTED_FORTY_NINTH=bi_sub(EXPECTED_FORTY_NINTH,bi_mul_small(QA_POWER,49-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-ninth forty-nine-digit boundary", CHOSEN_RANK, EXPECTED_FORTY_NINTH)

    WIDE_N=bi_add(WIDE_FORTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original forty-ninth+1 fifty-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FORTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<49;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"50")
    expect_exact("wide original forty-ninth+1 fifty-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"48")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<49;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original forty-ninth+1 fifty-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Fifty-digit to fifty-one-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses 4/4:
    # boundary/backward 1912 decimal digits; rejection rank 1; wrap 1875.
    WIDE_FIFTIETH=bi_mul(WIDE_FORTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"50"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTIETH)
    EXPECTED_FIFTIETH=WIDE_FIFTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<50;QA_I++) {
        EXPECTED_FIFTIETH=bi_sub(EXPECTED_FIFTIETH,bi_mul_small(QA_POWER,50-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fiftieth fifty-digit boundary", CHOSEN_RANK, EXPECTED_FIFTIETH)

    WIDE_N=bi_add(WIDE_FIFTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fiftieth+1 fifty-one-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FIFTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<50;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"51")
    expect_exact("wide original fiftieth+1 fifty-one-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"49")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<50;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fiftieth+1 fifty-one-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Fifty-one-digit to fifty-two-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses 4/4:
    # boundary/backward 1950 decimal digits; rejection rank 1; wrap 1914.
    WIDE_FIFTY_FIRST=bi_mul(WIDE_FIFTIETH,M)
    STREAM_FIRST=bi_sub(M,"51"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_FIRST)
    EXPECTED_FIFTY_FIRST=WIDE_FIFTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<51;QA_I++) {
        EXPECTED_FIFTY_FIRST=bi_sub(EXPECTED_FIFTY_FIRST,bi_mul_small(QA_POWER,51-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-first fifty-one-digit boundary", CHOSEN_RANK, EXPECTED_FIFTY_FIRST)

    WIDE_N=bi_add(WIDE_FIFTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifty-first+1 fifty-two-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FIFTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<51;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"52")
    expect_exact("wide original fifty-first+1 fifty-two-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"50")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<51;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-first+1 fifty-two-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Fifty-two-digit to fifty-three-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 1989 decimal digits; rejection rank 1; wrap 1952.
    WIDE_FIFTY_SECOND=bi_mul(WIDE_FIFTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"52"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_SECOND)
    EXPECTED_FIFTY_SECOND=WIDE_FIFTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<52;QA_I++) {
        EXPECTED_FIFTY_SECOND=bi_sub(EXPECTED_FIFTY_SECOND,bi_mul_small(QA_POWER,52-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-second fifty-two-digit boundary", CHOSEN_RANK, EXPECTED_FIFTY_SECOND)

    WIDE_N=bi_add(WIDE_FIFTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifty-second+1 fifty-three-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FIFTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<52;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"53")
    expect_exact("wide original fifty-second+1 fifty-three-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"51")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<52;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-second+1 fifty-three-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Fifty-three-digit to fifty-four-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2027 decimal digits; rejection rank 1; wrap 1990.
    WIDE_FIFTY_THIRD=bi_mul(WIDE_FIFTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"53"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_THIRD)
    EXPECTED_FIFTY_THIRD=WIDE_FIFTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<53;QA_I++) {
        EXPECTED_FIFTY_THIRD=bi_sub(EXPECTED_FIFTY_THIRD,bi_mul_small(QA_POWER,53-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-third fifty-three-digit boundary", CHOSEN_RANK, EXPECTED_FIFTY_THIRD)

    WIDE_N=bi_add(WIDE_FIFTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifty-third+1 fifty-four-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FIFTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<53;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"54")
    expect_exact("wide original fifty-third+1 fifty-four-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"52")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<53;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-third+1 fifty-four-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Fifty-four-digit to fifty-five-digit transition, M = 2^127 - 1.
    # Independent positional BigInt witnesses verified 4/4:
    # boundary/backward 2065 decimal digits; rejection rank 1; wrap 2028.
    WIDE_FIFTY_FOURTH=bi_mul(WIDE_FIFTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"54"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_FOURTH)
    EXPECTED_FIFTY_FOURTH=WIDE_FIFTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<54;QA_I++) {
        EXPECTED_FIFTY_FOURTH=bi_sub(EXPECTED_FIFTY_FOURTH,bi_mul_small(QA_POWER,54-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-fourth fifty-four-digit boundary", CHOSEN_RANK, EXPECTED_FIFTY_FOURTH)

    WIDE_N=bi_add(WIDE_FIFTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifty-fourth+1 fifty-five-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FIFTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<54;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"55")
    expect_exact("wide original fifty-fourth+1 fifty-five-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"53")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<54;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-fourth+1 fifty-five-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Fifty-five-digit to fifty-six-digit transition, M = 2^127 - 1.
    # Independent positional BigInt witnesses verified 4/4:
    # boundary/backward 2103 decimal digits; rejection rank 1; wrap 2067.
    WIDE_FIFTY_FIFTH=bi_mul(WIDE_FIFTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"55"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_FIFTH)
    EXPECTED_FIFTY_FIFTH=WIDE_FIFTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<55;QA_I++) {
        EXPECTED_FIFTY_FIFTH=bi_sub(EXPECTED_FIFTY_FIFTH,bi_mul_small(QA_POWER,55-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-fifth fifty-five-digit boundary", CHOSEN_RANK, EXPECTED_FIFTY_FIFTH)

    WIDE_N=bi_add(WIDE_FIFTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifty-fifth+1 fifty-six-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FIFTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<55;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"56")
    expect_exact("wide original fifty-fifth+1 fifty-six-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"54")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<55;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-fifth+1 fifty-six-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Fifty-six-digit to fifty-seven-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2141 decimal digits; rejection rank 1; wrap 2105.
    WIDE_FIFTY_SIXTH=bi_mul(WIDE_FIFTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"56"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_SIXTH)
    EXPECTED_FIFTY_SIXTH=WIDE_FIFTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<56;QA_I++) {
        EXPECTED_FIFTY_SIXTH=bi_sub(EXPECTED_FIFTY_SIXTH,bi_mul_small(QA_POWER,56-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-sixth fifty-six-digit boundary", CHOSEN_RANK, EXPECTED_FIFTY_SIXTH)

    WIDE_N=bi_add(WIDE_FIFTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifty-sixth+1 fifty-seven-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FIFTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<56;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"57")
    expect_exact("wide original fifty-sixth+1 fifty-seven-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"55")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<56;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-sixth+1 fifty-seven-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Fifty-seven-digit to fifty-eight-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2180 decimal digits; rejection rank 1; wrap 2143.
    WIDE_FIFTY_SEVENTH=bi_mul(WIDE_FIFTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"57"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_SEVENTH)
    EXPECTED_FIFTY_SEVENTH=WIDE_FIFTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<57;QA_I++) {
        EXPECTED_FIFTY_SEVENTH=bi_sub(EXPECTED_FIFTY_SEVENTH,bi_mul_small(QA_POWER,57-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-seventh fifty-seven-digit boundary", CHOSEN_RANK, EXPECTED_FIFTY_SEVENTH)

    WIDE_N=bi_add(WIDE_FIFTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifty-seventh+1 fifty-eight-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FIFTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<57;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"58")
    expect_exact("wide original fifty-seventh+1 fifty-eight-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"56")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<57;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-seventh+1 fifty-eight-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)



    # Fifty-eight-digit to fifty-nine-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2218 decimal digits; rejection rank 1; wrap 2181.
    WIDE_FIFTY_EIGHTH=bi_mul(WIDE_FIFTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"58"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_EIGHTH)
    EXPECTED_FIFTY_EIGHTH=WIDE_FIFTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<58;QA_I++) {
        EXPECTED_FIFTY_EIGHTH=bi_sub(EXPECTED_FIFTY_EIGHTH,bi_mul_small(QA_POWER,58-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-eighth fifty-eight-digit boundary", CHOSEN_RANK, EXPECTED_FIFTY_EIGHTH)

    WIDE_N=bi_add(WIDE_FIFTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifty-eighth+1 fifty-nine-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FIFTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<58;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"59")
    expect_exact("wide original fifty-eighth+1 fifty-nine-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"57")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<58;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-eighth+1 fifty-nine-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)



    # Fifty-nine-digit to sixty-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2256 decimal digits; rejection rank 1; wrap 2220.
    WIDE_FIFTY_NINTH=bi_mul(WIDE_FIFTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"59"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_NINTH)
    EXPECTED_FIFTY_NINTH=WIDE_FIFTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<59;QA_I++) {
        EXPECTED_FIFTY_NINTH=bi_sub(EXPECTED_FIFTY_NINTH,bi_mul_small(QA_POWER,59-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-ninth fifty-nine-digit boundary", CHOSEN_RANK, EXPECTED_FIFTY_NINTH)

    WIDE_N=bi_add(WIDE_FIFTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original fifty-ninth+1 sixtieth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_FIFTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<59;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"60")
    expect_exact("wide original fifty-ninth+1 sixtieth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"58")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<59;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original fifty-ninth+1 sixtieth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Sixty-digit to sixty-one-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2294 decimal digits; rejection rank 1; wrap 2258.
    WIDE_SIXTIETH=bi_mul(WIDE_FIFTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"60"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTIETH)
    EXPECTED_SIXTIETH=WIDE_SIXTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<60;QA_I++) {
        EXPECTED_SIXTIETH=bi_sub(EXPECTED_SIXTIETH,bi_mul_small(QA_POWER,60-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixtieth sixty-digit boundary", CHOSEN_RANK, EXPECTED_SIXTIETH)

    WIDE_N=bi_add(WIDE_SIXTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixtieth+1 sixty-first-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<60;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"61")
    expect_exact("wide original sixtieth+1 sixty-first-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"59")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<60;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixtieth+1 sixty-first-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Sixty-first-digit to sixty-second-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2333 decimal digits; rejection rank 1; wrap 2296.
    WIDE_SIXTY_FIRST=bi_mul(WIDE_SIXTIETH,M)
    STREAM_FIRST=bi_sub(M,"61"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_FIRST)
    EXPECTED_SIXTY_FIRST=WIDE_SIXTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<61;QA_I++) {
        EXPECTED_SIXTY_FIRST=bi_sub(EXPECTED_SIXTY_FIRST,bi_mul_small(QA_POWER,61-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-first sixty-first-digit boundary", CHOSEN_RANK, EXPECTED_SIXTY_FIRST)

    WIDE_N=bi_add(WIDE_SIXTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixty-first+1 sixty-second-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<61;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"62")
    expect_exact("wide original sixty-first+1 sixty-second-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"60")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<61;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-first+1 sixty-second-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Sixty-second-digit to sixty-third-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2371 decimal digits; rejection rank 1; wrap 2334.
    WIDE_SIXTY_SECOND=bi_mul(WIDE_SIXTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"62"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_SECOND)
    EXPECTED_SIXTY_SECOND=WIDE_SIXTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<62;QA_I++) {
        EXPECTED_SIXTY_SECOND=bi_sub(EXPECTED_SIXTY_SECOND,bi_mul_small(QA_POWER,62-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-second sixty-second-digit boundary", CHOSEN_RANK, EXPECTED_SIXTY_SECOND)

    WIDE_N=bi_add(WIDE_SIXTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixty-second+1 sixty-third-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<62;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"63")
    expect_exact("wide original sixty-second+1 sixty-third-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"61")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<62;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-second+1 sixty-third-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Sixty-third-digit to sixty-fourth-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2409 decimal digits; rejection rank 1; wrap 2373.
    WIDE_SIXTY_THIRD=bi_mul(WIDE_SIXTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"63"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_THIRD)
    EXPECTED_SIXTY_THIRD=WIDE_SIXTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<63;QA_I++) {
        EXPECTED_SIXTY_THIRD=bi_sub(EXPECTED_SIXTY_THIRD,bi_mul_small(QA_POWER,63-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-third sixty-third-digit boundary", CHOSEN_RANK, EXPECTED_SIXTY_THIRD)

    WIDE_N=bi_add(WIDE_SIXTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixty-third+1 sixty-fourth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<63;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"64")
    expect_exact("wide original sixty-third+1 sixty-fourth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"62")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<63;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-third+1 sixty-fourth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Sixty-fourth-digit to sixty-fifth-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2447 decimal digits; rejection rank 1; wrap 2411.
    WIDE_SIXTY_FOURTH=bi_mul(WIDE_SIXTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"64"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_FOURTH)
    EXPECTED_SIXTY_FOURTH=WIDE_SIXTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<64;QA_I++) {
        EXPECTED_SIXTY_FOURTH=bi_sub(EXPECTED_SIXTY_FOURTH,bi_mul_small(QA_POWER,64-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-fourth sixty-fourth-digit boundary", CHOSEN_RANK, EXPECTED_SIXTY_FOURTH)

    WIDE_N=bi_add(WIDE_SIXTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixty-fourth+1 sixty-fifth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<64;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"65")
    expect_exact("wide original sixty-fourth+1 sixty-fifth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"63")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<64;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-fourth+1 sixty-fifth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)
    # Sixty-fifth-digit to sixty-sixth-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2486 decimal digits; rejection rank 1; wrap 2449.
    WIDE_SIXTY_FIFTH=bi_mul(WIDE_SIXTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"65"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_FIFTH)
    EXPECTED_SIXTY_FIFTH=WIDE_SIXTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<65;QA_I++) {
        EXPECTED_SIXTY_FIFTH=bi_sub(EXPECTED_SIXTY_FIFTH,bi_mul_small(QA_POWER,65-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-fifth sixty-fifth-digit boundary", CHOSEN_RANK, EXPECTED_SIXTY_FIFTH)

    WIDE_N=bi_add(WIDE_SIXTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixty-fifth+1 sixty-sixth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<65;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"66")
    expect_exact("wide original sixty-fifth+1 sixty-sixth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"64")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<65;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-fifth+1 sixty-sixth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Sixty-sixth-digit to sixty-seventh-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2524 decimal digits; rejection rank 1; wrap 2487.
    WIDE_SIXTY_SIXTH=bi_mul(WIDE_SIXTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"66"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_SIXTH)
    EXPECTED_SIXTY_SIXTH=WIDE_SIXTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<66;QA_I++) {
        EXPECTED_SIXTY_SIXTH=bi_sub(EXPECTED_SIXTY_SIXTH,bi_mul_small(QA_POWER,66-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-sixth sixty-sixth-digit boundary", CHOSEN_RANK, EXPECTED_SIXTY_SIXTH)

    WIDE_N=bi_add(WIDE_SIXTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixty-sixth+1 sixty-seventh-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<66;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"67")
    expect_exact("wide original sixty-sixth+1 sixty-seventh-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"65")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<66;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-sixth+1 sixty-seventh-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Sixty-seventh-digit to sixty-eighth-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2562 decimal digits; rejection rank 1; wrap 2526.
    WIDE_SIXTY_SEVENTH=bi_mul(WIDE_SIXTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"67"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_SEVENTH)
    EXPECTED_SIXTY_SEVENTH=WIDE_SIXTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<67;QA_I++) {
        EXPECTED_SIXTY_SEVENTH=bi_sub(EXPECTED_SIXTY_SEVENTH,bi_mul_small(QA_POWER,67-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-seventh sixty-seventh-digit boundary", CHOSEN_RANK, EXPECTED_SIXTY_SEVENTH)

    WIDE_N=bi_add(WIDE_SIXTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixty-seventh+1 sixty-eighth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<67;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"68")
    expect_exact("wide original sixty-seventh+1 sixty-eighth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"66")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<67;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-seventh+1 sixty-eighth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Sixty-eighth-digit to sixty-ninth-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2600 decimal digits; rejection rank 1; wrap 2564.
    WIDE_SIXTY_EIGHTH=bi_mul(WIDE_SIXTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"68"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_EIGHTH)
    EXPECTED_SIXTY_EIGHTH=WIDE_SIXTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<68;QA_I++) {
        EXPECTED_SIXTY_EIGHTH=bi_sub(EXPECTED_SIXTY_EIGHTH,bi_mul_small(QA_POWER,68-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-eighth sixty-eighth-digit boundary", CHOSEN_RANK, EXPECTED_SIXTY_EIGHTH)

    WIDE_N=bi_add(WIDE_SIXTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixty-eighth+1 sixty-ninth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<68;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"69")
    expect_exact("wide original sixty-eighth+1 sixty-ninth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"67")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<68;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-eighth+1 sixty-ninth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Sixty-ninth-digit to seventieth-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2638 decimal digits; rejection rank 1; wrap 2602.
    WIDE_SIXTY_NINTH=bi_mul(WIDE_SIXTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"69"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_NINTH)
    EXPECTED_SIXTY_NINTH=WIDE_SIXTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<69;QA_I++) {
        EXPECTED_SIXTY_NINTH=bi_sub(EXPECTED_SIXTY_NINTH,bi_mul_small(QA_POWER,69-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-ninth sixty-ninth-digit boundary", CHOSEN_RANK, EXPECTED_SIXTY_NINTH)

    WIDE_N=bi_add(WIDE_SIXTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original sixty-ninth+1 seventieth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SIXTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<69;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"70")
    expect_exact("wide original sixty-ninth+1 seventieth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"68")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<69;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original sixty-ninth+1 seventieth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Seventieth-digit to seventy-first-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2677 decimal digits; rejection rank 1; wrap 2640.
    WIDE_SEVENTIETH=bi_mul(WIDE_SIXTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"70"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTIETH)
    EXPECTED_SEVENTIETH=WIDE_SEVENTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<70;QA_I++) {
        EXPECTED_SEVENTIETH=bi_sub(EXPECTED_SEVENTIETH,bi_mul_small(QA_POWER,70-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventieth seventieth-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTIETH)

    WIDE_N=bi_add(WIDE_SEVENTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventieth+1 seventy-first-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<70;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"71")
    expect_exact("wide original seventieth+1 seventy-first-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"69")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<70;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventieth+1 seventy-first-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)



    # Seventy-first-digit to seventy-second-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2715 decimal digits; rejection rank 1; wrap 2678.
    WIDE_SEVENTY_FIRST=bi_mul(WIDE_SEVENTIETH,M)
    STREAM_FIRST=bi_sub(M,"71"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_FIRST)
    EXPECTED_SEVENTY_FIRST=WIDE_SEVENTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<71;QA_I++) {
        EXPECTED_SEVENTY_FIRST=bi_sub(EXPECTED_SEVENTY_FIRST,bi_mul_small(QA_POWER,71-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-first seventy-first-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTY_FIRST)

    WIDE_N=bi_add(WIDE_SEVENTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventy-first+1 seventy-second-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<71;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"72")
    expect_exact("wide original seventy-first+1 seventy-second-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"70")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<71;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-first+1 seventy-second-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Seventy-second-digit to seventy-third-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2753 decimal digits; rejection rank 1; wrap 2717.
    WIDE_SEVENTY_SECOND=bi_mul(WIDE_SEVENTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"72"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_SECOND)
    EXPECTED_SEVENTY_SECOND=WIDE_SEVENTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<72;QA_I++) {
        EXPECTED_SEVENTY_SECOND=bi_sub(EXPECTED_SEVENTY_SECOND,bi_mul_small(QA_POWER,72-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-second seventy-second-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTY_SECOND)

    WIDE_N=bi_add(WIDE_SEVENTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventy-second+1 seventy-third-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<72;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"73")
    expect_exact("wide original seventy-second+1 seventy-third-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"71")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<72;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-second+1 seventy-third-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Seventy-third-digit to seventy-fourth-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt witnesses verified 4/4:
    # boundary/backward 2791 decimal digits; rejection rank 1; wrap 2755.
    WIDE_SEVENTY_THIRD=bi_mul(WIDE_SEVENTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"73"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_THIRD)
    EXPECTED_SEVENTY_THIRD=WIDE_SEVENTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<73;QA_I++) {
        EXPECTED_SEVENTY_THIRD=bi_sub(EXPECTED_SEVENTY_THIRD,bi_mul_small(QA_POWER,73-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-third seventy-third-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTY_THIRD)

    WIDE_N=bi_add(WIDE_SEVENTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventy-third+1 seventy-fourth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<73;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"74")
    expect_exact("wide original seventy-third+1 seventy-fourth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"72")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<73;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-third+1 seventy-fourth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Seventy-fourth-digit to seventy-fifth-digit transition, M = 2^127 - 1.
    # Independent direct-positional JS BigInt and symbolic witnesses 4/4:
    # boundary/backward 2830 decimal digits; rejection rank 1; wrap 2793.
    WIDE_SEVENTY_FOURTH=bi_mul(WIDE_SEVENTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"74"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_FOURTH)
    EXPECTED_SEVENTY_FOURTH=WIDE_SEVENTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<74;QA_I++) {
        EXPECTED_SEVENTY_FOURTH=bi_sub(EXPECTED_SEVENTY_FOURTH,bi_mul_small(QA_POWER,74-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-fourth seventy-fourth-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTY_FOURTH)

    WIDE_N=bi_add(WIDE_SEVENTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventy-fourth+1 seventy-fifth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<74;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"75")
    expect_exact("wide original seventy-fourth+1 seventy-fifth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"73")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<74;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-fourth+1 seventy-fifth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Seventy-fifth-digit to seventy-sixth-digit transition, M = 2^127 - 1.
    # Independent direct-positional JS BigInt and symbolic witnesses 4/4:
    # boundary/backward 2868 decimal digits; rejection rank 1; wrap 2831.
    WIDE_SEVENTY_FIFTH=bi_mul(WIDE_SEVENTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"75"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_FIFTH)
    EXPECTED_SEVENTY_FIFTH=WIDE_SEVENTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<75;QA_I++) {
        EXPECTED_SEVENTY_FIFTH=bi_sub(EXPECTED_SEVENTY_FIFTH,bi_mul_small(QA_POWER,75-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-fifth seventy-fifth-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTY_FIFTH)

    WIDE_N=bi_add(WIDE_SEVENTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventy-fifth+1 seventy-sixth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<75;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"76")
    expect_exact("wide original seventy-fifth+1 seventy-sixth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"74")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<75;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-fifth+1 seventy-sixth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Seventy-sixth-digit to seventy-seventh-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt vs symbolic witnesses 4/4:
    # boundary/backward 2906 decimal digits; rejection rank 1; wrap 2870.
    WIDE_SEVENTY_SIXTH=bi_mul(WIDE_SEVENTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"76"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_SIXTH)
    EXPECTED_SEVENTY_SIXTH=WIDE_SEVENTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<76;QA_I++) {
        EXPECTED_SEVENTY_SIXTH=bi_sub(EXPECTED_SEVENTY_SIXTH,bi_mul_small(QA_POWER,76-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-sixth seventy-sixth-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTY_SIXTH)

    WIDE_N=bi_add(WIDE_SEVENTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventy-sixth+1 seventy-seventh-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<76;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"77")
    expect_exact("wide original seventy-sixth+1 seventy-seventh-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"75")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<76;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-sixth+1 seventy-seventh-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Seventy-seventh-digit to seventy-eighth-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt vs symbolic witnesses 4/4:
    # boundary/backward 2944 decimal digits; rejection rank 1; wrap 2908.
    WIDE_SEVENTY_SEVENTH=bi_mul(WIDE_SEVENTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"77"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_SEVENTH)
    EXPECTED_SEVENTY_SEVENTH=WIDE_SEVENTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<77;QA_I++) {
        EXPECTED_SEVENTY_SEVENTH=bi_sub(EXPECTED_SEVENTY_SEVENTH,bi_mul_small(QA_POWER,77-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-seventh seventy-seventh-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTY_SEVENTH)

    WIDE_N=bi_add(WIDE_SEVENTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventy-seventh+1 seventy-eighth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<77;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"78")
    expect_exact("wide original seventy-seventh+1 seventy-eighth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"76")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<77;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-seventh+1 seventy-eighth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Seventy-eighth-digit to seventy-ninth-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt vs symbolic witnesses 4/4:
    # boundary/backward 2983 decimal digits; rejection rank 1; wrap 2946.
    WIDE_SEVENTY_EIGHTH=bi_mul(WIDE_SEVENTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"78"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_EIGHTH)
    EXPECTED_SEVENTY_EIGHTH=WIDE_SEVENTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<78;QA_I++) {
        EXPECTED_SEVENTY_EIGHTH=bi_sub(EXPECTED_SEVENTY_EIGHTH,bi_mul_small(QA_POWER,78-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-eighth seventy-eighth-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTY_EIGHTH)

    WIDE_N=bi_add(WIDE_SEVENTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventy-eighth+1 seventy-ninth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<78;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"79")
    expect_exact("wide original seventy-eighth+1 seventy-ninth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"77")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<78;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-eighth+1 seventy-ninth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Seventy-ninth-digit to eightieth-digit transition, M = 2^127 - 1.
    # Independent direct-positional BigInt vs symbolic witnesses 4/4:
    # boundary/backward 3021 decimal digits; rejection rank 1; wrap 2984.
    WIDE_SEVENTY_NINTH=bi_mul(WIDE_SEVENTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"79"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_NINTH)
    EXPECTED_SEVENTY_NINTH=WIDE_SEVENTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<79;QA_I++) {
        EXPECTED_SEVENTY_NINTH=bi_sub(EXPECTED_SEVENTY_NINTH,bi_mul_small(QA_POWER,79-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-ninth seventy-ninth-digit boundary", CHOSEN_RANK, EXPECTED_SEVENTY_NINTH)

    WIDE_N=bi_add(WIDE_SEVENTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original seventy-ninth+1 eightieth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_SEVENTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<79;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"80")
    expect_exact("wide original seventy-ninth+1 eightieth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"78")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<79;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original seventy-ninth+1 eightieth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Eightieth-digit to eighty-first-digit transition, M = 2^127 - 1.
    # Independent direct-positional JS BigInt vs symbolic witnesses 4/4:
    # boundary/backward 3059 decimal digits; rejection rank 1; wrap 3023.
    WIDE_EIGHTIETH=bi_mul(WIDE_SEVENTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"80"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTIETH)
    EXPECTED_EIGHTIETH=WIDE_EIGHTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<80;QA_I++) {
        EXPECTED_EIGHTIETH=bi_sub(EXPECTED_EIGHTIETH,bi_mul_small(QA_POWER,80-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eightieth eightieth-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTIETH)

    WIDE_N=bi_add(WIDE_EIGHTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eightieth+1 eighty-first-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<80;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"81")
    expect_exact("wide original eightieth+1 eighty-first-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"79")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<80;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eightieth+1 eighty-first-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Eighty-first-digit to eighty-second-digit transition, M = 2^127 - 1.
    # Independent direct-positional JS BigInt vs symbolic witnesses 4/4:
    # boundary/backward 3097 decimal digits; rejection rank 1; wrap 3061.
    WIDE_EIGHTY_FIRST=bi_mul(WIDE_EIGHTIETH,M)
    STREAM_FIRST=bi_sub(M,"81"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_FIRST)
    EXPECTED_EIGHTY_FIRST=WIDE_EIGHTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<81;QA_I++) {
        EXPECTED_EIGHTY_FIRST=bi_sub(EXPECTED_EIGHTY_FIRST,bi_mul_small(QA_POWER,81-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-first eighty-first-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTY_FIRST)

    WIDE_N=bi_add(WIDE_EIGHTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighty-first+1 eighty-second-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<81;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"82")
    expect_exact("wide original eighty-first+1 eighty-second-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"80")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<81;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-first+1 eighty-second-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Eighty-second-digit to eighty-third-digit transition, M = 2^127 - 1.
    # Independent direct-positional JS BigInt vs symbolic witnesses 4/4:
    # boundary/backward 3135 decimal digits; rejection rank 1; wrap 3099.
    WIDE_EIGHTY_SECOND=bi_mul(WIDE_EIGHTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"82"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_SECOND)
    EXPECTED_EIGHTY_SECOND=WIDE_EIGHTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<82;QA_I++) {
        EXPECTED_EIGHTY_SECOND=bi_sub(EXPECTED_EIGHTY_SECOND,bi_mul_small(QA_POWER,82-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-second eighty-second-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTY_SECOND)

    WIDE_N=bi_add(WIDE_EIGHTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighty-second+1 eighty-third-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<82;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"83")
    expect_exact("wide original eighty-second+1 eighty-third-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"81")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<82;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-second+1 eighty-third-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Eighty-third-digit to eighty-fourth-digit transition at original M=2^127-1.
    # Independent direct-positional JS BigInt vs symbolic witnesses 4/4:
    # boundary/backward 3174 decimal digits; rejection rank 1; wrap 3137.
    WIDE_EIGHTY_THIRD=bi_mul(WIDE_EIGHTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"83"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_THIRD)
    EXPECTED_EIGHTY_THIRD=WIDE_EIGHTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<83;QA_I++) {
        EXPECTED_EIGHTY_THIRD=bi_sub(EXPECTED_EIGHTY_THIRD,bi_mul_small(QA_POWER,83-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-third eighty-third-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTY_THIRD)

    WIDE_N=bi_add(WIDE_EIGHTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighty-third+1 eighty-fourth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<83;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"84")
    expect_exact("wide original eighty-third+1 eighty-fourth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"82")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<83;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-third+1 eighty-fourth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Eighty-fourth-digit to eighty-fifth-digit transition at original M=2^127-1.
    # Independent direct-positional JS BigInt vs symbolic witnesses 4/4:
    # boundary/backward 3212 decimal digits; rejection rank 1; wrap 3176.
    WIDE_EIGHTY_FOURTH=bi_mul(WIDE_EIGHTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"84"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_FOURTH)
    EXPECTED_EIGHTY_FOURTH=WIDE_EIGHTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<84;QA_I++) {
        EXPECTED_EIGHTY_FOURTH=bi_sub(EXPECTED_EIGHTY_FOURTH,bi_mul_small(QA_POWER,84-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-fourth eighty-fourth-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTY_FOURTH)

    WIDE_N=bi_add(WIDE_EIGHTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighty-fourth+1 eighty-fifth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<84;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"85")
    expect_exact("wide original eighty-fourth+1 eighty-fifth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"83")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<84;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-fourth+1 eighty-fifth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Eighty-fifth-digit to eighty-sixth-digit transition at original M=2^127-1.
    # Independent direct-positional JS BigInt vs symbolic witnesses 4/4:
    # boundary/backward 3250 decimal digits; rejection rank 1; wrap 3214.
    WIDE_EIGHTY_FIFTH=bi_mul(WIDE_EIGHTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"85"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_FIFTH)
    EXPECTED_EIGHTY_FIFTH=WIDE_EIGHTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<85;QA_I++) {
        EXPECTED_EIGHTY_FIFTH=bi_sub(EXPECTED_EIGHTY_FIFTH,bi_mul_small(QA_POWER,85-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-fifth eighty-fifth-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTY_FIFTH)

    WIDE_N=bi_add(WIDE_EIGHTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighty-fifth+1 eighty-sixth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<85;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"86")
    expect_exact("wide original eighty-fifth+1 eighty-sixth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"84")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<85;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-fifth+1 eighty-sixth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)



    # Eighty-sixth-digit to eighty-seventh-digit transition at original M=2^127-1.
    # Independent direct-positional JS BigInt vs symbolic witnesses 4/4:
    # boundary/backward 3288 decimal digits; rejection rank 1; wrap 3252.
    WIDE_EIGHTY_SIXTH=bi_mul(WIDE_EIGHTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"86"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_SIXTH)
    EXPECTED_EIGHTY_SIXTH=WIDE_EIGHTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<86;QA_I++) {
        EXPECTED_EIGHTY_SIXTH=bi_sub(EXPECTED_EIGHTY_SIXTH,bi_mul_small(QA_POWER,86-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-sixth eighty-sixth-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTY_SIXTH)

    WIDE_N=bi_add(WIDE_EIGHTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighty-sixth+1 eighty-seventh-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<86;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"87")
    expect_exact("wide original eighty-sixth+1 eighty-seventh-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"85")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<86;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-sixth+1 eighty-seventh-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Eighty-seventh-digit to eighty-eighth-digit transition at original M=2^127-1.
    # Independently checked with positional BigInt and rational closed forms (4/4):
    # boundary/backward 3327 decimal digits; forward rejection rank 1; wrap 3290.
    WIDE_EIGHTY_SEVENTH=bi_mul(WIDE_EIGHTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"87"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_SEVENTH)
    EXPECTED_EIGHTY_SEVENTH=WIDE_EIGHTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<87;QA_I++) {
        EXPECTED_EIGHTY_SEVENTH=bi_sub(EXPECTED_EIGHTY_SEVENTH,bi_mul_small(QA_POWER,87-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-seventh eighty-seventh-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTY_SEVENTH)

    WIDE_N=bi_add(WIDE_EIGHTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighty-seventh+1 eighty-eighth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<87;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"88")
    expect_exact("wide original eighty-seventh+1 eighty-eighth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"86")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<87;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-seventh+1 eighty-eighth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Eighty-eighth-digit to eighty-ninth-digit transition at original M=2^127-1.
    # Independent positional integers vs closed-form rational sums (4/4):
    # boundary/backward 3365 decimal digits; rejection rank 1; wrap 3329.
    WIDE_EIGHTY_EIGHTH=bi_mul(WIDE_EIGHTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"88"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_EIGHTH)
    EXPECTED_EIGHTY_EIGHTH=WIDE_EIGHTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<88;QA_I++) {
        EXPECTED_EIGHTY_EIGHTH=bi_sub(EXPECTED_EIGHTY_EIGHTH,bi_mul_small(QA_POWER,88-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-eighth eighty-eighth-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTY_EIGHTH)

    WIDE_N=bi_add(WIDE_EIGHTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighty-eighth+1 eighty-ninth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<88;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"89")
    expect_exact("wide original eighty-eighth+1 eighty-ninth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"87")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<88;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-eighth+1 eighty-ninth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Eighty-ninth-digit to ninetieth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs rational closed forms 4/4:
    # boundary/backward 3403 decimal digits; rejection rank 1; wrap 3367.
    WIDE_EIGHTY_NINTH=bi_mul(WIDE_EIGHTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"89"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_NINTH)
    EXPECTED_EIGHTY_NINTH=WIDE_EIGHTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<89;QA_I++) {
        EXPECTED_EIGHTY_NINTH=bi_sub(EXPECTED_EIGHTY_NINTH,bi_mul_small(QA_POWER,89-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-ninth eighty-ninth-digit boundary", CHOSEN_RANK, EXPECTED_EIGHTY_NINTH)

    WIDE_N=bi_add(WIDE_EIGHTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original eighty-ninth+1 ninetieth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_EIGHTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<89;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"90")
    expect_exact("wide original eighty-ninth+1 ninetieth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"88")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<89;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original eighty-ninth+1 ninetieth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Ninetieth-digit to ninety-first-digit transition at original M=2^127-1.
    # Independent direct-positional BigInt vs rational closed forms (4/4):
    # boundary/backward 3441 decimal digits; rejection rank 1; wrap 3405.
    WIDE_NINETIETH=bi_mul(WIDE_EIGHTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"90"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETIETH)
    EXPECTED_NINETIETH=WIDE_NINETIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<90;QA_I++) {
        EXPECTED_NINETIETH=bi_sub(EXPECTED_NINETIETH,bi_mul_small(QA_POWER,90-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninetieth ninetieth-digit boundary", CHOSEN_RANK, EXPECTED_NINETIETH)

    WIDE_N=bi_add(WIDE_NINETIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninetieth+1 ninety-first-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETIETH
    QA_POWER=M
    for (QA_I=1;QA_I<90;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"91")
    expect_exact("wide original ninetieth+1 ninety-first-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"89")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<90;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninetieth+1 ninety-first-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Ninety-first-digit to ninety-second-digit transition at original M=2^127-1.
    # Independent positional BigInt vs rational closed forms 4/4:
    # boundary/backward 3480 decimal digits; rejection rank 1; wrap 3443.
    WIDE_NINETY_FIRST=bi_mul(WIDE_NINETIETH,M)
    STREAM_FIRST=bi_sub(M,"91"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_FIRST)
    EXPECTED_NINETY_FIRST=WIDE_NINETY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<91;QA_I++) {
        EXPECTED_NINETY_FIRST=bi_sub(EXPECTED_NINETY_FIRST,bi_mul_small(QA_POWER,91-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-first ninety-first-digit boundary", CHOSEN_RANK, EXPECTED_NINETY_FIRST)

    WIDE_N=bi_add(WIDE_NINETY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninety-first+1 ninety-second-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<91;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"92")
    expect_exact("wide original ninety-first+1 ninety-second-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"90")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<91;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-first+1 ninety-second-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)



    # Ninety-second-digit to ninety-third-digit transition at original M=2^127-1.
    # Independent positional JS BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3518 decimal digits; forward rejection rank 1; wrap 3481.
    WIDE_NINETY_SECOND=bi_mul(WIDE_NINETY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"92"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_SECOND)
    EXPECTED_NINETY_SECOND=WIDE_NINETY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<92;QA_I++) {
        EXPECTED_NINETY_SECOND=bi_sub(EXPECTED_NINETY_SECOND,bi_mul_small(QA_POWER,92-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-second ninety-second-digit boundary", CHOSEN_RANK, EXPECTED_NINETY_SECOND)

    WIDE_N=bi_add(WIDE_NINETY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninety-second+1 ninety-third-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<92;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"93")
    expect_exact("wide original ninety-second+1 ninety-third-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"91")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<92;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-second+1 ninety-third-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Ninety-third-digit to ninety-fourth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3556 decimal digits; forward rejection rank 1; wrap 3520.
    WIDE_NINETY_THIRD=bi_mul(WIDE_NINETY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"93"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_THIRD)
    EXPECTED_NINETY_THIRD=WIDE_NINETY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<93;QA_I++) {
        EXPECTED_NINETY_THIRD=bi_sub(EXPECTED_NINETY_THIRD,bi_mul_small(QA_POWER,93-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-third ninety-third-digit boundary", CHOSEN_RANK, EXPECTED_NINETY_THIRD)

    WIDE_N=bi_add(WIDE_NINETY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninety-third+1 ninety-fourth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<93;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"94")
    expect_exact("wide original ninety-third+1 ninety-fourth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"92")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<93;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-third+1 ninety-fourth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Ninety-fourth-digit to ninety-fifth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3594 decimal digits; forward rejection rank 1; wrap 3558.
    WIDE_NINETY_FOURTH=bi_mul(WIDE_NINETY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"94"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_FOURTH)
    EXPECTED_NINETY_FOURTH=WIDE_NINETY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<94;QA_I++) {
        EXPECTED_NINETY_FOURTH=bi_sub(EXPECTED_NINETY_FOURTH,bi_mul_small(QA_POWER,94-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-fourth ninety-fourth-digit boundary", CHOSEN_RANK, EXPECTED_NINETY_FOURTH)

    WIDE_N=bi_add(WIDE_NINETY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninety-fourth+1 ninety-fifth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<94;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"95")
    expect_exact("wide original ninety-fourth+1 ninety-fifth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"93")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<94;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-fourth+1 ninety-fifth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)



    # Ninety-fifth-digit to ninety-sixth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3632 decimal digits; forward rejection rank 1; wrap 3596.
    WIDE_NINETY_FIFTH=bi_mul(WIDE_NINETY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"95"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_FIFTH)
    EXPECTED_NINETY_FIFTH=WIDE_NINETY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<95;QA_I++) {
        EXPECTED_NINETY_FIFTH=bi_sub(EXPECTED_NINETY_FIFTH,bi_mul_small(QA_POWER,95-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-fifth ninety-fifth-digit boundary", CHOSEN_RANK, EXPECTED_NINETY_FIFTH)

    WIDE_N=bi_add(WIDE_NINETY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninety-fifth+1 ninety-sixth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<95;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"96")
    expect_exact("wide original ninety-fifth+1 ninety-sixth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"94")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<95;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-fifth+1 ninety-sixth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Ninety-sixth-digit to ninety-seventh-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3671 decimal digits; forward rejection rank 1; wrap 3634.
    WIDE_NINETY_SIXTH=bi_mul(WIDE_NINETY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"96"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_SIXTH)
    EXPECTED_NINETY_SIXTH=WIDE_NINETY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<96;QA_I++) {
        EXPECTED_NINETY_SIXTH=bi_sub(EXPECTED_NINETY_SIXTH,bi_mul_small(QA_POWER,96-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-sixth ninety-sixth-digit boundary", CHOSEN_RANK, EXPECTED_NINETY_SIXTH)

    WIDE_N=bi_add(WIDE_NINETY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninety-sixth+1 ninety-seventh-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<96;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"97")
    expect_exact("wide original ninety-sixth+1 ninety-seventh-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"95")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<96;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-sixth+1 ninety-seventh-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Ninety-seventh-digit to ninety-eighth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3709 decimal digits; forward rejection rank 1; wrap 3673.
    WIDE_NINETY_SEVENTH=bi_mul(WIDE_NINETY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"97"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_SEVENTH)
    EXPECTED_NINETY_SEVENTH=WIDE_NINETY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<97;QA_I++) {
        EXPECTED_NINETY_SEVENTH=bi_sub(EXPECTED_NINETY_SEVENTH,bi_mul_small(QA_POWER,97-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-seventh ninety-seventh-digit boundary", CHOSEN_RANK, EXPECTED_NINETY_SEVENTH)

    WIDE_N=bi_add(WIDE_NINETY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninety-seventh+1 ninety-eighth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<97;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"98")
    expect_exact("wide original ninety-seventh+1 ninety-eighth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"96")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<97;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-seventh+1 ninety-eighth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Ninety-eighth-digit to ninety-ninth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3747 decimal digits; forward rejection rank 1; wrap 3711.
    WIDE_NINETY_EIGHTH=bi_mul(WIDE_NINETY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"98"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_EIGHTH)
    EXPECTED_NINETY_EIGHTH=WIDE_NINETY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<98;QA_I++) {
        EXPECTED_NINETY_EIGHTH=bi_sub(EXPECTED_NINETY_EIGHTH,bi_mul_small(QA_POWER,98-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-eighth ninety-eighth-digit boundary", CHOSEN_RANK, EXPECTED_NINETY_EIGHTH)

    WIDE_N=bi_add(WIDE_NINETY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninety-eighth+1 ninety-ninth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<98;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"99")
    expect_exact("wide original ninety-eighth+1 ninety-ninth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"97")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<98;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-eighth+1 ninety-ninth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Ninety-ninth-digit to hundredth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3785 decimal digits; forward rejection rank 1; wrap 3749.
    WIDE_NINETY_NINTH=bi_mul(WIDE_NINETY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"99"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_NINTH)
    EXPECTED_NINETY_NINTH=WIDE_NINETY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<99;QA_I++) {
        EXPECTED_NINETY_NINTH=bi_sub(EXPECTED_NINETY_NINTH,bi_mul_small(QA_POWER,99-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-ninth ninety-ninth-digit boundary", CHOSEN_RANK, EXPECTED_NINETY_NINTH)

    WIDE_N=bi_add(WIDE_NINETY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original ninety-ninth+1 hundredth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_NINETY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<99;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"100")
    expect_exact("wide original ninety-ninth+1 hundredth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"98")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<99;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original ninety-ninth+1 hundredth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Hundredth-digit to hundred-first-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3824 decimal digits; forward rejection rank 1; wrap 3787.
    WIDE_HUNDREDTH=bi_mul(WIDE_NINETY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"100"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDREDTH)
    EXPECTED_HUNDREDTH=WIDE_HUNDREDTH
    QA_POWER="1"
    for (QA_I=0;QA_I<100;QA_I++) {
        EXPECTED_HUNDREDTH=bi_sub(EXPECTED_HUNDREDTH,bi_mul_small(QA_POWER,100-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundredth hundredth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDREDTH)

    WIDE_N=bi_add(WIDE_HUNDREDTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundredth+1 hundred-first-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDREDTH
    QA_POWER=M
    for (QA_I=1;QA_I<100;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"101")
    expect_exact("wide original hundredth+1 hundred-first-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"99")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<100;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundredth+1 hundred-first-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-first-digit to hundred-second-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3862 decimal digits; forward rejection rank 1; wrap 3826.
    WIDE_HUNDRED_FIRST=bi_mul(WIDE_HUNDREDTH,M)
    STREAM_FIRST=bi_sub(M,"101"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIRST)
    EXPECTED_HUNDRED_FIRST=WIDE_HUNDRED_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<101;QA_I++) {
        EXPECTED_HUNDRED_FIRST=bi_sub(EXPECTED_HUNDRED_FIRST,bi_mul_small(QA_POWER,101-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-first hundred-first-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-first+1 hundred-second-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<101;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"102")
    expect_exact("wide original hundred-first+1 hundred-second-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"100")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<101;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-first+1 hundred-second-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-second-digit to hundred-third-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3900 decimal digits; forward rejection rank 1; wrap 3864.
    WIDE_HUNDRED_SECOND=bi_mul(WIDE_HUNDRED_FIRST,M)
    STREAM_FIRST=bi_sub(M,"102"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SECOND)
    EXPECTED_HUNDRED_SECOND=WIDE_HUNDRED_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<102;QA_I++) {
        EXPECTED_HUNDRED_SECOND=bi_sub(EXPECTED_HUNDRED_SECOND,bi_mul_small(QA_POWER,102-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-second hundred-second-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-second+1 hundred-third-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<102;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"103")
    expect_exact("wide original hundred-second+1 hundred-third-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"101")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<102;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-second+1 hundred-third-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-third-digit to hundred-fourth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3938 decimal digits; forward rejection rank 1; wrap 3902.
    WIDE_HUNDRED_THIRD=bi_mul(WIDE_HUNDRED_SECOND,M)
    STREAM_FIRST=bi_sub(M,"103"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRD)
    EXPECTED_HUNDRED_THIRD=WIDE_HUNDRED_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<103;QA_I++) {
        EXPECTED_HUNDRED_THIRD=bi_sub(EXPECTED_HUNDRED_THIRD,bi_mul_small(QA_POWER,103-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-third hundred-third-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-third+1 hundred-fourth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<103;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"104")
    expect_exact("wide original hundred-third+1 hundred-fourth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"102")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<103;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-third+1 hundred-fourth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-fourth-digit to hundred-fifth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 3977 decimal digits; forward rejection rank 1; wrap 3940.
    WIDE_HUNDRED_FOURTH=bi_mul(WIDE_HUNDRED_THIRD,M)
    STREAM_FIRST=bi_sub(M,"104"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FOURTH)
    EXPECTED_HUNDRED_FOURTH=WIDE_HUNDRED_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<104;QA_I++) {
        EXPECTED_HUNDRED_FOURTH=bi_sub(EXPECTED_HUNDRED_FOURTH,bi_mul_small(QA_POWER,104-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-fourth hundred-fourth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-fourth+1 hundred-fifth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<104;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"105")
    expect_exact("wide original hundred-fourth+1 hundred-fifth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"103")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<104;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-fourth+1 hundred-fifth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-fifth-digit to hundred-sixth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4015 decimal digits; forward rejection rank 1; wrap 3979.
    WIDE_HUNDRED_FIFTH=bi_mul(WIDE_HUNDRED_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"105"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTH)
    EXPECTED_HUNDRED_FIFTH=WIDE_HUNDRED_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<105;QA_I++) {
        EXPECTED_HUNDRED_FIFTH=bi_sub(EXPECTED_HUNDRED_FIFTH,bi_mul_small(QA_POWER,105-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-fifth hundred-fifth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-fifth+1 hundred-sixth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<105;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"106")
    expect_exact("wide original hundred-fifth+1 hundred-sixth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"104")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<105;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-fifth+1 hundred-sixth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-sixth-digit to hundred-seventh-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4053 decimal digits; forward rejection rank 1; wrap 4017.
    WIDE_HUNDRED_SIXTH=bi_mul(WIDE_HUNDRED_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"106"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTH)
    EXPECTED_HUNDRED_SIXTH=WIDE_HUNDRED_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<106;QA_I++) {
        EXPECTED_HUNDRED_SIXTH=bi_sub(EXPECTED_HUNDRED_SIXTH,bi_mul_small(QA_POWER,106-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-sixth hundred-sixth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-sixth+1 hundred-seventh-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<106;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"107")
    expect_exact("wide original hundred-sixth+1 hundred-seventh-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"105")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<106;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-sixth+1 hundred-seventh-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-seventh-digit to hundred-eighth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4091 decimal digits; forward rejection rank 1; wrap 4055.
    WIDE_HUNDRED_SEVENTH=bi_mul(WIDE_HUNDRED_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"107"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTH)
    EXPECTED_HUNDRED_SEVENTH=WIDE_HUNDRED_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<107;QA_I++) {
        EXPECTED_HUNDRED_SEVENTH=bi_sub(EXPECTED_HUNDRED_SEVENTH,bi_mul_small(QA_POWER,107-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-seventh hundred-seventh-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-seventh+1 hundred-eighth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<107;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"108")
    expect_exact("wide original hundred-seventh+1 hundred-eighth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"106")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<107;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-seventh+1 hundred-eighth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-eighth-digit to hundred-ninth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4129 decimal digits; forward rejection rank 1; wrap 4093.
    WIDE_HUNDRED_EIGHTH=bi_mul(WIDE_HUNDRED_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"108"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_EIGHTH)
    EXPECTED_HUNDRED_EIGHTH=WIDE_HUNDRED_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<108;QA_I++) {
        EXPECTED_HUNDRED_EIGHTH=bi_sub(EXPECTED_HUNDRED_EIGHTH,bi_mul_small(QA_POWER,108-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-eighth hundred-eighth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_EIGHTH)

    WIDE_N=bi_add(WIDE_HUNDRED_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-eighth+1 hundred-ninth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<108;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"109")
    expect_exact("wide original hundred-eighth+1 hundred-ninth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"107")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<108;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-eighth+1 hundred-ninth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-ninth-digit to hundred-tenth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4168 decimal digits; forward rejection rank 1; wrap 4131.
    WIDE_HUNDRED_NINTH=bi_mul(WIDE_HUNDRED_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"109"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_NINTH)
    EXPECTED_HUNDRED_NINTH=WIDE_HUNDRED_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<109;QA_I++) {
        EXPECTED_HUNDRED_NINTH=bi_sub(EXPECTED_HUNDRED_NINTH,bi_mul_small(QA_POWER,109-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-ninth hundred-ninth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_NINTH)

    WIDE_N=bi_add(WIDE_HUNDRED_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-ninth+1 hundred-tenth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<109;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"110")
    expect_exact("wide original hundred-ninth+1 hundred-tenth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"108")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<109;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-ninth+1 hundred-tenth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-tenth-digit to hundred-eleventh-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4206 decimal digits; forward rejection rank 1; wrap 4170.
    WIDE_HUNDRED_TENTH=bi_mul(WIDE_HUNDRED_NINTH,M)
    STREAM_FIRST=bi_sub(M,"110"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TENTH)
    EXPECTED_HUNDRED_TENTH=WIDE_HUNDRED_TENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<110;QA_I++) {
        EXPECTED_HUNDRED_TENTH=bi_sub(EXPECTED_HUNDRED_TENTH,bi_mul_small(QA_POWER,110-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-tenth hundred-tenth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-tenth+1 hundred-eleventh-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TENTH
    QA_POWER=M
    for (QA_I=1;QA_I<110;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"111")
    expect_exact("wide original hundred-tenth+1 hundred-eleventh-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"109")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<110;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-tenth+1 hundred-eleventh-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-eleventh-digit to hundred-twelfth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4244 decimal digits; forward rejection rank 1; wrap 4208.
    WIDE_HUNDRED_ELEVENTH=bi_mul(WIDE_HUNDRED_TENTH,M)
    STREAM_FIRST=bi_sub(M,"111"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_ELEVENTH)
    EXPECTED_HUNDRED_ELEVENTH=WIDE_HUNDRED_ELEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<111;QA_I++) {
        EXPECTED_HUNDRED_ELEVENTH=bi_sub(EXPECTED_HUNDRED_ELEVENTH,bi_mul_small(QA_POWER,111-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-eleventh hundred-eleventh-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_ELEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_ELEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-eleventh+1 hundred-twelfth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_ELEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<111;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"112")
    expect_exact("wide original hundred-eleventh+1 hundred-twelfth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"110")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<111;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-eleventh+1 hundred-twelfth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-twelfth-digit to hundred-thirteenth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4282 decimal digits; forward rejection rank 1; wrap 4246.
    WIDE_HUNDRED_TWELFTH=bi_mul(WIDE_HUNDRED_ELEVENTH,M)
    STREAM_FIRST=bi_sub(M,"112"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWELFTH)
    EXPECTED_HUNDRED_TWELFTH=WIDE_HUNDRED_TWELFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<112;QA_I++) {
        EXPECTED_HUNDRED_TWELFTH=bi_sub(EXPECTED_HUNDRED_TWELFTH,bi_mul_small(QA_POWER,112-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twelfth hundred-twelfth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWELFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWELFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-twelfth+1 hundred-thirteenth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWELFTH
    QA_POWER=M
    for (QA_I=1;QA_I<112;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"113")
    expect_exact("wide original hundred-twelfth+1 hundred-thirteenth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"111")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<112;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twelfth+1 hundred-thirteenth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-thirteenth-digit to hundred-fourteenth-digit transition at original M=2^127-1.
    # Independent positional BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4321 decimal digits; forward rejection rank 1; wrap 4284.
    WIDE_HUNDRED_THIRTEENTH=bi_mul(WIDE_HUNDRED_TWELFTH,M)
    STREAM_FIRST=bi_sub(M,"113"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTEENTH)
    EXPECTED_HUNDRED_THIRTEENTH=WIDE_HUNDRED_THIRTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<113;QA_I++) {
        EXPECTED_HUNDRED_THIRTEENTH=bi_sub(EXPECTED_HUNDRED_THIRTEENTH,bi_mul_small(QA_POWER,113-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-thirteenth hundred-thirteenth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-thirteenth+1 hundred-fourteenth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<113;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"114")
    expect_exact("wide original hundred-thirteenth+1 hundred-fourteenth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"112")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<113;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-thirteenth+1 hundred-fourteenth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-fourteenth-digit to hundred-fifteenth-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4359 decimal digits; forward rejection rank 1; wrap 4323.
    WIDE_HUNDRED_FOURTEENTH=bi_mul(WIDE_HUNDRED_THIRTEENTH,M)
    STREAM_FIRST=bi_sub(M,"114"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FOURTEENTH)
    EXPECTED_HUNDRED_FOURTEENTH=WIDE_HUNDRED_FOURTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<114;QA_I++) {
        EXPECTED_HUNDRED_FOURTEENTH=bi_sub(EXPECTED_HUNDRED_FOURTEENTH,bi_mul_small(QA_POWER,114-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-fourteenth hundred-fourteenth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FOURTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FOURTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-fourteenth+1 hundred-fifteenth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FOURTEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<114;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"115")
    expect_exact("wide original hundred-fourteenth+1 hundred-fifteenth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"113")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<114;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-fourteenth+1 hundred-fifteenth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-fifteenth-digit to hundred-sixteenth-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4397 decimal digits; forward rejection rank 1; wrap 4361.
    WIDE_HUNDRED_FIFTEENTH=bi_mul(WIDE_HUNDRED_FOURTEENTH,M)
    STREAM_FIRST=bi_sub(M,"115"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTEENTH)
    EXPECTED_HUNDRED_FIFTEENTH=WIDE_HUNDRED_FIFTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<115;QA_I++) {
        EXPECTED_HUNDRED_FIFTEENTH=bi_sub(EXPECTED_HUNDRED_FIFTEENTH,bi_mul_small(QA_POWER,115-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-fifteenth hundred-fifteenth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-fifteenth+1 hundred-sixteenth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<115;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"116")
    expect_exact("wide original hundred-fifteenth+1 hundred-sixteenth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"114")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<115;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-fifteenth+1 hundred-sixteenth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-sixteenth-digit to hundred-seventeenth-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4435 decimal digits; forward rejection rank 1; wrap 4399.
    WIDE_HUNDRED_SIXTEENTH=bi_mul(WIDE_HUNDRED_FIFTEENTH,M)
    STREAM_FIRST=bi_sub(M,"116"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTEENTH)
    EXPECTED_HUNDRED_SIXTEENTH=WIDE_HUNDRED_SIXTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<116;QA_I++) {
        EXPECTED_HUNDRED_SIXTEENTH=bi_sub(EXPECTED_HUNDRED_SIXTEENTH,bi_mul_small(QA_POWER,116-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-sixteenth hundred-sixteenth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-sixteenth+1 hundred-seventeenth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<116;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"117")
    expect_exact("wide original hundred-sixteenth+1 hundred-seventeenth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"115")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<116;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-sixteenth+1 hundred-seventeenth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-seventeenth-digit to hundred-eighteenth-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4474 decimal digits; forward rejection rank 1; wrap 4437.
    WIDE_HUNDRED_SEVENTEENTH=bi_mul(WIDE_HUNDRED_SIXTEENTH,M)
    STREAM_FIRST=bi_sub(M,"117"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTEENTH)
    EXPECTED_HUNDRED_SEVENTEENTH=WIDE_HUNDRED_SEVENTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<117;QA_I++) {
        EXPECTED_HUNDRED_SEVENTEENTH=bi_sub(EXPECTED_HUNDRED_SEVENTEENTH,bi_mul_small(QA_POWER,117-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-seventeenth hundred-seventeenth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-seventeenth+1 hundred-eighteenth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SEVENTEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<117;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"118")
    expect_exact("wide original hundred-seventeenth+1 hundred-eighteenth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"116")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<117;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-seventeenth+1 hundred-eighteenth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-eighteenth-digit to hundred-nineteenth-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4512 decimal digits; forward rejection rank 1; wrap 4476.
    WIDE_HUNDRED_EIGHTEENTH=bi_mul(WIDE_HUNDRED_SEVENTEENTH,M)
    STREAM_FIRST=bi_sub(M,"118"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_EIGHTEENTH)
    EXPECTED_HUNDRED_EIGHTEENTH=WIDE_HUNDRED_EIGHTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<118;QA_I++) {
        EXPECTED_HUNDRED_EIGHTEENTH=bi_sub(EXPECTED_HUNDRED_EIGHTEENTH,bi_mul_small(QA_POWER,118-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-eighteenth hundred-eighteenth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_EIGHTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_EIGHTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-eighteenth+1 hundred-nineteenth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_EIGHTEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<118;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"119")
    expect_exact("wide original hundred-eighteenth+1 hundred-nineteenth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"117")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<118;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-eighteenth+1 hundred-nineteenth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-nineteenth-digit to hundred-twentieth-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4550 decimal digits; forward rejection rank 1; wrap 4514.
    WIDE_HUNDRED_NINETEENTH=bi_mul(WIDE_HUNDRED_EIGHTEENTH,M)
    STREAM_FIRST=bi_sub(M,"119"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_NINETEENTH)
    EXPECTED_HUNDRED_NINETEENTH=WIDE_HUNDRED_NINETEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<119;QA_I++) {
        EXPECTED_HUNDRED_NINETEENTH=bi_sub(EXPECTED_HUNDRED_NINETEENTH,bi_mul_small(QA_POWER,119-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-nineteenth hundred-nineteenth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_NINETEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_NINETEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-nineteenth+1 hundred-twentieth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_NINETEENTH
    QA_POWER=M
    for (QA_I=1;QA_I<119;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"120")
    expect_exact("wide original hundred-nineteenth+1 hundred-twentieth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"118")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<119;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-nineteenth+1 hundred-twentieth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-twentieth-digit to hundred-twenty-first-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4588 decimal digits; forward rejection rank 1; wrap 4552.
    WIDE_HUNDRED_TWENTIETH=bi_mul(WIDE_HUNDRED_NINETEENTH,M)
    STREAM_FIRST=bi_sub(M,"120"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTIETH)
    EXPECTED_HUNDRED_TWENTIETH=WIDE_HUNDRED_TWENTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<120;QA_I++) {
        EXPECTED_HUNDRED_TWENTIETH=bi_sub(EXPECTED_HUNDRED_TWENTIETH,bi_mul_small(QA_POWER,120-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twentieth hundred-twentieth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTIETH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-twentieth+1 hundred-twenty-first-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWENTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<120;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"121")
    expect_exact("wide original hundred-twentieth+1 hundred-twenty-first-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"119")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<120;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twentieth+1 hundred-twenty-first-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-twenty-first-digit to hundred-twenty-second-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4626 decimal digits; forward rejection rank 1; wrap 4590.
    WIDE_HUNDRED_TWENTY_FIRST=bi_mul(WIDE_HUNDRED_TWENTIETH,M)
    STREAM_FIRST=bi_sub(M,"121"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_FIRST)
    EXPECTED_HUNDRED_TWENTY_FIRST=WIDE_HUNDRED_TWENTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<121;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_FIRST=bi_sub(EXPECTED_HUNDRED_TWENTY_FIRST,bi_mul_small(QA_POWER,121-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-first hundred-twenty-first-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-twenty-first+1 hundred-twenty-second-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWENTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<121;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"122")
    expect_exact("wide original hundred-twenty-first+1 hundred-twenty-second-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"120")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<121;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-first+1 hundred-twenty-second-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-twenty-second-digit to hundred-twenty-third-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4665 decimal digits; forward rejection rank 1; wrap 4629.
    WIDE_HUNDRED_TWENTY_SECOND=bi_mul(WIDE_HUNDRED_TWENTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"122"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_SECOND)
    EXPECTED_HUNDRED_TWENTY_SECOND=WIDE_HUNDRED_TWENTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<122;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_SECOND=bi_sub(EXPECTED_HUNDRED_TWENTY_SECOND,bi_mul_small(QA_POWER,122-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-second hundred-twenty-second-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-twenty-second+1 hundred-twenty-third-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWENTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<122;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"123")
    expect_exact("wide original hundred-twenty-second+1 hundred-twenty-third-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"121")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<122;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-second+1 hundred-twenty-third-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-twenty-third-digit to hundred-twenty-fourth-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4703 decimal digits; forward rejection rank 1; wrap 4667.
    WIDE_HUNDRED_TWENTY_THIRD=bi_mul(WIDE_HUNDRED_TWENTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"123"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_THIRD)
    EXPECTED_HUNDRED_TWENTY_THIRD=WIDE_HUNDRED_TWENTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<123;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_THIRD=bi_sub(EXPECTED_HUNDRED_TWENTY_THIRD,bi_mul_small(QA_POWER,123-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-third hundred-twenty-third-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-twenty-third+1 hundred-twenty-fourth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWENTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<123;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"124")
    expect_exact("wide original hundred-twenty-third+1 hundred-twenty-fourth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"122")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<123;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-third+1 hundred-twenty-fourth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-twenty-fourth-digit to hundred-twenty-fifth-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4741 decimal digits; forward rejection rank 1; wrap 4705.
    WIDE_HUNDRED_TWENTY_FOURTH=bi_mul(WIDE_HUNDRED_TWENTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"124"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_FOURTH)
    EXPECTED_HUNDRED_TWENTY_FOURTH=WIDE_HUNDRED_TWENTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<124;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_FOURTH=bi_sub(EXPECTED_HUNDRED_TWENTY_FOURTH,bi_mul_small(QA_POWER,124-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-fourth hundred-twenty-fourth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-twenty-fourth+1 hundred-twenty-fifth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWENTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<124;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"125")
    expect_exact("wide original hundred-twenty-fourth+1 hundred-twenty-fifth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"123")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<124;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-fourth+1 hundred-twenty-fifth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Hundred-twenty-fifth-digit to hundred-twenty-sixth-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4779 decimal digits; forward rejection rank 1; wrap 4743.
    WIDE_HUNDRED_TWENTY_FIFTH=bi_mul(WIDE_HUNDRED_TWENTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"125"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_FIFTH)
    EXPECTED_HUNDRED_TWENTY_FIFTH=WIDE_HUNDRED_TWENTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<125;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_FIFTH=bi_sub(EXPECTED_HUNDRED_TWENTY_FIFTH,bi_mul_small(QA_POWER,125-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-fifth hundred-twenty-fifth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-twenty-fifth+1 hundred-twenty-sixth-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWENTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<125;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"126")
    expect_exact("wide original hundred-twenty-fifth+1 hundred-twenty-sixth-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"124")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<125;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-fifth+1 hundred-twenty-sixth-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # Hundred-twenty-sixth-digit to hundred-twenty-seventh-digit transition at original M=2^127-1.
    # Independent reverse-Horner BigInt vs closed-form weighted sums 4/4:
    # boundary/backward 4818 decimal digits; forward rejection rank 1; wrap 4781.
    WIDE_HUNDRED_TWENTY_SIXTH=bi_mul(WIDE_HUNDRED_TWENTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"126"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_SIXTH)
    EXPECTED_HUNDRED_TWENTY_SIXTH=WIDE_HUNDRED_TWENTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<126;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_SIXTH=bi_sub(EXPECTED_HUNDRED_TWENTY_SIXTH,bi_mul_small(QA_POWER,126-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-sixth hundred-twenty-sixth-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original hundred-twenty-sixth+1 hundred-twenty-seventh-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWENTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<126;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"127")
    expect_exact("wide original hundred-twenty-sixth+1 hundred-twenty-seventh-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"125")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<126;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original hundred-twenty-sixth+1 hundred-twenty-seventh-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # 127-digit to 128-digit transition at M=2^127-1 (V128).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 4856 decimal digits; rejection rank 1; wrap 4820.
    WIDE_HUNDRED_TWENTY_SEVENTH=bi_mul(WIDE_HUNDRED_TWENTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"127"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_SEVENTH)
    EXPECTED_HUNDRED_TWENTY_SEVENTH=WIDE_HUNDRED_TWENTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<127;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_TWENTY_SEVENTH,bi_mul_small(QA_POWER,127-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 127-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_SEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 128-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWENTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<127;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"128")
    expect_exact("wide original 128-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"126")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<127;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 128-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 128-digit to 129-digit transition at M=2^127-1 (V129).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 4894 decimal digits; rejection rank 1; wrap 4858.
    WIDE_HUNDRED_TWENTY_EIGHTH=bi_mul(WIDE_HUNDRED_TWENTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"128"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_EIGHTH)
    EXPECTED_HUNDRED_TWENTY_EIGHTH=WIDE_HUNDRED_TWENTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<128;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_TWENTY_EIGHTH,bi_mul_small(QA_POWER,128-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 128-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_EIGHTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 129-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWENTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<128;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"129")
    expect_exact("wide original 129-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"127")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<128;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 129-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 129-digit to 130-digit transition at M=2^127-1 (V130).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 4932 decimal digits; rejection rank 1; wrap 4896.
    WIDE_HUNDRED_TWENTY_NINTH=bi_mul(WIDE_HUNDRED_TWENTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"129"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_NINTH)
    EXPECTED_HUNDRED_TWENTY_NINTH=WIDE_HUNDRED_TWENTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<129;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_NINTH=bi_sub(EXPECTED_HUNDRED_TWENTY_NINTH,bi_mul_small(QA_POWER,129-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 129-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_NINTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 130-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_TWENTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<129;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"130")
    expect_exact("wide original 130-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"128")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<129;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 130-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 130-digit to 131-digit transition at M=2^127-1 (V131).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 4971 decimal digits; rejection rank 1; wrap 4934.
    WIDE_HUNDRED_THIRTIETH=bi_mul(WIDE_HUNDRED_TWENTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"130"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTIETH)
    EXPECTED_HUNDRED_THIRTIETH=WIDE_HUNDRED_THIRTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<130;QA_I++) {
        EXPECTED_HUNDRED_THIRTIETH=bi_sub(EXPECTED_HUNDRED_THIRTIETH,bi_mul_small(QA_POWER,130-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 130-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTIETH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 131-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<130;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"131")
    expect_exact("wide original 131-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"129")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<130;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 131-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 131-digit to 132-digit transition at M=2^127-1 (V132).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5009 decimal digits; rejection rank 1; wrap 4973.
    WIDE_HUNDRED_THIRTY_FIRST=bi_mul(WIDE_HUNDRED_THIRTIETH,M)
    STREAM_FIRST=bi_sub(M,"131"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_FIRST)
    EXPECTED_HUNDRED_THIRTY_FIRST=WIDE_HUNDRED_THIRTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<131;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_FIRST=bi_sub(EXPECTED_HUNDRED_THIRTY_FIRST,bi_mul_small(QA_POWER,131-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 131-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 132-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<131;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"132")
    expect_exact("wide original 132-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"130")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<131;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 132-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 132-digit to 133-digit transition at M=2^127-1 (V133).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5047 decimal digits; rejection rank 1; wrap 5011.
    WIDE_HUNDRED_THIRTY_SECOND=bi_mul(WIDE_HUNDRED_THIRTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"132"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_SECOND)
    EXPECTED_HUNDRED_THIRTY_SECOND=WIDE_HUNDRED_THIRTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<132;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_SECOND=bi_sub(EXPECTED_HUNDRED_THIRTY_SECOND,bi_mul_small(QA_POWER,132-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 132-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 133-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<132;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"133")
    expect_exact("wide original 133-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"131")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<132;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 133-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 133-digit to 134-digit transition at M=2^127-1 (V134).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5085 decimal digits; rejection rank 1; wrap 5049.
    WIDE_HUNDRED_THIRTY_THIRD=bi_mul(WIDE_HUNDRED_THIRTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"133"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_THIRD)
    EXPECTED_HUNDRED_THIRTY_THIRD=WIDE_HUNDRED_THIRTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<133;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_THIRD=bi_sub(EXPECTED_HUNDRED_THIRTY_THIRD,bi_mul_small(QA_POWER,133-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 133-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 134-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<133;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"134")
    expect_exact("wide original 134-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"132")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<133;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 134-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 134-digit to 135-digit transition at M=2^127-1 (V135).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5123 decimal digits; rejection rank 1; wrap 5087.
    WIDE_HUNDRED_THIRTY_FOURTH=bi_mul(WIDE_HUNDRED_THIRTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"134"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_FOURTH)
    EXPECTED_HUNDRED_THIRTY_FOURTH=WIDE_HUNDRED_THIRTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<134;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_FOURTH=bi_sub(EXPECTED_HUNDRED_THIRTY_FOURTH,bi_mul_small(QA_POWER,134-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 134-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 135-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<134;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"135")
    expect_exact("wide original 135-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"133")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<134;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 135-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 135-digit to 136-digit transition at M=2^127-1 (V136).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5162 decimal digits; rejection rank 1; wrap 5126.
    WIDE_HUNDRED_THIRTY_FIFTH=bi_mul(WIDE_HUNDRED_THIRTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"135"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_FIFTH)
    EXPECTED_HUNDRED_THIRTY_FIFTH=WIDE_HUNDRED_THIRTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<135;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_FIFTH=bi_sub(EXPECTED_HUNDRED_THIRTY_FIFTH,bi_mul_small(QA_POWER,135-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 135-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 136-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<135;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"136")
    expect_exact("wide original 136-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"134")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<135;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 136-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 136-digit to 137-digit transition at M=2^127-1 (V137).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5200 decimal digits; rejection rank 1; wrap 5164.
    WIDE_HUNDRED_THIRTY_SIXTH=bi_mul(WIDE_HUNDRED_THIRTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"136"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_SIXTH)
    EXPECTED_HUNDRED_THIRTY_SIXTH=WIDE_HUNDRED_THIRTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<136;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_SIXTH=bi_sub(EXPECTED_HUNDRED_THIRTY_SIXTH,bi_mul_small(QA_POWER,136-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 136-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 137-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<136;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"137")
    expect_exact("wide original 137-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"135")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<136;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 137-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 137-digit to 138-digit transition at M=2^127-1 (V138).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5238 decimal digits; rejection rank 1; wrap 5202.
    WIDE_HUNDRED_THIRTY_SEVENTH=bi_mul(WIDE_HUNDRED_THIRTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"137"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_SEVENTH)
    EXPECTED_HUNDRED_THIRTY_SEVENTH=WIDE_HUNDRED_THIRTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<137;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_THIRTY_SEVENTH,bi_mul_small(QA_POWER,137-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 137-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_SEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 138-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<137;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"138")
    expect_exact("wide original 138-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"136")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<137;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 138-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 138-digit to 139-digit transition at M=2^127-1 (V139).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5276 decimal digits; rejection rank 1; wrap 5240.
    WIDE_HUNDRED_THIRTY_EIGHTH=bi_mul(WIDE_HUNDRED_THIRTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"138"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_EIGHTH)
    EXPECTED_HUNDRED_THIRTY_EIGHTH=WIDE_HUNDRED_THIRTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<138;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_THIRTY_EIGHTH,bi_mul_small(QA_POWER,138-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 138-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_EIGHTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 139-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<138;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"139")
    expect_exact("wide original 139-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"137")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<138;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 139-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 139-digit to 140-digit transition at M=2^127-1 (V140).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5315 decimal digits; rejection rank 1; wrap 5278.
    WIDE_HUNDRED_THIRTY_NINTH=bi_mul(WIDE_HUNDRED_THIRTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"139"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_NINTH)
    EXPECTED_HUNDRED_THIRTY_NINTH=WIDE_HUNDRED_THIRTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<139;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_NINTH=bi_sub(EXPECTED_HUNDRED_THIRTY_NINTH,bi_mul_small(QA_POWER,139-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 139-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_NINTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 140-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_THIRTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<139;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"140")
    expect_exact("wide original 140-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"138")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<139;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 140-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 140-digit to 141-digit transition at M=2^127-1 (V141).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5353 decimal digits; rejection rank 1; wrap 5317.
    WIDE_HUNDRED_FORTIETH=bi_mul(WIDE_HUNDRED_THIRTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"140"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTIETH)
    EXPECTED_HUNDRED_FORTIETH=WIDE_HUNDRED_FORTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<140;QA_I++) {
        EXPECTED_HUNDRED_FORTIETH=bi_sub(EXPECTED_HUNDRED_FORTIETH,bi_mul_small(QA_POWER,140-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 140-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FORTIETH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 141-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FORTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<140;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"141")
    expect_exact("wide original 141-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"139")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<140;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 141-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 141-digit to 142-digit transition at M=2^127-1 (V142).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5391 decimal digits; rejection rank 1; wrap 5355.
    WIDE_HUNDRED_FORTY_FIRST=bi_mul(WIDE_HUNDRED_FORTIETH,M)
    STREAM_FIRST=bi_sub(M,"141"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_FIRST)
    EXPECTED_HUNDRED_FORTY_FIRST=WIDE_HUNDRED_FORTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<141;QA_I++) {
        EXPECTED_HUNDRED_FORTY_FIRST=bi_sub(EXPECTED_HUNDRED_FORTY_FIRST,bi_mul_small(QA_POWER,141-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 141-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 142-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FORTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<141;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"142")
    expect_exact("wide original 142-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"140")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<141;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 142-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 142-digit to 143-digit transition at M=2^127-1 (V143).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5429 decimal digits; rejection rank 1; wrap 5393.
    WIDE_HUNDRED_FORTY_SECOND=bi_mul(WIDE_HUNDRED_FORTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"142"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_SECOND)
    EXPECTED_HUNDRED_FORTY_SECOND=WIDE_HUNDRED_FORTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<142;QA_I++) {
        EXPECTED_HUNDRED_FORTY_SECOND=bi_sub(EXPECTED_HUNDRED_FORTY_SECOND,bi_mul_small(QA_POWER,142-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 142-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 143-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FORTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<142;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"143")
    expect_exact("wide original 143-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"141")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<142;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 143-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 143-digit to 144-digit transition at M=2^127-1 (V144).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5468 decimal digits; rejection rank 1; wrap 5431.
    WIDE_HUNDRED_FORTY_THIRD=bi_mul(WIDE_HUNDRED_FORTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"143"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_THIRD)
    EXPECTED_HUNDRED_FORTY_THIRD=WIDE_HUNDRED_FORTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<143;QA_I++) {
        EXPECTED_HUNDRED_FORTY_THIRD=bi_sub(EXPECTED_HUNDRED_FORTY_THIRD,bi_mul_small(QA_POWER,143-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 143-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 144-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FORTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<143;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"144")
    expect_exact("wide original 144-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"142")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<143;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 144-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 144-digit to 145-digit transition at M=2^127-1 (V145).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5506 decimal digits; rejection rank 1; wrap 5470.
    WIDE_HUNDRED_FORTY_FOURTH=bi_mul(WIDE_HUNDRED_FORTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"144"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_FOURTH)
    EXPECTED_HUNDRED_FORTY_FOURTH=WIDE_HUNDRED_FORTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<144;QA_I++) {
        EXPECTED_HUNDRED_FORTY_FOURTH=bi_sub(EXPECTED_HUNDRED_FORTY_FOURTH,bi_mul_small(QA_POWER,144-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 144-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 145-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FORTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<144;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"145")
    expect_exact("wide original 145-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"143")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<144;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 145-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 145-digit to 146-digit transition at M=2^127-1 (V146).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5544 decimal digits; rejection rank 1; wrap 5508.
    WIDE_HUNDRED_FORTY_FIFTH=bi_mul(WIDE_HUNDRED_FORTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"145"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_FIFTH)
    EXPECTED_HUNDRED_FORTY_FIFTH=WIDE_HUNDRED_FORTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<145;QA_I++) {
        EXPECTED_HUNDRED_FORTY_FIFTH=bi_sub(EXPECTED_HUNDRED_FORTY_FIFTH,bi_mul_small(QA_POWER,145-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 145-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 146-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FORTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<145;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"146")
    expect_exact("wide original 146-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"144")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<145;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 146-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)
    # 146-digit to 147-digit transition at M=2^127-1 (V147).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5582 decimal digits; rejection rank 1; wrap 5546.
    WIDE_HUNDRED_FORTY_SIXTH=bi_mul(WIDE_HUNDRED_FORTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"146"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_SIXTH)
    EXPECTED_HUNDRED_FORTY_SIXTH=WIDE_HUNDRED_FORTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<146;QA_I++) {
        EXPECTED_HUNDRED_FORTY_SIXTH=bi_sub(EXPECTED_HUNDRED_FORTY_SIXTH,bi_mul_small(QA_POWER,146-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 146-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 147-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FORTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<146;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"147")
    expect_exact("wide original 147-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"145")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<146;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 147-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 147-digit to 148-digit transition at M=2^127-1 (V148).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5620 decimal digits; rejection rank 1; wrap 5584.
    WIDE_HUNDRED_FORTY_SEVENTH=bi_mul(WIDE_HUNDRED_FORTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"147"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_SEVENTH)
    EXPECTED_HUNDRED_FORTY_SEVENTH=WIDE_HUNDRED_FORTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<147;QA_I++) {
        EXPECTED_HUNDRED_FORTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_FORTY_SEVENTH,bi_mul_small(QA_POWER,147-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 147-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_SEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 148-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FORTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<147;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"148")
    expect_exact("wide original 148-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"146")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<147;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 148-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 148-digit to 149-digit transition at M=2^127-1 (V149).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5659 decimal digits; rejection rank 1; wrap 5623.
    WIDE_HUNDRED_FORTY_EIGHTH=bi_mul(WIDE_HUNDRED_FORTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"148"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_EIGHTH)
    EXPECTED_HUNDRED_FORTY_EIGHTH=WIDE_HUNDRED_FORTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<148;QA_I++) {
        EXPECTED_HUNDRED_FORTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_FORTY_EIGHTH,bi_mul_small(QA_POWER,148-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 148-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_EIGHTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 149-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FORTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<148;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"149")
    expect_exact("wide original 149-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"147")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<148;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 149-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 149-digit to 150-digit transition at M=2^127-1 (V150).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5697 decimal digits; rejection rank 1; wrap 5661.
    WIDE_HUNDRED_FORTY_NINTH=bi_mul(WIDE_HUNDRED_FORTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"149"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_NINTH)
    EXPECTED_HUNDRED_FORTY_NINTH=WIDE_HUNDRED_FORTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<149;QA_I++) {
        EXPECTED_HUNDRED_FORTY_NINTH=bi_sub(EXPECTED_HUNDRED_FORTY_NINTH,bi_mul_small(QA_POWER,149-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 149-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_NINTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 150-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FORTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<149;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"150")
    expect_exact("wide original 150-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"148")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<149;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 150-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 150-digit to 151-digit transition at M=2^127-1 (V151).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5735 decimal digits; rejection rank 1; wrap 5699.
    WIDE_HUNDRED_FIFTIETH=bi_mul(WIDE_HUNDRED_FORTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"150"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTIETH)
    EXPECTED_HUNDRED_FIFTIETH=WIDE_HUNDRED_FIFTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<150;QA_I++) {
        EXPECTED_HUNDRED_FIFTIETH=bi_sub(EXPECTED_HUNDRED_FIFTIETH,bi_mul_small(QA_POWER,150-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 150-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTIETH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 151-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<150;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"151")
    expect_exact("wide original 151-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"149")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<150;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 151-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)
    # 151-digit to 152-digit transition at M=2^127-1 (V152).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5773 decimal digits; rejection rank 1; wrap 5737.
    WIDE_HUNDRED_FIFTY_FIRST=bi_mul(WIDE_HUNDRED_FIFTIETH,M)
    STREAM_FIRST=bi_sub(M,"151"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTY_FIRST)
    EXPECTED_HUNDRED_FIFTY_FIRST=WIDE_HUNDRED_FIFTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<151;QA_I++) {
        EXPECTED_HUNDRED_FIFTY_FIRST=bi_sub(EXPECTED_HUNDRED_FIFTY_FIRST,bi_mul_small(QA_POWER,151-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 151-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 152-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<151;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"152")
    expect_exact("wide original 152-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"150")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<151;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 152-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 152-digit to 153-digit transition at M=2^127-1 (V153).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5812 decimal digits; rejection rank 1; wrap 5776.
    WIDE_HUNDRED_FIFTY_SECOND=bi_mul(WIDE_HUNDRED_FIFTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"152"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTY_SECOND)
    EXPECTED_HUNDRED_FIFTY_SECOND=WIDE_HUNDRED_FIFTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<152;QA_I++) {
        EXPECTED_HUNDRED_FIFTY_SECOND=bi_sub(EXPECTED_HUNDRED_FIFTY_SECOND,bi_mul_small(QA_POWER,152-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 152-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 153-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<152;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"153")
    expect_exact("wide original 153-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"151")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<152;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 153-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 153-digit to 154-digit transition at M=2^127-1 (V154).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5850 decimal digits; rejection rank 1; wrap 5814.
    WIDE_HUNDRED_FIFTY_THIRD=bi_mul(WIDE_HUNDRED_FIFTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"153"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTY_THIRD)
    EXPECTED_HUNDRED_FIFTY_THIRD=WIDE_HUNDRED_FIFTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<153;QA_I++) {
        EXPECTED_HUNDRED_FIFTY_THIRD=bi_sub(EXPECTED_HUNDRED_FIFTY_THIRD,bi_mul_small(QA_POWER,153-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 153-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 154-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<153;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"154")
    expect_exact("wide original 154-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"152")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<153;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 154-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 154-digit to 155-digit transition at M=2^127-1 (V155).
    # Independent reverse-Horner BigInt vs weighted sums: 4/4.
    # Boundary/backward 5888 decimal digits; rejection rank 1; wrap 5852.
    WIDE_HUNDRED_FIFTY_FOURTH=bi_mul(WIDE_HUNDRED_FIFTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"154"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTY_FOURTH)
    EXPECTED_HUNDRED_FIFTY_FOURTH=WIDE_HUNDRED_FIFTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<154;QA_I++) {
        EXPECTED_HUNDRED_FIFTY_FOURTH=bi_sub(EXPECTED_HUNDRED_FIFTY_FOURTH,bi_mul_small(QA_POWER,154-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 154-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 155-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<154;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"155")
    expect_exact("wide original 155-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"153")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<154;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 155-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)


    # 155-digit to 156-digit transition at M=2^127-1 (V156).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 5926 decimal digits; rejection rank 1; wrap 5890.
    WIDE_HUNDRED_FIFTY_FIFTH=bi_mul(WIDE_HUNDRED_FIFTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"155"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTY_FIFTH)
    EXPECTED_HUNDRED_FIFTY_FIFTH=WIDE_HUNDRED_FIFTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<155;QA_I++) {
        EXPECTED_HUNDRED_FIFTY_FIFTH=bi_sub(EXPECTED_HUNDRED_FIFTY_FIFTH,bi_mul_small(QA_POWER,155-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 155-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 156-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<155;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"156")
    expect_exact("wide original 156-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"154")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<155;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 156-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 156-digit to 157-digit transition at M=2^127-1 (V157).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 5965 decimal digits; rejection rank 1; wrap 5928.
    WIDE_HUNDRED_FIFTY_SIXTH=bi_mul(WIDE_HUNDRED_FIFTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"156"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTY_SIXTH)
    EXPECTED_HUNDRED_FIFTY_SIXTH=WIDE_HUNDRED_FIFTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<156;QA_I++) {
        EXPECTED_HUNDRED_FIFTY_SIXTH=bi_sub(EXPECTED_HUNDRED_FIFTY_SIXTH,bi_mul_small(QA_POWER,156-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 156-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 157-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<156;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"157")
    expect_exact("wide original 157-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"155")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<156;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 157-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 157-digit to 158-digit transition at M=2^127-1 (V158).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6003 decimal digits; rejection rank 1; wrap 5967.
    WIDE_HUNDRED_FIFTY_SEVENTH=bi_mul(WIDE_HUNDRED_FIFTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"157"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTY_SEVENTH)
    EXPECTED_HUNDRED_FIFTY_SEVENTH=WIDE_HUNDRED_FIFTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<157;QA_I++) {
        EXPECTED_HUNDRED_FIFTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_FIFTY_SEVENTH,bi_mul_small(QA_POWER,157-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 157-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_SEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 158-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<157;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"158")
    expect_exact("wide original 158-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"156")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<157;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 158-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 158-digit to 159-digit transition at M=2^127-1 (V159).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6041 decimal digits; rejection rank 1; wrap 6005.
    WIDE_HUNDRED_FIFTY_EIGHTH=bi_mul(WIDE_HUNDRED_FIFTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"158"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTY_EIGHTH)
    EXPECTED_HUNDRED_FIFTY_EIGHTH=WIDE_HUNDRED_FIFTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<158;QA_I++) {
        EXPECTED_HUNDRED_FIFTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_FIFTY_EIGHTH,bi_mul_small(QA_POWER,158-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 158-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_EIGHTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 159-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<158;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"159")
    expect_exact("wide original 159-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"157")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<158;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 159-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 159-digit to 160-digit transition at M=2^127-1 (V160).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6079 decimal digits; rejection rank 1; wrap 6043.
    WIDE_HUNDRED_FIFTY_NINTH=bi_mul(WIDE_HUNDRED_FIFTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"159"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTY_NINTH)
    EXPECTED_HUNDRED_FIFTY_NINTH=WIDE_HUNDRED_FIFTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<159;QA_I++) {
        EXPECTED_HUNDRED_FIFTY_NINTH=bi_sub(EXPECTED_HUNDRED_FIFTY_NINTH,bi_mul_small(QA_POWER,159-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 159-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_NINTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 160-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_FIFTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<159;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"160")
    expect_exact("wide original 160-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"158")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<159;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 160-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 160-digit to 161-digit transition at M=2^127-1 (V161).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6117 decimal digits; rejection rank 1; wrap 6081.
    WIDE_HUNDRED_SIXTIETH=bi_mul(WIDE_HUNDRED_FIFTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"160"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTIETH)
    EXPECTED_HUNDRED_SIXTIETH=WIDE_HUNDRED_SIXTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<160;QA_I++) {
        EXPECTED_HUNDRED_SIXTIETH=bi_sub(EXPECTED_HUNDRED_SIXTIETH,bi_mul_small(QA_POWER,160-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 160-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTIETH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 161-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<160;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"161")
    expect_exact("wide original 161-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"159")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<160;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 161-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 161-digit to 162-digit transition at M=2^127-1 (V162).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6156 decimal digits; rejection rank 1; wrap 6120.
    WIDE_HUNDRED_SIXTY_FIRST=bi_mul(WIDE_HUNDRED_SIXTIETH,M)
    STREAM_FIRST=bi_sub(M,"161"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTY_FIRST)
    EXPECTED_HUNDRED_SIXTY_FIRST=WIDE_HUNDRED_SIXTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<161;QA_I++) {
        EXPECTED_HUNDRED_SIXTY_FIRST=bi_sub(EXPECTED_HUNDRED_SIXTY_FIRST,bi_mul_small(QA_POWER,161-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 161-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 162-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<161;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"162")
    expect_exact("wide original 162-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"160")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<161;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 162-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 162-digit to 163-digit transition at M=2^127-1 (V163).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6194 decimal digits; rejection rank 1; wrap 6158.
    WIDE_HUNDRED_SIXTY_SECOND=bi_mul(WIDE_HUNDRED_SIXTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"162"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTY_SECOND)
    EXPECTED_HUNDRED_SIXTY_SECOND=WIDE_HUNDRED_SIXTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<162;QA_I++) {
        EXPECTED_HUNDRED_SIXTY_SECOND=bi_sub(EXPECTED_HUNDRED_SIXTY_SECOND,bi_mul_small(QA_POWER,162-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 162-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 163-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<162;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"163")
    expect_exact("wide original 163-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"161")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<162;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 163-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 163-digit to 164-digit transition at M=2^127-1 (V164).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6232 decimal digits; rejection rank 1; wrap 6196.
    WIDE_HUNDRED_SIXTY_THIRD=bi_mul(WIDE_HUNDRED_SIXTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"163"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTY_THIRD)
    EXPECTED_HUNDRED_SIXTY_THIRD=WIDE_HUNDRED_SIXTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<163;QA_I++) {
        EXPECTED_HUNDRED_SIXTY_THIRD=bi_sub(EXPECTED_HUNDRED_SIXTY_THIRD,bi_mul_small(QA_POWER,163-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 163-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 164-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<163;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"164")
    expect_exact("wide original 164-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"162")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<163;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 164-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 164-digit to 165-digit transition at M=2^127-1 (V165).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6270 decimal digits; rejection rank 1; wrap 6234.
    WIDE_HUNDRED_SIXTY_FOURTH=bi_mul(WIDE_HUNDRED_SIXTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"164"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTY_FOURTH)
    EXPECTED_HUNDRED_SIXTY_FOURTH=WIDE_HUNDRED_SIXTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<164;QA_I++) {
        EXPECTED_HUNDRED_SIXTY_FOURTH=bi_sub(EXPECTED_HUNDRED_SIXTY_FOURTH,bi_mul_small(QA_POWER,164-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 164-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 165-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<164;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"165")
    expect_exact("wide original 165-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"163")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<164;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 165-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 165-digit to 166-digit transition at M=2^127-1 (V166).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6309 decimal digits; rejection rank 1; wrap 6273.
    WIDE_HUNDRED_SIXTY_FIFTH=bi_mul(WIDE_HUNDRED_SIXTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"165"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTY_FIFTH)
    EXPECTED_HUNDRED_SIXTY_FIFTH=WIDE_HUNDRED_SIXTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<165;QA_I++) {
        EXPECTED_HUNDRED_SIXTY_FIFTH=bi_sub(EXPECTED_HUNDRED_SIXTY_FIFTH,bi_mul_small(QA_POWER,165-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 165-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 166-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<165;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"166")
    expect_exact("wide original 166-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"164")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<165;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 166-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 166-digit to 167-digit transition at M=2^127-1 (V167).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6347 decimal digits; rejection rank 1; wrap 6311.
    WIDE_HUNDRED_SIXTY_SIXTH=bi_mul(WIDE_HUNDRED_SIXTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"166"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTY_SIXTH)
    EXPECTED_HUNDRED_SIXTY_SIXTH=WIDE_HUNDRED_SIXTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<166;QA_I++) {
        EXPECTED_HUNDRED_SIXTY_SIXTH=bi_sub(EXPECTED_HUNDRED_SIXTY_SIXTH,bi_mul_small(QA_POWER,166-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 166-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 167-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<166;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"167")
    expect_exact("wide original 167-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"165")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<166;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 167-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 167-digit to 168-digit transition at M=2^127-1 (V168).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6385 decimal digits; rejection rank 1; wrap 6349.
    WIDE_HUNDRED_SIXTY_SEVENTH=bi_mul(WIDE_HUNDRED_SIXTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"167"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTY_SEVENTH)
    EXPECTED_HUNDRED_SIXTY_SEVENTH=WIDE_HUNDRED_SIXTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<167;QA_I++) {
        EXPECTED_HUNDRED_SIXTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_SIXTY_SEVENTH,bi_mul_small(QA_POWER,167-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 167-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_SEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 168-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTY_SEVENTH
    QA_POWER=M
    for (QA_I=1;QA_I<167;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"168")
    expect_exact("wide original 168-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"166")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<167;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 168-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 168-digit to 169-digit transition at M=2^127-1 (V169).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6423 decimal digits; rejection rank 1; wrap 6387.
    WIDE_HUNDRED_SIXTY_EIGHTH=bi_mul(WIDE_HUNDRED_SIXTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"168"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTY_EIGHTH)
    EXPECTED_HUNDRED_SIXTY_EIGHTH=WIDE_HUNDRED_SIXTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<168;QA_I++) {
        EXPECTED_HUNDRED_SIXTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_SIXTY_EIGHTH,bi_mul_small(QA_POWER,168-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 168-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_EIGHTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 169-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTY_EIGHTH
    QA_POWER=M
    for (QA_I=1;QA_I<168;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"169")
    expect_exact("wide original 169-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"167")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<168;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 169-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 169-digit to 170-digit transition at M=2^127-1 (V170).
    # Independent JS BigInt reverse-Horner vs weighted sums: 4/4.
    # Boundary/backward 6462 decimal digits; rejection rank 1; wrap 6425.
    WIDE_HUNDRED_SIXTY_NINTH=bi_mul(WIDE_HUNDRED_SIXTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"169"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTY_NINTH)
    EXPECTED_HUNDRED_SIXTY_NINTH=WIDE_HUNDRED_SIXTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<169;QA_I++) {
        EXPECTED_HUNDRED_SIXTY_NINTH=bi_sub(EXPECTED_HUNDRED_SIXTY_NINTH,bi_mul_small(QA_POWER,169-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 169-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_NINTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 170-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SIXTY_NINTH
    QA_POWER=M
    for (QA_I=1;QA_I<169;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"170")
    expect_exact("wide original 170-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"168")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<169;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 170-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 170-digit to 171-digit transition at M=2^127-1 (V171).
    # Independent JS BigInt reverse-Horner vs weighted sums vs closed-form rank: 4/4.
    # Boundary/backward 6500 decimal digits; rejection rank 1; wrap 6464.
    WIDE_HUNDRED_SEVENTIETH=bi_mul(WIDE_HUNDRED_SIXTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"170"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTIETH)
    EXPECTED_HUNDRED_SEVENTIETH=WIDE_HUNDRED_SEVENTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<170;QA_I++) {
        EXPECTED_HUNDRED_SEVENTIETH=bi_sub(EXPECTED_HUNDRED_SEVENTIETH,bi_mul_small(QA_POWER,170-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 170-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTIETH)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 171-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SEVENTIETH
    QA_POWER=M
    for (QA_I=1;QA_I<170;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"171")
    expect_exact("wide original 171-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"169")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<170;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 171-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 171-digit to 172-digit transition at M=2^127-1 (V172).
    # Independent JS BigInt reverse-Horner vs weighted sums vs closed-form rank: 4/4.
    # Boundary/backward 6538 decimal digits; rejection rank 1; wrap 6502.
    WIDE_HUNDRED_SEVENTY_FIRST=bi_mul(WIDE_HUNDRED_SEVENTIETH,M)
    STREAM_FIRST=bi_sub(M,"171"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTY_FIRST)
    EXPECTED_HUNDRED_SEVENTY_FIRST=WIDE_HUNDRED_SEVENTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<171;QA_I++) {
        EXPECTED_HUNDRED_SEVENTY_FIRST=bi_sub(EXPECTED_HUNDRED_SEVENTY_FIRST,bi_mul_small(QA_POWER,171-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 171-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 172-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SEVENTY_FIRST
    QA_POWER=M
    for (QA_I=1;QA_I<171;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"172")
    expect_exact("wide original 172-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"170")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<171;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 172-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # 172-digit to 173-digit transition at M=2^127-1 (V173).
    # Independent JS BigInt reverse-Horner vs weighted sums vs closed-form rank: 4/4.
    # Boundary/backward 6576 decimal digits; rejection rank 1; wrap 6540.
    WIDE_HUNDRED_SEVENTY_SECOND=bi_mul(WIDE_HUNDRED_SEVENTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"172"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTY_SECOND)
    EXPECTED_HUNDRED_SEVENTY_SECOND=WIDE_HUNDRED_SEVENTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<172;QA_I++) {
        EXPECTED_HUNDRED_SEVENTY_SECOND=bi_sub(EXPECTED_HUNDRED_SEVENTY_SECOND,bi_mul_small(QA_POWER,172-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 172-digit boundary", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("wide original 173-digit forward rejection", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SEVENTY_SECOND
    QA_POWER=M
    for (QA_I=1;QA_I<172;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"173")
    expect_exact("wide original 173-digit backward acceptance", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"171")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<172;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("wide original 173-digit forward wrap", CHOSEN_RANK, EXPECTED_WRAP)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v174() == 1) {
    # Overgang frå 173 til 174 siffer ved M=2^127-1 (V174).
    # Uavhengig JS BigInt: omvend Horner-metode, vekta summar og rang i lukka form: 4/4.
    # Grense/bakover 6614 desimalsiffer; avvisingsrang 1; omslag 6578.
    WIDE_HUNDRED_SEVENTY_THIRD=bi_mul(WIDE_HUNDRED_SEVENTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"173"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTY_THIRD)
    EXPECTED_HUNDRED_SEVENTY_THIRD=WIDE_HUNDRED_SEVENTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<173;QA_I++) {
        EXPECTED_HUNDRED_SEVENTY_THIRD=bi_sub(EXPECTED_HUNDRED_SEVENTY_THIRD,bi_mul_small(QA_POWER,173-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("vid opphavleg 173-siffergrense", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("vid opphavleg 174-siffer avvising framover", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SEVENTY_THIRD
    QA_POWER=M
    for (QA_I=1;QA_I<173;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"174")
    expect_exact("vid opphavleg 174-siffer godkjenning bakover", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"172")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<173;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("vid opphavleg 174-siffer omslag framover", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v174() == 2) {
        sprakny_v174()
    }


    # Overgang frå 174 til 175 siffer ved M=2^127-1 (V175).
    # Uavhengig JS BigInt: omvend Horner-metode, vekta summar og rang i lukka form: 4/4.
    # Grense/bakover 6653 desimalsiffer; avvisingsrang 1; omslag 6617.
    WIDE_HUNDRED_SEVENTY_FOURTH=bi_mul(sprakgrunnlag_v175(WIDE_HUNDRED_SEVENTY_SECOND,M),M)
    STREAM_FIRST=bi_sub(M,"174"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTY_FOURTH)
    EXPECTED_HUNDRED_SEVENTY_FOURTH=WIDE_HUNDRED_SEVENTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<174;QA_I++) {
        EXPECTED_HUNDRED_SEVENTY_FOURTH=bi_sub(EXPECTED_HUNDRED_SEVENTY_FOURTH,bi_mul_small(QA_POWER,174-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("vid opphavleg 174-siffergrense", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("vid opphavleg 175-siffer avvising framover", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SEVENTY_FOURTH
    QA_POWER=M
    for (QA_I=1;QA_I<174;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"175")
    expect_exact("vid opphavleg 175-siffer godkjenning bakover", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"173")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<174;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("vid opphavleg 175-siffer omslag framover", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 175 til 176 siffer ved M=2^127-1 (V175).
    # Uavhengig JS BigInt: omvend Horner-metode, vekta summar og rang i lukka form: 4/4.
    # Grense/bakover 6691 desimalsiffer; avvisingsrang 1; omslag 6655.
    WIDE_HUNDRED_SEVENTY_FIFTH=bi_mul(WIDE_HUNDRED_SEVENTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"175"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTY_FIFTH)
    EXPECTED_HUNDRED_SEVENTY_FIFTH=WIDE_HUNDRED_SEVENTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<175;QA_I++) {
        EXPECTED_HUNDRED_SEVENTY_FIFTH=bi_sub(EXPECTED_HUNDRED_SEVENTY_FIFTH,bi_mul_small(QA_POWER,175-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("vid opphavleg 175-siffergrense", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("vid opphavleg 176-siffer avvising framover", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SEVENTY_FIFTH
    QA_POWER=M
    for (QA_I=1;QA_I<175;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"176")
    expect_exact("vid opphavleg 176-siffer godkjenning bakover", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"174")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<175;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("vid opphavleg 176-siffer omslag framover", CHOSEN_RANK, EXPECTED_WRAP)

    if (FAILURES) {
        printf "FAIL: %d of %d AWK native boundary assertions\n", FAILURES, CASES
        exit 1
    }
    printf "PASS: %d AWK native boundary assertions\n", CASES
}
