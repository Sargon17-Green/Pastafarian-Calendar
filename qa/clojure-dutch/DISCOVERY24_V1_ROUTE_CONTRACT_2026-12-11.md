# DISCOVERY24-v1 — zeven canonieke gevallen, besluit A (2026-12-11)

Eigenaar autoriseerde een afzonderlijke productie-ingang. Basis c463cd6c657240e030177c928b5f6777800d320e; Stage 2 OPEN, LAST_COMPLETED_STAGE=1. De enige nieuwe productie-namespace is pastafari.discovery24-v1, functie kies-datum-discovery24-v1 (berekeningsdag, doeldag), alleen exacte gehele getallen en precies zeven geordende paren; geen publiek universeel datumclaim. De poortlijn wordt intern met straal 128N opgebouwd; geen caller-gestuurde route of budget. De bestaande standaarddispatcher, datumprojectie, drie opt-ins en bronbudgetten blijven byte-identiek. Afwijzing buiten de set vóór poortberekening; geen fallback en geen hardgecodeerde datumvelden.

| Geval | Berekening | Doel | Jaar | Positie | Route / cap |
|---|---:|---:|---:|---:|---|
| base-first | -15055671 | -15057702 | 5000 | 1 | eerste dag |
| base-middle | -15055671 | -15055581 | 5000 | 2122 | P2122-v1 / 13056276N |
| base-last | -15055671 | -15053459 | 5000 | 4244 | laatste dag |
| previous-last | -15055671 | -15057703 | 4999 | 4126 | laatste dag |
| next-first | -15055671 | -15053458 | 5001 | 1 | bewezen P1-prefix / 5000000N (kosten 0) |
| shifted-plus-17 | -15055654 | -15055654 | 5000 | 520 | P520-v2 / 5218257N |
| shifted-minus-23 | -15055694 | -15055694 | 5000 | 3332 | P3332-v1 / 8579804N |

Elke echte nieuwe aanroep wordt vergeleken met een nieuwe normatieve berekening van jaar, grenzen, kotelet, maandprofiel en namen. Eerste/laatste maandidentiteit volgt uit de weefvoorwaarden. Voor drie binnenposities worden bestaande onafhankelijk berekende prefixbewijzen uit 15427597263, 16382161237 en 16498357742 hergebruikt, afzonderlijk van productiecode: ZIP SHA/CRC en exacte input-/oracle-SHA, normatief profiel, exacte onafhankelijke totaal- en rangidentiteit, prefixdigest, maand-ID, telling en vijf velden. De drie historische ZIP's zijn opnieuw gedownload en SHA/CRC gecontroleerd; geen nieuwe berekening van de volledige onafhankelijke prefixdecompositie bij deze poort. Er is geen vervanging van huidige Native-aanroepen door oude uitkomsten. Test nieuwe route 7/7, refusals voor buiten-set en niet-integer, resourcecontracten ongewijzigd, geen volledige weving. P2122 blijft 768MiB cgroup / geen swap / CPU200% / 128 taken / 660s service, JVM512MiB; P520/P3332 behouden hun interne 90/180s en 256MiB heapdelta, overige bestaande limieten. Gescheiden jobs, maximaal twee tegelijk. Eenmalige push en alle zeven unieke bewijsarchieven op nieuwe SHA vereist; gewone Stage 2-regressie blijft afzonderlijk. De generieke E2E kan 0/7 blijven en krijgt geen bewijscredit uit de nieuwe opt-in. Bij falen geen blinde herhaling; Stage 2 niet aanvaard zonder volledige aparte acceptatie. Geen main/merge/release.
