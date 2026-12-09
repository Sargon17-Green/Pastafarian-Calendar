# Stage 2 — Weave lexikografiala rango e desrango, K=45

Projekto: PC-BRANCH-LOGO-IDO (Logo+Ido)  
Brancho: `qa/logo-ido-stage2-final-date-audit-20261205`  
Bazo: `4a010652d189c6a93293db0761e2f1f28bd49290`  
Skopo: QA izolita. Nula chanjo di `src/`, `test/`, kanonika brancho, `main`, merge, release od acepto di Stage 2.

## Matematika kontrato

La eniro esas vektoro `v=[v_0,...,v_(K-1)]`, kun `1<=K<=47` e `1<=v_i<=123`. La vorto `w` havas `S=sum(v_i)` simboli de etiketi `0..K-1`. Etiketo `i` aparas exakte `v_i` foye. La unesma aparo di etiketi kreskas strikte, e la lasta aparo anke kreskas strikte. La lexikografiala ordino esas la ordinara ordino sur la numerala etiketi. Rango esas un-bazita, en BI kanonikala formo.

La QA-kandidato `qa.wx.dual`, `qa.wx.rank` e `qa.wx.unrank` devas satisfacar:
- `rank(unrank(q))=q` por omna valida rango;
- `unrank(rank(w))=w` por omna valida vorto;
- `rank` e `unrank` devas rejetar vorti, vektori e rangoj ekster la kontrato per `[]`;
- la kandidato ne povas vokar la normativa oraklo.

## Fiksita reala ankro

La vektoro de la aceptita month-geometry ankro esas:

`[115,108,119,109,106,81,115,114,117,120,98,52,81,97,121,97,115,96,107,61,106,115,119,39,84,103,115,107,55,119,97,50,122,110,81,54,101,83,88,40,25,77,98,122,105]`

`K=45`, `S=4244`. La independanta host-oraklo kalkulas la tota nombro, la interna rango `q`, la rango `q+1`, e la du korespondanta vorti. La vorto por `q) komencas per `[0,0]` e uzas la lexikografiale maxima valida suffixo; la vorto por `q+1` komencas per `[0,1]` e uzas la lexikografiale minima valida suffixo.

## Independanta oraklo e Native kontrolado

La host-oraklo esas JavaScript BigInt, kun aparta residual-DP-nombro e literala enumerado por mikra vektori. La fiksita host-kontrolo devas raportar 56 vektori, 285 vorti e 738 aserti. La reala ankro devas raportar `K=45`, `S=4244`, tota nombro de 6765 decimal-cifri, interna rango de 6763 decimal-cifri, e korekta partiso inter `q` e `q+1`.

La Native driver devas uzar UCBLogo 6.2.5, upstream SHA `a0215433f07384e4c42fe247525867f11e6f32f7`, kun 2 GiB virtuala memor-limito e 2400-sekunda timeout. Ol devas komparar:
1. omna 738 mikra aserti por la 56 vektori;
2. la tota nombro por la reala K45 ankro;
3. `rank(w_q)=q` e `rank(w_(q+1))=q+1`;
4. `unrank(q)=w_q` e `unrank(q+1)=w_(q+1)`;
5. malvalida vektori e rangoj.

La Native log devas montrar fazo-marki por COUNT, RANK_Q, RANK_Q1, UNRANK_Q e UNRANK_Q1, plus la fina nombro di aserti e `WX_NATIVE_PASIS`. Timeout, mankanta fazo-marko, nevalida ekiro-kodo, diferenco, od altra eroro ne esas PASS.

## BI-multipliko e limiti

La QA Native-exekuto povas importar nur la reversibele substitucita `bi.mag.mul` de la jam adjudikita artifakto dil run `48255524949`, kun artifakto SHA-256 `8e5376daa2b53b0f7dbc174acfdd55d449c1223a964b8d9c57a84aa43430ec5e`. La originala `src/exact_integer.logo` restas senchanja e devas konservar blob `f2c1a8aa5822423402cd5825255891183f0fc83c`. La overlay uzas maximume 70,000,000 termi; la akumulilo-limito `6999300070009999` restas sub (2^{53}). La antaŭa Native kontrolo 97/97 multipliko, 97/97 adicio e split-boundary PASS; to ne pruvas K45.

La workflow devas kontrolar la antecedanta runo, la artifakto-digest, ZIP-CRC, interna SHA256-manifesto, fonto-SHA e UCBLogo-SHA ante uzo dil overlay. Konservar raw host/Native/resource logi, exit-kod, fonto-blob-listo e kompleta manifesto.

## Stato

QA_GATE_PENDING. Nula production chanjo. Nula kanonika chanjo. Nula Stage 2 acepto. La sequanta integrala tasko, pos la Native subpordego, esas la reala ASK(3,32) integration; pose la nomi, cutlets e la kompleta Appendix-A kalendara quinteto.
