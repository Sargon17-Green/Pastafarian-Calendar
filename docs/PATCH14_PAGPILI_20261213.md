# Yugto 29 · Ang maikli at malawak na landas ng PATCH14

PC-BRANCH-POWERSHELL-TAGALOG · 2026-12-13

## Batayan

Sa [takbo 48992880670](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48992880670) sa d29e3e3d75ef92b2338a7327fe8e46ddd13f002f, tinanggap ang pagwawasto ng PATCH13 at pagkatapos ay ang ebidensiya ng DISCOVERY14. May 21 matagumpay, 4 nilaktawan, 25 ZIP at 71 wastong CRC. Nagtugma ang 56 ranggo at ang 3 tunay na daloy. Sa yugto 28, may 71 pumasa, walang nabigo at 24 pagtanggi ng lumang bantay. Ang 24 na dating kaso ng yugto 29 ay hanggang M² lamang. Mananatili ang lumang pagsusuri at ang hangganan ng Get-Patch14WideAcceptedRank.

Batayan ang 06-implementation-prompt.md, mga linya 770–789 at 4030–4080, at ang YUGTO29_PATCH14_KONTRATA_20261213.zip na may SHA256 7db6546a8faeb38031033482ddf879ba9f901234ec5e41d0e1ded11769b71167. Walang pagbabago sa orakulo, mga petsa o selyadong metadata. Ang saklaw nito ay ang pagpili ng ranggo. Walang pangakong pantay ang distribusyon.

## Paano ginagamit

Sa Get-Patch14Ranggo, ang First ay nasa 1..M, ang Step ay +1 o −1 at ang N ay positibo. Ang M ay 2^127 − 1. Kapag N ≤ M, tawagin ang dating PATCH13. Kapag N > M, gamitin ang Get-Patch14MalawakNaRanggo. Sa Invoke-Patch14Ranggo, ibigay ang CalculationDay, TargetDay, N at Seal na nasa 1..10. Iisa ang konteksto at tanong sa mangkok. Sa dalawang landas ay may Rank at Accepted. Sa maikli, nasa RejectedAnswers ang dami ng pagtanggi. Sa malawak, nasa RejectedCompositeWords ito at nasa Places ang bilang ng digit.

Sa malawak na landas, hanapin ang pinakamaliit na k na may P = M^k ≥ N. Sa pagkakasunod na j = 0 hanggang k−1, kunin ang digit na (First−1+j·Step) mod M. Idagdag ang bawat digit na pinarami sa M^j sa panimulang 1. Itatakda nito ang w. Hindi inuulit ang pagkuha ng digit. Gamitin ang L = floor(P/N)·N. Tanging kapag tinanggap ang x saka tatawagin ang Get-Discovery13LumangModulo para sa 1+((x−1) mod N). Iisa na ang dating pormula at nananatili ang mga bantay ng oldFirstAnswerModuloRank.

## Patunay ng pagpapaikli

- **Natipid na gawain.** Kapag higit sa 4096 ang kailangang hakbang, tuwirang kunin ang unang tatanggapin. Ang mas maikli ay paisa-isang nilalakad sa parehong singsing.
- **Pagkakatumbas.** Kapag w ≤ L, walang tinanggihan. Kung w > L at pababa, ang w, w−1, …, L+1 ay eksaktong w−L na pagtanggi bago ang L. Kung pataas, ang w, w+1, …, P ay eksaktong P−w+1 na pagtanggi bago ang 1.
- **Mga hangganan.** Kasama ang L at L+1, pagbalik sa 1, 4096 at 4097 na hakbang, M−1, M, M+1, M², M²+1, M³, M³+1 at hanggang M^9+1.
- **Kaligtasan.** Dahil 1 ≤ N ≤ L ≤ P, iisang tuloy-tuloy na dulo ang tinatanggihan at wala itong tinatanggap na salita. BigInteger ang gamit sa bilang, timbang at ranggo. Hindi binabago ng 4096 ang sagot o saklaw.

## Ebidensiyang kailangan

Sa Windows PowerShell 5.1, patakbuhin ang tests/Patch14Ranggo.Tests.ps1 gamit ang -Talaan patch14-ranggo.csv. Itinatala ng bawat linya ang F, S, N, k, P, w, L, x, bilang ng pagtanggi at ranggo. Ang inaasahang SHA256 ng 160 linya sa ASCII na may CRLF ay 06e439ddfd60a6b4000c5781540c610166e9a86704939ca36165f6093660f5e4 mula sa hiwalay na pagkuwenta. May 146 paghahambing sa tuwirang orakulo at 14 na mahabang kaso na sinusuri sa distansiya at naunang salita. Kailangan ang 490 digit sa 130 malawak na kaso, 30 maikli, 90 lampas M², 13 pagtanggi sa bawat direksiyon, 15 bantay at 9 tunay na daloy.

Suriin ang limang landas mula sa ninunong PATCH13 at hiwalay ang orihinal nitong limang landas mula sa selyo ng Stage46. Patakbuhin pa rin ang PATCH13 sa bagong SHA. Hinihingi ang unang awtomatikong takbo, mga tala at ZIP na nakatali sa SHA, lahat ng dating pagsusuri at magkahiwalay na paghatol. Ang mga pagsusuri sa nakapirming ninuno ay nagpapatunay lamang sa naturang bersiyon. Hindi pa ito pagtanggap sa yugto 29. Pagkatapos lamang nito susuriin ang DISCOVERY15 ng yugto 30 tungkol sa negatibong hakbang.
