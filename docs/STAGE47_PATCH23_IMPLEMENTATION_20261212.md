# Etapa 47 — implementação delimitada
PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE
BASE_HEAD=01f4a149a0bb08f1a97d7fb064aa0e64e362d637
STAGE47_ACCEPTANCE=NOT_ACCEPTED

Nova unidade TVirtualLegacyList independente da lista materializada. Para cada perfil, usa DP de janela sobre incrementos 0..119 ou a reflexão 123-x, escolhendo a menor soma residual; a ordem de seleção continua crescente nos valores originais. Limite matemático de 134256 registos DP (48×2797), sem materializar a família. Count devolve cópia BigInt; itemAt1 valida rank antes de alocar o vetor e devolve vetor novo. A unidade histórica, BigInt e catálogo permanecem intactos. Não se converte rank grande em inteiro fixo.

Matriz: 228 perfis, 7047 itens pequenos, três ranks por cada um dos 138 grandes, mais 2^64+1 sempre que válido. 684 rejeições de rank (zero, negativo, count+1); 10 perfis inválidos. Consultas repetidas, isolamento de resultados e de count, proteção histórica preservada. Oráculo Python de inclusão-exclusão cumulativa e rank inverso, independente da DP e enumeração histórica de produção. FPC 3.2.2 -Cr -Co; AS 2 GiB, 120s por compilação e execução, 30s por oráculo; medição real de RSS e pico de células. Regressões 43–46 e catálogo no mesmo SHA. Nenhum resultado Native reivindicado antes da adjudicação de run/job/artefacto/manifestos.
