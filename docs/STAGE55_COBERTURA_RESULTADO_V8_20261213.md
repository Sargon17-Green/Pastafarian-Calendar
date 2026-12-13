# Etapa 55 — uma escolha real no teto de 5778 dias

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED

O [ensaio V8](STAGE55_COBERTURA_V8_20261213.md) passou em 13 de dezembro de 2026. SHA edd1ba87c201cc58dc60f7a9e4529684abe638ab, árvore 3e4337a46e95910b2416579dbf0bdc0f1ba5c8d2, pai c1ee218120529ffcb0f28450fc420928b08f4897. Conferidos os recibos, os registos de [Native 49110481347, tarefa 151068843306](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49110481347/job/151068843306) e do [catálogo 49110481281, tarefa 151068842597](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49110481281/job/151068842597). Ambos com sucesso, tentativa 1. O catálogo não gera ZIP.

[Artefacto 16674333147](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49110481347/artifacts/16674333147) e [cópia de prova](../qa/etapa55/provas/cobertura-v8.zip). 2560 bytes, SHA256 recalculado 5a742a50c434468a9c3b8f4d863fef7d3f0fa8dcb29e0a40451598b57ff8449b igual ao registo e à API, CRC 9/9 e manifesto 8/8, SHA256 67598d22388ec08a043c3c10a3fb69ec4fb33b0b865acb3e8826ca45e14acaa1. TSV SHA256 2cc743c66971509ac8ea8d46e9f92df4caf8dc35f530700cef2957532da16928. FPC 3.2.2 -B -O2 -Cr -Co, três avisos antigos. Verificação em Pascal com 2 GiB e 30 s, saída zero, stderr vazio, 0,51 s e 6400 KiB.

Todas as linhas anuais produzidas pelo seletor com os fluxos da V6 coincidiram com a V4, incluindo a ordem integral dos candidatos. Cálculo da fundação.

| Conjunto | Total | Dias mínimos | Dias máximos | Com 252 dias | Com 5778 dias | Pelo menos 17 intervalos | Máximo de intervalos |
|---|---:|---:|---:|---:|---:|---:|---:|
| Candidaturas | 30211 | 1044 | 5778 | 0 | 8 | 31 | 19 |
| Escolhas | 5002 | 1303 | 5778 | 0 | 1 | 2 | 18 |

O ano 472 tem 5778 dias entre os portões −38500 e −38491, dias (−34381727, −34375949]. Os anos 1179 e 1116 têm 18 e 17 intervalos. Só estes dois admitem 17 costeletas entre as escolhas medidas. Esta condição necessária não garante a seleção de 17. Nenhuma candidatura tinha 252 dias. Dado o mínimo de seis intervalos com pelo menos 42 dias, são necessários exatamente seis intervalos consecutivos de 42 dias. A campanha não decide a existência universal desse caso.

| Ano com estrutura comprovada | Dias | Costeletas | Meses escolhidos | Meses admissíveis | Comprimentos observados | Meses com 123 dias |
|---:|---:|---:|---:|---|---|---:|
| 5000 | 4244 | 6 | 45 | 35 a 47 | 25 a 122 | 0 |
| 1 | 4617 | 7 | 38 | 38 a 47 | 115 a 123 | 16 |
| 0 | 5343 | 6 | 47 | 44 a 47 | 86 a 123 | 2 |
| −1 | 3853 | 6 | 44 | 32 a 47 | 8 a 122 | 0 |

Nenhuma destas estruturas tem um mês de quatro dias. A V8 não acrescentou consultas públicas. O ensaio seguinte deve construir e inverter os anos 472, 1179 e 1116, sem impor contagens ou posições não selecionadas. A V8 não resolve as [restantes reservas](STAGE55_AUDITORIA_20261212.md). Sem fusão, main, publicação ou decisão 8.
