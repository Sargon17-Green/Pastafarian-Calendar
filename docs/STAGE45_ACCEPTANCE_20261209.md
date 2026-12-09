# Etapa 45 — aceitação do remendo 22

Data da adjudicação: 2026-12-09. Ramo: `Object-Pascal+Português`.

## Revisão testada

- SHA de código testado: `6c81d356564fabc4125a11329706e2e737dc0f95`
- Árvore: `612453c3e50899dbc0ce1a1f997dc044cdac87c3`
- Pai: `106abe859dc99a059e44ec17e37998fe1bb8e838`
- Estado do ramo no teste: HEAD igual ao SHA testado.
- Workflow: `Etapa 45 Object Pascal - remendo 22 para nomes distintos`
- Run: `48403299860` — `completed / success`
- Job: `148658604645` — `etapa45 / completed / success`
- [Execução Native](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48403299860)

## Artefacto e integridade

- Nome: `etapa45-provas`
- ID: `16333404207`
- Tamanho: 219.383 bytes
- SHA-256 do ZIP, confirmado por recálculo local: `da52a4a7d2db54a18925abe04f332ca6d38dcf75247bda6f54e55417826f1635`
- CRC: 16/16 membros, `unzip -t` sem erros.
- Todos os ficheiros cobertos pelos três manifestos foram verificados por `sha256sum -c`.

Manifestos:
- Etapa 43: `0651780b9f988bd965f2446b4a9a71b81b6d09ddc7a6fadea0258c36813333dd`
- Etapa 44: `b83bbd0f01ae33351ccdab91517eb71c9d1fdcd5501eb48d398468f76f1bc988`
- Etapa 45: `c282f9f65b83c4266ef7ca59ab7f7ef03cfd39934bcc76cef306b06d980a8b71`

TSV da Etapa 45: `fa384dc3984f6acb3416bb6674c6749c1d03ba85367af95774467c73543ebf27`.
Saída do oráculo: `5e1b1846758f69ac0140966e9340865545e9c58c4e8a1c323d55d39bb0462f33`.
Recibo de origem: HEAD `6c81d356564fabc4125a11329706e2e737dc0f95`, árvore `612453c3e50899dbc0ce1a1f997dc044cdac87c3`, pai `106abe859dc99a059e44ec17e37998fe1bb8e838`.

## Resultados Native e oráculos

- FPC 3.2.2, flags `-Cr -Co`, limite de memória virtual 2 GiB, compilação/execução até 120 s e oráculo até 30 s.
- Etapa 45: 6.181/6.181 posições; 10/10 entradas inválidas rejeitadas; 3/3 controlos do desvio; zero resultados inesperados.
- Decisão de retorno no conjunto amostrado: 0 retornos legados e 6.181 retornos distintos. A amostra contém 6.174 sequências legadas com repetição e 7 sequências legadas distintas mas na posição errada.
- O ramo de igualdade integral foi exercitado isoladamente com vetores iguais. O ramo distinto foi exercitado com diferença apenas no último índice e com comprimentos diferentes. Nenhuma igualdade integral ocorreu na matriz de posições reais; por isso, não se afirma que o retorno legado tenha ocorrido em produção.
- Regressão Etapa 43: 17.844/17.844; 8/8 rejeições; 4/4 extremos exteriores.
- Regressão Etapa 44: 6.181/6.181; 7/7 rejeições.
- Bloqueio do catálogo: `sha256sum -c CANONICAL_NAMES_LOCK.sha256` concluído com sucesso.
- A unidade `Stage45CutletNamesPatch.pas` compilou sem avisos próprios após inicialização explícita dos resultados. Permaneceram dois avisos preexistentes em `BigInt.pas` e dois avisos de conversão UTF-8 no probe; sem erros de compilação.

## Histórico de correção

A primeira execução, run `48402833632`, falhou apenas no controlo sintético porque o teste partilhava a referência de um vetor dinâmico Pascal. A cópia explícita foi introduzida no commit `106abe859dc99a059e44ec17e37998fe1bb8e838`; a limpeza de inicialização dos resultados ficou no SHA final testado. A execução falhada foi preservada e não é contabilizada como PASS.

## Decisão e limites

A Etapa 45 está aceite apenas no âmbito delimitado do remendo 22. O gerador legado e o catálogo congelado permanecem intactos. Não foi demonstrada integração do calendário completo. Não houve fusão, alteração de `main`, publicação, nem antecipação da Etapa 46.

A continuação exige uma definição explícita do contrato seguinte; não existe autorização para inventar a Etapa 46.
