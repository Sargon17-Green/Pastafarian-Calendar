# Pagkakasunod ng pagtanggi at pagpili sa PATCH13

PC-BRANCH-POWERSHELL-TAGALOG · 2026-12-12

## Saklaw ng naunang pagtanggap

Tinanggap ang limitadong pananaliksik na tinawag ng sangay na Stage46, DISCOVERY31, sa selyadong `6b76020e6e0010678a15bf31cc9a4f51ff2ba2f9`. Saklaw lamang nito ang apat na layo sa ikatlong banda ng mga hangganan ng taon. Walang idinagdag na bahagi ng petsa sa pagtanggap na ito.

- [G4](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48987703603) sa `0ea60fea8e75316eeec55a8481537c4d86587be6`. SHA256 ng resibo `ff2ece03761fdda8bd19bf8a72adcf134c1ef17ed911bc0dceb35e01ed8c22a7`.
- [Pinal na pagsusuri](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48989531672) sa selyadong SHA. Unang pagtatangka, 20 matagumpay, 4 nilaktawan. Nagtugma ang 24/24 ZIP sa sukat at SHA256 at pumasa ang 69/69 CRC. Sa Windows 5.1, pumasa ang 177 pagsusuri at 39+64 na pagtanggi. Hindi nagbago ang metadata sa dalawang pagpapatakbo ng Stage23. Pumasa ang 516 sa Stage37, 5027 sa Stage44 at tig-45187 sa Stage45 at Stage46.
- Trabaho `150684216836`, ZIP `16624320364`, 170051 byte, SHA256 `7749439d0ea28dbe23f2afb138b4c308f5e41ad5d30d8993f7392a85b2a411e7`. May 96+96 konteksto, 960 dulo, 480 parihaba, 67 bantay, 3840+3840 ranggo at 480+480 pagtanggi. Sa hiwalay na pagsusuri ng ebidensya, tinanggihan ang 54/54 binagong kaso.
- SHA256 ng `STAGE46_PINAL_NA_HATOL_20261212.zip` ay `5a1ad775799c4937442d3286e345a67048a3477a631203dd7b1a01aadd46d3c3`. Nakatali sa selyadong SHA ang orihinal na pitong landas at ang dating hatol. Ang anumang muling pagsusuri ng selyo ay dapat may hiwalay na pagkakakilanlan para sa bagong takbo at sa mismong selyo.

## Pagtutugma sa orihinal na pagkakasunod

Sa `06-implementation-prompt.md` §9, §10 at karugtong B §9, ang yugto 2n ay DISCOVERY n at ang 2n+1 ay PATCH n para sa 1 hanggang 26. Sundin din ang 54 at 55, saka ang pasya 8. Sa metadata ng selyadong pananaliksik, `CURRENT_PATCH=14` at `CURRENT_DISCOVERY=31`. Napanatili ang mga resulta ng sangay. Hindi sapat ang kanilang mga bilang para patunayan ang kanonikong DISCOVERY23 sa yugto 46 o upang simulan ang PATCH23.

Ang unang napatunayang paglihis na tinutugunan dito ay sa PATCH13 ng yugto 27. Mananatiling hiwalay ang mas maagang DISCOVERY13 at ang mga sumunod na yugto. Wala pang bagong pagtanggap para sa pagwawastong ito.

## Nasusukat na pagwawasto

Para sa M = 2^127 − 1, 1 ≤ N ≤ M, 1 ≤ x ≤ M at hakbang na ±1, tukuyin ang L = M − (M mod N). Kung x ≤ L, tanggapin agad ang x. Kung x > L at pababa, umusad nang x − L hanggang L. Kung pataas, umusad nang M − x + 1 hanggang 1. Sunod-sunod ang mga tinatanggihan sa dulo ng singsing. Katumbas nito ang paisa-isang pag-usad.

Tawagin nang minsan ang `oldFirstAnswerModuloRank` sa unang tinanggap na sagot. Matapos ang pagpili, kunin nang hiwalay ang dating ranggo para sa talaan. Iisang tunay na konteksto, 58 pagsulat at iisang pagtawag sa PATCH12 ang kailangan. Walang pagbabago sa orakulo o sa dating landas ng DISCOVERY13.

Sa nakahiwalay na Windows PowerShell 5.1.26100.9444, pinatunayan ang 30 input na Git blob. Parehong tama ang 56 ranggo sa dalawang kopya. Sa nauna, walang tawag sa lumang tungkulin sa 56 tuwirang kaso at napaaga ang tawag sa 3/3 tunay na daloy. Sa inayos, tama ang 56/56 tawag at 0/3 ang napaaga. May 20 pagtanggi, tig-10 sa bawat direksyon. Ang tatlong tunay na kaso ay pababa, sa mga layo na 0, 3 at 11 at mga selyong 1, 6 at 3. Ang bawat isa ay nagsisimula sa N+1 at unang tumatanggap sa N. Lumabas na 0 ang kodigo ng pagtatapos. SHA256 ng tala `b175d88ebb4e82560664ff4ee4a8a6d55596526610d6372af2ce547950ce50d7`.

## Pamantayan sa kasalukuyang SHA

1. Sa unang awtomatikong takbo sa sangay, tiyakin ang eksaktong ninuno, limang landas at tatlong Git blob. Gamitin ang Windows PowerShell 5.1. Dapat tumugma ang tuwirang tala at tatlong tunay na daloy sa bagong SHA. Kailangang tumugma ang SHA ng takbo, trabaho, tala at aktuwal na ZIP.
2. Kailangan ang kumpletong pagsusuri ng Windows kasama ang 4 dating pagkakaiba sa DISCOVERY13, 156 na matagumpay na pagsusuri ng Stage27, 56 tugmang ranggo, 20 pagtanggi, 4 pagwawasto at 3 tunay na kasaysayan. Dapat manatili ang mga pagsusuri ng Stage28 at 29, ang mahigpit na metadata, dalawang pagpapatakbo ng Stage23 at mga nakapirming pagsusuri ng Stage44 hanggang 46. Huwag ituring na pagsusuri sa bagong kodigo ang muling pagpapatakbo sa nakapirming SHA.
3. Pagkatapos lamang ng hiwalay na paghatol, beripikahin ang DISCOVERY14 sa 28. Saka suriin sa 29 ang pagpapasya sa N ≤ M, M < N ≤ M² at N > M². Ang saklaw ng umiiral na malawak na tungkulin ay hanggang M². Sa 30, kailangan ang DISCOVERY15 sa negatibong hakbang. Hiwalay na ebidensya ang dating pananaliksik tungkol sa distribusyon. Huwag laktawan o pagsamahin ang mga yugto.
