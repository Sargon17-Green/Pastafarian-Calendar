# Stage17 / PATCH08 — zero-based permutation rank adapter

## நோக்கம்

DISCOVERY08 நிரூபித்த legacy பிழைக்கான adapter-ஐ மட்டும் சேர்க்க வேண்டும். பழைய zero-based unrank primitive மாற்றப்படக்கூடாது. SAVE visible-drop மதிப்பை 0..719 வரம்பிலான rank ஆக நேரடியாக அனுப்புவது தவறு; PATCH08 முன் அதை 1..720 rank ஆக normalize செய்து, மீண்டும் zero-based rank ஆக மாற்ற வேண்டும்.

## கட்டாயமான patch chain

இந்த மூன்று படிகளும் தனித்தனியாக source-இல் இருக்க வேண்டும்; algebraic simplification செய்யக்கூடாது:

1. oneBased = regular_mod(drop - 1, 720) + 1
2. legacyRank0 = oneBased - 1
3. order = legacy_permutation_unrank0_discovery08(legacyRank0)

## Input / output

- Input: p_drop numeric. SAVE domain: integer 1..M, M = 2^127-1.
- Output: six unique bowl IDs as integer[].
- The legacy primitive accepts only zero-based integer ranks 0..719 and remains unchanged.
- Fractional and NULL input behavior must remain NULL.

## Independent oracle and datasets

- Reference oracle: pastafari_sql_tamil_test.bowl_order_from_drop in the isolated reference database.
- Synthetic corpus: raw values 1..720.
- Frozen real corpus: all 184 visible-drop values from discovery05_expected, four cases × 46 drops.
- Edge corpus: 721, 1440, 1441, 10^30, M-1 and M.
- Candidate must not call the test schema or normative bowl_order_from_drop function.

## Measurable acceptance gates

1. 720/720 synthetic candidate orders equal the normative oracle.
2. 184/184 frozen real candidate orders equal the normative oracle.
3. 6/6 edge candidate orders equal the normative oracle and are non-NULL.
4. The Stage16 legacy route must remain unchanged and remain expected-RED on 720/720 synthetic, 184/184 real and 6/6 edge inputs.
5. Explicit boundary checks: p_drop 1, 720, 721 and 0; fractional and NULL inputs.
6. Exactly one new production-schema overlay function; SQL, IMMUTABLE and STRICT.
7. Every pre-existing function definition remains byte-for-byte unchanged.
8. The function definition must visibly contain regular_mod, the oneBased step, the legacyRank0 subtraction and the call to legacy_permutation_unrank0_discovery08. The -1/+1/-1 sequence must not be simplified.
9. Prior Stage01–16 regressions, Stage14 expected-RED, Stage15 GREEN, Stage16 expected-RED and production isolation must all pass.

## Scope

Add only the isolated PATCH08 adapter and its QA evidence. Do not modify sql/00–sql/27, the legacy unrank primitive, production route, main, protected branches or release state. Stage17 remains NOT_ACCEPTED until its exact CI and artifact gates are audited.
