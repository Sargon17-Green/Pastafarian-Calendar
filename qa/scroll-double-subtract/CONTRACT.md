# Kontra QA — rès pa doubman ak soustraksyon desandan

> **Mizajou 13 desanm 2026.** [Odit aktyèl la](ODIT_P02_20261213.md) konfime tèks orijinal la, distenge antre negatif ak soustraksyon epi esplike poukisa limit 16 MiB ansyen egzekisyon an poko verifye. Nou konsève rapò ki te la anvan an anba a.

## Sous ak limit lekti

Checkpoint aktyèl branch lan dekri pwosedi Sizyèm Tablo a kòm konstriksyon miltip \(M,2M,4M,\ldots\), epi soustraksyon yo soti nan pi gwo miltip pou rive nan pi piti a. Paj Blogspot angle ak paj orijinal la pa t aksesib nan zouti lekti ki disponib yo pandan odit sa a. Se poutèt sa dokiman sa a pa pretann li te verifye mo-pa-mo tèks Woulo a; li formalize sèlman règ ki deja transkri nan checkpoint la.

Règ siy ki anba a se adaptasyon QA pou matche ak kontra aktyèl \`BigInt.mod\` la. Li pa prezante kòm yon fraz ki soti nan Woulo a.

## Antre

- \(x\): yon antye BigInt, pozitif, zewo oswa negatif.
- \(m\): yon antye BigInt estrikteman pozitif.
- Pou SAVE pwodiksyon aktyèl la, \(m=M=2^{127}-1\), sa vle di \`170141183460469231731687303715884105727\`.

Divizè zewo oswa negatif dwe rejte anvan kalkil.

## Pwosedi rès la

1. Mete \(a=|x|\).
2. Kòmanse avèk \(p=m\). Pandan \(p\le a\), anrejistre \(p\), apre sa mete \(p=2p\).
3. Mete \(r=a\).
4. Pran miltip yo nan lòd desandan. Pou chak \(p\), si \(r\ge p\), fè \(r:=r-p\); sinon kite \(r\) san chanjman.
5. Apre etap sa yo, \(r_a\) dwe satisfè \(0\le r_a<m\).
6. Pou matche ak rès Eklidyen \`BigInt.mod\` la: si \(x<0\) epi \(r_a\ne0\), mete \(r=m-r_a\); sinon \(r=r_a\).

Pou \(x\ge0\), pa gen koreksyon siy. Pou \(x<0\), koreksyon an pa fèt lè \(|x|\) se yon miltip egzak \(m\).

## Diferans ant rès òdinè ak SAVE

Rès òdinè a se \(R(x,m)=r\), kote \(0\le r<m\).

SAVE aktyèl la gen règ apa:

\[
SAVE(x,m)=
\begin{cases}
m,&R(x,m)=0\\
R(x,m),&R(x,m)>0
\end{cases}
\]

Kidonk \(SAVE(0,M)=M\), menm jan ak \(SAVE(kM,M)=M\) pou nenpòt antye \(k\). Sa pa vle di rès òdinè a egal \(M\); rès òdinè a rete zewo.

## Tras pwosedi

Fonksyon QA a retounen:
- antre ak divizè desimal;
- siy antre a ak valè absoli a;
- tout miltip ki te konstwi yo, an lòd monte;
- premye miltip ki depase valè absoli a;
- chak etap soustraksyon an lòd desandan, avèk miltip, rès anvan, desizyon pran/oswa sote, ak rès apre;
- rès absoli, koreksyon siy, rès Eklidyen;
- pou SAVE, si koreksyon zewo-a-\(M\) te fèt.

Tras la dwe pèmèt yon verifikatè rekonstwi chak tranzisyon san rele fonksyon rès la ankò.

## Oracle ak kritè

- Oracle Python: operatè antye natif \`x % m\`, ki bay rès Eklidyen pou \(m>0\).
- Oracle Lua ki deja egziste: \`BigInt.mod(x,m)\`, ki sèvi ak divizyon pa chif ak rechèch binè; li pa itilize pwosedi doubman/soustraksyon sa a.
- SAVE konpare ak \`LegacySave.oldRemainder\` ak \`SavePatch.savePatch\`.
- Konpòtman tranzaksyon PATCH 01 ak chèn repons PATCH 13 verifye sou modil pwodiksyon ki deja egziste yo, san chanje yo.

Kondisyon pou chak ka:
1. \(0\le R<m\), epi \(R=x\bmod m\).
2. Miltip yo kòmanse ak \(m\), chak pwochen se egzakteman de fwa anvan an, epi pwochen miltip la depase \(|x|\).
3. Chak soustraksyon fèt sèlman lè rès aktyèl la omwen egal miltip la.
4. Rès la pa janm ogmante pandan pasaj desandan an.
5. Siy negatif la bay menm rès ak oracle Eklidyen an.
6. SAVE retounen \(m\) sèlman lè rès òdinè a zewo.
7. Pa gen mutasyon sou antre oswa divizè ki te pase yo.

## Limit ak sa ki pa otorize

- Modil la rete anba \`qa/\`; li pa antre nan \`src/\` epi li pa chanje \`LegacySave\`, \`SavePatch\`, \`ShortChoicePatch\` oswa PATCH 13.
- Pa gen entegrasyon pwodiksyon, CI, Soak, Native konvètisè, fizyon, chanjman \`main\` oswa piblikasyon.
- Yon PASS modèl Python pa yon PASS Lua, Native, etap konplè oswa akseptasyon P02.
- Metòd la estoke lis miltip yo: kantite nivo yo \(O(\log_2(|x|/m)+1)\), epi memwa tras la ogmante ak kantite nivo ak gwosè BigInt yo.
