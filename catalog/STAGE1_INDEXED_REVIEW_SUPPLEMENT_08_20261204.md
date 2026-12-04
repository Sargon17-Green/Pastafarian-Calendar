# Stage 1 indexed review — Supplement 08 (2026-12-04)

**Disposition:** RESEARCH_ONLY · ALL_64_PENDING · ZERO_APPROVED · NO_FREEZE · STAGE1_NOT_ACCEPTED

**Base:** SystemVerilog+Kalaallisut at 66c2969ae1a8fd42c7a0351c18c3298adef147e5 (live branch HEAD reverified immediately before this additive commit).

This supplement records a targeted source audit of the two review-only lexical candidates, the source-language senses behind them, two tempting false matches, and the available evidence for the two fraction expressions. It changes no normative queue, source witness, RTL, or accepted Native evidence.

## 1. Source-language senses checked

- **Maltese Papiru:** the Maltese flora identifies Papiru as Cyperus papyrus L. (papyrus sedge / paper reed), not merely paper or a sheet made from it. This matters because a Kalaallisut word for paper is not automatically a plant name.
- **Maltese Libien:** the Maltese lexical entry describes a tree resin that exudes a pale gum used to make incense, and incense burned in churches. The sense is therefore resin-specific as well as ritual-incense-related; a generic word for fragrance is not automatically equivalent.
- **Maltese Kittien:** the Maltese flora identifies Kittien as Linum usitatissimum L. (common flax). The target is the plant species, not only cloth or fibre made from it.

## 2. Reassessment of the two review-only candidates

### month:12 — Libien — candidate tipigissaat

- The Oqaasileriffik 2019 Bible corpus contains tipigissaat in an offering passage: it is placed on the grain offering and burned on the altar, with the derived form tipigissaatilliissutitut in the same sentence. This is direct contextual evidence for ritual incense.
- A 2024 Greenlandic legislative explanatory document groups tipigissaat with cosmetics and perfume-related products in an import-duty category. This is compatible with a broader fragrance/perfume sense; it does not establish a resin-specific meaning.
- Supplement 07 stated that the 2024 Bible corpus independently repeated the incense compounds. That claim could not be reproduced from the accessible 2024 corpus-statistics page: a search of that page for the substring tipig returned no match. The page is a statistical/example view rather than a full raw-corpus export, so this is not proof that the word is absent from the entire corpus. The claimed 2024 corroboration is therefore downgraded to NOT_VERIFIED and is not counted here.

**Assessment:** tipigissaat is supported for ritual incense, but the available evidence does not show that it denotes the resin itself (olibanum/frankincense). Keep REVIEW_REQUIRED. Do not approve or freeze.

### month:43 — Kittien — candidate ilupaassiassaq

- The historical dictionary evidence already recorded in Supplement 07 glosses ilupaassiassaq as “flax; cotton” and the related ilupaassiaq as material for shirts.
- The Oqaasileriffik 2019 Bible corpus uses ilupaassiassarissunik in a list of textile materials and ilupaassiassat qaallorissut in descriptions of garments. These contexts support a textile/fabric reading of this lexical family.
- The Maltese source, however, denotes the plant Linum usitatissimum. The corpus evidence does not identify the plant, and the historical gloss merges flax with cotton.

**Assessment:** ilupaassiassaq remains a plausible fibre/textile-family candidate, not a verified name for the common-flax plant. Keep REVIEW_REQUIRED. Do not approve or freeze.

## 3. False-match controls

- **cutlet:8 — Papiru:** Oqaasiliortut approved pappiaraq in the mathematical terminology list for “isometric paper”. That is a paper/material term, not evidence for a Kalaallisut name of Cyperus papyrus. Do not promote pappiaraq as the plant translation.
- **month:21 — egg yolk:** the Oqaasileriffik personal-name entry for Sequssuna explicitly classifies it as a personal name from the Thule region. Its folk interpretation mentions egg yolk, but the published explanation connects the cognate to an egg still inside a bird and to fish spawn. It is not evidence for a general common noun meaning “egg yolk”.
- The prior exclusions remain unchanged: puilasoq is a natural spring, not a dug well; chalk is not limestone; acoustic pitch is not tar/pitch; a cluster of lights is not a bunch of fruit; and piled stones are not a generic bundle or heap.

The twelve lexical keys still lacking an exact candidate are: cutlet:8 papyrus; cutlet:9 fruit bunch/cluster; cutlet:17 empty jar; month:6 berry paste; month:13 spindle; month:15 carob; month:20 dug well; month:21 egg yolk; month:25 limestone; month:30 tar/pitch; month:33 sesame; month:34 generic bundle/heap. This is a research-status list, not a claim that the language has no such words.

## 4. Fractions: full natural forms remain unresolved

- Hjelmborg and Fleischer’s 2018 mathematical-register study gives examples with the written forms ¼-t and 3/5. Its examples do not spell out complete spoken numerator/denominator phrases.
- The same study identifies Avitat as the general fraction term and discusses tamakkiisut and ilivitsua for “the whole”; it does not provide fully written Kalaallisut forms for 4/9 or 3/5.
- Oqaasiliortut’s 2021 terminology minutes record sisamararterut for “quarter” and ataaniittortaq for “denominator”. These are useful component terms, not a validated construction for either required fraction.

**Disposition:** 4/9 and 3/5 remain unresolved. No number-word sequence or morphology is invented.

## 5. Qualified review and direct-search status

A 2024 account of Oqaasileriffik’s terminology process describes the Secretariat as preparing terminology, subject-matter experts as quality-assuring it, and Oqaasiliortut as approving it. No qualified independent reviewer has assessed these 64 entries in this pass. Research evidence is not approval.

Direct term-level Katersat/DAKA queries remain NOT_COMPLETED through this retrieval channel: the public pages expose interactive search interfaces, but this channel cannot submit the forms or retrieve verifiable term-level result sets. The 2024 Oqaasileriffik process paper still cites taaguutit.iterm.dk as the term database. A direct open attempt in this session failed, which is only a retrieval limitation; it does not establish that the service is closed. No zero-hit conclusion is claimed.

## 6. Counts and disposition

No candidate string is added by this supplement. Counts remain:

- 50/64 distinct nonempty NFC candidate strings in the research overlay: 41 lexical + 9 provisional T0;
- 14 lexical keys unresolved/pending: two have review-only candidates (month:12 and month:43), twelve have no candidate;
- 2 full fraction expressions unresolved;
- 9 T0 imports remain provisional;
- 64/64 PENDING; 0 APPROVED;
- normative queue unchanged at 8/64;
- no catalog freeze; Stage 1 OPEN/NOT_ACCEPTED.

No source/RTL/ASIC/Stage 2/main/merge/release change, CI dispatch, or Native rerun was made. Accepted H45/H11/join25007/linked20763 evidence remains untouched.

## 7. Sources consulted

1. Oqaasileriffik, 2019 Bible corpus, offering/incense context: https://oqaasileriffik.gl/corp/stats/2019-10/09-biibili.html
2. Oqaasileriffik, 2024 Bible corpus statistics page (the prior tipig corroboration could not be reproduced): https://oqaasileriffik.gl/corp/stats/2024-06/09-biibili.html
3. Greenland Government, 2024 explanatory document, tipigissaat grouped with cosmetics/perfume-related products: https://nalunaarutit.gl/-/media/lovfiler/2024/forarbejder/ina_33/ina_33_2024_bem_kal.pdf#page=6
4. Kliemustorja, Maltese LIBIEN entry: https://kliemustorja.com/l/
5. Malta flora, Cyperus papyrus / Papiru: https://maltawildplants.com/CYPR/Cyperus_papyrus.php
6. Malta flora, Linum usitatissimum / Kittien: https://maltawildplants.com/LINA/Linum_usitatissimum.php
7. Oqaasiliortut 2021–12 terminology minutes, including pappiaraq, sisamararterut, and ataaniittortaq: https://oqaasileriffik.gl/2021/11/26/oqaasiliortut-2021-12/
8. Hjelmborg & Fleischer, “En registeranalyse af centrale matematiske begreber i en grønlandsk kontekst” (2018): https://tidsskrift.dk/NOMAD/article/download/148975/191878/327734
9. Tuperna Møller, “Terminologiudvikling i Grønland” (2024), terminology workflow and approval roles: https://tidsskrift.dk/sin/article/download/144193/189183/320425#page=4
10. Oqaasileriffik personal-name entry for Sequssuna: https://oqaasileriffik.gl/en/personal-names/search/
11. DAKA / Ordbogit dictionary interface: https://daka.gl/2018-kal-eng/
12. Term-database endpoint cited in Oqaasileriffik’s 2024 process paper: https://taaguutit.iterm.dk/
