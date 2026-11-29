# Independent canonical §U/§V differential

PROJECT_ID: PC-BRANCH-DART-HEBREW. QA only; KEEP_A_DEFAULT; no release.

The initial independent reverse-word unrank attempt on source `ed3dd106a252b8a634adf79a1a09742a760f0f5e` completed format and analysis but exceeded the 50,000,000-cell aggregate oracle budget during unrank. This is a real failure, not a PASS; the limit is not raised.

The exact lexicographic gate is retained through rank identity instead of materializing the expected word. The normative Foundation reference independently selects year 5000, derives §U month count and bounded lengths, and supplies the bowl 4 / seal 32 stream. The reverse-word oracle independently counts the complete legal domain. The production planner then emits its candidate word; that word is passed only as the subject of the oracle's rank operation. The oracle validates every token transition and sums the completion counts of all lexicographically smaller legal children. The normative expected rank is calculated from the independent count and stream, not from the production word.

For a fixed length vector, the oracle rank is a bijection from legal words to the one-based interval `[1,count]`. Therefore, a legal production word whose independently computed rank equals the independent normative rank is exactly the unique lexicographic word selected by that rank. This preserves the exact-lex gate without the repeated selected-child suffix counts that made unrank exceed budget.

The single oracle process retains `rank-input.json`, `rank-output.json`, stderr, and the production word. Aggregate oracle cells remain capped at 50,000,000; the outer watchdog remains 1,000 seconds and Node heap remains 512 MiB. Format, analysis, exact count, seal32 rank, rank identity, and resource budgets are all required. No production source changes. This slice covers one canonical year only, not universal arbitrary-domain proof.
