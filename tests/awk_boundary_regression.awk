# Innebygd grenseregresjon for den normative AWK+nynorsk-referansen.
# Køyring: awk -f src/bigint.awk -f src/normative_oracle.awk -f tests/awk_boundary_regression.awk

function expect_exact(label, actual, expected) {
    CASES++
    # Legg til strengprefiks for å hindre at AWK mistar siffer ved samanlikning av talstrengar.
    if (("x" actual) != ("x" expected)) {
        printf "FEIL %s: fekk %s; venta %s\n", label, actual, expected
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

# Ny gjennomføring av V174-prøvene med dei opphavlege kontrolluttrykka.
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
        expect_exact("brei grense ved opphavleg M^173 (173 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_THIRD)
    
        WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_THIRD,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^173+1 (174 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^173+1 (174 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"172")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<173;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^173+1 (174 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    
}

# Vegval for den språklege rettinga av V173 (ee018701d8beb26d685c50a02f13beaac825bb8c).
function sprakveg_v173() {
    return 2
}
function sprakgrunnlag_v174(forrige, modulus) {
    if (sprakveg_v173() == 0) return bi_mul(forrige,modulus)
    return WIDE_HUNDRED_SEVENTY_SECOND
}

# Ny gjennomføring av V173-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v173() {
        WIDE_HUNDRED_SEVENTY_SECOND=bi_mul(WIDE_HUNDRED_SEVENTY_FIRST,M)
        STREAM_FIRST=bi_sub(M,"172"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SEVENTY_SECOND)
        EXPECTED_HUNDRED_SEVENTY_SECOND=WIDE_HUNDRED_SEVENTY_SECOND
        QA_POWER="1"
        for (QA_I=0;QA_I<172;QA_I++) {
            EXPECTED_HUNDRED_SEVENTY_SECOND=bi_sub(EXPECTED_HUNDRED_SEVENTY_SECOND,bi_mul_small(QA_POWER,172-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^172 (172 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_SECOND)
        WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_SECOND,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^172+1 (173 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^172+1 (173 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"171")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<172;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^172+1 (173 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V172 (a879234dc595f9debecde3a9128881ea0e945ebb).
function sprakveg_v172() {
    return 2
}
function sprakgrunnlag_v173(forrige, modulus) {
    if (sprakveg_v172() == 0) return bi_mul(forrige,modulus)
    return WIDE_HUNDRED_SEVENTY_FIRST
}

# Ny gjennomføring av V172-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v172() {
        WIDE_HUNDRED_SEVENTY_FIRST=bi_mul(WIDE_HUNDRED_SEVENTIETH,M)
        STREAM_FIRST=bi_sub(M,"171"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SEVENTY_FIRST)
        EXPECTED_HUNDRED_SEVENTY_FIRST=WIDE_HUNDRED_SEVENTY_FIRST
        QA_POWER="1"
        for (QA_I=0;QA_I<171;QA_I++) {
            EXPECTED_HUNDRED_SEVENTY_FIRST=bi_sub(EXPECTED_HUNDRED_SEVENTY_FIRST,bi_mul_small(QA_POWER,171-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^171 (171 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_FIRST)
        WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_FIRST,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^171+1 (172 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^171+1 (172 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"170")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<171;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^171+1 (172 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V171 (9442b0c5b6e0cb18ec96266303e501732d1e2676).
function sprakveg_v171() {
    return 2
}
function sprakgrunnlag_v172(forrige, modulus) {
    if (sprakveg_v171() == 0) return bi_mul(forrige,modulus)
    return WIDE_HUNDRED_SEVENTIETH
}

# Ny gjennomføring av V171-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v171() {
        WIDE_HUNDRED_SEVENTIETH=bi_mul(WIDE_HUNDRED_SIXTY_NINTH,M)
        STREAM_FIRST=bi_sub(M,"170"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SEVENTIETH)
        EXPECTED_HUNDRED_SEVENTIETH=WIDE_HUNDRED_SEVENTIETH
        QA_POWER="1"
        for (QA_I=0;QA_I<170;QA_I++) {
            EXPECTED_HUNDRED_SEVENTIETH=bi_sub(EXPECTED_HUNDRED_SEVENTIETH,bi_mul_small(QA_POWER,170-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^170 (170 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTIETH)
        WIDE_N=bi_add(WIDE_HUNDRED_SEVENTIETH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^170+1 (171 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^170+1 (171 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"169")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<170;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^170+1 (171 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V170.
function sprakveg_v170() {
    return 2
}
function sprakgrunnlag_v171(forrige, modulus) {
    if (sprakveg_v170() != 0) return WIDE_HUNDRED_SIXTY_NINTH
    return bi_mul(forrige,modulus)
}
# Ny gjennomføring av V170-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v170() {
        # Overgang frå 169 til 170 siffer ved M=2^127−1 (V170).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6462 desimalsiffer; avvisingsrang: 1; framoveromslag: 6425 siffer.
        WIDE_HUNDRED_SIXTY_NINTH=bi_mul(WIDE_HUNDRED_SIXTY_EIGHTH,M)
        STREAM_FIRST=bi_sub(M,"169"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_NINTH)
        EXPECTED_HUNDRED_SIXTY_NINTH=WIDE_HUNDRED_SIXTY_NINTH
        QA_POWER="1"
        for (QA_I=0;QA_I<169;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_NINTH=bi_sub(EXPECTED_HUNDRED_SIXTY_NINTH,bi_mul_small(QA_POWER,169-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^169 (169 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_NINTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_NINTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^169+1 (170 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^169+1 (170 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"168")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<169;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^169+1 (170 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}


# Vegval for den språklege rettinga av V169.
function sprakveg_v169() {
    return 2
}
function sprakgrunnlag_v170(forrige, modulus) {
    if (sprakveg_v169() != 0) return WIDE_HUNDRED_SIXTY_EIGHTH
    return bi_mul(forrige,modulus)
}
# Ny gjennomføring av V169-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v169() {
        # Overgang frå 168 til 169 siffer ved M=2^127−1 (V169).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6423 desimalsiffer; avvisingsrang: 1; framoveromslag: 6387 siffer.
        WIDE_HUNDRED_SIXTY_EIGHTH=bi_mul(WIDE_HUNDRED_SIXTY_SEVENTH,M)
        STREAM_FIRST=bi_sub(M,"168"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_EIGHTH)
        EXPECTED_HUNDRED_SIXTY_EIGHTH=WIDE_HUNDRED_SIXTY_EIGHTH
        QA_POWER="1"
        for (QA_I=0;QA_I<168;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_SIXTY_EIGHTH,bi_mul_small(QA_POWER,168-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^168 (168 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_EIGHTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_EIGHTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^168+1 (169 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^168+1 (169 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"167")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<168;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^168+1 (169 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}


# Vegval for den språklege rettinga av V168.
function sprakveg_v168() {
    return 2
}
function sprakgrunnlag_v169(forrige, modulus) {
    if (sprakveg_v168() != 0) return WIDE_HUNDRED_SIXTY_SEVENTH
    return bi_mul(forrige,modulus)
}
# Ny gjennomføring av V168-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v168() {
        # Overgang frå 167 til 168 siffer ved M=2^127−1 (V168).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6385 desimalsiffer; avvisingsrang: 1; framoveromslag: 6349 siffer.
        WIDE_HUNDRED_SIXTY_SEVENTH=bi_mul(WIDE_HUNDRED_SIXTY_SIXTH,M)
        STREAM_FIRST=bi_sub(M,"167"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_SEVENTH)
        EXPECTED_HUNDRED_SIXTY_SEVENTH=WIDE_HUNDRED_SIXTY_SEVENTH
        QA_POWER="1"
        for (QA_I=0;QA_I<167;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_SIXTY_SEVENTH,bi_mul_small(QA_POWER,167-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^167 (167 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_SEVENTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_SEVENTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^167+1 (168 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^167+1 (168 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"166")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<167;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^167+1 (168 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}


# Vegval for den språklege rettinga av V167.
function sprakveg_v167() {
    return 2
}
function sprakgrunnlag_v168(forrige, modulus) {
    if (sprakveg_v167() != 0) return WIDE_HUNDRED_SIXTY_SIXTH
    return bi_mul(forrige,modulus)
}
# Ny gjennomføring av V167-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v167() {
        # Overgang frå 166 til 167 siffer ved M=2^127−1 (V167).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6347 desimalsiffer; avvisingsrang: 1; framoveromslag: 6311 siffer.
        WIDE_HUNDRED_SIXTY_SIXTH=bi_mul(WIDE_HUNDRED_SIXTY_FIFTH,M)
        STREAM_FIRST=bi_sub(M,"166"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_SIXTH)
        EXPECTED_HUNDRED_SIXTY_SIXTH=WIDE_HUNDRED_SIXTY_SIXTH
        QA_POWER="1"
        for (QA_I=0;QA_I<166;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_SIXTH=bi_sub(EXPECTED_HUNDRED_SIXTY_SIXTH,bi_mul_small(QA_POWER,166-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^166 (166 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_SIXTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_SIXTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^166+1 (167 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^166+1 (167 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"165")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<166;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^166+1 (167 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}


# Vegval for den språklege rettinga av V166.
function sprakveg_v166() {
    return 2
}
function sprakgrunnlag_v167(forrige, modulus) {
    if (sprakveg_v166() != 0) return WIDE_HUNDRED_SIXTY_FIFTH
    return bi_mul(forrige,modulus)
}
# Ny gjennomføring av V166-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v166() {
        # Overgang frå 165 til 166 siffer ved M=2^127−1 (V166).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6309 desimalsiffer; avvisingsrang: 1; framoveromslag: 6273 siffer.
        WIDE_HUNDRED_SIXTY_FIFTH=bi_mul(WIDE_HUNDRED_SIXTY_FOURTH,M)
        STREAM_FIRST=bi_sub(M,"165"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_FIFTH)
        EXPECTED_HUNDRED_SIXTY_FIFTH=WIDE_HUNDRED_SIXTY_FIFTH
        QA_POWER="1"
        for (QA_I=0;QA_I<165;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_FIFTH=bi_sub(EXPECTED_HUNDRED_SIXTY_FIFTH,bi_mul_small(QA_POWER,165-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^165 (165 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_FIFTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_FIFTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^165+1 (166 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^165+1 (166 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"164")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<165;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^165+1 (166 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}


# Vegval for den språklege rettinga av V165.
function sprakveg_v165() {
    return 2
}
function sprakgrunnlag_v166(forrige, modulus) {
    if (sprakveg_v165() != 0) return WIDE_HUNDRED_SIXTY_FOURTH
    return bi_mul(forrige,modulus)
}
# Ny gjennomføring av V165-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v165() {
        # Overgang frå 164 til 165 siffer ved M=2^127−1 (V165).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6270 desimalsiffer; avvisingsrang: 1; framoveromslag: 6234 siffer.
        WIDE_HUNDRED_SIXTY_FOURTH=bi_mul(WIDE_HUNDRED_SIXTY_THIRD,M)
        STREAM_FIRST=bi_sub(M,"164"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_FOURTH)
        EXPECTED_HUNDRED_SIXTY_FOURTH=WIDE_HUNDRED_SIXTY_FOURTH
        QA_POWER="1"
        for (QA_I=0;QA_I<164;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_FOURTH=bi_sub(EXPECTED_HUNDRED_SIXTY_FOURTH,bi_mul_small(QA_POWER,164-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^164 (164 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_FOURTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_FOURTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^164+1 (165 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^164+1 (165 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"163")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<164;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^164+1 (165 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}


# Vegval for den språklege rettinga av V164 (cfbf95dcdd9207376dec32db38c89bed1a8bffd3).
function sprakveg_v164() {
    return 2
}
function sprakgrunnlag_v165(forrige, modulus) {
    if (sprakveg_v164() != 0) return WIDE_HUNDRED_SIXTY_THIRD
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V164-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v164() {
        # Overgang frå 163 til 164 siffer ved M=2^127−1 (V164).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6232 desimalsiffer; avvisingsrang: 1; framoveromslag: 6196 siffer.
        WIDE_HUNDRED_SIXTY_THIRD=bi_mul(WIDE_HUNDRED_SIXTY_SECOND,M)
        STREAM_FIRST=bi_sub(M,"163"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_THIRD)
        EXPECTED_HUNDRED_SIXTY_THIRD=WIDE_HUNDRED_SIXTY_THIRD
        QA_POWER="1"
        for (QA_I=0;QA_I<163;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_THIRD=bi_sub(EXPECTED_HUNDRED_SIXTY_THIRD,bi_mul_small(QA_POWER,163-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^163 (163 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_THIRD)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_THIRD,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^163+1 (164 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^163+1 (164 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"162")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<163;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^163+1 (164 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V163 (fde410013832c279252dac5fd82026231a787b53).
function sprakveg_v163() {
    return 2
}
function sprakgrunnlag_v164(forrige, modulus) {
    if (sprakveg_v163() != 0) return WIDE_HUNDRED_SIXTY_SECOND
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V163-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v163() {
        # Overgang frå 162 til 163 siffer ved M=2^127−1 (V163).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6194 desimalsiffer; avvisingsrang: 1; framoveromslag: 6158 siffer.
        WIDE_HUNDRED_SIXTY_SECOND=bi_mul(WIDE_HUNDRED_SIXTY_FIRST,M)
        STREAM_FIRST=bi_sub(M,"162"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_SECOND)
        EXPECTED_HUNDRED_SIXTY_SECOND=WIDE_HUNDRED_SIXTY_SECOND
        QA_POWER="1"
        for (QA_I=0;QA_I<162;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_SECOND=bi_sub(EXPECTED_HUNDRED_SIXTY_SECOND,bi_mul_small(QA_POWER,162-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^162 (162 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_SECOND)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_SECOND,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^162+1 (163 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^162+1 (163 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"161")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<162;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^162+1 (163 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V162 (f4df4f307c5e49e584403cd86dc83931868a990f).
function sprakveg_v162() {
    return 2
}
function sprakgrunnlag_v163(forrige, modulus) {
    if (sprakveg_v162() != 0) return WIDE_HUNDRED_SIXTY_FIRST
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V162-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v162() {
        # Overgang frå 161 til 162 siffer ved M=2^127−1 (V162).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6156 desimalsiffer; avvisingsrang: 1; framoveromslag: 6120 siffer.
        WIDE_HUNDRED_SIXTY_FIRST=bi_mul(WIDE_HUNDRED_SIXTIETH,M)
        STREAM_FIRST=bi_sub(M,"161"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_FIRST)
        EXPECTED_HUNDRED_SIXTY_FIRST=WIDE_HUNDRED_SIXTY_FIRST
        QA_POWER="1"
        for (QA_I=0;QA_I<161;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_FIRST=bi_sub(EXPECTED_HUNDRED_SIXTY_FIRST,bi_mul_small(QA_POWER,161-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^161 (161 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_FIRST)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_FIRST,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^161+1 (162 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^161+1 (162 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"160")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<161;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^161+1 (162 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for plasseringa av V161-prøvene (563adac126111b6ae64ce43f8f0bfbc7ebc4ddf4).
function sprakplass_v161() {
    return 2
}

# Køyr V161-prøvene gjennom den nye plasseringa.
function sprakflytt_v161() {
        # Overgang frå 160 til 161 siffer ved M=2^127−1 (V161).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6117 desimalsiffer; avvisingsrang: 1; framoveromslag: 6081 siffer.
        WIDE_HUNDRED_SIXTIETH=bi_mul(WIDE_HUNDRED_FIFTY_NINTH,M)
        STREAM_FIRST=bi_sub(M,"160"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTIETH)
        EXPECTED_HUNDRED_SIXTIETH=WIDE_HUNDRED_SIXTIETH
        QA_POWER="1"
        for (QA_I=0;QA_I<160;QA_I++) {
            EXPECTED_HUNDRED_SIXTIETH=bi_sub(EXPECTED_HUNDRED_SIXTIETH,bi_mul_small(QA_POWER,160-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^160 (160 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTIETH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTIETH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"159")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<160;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for tilbakeføringa av V161-tillegget (e281e16fca4d4522234184b26e53744f219d5934).
function spraktillegg_v161() {
    return 2
}
function sprakgrunnlag_v162(forrige, modulus) {
    if (spraktillegg_v161() != 0) return WIDE_HUNDRED_SIXTIETH
    return bi_mul(forrige,modulus)
}

# Gjennomfør tillegget på nytt gjennom den bevarte plasseringsvegen.
function spraktilleggny_v161() {
    if (sprakplass_v161() == 2) sprakflytt_v161()
}

# Vegval for den språklege rettinga av V160 (3820ddda48bffa8ac00a4c6acc440b1dca6e7714).
function sprakveg_v160() {
    return 2
}
function sprakgrunnlag_v161(forrige, modulus) {
    if (sprakveg_v160() != 0) return WIDE_HUNDRED_FIFTY_NINTH
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V160-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v160() {
        # Overgang frå 159 til 160 siffer ved M=2^127−1 (V160).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6079 desimalsiffer; avvisingsrang: 1; framoveromslag: 6043 siffer.
        WIDE_HUNDRED_FIFTY_NINTH=bi_mul(WIDE_HUNDRED_FIFTY_EIGHTH,M)
        STREAM_FIRST=bi_sub(M,"159"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_NINTH)
        EXPECTED_HUNDRED_FIFTY_NINTH=WIDE_HUNDRED_FIFTY_NINTH
        QA_POWER="1"
        for (QA_I=0;QA_I<159;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_NINTH=bi_sub(EXPECTED_HUNDRED_FIFTY_NINTH,bi_mul_small(QA_POWER,159-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^159 (159 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_NINTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_NINTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^159+1 (160 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^159+1 (160 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"158")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<159;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^159+1 (160 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V159 (fdc368d4cda1a8a3d60edfa7d89676ad7527a743).
function sprakveg_v159() {
    return 2
}
function sprakgrunnlag_v160(forrige, modulus) {
    if (sprakveg_v159() != 0) return WIDE_HUNDRED_FIFTY_EIGHTH
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V159-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v159() {
        # Overgang frå 158 til 159 siffer ved M=2^127−1 (V159).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6041 desimalsiffer; avvisingsrang: 1; framoveromslag: 6005 siffer.
        WIDE_HUNDRED_FIFTY_EIGHTH=bi_mul(WIDE_HUNDRED_FIFTY_SEVENTH,M)
        STREAM_FIRST=bi_sub(M,"158"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_EIGHTH)
        EXPECTED_HUNDRED_FIFTY_EIGHTH=WIDE_HUNDRED_FIFTY_EIGHTH
        QA_POWER="1"
        for (QA_I=0;QA_I<158;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_FIFTY_EIGHTH,bi_mul_small(QA_POWER,158-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^158 (158 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_EIGHTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_EIGHTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^158+1 (159 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^158+1 (159 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"157")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<158;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^158+1 (159 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V158 (3b6a0ef3aa253a5e2ed9176d5b27a3ac54d6061a).
function sprakveg_v158() {
    return 2
}
function sprakgrunnlag_v159(forrige, modulus) {
    if (sprakveg_v158() != 0) return WIDE_HUNDRED_FIFTY_SEVENTH
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V158-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v158() {
        # Overgang frå 157 til 158 siffer ved M=2^127−1 (V158).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6003 desimalsiffer; avvisingsrang: 1; framoveromslag: 5967 siffer.
        WIDE_HUNDRED_FIFTY_SEVENTH=bi_mul(WIDE_HUNDRED_FIFTY_SIXTH,M)
        STREAM_FIRST=bi_sub(M,"157"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_SEVENTH)
        EXPECTED_HUNDRED_FIFTY_SEVENTH=WIDE_HUNDRED_FIFTY_SEVENTH
        QA_POWER="1"
        for (QA_I=0;QA_I<157;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_FIFTY_SEVENTH,bi_mul_small(QA_POWER,157-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^157 (157 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_SEVENTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_SEVENTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^157+1 (158 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^157+1 (158 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"156")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<157;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^157+1 (158 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V157 (58043df98a6c4b169166ad809745791e084fab01).
function sprakveg_v157() {
    return 2
}
function sprakgrunnlag_v158(forrige, modulus) {
    if (sprakveg_v157() != 0) return WIDE_HUNDRED_FIFTY_SIXTH
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V157-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v157() {
        # Overgang frå 156 til 157 siffer ved M=2^127−1 (V157).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5965 desimalsiffer; avvisingsrang: 1; framoveromslag: 5928 siffer.
        WIDE_HUNDRED_FIFTY_SIXTH=bi_mul(WIDE_HUNDRED_FIFTY_FIFTH,M)
        STREAM_FIRST=bi_sub(M,"156"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_SIXTH)
        EXPECTED_HUNDRED_FIFTY_SIXTH=WIDE_HUNDRED_FIFTY_SIXTH
        QA_POWER="1"
        for (QA_I=0;QA_I<156;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_SIXTH=bi_sub(EXPECTED_HUNDRED_FIFTY_SIXTH,bi_mul_small(QA_POWER,156-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^156 (156 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_SIXTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_SIXTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^156+1 (157 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^156+1 (157 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"155")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<156;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^156+1 (157 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V156 (1bed587bd67f3acf5e22ba6db2d859ae4c655462).
function sprakveg_v156() {
    return 2
}
function sprakgrunnlag_v157(forrige, modulus) {
    if (sprakveg_v156() != 0) return WIDE_HUNDRED_FIFTY_FIFTH
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V156-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v156() {
        # Overgang frå 155 til 156 siffer ved M=2^127−1 (V156).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5926 desimalsiffer; avvisingsrang: 1; framoveromslag: 5890 siffer.
        WIDE_HUNDRED_FIFTY_FIFTH=bi_mul(WIDE_HUNDRED_FIFTY_FOURTH,M)
        STREAM_FIRST=bi_sub(M,"155"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_FIFTH)
        EXPECTED_HUNDRED_FIFTY_FIFTH=WIDE_HUNDRED_FIFTY_FIFTH
        QA_POWER="1"
        for (QA_I=0;QA_I<155;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_FIFTH=bi_sub(EXPECTED_HUNDRED_FIFTY_FIFTH,bi_mul_small(QA_POWER,155-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^155 (155 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_FIFTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_FIFTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^155+1 (156 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^155+1 (156 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"154")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<155;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^155+1 (156 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V155 (7346ab82d48b94ea5c03538a905d671477b1065c).
function sprakveg_v155() {
    return 2
}
function sprakgrunnlag_v156(forrige, modulus) {
    if (sprakveg_v155() != 0) return WIDE_HUNDRED_FIFTY_FOURTH
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V155-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v155() {
        # Overgang frå 154 til 155 siffer ved M=2^127−1 (V155).
        # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5888 desimalsiffer; avvisingsrang: 1; framoveromslag: 5852 siffer.
        WIDE_HUNDRED_FIFTY_FOURTH=bi_mul(WIDE_HUNDRED_FIFTY_THIRD,M)
        STREAM_FIRST=bi_sub(M,"154"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_FOURTH)
        EXPECTED_HUNDRED_FIFTY_FOURTH=WIDE_HUNDRED_FIFTY_FOURTH
        QA_POWER="1"
        for (QA_I=0;QA_I<154;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_FOURTH=bi_sub(EXPECTED_HUNDRED_FIFTY_FOURTH,bi_mul_small(QA_POWER,154-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^154 (154 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_FOURTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_FOURTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^154+1 (155 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^154+1 (155 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"153")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<154;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^154+1 (155 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V154 (6490985b3b12c27001e98c80964af3c54c7d5f01).
function sprakveg_v154() {
    return 2
}
function sprakgrunnlag_v155(forrige, modulus) {
    if (sprakveg_v154() != 0) return WIDE_HUNDRED_FIFTY_THIRD
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V154-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v154() {
        # Overgang frå 153 til 154 siffer ved M=2^127−1 (V154).
        # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5850 desimalsiffer; avvisingsrang: 1; framoveromslag: 5814 siffer.
        WIDE_HUNDRED_FIFTY_THIRD=bi_mul(WIDE_HUNDRED_FIFTY_SECOND,M)
        STREAM_FIRST=bi_sub(M,"153"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_THIRD)
        EXPECTED_HUNDRED_FIFTY_THIRD=WIDE_HUNDRED_FIFTY_THIRD
        QA_POWER="1"
        for (QA_I=0;QA_I<153;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_THIRD=bi_sub(EXPECTED_HUNDRED_FIFTY_THIRD,bi_mul_small(QA_POWER,153-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^153 (153 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_THIRD)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_THIRD,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^153+1 (154 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^153+1 (154 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"152")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<153;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^153+1 (154 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V153 (ed669aea26870c24029554fd1189b03de4ffe4ed).
function sprakveg_v153() {
    return 2
}
function sprakgrunnlag_v154(forrige, modulus) {
    if (sprakveg_v153() != 0) return WIDE_HUNDRED_FIFTY_SECOND
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V153-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v153() {
        # Overgang frå 152 til 153 siffer ved M=2^127−1 (V153).
        # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5812 desimalsiffer; avvisingsrang: 1; framoveromslag: 5776 siffer.
        WIDE_HUNDRED_FIFTY_SECOND=bi_mul(WIDE_HUNDRED_FIFTY_FIRST,M)
        STREAM_FIRST=bi_sub(M,"152"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_SECOND)
        EXPECTED_HUNDRED_FIFTY_SECOND=WIDE_HUNDRED_FIFTY_SECOND
        QA_POWER="1"
        for (QA_I=0;QA_I<152;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_SECOND=bi_sub(EXPECTED_HUNDRED_FIFTY_SECOND,bi_mul_small(QA_POWER,152-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^152 (152 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_SECOND)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_SECOND,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^152+1 (153 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^152+1 (153 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"151")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<152;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^152+1 (153 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V152 (21b75bbdbadaacc6cb8384ce475bde50a3fcf8be).
function sprakveg_v152() {
    return 2
}
function sprakgrunnlag_v153(forrige, modulus) {
    if (sprakveg_v152() != 0) return WIDE_HUNDRED_FIFTY_FIRST
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V152-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v152() {
        # Overgang frå 151 til 152 siffer ved M=2^127−1 (V152).
        # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5773 desimalsiffer; avvisingsrang: 1; framoveromslag: 5737 siffer.
        WIDE_HUNDRED_FIFTY_FIRST=bi_mul(WIDE_HUNDRED_FIFTIETH,M)
        STREAM_FIRST=bi_sub(M,"151"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_FIRST)
        EXPECTED_HUNDRED_FIFTY_FIRST=WIDE_HUNDRED_FIFTY_FIRST
        QA_POWER="1"
        for (QA_I=0;QA_I<151;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_FIRST=bi_sub(EXPECTED_HUNDRED_FIFTY_FIRST,bi_mul_small(QA_POWER,151-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^151 (151 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_FIRST)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_FIRST,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^151+1 (152 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^151+1 (152 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"150")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<151;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^151+1 (152 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

# Vegval for den språklege rettinga av V151 (fc75be81d201bda94b9a821bd440c1e4293c30a0).
function sprakveg_v151() {
    return 2
}
function sprakgrunnlag_v152(forrige, modulus) {
    if (sprakveg_v151() != 0) return WIDE_HUNDRED_FIFTIETH
    return bi_mul(forrige,modulus)
}

# Ny gjennomføring av V151-prøvene med dei opphavlege kontrolluttrykka.
function sprakny_v151() {
        # Overgang frå 150 til 151 siffer ved M=2^127−1 (V151).
        # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5735 desimalsiffer; avvisingsrang: 1; framoveromslag: 5699 siffer.
        WIDE_HUNDRED_FIFTIETH=bi_mul(WIDE_HUNDRED_FORTY_NINTH,M)
        STREAM_FIRST=bi_sub(M,"150"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTIETH)
        EXPECTED_HUNDRED_FIFTIETH=WIDE_HUNDRED_FIFTIETH
        QA_POWER="1"
        for (QA_I=0;QA_I<150;QA_I++) {
            EXPECTED_HUNDRED_FIFTIETH=bi_sub(EXPECTED_HUNDRED_FIFTIETH,bi_mul_small(QA_POWER,150-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^150 (150 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTIETH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTIETH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^150+1 (151 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^150+1 (151 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"149")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<150;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^150+1 (151 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
}

BEGIN {
    oracle_init()

    work_counts("999999999999999999999999999999999999", "-999999999999999999999999999999999999")
    expect_exact("stor handling", COUNT_ACTION, "2000000000000000000000000000030111341")
    expect_exact("stort mål", COUNT_TARGET, "1999999999999999999999999999969888656")
    expect_exact("stor avstand", COUNT_DISTANCE, "1999999999999999999999999999999999999")
    expect_exact("stort samband", COUNT_CONNECTION, "3999999999999999999999999999999999997")
    expect_exact("stor retning", COUNT_DIRECTION, "1")

    work_counts("-15055671", "-15055671")
    expect_exact("tal ved grunnlegginga", COUNT_ACTION, "1")
    expect_exact("avstand same dag", COUNT_DISTANCE, "1")
    expect_exact("samband same dag", COUNT_CONNECTION, "2")
    expect_exact("retning same dag", COUNT_DIRECTION, "2")

    work_counts("-15055672", "-15055670")
    expect_exact("før grunnlegginga", COUNT_ACTION, "2")
    expect_exact("etter grunnlegginga", COUNT_TARGET, "3")
    expect_exact("avstand på tvers av grunnleggingsdagen", COUNT_DISTANCE, "3")
    expect_exact("retning på tvers av grunnleggingsdagen", COUNT_DIRECTION, "3")

    STREAM_FIRST=M; STREAM_STEP=1
    choose_rank_short("720")
    expect_exact("kort avvising framover ved reell modul", CHOSEN_RANK, "1")
    STREAM_STEP=-1
    choose_rank_short("720")
    expect_exact("kort avvising bakover ved reell modul", CHOSEN_RANK, "720")

    # Ein liten testmodul framkallar avvisingskantar for både kort og brei rangering.
    M="17"; STREAM_FIRST="17"; STREAM_STEP=1
    choose_rank_short("6")
    expect_exact("kort framoveromslag", CHOSEN_RANK, "1")
    STREAM_STEP=-1
    choose_rank_short("6")
    expect_exact("kort bakovergodkjenning", CHOSEN_RANK, "6")

    STREAM_FIRST="16"; STREAM_STEP=1
    choose_rank_wide("180")
    expect_exact("breitt framoveromslag", CHOSEN_RANK, "1")
    STREAM_FIRST="1"; STREAM_STEP=-1
    choose_rank_wide("180")
    expect_exact("brei bakovergodkjenning", CHOSEN_RANK, "180")

    # Ved N=M+1=18 er M^2 mod N = 1; grensa er 288.
    # Med ei lovleg rekkje med steg 1 er den største breie verdien 288,
    # så den øvre grensa blir godteken. Første avvising kjem ved N=M+2.
    STREAM_FIRST="16"; STREAM_STEP=1
    choose_rank_wide("18")
    expect_exact("øvre breie grense ved M+1 er godteken", CHOSEN_RANK, "18")
    STREAM_FIRST="17"; STREAM_STEP=1
    choose_rank_wide("18")
    expect_exact("breitt sifferomslag framover ved M+1", CHOSEN_RANK, "17")
    STREAM_FIRST="1"; STREAM_STEP=-1
    choose_rank_wide("18")
    expect_exact("breitt sifferomslag bakover ved M+1", CHOSEN_RANK, "3")
    STREAM_FIRST="17"; STREAM_STEP=-1
    choose_rank_wide("18")
    expect_exact("brei bakovergodkjenning utan omslag ved M+1", CHOSEN_RANK, "2")
    STREAM_FIRST="16"; STREAM_STEP=1
    choose_rank_wide("19")
    expect_exact("første nåbare breie avvising ved M+2", CHOSEN_RANK, "1")

    # Den nøyaktige overgangen frå 2 til 3 siffer er N=M^2+1.
    # Med M=17 har N=289 to siffer, medan N=290 har tre.
    STREAM_FIRST="15"; STREAM_STEP=1
    choose_rank_wide("289")
    expect_exact("brei grense ved M^2 (2 siffer)", CHOSEN_RANK, "270")
    choose_rank_wide("290")
    expect_exact("brei avvising framover ved M^2+1 (3 siffer)", CHOSEN_RANK, "1")
    STREAM_FIRST="17"; STREAM_STEP=-1
    choose_rank_wide("290")
    expect_exact("brei godkjenning bakover ved M^2+1 (3 siffer)", CHOSEN_RANK, "258")
    STREAM_STEP=1
    choose_rank_wide("290")
    expect_exact("brei omslag framover ved M^2+1 (3 siffer)", CHOSEN_RANK, "16")

    # For opphavleg M=2^127-1 og N=M+1 blir begge dei breie prøvene godtekne
    # ved grensa M^2-1; desse kontrollerer rangrekning med full heiltalsbreidd.
    M="170141183460469231731687303715884105727"
    WIDE_N=bi_add(M,"1")
    STREAM_FIRST=bi_sub(M,"1"); STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("maksimal brei rang framover ved opphavleg M+1", CHOSEN_RANK, WIDE_N)
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("brei bakoverrang 2 ved opphavleg M+1", CHOSEN_RANK, "2")

    # For N=M+2 ved den opphavlege 127-bitsmodulen er M^2 mod N=4.
    # Rekkjefølgja (M-1,M) gjev brei=M^2-1, tre over grensa M^2-4.
    # Ein avvist framoverrang må starte på nytt ved 1, ikkje reduserast modulo N.
    WIDE_N=bi_add(M,"2")
    STREAM_FIRST=bi_sub(M,"1"); STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M+2", CHOSEN_RANK, "1")

    # Den same siffergrensa ved den opphavlege 127-bitsmodulen.
    WIDE_SQUARE=bi_square(M)
    STREAM_FIRST=bi_sub(M,"1"); STREAM_STEP=1
    choose_rank_wide(WIDE_SQUARE)
    expect_exact("brei grense ved opphavleg M^2 (2 siffer)", CHOSEN_RANK, bi_sub(WIDE_SQUARE,"1"))

    WIDE_N=bi_add(WIDE_SQUARE,"1")
    STREAM_FIRST=bi_sub(M,"2"); STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^2+1 (3 siffer)", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("brei godkjenning bakover ved opphavleg M^2+1 (3 siffer)", CHOSEN_RANK, bi_add(bi_sub(WIDE_SQUARE,bi_mul_small(M,2)),"3"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("brei omslag framover ved opphavleg M^2+1 (3 siffer)", CHOSEN_RANK, bi_sub(M,"1"))


    # Grensa mellom tre og fire siffer ved opphavleg M=2^127−1.
    # N=M^3 har tre siffer; N=M^3+1 krev fire siffer.
    WIDE_CUBE=bi_mul(WIDE_SQUARE,M)
    STREAM_FIRST=bi_sub(M,"3"); STREAM_STEP=1
    choose_rank_wide(WIDE_CUBE)
    expect_exact("brei grense ved opphavleg M^3 (3 siffer)", CHOSEN_RANK, bi_sub(bi_sub(bi_sub(WIDE_CUBE,WIDE_SQUARE),bi_mul_small(M,2)),"3"))

    WIDE_N=bi_add(WIDE_CUBE,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^3+1 (4 siffer)", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("brei godkjenning bakover ved opphavleg M^3+1 (4 siffer)", CHOSEN_RANK, bi_add(bi_sub(bi_sub(WIDE_CUBE,bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,2)),"4"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("brei omslag framover ved opphavleg M^3+1 (4 siffer)", CHOSEN_RANK, bi_sub(bi_add(WIDE_SQUARE,M),"2"))

    # Overgang frå 4 til 5 siffer ved M=2^127−1.
    # N=M^4 har 4 siffer i grunntal M; N=M^4+1 krev 5 siffer.
    WIDE_FOURTH=bi_square(WIDE_SQUARE)
    STREAM_FIRST=bi_sub(M,"4"); STREAM_STEP=1
    choose_rank_wide(WIDE_FOURTH)
    expect_exact("brei grense ved opphavleg M^4 (4 siffer)", CHOSEN_RANK, bi_sub(bi_sub(bi_sub(bi_sub(WIDE_FOURTH,WIDE_CUBE),bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,3)),"4"))

    WIDE_N=bi_add(WIDE_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^4+1 (5 siffer)", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("brei godkjenning bakover ved opphavleg M^4+1 (5 siffer)", CHOSEN_RANK, bi_add(bi_sub(bi_sub(bi_sub(WIDE_FOURTH,bi_mul_small(WIDE_CUBE,3)),bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,2)),"5"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("brei omslag framover ved opphavleg M^4+1 (5 siffer)", CHOSEN_RANK, bi_sub(bi_add(bi_add(bi_mul_small(WIDE_CUBE,2),WIDE_SQUARE),M),"3"))

    # Overgang frå 5 til 6 siffer ved M=2^127−1.
    # N=M^5 har 5 siffer i grunntal M; N=M^5+1 krev 6 siffer.
    WIDE_FIFTH=bi_mul(WIDE_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"5"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTH)
    expect_exact("brei grense ved opphavleg M^5 (5 siffer)", CHOSEN_RANK, bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_FIFTH,WIDE_FOURTH),bi_mul_small(WIDE_CUBE,2)),bi_mul_small(WIDE_SQUARE,3)),bi_mul_small(M,4)),"5"))

    WIDE_N=bi_add(WIDE_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^5+1 (6 siffer)", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("brei godkjenning bakover ved opphavleg M^5+1 (6 siffer)", CHOSEN_RANK, bi_add(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_FIFTH,bi_mul_small(WIDE_FOURTH,4)),bi_mul_small(WIDE_CUBE,3)),bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,2)),"6"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("brei omslag framover ved opphavleg M^5+1 (6 siffer)", CHOSEN_RANK, bi_sub(bi_add(bi_add(bi_add(bi_mul_small(WIDE_FOURTH,3),bi_mul_small(WIDE_CUBE,2)),WIDE_SQUARE),M),"4"))

    # Overgang frå 6 til 7 siffer ved M=2^127−1.
    # N=M^6 har 6 siffer i grunntal M; N=M^6+1 krev 7 siffer.
    WIDE_SIXTH=bi_square(WIDE_CUBE)
    STREAM_FIRST=bi_sub(M,"6"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTH)
    expect_exact("brei grense ved opphavleg M^6 (6 siffer)", CHOSEN_RANK, bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_SIXTH,WIDE_FIFTH),bi_mul_small(WIDE_FOURTH,2)),bi_mul_small(WIDE_CUBE,3)),bi_mul_small(WIDE_SQUARE,4)),bi_mul_small(M,5)),"6"))

    WIDE_N=bi_add(WIDE_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^6+1 (7 siffer)", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("brei godkjenning bakover ved opphavleg M^6+1 (7 siffer)", CHOSEN_RANK, bi_add(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_SIXTH,bi_mul_small(WIDE_FIFTH,5)),bi_mul_small(WIDE_FOURTH,4)),bi_mul_small(WIDE_CUBE,3)),bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,2)),"7"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("brei omslag framover ved opphavleg M^6+1 (7 siffer)", CHOSEN_RANK, bi_sub(bi_add(bi_add(bi_add(bi_add(bi_mul_small(WIDE_FIFTH,4),bi_mul_small(WIDE_FOURTH,3)),bi_mul_small(WIDE_CUBE,2)),WIDE_SQUARE),M),"5"))


    # Overgang frå 7 til 8 siffer ved M=2^127−1.
    # N=M^7 har 7 siffer i grunntal M; N=M^7+1 krev 8 siffer.
    WIDE_SEVENTH=bi_mul(WIDE_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"7"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTH)
    expect_exact("brei grense ved opphavleg M^7 (7 siffer)", CHOSEN_RANK, bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_SEVENTH,WIDE_SIXTH),bi_mul_small(WIDE_FIFTH,2)),bi_mul_small(WIDE_FOURTH,3)),bi_mul_small(WIDE_CUBE,4)),bi_mul_small(WIDE_SQUARE,5)),bi_mul_small(M,6)),"7"))

    WIDE_N=bi_add(WIDE_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^7+1 (8 siffer)", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    expect_exact("brei godkjenning bakover ved opphavleg M^7+1 (8 siffer)", CHOSEN_RANK, bi_add(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(bi_sub(WIDE_SEVENTH,bi_mul_small(WIDE_SIXTH,6)),bi_mul_small(WIDE_FIFTH,5)),bi_mul_small(WIDE_FOURTH,4)),bi_mul_small(WIDE_CUBE,3)),bi_mul_small(WIDE_SQUARE,2)),bi_mul_small(M,2)),"8"))
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    expect_exact("brei omslag framover ved opphavleg M^7+1 (8 siffer)", CHOSEN_RANK, bi_sub(bi_add(bi_add(bi_add(bi_add(bi_add(bi_mul_small(WIDE_SIXTH,5),bi_mul_small(WIDE_FIFTH,4)),bi_mul_small(WIDE_FOURTH,3)),bi_mul_small(WIDE_CUBE,2)),WIDE_SQUARE),M),"6"))


    # Overgang frå 8 til 9 siffer ved M=2^127−1.
    # N=M^8 har 8 siffer i grunntal M; N=M^8+1 krev 9 siffer.
    # Forventa rangar vart kontrollerte uavhengig med heiltal med vilkårleg presisjon i Python.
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
    expect_exact("brei grense ved opphavleg M^8 (8 siffer)", CHOSEN_RANK, EXPECTED_EIGHTH)

    WIDE_N=bi_add(WIDE_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^8+1 (9 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^8+1 (9 siffer)", CHOSEN_RANK, EXPECTED_BACK)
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
    expect_exact("brei omslag framover ved opphavleg M^8+1 (9 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 9 til 10 siffer ved M=2^127−1.
    # N=M^9 har 9 siffer i grunntal M; N=M^9+1 krev 10 siffer.
    # Forventa rangar vart kontrollerte uavhengig med heiltal med vilkårleg presisjon i Python.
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
    expect_exact("brei grense ved opphavleg M^9 (9 siffer)", CHOSEN_RANK, EXPECTED_NINTH)

    WIDE_N=bi_add(WIDE_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^9+1 (10 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^9+1 (10 siffer)", CHOSEN_RANK, EXPECTED_BACK)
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
    expect_exact("brei omslag framover ved opphavleg M^9+1 (10 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 10 til 11 siffer ved M=2^127−1.
    # N=M^10 har 10 siffer i grunntal M; N=M^10+1 krev 11 siffer.
    # Forventa rangar vart kontrollerte uavhengig med heiltal med vilkårleg presisjon i Python.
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
    expect_exact("brei grense ved opphavleg M^10 (10 siffer)", CHOSEN_RANK, EXPECTED_TENTH)

    WIDE_N=bi_add(WIDE_TENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^10+1 (11 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^10+1 (11 siffer)", CHOSEN_RANK, EXPECTED_BACK)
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
    expect_exact("brei omslag framover ved opphavleg M^10+1 (11 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 11 til 12 siffer ved M=2^127−1.
    # N=M^11 har 11 siffer i grunntal M; N=M^11+1 krev 12 siffer.
    # Forventa rangar vart kontrollerte uavhengig med heiltal med vilkårleg presisjon i Python.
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
    expect_exact("brei grense ved opphavleg M^11 (11 siffer)", CHOSEN_RANK, EXPECTED_ELEVENTH)

    WIDE_N=bi_add(WIDE_ELEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^11+1 (12 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^11+1 (12 siffer)", CHOSEN_RANK, EXPECTED_BACK)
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
    expect_exact("brei omslag framover ved opphavleg M^11+1 (12 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 12 til 13 siffer ved M=2^127−1.
    # N=M^12 har 12 siffer i grunntal M; N=M^12+1 krev 13 siffer.
    # Forventa rangar vart kontrollerte uavhengig med heiltal med vilkårleg presisjon i Python.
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
    expect_exact("brei grense ved opphavleg M^12 (12 siffer)", CHOSEN_RANK, EXPECTED_TWELFTH)

    WIDE_N=bi_add(WIDE_TWELFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^12+1 (13 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^12+1 (13 siffer)", CHOSEN_RANK, EXPECTED_BACK)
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
    expect_exact("brei omslag framover ved opphavleg M^12+1 (13 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 13 til 14 siffer ved M=2^127−1.
    # N=M^13 har 13 siffer i grunntal M; N=M^13+1 krev 14 siffer.
    # Forventa rangar vart kontrollerte uavhengig med heiltal med vilkårleg presisjon i Python.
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
    expect_exact("brei grense ved opphavleg M^13 (13 siffer)", CHOSEN_RANK, EXPECTED_THIRTEENTH)

    WIDE_N=bi_add(WIDE_THIRTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^13+1 (14 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^13+1 (14 siffer)", CHOSEN_RANK, EXPECTED_BACK)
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
    expect_exact("brei omslag framover ved opphavleg M^13+1 (14 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 14 til 15 siffer ved M=2^127−1.
    # N=M^14 har 14 siffer i grunntal M; N=M^14+1 krev 15 siffer.
    # Uavhengige BigInt-kontrollverdiar for rang og grenseoppførsel er kontrollerte (4/4).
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
    expect_exact("brei grense ved opphavleg M^14 (14 siffer)", CHOSEN_RANK, EXPECTED_FOURTEENTH)

    WIDE_N=bi_add(WIDE_FOURTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^14+1 (15 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^14+1 (15 siffer)", CHOSEN_RANK, EXPECTED_BACK)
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
    expect_exact("brei omslag framover ved opphavleg M^14+1 (15 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 15 til 16 siffer ved M=2^127−1.
    # Produksjonsreferansen er ikkje endra.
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
    expect_exact("brei grense ved opphavleg M^15 (15 siffer)", CHOSEN_RANK, EXPECTED_FIFTEENTH)
    WIDE_N=bi_add(WIDE_FIFTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^15+1 (16 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^15+1 (16 siffer)", CHOSEN_RANK, EXPECTED_BACK)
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
    expect_exact("brei omslag framover ved opphavleg M^15+1 (16 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 16 til 17 siffer ved M=2^127−1.
    # Uavhengige BigInt-kontrollverdiar for rang og grenseoppførsel er kontrollerte (4/4).
    # posisjonell utviding: grense, avvising, bakoveraksept og framoveromslag.
    WIDE_SIXTEENTH=bi_mul(WIDE_FIFTEENTH,M)
    STREAM_FIRST=bi_sub(M,"16"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTEENTH)
    EXPECTED_SIXTEENTH=WIDE_SIXTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<16;QA_I++) {
        EXPECTED_SIXTEENTH=bi_sub(EXPECTED_SIXTEENTH,bi_mul_small(QA_POWER,16-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^16 (16 siffer)", CHOSEN_RANK, EXPECTED_SIXTEENTH)

    WIDE_N=bi_add(WIDE_SIXTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^16+1 (17 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^16+1 (17 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"15")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<16;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^16+1 (17 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 17 til 18 siffer ved M=2^127−1.
    # Uavhengige direkte posisjonelle BigInt-kontrollar: 4/4 samsvarar med desse
    # Produksjonsreferansen og tidlegare testtilfelle er uendra.
    WIDE_SEVENTEENTH=bi_mul(WIDE_SIXTEENTH,M)
    STREAM_FIRST=bi_sub(M,"17"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTEENTH)
    EXPECTED_SEVENTEENTH=WIDE_SEVENTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<17;QA_I++) {
        EXPECTED_SEVENTEENTH=bi_sub(EXPECTED_SEVENTEENTH,bi_mul_small(QA_POWER,17-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^17 (17 siffer)", CHOSEN_RANK, EXPECTED_SEVENTEENTH)

    WIDE_N=bi_add(WIDE_SEVENTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^17+1 (18 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^17+1 (18 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"16")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<17;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^17+1 (18 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 18 til 19 siffer ved M=2^127−1.
    # Fire uavhengig verifiserte 127-bits BigInt-rangar med posisjonell rekning:
    # grense, avvising framover, bakoveraksept og framoveromslag.
    WIDE_EIGHTEENTH=bi_mul(WIDE_SEVENTEENTH,M)
    STREAM_FIRST=bi_sub(M,"18"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTEENTH)
    EXPECTED_EIGHTEENTH=WIDE_EIGHTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<18;QA_I++) {
        EXPECTED_EIGHTEENTH=bi_sub(EXPECTED_EIGHTEENTH,bi_mul_small(QA_POWER,18-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^18 (18 siffer)", CHOSEN_RANK, EXPECTED_EIGHTEENTH)

    WIDE_N=bi_add(WIDE_EIGHTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^18+1 (19 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^18+1 (19 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"17")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<18;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^18+1 (19 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 19 til 20 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # bakoveraksept og framoveromslag (4/4 kontrollerte før innsjekking).
    WIDE_NINETEENTH=bi_mul(WIDE_EIGHTEENTH,M)
    STREAM_FIRST=bi_sub(M,"19"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETEENTH)
    EXPECTED_NINETEENTH=WIDE_NINETEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<19;QA_I++) {
        EXPECTED_NINETEENTH=bi_sub(EXPECTED_NINETEENTH,bi_mul_small(QA_POWER,19-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^19 (19 siffer)", CHOSEN_RANK, EXPECTED_NINETEENTH)

    WIDE_N=bi_add(WIDE_NINETEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^19+1 (20 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^19+1 (20 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"18")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<19;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^19+1 (20 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 20 til 21 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    WIDE_TWENTIETH=bi_mul(WIDE_NINETEENTH,M)
    STREAM_FIRST=bi_sub(M,"20"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTIETH)
    EXPECTED_TWENTIETH=WIDE_TWENTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<20;QA_I++) {
        EXPECTED_TWENTIETH=bi_sub(EXPECTED_TWENTIETH,bi_mul_small(QA_POWER,20-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^20 (20 siffer)", CHOSEN_RANK, EXPECTED_TWENTIETH)

    WIDE_N=bi_add(WIDE_TWENTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^20+1 (21 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^20+1 (21 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"19")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<20;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^20+1 (21 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 21 til 22 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # grense, avvising framover, bakoveraksept og framoveromslag.
    WIDE_TWENTY_FIRST=bi_mul(WIDE_TWENTIETH,M)
    STREAM_FIRST=bi_sub(M,"21"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_FIRST)
    EXPECTED_TWENTY_FIRST=WIDE_TWENTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<21;QA_I++) {
        EXPECTED_TWENTY_FIRST=bi_sub(EXPECTED_TWENTY_FIRST,bi_mul_small(QA_POWER,21-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^21 (21 siffer)", CHOSEN_RANK, EXPECTED_TWENTY_FIRST)

    WIDE_N=bi_add(WIDE_TWENTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^21+1 (22 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^21+1 (22 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"20")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<21;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^21+1 (22 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 22 til 23 siffer ved M=2^127−1.
    # Uavhengige BigInt-kontrollverdiar for rang og grenseoppførsel er kontrollerte (4/4).
    # grense, avvising framover, bakoveraksept og framoveromslag.
    WIDE_TWENTY_SECOND=bi_mul(WIDE_TWENTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"22"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_SECOND)
    EXPECTED_TWENTY_SECOND=WIDE_TWENTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<22;QA_I++) {
        EXPECTED_TWENTY_SECOND=bi_sub(EXPECTED_TWENTY_SECOND,bi_mul_small(QA_POWER,22-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^22 (22 siffer)", CHOSEN_RANK, EXPECTED_TWENTY_SECOND)

    WIDE_N=bi_add(WIDE_TWENTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^22+1 (23 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^22+1 (23 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"21")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<22;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^22+1 (23 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 23 til 24 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # grense, avvising framover, bakoveraksept og framoveromslag.
    WIDE_TWENTY_THIRD=bi_mul(WIDE_TWENTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"23"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_THIRD)
    EXPECTED_TWENTY_THIRD=WIDE_TWENTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<23;QA_I++) {
        EXPECTED_TWENTY_THIRD=bi_sub(EXPECTED_TWENTY_THIRD,bi_mul_small(QA_POWER,23-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^23 (23 siffer)", CHOSEN_RANK, EXPECTED_TWENTY_THIRD)

    WIDE_N=bi_add(WIDE_TWENTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^23+1 (24 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^23+1 (24 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"22")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<23;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^23+1 (24 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 24 til 25 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    WIDE_TWENTY_FOURTH=bi_mul(WIDE_TWENTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"24"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_FOURTH)
    EXPECTED_TWENTY_FOURTH=WIDE_TWENTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<24;QA_I++) {
        EXPECTED_TWENTY_FOURTH=bi_sub(EXPECTED_TWENTY_FOURTH,bi_mul_small(QA_POWER,24-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^24 (24 siffer)", CHOSEN_RANK, EXPECTED_TWENTY_FOURTH)

    WIDE_N=bi_add(WIDE_TWENTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^24+1 (25 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^24+1 (25 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"23")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<24;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^24+1 (25 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 25 til 26 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # grense, avvising framover, bakoveraksept og framoveromslag.
    WIDE_TWENTY_FIFTH=bi_mul(WIDE_TWENTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"25"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_FIFTH)
    EXPECTED_TWENTY_FIFTH=WIDE_TWENTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<25;QA_I++) {
        EXPECTED_TWENTY_FIFTH=bi_sub(EXPECTED_TWENTY_FIFTH,bi_mul_small(QA_POWER,25-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^25 (25 siffer)", CHOSEN_RANK, EXPECTED_TWENTY_FIFTH)

    WIDE_N=bi_add(WIDE_TWENTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^25+1 (26 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^25+1 (26 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"24")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<25;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^25+1 (26 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 26 til 27 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense ved 995 siffer, avvising framover og bakoveraksept ved
    # bakoveraksept og framoveromslag på 958 siffer (27 siffertrekk).
    WIDE_TWENTY_SIXTH=bi_mul(WIDE_TWENTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"26"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_SIXTH)
    EXPECTED_TWENTY_SIXTH=WIDE_TWENTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<26;QA_I++) {
        EXPECTED_TWENTY_SIXTH=bi_sub(EXPECTED_TWENTY_SIXTH,bi_mul_small(QA_POWER,26-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^26 (26 siffer)", CHOSEN_RANK, EXPECTED_TWENTY_SIXTH)

    WIDE_N=bi_add(WIDE_TWENTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^26+1 (27 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^26+1 (27 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"25")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<26;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^26+1 (27 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 27 til 28 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept har 1033 desimalsiffer; omslaget har 996.
    WIDE_TWENTY_SEVENTH=bi_mul(WIDE_TWENTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"27"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_SEVENTH)
    EXPECTED_TWENTY_SEVENTH=WIDE_TWENTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<27;QA_I++) {
        EXPECTED_TWENTY_SEVENTH=bi_sub(EXPECTED_TWENTY_SEVENTH,bi_mul_small(QA_POWER,27-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^27 (27 siffer)", CHOSEN_RANK, EXPECTED_TWENTY_SEVENTH)

    WIDE_N=bi_add(WIDE_TWENTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^27+1 (28 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^27+1 (28 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"26")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<27;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^27+1 (28 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 28 til 29 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1071 desimalsiffer; framoveromslag: 1034 siffer.
    WIDE_TWENTY_EIGHTH=bi_mul(WIDE_TWENTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"28"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_EIGHTH)
    EXPECTED_TWENTY_EIGHTH=WIDE_TWENTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<28;QA_I++) {
        EXPECTED_TWENTY_EIGHTH=bi_sub(EXPECTED_TWENTY_EIGHTH,bi_mul_small(QA_POWER,28-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^28 (28 siffer)", CHOSEN_RANK, EXPECTED_TWENTY_EIGHTH)

    WIDE_N=bi_add(WIDE_TWENTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^28+1 (29 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^28+1 (29 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"27")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<28;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^28+1 (29 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 29 til 30 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1109 desimalsiffer; framoveromslag: 1072 siffer.
    WIDE_TWENTY_NINTH=bi_mul(WIDE_TWENTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"29"); STREAM_STEP=1
    choose_rank_wide(WIDE_TWENTY_NINTH)
    EXPECTED_TWENTY_NINTH=WIDE_TWENTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<29;QA_I++) {
        EXPECTED_TWENTY_NINTH=bi_sub(EXPECTED_TWENTY_NINTH,bi_mul_small(QA_POWER,29-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^29 (29 siffer)", CHOSEN_RANK, EXPECTED_TWENTY_NINTH)

    WIDE_N=bi_add(WIDE_TWENTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^29+1 (30 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^29+1 (30 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"28")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<29;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^29+1 (30 siffer)", CHOSEN_RANK, EXPECTED_WRAP)



    # Overgang frå 30 til 31 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1147 desimalsiffer; framoveromslag: 1111 siffer.
    WIDE_THIRTIETH=bi_mul(WIDE_TWENTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"30"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTIETH)
    EXPECTED_THIRTIETH=WIDE_THIRTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<30;QA_I++) {
        EXPECTED_THIRTIETH=bi_sub(EXPECTED_THIRTIETH,bi_mul_small(QA_POWER,30-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^30 (30 siffer)", CHOSEN_RANK, EXPECTED_THIRTIETH)

    WIDE_N=bi_add(WIDE_THIRTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^30+1 (31 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^30+1 (31 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"29")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<30;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^30+1 (31 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 31 til 32 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept har 1186 siffer; framoveromslaget har 1149.
    WIDE_THIRTY_FIRST=bi_mul(WIDE_THIRTIETH,M)
    STREAM_FIRST=bi_sub(M,"31"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_FIRST)
    EXPECTED_THIRTY_FIRST=WIDE_THIRTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<31;QA_I++) {
        EXPECTED_THIRTY_FIRST=bi_sub(EXPECTED_THIRTY_FIRST,bi_mul_small(QA_POWER,31-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^31 (31 siffer)", CHOSEN_RANK, EXPECTED_THIRTY_FIRST)

    WIDE_N=bi_add(WIDE_THIRTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^31+1 (32 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^31+1 (32 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"30")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<31;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^31+1 (32 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 32 til 33 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1224 desimalsiffer; framoveromslag: 1187 siffer.
    WIDE_THIRTY_SECOND=bi_mul(WIDE_THIRTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"32"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_SECOND)
    EXPECTED_THIRTY_SECOND=WIDE_THIRTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<32;QA_I++) {
        EXPECTED_THIRTY_SECOND=bi_sub(EXPECTED_THIRTY_SECOND,bi_mul_small(QA_POWER,32-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^32 (32 siffer)", CHOSEN_RANK, EXPECTED_THIRTY_SECOND)

    WIDE_N=bi_add(WIDE_THIRTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^32+1 (33 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^32+1 (33 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"31")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<32;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^32+1 (33 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 33 til 34 siffer ved M=2^127−1.
    # Direkte posisjonell BigInt-referanse er uavhengig verifisert (4/4):
    # Grense og bakoveraksept: 1262 desimalsiffer; framoveromslag: 1225 siffer.
    WIDE_THIRTY_THIRD=bi_mul(WIDE_THIRTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"33"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_THIRD)
    EXPECTED_THIRTY_THIRD=WIDE_THIRTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<33;QA_I++) {
        EXPECTED_THIRTY_THIRD=bi_sub(EXPECTED_THIRTY_THIRD,bi_mul_small(QA_POWER,33-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^33 (33 siffer)", CHOSEN_RANK, EXPECTED_THIRTY_THIRD)

    WIDE_N=bi_add(WIDE_THIRTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^33+1 (34 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^33+1 (34 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"32")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<33;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^33+1 (34 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 34 til 35 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1300 desimalsiffer; framoveromslag: 1264 siffer.
    WIDE_THIRTY_FOURTH=bi_mul(WIDE_THIRTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"34"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_FOURTH)
    EXPECTED_THIRTY_FOURTH=WIDE_THIRTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<34;QA_I++) {
        EXPECTED_THIRTY_FOURTH=bi_sub(EXPECTED_THIRTY_FOURTH,bi_mul_small(QA_POWER,34-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^34 (34 siffer)", CHOSEN_RANK, EXPECTED_THIRTY_FOURTH)

    WIDE_N=bi_add(WIDE_THIRTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^34+1 (35 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^34+1 (35 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"33")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<34;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^34+1 (35 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 35 til 36 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1339 desimalsiffer; framoveromslag: 1302 siffer.
    WIDE_THIRTY_FIFTH=bi_mul(WIDE_THIRTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"35"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_FIFTH)
    EXPECTED_THIRTY_FIFTH=WIDE_THIRTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<35;QA_I++) {
        EXPECTED_THIRTY_FIFTH=bi_sub(EXPECTED_THIRTY_FIFTH,bi_mul_small(QA_POWER,35-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^35 (35 siffer)", CHOSEN_RANK, EXPECTED_THIRTY_FIFTH)

    WIDE_N=bi_add(WIDE_THIRTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^35+1 (36 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^35+1 (36 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"34")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<35;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^35+1 (36 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 36 til 37 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1377 desimalsiffer; framoveromslag: 1340 siffer.
    WIDE_THIRTY_SIXTH=bi_mul(WIDE_THIRTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"36"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_SIXTH)
    EXPECTED_THIRTY_SIXTH=WIDE_THIRTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<36;QA_I++) {
        EXPECTED_THIRTY_SIXTH=bi_sub(EXPECTED_THIRTY_SIXTH,bi_mul_small(QA_POWER,36-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^36 (36 siffer)", CHOSEN_RANK, EXPECTED_THIRTY_SIXTH)

    WIDE_N=bi_add(WIDE_THIRTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^36+1 (37 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^36+1 (37 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"35")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<36;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^36+1 (37 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 37 til 38 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1415 desimalsiffer; framoveromslag: 1378 siffer.
    WIDE_THIRTY_SEVENTH=bi_mul(WIDE_THIRTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"37"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_SEVENTH)
    EXPECTED_THIRTY_SEVENTH=WIDE_THIRTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<37;QA_I++) {
        EXPECTED_THIRTY_SEVENTH=bi_sub(EXPECTED_THIRTY_SEVENTH,bi_mul_small(QA_POWER,37-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^37 (37 siffer)", CHOSEN_RANK, EXPECTED_THIRTY_SEVENTH)

    WIDE_N=bi_add(WIDE_THIRTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^37+1 (38 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^37+1 (38 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"36")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<37;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^37+1 (38 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 38 til 39 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1453 desimalsiffer; framoveromslag: 1417 siffer.
    WIDE_THIRTY_EIGHTH=bi_mul(WIDE_THIRTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"38"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_EIGHTH)
    EXPECTED_THIRTY_EIGHTH=WIDE_THIRTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<38;QA_I++) {
        EXPECTED_THIRTY_EIGHTH=bi_sub(EXPECTED_THIRTY_EIGHTH,bi_mul_small(QA_POWER,38-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^38 (38 siffer)", CHOSEN_RANK, EXPECTED_THIRTY_EIGHTH)

    WIDE_N=bi_add(WIDE_THIRTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^38+1 (39 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^38+1 (39 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"37")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<38;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^38+1 (39 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 39 til 40 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1492 desimalsiffer; framoveromslag: 1455 siffer.
    WIDE_THIRTY_NINTH=bi_mul(WIDE_THIRTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"39"); STREAM_STEP=1
    choose_rank_wide(WIDE_THIRTY_NINTH)
    EXPECTED_THIRTY_NINTH=WIDE_THIRTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<39;QA_I++) {
        EXPECTED_THIRTY_NINTH=bi_sub(EXPECTED_THIRTY_NINTH,bi_mul_small(QA_POWER,39-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^39 (39 siffer)", CHOSEN_RANK, EXPECTED_THIRTY_NINTH)

    WIDE_N=bi_add(WIDE_THIRTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^39+1 (40 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^39+1 (40 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"38")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<39;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^39+1 (40 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 40 til 41 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1530 desimalsiffer; framoveromslag: 1493 siffer.
    WIDE_FORTIETH=bi_mul(WIDE_THIRTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"40"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTIETH)
    EXPECTED_FORTIETH=WIDE_FORTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<40;QA_I++) {
        EXPECTED_FORTIETH=bi_sub(EXPECTED_FORTIETH,bi_mul_small(QA_POWER,40-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^40 (40 siffer)", CHOSEN_RANK, EXPECTED_FORTIETH)

    WIDE_N=bi_add(WIDE_FORTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^40+1 (41 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^40+1 (41 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"39")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<40;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^40+1 (41 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 41 til 42 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1568 desimalsiffer; framoveromslag: 1531 siffer.
    WIDE_FORTY_FIRST=bi_mul(WIDE_FORTIETH,M)
    STREAM_FIRST=bi_sub(M,"41"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_FIRST)
    EXPECTED_FORTY_FIRST=WIDE_FORTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<41;QA_I++) {
        EXPECTED_FORTY_FIRST=bi_sub(EXPECTED_FORTY_FIRST,bi_mul_small(QA_POWER,41-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^41 (41 siffer)", CHOSEN_RANK, EXPECTED_FORTY_FIRST)

    WIDE_N=bi_add(WIDE_FORTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^41+1 (42 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^41+1 (42 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"40")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<41;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^41+1 (42 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 42 til 43 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1606 desimalsiffer; framoveromslag: 1570 siffer.
    WIDE_FORTY_SECOND=bi_mul(WIDE_FORTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"42"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_SECOND)
    EXPECTED_FORTY_SECOND=WIDE_FORTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<42;QA_I++) {
        EXPECTED_FORTY_SECOND=bi_sub(EXPECTED_FORTY_SECOND,bi_mul_small(QA_POWER,42-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^42 (42 siffer)", CHOSEN_RANK, EXPECTED_FORTY_SECOND)

    WIDE_N=bi_add(WIDE_FORTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^42+1 (43 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^42+1 (43 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"41")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<42;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^42+1 (43 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 43 til 44 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1644 desimalsiffer; framoveromslag: 1608 siffer.
    WIDE_FORTY_THIRD=bi_mul(WIDE_FORTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"43"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_THIRD)
    EXPECTED_FORTY_THIRD=WIDE_FORTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<43;QA_I++) {
        EXPECTED_FORTY_THIRD=bi_sub(EXPECTED_FORTY_THIRD,bi_mul_small(QA_POWER,43-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^43 (43 siffer)", CHOSEN_RANK, EXPECTED_FORTY_THIRD)

    WIDE_N=bi_add(WIDE_FORTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^43+1 (44 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^43+1 (44 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"42")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<43;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^43+1 (44 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 44 til 45 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1683 desimalsiffer; framoveromslag: 1646 siffer.
    WIDE_FORTY_FOURTH=bi_mul(WIDE_FORTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"44"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_FOURTH)
    EXPECTED_FORTY_FOURTH=WIDE_FORTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<44;QA_I++) {
        EXPECTED_FORTY_FOURTH=bi_sub(EXPECTED_FORTY_FOURTH,bi_mul_small(QA_POWER,44-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^44 (44 siffer)", CHOSEN_RANK, EXPECTED_FORTY_FOURTH)

    WIDE_N=bi_add(WIDE_FORTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^44+1 (45 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^44+1 (45 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"43")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<44;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^44+1 (45 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 45 til 46 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1721 desimalsiffer; framoveromslag: 1684 siffer.
    WIDE_FORTY_FIFTH=bi_mul(WIDE_FORTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"45"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_FIFTH)
    EXPECTED_FORTY_FIFTH=WIDE_FORTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<45;QA_I++) {
        EXPECTED_FORTY_FIFTH=bi_sub(EXPECTED_FORTY_FIFTH,bi_mul_small(QA_POWER,45-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^45 (45 siffer)", CHOSEN_RANK, EXPECTED_FORTY_FIFTH)

    WIDE_N=bi_add(WIDE_FORTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^45+1 (46 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^45+1 (46 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"44")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<45;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^45+1 (46 siffer)", CHOSEN_RANK, EXPECTED_WRAP)



    # Overgang frå 46 til 47 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1759 desimalsiffer; framoveromslag: 1723 siffer.
    WIDE_FORTY_SIXTH=bi_mul(WIDE_FORTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"46"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_SIXTH)
    EXPECTED_FORTY_SIXTH=WIDE_FORTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<46;QA_I++) {
        EXPECTED_FORTY_SIXTH=bi_sub(EXPECTED_FORTY_SIXTH,bi_mul_small(QA_POWER,46-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^46 (46 siffer)", CHOSEN_RANK, EXPECTED_FORTY_SIXTH)

    WIDE_N=bi_add(WIDE_FORTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^46+1 (47 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^46+1 (47 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"45")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<46;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^46+1 (47 siffer)", CHOSEN_RANK, EXPECTED_WRAP)



    # Overgang frå 47 til 48 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1797 desimalsiffer; framoveromslag: 1761 siffer.
    WIDE_FORTY_SEVENTH=bi_mul(WIDE_FORTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"47"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_SEVENTH)
    EXPECTED_FORTY_SEVENTH=WIDE_FORTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<47;QA_I++) {
        EXPECTED_FORTY_SEVENTH=bi_sub(EXPECTED_FORTY_SEVENTH,bi_mul_small(QA_POWER,47-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^47 (47 siffer)", CHOSEN_RANK, EXPECTED_FORTY_SEVENTH)

    WIDE_N=bi_add(WIDE_FORTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^47+1 (48 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^47+1 (48 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"46")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<47;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^47+1 (48 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 48 til 49 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1836 desimalsiffer; framoveromslag: 1799 siffer.
    WIDE_FORTY_EIGHTH=bi_mul(WIDE_FORTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"48"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_EIGHTH)
    EXPECTED_FORTY_EIGHTH=WIDE_FORTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<48;QA_I++) {
        EXPECTED_FORTY_EIGHTH=bi_sub(EXPECTED_FORTY_EIGHTH,bi_mul_small(QA_POWER,48-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^48 (48 siffer)", CHOSEN_RANK, EXPECTED_FORTY_EIGHTH)

    WIDE_N=bi_add(WIDE_FORTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^48+1 (49 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^48+1 (49 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"47")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<48;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^48+1 (49 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 49 til 50 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1874 desimalsiffer; framoveromslag: 1837 siffer.
    WIDE_FORTY_NINTH=bi_mul(WIDE_FORTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"49"); STREAM_STEP=1
    choose_rank_wide(WIDE_FORTY_NINTH)
    EXPECTED_FORTY_NINTH=WIDE_FORTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<49;QA_I++) {
        EXPECTED_FORTY_NINTH=bi_sub(EXPECTED_FORTY_NINTH,bi_mul_small(QA_POWER,49-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^49 (49 siffer)", CHOSEN_RANK, EXPECTED_FORTY_NINTH)

    WIDE_N=bi_add(WIDE_FORTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^49+1 (50 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^49+1 (50 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"48")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<49;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^49+1 (50 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 50 til 51 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1912 desimalsiffer; avvisingsrang: 1; framoveromslag: 1875 siffer.
    WIDE_FIFTIETH=bi_mul(WIDE_FORTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"50"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTIETH)
    EXPECTED_FIFTIETH=WIDE_FIFTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<50;QA_I++) {
        EXPECTED_FIFTIETH=bi_sub(EXPECTED_FIFTIETH,bi_mul_small(QA_POWER,50-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^50 (50 siffer)", CHOSEN_RANK, EXPECTED_FIFTIETH)

    WIDE_N=bi_add(WIDE_FIFTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^50+1 (51 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^50+1 (51 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"49")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<50;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^50+1 (51 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 51 til 52 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1950 desimalsiffer; avvisingsrang: 1; framoveromslag: 1914 siffer.
    WIDE_FIFTY_FIRST=bi_mul(WIDE_FIFTIETH,M)
    STREAM_FIRST=bi_sub(M,"51"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_FIRST)
    EXPECTED_FIFTY_FIRST=WIDE_FIFTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<51;QA_I++) {
        EXPECTED_FIFTY_FIRST=bi_sub(EXPECTED_FIFTY_FIRST,bi_mul_small(QA_POWER,51-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^51 (51 siffer)", CHOSEN_RANK, EXPECTED_FIFTY_FIRST)

    WIDE_N=bi_add(WIDE_FIFTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^51+1 (52 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^51+1 (52 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"50")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<51;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^51+1 (52 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 52 til 53 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 1989 desimalsiffer; avvisingsrang: 1; framoveromslag: 1952 siffer.
    WIDE_FIFTY_SECOND=bi_mul(WIDE_FIFTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"52"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_SECOND)
    EXPECTED_FIFTY_SECOND=WIDE_FIFTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<52;QA_I++) {
        EXPECTED_FIFTY_SECOND=bi_sub(EXPECTED_FIFTY_SECOND,bi_mul_small(QA_POWER,52-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^52 (52 siffer)", CHOSEN_RANK, EXPECTED_FIFTY_SECOND)

    WIDE_N=bi_add(WIDE_FIFTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^52+1 (53 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^52+1 (53 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"51")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<52;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^52+1 (53 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 53 til 54 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2027 desimalsiffer; avvisingsrang: 1; framoveromslag: 1990 siffer.
    WIDE_FIFTY_THIRD=bi_mul(WIDE_FIFTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"53"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_THIRD)
    EXPECTED_FIFTY_THIRD=WIDE_FIFTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<53;QA_I++) {
        EXPECTED_FIFTY_THIRD=bi_sub(EXPECTED_FIFTY_THIRD,bi_mul_small(QA_POWER,53-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^53 (53 siffer)", CHOSEN_RANK, EXPECTED_FIFTY_THIRD)

    WIDE_N=bi_add(WIDE_FIFTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^53+1 (54 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^53+1 (54 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"52")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<53;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^53+1 (54 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 54 til 55 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2065 desimalsiffer; avvisingsrang: 1; framoveromslag: 2028 siffer.
    WIDE_FIFTY_FOURTH=bi_mul(WIDE_FIFTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"54"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_FOURTH)
    EXPECTED_FIFTY_FOURTH=WIDE_FIFTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<54;QA_I++) {
        EXPECTED_FIFTY_FOURTH=bi_sub(EXPECTED_FIFTY_FOURTH,bi_mul_small(QA_POWER,54-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^54 (54 siffer)", CHOSEN_RANK, EXPECTED_FIFTY_FOURTH)

    WIDE_N=bi_add(WIDE_FIFTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^54+1 (55 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^54+1 (55 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"53")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<54;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^54+1 (55 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 55 til 56 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2103 desimalsiffer; avvisingsrang: 1; framoveromslag: 2067 siffer.
    WIDE_FIFTY_FIFTH=bi_mul(WIDE_FIFTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"55"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_FIFTH)
    EXPECTED_FIFTY_FIFTH=WIDE_FIFTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<55;QA_I++) {
        EXPECTED_FIFTY_FIFTH=bi_sub(EXPECTED_FIFTY_FIFTH,bi_mul_small(QA_POWER,55-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^55 (55 siffer)", CHOSEN_RANK, EXPECTED_FIFTY_FIFTH)

    WIDE_N=bi_add(WIDE_FIFTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^55+1 (56 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^55+1 (56 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"54")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<55;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^55+1 (56 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 56 til 57 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2141 desimalsiffer; avvisingsrang: 1; framoveromslag: 2105 siffer.
    WIDE_FIFTY_SIXTH=bi_mul(WIDE_FIFTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"56"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_SIXTH)
    EXPECTED_FIFTY_SIXTH=WIDE_FIFTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<56;QA_I++) {
        EXPECTED_FIFTY_SIXTH=bi_sub(EXPECTED_FIFTY_SIXTH,bi_mul_small(QA_POWER,56-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^56 (56 siffer)", CHOSEN_RANK, EXPECTED_FIFTY_SIXTH)

    WIDE_N=bi_add(WIDE_FIFTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^56+1 (57 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^56+1 (57 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"55")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<56;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^56+1 (57 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 57 til 58 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2180 desimalsiffer; avvisingsrang: 1; framoveromslag: 2143 siffer.
    WIDE_FIFTY_SEVENTH=bi_mul(WIDE_FIFTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"57"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_SEVENTH)
    EXPECTED_FIFTY_SEVENTH=WIDE_FIFTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<57;QA_I++) {
        EXPECTED_FIFTY_SEVENTH=bi_sub(EXPECTED_FIFTY_SEVENTH,bi_mul_small(QA_POWER,57-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^57 (57 siffer)", CHOSEN_RANK, EXPECTED_FIFTY_SEVENTH)

    WIDE_N=bi_add(WIDE_FIFTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^57+1 (58 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^57+1 (58 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"56")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<57;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^57+1 (58 siffer)", CHOSEN_RANK, EXPECTED_WRAP)



    # Overgang frå 58 til 59 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2218 desimalsiffer; avvisingsrang: 1; framoveromslag: 2181 siffer.
    WIDE_FIFTY_EIGHTH=bi_mul(WIDE_FIFTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"58"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_EIGHTH)
    EXPECTED_FIFTY_EIGHTH=WIDE_FIFTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<58;QA_I++) {
        EXPECTED_FIFTY_EIGHTH=bi_sub(EXPECTED_FIFTY_EIGHTH,bi_mul_small(QA_POWER,58-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^58 (58 siffer)", CHOSEN_RANK, EXPECTED_FIFTY_EIGHTH)

    WIDE_N=bi_add(WIDE_FIFTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^58+1 (59 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^58+1 (59 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"57")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<58;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^58+1 (59 siffer)", CHOSEN_RANK, EXPECTED_WRAP)



    # Overgang frå 59 til 60 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2256 desimalsiffer; avvisingsrang: 1; framoveromslag: 2220 siffer.
    WIDE_FIFTY_NINTH=bi_mul(WIDE_FIFTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"59"); STREAM_STEP=1
    choose_rank_wide(WIDE_FIFTY_NINTH)
    EXPECTED_FIFTY_NINTH=WIDE_FIFTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<59;QA_I++) {
        EXPECTED_FIFTY_NINTH=bi_sub(EXPECTED_FIFTY_NINTH,bi_mul_small(QA_POWER,59-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^59 (59 siffer)", CHOSEN_RANK, EXPECTED_FIFTY_NINTH)

    WIDE_N=bi_add(WIDE_FIFTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^59+1 (60 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^59+1 (60 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"58")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<59;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^59+1 (60 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 60 til 61 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2294 desimalsiffer; avvisingsrang: 1; framoveromslag: 2258 siffer.
    WIDE_SIXTIETH=bi_mul(WIDE_FIFTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"60"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTIETH)
    EXPECTED_SIXTIETH=WIDE_SIXTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<60;QA_I++) {
        EXPECTED_SIXTIETH=bi_sub(EXPECTED_SIXTIETH,bi_mul_small(QA_POWER,60-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^60 (60 siffer)", CHOSEN_RANK, EXPECTED_SIXTIETH)

    WIDE_N=bi_add(WIDE_SIXTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^60+1 (61 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^60+1 (61 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"59")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<60;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^60+1 (61 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 61 til 62 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2333 desimalsiffer; avvisingsrang: 1; framoveromslag: 2296 siffer.
    WIDE_SIXTY_FIRST=bi_mul(WIDE_SIXTIETH,M)
    STREAM_FIRST=bi_sub(M,"61"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_FIRST)
    EXPECTED_SIXTY_FIRST=WIDE_SIXTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<61;QA_I++) {
        EXPECTED_SIXTY_FIRST=bi_sub(EXPECTED_SIXTY_FIRST,bi_mul_small(QA_POWER,61-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^61 (61 siffer)", CHOSEN_RANK, EXPECTED_SIXTY_FIRST)

    WIDE_N=bi_add(WIDE_SIXTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^61+1 (62 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^61+1 (62 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"60")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<61;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^61+1 (62 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 62 til 63 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2371 desimalsiffer; avvisingsrang: 1; framoveromslag: 2334 siffer.
    WIDE_SIXTY_SECOND=bi_mul(WIDE_SIXTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"62"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_SECOND)
    EXPECTED_SIXTY_SECOND=WIDE_SIXTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<62;QA_I++) {
        EXPECTED_SIXTY_SECOND=bi_sub(EXPECTED_SIXTY_SECOND,bi_mul_small(QA_POWER,62-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^62 (62 siffer)", CHOSEN_RANK, EXPECTED_SIXTY_SECOND)

    WIDE_N=bi_add(WIDE_SIXTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^62+1 (63 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^62+1 (63 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"61")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<62;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^62+1 (63 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 63 til 64 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2409 desimalsiffer; avvisingsrang: 1; framoveromslag: 2373 siffer.
    WIDE_SIXTY_THIRD=bi_mul(WIDE_SIXTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"63"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_THIRD)
    EXPECTED_SIXTY_THIRD=WIDE_SIXTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<63;QA_I++) {
        EXPECTED_SIXTY_THIRD=bi_sub(EXPECTED_SIXTY_THIRD,bi_mul_small(QA_POWER,63-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^63 (63 siffer)", CHOSEN_RANK, EXPECTED_SIXTY_THIRD)

    WIDE_N=bi_add(WIDE_SIXTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^63+1 (64 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^63+1 (64 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"62")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<63;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^63+1 (64 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 64 til 65 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2447 desimalsiffer; avvisingsrang: 1; framoveromslag: 2411 siffer.
    WIDE_SIXTY_FOURTH=bi_mul(WIDE_SIXTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"64"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_FOURTH)
    EXPECTED_SIXTY_FOURTH=WIDE_SIXTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<64;QA_I++) {
        EXPECTED_SIXTY_FOURTH=bi_sub(EXPECTED_SIXTY_FOURTH,bi_mul_small(QA_POWER,64-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^64 (64 siffer)", CHOSEN_RANK, EXPECTED_SIXTY_FOURTH)

    WIDE_N=bi_add(WIDE_SIXTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^64+1 (65 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^64+1 (65 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"63")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<64;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^64+1 (65 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    # Overgang frå 65 til 66 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2486 desimalsiffer; avvisingsrang: 1; framoveromslag: 2449 siffer.
    WIDE_SIXTY_FIFTH=bi_mul(WIDE_SIXTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"65"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_FIFTH)
    EXPECTED_SIXTY_FIFTH=WIDE_SIXTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<65;QA_I++) {
        EXPECTED_SIXTY_FIFTH=bi_sub(EXPECTED_SIXTY_FIFTH,bi_mul_small(QA_POWER,65-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^65 (65 siffer)", CHOSEN_RANK, EXPECTED_SIXTY_FIFTH)

    WIDE_N=bi_add(WIDE_SIXTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^65+1 (66 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^65+1 (66 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"64")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<65;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^65+1 (66 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 66 til 67 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2524 desimalsiffer; avvisingsrang: 1; framoveromslag: 2487 siffer.
    WIDE_SIXTY_SIXTH=bi_mul(WIDE_SIXTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"66"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_SIXTH)
    EXPECTED_SIXTY_SIXTH=WIDE_SIXTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<66;QA_I++) {
        EXPECTED_SIXTY_SIXTH=bi_sub(EXPECTED_SIXTY_SIXTH,bi_mul_small(QA_POWER,66-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^66 (66 siffer)", CHOSEN_RANK, EXPECTED_SIXTY_SIXTH)

    WIDE_N=bi_add(WIDE_SIXTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^66+1 (67 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^66+1 (67 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"65")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<66;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^66+1 (67 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 67 til 68 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2562 desimalsiffer; avvisingsrang: 1; framoveromslag: 2526 siffer.
    WIDE_SIXTY_SEVENTH=bi_mul(WIDE_SIXTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"67"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_SEVENTH)
    EXPECTED_SIXTY_SEVENTH=WIDE_SIXTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<67;QA_I++) {
        EXPECTED_SIXTY_SEVENTH=bi_sub(EXPECTED_SIXTY_SEVENTH,bi_mul_small(QA_POWER,67-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^67 (67 siffer)", CHOSEN_RANK, EXPECTED_SIXTY_SEVENTH)

    WIDE_N=bi_add(WIDE_SIXTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^67+1 (68 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^67+1 (68 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"66")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<67;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^67+1 (68 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 68 til 69 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2600 desimalsiffer; avvisingsrang: 1; framoveromslag: 2564 siffer.
    WIDE_SIXTY_EIGHTH=bi_mul(WIDE_SIXTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"68"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_EIGHTH)
    EXPECTED_SIXTY_EIGHTH=WIDE_SIXTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<68;QA_I++) {
        EXPECTED_SIXTY_EIGHTH=bi_sub(EXPECTED_SIXTY_EIGHTH,bi_mul_small(QA_POWER,68-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^68 (68 siffer)", CHOSEN_RANK, EXPECTED_SIXTY_EIGHTH)

    WIDE_N=bi_add(WIDE_SIXTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^68+1 (69 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^68+1 (69 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"67")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<68;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^68+1 (69 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 69 til 70 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2638 desimalsiffer; avvisingsrang: 1; framoveromslag: 2602 siffer.
    WIDE_SIXTY_NINTH=bi_mul(WIDE_SIXTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"69"); STREAM_STEP=1
    choose_rank_wide(WIDE_SIXTY_NINTH)
    EXPECTED_SIXTY_NINTH=WIDE_SIXTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<69;QA_I++) {
        EXPECTED_SIXTY_NINTH=bi_sub(EXPECTED_SIXTY_NINTH,bi_mul_small(QA_POWER,69-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^69 (69 siffer)", CHOSEN_RANK, EXPECTED_SIXTY_NINTH)

    WIDE_N=bi_add(WIDE_SIXTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^69+1 (70 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^69+1 (70 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"68")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<69;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^69+1 (70 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 70 til 71 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2677 desimalsiffer; avvisingsrang: 1; framoveromslag: 2640 siffer.
    WIDE_SEVENTIETH=bi_mul(WIDE_SIXTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"70"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTIETH)
    EXPECTED_SEVENTIETH=WIDE_SEVENTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<70;QA_I++) {
        EXPECTED_SEVENTIETH=bi_sub(EXPECTED_SEVENTIETH,bi_mul_small(QA_POWER,70-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^70 (70 siffer)", CHOSEN_RANK, EXPECTED_SEVENTIETH)

    WIDE_N=bi_add(WIDE_SEVENTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^70+1 (71 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^70+1 (71 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"69")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<70;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^70+1 (71 siffer)", CHOSEN_RANK, EXPECTED_WRAP)



    # Overgang frå 71 til 72 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2715 desimalsiffer; avvisingsrang: 1; framoveromslag: 2678 siffer.
    WIDE_SEVENTY_FIRST=bi_mul(WIDE_SEVENTIETH,M)
    STREAM_FIRST=bi_sub(M,"71"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_FIRST)
    EXPECTED_SEVENTY_FIRST=WIDE_SEVENTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<71;QA_I++) {
        EXPECTED_SEVENTY_FIRST=bi_sub(EXPECTED_SEVENTY_FIRST,bi_mul_small(QA_POWER,71-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^71 (71 siffer)", CHOSEN_RANK, EXPECTED_SEVENTY_FIRST)

    WIDE_N=bi_add(WIDE_SEVENTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^71+1 (72 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^71+1 (72 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"70")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<71;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^71+1 (72 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 72 til 73 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2753 desimalsiffer; avvisingsrang: 1; framoveromslag: 2717 siffer.
    WIDE_SEVENTY_SECOND=bi_mul(WIDE_SEVENTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"72"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_SECOND)
    EXPECTED_SEVENTY_SECOND=WIDE_SEVENTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<72;QA_I++) {
        EXPECTED_SEVENTY_SECOND=bi_sub(EXPECTED_SEVENTY_SECOND,bi_mul_small(QA_POWER,72-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^72 (72 siffer)", CHOSEN_RANK, EXPECTED_SEVENTY_SECOND)

    WIDE_N=bi_add(WIDE_SEVENTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^72+1 (73 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^72+1 (73 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"71")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<72;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^72+1 (73 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 73 til 74 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt (4/4).
    # Grense og bakoveraksept: 2791 desimalsiffer; avvisingsrang: 1; framoveromslag: 2755 siffer.
    WIDE_SEVENTY_THIRD=bi_mul(WIDE_SEVENTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"73"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_THIRD)
    EXPECTED_SEVENTY_THIRD=WIDE_SEVENTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<73;QA_I++) {
        EXPECTED_SEVENTY_THIRD=bi_sub(EXPECTED_SEVENTY_THIRD,bi_mul_small(QA_POWER,73-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^73 (73 siffer)", CHOSEN_RANK, EXPECTED_SEVENTY_THIRD)

    WIDE_N=bi_add(WIDE_SEVENTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^73+1 (74 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^73+1 (74 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"72")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<73;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^73+1 (74 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 74 til 75 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med JS BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 2830 desimalsiffer; avvisingsrang: 1; framoveromslag: 2793 siffer.
    WIDE_SEVENTY_FOURTH=bi_mul(WIDE_SEVENTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"74"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_FOURTH)
    EXPECTED_SEVENTY_FOURTH=WIDE_SEVENTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<74;QA_I++) {
        EXPECTED_SEVENTY_FOURTH=bi_sub(EXPECTED_SEVENTY_FOURTH,bi_mul_small(QA_POWER,74-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^74 (74 siffer)", CHOSEN_RANK, EXPECTED_SEVENTY_FOURTH)

    WIDE_N=bi_add(WIDE_SEVENTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^74+1 (75 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^74+1 (75 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"73")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<74;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^74+1 (75 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 75 til 76 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med JS BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 2868 desimalsiffer; avvisingsrang: 1; framoveromslag: 2831 siffer.
    WIDE_SEVENTY_FIFTH=bi_mul(WIDE_SEVENTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"75"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_FIFTH)
    EXPECTED_SEVENTY_FIFTH=WIDE_SEVENTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<75;QA_I++) {
        EXPECTED_SEVENTY_FIFTH=bi_sub(EXPECTED_SEVENTY_FIFTH,bi_mul_small(QA_POWER,75-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^75 (75 siffer)", CHOSEN_RANK, EXPECTED_SEVENTY_FIFTH)

    WIDE_N=bi_add(WIDE_SEVENTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^75+1 (76 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^75+1 (76 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"74")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<75;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^75+1 (76 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 76 til 77 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 2906 desimalsiffer; avvisingsrang: 1; framoveromslag: 2870 siffer.
    WIDE_SEVENTY_SIXTH=bi_mul(WIDE_SEVENTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"76"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_SIXTH)
    EXPECTED_SEVENTY_SIXTH=WIDE_SEVENTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<76;QA_I++) {
        EXPECTED_SEVENTY_SIXTH=bi_sub(EXPECTED_SEVENTY_SIXTH,bi_mul_small(QA_POWER,76-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^76 (76 siffer)", CHOSEN_RANK, EXPECTED_SEVENTY_SIXTH)

    WIDE_N=bi_add(WIDE_SEVENTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^76+1 (77 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^76+1 (77 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"75")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<76;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^76+1 (77 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 77 til 78 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 2944 desimalsiffer; avvisingsrang: 1; framoveromslag: 2908 siffer.
    WIDE_SEVENTY_SEVENTH=bi_mul(WIDE_SEVENTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"77"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_SEVENTH)
    EXPECTED_SEVENTY_SEVENTH=WIDE_SEVENTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<77;QA_I++) {
        EXPECTED_SEVENTY_SEVENTH=bi_sub(EXPECTED_SEVENTY_SEVENTH,bi_mul_small(QA_POWER,77-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^77 (77 siffer)", CHOSEN_RANK, EXPECTED_SEVENTY_SEVENTH)

    WIDE_N=bi_add(WIDE_SEVENTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^77+1 (78 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^77+1 (78 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"76")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<77;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^77+1 (78 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 78 til 79 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 2983 desimalsiffer; avvisingsrang: 1; framoveromslag: 2946 siffer.
    WIDE_SEVENTY_EIGHTH=bi_mul(WIDE_SEVENTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"78"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_EIGHTH)
    EXPECTED_SEVENTY_EIGHTH=WIDE_SEVENTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<78;QA_I++) {
        EXPECTED_SEVENTY_EIGHTH=bi_sub(EXPECTED_SEVENTY_EIGHTH,bi_mul_small(QA_POWER,78-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^78 (78 siffer)", CHOSEN_RANK, EXPECTED_SEVENTY_EIGHTH)

    WIDE_N=bi_add(WIDE_SEVENTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^78+1 (79 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^78+1 (79 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"77")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<78;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^78+1 (79 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 79 til 80 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 3021 desimalsiffer; avvisingsrang: 1; framoveromslag: 2984 siffer.
    WIDE_SEVENTY_NINTH=bi_mul(WIDE_SEVENTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"79"); STREAM_STEP=1
    choose_rank_wide(WIDE_SEVENTY_NINTH)
    EXPECTED_SEVENTY_NINTH=WIDE_SEVENTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<79;QA_I++) {
        EXPECTED_SEVENTY_NINTH=bi_sub(EXPECTED_SEVENTY_NINTH,bi_mul_small(QA_POWER,79-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^79 (79 siffer)", CHOSEN_RANK, EXPECTED_SEVENTY_NINTH)

    WIDE_N=bi_add(WIDE_SEVENTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^79+1 (80 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^79+1 (80 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"78")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<79;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^79+1 (80 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 80 til 81 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med JS BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 3059 desimalsiffer; avvisingsrang: 1; framoveromslag: 3023 siffer.
    WIDE_EIGHTIETH=bi_mul(WIDE_SEVENTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"80"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTIETH)
    EXPECTED_EIGHTIETH=WIDE_EIGHTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<80;QA_I++) {
        EXPECTED_EIGHTIETH=bi_sub(EXPECTED_EIGHTIETH,bi_mul_small(QA_POWER,80-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^80 (80 siffer)", CHOSEN_RANK, EXPECTED_EIGHTIETH)

    WIDE_N=bi_add(WIDE_EIGHTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^80+1 (81 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^80+1 (81 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"79")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<80;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^80+1 (81 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 81 til 82 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med JS BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 3097 desimalsiffer; avvisingsrang: 1; framoveromslag: 3061 siffer.
    WIDE_EIGHTY_FIRST=bi_mul(WIDE_EIGHTIETH,M)
    STREAM_FIRST=bi_sub(M,"81"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_FIRST)
    EXPECTED_EIGHTY_FIRST=WIDE_EIGHTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<81;QA_I++) {
        EXPECTED_EIGHTY_FIRST=bi_sub(EXPECTED_EIGHTY_FIRST,bi_mul_small(QA_POWER,81-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^81 (81 siffer)", CHOSEN_RANK, EXPECTED_EIGHTY_FIRST)

    WIDE_N=bi_add(WIDE_EIGHTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^81+1 (82 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^81+1 (82 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"80")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<81;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^81+1 (82 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 82 til 83 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med JS BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 3135 desimalsiffer; avvisingsrang: 1; framoveromslag: 3099 siffer.
    WIDE_EIGHTY_SECOND=bi_mul(WIDE_EIGHTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"82"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_SECOND)
    EXPECTED_EIGHTY_SECOND=WIDE_EIGHTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<82;QA_I++) {
        EXPECTED_EIGHTY_SECOND=bi_sub(EXPECTED_EIGHTY_SECOND,bi_mul_small(QA_POWER,82-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^82 (82 siffer)", CHOSEN_RANK, EXPECTED_EIGHTY_SECOND)

    WIDE_N=bi_add(WIDE_EIGHTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^82+1 (83 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^82+1 (83 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"81")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<82;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^82+1 (83 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 83 til 84 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med JS BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 3174 desimalsiffer; avvisingsrang: 1; framoveromslag: 3137 siffer.
    WIDE_EIGHTY_THIRD=bi_mul(WIDE_EIGHTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"83"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_THIRD)
    EXPECTED_EIGHTY_THIRD=WIDE_EIGHTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<83;QA_I++) {
        EXPECTED_EIGHTY_THIRD=bi_sub(EXPECTED_EIGHTY_THIRD,bi_mul_small(QA_POWER,83-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^83 (83 siffer)", CHOSEN_RANK, EXPECTED_EIGHTY_THIRD)

    WIDE_N=bi_add(WIDE_EIGHTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^83+1 (84 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^83+1 (84 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"82")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<83;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^83+1 (84 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 84 til 85 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med JS BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 3212 desimalsiffer; avvisingsrang: 1; framoveromslag: 3176 siffer.
    WIDE_EIGHTY_FOURTH=bi_mul(WIDE_EIGHTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"84"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_FOURTH)
    EXPECTED_EIGHTY_FOURTH=WIDE_EIGHTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<84;QA_I++) {
        EXPECTED_EIGHTY_FOURTH=bi_sub(EXPECTED_EIGHTY_FOURTH,bi_mul_small(QA_POWER,84-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^84 (84 siffer)", CHOSEN_RANK, EXPECTED_EIGHTY_FOURTH)

    WIDE_N=bi_add(WIDE_EIGHTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^84+1 (85 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^84+1 (85 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"83")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<84;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^84+1 (85 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 85 til 86 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med JS BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 3250 desimalsiffer; avvisingsrang: 1; framoveromslag: 3214 siffer.
    WIDE_EIGHTY_FIFTH=bi_mul(WIDE_EIGHTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"85"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_FIFTH)
    EXPECTED_EIGHTY_FIFTH=WIDE_EIGHTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<85;QA_I++) {
        EXPECTED_EIGHTY_FIFTH=bi_sub(EXPECTED_EIGHTY_FIFTH,bi_mul_small(QA_POWER,85-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^85 (85 siffer)", CHOSEN_RANK, EXPECTED_EIGHTY_FIFTH)

    WIDE_N=bi_add(WIDE_EIGHTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^85+1 (86 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^85+1 (86 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"84")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<85;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^85+1 (86 siffer)", CHOSEN_RANK, EXPECTED_WRAP)



    # Overgang frå 86 til 87 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med JS BigInt og symbolske kontrollverdiar (4/4).
    # Grense og bakoveraksept: 3288 desimalsiffer; avvisingsrang: 1; framoveromslag: 3252 siffer.
    WIDE_EIGHTY_SIXTH=bi_mul(WIDE_EIGHTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"86"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_SIXTH)
    EXPECTED_EIGHTY_SIXTH=WIDE_EIGHTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<86;QA_I++) {
        EXPECTED_EIGHTY_SIXTH=bi_sub(EXPECTED_EIGHTY_SIXTH,bi_mul_small(QA_POWER,86-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^86 (86 siffer)", CHOSEN_RANK, EXPECTED_EIGHTY_SIXTH)

    WIDE_N=bi_add(WIDE_EIGHTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^86+1 (87 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^86+1 (87 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"85")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<86;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^86+1 (87 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 87 til 88 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka rasjonale summar (4/4).
    # Grense og bakoveraksept: 3327 desimalsiffer; avvisingsrang: 1; framoveromslag: 3290 siffer.
    WIDE_EIGHTY_SEVENTH=bi_mul(WIDE_EIGHTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"87"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_SEVENTH)
    EXPECTED_EIGHTY_SEVENTH=WIDE_EIGHTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<87;QA_I++) {
        EXPECTED_EIGHTY_SEVENTH=bi_sub(EXPECTED_EIGHTY_SEVENTH,bi_mul_small(QA_POWER,87-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^87 (87 siffer)", CHOSEN_RANK, EXPECTED_EIGHTY_SEVENTH)

    WIDE_N=bi_add(WIDE_EIGHTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^87+1 (88 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^87+1 (88 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"86")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<87;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^87+1 (88 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 88 til 89 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka rasjonale summar (4/4).
    # Grense og bakoveraksept: 3365 desimalsiffer; avvisingsrang: 1; framoveromslag: 3329 siffer.
    WIDE_EIGHTY_EIGHTH=bi_mul(WIDE_EIGHTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"88"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_EIGHTH)
    EXPECTED_EIGHTY_EIGHTH=WIDE_EIGHTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<88;QA_I++) {
        EXPECTED_EIGHTY_EIGHTH=bi_sub(EXPECTED_EIGHTY_EIGHTH,bi_mul_small(QA_POWER,88-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^88 (88 siffer)", CHOSEN_RANK, EXPECTED_EIGHTY_EIGHTH)

    WIDE_N=bi_add(WIDE_EIGHTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^88+1 (89 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^88+1 (89 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"87")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<88;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^88+1 (89 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 89 til 90 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka rasjonale summar (4/4).
    # Grense og bakoveraksept: 3403 desimalsiffer; avvisingsrang: 1; framoveromslag: 3367 siffer.
    WIDE_EIGHTY_NINTH=bi_mul(WIDE_EIGHTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"89"); STREAM_STEP=1
    choose_rank_wide(WIDE_EIGHTY_NINTH)
    EXPECTED_EIGHTY_NINTH=WIDE_EIGHTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<89;QA_I++) {
        EXPECTED_EIGHTY_NINTH=bi_sub(EXPECTED_EIGHTY_NINTH,bi_mul_small(QA_POWER,89-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^89 (89 siffer)", CHOSEN_RANK, EXPECTED_EIGHTY_NINTH)

    WIDE_N=bi_add(WIDE_EIGHTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^89+1 (90 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^89+1 (90 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"88")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<89;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^89+1 (90 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 90 til 91 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka rasjonale summar (4/4).
    # Grense og bakoveraksept: 3441 desimalsiffer; avvisingsrang: 1; framoveromslag: 3405 siffer.
    WIDE_NINETIETH=bi_mul(WIDE_EIGHTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"90"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETIETH)
    EXPECTED_NINETIETH=WIDE_NINETIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<90;QA_I++) {
        EXPECTED_NINETIETH=bi_sub(EXPECTED_NINETIETH,bi_mul_small(QA_POWER,90-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^90 (90 siffer)", CHOSEN_RANK, EXPECTED_NINETIETH)

    WIDE_N=bi_add(WIDE_NINETIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^90+1 (91 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^90+1 (91 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"89")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<90;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^90+1 (91 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 91 til 92 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka rasjonale summar (4/4).
    # Grense og bakoveraksept: 3480 desimalsiffer; avvisingsrang: 1; framoveromslag: 3443 siffer.
    WIDE_NINETY_FIRST=bi_mul(WIDE_NINETIETH,M)
    STREAM_FIRST=bi_sub(M,"91"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_FIRST)
    EXPECTED_NINETY_FIRST=WIDE_NINETY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<91;QA_I++) {
        EXPECTED_NINETY_FIRST=bi_sub(EXPECTED_NINETY_FIRST,bi_mul_small(QA_POWER,91-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^91 (91 siffer)", CHOSEN_RANK, EXPECTED_NINETY_FIRST)

    WIDE_N=bi_add(WIDE_NINETY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^91+1 (92 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^91+1 (92 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"90")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<91;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^91+1 (92 siffer)", CHOSEN_RANK, EXPECTED_WRAP)



    # Overgang frå 92 til 93 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med JS BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3518 desimalsiffer; avvisingsrang: 1; framoveromslag: 3481 siffer.
    WIDE_NINETY_SECOND=bi_mul(WIDE_NINETY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"92"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_SECOND)
    EXPECTED_NINETY_SECOND=WIDE_NINETY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<92;QA_I++) {
        EXPECTED_NINETY_SECOND=bi_sub(EXPECTED_NINETY_SECOND,bi_mul_small(QA_POWER,92-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^92 (92 siffer)", CHOSEN_RANK, EXPECTED_NINETY_SECOND)

    WIDE_N=bi_add(WIDE_NINETY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^92+1 (93 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^92+1 (93 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"91")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<92;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^92+1 (93 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 93 til 94 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3556 desimalsiffer; avvisingsrang: 1; framoveromslag: 3520 siffer.
    WIDE_NINETY_THIRD=bi_mul(WIDE_NINETY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"93"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_THIRD)
    EXPECTED_NINETY_THIRD=WIDE_NINETY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<93;QA_I++) {
        EXPECTED_NINETY_THIRD=bi_sub(EXPECTED_NINETY_THIRD,bi_mul_small(QA_POWER,93-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^93 (93 siffer)", CHOSEN_RANK, EXPECTED_NINETY_THIRD)

    WIDE_N=bi_add(WIDE_NINETY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^93+1 (94 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^93+1 (94 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"92")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<93;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^93+1 (94 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 94 til 95 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3594 desimalsiffer; avvisingsrang: 1; framoveromslag: 3558 siffer.
    WIDE_NINETY_FOURTH=bi_mul(WIDE_NINETY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"94"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_FOURTH)
    EXPECTED_NINETY_FOURTH=WIDE_NINETY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<94;QA_I++) {
        EXPECTED_NINETY_FOURTH=bi_sub(EXPECTED_NINETY_FOURTH,bi_mul_small(QA_POWER,94-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^94 (94 siffer)", CHOSEN_RANK, EXPECTED_NINETY_FOURTH)

    WIDE_N=bi_add(WIDE_NINETY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^94+1 (95 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^94+1 (95 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"93")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<94;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^94+1 (95 siffer)", CHOSEN_RANK, EXPECTED_WRAP)



    # Overgang frå 95 til 96 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3632 desimalsiffer; avvisingsrang: 1; framoveromslag: 3596 siffer.
    WIDE_NINETY_FIFTH=bi_mul(WIDE_NINETY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"95"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_FIFTH)
    EXPECTED_NINETY_FIFTH=WIDE_NINETY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<95;QA_I++) {
        EXPECTED_NINETY_FIFTH=bi_sub(EXPECTED_NINETY_FIFTH,bi_mul_small(QA_POWER,95-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^95 (95 siffer)", CHOSEN_RANK, EXPECTED_NINETY_FIFTH)

    WIDE_N=bi_add(WIDE_NINETY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^95+1 (96 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^95+1 (96 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"94")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<95;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^95+1 (96 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 96 til 97 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3671 desimalsiffer; avvisingsrang: 1; framoveromslag: 3634 siffer.
    WIDE_NINETY_SIXTH=bi_mul(WIDE_NINETY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"96"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_SIXTH)
    EXPECTED_NINETY_SIXTH=WIDE_NINETY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<96;QA_I++) {
        EXPECTED_NINETY_SIXTH=bi_sub(EXPECTED_NINETY_SIXTH,bi_mul_small(QA_POWER,96-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^96 (96 siffer)", CHOSEN_RANK, EXPECTED_NINETY_SIXTH)

    WIDE_N=bi_add(WIDE_NINETY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^96+1 (97 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^96+1 (97 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"95")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<96;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^96+1 (97 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 97 til 98 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3709 desimalsiffer; avvisingsrang: 1; framoveromslag: 3673 siffer.
    WIDE_NINETY_SEVENTH=bi_mul(WIDE_NINETY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"97"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_SEVENTH)
    EXPECTED_NINETY_SEVENTH=WIDE_NINETY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<97;QA_I++) {
        EXPECTED_NINETY_SEVENTH=bi_sub(EXPECTED_NINETY_SEVENTH,bi_mul_small(QA_POWER,97-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^97 (97 siffer)", CHOSEN_RANK, EXPECTED_NINETY_SEVENTH)

    WIDE_N=bi_add(WIDE_NINETY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^97+1 (98 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^97+1 (98 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"96")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<97;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^97+1 (98 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 98 til 99 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3747 desimalsiffer; avvisingsrang: 1; framoveromslag: 3711 siffer.
    WIDE_NINETY_EIGHTH=bi_mul(WIDE_NINETY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"98"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_EIGHTH)
    EXPECTED_NINETY_EIGHTH=WIDE_NINETY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<98;QA_I++) {
        EXPECTED_NINETY_EIGHTH=bi_sub(EXPECTED_NINETY_EIGHTH,bi_mul_small(QA_POWER,98-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^98 (98 siffer)", CHOSEN_RANK, EXPECTED_NINETY_EIGHTH)

    WIDE_N=bi_add(WIDE_NINETY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^98+1 (99 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^98+1 (99 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"97")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<98;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^98+1 (99 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 99 til 100 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3785 desimalsiffer; avvisingsrang: 1; framoveromslag: 3749 siffer.
    WIDE_NINETY_NINTH=bi_mul(WIDE_NINETY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"99"); STREAM_STEP=1
    choose_rank_wide(WIDE_NINETY_NINTH)
    EXPECTED_NINETY_NINTH=WIDE_NINETY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<99;QA_I++) {
        EXPECTED_NINETY_NINTH=bi_sub(EXPECTED_NINETY_NINTH,bi_mul_small(QA_POWER,99-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^99 (99 siffer)", CHOSEN_RANK, EXPECTED_NINETY_NINTH)

    WIDE_N=bi_add(WIDE_NINETY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^99+1 (100 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^99+1 (100 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"98")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<99;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^99+1 (100 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 100 til 101 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3824 desimalsiffer; avvisingsrang: 1; framoveromslag: 3787 siffer.
    WIDE_HUNDREDTH=bi_mul(WIDE_NINETY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"100"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDREDTH)
    EXPECTED_HUNDREDTH=WIDE_HUNDREDTH
    QA_POWER="1"
    for (QA_I=0;QA_I<100;QA_I++) {
        EXPECTED_HUNDREDTH=bi_sub(EXPECTED_HUNDREDTH,bi_mul_small(QA_POWER,100-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^100 (100 siffer)", CHOSEN_RANK, EXPECTED_HUNDREDTH)

    WIDE_N=bi_add(WIDE_HUNDREDTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^100+1 (101 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^100+1 (101 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"99")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<100;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^100+1 (101 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 101 til 102 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3862 desimalsiffer; avvisingsrang: 1; framoveromslag: 3826 siffer.
    WIDE_HUNDRED_FIRST=bi_mul(WIDE_HUNDREDTH,M)
    STREAM_FIRST=bi_sub(M,"101"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIRST)
    EXPECTED_HUNDRED_FIRST=WIDE_HUNDRED_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<101;QA_I++) {
        EXPECTED_HUNDRED_FIRST=bi_sub(EXPECTED_HUNDRED_FIRST,bi_mul_small(QA_POWER,101-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^101 (101 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^101+1 (102 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^101+1 (102 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"100")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<101;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^101+1 (102 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 102 til 103 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3900 desimalsiffer; avvisingsrang: 1; framoveromslag: 3864 siffer.
    WIDE_HUNDRED_SECOND=bi_mul(WIDE_HUNDRED_FIRST,M)
    STREAM_FIRST=bi_sub(M,"102"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SECOND)
    EXPECTED_HUNDRED_SECOND=WIDE_HUNDRED_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<102;QA_I++) {
        EXPECTED_HUNDRED_SECOND=bi_sub(EXPECTED_HUNDRED_SECOND,bi_mul_small(QA_POWER,102-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^102 (102 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^102+1 (103 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^102+1 (103 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"101")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<102;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^102+1 (103 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 103 til 104 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3938 desimalsiffer; avvisingsrang: 1; framoveromslag: 3902 siffer.
    WIDE_HUNDRED_THIRD=bi_mul(WIDE_HUNDRED_SECOND,M)
    STREAM_FIRST=bi_sub(M,"103"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRD)
    EXPECTED_HUNDRED_THIRD=WIDE_HUNDRED_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<103;QA_I++) {
        EXPECTED_HUNDRED_THIRD=bi_sub(EXPECTED_HUNDRED_THIRD,bi_mul_small(QA_POWER,103-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^103 (103 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^103+1 (104 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^103+1 (104 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"102")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<103;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^103+1 (104 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 104 til 105 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 3977 desimalsiffer; avvisingsrang: 1; framoveromslag: 3940 siffer.
    WIDE_HUNDRED_FOURTH=bi_mul(WIDE_HUNDRED_THIRD,M)
    STREAM_FIRST=bi_sub(M,"104"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FOURTH)
    EXPECTED_HUNDRED_FOURTH=WIDE_HUNDRED_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<104;QA_I++) {
        EXPECTED_HUNDRED_FOURTH=bi_sub(EXPECTED_HUNDRED_FOURTH,bi_mul_small(QA_POWER,104-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^104 (104 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^104+1 (105 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^104+1 (105 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"103")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<104;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^104+1 (105 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 105 til 106 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 4015 desimalsiffer; avvisingsrang: 1; framoveromslag: 3979 siffer.
    WIDE_HUNDRED_FIFTH=bi_mul(WIDE_HUNDRED_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"105"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTH)
    EXPECTED_HUNDRED_FIFTH=WIDE_HUNDRED_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<105;QA_I++) {
        EXPECTED_HUNDRED_FIFTH=bi_sub(EXPECTED_HUNDRED_FIFTH,bi_mul_small(QA_POWER,105-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^105 (105 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^105+1 (106 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^105+1 (106 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"104")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<105;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^105+1 (106 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 106 til 107 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 4053 desimalsiffer; avvisingsrang: 1; framoveromslag: 4017 siffer.
    WIDE_HUNDRED_SIXTH=bi_mul(WIDE_HUNDRED_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"106"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTH)
    EXPECTED_HUNDRED_SIXTH=WIDE_HUNDRED_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<106;QA_I++) {
        EXPECTED_HUNDRED_SIXTH=bi_sub(EXPECTED_HUNDRED_SIXTH,bi_mul_small(QA_POWER,106-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^106 (106 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^106+1 (107 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^106+1 (107 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"105")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<106;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^106+1 (107 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 107 til 108 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 4091 desimalsiffer; avvisingsrang: 1; framoveromslag: 4055 siffer.
    WIDE_HUNDRED_SEVENTH=bi_mul(WIDE_HUNDRED_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"107"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTH)
    EXPECTED_HUNDRED_SEVENTH=WIDE_HUNDRED_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<107;QA_I++) {
        EXPECTED_HUNDRED_SEVENTH=bi_sub(EXPECTED_HUNDRED_SEVENTH,bi_mul_small(QA_POWER,107-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^107 (107 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^107+1 (108 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^107+1 (108 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"106")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<107;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^107+1 (108 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 108 til 109 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 4129 desimalsiffer; avvisingsrang: 1; framoveromslag: 4093 siffer.
    WIDE_HUNDRED_EIGHTH=bi_mul(WIDE_HUNDRED_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"108"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_EIGHTH)
    EXPECTED_HUNDRED_EIGHTH=WIDE_HUNDRED_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<108;QA_I++) {
        EXPECTED_HUNDRED_EIGHTH=bi_sub(EXPECTED_HUNDRED_EIGHTH,bi_mul_small(QA_POWER,108-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^108 (108 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_EIGHTH)

    WIDE_N=bi_add(WIDE_HUNDRED_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^108+1 (109 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^108+1 (109 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"107")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<108;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^108+1 (109 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 109 til 110 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 4168 desimalsiffer; avvisingsrang: 1; framoveromslag: 4131 siffer.
    WIDE_HUNDRED_NINTH=bi_mul(WIDE_HUNDRED_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"109"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_NINTH)
    EXPECTED_HUNDRED_NINTH=WIDE_HUNDRED_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<109;QA_I++) {
        EXPECTED_HUNDRED_NINTH=bi_sub(EXPECTED_HUNDRED_NINTH,bi_mul_small(QA_POWER,109-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^109 (109 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_NINTH)

    WIDE_N=bi_add(WIDE_HUNDRED_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^109+1 (110 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^109+1 (110 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"108")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<109;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^109+1 (110 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 110 til 111 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 4206 desimalsiffer; avvisingsrang: 1; framoveromslag: 4170 siffer.
    WIDE_HUNDRED_TENTH=bi_mul(WIDE_HUNDRED_NINTH,M)
    STREAM_FIRST=bi_sub(M,"110"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TENTH)
    EXPECTED_HUNDRED_TENTH=WIDE_HUNDRED_TENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<110;QA_I++) {
        EXPECTED_HUNDRED_TENTH=bi_sub(EXPECTED_HUNDRED_TENTH,bi_mul_small(QA_POWER,110-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^110 (110 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^110+1 (111 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^110+1 (111 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"109")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<110;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^110+1 (111 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 111 til 112 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 4244 desimalsiffer; avvisingsrang: 1; framoveromslag: 4208 siffer.
    WIDE_HUNDRED_ELEVENTH=bi_mul(WIDE_HUNDRED_TENTH,M)
    STREAM_FIRST=bi_sub(M,"111"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_ELEVENTH)
    EXPECTED_HUNDRED_ELEVENTH=WIDE_HUNDRED_ELEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<111;QA_I++) {
        EXPECTED_HUNDRED_ELEVENTH=bi_sub(EXPECTED_HUNDRED_ELEVENTH,bi_mul_small(QA_POWER,111-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^111 (111 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_ELEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_ELEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^111+1 (112 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^111+1 (112 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"110")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<111;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^111+1 (112 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 112 til 113 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 4282 desimalsiffer; avvisingsrang: 1; framoveromslag: 4246 siffer.
    WIDE_HUNDRED_TWELFTH=bi_mul(WIDE_HUNDRED_ELEVENTH,M)
    STREAM_FIRST=bi_sub(M,"112"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWELFTH)
    EXPECTED_HUNDRED_TWELFTH=WIDE_HUNDRED_TWELFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<112;QA_I++) {
        EXPECTED_HUNDRED_TWELFTH=bi_sub(EXPECTED_HUNDRED_TWELFTH,bi_mul_small(QA_POWER,112-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^112 (112 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWELFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWELFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^112+1 (113 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^112+1 (113 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"111")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<112;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^112+1 (113 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 113 til 114 siffer ved M=2^127−1.
    # Uavhengig posisjonell kontroll med BigInt og lukka former (4/4).
    # Grense og bakoveraksept: 4321 desimalsiffer; avvisingsrang: 1; framoveromslag: 4284 siffer.
    WIDE_HUNDRED_THIRTEENTH=bi_mul(WIDE_HUNDRED_TWELFTH,M)
    STREAM_FIRST=bi_sub(M,"113"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTEENTH)
    EXPECTED_HUNDRED_THIRTEENTH=WIDE_HUNDRED_THIRTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<113;QA_I++) {
        EXPECTED_HUNDRED_THIRTEENTH=bi_sub(EXPECTED_HUNDRED_THIRTEENTH,bi_mul_small(QA_POWER,113-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^113 (113 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^113+1 (114 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^113+1 (114 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"112")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<113;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^113+1 (114 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 114 til 115 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4359 desimalsiffer; avvisingsrang: 1; framoveromslag: 4323 siffer.
    WIDE_HUNDRED_FOURTEENTH=bi_mul(WIDE_HUNDRED_THIRTEENTH,M)
    STREAM_FIRST=bi_sub(M,"114"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FOURTEENTH)
    EXPECTED_HUNDRED_FOURTEENTH=WIDE_HUNDRED_FOURTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<114;QA_I++) {
        EXPECTED_HUNDRED_FOURTEENTH=bi_sub(EXPECTED_HUNDRED_FOURTEENTH,bi_mul_small(QA_POWER,114-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^114 (114 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FOURTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FOURTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^114+1 (115 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^114+1 (115 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"113")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<114;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^114+1 (115 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 115 til 116 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4397 desimalsiffer; avvisingsrang: 1; framoveromslag: 4361 siffer.
    WIDE_HUNDRED_FIFTEENTH=bi_mul(WIDE_HUNDRED_FOURTEENTH,M)
    STREAM_FIRST=bi_sub(M,"115"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FIFTEENTH)
    EXPECTED_HUNDRED_FIFTEENTH=WIDE_HUNDRED_FIFTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<115;QA_I++) {
        EXPECTED_HUNDRED_FIFTEENTH=bi_sub(EXPECTED_HUNDRED_FIFTEENTH,bi_mul_small(QA_POWER,115-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^115 (115 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FIFTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^115+1 (116 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^115+1 (116 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"114")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<115;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^115+1 (116 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 116 til 117 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4435 desimalsiffer; avvisingsrang: 1; framoveromslag: 4399 siffer.
    WIDE_HUNDRED_SIXTEENTH=bi_mul(WIDE_HUNDRED_FIFTEENTH,M)
    STREAM_FIRST=bi_sub(M,"116"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SIXTEENTH)
    EXPECTED_HUNDRED_SIXTEENTH=WIDE_HUNDRED_SIXTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<116;QA_I++) {
        EXPECTED_HUNDRED_SIXTEENTH=bi_sub(EXPECTED_HUNDRED_SIXTEENTH,bi_mul_small(QA_POWER,116-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^116 (116 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SIXTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^116+1 (117 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^116+1 (117 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"115")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<116;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^116+1 (117 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 117 til 118 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4474 desimalsiffer; avvisingsrang: 1; framoveromslag: 4437 siffer.
    WIDE_HUNDRED_SEVENTEENTH=bi_mul(WIDE_HUNDRED_SIXTEENTH,M)
    STREAM_FIRST=bi_sub(M,"117"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTEENTH)
    EXPECTED_HUNDRED_SEVENTEENTH=WIDE_HUNDRED_SEVENTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<117;QA_I++) {
        EXPECTED_HUNDRED_SEVENTEENTH=bi_sub(EXPECTED_HUNDRED_SEVENTEENTH,bi_mul_small(QA_POWER,117-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^117 (117 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^117+1 (118 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^117+1 (118 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"116")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<117;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^117+1 (118 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 118 til 119 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4512 desimalsiffer; avvisingsrang: 1; framoveromslag: 4476 siffer.
    WIDE_HUNDRED_EIGHTEENTH=bi_mul(WIDE_HUNDRED_SEVENTEENTH,M)
    STREAM_FIRST=bi_sub(M,"118"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_EIGHTEENTH)
    EXPECTED_HUNDRED_EIGHTEENTH=WIDE_HUNDRED_EIGHTEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<118;QA_I++) {
        EXPECTED_HUNDRED_EIGHTEENTH=bi_sub(EXPECTED_HUNDRED_EIGHTEENTH,bi_mul_small(QA_POWER,118-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^118 (118 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_EIGHTEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_EIGHTEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^118+1 (119 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^118+1 (119 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"117")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<118;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^118+1 (119 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 119 til 120 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4550 desimalsiffer; avvisingsrang: 1; framoveromslag: 4514 siffer.
    WIDE_HUNDRED_NINETEENTH=bi_mul(WIDE_HUNDRED_EIGHTEENTH,M)
    STREAM_FIRST=bi_sub(M,"119"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_NINETEENTH)
    EXPECTED_HUNDRED_NINETEENTH=WIDE_HUNDRED_NINETEENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<119;QA_I++) {
        EXPECTED_HUNDRED_NINETEENTH=bi_sub(EXPECTED_HUNDRED_NINETEENTH,bi_mul_small(QA_POWER,119-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^119 (119 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_NINETEENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_NINETEENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^119+1 (120 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^119+1 (120 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"118")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<119;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^119+1 (120 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 120 til 121 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4588 desimalsiffer; avvisingsrang: 1; framoveromslag: 4552 siffer.
    WIDE_HUNDRED_TWENTIETH=bi_mul(WIDE_HUNDRED_NINETEENTH,M)
    STREAM_FIRST=bi_sub(M,"120"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTIETH)
    EXPECTED_HUNDRED_TWENTIETH=WIDE_HUNDRED_TWENTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<120;QA_I++) {
        EXPECTED_HUNDRED_TWENTIETH=bi_sub(EXPECTED_HUNDRED_TWENTIETH,bi_mul_small(QA_POWER,120-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^120 (120 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTIETH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^120+1 (121 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^120+1 (121 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"119")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<120;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^120+1 (121 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 121 til 122 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4626 desimalsiffer; avvisingsrang: 1; framoveromslag: 4590 siffer.
    WIDE_HUNDRED_TWENTY_FIRST=bi_mul(WIDE_HUNDRED_TWENTIETH,M)
    STREAM_FIRST=bi_sub(M,"121"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_FIRST)
    EXPECTED_HUNDRED_TWENTY_FIRST=WIDE_HUNDRED_TWENTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<121;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_FIRST=bi_sub(EXPECTED_HUNDRED_TWENTY_FIRST,bi_mul_small(QA_POWER,121-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^121 (121 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^121+1 (122 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^121+1 (122 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"120")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<121;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^121+1 (122 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 122 til 123 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4665 desimalsiffer; avvisingsrang: 1; framoveromslag: 4629 siffer.
    WIDE_HUNDRED_TWENTY_SECOND=bi_mul(WIDE_HUNDRED_TWENTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"122"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_SECOND)
    EXPECTED_HUNDRED_TWENTY_SECOND=WIDE_HUNDRED_TWENTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<122;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_SECOND=bi_sub(EXPECTED_HUNDRED_TWENTY_SECOND,bi_mul_small(QA_POWER,122-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^122 (122 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^122+1 (123 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^122+1 (123 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"121")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<122;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^122+1 (123 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 123 til 124 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4703 desimalsiffer; avvisingsrang: 1; framoveromslag: 4667 siffer.
    WIDE_HUNDRED_TWENTY_THIRD=bi_mul(WIDE_HUNDRED_TWENTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"123"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_THIRD)
    EXPECTED_HUNDRED_TWENTY_THIRD=WIDE_HUNDRED_TWENTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<123;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_THIRD=bi_sub(EXPECTED_HUNDRED_TWENTY_THIRD,bi_mul_small(QA_POWER,123-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^123 (123 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^123+1 (124 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^123+1 (124 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"122")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<123;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^123+1 (124 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 124 til 125 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4741 desimalsiffer; avvisingsrang: 1; framoveromslag: 4705 siffer.
    WIDE_HUNDRED_TWENTY_FOURTH=bi_mul(WIDE_HUNDRED_TWENTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"124"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_FOURTH)
    EXPECTED_HUNDRED_TWENTY_FOURTH=WIDE_HUNDRED_TWENTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<124;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_FOURTH=bi_sub(EXPECTED_HUNDRED_TWENTY_FOURTH,bi_mul_small(QA_POWER,124-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^124 (124 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^124+1 (125 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^124+1 (125 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"123")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<124;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^124+1 (125 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 125 til 126 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4779 desimalsiffer; avvisingsrang: 1; framoveromslag: 4743 siffer.
    WIDE_HUNDRED_TWENTY_FIFTH=bi_mul(WIDE_HUNDRED_TWENTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"125"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_FIFTH)
    EXPECTED_HUNDRED_TWENTY_FIFTH=WIDE_HUNDRED_TWENTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<125;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_FIFTH=bi_sub(EXPECTED_HUNDRED_TWENTY_FIFTH,bi_mul_small(QA_POWER,125-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^125 (125 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^125+1 (126 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^125+1 (126 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"124")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<125;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^125+1 (126 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 126 til 127 siffer ved M=2^127−1.
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4818 desimalsiffer; avvisingsrang: 1; framoveromslag: 4781 siffer.
    WIDE_HUNDRED_TWENTY_SIXTH=bi_mul(WIDE_HUNDRED_TWENTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"126"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_SIXTH)
    EXPECTED_HUNDRED_TWENTY_SIXTH=WIDE_HUNDRED_TWENTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<126;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_SIXTH=bi_sub(EXPECTED_HUNDRED_TWENTY_SIXTH,bi_mul_small(QA_POWER,126-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^126 (126 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^126+1 (127 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^126+1 (127 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"125")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<126;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^126+1 (127 siffer)", CHOSEN_RANK, EXPECTED_WRAP)


    # Overgang frå 127 til 128 siffer ved M=2^127−1 (V128).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4856 desimalsiffer; avvisingsrang: 1; framoveromslag: 4820 siffer.
    WIDE_HUNDRED_TWENTY_SEVENTH=bi_mul(WIDE_HUNDRED_TWENTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"127"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_SEVENTH)
    EXPECTED_HUNDRED_TWENTY_SEVENTH=WIDE_HUNDRED_TWENTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<127;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_TWENTY_SEVENTH,bi_mul_small(QA_POWER,127-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^127 (127 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_SEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^127+1 (128 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^127+1 (128 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"126")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<127;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^127+1 (128 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 128 til 129 siffer ved M=2^127−1 (V129).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4894 desimalsiffer; avvisingsrang: 1; framoveromslag: 4858 siffer.
    WIDE_HUNDRED_TWENTY_EIGHTH=bi_mul(WIDE_HUNDRED_TWENTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"128"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_EIGHTH)
    EXPECTED_HUNDRED_TWENTY_EIGHTH=WIDE_HUNDRED_TWENTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<128;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_TWENTY_EIGHTH,bi_mul_small(QA_POWER,128-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^128 (128 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_EIGHTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^128+1 (129 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^128+1 (129 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"127")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<128;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^128+1 (129 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 129 til 130 siffer ved M=2^127−1 (V130).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4932 desimalsiffer; avvisingsrang: 1; framoveromslag: 4896 siffer.
    WIDE_HUNDRED_TWENTY_NINTH=bi_mul(WIDE_HUNDRED_TWENTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"129"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_TWENTY_NINTH)
    EXPECTED_HUNDRED_TWENTY_NINTH=WIDE_HUNDRED_TWENTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<129;QA_I++) {
        EXPECTED_HUNDRED_TWENTY_NINTH=bi_sub(EXPECTED_HUNDRED_TWENTY_NINTH,bi_mul_small(QA_POWER,129-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^129 (129 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_TWENTY_NINTH)

    WIDE_N=bi_add(WIDE_HUNDRED_TWENTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^129+1 (130 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^129+1 (130 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"128")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<129;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^129+1 (130 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 130 til 131 siffer ved M=2^127−1 (V131).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 4971 desimalsiffer; avvisingsrang: 1; framoveromslag: 4934 siffer.
    WIDE_HUNDRED_THIRTIETH=bi_mul(WIDE_HUNDRED_TWENTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"130"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTIETH)
    EXPECTED_HUNDRED_THIRTIETH=WIDE_HUNDRED_THIRTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<130;QA_I++) {
        EXPECTED_HUNDRED_THIRTIETH=bi_sub(EXPECTED_HUNDRED_THIRTIETH,bi_mul_small(QA_POWER,130-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^130 (130 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTIETH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^130+1 (131 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^130+1 (131 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"129")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<130;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^130+1 (131 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 131 til 132 siffer ved M=2^127−1 (V132).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5009 desimalsiffer; avvisingsrang: 1; framoveromslag: 4973 siffer.
    WIDE_HUNDRED_THIRTY_FIRST=bi_mul(WIDE_HUNDRED_THIRTIETH,M)
    STREAM_FIRST=bi_sub(M,"131"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_FIRST)
    EXPECTED_HUNDRED_THIRTY_FIRST=WIDE_HUNDRED_THIRTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<131;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_FIRST=bi_sub(EXPECTED_HUNDRED_THIRTY_FIRST,bi_mul_small(QA_POWER,131-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^131 (131 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^131+1 (132 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^131+1 (132 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"130")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<131;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^131+1 (132 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 132 til 133 siffer ved M=2^127−1 (V133).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5047 desimalsiffer; avvisingsrang: 1; framoveromslag: 5011 siffer.
    WIDE_HUNDRED_THIRTY_SECOND=bi_mul(WIDE_HUNDRED_THIRTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"132"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_SECOND)
    EXPECTED_HUNDRED_THIRTY_SECOND=WIDE_HUNDRED_THIRTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<132;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_SECOND=bi_sub(EXPECTED_HUNDRED_THIRTY_SECOND,bi_mul_small(QA_POWER,132-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^132 (132 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^132+1 (133 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^132+1 (133 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"131")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<132;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^132+1 (133 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 133 til 134 siffer ved M=2^127−1 (V134).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5085 desimalsiffer; avvisingsrang: 1; framoveromslag: 5049 siffer.
    WIDE_HUNDRED_THIRTY_THIRD=bi_mul(WIDE_HUNDRED_THIRTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"133"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_THIRD)
    EXPECTED_HUNDRED_THIRTY_THIRD=WIDE_HUNDRED_THIRTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<133;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_THIRD=bi_sub(EXPECTED_HUNDRED_THIRTY_THIRD,bi_mul_small(QA_POWER,133-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^133 (133 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^133+1 (134 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^133+1 (134 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"132")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<133;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^133+1 (134 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 134 til 135 siffer ved M=2^127−1 (V135).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5123 desimalsiffer; avvisingsrang: 1; framoveromslag: 5087 siffer.
    WIDE_HUNDRED_THIRTY_FOURTH=bi_mul(WIDE_HUNDRED_THIRTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"134"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_FOURTH)
    EXPECTED_HUNDRED_THIRTY_FOURTH=WIDE_HUNDRED_THIRTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<134;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_FOURTH=bi_sub(EXPECTED_HUNDRED_THIRTY_FOURTH,bi_mul_small(QA_POWER,134-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^134 (134 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^134+1 (135 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^134+1 (135 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"133")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<134;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^134+1 (135 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 135 til 136 siffer ved M=2^127−1 (V136).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5162 desimalsiffer; avvisingsrang: 1; framoveromslag: 5126 siffer.
    WIDE_HUNDRED_THIRTY_FIFTH=bi_mul(WIDE_HUNDRED_THIRTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"135"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_FIFTH)
    EXPECTED_HUNDRED_THIRTY_FIFTH=WIDE_HUNDRED_THIRTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<135;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_FIFTH=bi_sub(EXPECTED_HUNDRED_THIRTY_FIFTH,bi_mul_small(QA_POWER,135-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^135 (135 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^135+1 (136 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^135+1 (136 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"134")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<135;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^135+1 (136 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 136 til 137 siffer ved M=2^127−1 (V137).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5200 desimalsiffer; avvisingsrang: 1; framoveromslag: 5164 siffer.
    WIDE_HUNDRED_THIRTY_SIXTH=bi_mul(WIDE_HUNDRED_THIRTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"136"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_SIXTH)
    EXPECTED_HUNDRED_THIRTY_SIXTH=WIDE_HUNDRED_THIRTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<136;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_SIXTH=bi_sub(EXPECTED_HUNDRED_THIRTY_SIXTH,bi_mul_small(QA_POWER,136-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^136 (136 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^136+1 (137 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^136+1 (137 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"135")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<136;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^136+1 (137 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 137 til 138 siffer ved M=2^127−1 (V138).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5238 desimalsiffer; avvisingsrang: 1; framoveromslag: 5202 siffer.
    WIDE_HUNDRED_THIRTY_SEVENTH=bi_mul(WIDE_HUNDRED_THIRTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"137"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_SEVENTH)
    EXPECTED_HUNDRED_THIRTY_SEVENTH=WIDE_HUNDRED_THIRTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<137;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_THIRTY_SEVENTH,bi_mul_small(QA_POWER,137-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^137 (137 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_SEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^137+1 (138 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^137+1 (138 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"136")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<137;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^137+1 (138 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 138 til 139 siffer ved M=2^127−1 (V139).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5276 desimalsiffer; avvisingsrang: 1; framoveromslag: 5240 siffer.
    WIDE_HUNDRED_THIRTY_EIGHTH=bi_mul(WIDE_HUNDRED_THIRTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"138"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_EIGHTH)
    EXPECTED_HUNDRED_THIRTY_EIGHTH=WIDE_HUNDRED_THIRTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<138;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_THIRTY_EIGHTH,bi_mul_small(QA_POWER,138-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^138 (138 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_EIGHTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^138+1 (139 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^138+1 (139 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"137")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<138;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^138+1 (139 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 139 til 140 siffer ved M=2^127−1 (V140).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5315 desimalsiffer; avvisingsrang: 1; framoveromslag: 5278 siffer.
    WIDE_HUNDRED_THIRTY_NINTH=bi_mul(WIDE_HUNDRED_THIRTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"139"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_THIRTY_NINTH)
    EXPECTED_HUNDRED_THIRTY_NINTH=WIDE_HUNDRED_THIRTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<139;QA_I++) {
        EXPECTED_HUNDRED_THIRTY_NINTH=bi_sub(EXPECTED_HUNDRED_THIRTY_NINTH,bi_mul_small(QA_POWER,139-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^139 (139 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_THIRTY_NINTH)

    WIDE_N=bi_add(WIDE_HUNDRED_THIRTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^139+1 (140 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^139+1 (140 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"138")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<139;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^139+1 (140 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 140 til 141 siffer ved M=2^127−1 (V141).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5353 desimalsiffer; avvisingsrang: 1; framoveromslag: 5317 siffer.
    WIDE_HUNDRED_FORTIETH=bi_mul(WIDE_HUNDRED_THIRTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"140"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTIETH)
    EXPECTED_HUNDRED_FORTIETH=WIDE_HUNDRED_FORTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<140;QA_I++) {
        EXPECTED_HUNDRED_FORTIETH=bi_sub(EXPECTED_HUNDRED_FORTIETH,bi_mul_small(QA_POWER,140-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^140 (140 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FORTIETH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^140+1 (141 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^140+1 (141 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"139")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<140;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^140+1 (141 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 141 til 142 siffer ved M=2^127−1 (V142).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5391 desimalsiffer; avvisingsrang: 1; framoveromslag: 5355 siffer.
    WIDE_HUNDRED_FORTY_FIRST=bi_mul(WIDE_HUNDRED_FORTIETH,M)
    STREAM_FIRST=bi_sub(M,"141"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_FIRST)
    EXPECTED_HUNDRED_FORTY_FIRST=WIDE_HUNDRED_FORTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<141;QA_I++) {
        EXPECTED_HUNDRED_FORTY_FIRST=bi_sub(EXPECTED_HUNDRED_FORTY_FIRST,bi_mul_small(QA_POWER,141-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^141 (141 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^141+1 (142 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^141+1 (142 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"140")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<141;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^141+1 (142 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 142 til 143 siffer ved M=2^127−1 (V143).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5429 desimalsiffer; avvisingsrang: 1; framoveromslag: 5393 siffer.
    WIDE_HUNDRED_FORTY_SECOND=bi_mul(WIDE_HUNDRED_FORTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"142"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_SECOND)
    EXPECTED_HUNDRED_FORTY_SECOND=WIDE_HUNDRED_FORTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<142;QA_I++) {
        EXPECTED_HUNDRED_FORTY_SECOND=bi_sub(EXPECTED_HUNDRED_FORTY_SECOND,bi_mul_small(QA_POWER,142-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^142 (142 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^142+1 (143 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^142+1 (143 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"141")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<142;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^142+1 (143 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 143 til 144 siffer ved M=2^127−1 (V144).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5468 desimalsiffer; avvisingsrang: 1; framoveromslag: 5431 siffer.
    WIDE_HUNDRED_FORTY_THIRD=bi_mul(WIDE_HUNDRED_FORTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"143"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_THIRD)
    EXPECTED_HUNDRED_FORTY_THIRD=WIDE_HUNDRED_FORTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<143;QA_I++) {
        EXPECTED_HUNDRED_FORTY_THIRD=bi_sub(EXPECTED_HUNDRED_FORTY_THIRD,bi_mul_small(QA_POWER,143-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^143 (143 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^143+1 (144 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^143+1 (144 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"142")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<143;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^143+1 (144 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 144 til 145 siffer ved M=2^127−1 (V145).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5506 desimalsiffer; avvisingsrang: 1; framoveromslag: 5470 siffer.
    WIDE_HUNDRED_FORTY_FOURTH=bi_mul(WIDE_HUNDRED_FORTY_THIRD,M)
    STREAM_FIRST=bi_sub(M,"144"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_FOURTH)
    EXPECTED_HUNDRED_FORTY_FOURTH=WIDE_HUNDRED_FORTY_FOURTH
    QA_POWER="1"
    for (QA_I=0;QA_I<144;QA_I++) {
        EXPECTED_HUNDRED_FORTY_FOURTH=bi_sub(EXPECTED_HUNDRED_FORTY_FOURTH,bi_mul_small(QA_POWER,144-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^144 (144 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_FOURTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_FOURTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^144+1 (145 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^144+1 (145 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"143")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<144;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^144+1 (145 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 145 til 146 siffer ved M=2^127−1 (V146).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5544 desimalsiffer; avvisingsrang: 1; framoveromslag: 5508 siffer.
    WIDE_HUNDRED_FORTY_FIFTH=bi_mul(WIDE_HUNDRED_FORTY_FOURTH,M)
    STREAM_FIRST=bi_sub(M,"145"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_FIFTH)
    EXPECTED_HUNDRED_FORTY_FIFTH=WIDE_HUNDRED_FORTY_FIFTH
    QA_POWER="1"
    for (QA_I=0;QA_I<145;QA_I++) {
        EXPECTED_HUNDRED_FORTY_FIFTH=bi_sub(EXPECTED_HUNDRED_FORTY_FIFTH,bi_mul_small(QA_POWER,145-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^145 (145 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_FIFTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_FIFTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^145+1 (146 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^145+1 (146 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"144")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<145;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^145+1 (146 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    # Overgang frå 146 til 147 siffer ved M=2^127−1 (V147).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5582 desimalsiffer; avvisingsrang: 1; framoveromslag: 5546 siffer.
    WIDE_HUNDRED_FORTY_SIXTH=bi_mul(WIDE_HUNDRED_FORTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"146"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_SIXTH)
    EXPECTED_HUNDRED_FORTY_SIXTH=WIDE_HUNDRED_FORTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<146;QA_I++) {
        EXPECTED_HUNDRED_FORTY_SIXTH=bi_sub(EXPECTED_HUNDRED_FORTY_SIXTH,bi_mul_small(QA_POWER,146-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^146 (146 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^146+1 (147 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^146+1 (147 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"145")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<146;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^146+1 (147 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 147 til 148 siffer ved M=2^127−1 (V148).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5620 desimalsiffer; avvisingsrang: 1; framoveromslag: 5584 siffer.
    WIDE_HUNDRED_FORTY_SEVENTH=bi_mul(WIDE_HUNDRED_FORTY_SIXTH,M)
    STREAM_FIRST=bi_sub(M,"147"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_SEVENTH)
    EXPECTED_HUNDRED_FORTY_SEVENTH=WIDE_HUNDRED_FORTY_SEVENTH
    QA_POWER="1"
    for (QA_I=0;QA_I<147;QA_I++) {
        EXPECTED_HUNDRED_FORTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_FORTY_SEVENTH,bi_mul_small(QA_POWER,147-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^147 (147 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_SEVENTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_SEVENTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^147+1 (148 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^147+1 (148 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"146")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<147;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^147+1 (148 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 148 til 149 siffer ved M=2^127−1 (V149).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5659 desimalsiffer; avvisingsrang: 1; framoveromslag: 5623 siffer.
    WIDE_HUNDRED_FORTY_EIGHTH=bi_mul(WIDE_HUNDRED_FORTY_SEVENTH,M)
    STREAM_FIRST=bi_sub(M,"148"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_EIGHTH)
    EXPECTED_HUNDRED_FORTY_EIGHTH=WIDE_HUNDRED_FORTY_EIGHTH
    QA_POWER="1"
    for (QA_I=0;QA_I<148;QA_I++) {
        EXPECTED_HUNDRED_FORTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_FORTY_EIGHTH,bi_mul_small(QA_POWER,148-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^148 (148 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_EIGHTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_EIGHTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^148+1 (149 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^148+1 (149 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"147")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<148;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^148+1 (149 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Overgang frå 149 til 150 siffer ved M=2^127−1 (V150).
    # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
    # Grense og bakoveraksept: 5697 desimalsiffer; avvisingsrang: 1; framoveromslag: 5661 siffer.
    WIDE_HUNDRED_FORTY_NINTH=bi_mul(WIDE_HUNDRED_FORTY_EIGHTH,M)
    STREAM_FIRST=bi_sub(M,"149"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_FORTY_NINTH)
    EXPECTED_HUNDRED_FORTY_NINTH=WIDE_HUNDRED_FORTY_NINTH
    QA_POWER="1"
    for (QA_I=0;QA_I<149;QA_I++) {
        EXPECTED_HUNDRED_FORTY_NINTH=bi_sub(EXPECTED_HUNDRED_FORTY_NINTH,bi_mul_small(QA_POWER,149-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^149 (149 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FORTY_NINTH)

    WIDE_N=bi_add(WIDE_HUNDRED_FORTY_NINTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^149+1 (150 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^149+1 (150 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"148")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<149;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^149+1 (150 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v151() == 1) {
        # Overgang frå 150 til 151 siffer ved M=2^127−1 (V151).
        # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5735 desimalsiffer; avvisingsrang: 1; framoveromslag: 5699 siffer.
        WIDE_HUNDRED_FIFTIETH=bi_mul(WIDE_HUNDRED_FORTY_NINTH,M)
        STREAM_FIRST=bi_sub(M,"150"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTIETH)
        EXPECTED_HUNDRED_FIFTIETH=WIDE_HUNDRED_FIFTIETH
        QA_POWER="1"
        for (QA_I=0;QA_I<150;QA_I++) {
            EXPECTED_HUNDRED_FIFTIETH=bi_sub(EXPECTED_HUNDRED_FIFTIETH,bi_mul_small(QA_POWER,150-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^150 (150 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTIETH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTIETH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^150+1 (151 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^150+1 (151 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"149")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<150;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^150+1 (151 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v151() == 2) {
        sprakny_v151()
    }
    WIDE_HUNDRED_FIFTIETH=sprakgrunnlag_v152(WIDE_HUNDRED_FORTY_NINTH,M)
    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v152() == 1) {
        # Overgang frå 151 til 152 siffer ved M=2^127−1 (V152).
        # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5773 desimalsiffer; avvisingsrang: 1; framoveromslag: 5737 siffer.
        WIDE_HUNDRED_FIFTY_FIRST=bi_mul(WIDE_HUNDRED_FIFTIETH,M)
        STREAM_FIRST=bi_sub(M,"151"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_FIRST)
        EXPECTED_HUNDRED_FIFTY_FIRST=WIDE_HUNDRED_FIFTY_FIRST
        QA_POWER="1"
        for (QA_I=0;QA_I<151;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_FIRST=bi_sub(EXPECTED_HUNDRED_FIFTY_FIRST,bi_mul_small(QA_POWER,151-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^151 (151 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_FIRST)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_FIRST,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^151+1 (152 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^151+1 (152 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"150")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<151;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^151+1 (152 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v152() == 2) {
        sprakny_v152()
    }
    WIDE_HUNDRED_FIFTY_FIRST=sprakgrunnlag_v153(WIDE_HUNDRED_FIFTIETH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v153() == 1) {
        # Overgang frå 152 til 153 siffer ved M=2^127−1 (V153).
        # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5812 desimalsiffer; avvisingsrang: 1; framoveromslag: 5776 siffer.
        WIDE_HUNDRED_FIFTY_SECOND=bi_mul(WIDE_HUNDRED_FIFTY_FIRST,M)
        STREAM_FIRST=bi_sub(M,"152"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_SECOND)
        EXPECTED_HUNDRED_FIFTY_SECOND=WIDE_HUNDRED_FIFTY_SECOND
        QA_POWER="1"
        for (QA_I=0;QA_I<152;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_SECOND=bi_sub(EXPECTED_HUNDRED_FIFTY_SECOND,bi_mul_small(QA_POWER,152-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^152 (152 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_SECOND)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_SECOND,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^152+1 (153 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^152+1 (153 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"151")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<152;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^152+1 (153 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v153() == 2) {
        sprakny_v153()
    }
    WIDE_HUNDRED_FIFTY_SECOND=sprakgrunnlag_v154(WIDE_HUNDRED_FIFTY_FIRST,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v154() == 1) {
        # Overgang frå 153 til 154 siffer ved M=2^127−1 (V154).
        # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5850 desimalsiffer; avvisingsrang: 1; framoveromslag: 5814 siffer.
        WIDE_HUNDRED_FIFTY_THIRD=bi_mul(WIDE_HUNDRED_FIFTY_SECOND,M)
        STREAM_FIRST=bi_sub(M,"153"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_THIRD)
        EXPECTED_HUNDRED_FIFTY_THIRD=WIDE_HUNDRED_FIFTY_THIRD
        QA_POWER="1"
        for (QA_I=0;QA_I<153;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_THIRD=bi_sub(EXPECTED_HUNDRED_FIFTY_THIRD,bi_mul_small(QA_POWER,153-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^153 (153 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_THIRD)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_THIRD,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^153+1 (154 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^153+1 (154 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"152")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<153;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^153+1 (154 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v154() == 2) {
        sprakny_v154()
    }
    WIDE_HUNDRED_FIFTY_THIRD=sprakgrunnlag_v155(WIDE_HUNDRED_FIFTY_SECOND,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v155() == 1) {
        # Overgang frå 154 til 155 siffer ved M=2^127−1 (V155).
        # Uavhengig kontroll med BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5888 desimalsiffer; avvisingsrang: 1; framoveromslag: 5852 siffer.
        WIDE_HUNDRED_FIFTY_FOURTH=bi_mul(WIDE_HUNDRED_FIFTY_THIRD,M)
        STREAM_FIRST=bi_sub(M,"154"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_FOURTH)
        EXPECTED_HUNDRED_FIFTY_FOURTH=WIDE_HUNDRED_FIFTY_FOURTH
        QA_POWER="1"
        for (QA_I=0;QA_I<154;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_FOURTH=bi_sub(EXPECTED_HUNDRED_FIFTY_FOURTH,bi_mul_small(QA_POWER,154-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^154 (154 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_FOURTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_FOURTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^154+1 (155 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^154+1 (155 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"153")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<154;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^154+1 (155 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v155() == 2) {
        sprakny_v155()
    }
    WIDE_HUNDRED_FIFTY_FOURTH=sprakgrunnlag_v156(WIDE_HUNDRED_FIFTY_THIRD,M)


    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v156() == 1) {
        # Overgang frå 155 til 156 siffer ved M=2^127−1 (V156).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5926 desimalsiffer; avvisingsrang: 1; framoveromslag: 5890 siffer.
        WIDE_HUNDRED_FIFTY_FIFTH=bi_mul(WIDE_HUNDRED_FIFTY_FOURTH,M)
        STREAM_FIRST=bi_sub(M,"155"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_FIFTH)
        EXPECTED_HUNDRED_FIFTY_FIFTH=WIDE_HUNDRED_FIFTY_FIFTH
        QA_POWER="1"
        for (QA_I=0;QA_I<155;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_FIFTH=bi_sub(EXPECTED_HUNDRED_FIFTY_FIFTH,bi_mul_small(QA_POWER,155-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^155 (155 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_FIFTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_FIFTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^155+1 (156 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^155+1 (156 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"154")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<155;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^155+1 (156 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v156() == 2) {
        sprakny_v156()
    }
    WIDE_HUNDRED_FIFTY_FIFTH=sprakgrunnlag_v157(WIDE_HUNDRED_FIFTY_FOURTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v157() == 1) {
        # Overgang frå 156 til 157 siffer ved M=2^127−1 (V157).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 5965 desimalsiffer; avvisingsrang: 1; framoveromslag: 5928 siffer.
        WIDE_HUNDRED_FIFTY_SIXTH=bi_mul(WIDE_HUNDRED_FIFTY_FIFTH,M)
        STREAM_FIRST=bi_sub(M,"156"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_SIXTH)
        EXPECTED_HUNDRED_FIFTY_SIXTH=WIDE_HUNDRED_FIFTY_SIXTH
        QA_POWER="1"
        for (QA_I=0;QA_I<156;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_SIXTH=bi_sub(EXPECTED_HUNDRED_FIFTY_SIXTH,bi_mul_small(QA_POWER,156-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^156 (156 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_SIXTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_SIXTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^156+1 (157 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^156+1 (157 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"155")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<156;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^156+1 (157 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v157() == 2) {
        sprakny_v157()
    }
    WIDE_HUNDRED_FIFTY_SIXTH=sprakgrunnlag_v158(WIDE_HUNDRED_FIFTY_FIFTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v158() == 1) {
        # Overgang frå 157 til 158 siffer ved M=2^127−1 (V158).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6003 desimalsiffer; avvisingsrang: 1; framoveromslag: 5967 siffer.
        WIDE_HUNDRED_FIFTY_SEVENTH=bi_mul(WIDE_HUNDRED_FIFTY_SIXTH,M)
        STREAM_FIRST=bi_sub(M,"157"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_SEVENTH)
        EXPECTED_HUNDRED_FIFTY_SEVENTH=WIDE_HUNDRED_FIFTY_SEVENTH
        QA_POWER="1"
        for (QA_I=0;QA_I<157;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_FIFTY_SEVENTH,bi_mul_small(QA_POWER,157-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^157 (157 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_SEVENTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_SEVENTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^157+1 (158 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^157+1 (158 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"156")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<157;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^157+1 (158 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v158() == 2) {
        sprakny_v158()
    }
    WIDE_HUNDRED_FIFTY_SEVENTH=sprakgrunnlag_v159(WIDE_HUNDRED_FIFTY_SIXTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v159() == 1) {
        # Overgang frå 158 til 159 siffer ved M=2^127−1 (V159).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6041 desimalsiffer; avvisingsrang: 1; framoveromslag: 6005 siffer.
        WIDE_HUNDRED_FIFTY_EIGHTH=bi_mul(WIDE_HUNDRED_FIFTY_SEVENTH,M)
        STREAM_FIRST=bi_sub(M,"158"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_EIGHTH)
        EXPECTED_HUNDRED_FIFTY_EIGHTH=WIDE_HUNDRED_FIFTY_EIGHTH
        QA_POWER="1"
        for (QA_I=0;QA_I<158;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_FIFTY_EIGHTH,bi_mul_small(QA_POWER,158-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^158 (158 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_EIGHTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_EIGHTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^158+1 (159 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^158+1 (159 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"157")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<158;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^158+1 (159 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v159() == 2) {
        sprakny_v159()
    }
    WIDE_HUNDRED_FIFTY_EIGHTH=sprakgrunnlag_v160(WIDE_HUNDRED_FIFTY_SEVENTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v160() == 1) {
        # Overgang frå 159 til 160 siffer ved M=2^127−1 (V160).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6079 desimalsiffer; avvisingsrang: 1; framoveromslag: 6043 siffer.
        WIDE_HUNDRED_FIFTY_NINTH=bi_mul(WIDE_HUNDRED_FIFTY_EIGHTH,M)
        STREAM_FIRST=bi_sub(M,"159"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_FIFTY_NINTH)
        EXPECTED_HUNDRED_FIFTY_NINTH=WIDE_HUNDRED_FIFTY_NINTH
        QA_POWER="1"
        for (QA_I=0;QA_I<159;QA_I++) {
            EXPECTED_HUNDRED_FIFTY_NINTH=bi_sub(EXPECTED_HUNDRED_FIFTY_NINTH,bi_mul_small(QA_POWER,159-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^159 (159 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_FIFTY_NINTH)

        WIDE_N=bi_add(WIDE_HUNDRED_FIFTY_NINTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^159+1 (160 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^159+1 (160 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"158")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<159;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^159+1 (160 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v160() == 2) {
        sprakny_v160()
    }
    WIDE_HUNDRED_FIFTY_NINTH=sprakgrunnlag_v161(WIDE_HUNDRED_FIFTY_EIGHTH,M)

    # Det tidlegare V161-tillegget og plasseringa er bevarte.
    if (spraktillegg_v161() == 1) {
        # Den tidlegare plasseringa inne i BEGIN er bevart.
        if (sprakplass_v161() == 1) {
            # Overgang frå 160 til 161 siffer ved M=2^127−1 (V161).
            # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
            # Grense og bakoveraksept: 6117 desimalsiffer; avvisingsrang: 1; framoveromslag: 6081 siffer.
            WIDE_HUNDRED_SIXTIETH=bi_mul(WIDE_HUNDRED_FIFTY_NINTH,M)
            STREAM_FIRST=bi_sub(M,"160"); STREAM_STEP=1
            choose_rank_wide(WIDE_HUNDRED_SIXTIETH)
            EXPECTED_HUNDRED_SIXTIETH=WIDE_HUNDRED_SIXTIETH
            QA_POWER="1"
            for (QA_I=0;QA_I<160;QA_I++) {
                EXPECTED_HUNDRED_SIXTIETH=bi_sub(EXPECTED_HUNDRED_SIXTIETH,bi_mul_small(QA_POWER,160-QA_I))
                QA_POWER=bi_mul(QA_POWER,M)
            }
            expect_exact("brei grense ved opphavleg M^160 (160 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTIETH)

            WIDE_N=bi_add(WIDE_HUNDRED_SIXTIETH,"1")
            choose_rank_wide(WIDE_N)
            expect_exact("brei avvising framover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, "1")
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
            expect_exact("brei godkjenning bakover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, EXPECTED_BACK)
            STREAM_STEP=1
            choose_rank_wide(WIDE_N)
            EXPECTED_WRAP=bi_sub(M,"159")
            QA_POWER=bi_square(M)
            for (QA_I=2;QA_I<160;QA_I++) {
                EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
                QA_POWER=bi_mul(QA_POWER,M)
            }
            expect_exact("brei omslag framover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
        } else if (sprakplass_v161() == 2) {
            sprakflytt_v161()
        }
    } else if (spraktillegg_v161() == 2) {
        spraktilleggny_v161()
    }
    WIDE_HUNDRED_SIXTIETH=sprakgrunnlag_v162(WIDE_HUNDRED_FIFTY_NINTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v162() == 1) {
        # Overgang frå 161 til 162 siffer ved M=2^127−1 (V162).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6156 desimalsiffer; avvisingsrang: 1; framoveromslag: 6120 siffer.
        WIDE_HUNDRED_SIXTY_FIRST=bi_mul(WIDE_HUNDRED_SIXTIETH,M)
        STREAM_FIRST=bi_sub(M,"161"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_FIRST)
        EXPECTED_HUNDRED_SIXTY_FIRST=WIDE_HUNDRED_SIXTY_FIRST
        QA_POWER="1"
        for (QA_I=0;QA_I<161;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_FIRST=bi_sub(EXPECTED_HUNDRED_SIXTY_FIRST,bi_mul_small(QA_POWER,161-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^161 (161 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_FIRST)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_FIRST,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^161+1 (162 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^161+1 (162 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"160")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<161;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^161+1 (162 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v162() == 2) {
        sprakny_v162()
    }
    WIDE_HUNDRED_SIXTY_FIRST=sprakgrunnlag_v163(WIDE_HUNDRED_SIXTIETH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v163() == 1) {
        # Overgang frå 162 til 163 siffer ved M=2^127−1 (V163).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6194 desimalsiffer; avvisingsrang: 1; framoveromslag: 6158 siffer.
        WIDE_HUNDRED_SIXTY_SECOND=bi_mul(WIDE_HUNDRED_SIXTY_FIRST,M)
        STREAM_FIRST=bi_sub(M,"162"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_SECOND)
        EXPECTED_HUNDRED_SIXTY_SECOND=WIDE_HUNDRED_SIXTY_SECOND
        QA_POWER="1"
        for (QA_I=0;QA_I<162;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_SECOND=bi_sub(EXPECTED_HUNDRED_SIXTY_SECOND,bi_mul_small(QA_POWER,162-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^162 (162 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_SECOND)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_SECOND,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^162+1 (163 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^162+1 (163 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"161")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<162;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^162+1 (163 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v163() == 2) {
        sprakny_v163()
    }
    WIDE_HUNDRED_SIXTY_SECOND=sprakgrunnlag_v164(WIDE_HUNDRED_SIXTY_FIRST,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v164() == 1) {
        # Overgang frå 163 til 164 siffer ved M=2^127−1 (V164).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6232 desimalsiffer; avvisingsrang: 1; framoveromslag: 6196 siffer.
        WIDE_HUNDRED_SIXTY_THIRD=bi_mul(WIDE_HUNDRED_SIXTY_SECOND,M)
        STREAM_FIRST=bi_sub(M,"163"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_THIRD)
        EXPECTED_HUNDRED_SIXTY_THIRD=WIDE_HUNDRED_SIXTY_THIRD
        QA_POWER="1"
        for (QA_I=0;QA_I<163;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_THIRD=bi_sub(EXPECTED_HUNDRED_SIXTY_THIRD,bi_mul_small(QA_POWER,163-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^163 (163 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_THIRD)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_THIRD,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^163+1 (164 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^163+1 (164 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"162")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<163;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^163+1 (164 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v164() == 2) {
        sprakny_v164()
    }
    WIDE_HUNDRED_SIXTY_THIRD=sprakgrunnlag_v165(WIDE_HUNDRED_SIXTY_SECOND,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v165() == 1) {
        # Overgang frå 164 til 165 siffer ved M=2^127−1 (V165).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6270 desimalsiffer; avvisingsrang: 1; framoveromslag: 6234 siffer.
        WIDE_HUNDRED_SIXTY_FOURTH=bi_mul(WIDE_HUNDRED_SIXTY_THIRD,M)
        STREAM_FIRST=bi_sub(M,"164"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_FOURTH)
        EXPECTED_HUNDRED_SIXTY_FOURTH=WIDE_HUNDRED_SIXTY_FOURTH
        QA_POWER="1"
        for (QA_I=0;QA_I<164;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_FOURTH=bi_sub(EXPECTED_HUNDRED_SIXTY_FOURTH,bi_mul_small(QA_POWER,164-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^164 (164 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_FOURTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_FOURTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^164+1 (165 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^164+1 (165 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"163")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<164;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^164+1 (165 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v165() == 2) {
        sprakny_v165()
    }
    WIDE_HUNDRED_SIXTY_FOURTH=sprakgrunnlag_v166(WIDE_HUNDRED_SIXTY_THIRD,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v166() == 1) {
        # Overgang frå 165 til 166 siffer ved M=2^127−1 (V166).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6309 desimalsiffer; avvisingsrang: 1; framoveromslag: 6273 siffer.
        WIDE_HUNDRED_SIXTY_FIFTH=bi_mul(WIDE_HUNDRED_SIXTY_FOURTH,M)
        STREAM_FIRST=bi_sub(M,"165"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_FIFTH)
        EXPECTED_HUNDRED_SIXTY_FIFTH=WIDE_HUNDRED_SIXTY_FIFTH
        QA_POWER="1"
        for (QA_I=0;QA_I<165;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_FIFTH=bi_sub(EXPECTED_HUNDRED_SIXTY_FIFTH,bi_mul_small(QA_POWER,165-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^165 (165 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_FIFTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_FIFTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^165+1 (166 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^165+1 (166 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"164")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<165;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^165+1 (166 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v166() == 2) {
        sprakny_v166()
    }
    WIDE_HUNDRED_SIXTY_FIFTH=sprakgrunnlag_v167(WIDE_HUNDRED_SIXTY_FOURTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v167() == 1) {
        # Overgang frå 166 til 167 siffer ved M=2^127−1 (V167).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6347 desimalsiffer; avvisingsrang: 1; framoveromslag: 6311 siffer.
        WIDE_HUNDRED_SIXTY_SIXTH=bi_mul(WIDE_HUNDRED_SIXTY_FIFTH,M)
        STREAM_FIRST=bi_sub(M,"166"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_SIXTH)
        EXPECTED_HUNDRED_SIXTY_SIXTH=WIDE_HUNDRED_SIXTY_SIXTH
        QA_POWER="1"
        for (QA_I=0;QA_I<166;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_SIXTH=bi_sub(EXPECTED_HUNDRED_SIXTY_SIXTH,bi_mul_small(QA_POWER,166-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^166 (166 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_SIXTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_SIXTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^166+1 (167 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^166+1 (167 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"165")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<166;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^166+1 (167 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v167() == 2) {
        sprakny_v167()
    }
    WIDE_HUNDRED_SIXTY_SIXTH=sprakgrunnlag_v168(WIDE_HUNDRED_SIXTY_FIFTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v168() == 1) {
        # Overgang frå 167 til 168 siffer ved M=2^127−1 (V168).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6385 desimalsiffer; avvisingsrang: 1; framoveromslag: 6349 siffer.
        WIDE_HUNDRED_SIXTY_SEVENTH=bi_mul(WIDE_HUNDRED_SIXTY_SIXTH,M)
        STREAM_FIRST=bi_sub(M,"167"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_SEVENTH)
        EXPECTED_HUNDRED_SIXTY_SEVENTH=WIDE_HUNDRED_SIXTY_SEVENTH
        QA_POWER="1"
        for (QA_I=0;QA_I<167;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_SEVENTH=bi_sub(EXPECTED_HUNDRED_SIXTY_SEVENTH,bi_mul_small(QA_POWER,167-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^167 (167 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_SEVENTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_SEVENTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^167+1 (168 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^167+1 (168 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"166")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<167;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^167+1 (168 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v168() == 2) {
        sprakny_v168()
    }
    WIDE_HUNDRED_SIXTY_SEVENTH=sprakgrunnlag_v169(WIDE_HUNDRED_SIXTY_SIXTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v169() == 1) {
        # Overgang frå 168 til 169 siffer ved M=2^127−1 (V169).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6423 desimalsiffer; avvisingsrang: 1; framoveromslag: 6387 siffer.
        WIDE_HUNDRED_SIXTY_EIGHTH=bi_mul(WIDE_HUNDRED_SIXTY_SEVENTH,M)
        STREAM_FIRST=bi_sub(M,"168"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_EIGHTH)
        EXPECTED_HUNDRED_SIXTY_EIGHTH=WIDE_HUNDRED_SIXTY_EIGHTH
        QA_POWER="1"
        for (QA_I=0;QA_I<168;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_EIGHTH=bi_sub(EXPECTED_HUNDRED_SIXTY_EIGHTH,bi_mul_small(QA_POWER,168-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^168 (168 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_EIGHTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_EIGHTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^168+1 (169 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^168+1 (169 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"167")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<168;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^168+1 (169 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v169() == 2) {
        sprakny_v169()
    }
    WIDE_HUNDRED_SIXTY_EIGHTH=sprakgrunnlag_v170(WIDE_HUNDRED_SIXTY_SEVENTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v170() == 1) {
        # Overgang frå 169 til 170 siffer ved M=2^127−1 (V170).
        # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
        # Grense og bakoveraksept: 6462 desimalsiffer; avvisingsrang: 1; framoveromslag: 6425 siffer.
        WIDE_HUNDRED_SIXTY_NINTH=bi_mul(WIDE_HUNDRED_SIXTY_EIGHTH,M)
        STREAM_FIRST=bi_sub(M,"169"); STREAM_STEP=1
        choose_rank_wide(WIDE_HUNDRED_SIXTY_NINTH)
        EXPECTED_HUNDRED_SIXTY_NINTH=WIDE_HUNDRED_SIXTY_NINTH
        QA_POWER="1"
        for (QA_I=0;QA_I<169;QA_I++) {
            EXPECTED_HUNDRED_SIXTY_NINTH=bi_sub(EXPECTED_HUNDRED_SIXTY_NINTH,bi_mul_small(QA_POWER,169-QA_I))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei grense ved opphavleg M^169 (169 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTY_NINTH)

        WIDE_N=bi_add(WIDE_HUNDRED_SIXTY_NINTH,"1")
        choose_rank_wide(WIDE_N)
        expect_exact("brei avvising framover ved opphavleg M^169+1 (170 siffer)", CHOSEN_RANK, "1")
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
        expect_exact("brei godkjenning bakover ved opphavleg M^169+1 (170 siffer)", CHOSEN_RANK, EXPECTED_BACK)
        STREAM_STEP=1
        choose_rank_wide(WIDE_N)
        EXPECTED_WRAP=bi_sub(M,"168")
        QA_POWER=bi_square(M)
        for (QA_I=2;QA_I<169;QA_I++) {
            EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
            QA_POWER=bi_mul(QA_POWER,M)
        }
        expect_exact("brei omslag framover ved opphavleg M^169+1 (170 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
    } else if (sprakveg_v170() == 2) {
        sprakny_v170()
    }
    WIDE_HUNDRED_SIXTY_NINTH=sprakgrunnlag_v171(WIDE_HUNDRED_SIXTY_EIGHTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v171() == 1) {
    # Overgang frå 170 til 171 siffer ved M=2^127−1 (V171).
    # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar og lukka rangformel (4/4).
    # Grense og bakoveraksept: 6500 desimalsiffer; avvisingsrang: 1; framoveromslag: 6464 siffer.
    WIDE_HUNDRED_SEVENTIETH=bi_mul(WIDE_HUNDRED_SIXTY_NINTH,M)
    STREAM_FIRST=bi_sub(M,"170"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTIETH)
    EXPECTED_HUNDRED_SEVENTIETH=WIDE_HUNDRED_SEVENTIETH
    QA_POWER="1"
    for (QA_I=0;QA_I<170;QA_I++) {
        EXPECTED_HUNDRED_SEVENTIETH=bi_sub(EXPECTED_HUNDRED_SEVENTIETH,bi_mul_small(QA_POWER,170-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^170 (170 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTIETH)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTIETH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^170+1 (171 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^170+1 (171 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"169")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<170;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^170+1 (171 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    } else if (sprakveg_v171() == 2) {
        sprakny_v171()
    }
    WIDE_HUNDRED_SEVENTIETH=sprakgrunnlag_v172(WIDE_HUNDRED_SIXTY_NINTH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v172() == 1) {
    # Overgang frå 171 til 172 siffer ved M=2^127−1 (V172).
    # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar og lukka rangformel (4/4).
    # Grense og bakoveraksept: 6538 desimalsiffer; avvisingsrang: 1; framoveromslag: 6502 siffer.
    WIDE_HUNDRED_SEVENTY_FIRST=bi_mul(WIDE_HUNDRED_SEVENTIETH,M)
    STREAM_FIRST=bi_sub(M,"171"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTY_FIRST)
    EXPECTED_HUNDRED_SEVENTY_FIRST=WIDE_HUNDRED_SEVENTY_FIRST
    QA_POWER="1"
    for (QA_I=0;QA_I<171;QA_I++) {
        EXPECTED_HUNDRED_SEVENTY_FIRST=bi_sub(EXPECTED_HUNDRED_SEVENTY_FIRST,bi_mul_small(QA_POWER,171-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^171 (171 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_FIRST)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_FIRST,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^171+1 (172 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^171+1 (172 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"170")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<171;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^171+1 (172 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    } else if (sprakveg_v172() == 2) {
        sprakny_v172()
    }
    WIDE_HUNDRED_SEVENTY_FIRST=sprakgrunnlag_v173(WIDE_HUNDRED_SEVENTIETH,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v173() == 1) {
    # Overgang frå 172 til 173 siffer ved M=2^127−1 (V173).
    # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar og lukka rangformel (4/4).
    # Grense og bakoveraksept: 6576 desimalsiffer; avvisingsrang: 1; framoveromslag: 6540 siffer.
    WIDE_HUNDRED_SEVENTY_SECOND=bi_mul(WIDE_HUNDRED_SEVENTY_FIRST,M)
    STREAM_FIRST=bi_sub(M,"172"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTY_SECOND)
    EXPECTED_HUNDRED_SEVENTY_SECOND=WIDE_HUNDRED_SEVENTY_SECOND
    QA_POWER="1"
    for (QA_I=0;QA_I<172;QA_I++) {
        EXPECTED_HUNDRED_SEVENTY_SECOND=bi_sub(EXPECTED_HUNDRED_SEVENTY_SECOND,bi_mul_small(QA_POWER,172-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^172 (172 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_SECOND)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_SECOND,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^172+1 (173 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^172+1 (173 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"171")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<172;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^172+1 (173 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

    } else if (sprakveg_v173() == 2) {
        sprakny_v173()
    }
    WIDE_HUNDRED_SEVENTY_SECOND=sprakgrunnlag_v174(WIDE_HUNDRED_SEVENTY_FIRST,M)

    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.
    if (sprakveg_v174() == 1) {
    # Overgang frå 173 til 174 siffer ved M=2^127-1 (V174).
    # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar og lukka rangformel (4/4).
    # Grense og bakoveraksept: 6614 desimalsiffer; avvisingsrang: 1; framoveromslag: 6578 siffer.
    WIDE_HUNDRED_SEVENTY_THIRD=bi_mul(WIDE_HUNDRED_SEVENTY_SECOND,M)
    STREAM_FIRST=bi_sub(M,"173"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTY_THIRD)
    EXPECTED_HUNDRED_SEVENTY_THIRD=WIDE_HUNDRED_SEVENTY_THIRD
    QA_POWER="1"
    for (QA_I=0;QA_I<173;QA_I++) {
        EXPECTED_HUNDRED_SEVENTY_THIRD=bi_sub(EXPECTED_HUNDRED_SEVENTY_THIRD,bi_mul_small(QA_POWER,173-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei grense ved opphavleg M^173 (173 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_THIRD)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_THIRD,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("brei avvising framover ved opphavleg M^173+1 (174 siffer)", CHOSEN_RANK, "1")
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
    expect_exact("brei godkjenning bakover ved opphavleg M^173+1 (174 siffer)", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"172")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<173;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("brei omslag framover ved opphavleg M^173+1 (174 siffer)", CHOSEN_RANK, EXPECTED_WRAP)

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

    # Overgang frå 175 til 176 siffer ved M=2^127-1 (V176).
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

    # Overgang frå 176 til 177 siffer ved M=2^127-1 (V177).
    # Uavhengig JS BigInt: omvend Horner-metode, vekta summar og rang i lukka form: 4/4.
    # Grense/bakover 6729 desimalsiffer; avvisingsrang 1; omslag 6693.
    WIDE_HUNDRED_SEVENTY_SIXTH=bi_mul(WIDE_HUNDRED_SEVENTY_FIFTH,M)
    STREAM_FIRST=bi_sub(M,"176"); STREAM_STEP=1
    choose_rank_wide(WIDE_HUNDRED_SEVENTY_SIXTH)
    EXPECTED_HUNDRED_SEVENTY_SIXTH=WIDE_HUNDRED_SEVENTY_SIXTH
    QA_POWER="1"
    for (QA_I=0;QA_I<176;QA_I++) {
        EXPECTED_HUNDRED_SEVENTY_SIXTH=bi_sub(EXPECTED_HUNDRED_SEVENTY_SIXTH,bi_mul_small(QA_POWER,176-QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("vid opphavleg 176-siffergrense", CHOSEN_RANK, EXPECTED_HUNDRED_SEVENTY_SIXTH)

    WIDE_N=bi_add(WIDE_HUNDRED_SEVENTY_SIXTH,"1")
    choose_rank_wide(WIDE_N)
    expect_exact("vid opphavleg 177-siffer avvising framover", CHOSEN_RANK, "1")
    STREAM_FIRST=M; STREAM_STEP=-1
    choose_rank_wide(WIDE_N)
    EXPECTED_BACK=WIDE_HUNDRED_SEVENTY_SIXTH
    QA_POWER=M
    for (QA_I=1;QA_I<176;QA_I++) {
        EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
    EXPECTED_BACK=bi_add(EXPECTED_BACK,"177")
    expect_exact("vid opphavleg 177-siffer godkjenning bakover", CHOSEN_RANK, EXPECTED_BACK)
    STREAM_STEP=1
    choose_rank_wide(WIDE_N)
    EXPECTED_WRAP=bi_sub(M,"175")
    QA_POWER=bi_square(M)
    for (QA_I=2;QA_I<176;QA_I++) {
        EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
        QA_POWER=bi_mul(QA_POWER,M)
    }
    expect_exact("vid opphavleg 177-siffer omslag framover", CHOSEN_RANK, EXPECTED_WRAP)

    if (FAILURES) {
        printf "FEIL: %d av %d innebygde AWK-grensepåstandar\n", FAILURES, CASES
        exit 1
    }
    printf "BESTÅTT: %d innebygde AWK-grensepåstandar\n", CASES
}

# Mellomlagra V161-prøver utanfor BEGIN; berre ein isolert tilbakeføringskandidat.
#     # Overgang frå 160 til 161 siffer ved M=2^127−1 (V161).
#     # Uavhengig kontroll med JS BigInt: omvend Horner-rekning mot vekta summar (4/4).
#     # Grense og bakoveraksept: 6117 desimalsiffer; avvisingsrang: 1; framoveromslag: 6081 siffer.
#     WIDE_HUNDRED_SIXTIETH=bi_mul(WIDE_HUNDRED_FIFTY_NINTH,M)
#     STREAM_FIRST=bi_sub(M,"160"); STREAM_STEP=1
#     choose_rank_wide(WIDE_HUNDRED_SIXTIETH)
#     EXPECTED_HUNDRED_SIXTIETH=WIDE_HUNDRED_SIXTIETH
#     QA_POWER="1"
#     for (QA_I=0;QA_I<160;QA_I++) {
#         EXPECTED_HUNDRED_SIXTIETH=bi_sub(EXPECTED_HUNDRED_SIXTIETH,bi_mul_small(QA_POWER,160-QA_I))
#         QA_POWER=bi_mul(QA_POWER,M)
#     }
#     expect_exact("brei grense ved opphavleg M^160 (160 siffer)", CHOSEN_RANK, EXPECTED_HUNDRED_SIXTIETH)
# 
#     WIDE_N=bi_add(WIDE_HUNDRED_SIXTIETH,"1")
#     choose_rank_wide(WIDE_N)
#     expect_exact("brei avvising framover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, "1")
#     STREAM_FIRST=M; STREAM_STEP=-1
#     choose_rank_wide(WIDE_N)
#     EXPECTED_BACK=WIDE_HUNDRED_SIXTIETH
#     QA_POWER=M
#     for (QA_I=1;QA_I<160;QA_I++) {
#         EXPECTED_BACK=bi_sub(EXPECTED_BACK,bi_mul_small(QA_POWER,QA_I))
#         QA_POWER=bi_mul(QA_POWER,M)
#     }
#     EXPECTED_BACK=bi_sub(EXPECTED_BACK,M)
#     EXPECTED_BACK=bi_add(EXPECTED_BACK,"161")
#     expect_exact("brei godkjenning bakover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, EXPECTED_BACK)
#     STREAM_STEP=1
#     choose_rank_wide(WIDE_N)
#     EXPECTED_WRAP=bi_sub(M,"159")
#     QA_POWER=bi_square(M)
#     for (QA_I=2;QA_I<160;QA_I++) {
#         EXPECTED_WRAP=bi_add(EXPECTED_WRAP,bi_mul_small(QA_POWER,QA_I-1))
#         QA_POWER=bi_mul(QA_POWER,M)
#     }
#     expect_exact("brei omslag framover ved opphavleg M^160+1 (161 siffer)", CHOSEN_RANK, EXPECTED_WRAP)
