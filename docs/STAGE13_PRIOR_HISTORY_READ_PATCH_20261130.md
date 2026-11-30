# Stage13 / PATCH06 — leitor de histórico anterior

Stage12 foi aceite no SHA `eb72c74337940822b550d9d48e5908261c8555db`, árvore `b64122b5d657812ff2ca3b58a5885cf3c69c1be6`: Run 46496494790 / Job 142122691931, artefacto 15413812901, SHA-256 `1388e2d4974b7bc246bbac444380889128c1c8bf89db846f77967e95f199b05d`. O Native FPC 3.2.2 terminou com exit 1 esperado, stderr vazio; a regeneração Python independente confirmou 19.872 linhas únicas em 144 pares, 432 valores seeded RED, 19.440 MATCH e zero inesperados. As sete regressões automáticas Stage01/02/03/05/07/09/11 e Names Lock terminaram com sucesso no mesmo SHA; ver registo de aceitação em `DEVELOPMENT_STAGE.md`.

## Causa observada

Para `P = I - Back = 0`, o seed Stage12 redirecionava deliberadamente `P` para `-1`. Como `THiddenDropHistory` usa índices `-6..0`, o índice 0 é H1 e o índice -1 é H2. O leitor devolvia H2 em vez de H1 exatamente nas 432 fronteiras previstas. Não se trata de uma alegação de defeito histórico.

## Alteração de produção

Remover somente o redirecionamento `if P = 0 then P := -1`. Manter a validação de I/Back, o mapeamento dos índices negativos, a leitura da história visível para P positivo e toda a geração `HiddenDropHistory` inalterados. O leitor normativo usa `Hidden[0]` quando P=0.

O comportamento seeded anterior fica isolado exclusivamente em `test/Stage13SeededLegacy.pas`; não existe função legacy em produção.

## Contrato mensurável

- Corpus congelado: 12×12 pares ordenados, 46 posições e Back=1,3,7; total 19.872 leituras.
- Oracle: inteiros arbitrários Python de `docs/stage12_prior_history_oracle.py`; a saída esperada é regenerada e comparada integralmente.
- Produção: 19.872/19.872 valores normativos exatos, zero divergências.
- Legacy de teste: 432 diferenças seeded RED exatamente quando P=0; 19.440 MATCH; zero inesperados.
- Chaves ordenadas únicas: 19.872; pares: 144.
- Coordenadas inválidas I=0, I=47 e Back=2 devem ser rejeitadas pelos dois leitores.
- Native: FPC 3.2.2, exit 0, stderr vazio; מגבלת זיכרון ו־timeouts נשארים מוגבלים.

## שער קבלה

נדרשים SHA מדויק של המקור והעץ, לוג קומפילציה והרצה, פלטי production/legacy, אורקל Python עצמאי, CRC/SHA-256/UTF-8 ומניפסט פנימי של הארכיון; בנוסף כל רגרסיות Stage01/02/03/05/07/09/11 ו־Names Lock על אותו SHA. אין קבלת Stage13 על סמך קומפילציה בלבד. אין Stage14 לפני קבלת השערים, ואין main/merge/release.
