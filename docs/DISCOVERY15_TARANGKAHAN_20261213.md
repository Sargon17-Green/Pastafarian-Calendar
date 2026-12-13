# Yugto 30 · Ang nawawalang tanda sa tanong sa tarangkahan

PC-BRANCH-POWERSHELL-TAGALOG · 2026-12-13

## Pagtanggap ng naunang yugto

Sa [takbo 49104234465](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104234465) ng 976cc4e8f37f7e7268014aedd010339162c1ea46, napatunayan ang PATCH14 ng kanonikong yugto 29. Unang pagtatangka, 22 matagumpay, 4 nilaktawan, 26 ZIP, 74 CRC at 45 tinanggihang pagbabago sa ebidensiya. May 160 tugmang tuwirang kaso, 90 lampas M², 9 tunay na daloy, 15 bantay at 48 karagdagang lokal na kaso. Sa mga ninuno, pumasa ang 5027 sa Stage44 at tig-45187 sa Stage45 at Stage46. SHA256 ng YUGTO29_PATCH14_HATOL_20261213.zip ang f13b5b9a81fb446035e34c1d95e0a7872d5a6e7f6577aa51ba720d0482fe1950.

Ang selyadong DEVELOPMENT_STAGE.md ay tala ng kasaysayan ng sangay. Sa dating Stage30, may 96 pagsusuri sa distribusyon. Iba ang sinusukat dito ayon sa 06-implementation-prompt.md, mga seksiyon 10 at 11, at sa paglalarawan ng mga tarangkahan. Hindi binago ang mga nakaraang selyo o ang orakulo.

## Ang dating palagay

Inakala na sapat ang laki ng hakbang sapagkat maaaring gamitin ang magkaparehong agwat sa magkabilang panig ng pundasyon. Sa oldGateQuestionDay, idinadagdag ang laki sa araw ng pundasyon. Tinatawag ito ng Invoke-Discovery15Agwat matapos alisin ang tanda. Ginagamit ng tunay na daloy ang araw ng pundasyon bilang araw ng pagkukuwenta, ang araw ng tanong bilang pakay, ang mangkok 1, selyo 1 at 922 pagpipilian. Ang agwat ay 41 na dinagdagan ng piniling ranggo.

## Ang natuklasan

Sa F = −15055671 at n ≥ 1, sa hakbang na −n ay tinatanong ang F+n sa halip na ang F−n. Eksaktong 2n araw ang layo ng dalawang tanong. Ang agwat ay maaaring magbago ayon sa resulta ng pagkukuwenta. Ang sero ay ang mismong pundasyon at walang agwat.

| Hakbang | Araw na itinanong | Araw sa orakulo | Lumang agwat | Agwat sa orakulo |
|---:|---:|---:|---:|---:|
| +1 | −15055670 | −15055670 | 345 | 345 |
| −1 | −15055670 | −15055672 | 345 | 503 |
| +2 | −15055669 | −15055669 | 818 | 818 |
| −2 | −15055669 | −15055673 | 818 | 441 |

Sinukat ang apat na kaso sa nakahiwalay na Windows PowerShell 5.1.26100.9444 sa dalawang tawag sa tests/Discovery15Agwat.Tests.ps1, gamit ang -Laki 1 at -Laki 2. Bawat isa ay nagtapos sa 15 dahil sa iisang maling negatibong tanong at agwat. Bawat isa ay may isang tamang positibong kaso at tatlong bantay. Ang Get-NormPositiveGateGap at Get-NormNegativeGateGap sa oracle/NormativeCalendar.ps1 ang nagtakda ng mga inaasahang agwat. Hindi kinopya ang mga tungkuling ito sa produkto.

## Pagsusuri sa sangay

Sa takbo ng CI, gamitin ang buong pagsusulit na walang -Laki. Dapat eksakto ang apat na linya, dalawang tugma, dalawang paglihis sa araw at dalawang paglihis sa agwat. Kailangan ang tatlong bantay, 58 pagsulat at tig-isang pagtawag sa lumang tanong at PATCH12 sa bawat kaso. Itabi ang mismong kodigo 15 at ang mga sukat. Ang ibang kabiguan o hindi inaasahang tagumpay ay hindi katibayan ng tuklas. Hinihingi pa rin ang kumpletong pagsusuri ng mga naunang yugto, mga tala at ZIP sa iisang takbo bago tanggapin ang DISCOVERY15. Wala pang pagwawasto ng negatibong hakbang.
