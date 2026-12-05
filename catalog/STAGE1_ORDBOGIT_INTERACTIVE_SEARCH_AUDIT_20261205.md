# Ordbog.gl PWA interactive search audit — 2026-12-05

**Status:** RESEARCH_ONLY · ALL_64_PENDING · ZERO_APPROVED · NO_FREEZE · STAGE1_NOT_ACCEPTED

**Branch baseline:** SystemVerilog+Kalaallisut at 74f3cc4b9fa95fda23ae9a561d6f29ca3c397b08. This is a documentation-only evidence addendum. It does not alter the 64-row witness, candidate queue, catalog strings, production RTL, acceptance matrix, or Stage 1 scope decision.

## 1. Execution and search method

The official Ordbog.gl PWA was opened in an isolated headless Chrome profile at:

- https://ordbog.gl/index.php?pwa=1

Observed execution evidence:

- PWA page returned HTTP 200.
- The portal's SQLite dictionary database, dicts.sqlite, returned HTTP 200 with Content-Length 157,757,440 bytes.
- The PWA emitted its “Database ready” console marker after loading the database through its SQL.js client.
- The search was performed against the PWA's loaded dictionary database, not by guessing query URLs or treating the static page as a result.
- The temporary browser profile was closed and cleanup was attempted after each run. No PWA installation or persistent user-profile modification was performed.

Search settings were held constant: case-insensitive; exact whole-word matching; start-of-word matching; exact diacritics. Each query was run in both headword-only mode and definitions-inclusive mode. Danish terms were searched for Kalaallisut equivalents; returned Kalaallisut forms and known research leads were then searched in reverse. The PWA search was allowed to return entries from all its dictionary collections.

The loaded dictionary catalogue contained 13 collections, including the DAKA components Oqaatsit (1997) and Ordbogen (2003), and the separate 2018 Greenlandic-English Dictionary by the University of Chicago and Oqaasileriffik. The portal also lists the 2018 Word List – Oqaatsit allattukkat. See https://ordbog.gl/ and the linked dictionary collections.

A search hit is dictionary evidence only. It is not a qualified modern-standard review, an approval, or an instruction to replace a candidate. A no-hit result means only that the exact query did not return an entry in this PWA search configuration; it does not prove that no Kalaallisut expression exists.

## 2. Twelve unresolved lexical keys

### cutlet:8 — Papiru — papyrus

Danish-to-Kalaallisut query: papyrus. Reverse queries: papyrusi.

The PWA returned papyrusi in Ordbogi (1977), Oqaatsit (1997), Ordbogen (2003), and the 2018 Greenlandic-English Dictionary. The 2018 entry gives papyrusi as “papyrus”; the 1997 and 1977 entries also give papyrusi. This is a well-attested loan form in the indexed collections, but its spelling and suitability for the project's modern-standard label still require qualified review.

Sources:
- [Greenlandic-English Dictionary (2018), papyrusi](https://ordbog.gl/2018-kal-eng/#e9957)
- [Oqaatsit (1997), papyrusi](https://ordbog.gl/1997-kal-dan/#e10616)
- [Ordbogen (2003), papyrus](https://ordbog.gl/2003-dan-kal/#e22423)
- [Ordbogi (1977), papyrusi](https://ordbog.gl/1977-kal-dan/#e6041)

### cutlet:9 — Għanqud — cluster/bunch (sense review)

Danish queries: klase, bundt, klynge, bunke, dynge, hob. Reverse queries included tigumasut, paarnat tigumasut, viinnissat tigumasut, tigumapput, qilertat, kuersat, niffakut, katersorpai and ataatsit.

The modern 2018 Greenlandic-English Dictionary gives tigumasut as a “bunch of something”; examples include paarnat tigumasut (a tight cluster of berries) and viinnissat tigumasut (a bunch of grapes). Oqaatsit (1997) also records paarnat tigumasut for berries in a tight cluster. Older sources use tigumapput for things holding together or sitting close together, including berries in a bunch.

Other returned terms have narrower senses: qilertat is a bundle tied together with string; kuersat is a heap or pile; niffakut is a pile of earth or snow that has been shovelled up. These are not interchangeable. The target sense must be fixed before any one form is selected.

Sources:
- [Greenlandic-English Dictionary (2018), tigumasut](https://ordbog.gl/2018-kal-eng/#e15715)
- [Greenlandic-English Dictionary (2018), paarnat tigumasut](https://ordbog.gl/2018-kal-eng/#e9747)
- [Oqaatsit (1997), paarnat tigumasut](https://ordbog.gl/1997-kal-dan/#e10397)
- [Greenlandic-English Dictionary (2018), qilertat](https://ordbog.gl/2018-kal-eng/#e12242)
- [Greenlandic-English Dictionary (2018), kuersat](https://ordbog.gl/2018-kal-eng/#e6480)
- [Greenlandic-English Dictionary (2018), niffakut](https://ordbog.gl/2018-kal-eng/#e8623)
- [Den Grønlandske Ordbog (1926), tigumapput](https://ordbog.gl/1926-kal-dan/#e17863)

### cutlet:17 — Il-Ġarra Vojta — empty jar

Danish queries: tom krukke, tomt lerkar, tom beholder, lerkrukke, krukke. Reverse queries: qummuattaq, marraasoq, imaqanngitsoq and qummuattaq marraasoq.

The PWA gives qummuattaq as “crock” in the 2018 Greenlandic-English Dictionary and as “jar” in Oqaatsit (1997). Ordbogen (2003) gives imaqanngitsoq for “empty”, including an example involving an empty container. Dansk-Grønlandsk Ordbog (1960) gives qummuattaq marraasoq for “clay jar”.

The exact Danish phrase searches did not return a complete entry for “empty jar”. The sources attest the container and “empty” components, and a clay-jar phrase, but do not establish a natural contemporary full phrase for the target. Do not combine the components mechanically.

Sources:
- [Greenlandic-English Dictionary (2018), qummuattaq](https://ordbog.gl/2018-kal-eng/#e12897)
- [Oqaatsit (1997), qummuattaq](https://ordbog.gl/1997-kal-dan/#e13675)
- [Ordbogen (2003), imaqanngitsoq under “tom”](https://ordbog.gl/2003-dan-kal/#e31602)
- [Dansk-Grønlandsk Ordbog (1960), qummuattaq marraasoq](https://ordbog.gl/1960-dan-kal/#e17772)

### month:6 — Tutpejst — berry paste (sense review)

Danish queries: bærpasta, bærmos, bærpuré, bærgrød and bærsyltetøj. Reverse searches examined paarnat, paarnap, paarnarsuaq and paarnarsuaq-qaqortoq.

The queried Danish paste/purée/jam terms did not return a matching dictionary entry. Reverse searches returned berry-related material, not a paste equivalent: paarnat is used for berries; paarnat tigumasut is a cluster of berries; and Oqaasersiorfik (2008) records tungu with paarnap issera (“berry juice”). These results do not establish “berry paste”. The key remains unresolved.

Related sources, not translations of “berry paste”:
- [Greenlandic-English Dictionary (2018), paarnat tigumasut](https://ordbog.gl/2018-kal-eng/#e9747)
- [Greenlandic-English Dictionary (2018), paarnat / bunch examples](https://ordbog.gl/2018-kal-eng/#e15715)
- [Oqaasersiorfik (2008), paarnap issera](https://ordbog.gl/2008-kal/#e15283)

### month:13 — Magħżel — spindle

Danish queries: ten, spindel, spinderok. Reverse queries: qissit and qissivik.

The 2018 Greenlandic-English Dictionary gives qissivik as “spinning wheel”. Oqaatsit (1997) gives qissivik for “spinning wheel”, and Ordbogen (2003) uses qissivik for both spinderok and ten entries. The 1927 Dictionary of the West Greenland Eskimo Language gives qissit as “spindle; spinning wheel”; the 1871/1926 sources also describe qissit as a spindle/spinning implement.

The distinction between a hand spindle and a spinning wheel matters. The PWA supplies related terms, but the target sense needs qualified adjudication.

Sources:
- [Greenlandic-English Dictionary (2018), qissivik](https://ordbog.gl/2018-kal-eng/#e12539)
- [Oqaatsit (1997), qissivik](https://ordbog.gl/1997-kal-dan/#e13313)
- [Ordbogen (2003), qissivik — spinderok](https://ordbog.gl/2003-dan-kal/#e28436)
- [Ordbogen (2003), qissivik — ten](https://ordbog.gl/2003-dan-kal/#e31025)
- [Dictionary of the West Greenland Eskimo Language (1927), qissit](https://ordbog.gl/1927-kal-eng/#e7797)

### month:15 — Ħarrub — carob

Danish queries: johannesbrød, johannesbrødtræ and johannesbrødfrugt. Reverse queries examined orpiup paarngarsuisa ilaat, orpiup and paarngarsuisa.

The only direct Danish headword hit was in Dansk-Grønlandsk Ordbog (1960): johannesbrød is described as orpiup paarngarsuisa ilaat (“one of the fruits of the tree”). The queried terms did not return a corresponding Ordbogen (2003) or 2018 entry. This is a descriptive historical gloss, not evidence of a specific modern-standard carob lemma.

Source:
- [Dansk-Grønlandsk Ordbog (1960), johannesbrød](https://ordbog.gl/1960-dan-kal/#e14420)

### month:20 — Bir — well

Danish queries: brønd and vandbrønd. Reverse queries: puilasuliaq, ermiaq and ermiugaq.

The 2018 Greenlandic-English Dictionary gives puilasuliaq as “water well; well”. Ordbogen (2003) maps Danish brønd to puilasuliaq; Oqaatsit (1997) and Ordbogi (1977) also give puilasuliaq for “well”. Older sources record ermiaq/ermiugaq with “well”, “reservoir” or “water container” glosses. The older forms therefore carry a broader or historically variable sense.

Sources:
- [Greenlandic-English Dictionary (2018), puilasuliaq](https://ordbog.gl/2018-kal-eng/#e11057)
- [Ordbogen (2003), brønd](https://ordbog.gl/2003-dan-kal/#e3652)
- [Oqaatsit (1997), puilasuliaq](https://ordbog.gl/1997-kal-dan/#e11780)
- [Dictionary of the West Greenland Eskimo Language (1927), ermiaq](https://ordbog.gl/1927-kal-eng/#e3459)

### month:21 — Isfar tal-Bajd — egg yolk

Danish query: æggeblomme. Reverse queries: manniup aappaluttortaa, manniup aappalaartortaa, tinguttak, tingugtak, itseq, sequsseq, hequsseq, sequsseraq and hequsseraq.

Ordbogen (2003) gives manniup aappaluttortaa for “æggeblomme”; Dansk-Grønlandsk Ordbog (1960) gives the spelling manniup aappalaartortaa. Older dictionaries record tinguttak/tingugtak for “egg yolk” (1871, 1926 and 1927). The PWA search returned no matches for itseq, sequsseq, hequsseq, sequsseraq or hequsseraq. This is consistent with the earlier project note that itseq and the Sequssuna-related forms are dialectal/onomastic leads, not established standard lemmas.

Sources:
- [Ordbogen (2003), æggeblomme](https://ordbog.gl/2003-dan-kal/#e35446)
- [Dansk-Grønlandsk Ordbog (1960), æggeblomme](https://ordbog.gl/1960-dan-kal/#e40149)
- [Den Grønlandske Ordbog (1871), tinguttak](https://ordbog.gl/1871-kal-dan/#e8800)
- [Den Grønlandske Ordbog (1926), tinguttak/tingugtak](https://ordbog.gl/1926-kal-dan/#e18045)
- [Dictionary of the West Greenland Eskimo Language (1927), tinguttak](https://ordbog.gl/1927-kal-eng/#e18045)

### month:25 — Ġebla tal-Ġir — limestone

Danish query: kalksten. Supplementary English query: limestone. Reverse queries: ujarak kalkilik, ujaraq kalkilik and kalkilik.

The 2018 Word List – Oqaatsit allattukkat gives limestone as ujarak kalkilik. Ordbogen (2003) and Dansk-Grønlandsk Ordbog (1960) give the same spelling for Danish kalksten. The source spelling is ujarak, not a normalized or silently respelled variant. A reviewer should confirm contemporary standard orthography and whether the phrase is appropriate as a standalone label.

Sources:
- [Word List – Oqaatsit allattukkat (2018), limestone](https://ordbog.gl/2018-eng-kal-dan/#e2070)
- [Ordbogen (2003), kalksten](https://ordbog.gl/2003-dan-kal/#e14982)
- [Dansk-Grønlandsk Ordbog (1960), kalksten](https://ordbog.gl/1960-dan-kal/#e14747)

### month:30 — Żift — tar/pitch

Danish queries: tjære and beg. Reverse queries: orsuut and orsuutiterpaa.

The 2018 Greenlandic-English Dictionary gives orsuut as “tar”. Oqaatsit (1997) gives orsuut for “tjære”; Ordbogen (2003) maps tjære to usserut and orsuut. The older 1926/1927 entries give orsuutiterpaa as a verb meaning to grease/smear/tar something. The 1871 note explicitly describes regional variation: in some areas orsuut is used for tar and pitch, while orsuutiterpaa/orsuutiterivoq are verbs for tarring.

This is useful evidence for the noun orsuut, but the exact target sense “tar/pitch” and regional status require review. Do not use the verb orsuutiterpaa as a noun or mechanically strip its suffix.

Sources:
- [Greenlandic-English Dictionary (2018), orsuut](https://ordbog.gl/2018-kal-eng/#e9659)
- [Oqaatsit (1997), orsuut](https://ordbog.gl/1997-kal-dan/#e10298)
- [Ordbogen (2003), tjære](https://ordbog.gl/2003-dan-kal/#e31530)
- [Den Grønlandske Ordbog (1926), orsuutiterpaa](https://ordbog.gl/1926-kal-dan/#e13118)
- [Dictionary of the West Greenland Eskimo Language (1927), orsuutiterpaa](https://ordbog.gl/1927-kal-eng/#e13118)
- [Den Grønlandske Ordbog (1871), regional note on usserut/orsuut](https://ordbog.gl/1871-kal-dan/#e9706)

### month:33 — Ġulġlien — sesame

Danish queries: sesamfrø and sesam. Reverse query: sesamip naasussartaa.

Ordbogen (2003) gives sesamip naasussartaa for “sesamfrø” (sesame seed). The reverse search returns the same entry. By contrast, the plain word sesam in the 1960/2003 collections returns the “open sesame” interjection, not the plant. The seed entry is the relevant evidence.

Source:
- [Ordbogen (2003), sesamfrø](https://ordbog.gl/2003-dan-kal/#e26240)

### month:34 — Kozz — bundle/heap (sense review)

Danish queries: bundt, bunke, dynge, hob and klase. Reverse queries: qilertat, kuersat, niffakut, tigumasut, tigumapput, katersorpai and ataatsit.

The 2018 Greenlandic-English Dictionary distinguishes:
- qilertat — a bundle tied together with string;
- kuersat — a heap or pile;
- niffakut — a pile of earth or snow that has been shovelled up;
- tigumasut — a bunch of something.

Oqaatsit (1997) and Ordbogen (2003) provide corroborating entries for qilertat and kuersat. These are sense-specific alternatives, not synonyms that can be collapsed into one generic label. The exact intended sense of Kozz must be fixed by the reviewer.

Sources:
- [Greenlandic-English Dictionary (2018), qilertat](https://ordbog.gl/2018-kal-eng/#e12242)
- [Greenlandic-English Dictionary (2018), kuersat](https://ordbog.gl/2018-kal-eng/#e6480)
- [Greenlandic-English Dictionary (2018), niffakut](https://ordbog.gl/2018-kal-eng/#e8623)
- [Greenlandic-English Dictionary (2018), tigumasut](https://ordbog.gl/2018-kal-eng/#e15715)
- [Oqaatsit (1997), qilertat](https://ordbog.gl/1997-kal-dan/#e13017)
- [Oqaatsit (1997), kuersat](https://ordbog.gl/1997-kal-dan/#e6757)

## 3. Two unresolved natural fraction forms

### cutlet:6 — Erba’ Partijiet minn Disgħa — four ninths (4/9)

Danish phrase queries included fire niendedele, fire niende dele, fire af ni and fire ud af ni; reverse searches included qulingiluat sisamat, qulingiluararterutaa, qulaaluararterutaa, aggorneri and related combinations.

No full natural phrase for four ninths was returned by these exact searches. The PWA does return entries for the singular “one ninth”:
- Ordbogen (2003): qulingiluararterutaa, with the listed regional variants qulaaluararterutaa (NV.GRL.) and arfineq-sisamararterutaa (SV.GRL.).
- Dansk-Grønlandsk Ordbog (1960): qulingiluanngorluni aggornera ataaseq.

These are one-ninth forms, not four ninths. They must not be multiplied, pluralized or otherwise altered without a reviewer.

Sources:
- [Ordbogen (2003), niendedel](https://ordbog.gl/2003-dan-kal/#e20683)
- [Dansk-Grønlandsk Ordbog (1960), niendedel](https://ordbog.gl/1960-dan-kal/#e21604)

### month:7 — Tliet Partijiet minn Ħamsa — three fifths (3/5)

Danish phrase queries included tre femtedele, tre femte dele, tre af fem and tre ud af fem; reverse searches included tallimai pingasut, tallimararterut, aggorneri and related combinations.

The exact phrase tallimai pingasut is explicitly glossed as “three of its fifth parts” = 3/5 in Den Grønlandske Ordbog (1871). That same entry says fractions can be expressed by omitting aggorneri. This is a historical attestation, not confirmation that the phrase is the preferred contemporary standard form.

The singular “one fifth” is independently attested as tallimararterut in Oqaatsit (1997), Ordbogen (2003) and the 2018 word list/Greenlandic-English material. The PWA did not return a complete contemporary full phrase for three fifths beyond the 1871 example.

Sources:
- [Den Grønlandske Ordbog (1871), explicit 3/5 example tallimai pingasut](https://ordbog.gl/1871-kal-dan/#e1546)
- [Ordbogen (2003), femtedel](https://ordbog.gl/2003-dan-kal/#e6968)
- [Oqaatsit (1997), tallimararterut](https://ordbog.gl/1997-kal-dan/#e16228)
- [Word List – Oqaatsit allattukkat (2018), fifth](https://ordbog.gl/2018-eng-kal-dan/#e1262)

## 4. Adjudication and next work

- All 12 unresolved lexical keys and both fraction keys were queried in the PWA in Danish-to-Kalaallisut and reverse Kalaallisut-to-Danish directions, with headword-only and definitions-inclusive searches. For keys without a candidate, reverse searches used the returned components and related attested forms; this does not create a candidate.
- The results provide useful term-level leads for papyrus, cluster/bunch, spindle, well, egg yolk, limestone, tar, sesame and bundle/heap. The empty-jar and berry-paste targets remain without an attested complete phrase in the searches performed. Carob has only a descriptive 1960 gloss. The four-ninths full phrase remains unresolved; three-fifths has a historical full-phrase attestation only.
- No candidate spelling was inserted, changed, or promoted. No reviewer form or decision was filled. All 64 rows remain PENDING; approved = 0; no catalog freeze.
- The 64-row worksheet and the source witness/queue remain unchanged. The official Oqaasileriffik enquiry has not been sent; no external contact was made.
- The owner A/B decision on the original Stage 1 production-RTL scope remains open and untouched.
- Preserve accepted H45, H11, join25007 and linked20763 evidence. No Native rerun, Actions dispatch, production/RTL change, ASIC test, Stage 2, main, merge or release.

**Next:** prepare the complete 64-row reviewer packet with this PWA evidence, then obtain qualified modern-standard Kalaallisut review. Ask the owner before sending the prepared Oqaasileriffik enquiry. Keep every row PENDING until an independent reviewer supplies a form, exact sense, source, qualification and date.
