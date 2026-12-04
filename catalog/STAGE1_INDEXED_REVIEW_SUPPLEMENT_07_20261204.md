# Stage 1 indexed review — Supplement 07 (2026-12-04)

**Disposition:** RESEARCH_ONLY · ALL_64_PENDING · ZERO_APPROVED · NO_FREEZE · STAGE1_NOT_ACCEPTED

**Base:** `SystemVerilog+Kalaallisut` at `3d2e8ebe63ece6303a5daa9d6eb445333bd44d00` (live branch HEAD verified before this additive evidence commit).

This supplement records only incremental findings after Supplement 06. It does not modify the normative queue, the locked source witness, the H45/H11 evidence, the native join evidence, or production RTL.

## 1. Two new review-only lexical candidates

### `month:12` — Maltese `Libien` — generic incense candidate

**Candidate:** `tipigissaat`

- The Oqaasileriffik 2019 Kalaallisut Bible corpus uses `tipigissaat` as a standalone noun in an offering passage: the substance is put on the grain offering, burned on the altar, and described as an incense offering. The same corpus also contains the related compounds `tipigissaatilliiffik` (incense altar) and `tipigissaatilliissutissat` (incense materials/offerings).
- The Oqaasileriffik 2024 Bible corpus independently repeats the incense-altar and incense-material compounds.
- The Maltese source lemma `libien` is glossed as “incense, olibanum, frankincense”.

**Assessment:** `tipigissaat` is supported for **generic incense** in a ritual/burning context. The evidence does **not** establish that it specifically denotes olibanum/frankincense resin. Preserve that semantic distinction. Candidate status is REVIEW_REQUIRED; do not approve or freeze.

### `month:43` — Maltese `Kittien` — flax candidate

**Candidate:** `ilupaassiassaq`

- A historical Greenlandic–English dictionary scan (page 145) lists `ilupaassiassaq` with the gloss “flax; cotton”; the related `ilupaassiaq` is glossed “material for shirts”.
- The Oqaasileriffik 2019 Bible corpus uses the related inflected form `ilupaassiassarissut` in a list of textile/material goods.
- The Maltese flora identifies `Kittien` as common flax, `Linum usitatissimum`.

**Assessment:** `ilupaassiassaq` is a plausible lexical-family candidate for flax/fibre, but the historical gloss merges flax and cotton and does not settle whether the intended sense is the plant, fibre, or finished linen. It is not yet verified as the current preferred lemma. Candidate status is REVIEW_REQUIRED; do not approve or freeze.

Both candidate strings are ASCII-only and therefore NFC-stable. Neither was present in the preceding dossier or Supplements 02–06; they add two distinct nonempty candidate strings to the research overlay only.

## 2. Near matches retained as non-candidates

These findings are useful for excluding tempting but semantically over-broad substitutions:

| Key | Target sense | Near match found | Why it is not accepted |
|---|---|---|---|
| `cutlet:9` | bunch/cluster of fruit | `Qulliit/qulleeqqat ataatsimoortut`, an Oqaasiliortut-approved rendering of Danish `klynge` | The documented sense is a cluster of lights, not a bunch of fruit |
| `month:6` | berry paste | `paarnat` = Greenlandic berries; `marmelade Ipiutameersoq` = jam from Ipiutaq | Neither is a generic term for berry paste |
| `month:20` | well/cistern | `puilasoq` | The official place-name list maps Danish `KILDE` (spring) to `puilasoq`; a natural spring is not a dug well |
| `month:21` | egg yolk | `Sequssuna` | This is a personal name with a folk interpretation involving egg yolk; the published etymological explanation relates it to an egg still inside a bird and to fish spawn, not to the yolk as a common noun |
| `month:34` | bundle/heap | `Ujaqqat qaleriissaakkat` | Official place-name terminology for piled/stacked stones, not a generic bundle or heap |

The previous exclusions remain in force: a butter pot is not a generic empty jar; chalk is not limestone; acoustic “pitch” is not tar/pitch. No new exact candidate was established in this pass for papyrus, empty jar, berry paste, spindle, carob, well, egg yolk, limestone, tar/pitch, sesame, or generic bundle/heap.

## 3. Fractions: terminology is documented, full forms are not

The available sources establish mathematical vocabulary, but not natural fully spelled expressions for the two required values:

- The 2022 Oqaasileriffik terminology table gives `qulaaniittortaq` for “numerator”, `avitavik` for “proper fraction”, and `avitaviunngitsoq` for “improper fraction”.
- The Greenlandic dictionary/glossary material records `ataaniittortaq` for “denominator”.
- The mathematical-register study by Hjelmborg and Fleischer gives examples using numeric notation: `¼-t` and `3/5`. It does not provide fully spelled-out numerator/denominator word sequences.
- The 2004 mathematics curriculum is a curricular source, but the accessible evidence does not establish natural word forms for `4/9` or `3/5`.

**Disposition:** both `4/9` and `3/5` remain unresolved. No number-word sequence or morphology has been invented.

## 4. T0 imports and orthographic authority

No qualified place-name/orthography review was obtained in this pass. The official Oqaasileriffik place-name feature list documents Greenlandic generic geographic terms (for example `KILDE → Puilasoq`, `STENO → Ujaqqat qaleriissaakkat`, and `ØGR → Qeqertat eqimattat`). That list is not a transliteration standard for ancient Mesopotamian toponyms or invented labels. The personal-name database is likewise not an authority for those toponyms.

Accordingly, all nine T0 imports remain provisional. No approval is inferred for `š → s`, `x → s`, or any other T0 mapping. The owner’s A/B scope decision remains open; no choice or waiver is inferred.

## 5. Direct Katersat/DAKA query limitation

The public Katersat and DAKA pages could be opened to their interactive search interfaces, but this retrieval channel did not expose a way to submit the search forms or return term-level result sets. Query-string attempts did not produce verifiable result pages. Therefore:

- direct term-level Katersat/DAKA searches are **NOT_COMPLETED**;
- no “zero hits” conclusion is claimed;
- the two candidates above come from the cited corpus/historical-dictionary evidence, not from a completed Katersat/DAKA lookup;
- direct form searches and qualified independent review remain outstanding.

## 6. Counts and disposition

Starting from Supplement 06’s 48/64 distinct nonempty NFC candidate strings (39 lexical + 9 provisional T0), this supplement adds two unique lexical candidate strings:

- **50/64** distinct nonempty NFC candidate strings in the research overlay: **41 lexical + 9 provisional T0**;
- **14 lexical keys remain unresolved/pending**: two now have review-only candidates (`month:12`, `month:43`), while twelve still have no candidate;
- **2 fraction expressions** remain unresolved;
- **9 T0 imports** remain provisional;
- **64/64 PENDING; 0 APPROVED**;
- normative queue unchanged at 8/64; no catalog freeze; no Stage 1 acceptance.

No source/RTL/ASIC/Stage 2/main/merge/release change, CI dispatch, or Native rerun was made. Existing H45/H11/join25007/linked20763 evidence remains untouched.

## 7. Sources consulted

1. Oqaasileriffik, 2019 Bible corpus: https://oqaasileriffik.gl/corp/stats/2019-10/09-biibili.html
2. Oqaasileriffik, 2024 Bible corpus: https://oqaasileriffik.gl/corp/stats/2024-06/09-biibili.html
3. Maltese `libien`: https://en.wiktionary.org/wiki/libien
4. Historical Greenlandic–English dictionary scan, page 145: https://www.scribd.com/document/909989192/c1c88da4ceebc20292a8e8ef42dd0153
5. Malta flora, `Linum usitatissimum` / `Kittien`: https://maltawildplants.com/LINA/Linum_usitatissimum.php
6. Oqaasiliortut 2011 decisions (cluster and Ipiutaq food-label terminology): https://oqaasileriffik.gl/2011/03/29/oqaasiliortut-2011-2/
7. Oqaasileriffik place-name feature terminology: https://oqaasileriffik.gl/da/stednavnenes-genstandsbetegnelser/
8. Oqaasileriffik personal-name search entry for `Sequssuna`: https://oqaasileriffik.gl/en/personal-names/search/
9. Oqaasileriffik 2022 annual report / mathematics terminology: https://00703775712879764282.googlegroups.com/attach/2a45e38debc0f/Oqaasileriffimmit%20ukiumoortumik%20nalunaarusiaq%202022-moortoq.pdf
10. Hjelmborg & Fleischer, “En registeranalyse af centrale matematiske begreber i en grønlandsk kontekst”: https://tidsskrift.dk/NOMAD/article/download/148975/191878/327734
11. DAKA 2018 Kalaallisut–English interface: https://daka.gl/2018-kal-eng/
12. Katersat dictionary interface: https://oqaasileriffik.gl/en/dict/
