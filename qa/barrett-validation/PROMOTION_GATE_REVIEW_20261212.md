# Revizyon pòtay pwomosyon Barrett — QA siplemantè 2026-12-12

**SUPPLEMENTAL_CONTRACT_QA_PASS; P02 pwodiksyon NOT_ACCEPTED.** Desizyon pwopriyetè 11/12 pèmèt QA nouvo, san replay kanpay fini ni chanjman pwodiksyon. Egzekisyon sèlman nan sandbox Linux, pa sou de òdinatè itilizatè a ni CI.

## Idantite, limit ak rezilta

- A: cc31044a71c63703af5e65dfeebcb8898e351f04. B: 20a18e0b327e88e81f2a392cde872dc7f599235f. 394/395 Git blob verifye anvan/apre. Lua 5.3.6 egzak SHA256 fbad3fa661bdc5d8d2c71250ecb4689a398d9515d2059554db3bf4ccabfdcd92.
- De pwosesis Lua (yon pa bò), CPU 110 s, wall 120 s, AS 768 MiB, FSIZE 16 MiB pa pwosesis; cgroup 4 GiB, 2.441691629 s tout kanpay. Tan sa a pa yon benchmark.
- Chak bò 492 modulo/divmod/API, 24 antre malfòme, 120 chwa PATCH13 (60 chak direksyon). 636/636 pa bò; 1272/1272 ansanm. API: arity, metatable, tablo chif apa, kanonisite, operatè %, mutasyon rezilta pa chanje antre. PATCH13: 60 ka rejè, 16 ka plis pase 2^64 rejè, 8 ka N=M pa bò; rank, limit, premye akseptasyon, kantite rejè/endèks, prèv skip, rank legacy ak commit token egzak.
- 637 liy pa bò, 72459 bytes pa stdout, A/B/oracle byte-idantik SHA256 555dfea3d77936f453771563e1b716e726d7f9ba909c2fbc4d92b340fb02a100. Exit0, stderr vid, zewo timeout. Odit separe 2436 chan nimerik pa bò, 4872 total; idantite divizyon ak premye akseptasyon reverifye; readback odit ak envantè pase san nouvo Native.
- Corpus modulo eskli valè/divizè egzak 9+96 tès Barrett dirèk yo, 4 fallback dirèk ak 2 seri 512 fallback benchmark yo. Pa gen reklamasyon tout ka PATCH13/erè yo pa janm parèt nan okenn tès istorik.

## Prèv matematik ak limit kontra

b=10^7, k=6, M=2^127−1; b^5<=M<b^6. mu=floor(b^12/M)=5877471754111437539843682686111228389127872458; R=b^7. Pou 0<=x<b^12, q=floor(x/M), q1=floor(x/b^5), q3=floor(q1*mu/b^7). Q1*mu/b^7<=x/M epi >x/M−2, kidonk q−2<=q3<=q; 0<=x−q3*M<3M<R. Rezidi modulo R ak yon adisyon si negatif epi omwen zewo, maksimòm de soustraksyon M bay rezidi egzak. Bound entèmedyè miltiplikasyon limb b^2−1=99999999999999<2^63−1. Konstan ak inequalities verifye nan Python. Sa pa pwouve tout kalandriye a.

Lè N=M, dispatch pa valè kapab itilize fast path la nan chwa tou; desizyon 12 mande menm rezilta deterministik ak kantite rejè, ki matche nan 8 ka pa bò. Pa reklame inifòmite pwobabilistik. Ansyen BigInt.mod te rele fonksyon piblik BigInt.divmodFloor; fallback kandida a rele fonksyon prive a. Pa gen reklamasyon ekivalans pou ranplasman dinamik ekstèn fonksyon sa a.

## Revizyon pwomosyon ak travay ki rete

Baz travay A ak branch sous 02c0489360fcdd7f3060652ef870c2dbaffb2c0d gen menm bigint blob fcff58bcaaf8bb3f205e7a9c624a51069c0e5a5d. B gen sèlman yon commit devan A, de chemen src/bigint.lua ak test/barrett_mod_tests.lua. Men branch sous -> B gen 10 commit ak 7 chemen, enkli P01/postStir12; merge tout kandida a pa akseptab pou Barrett sèlman. Pa gen pwomosyon san prèv ak desizyon sibstantif ki koresponn.

Regresyon orijinal 34/37, 3 NOT_PASS rete; scope istorik 77/77, aktyèl 74/77 chak bò. Benchmark 48/48 papòt pase, otorizasyon konsome; pa relanse.

Envantè estatik: 315 fichye Lua nan test/, 38 non nan regresyon/tès dirèk deja egzekite, 277 fichye rete pou klasifikasyon (pa 277 tès endepandan). 59 modil src, 57 rive nan bigint pa require literal, 233 fichye test gen depandans literal sa a. Flag yo pa disjwen: 140 LEAF_CANDIDATE_REVIEW, 55 STAGE_AGGREGATE_REVIEW, 52 DYNAMIC_OR_TRANSITIVE_RUNNER_REVIEW, 62 FILE_IO_REVIEW, 34 EXPECTED_RED_OR_AUDIT, 19 SPECIALIZED_RESOURCE_OR_REAL_CORPUS_REVIEW, 1 generator, 1 fixture. Require literal pa rezoud tout depandans dinamik.

NEXT: klasifye travay ki rete a, izole tès fèy inik ak prèv istorik ki mande snapshot egzak; prepare matriks limite san replay, avèk oracle ak resous; trete pòtay pwodwi apa. Pa mande apwobasyon pou QA woutin dapre desizyon 11. P02 NOT_ACCEPTED; pa gen CI, Soak, P03, FullDate, main, merge oswa release.

## Prèv

Achiv PC_LUA_BARRETT_SUPPLEMENTAL_CONTRACT_QA_20261212.zip 76821 bytes SHA256 cb77f2b661d314b8401c761a6237986dc17ccb18246d229e0550b6e6edb6e28c; 17/17 antre CRC, 16/16 manifest; kopi Drive prive verifie pa SHA256. Premye transfè pa t jwenn fichye paske chemen absoli te mal; chemen kòrèk jwenn epi menm okte yo telechaje/verifiye. Pa gen replay.

qa_contract.lua SHA256 1126b4b2725928dd3ac5c25f5b4c52e44e0707fa5af0708b0fc1d2c0e6570a9c; run_contract_qa.py SHA256 959044e3e6d7f75eefc46cbd81abf3cbd6d337cc4d3addc693631eeeda247fed; independent_output_audit.py SHA256 6f71b859145563561e4dca7fff4466829889d2fdbeabb86102af80360781d037; inventory_literal_imports.py SHA256 20eb74c41fa5094de611436f1661db9eeafa4bc108162c437f06968a1eb82c6e; coverage_inventory.json SHA256 3eed1cd1ddbdaa524f1a421cca9783f1489c8541d9e789ba2a274c8ce1559761. Receipt SHA256 bc64ab8f5871d123fabc60d3e0bb31daf9dbea0b98edb396866ea1dc0d9bb96e; independent_audit.json SHA256 dbca2bc4cb2754837f812f4c439bd712619f7ca0f5d3cd512a5f020372527c7c. Kourè kanpay fini: pa relanse. Odit/envantè read-only repwodiktib.
