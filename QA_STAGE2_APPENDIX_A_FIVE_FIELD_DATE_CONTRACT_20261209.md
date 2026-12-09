# Kontrakto: Appendix-A kvin-kampa kalendara dato

Projekto: PC-BRANCH-LOGO-IDO (Logo+Ido)  
Dato: 2026-12-09  
Skopo: QA izolita; nula modifo di production source.

## Normativa rezulto

La normativa proceduro `nr.calendar.date` konstruktas la strukturo e selektas la dato. La exakta kvin-kampa ekiro esas:

`[yearNumber, cutletName, dayInCutlet, monthName, dayInMonth]`

La strukturo havas la formo:

`[year, cutletCount, partition, cutletNames, cutlets, monthCount, monthLengths, weave, monthNames]`

La QA-kandidato ne devas vokar `nr.build.structure` od `nr.calendar.date`; la normativa proceduri esas nur oraklo por aparta diferenciala kontrolo.

## Konstruktado di la strukturo

Por la Year-5000 ankro, kun reala `SAUCE_ONLY` kontexto:
- cutlet-count: ASK(2,20);
- cutlet-partition: ASK(2,21);
- cutlet-names: ASK(5,22);
- month-count: ASK(3,30);
- month-lengths: ASK(3,31);
- weaving: ASK(4,32);
- month-names: ASK(5,33).

La cutlet-recordi devas inkluzar nomo-ID, opening/closing index, first day e last day. La day-limiti devas derivar de la year-recordo e la partitiono, sen rekalkular la normativa gate-cache.

La kvin-kampa dato devas selektar:
1. year-number de la year-recordo;
2. cutlet-name de la cutlet-recordo qua inkluzas la target-day;
3. day-in-cutlet, inkluzante la unesma dio kom 1;
4. month-name de la weave-etiketo en la target-day;
5. day-in-month, nombrita de la unesma aparo di la etiketo til la target-day inkluzite.

## Independenta kontrolo

La host-oraklo devas rekonstruktar la cutlet- e month-intervali de la rezultanta strukturo, e komparar la kvin-kampa dato por:
- la unesma e lasta dio dil yaro;
- omna unesma e lasta dio di cutlet;
- omna unesma e lasta dio di monato;
- selektita interna dio en omna intervalo;
- la transiro di omna sequanta dio.

La Native driver devas kontrolar la strukturo-dimensioni, sumo di partitiono e month-lengths, nom-listi, cutlet-limiti, weave-longeco, e la kvin-kampa rezulto. La host-oraklo devas kontrolar omna 4,244 tagi, e la normativa referenco devas konkordar por reprezentanta lim-kazui.

## Limiti e acepto

- UCBLogo 6.2.5; memor-limito 2 GiB.
- Unu Native exekuto kun timeout 2400 sekundi, kun fazo-marki e raw logi.
- Host differential por la kompleta jaro; Native differential por omna selektita lim-kazo.
- PASS nur se omna strukturo-kampo e omna kvin-kampa dato konkordas.
- Nula merge, main-chanjo, production-source chanjo, release od publikigo.

Prerequisiti: aceptita K45 weaving-unrank e reala ASK(4,32) integration. La nuna kontrakto ne deklaras li aceptita.
