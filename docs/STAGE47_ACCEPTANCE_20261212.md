# Etapa 47 — aceitação delimitada do remendo 23

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE
STAGE47_ACCEPTANCE=ACEITE_EM_AMBITO_DELIMITADO
TESTED_SHA=4199a57f7b0dcbd07676fdc66ccc96271986740b
TESTED_TREE=707e18096cd92251b16dc51f09e15f5fd152b5aa
PARENT_SHA=01f4a149a0bb08f1a97d7fb064aa0e64e362d637

## Execução e prova verificadas

- Native 48977836516, job 150643325842, tentativa 1, conclusão SUCCESS, SHA exato. FPC 3.2.2, -Cr -Co, AS 2097152 KiB, limites 120s/120s/30s. Tempo real da sonda 2,40 s; RSS máximo 9064 KiB; saída 0, stderr vazio; dois avisos antigos em BigInt.pas. Catálogo 48977836418 SUCCESS.
- Artefacto 16617159958, 339546 bytes. SHA256 recalculado: a12338620fe660d770f04172b6dccae732f297f16e9a6c7fb4cf7c519a32e2d6, igual ao log e metadados. CRC 32/32, UTF-8 estrito de todos os membros, cinco manifestos completos (27 entradas). Recibo SHA/árvore/pai verificado.
- TSV etapa47: 8034 linhas, SHA256 7da1b763153be2b778726c46e3d1a9666f9c5f4f626f0c45146e6521f2e5403e. Manifesto etapa47 SHA256 fdccdad7d73ee4f8506ea078908888e89ce119b140116684707fa0faeba4fe23.
- 228/228 contagens, 90 famílias pequenas e 7047/7047 posições idênticas ao materializador; 138 famílias grandes mantêm recusa sem linhas históricas; 520 posições virtuais grandes, 106 ranks explícitos acima de UInt64; 684/684 recusas de rank e 10/10 perfis inválidos. Pico observado 99636 células DP de limite 134256. Repetição e independência dos resultados verificadas pela sonda.
- Auditoria adicional local dos bytes do TSV: 228 contagens por duas fórmulas (convolução integral e inclusão-exclusão), 7567 ranks inversos por somas cumulativas de sufixos, todas as 7047 posições confrontadas com TSV da lista histórica da regressão 46, 520 grandes e 106 acima de UInt64, sem divergências. Isto não constitui nova execução Native.
- Regressões exigidas: etapa43 17844/17844, etapas44/45 6181/6181 cada, etapa46 228/228 perfis, 7047/7047 itens, 138 recusas, 10 inválidos, 127 limites inferiores >2 GiB; zero inesperados no âmbito. Fonte histórica e catálogo intactos; diff do SHA-base: seis caminhos, única nova unidade de produção.

## Execuções paralelas

Além da execução específica, as execuções automáticas 48977836418, 48977836423, 48977836434, 48977836444, 48977836453, 48977836459, 48977836463, 48977836475 e 48977836492 reportaram SUCCESS. A execução paralela 48977836433/job150643325698 falhou antes de compilar (apt-get update, packages.microsoft.com HTTP403, saída100); teste não executado e artefacto ausente. Não é prova de regressão nem de aprovação da etapa9 neste SHA. Uma repetição específica foi autorizada porque os outros jobs instalaram o compilador; job150644279907 pendente na consulta. Não houve repetição da etapa47. A aceitação é exclusivamente das portas da etapa47, não uma alegação de CI global verde.

Pasta Pending_User_Execution consultada integralmente: 22 ficheiros, uma página, nenhuma subpasta, nenhum pacote etapa47. Único pacote identificado Object Pascal etapa15 id16oPWrUVoSbnV87RRR1D8jn4kK3l5uJby preservado (não há prova de substituição). Nenhuma eliminação.

Etapa47 aceite no âmbito delimitado. LAST_COMPLETED_STAGE=47. Sem integração completa, main, fusão ou publicação. Prosseguir à descoberta24 (etapa48) conforme decisão 13, mantendo separação de etapas.
