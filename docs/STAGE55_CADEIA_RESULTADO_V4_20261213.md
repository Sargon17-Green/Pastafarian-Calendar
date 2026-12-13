# Etapa 55 — numeração verificada até ao ano −1

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638

Em 13 de dezembro de 2026 foi verificado o [contrato V4](STAGE55_CADEIA_V4_20261213.md). Candidato `c2606bae5fed719e0276ecbac3ad798d843f01e0`, árvore `bd9ab7ba25089c516d2fa368add87d1bda701253`, pai `dab0d613488f54925767d67eee3ac5c261f7f0bd`. Árvores de produção e testes intactas. Cinco recibos conferidos, incluindo a árvore de QA `b9631b638912df15e4c3c773c91df669d3aada1a`.

[Native 49106282877](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877) com cinco tarefas concluídas com sucesso e [catálogo 49106282902, tarefa 151055532535](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282902/job/151055532535) com sucesso, tentativa 1 no SHA testado. Conferidos os logs, os resumos e os metadados dos artefactos. O catálogo não gera ZIP.

## Provas

| Tarefa | Artefacto | Bytes | CRC | Entradas no manifesto | SHA256 do ZIP | SHA256 do manifesto |
|---|---|---:|---:|---:|---|---|
| [intervalos-v4-0](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/job/151055533000) | [16673510843](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/artifacts/16673510843) | 384880 | 1275 | 1274 | `e373c368932455cbba1def706d1dbc169e29f23792c3dd04a571896597c6c48d` | `572e35ea5de87f2acf449d31c35b4be7c253eeea132ac1ccb7c0be4538313729` |
| [intervalos-v4-1](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/job/151055532797) | [16673447453](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/artifacts/16673447453) | 382900 | 1268 | 1267 | `1d941baf1163af0a74a2b04fa2fb55fb4c12593197ceb175420a9bf2385ef99a` | `afe41df06776e3c9250823a40ecd51598dd3c593cc8817a75d96ac831938f6a0` |
| [intervalos-v4-2](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/job/151055532972) | [16673326766](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/artifacts/16673326766) | 382730 | 1268 | 1267 | `00b714ee2efb75ec696346d0b877304167d7bdd36ba9d88c69acdefd51cb0519` | `c3573e6de17a825a38f5335b091eb1a8d9a4fa7f68242c66a3fc5317f9582d52` |
| [intervalos-v4-3](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/job/151055532986) | [16673501514](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/artifacts/16673501514) | 383021 | 1268 | 1267 | `877d9b6df7787d5688fee39cdace3a84728546c7851e7a76e26c35ee84688718` | `833614900837a4410c55f7d832fb6b9c5793228d5f0b8ad7a9727d0ff0fac769` |
| [percurso-v4](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/job/151059240678) | [16673821123](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49106282877/artifacts/16673821123) | 1152116 | 1599 | 1598 | `8b75d693ef521f12b9e9fab081627080bae9cb19a4c91cb86b50fbd7974ce381` | `26d80b5d913c65472c2b3133123711bdd582743e09af43c66fa8d65efd42f9fd` |

Os cinco ZIP totalizam 2685647 bytes. Os SHA256 recalculados coincidem com os registos e a API. CRC e UTF-8 6678/6678. Os cinco manifestos principais cobrem 6673 ficheiros. Verificados também os manifestos internos e a igualdade entre os 1442 ficheiros de intervalos recebidos e os produzidos pelos quatro grupos. As cinco compilações FPC 3.2.2, -B -O2 -Cr -Co produziram o mesmo binário SHA256 `0d9ca34b0e8a7d95460dc4752f75839053b69b6832170d2b318e467da52000c1`. Os cinco avisos de texto da V3 desapareceram. Restam cinco avisos nas unidades anteriores.

| Procedimento | Processos | Segundos por processo | RSS máximo em KiB |
|---|---:|---:|---:|
| Intervalos de produção | 721 | 3,62–8,90 | 1196 |
| Intervalos independentes | 721 | 2,92–7,74 | 1068 |
| Trecho anual | 6 | 27,96–47,78 | 4368 |
| Fatia de posições | 40 | 0,78–10,57 | 4368 |
| Reconstituição final | 1 | 0,31 | 4368 |

Saída 0 e stderr vazio em 1489 processos medidos. Limites de 2 GiB, 120 s e 30 s cumpridos. São 46144 intervalos por via, incluindo 719 sobreposições. A cobertura distinta compreende 45425 índices de −45361 a +64, excluindo a fundação. O primeiro trecho voltou a testar as onze recusas de lote. Reconstrução desde o ano 5000 em cada processo anual, cinco sobreposições de escolhas completas. As 40 fatias contíguas de referência cobriram as 5002 posições em 30211 candidatos. Todos os 1026 registos anuais da V3 coincidiram byte a byte. As provas de seleção foram executadas em Pascal. A conferência suplementar de ficheiros e ligações entre TSV foi externa. SHA256 de final.tsv `00ddc0b60002cc26ccd4f61eadd20513ebd2864197f00951b77fc4959df8bbe5`.

| Passo | Ano | Índices de portão | Abertura excluída | Fecho incluído | Dias | Posição |
|---:|---:|---|---:|---:|---:|---:|
| 4999 | 1 | −42477 a −42467 | −36378305 | −36373688 | 4617 | 5 de 6 |
| 5000 | 0 | −42487 a −42477 | −36383648 | −36378305 | 5343 | 5 de 6 |
| 5001 | −1 | −42495 a −42487 | −36387501 | −36383648 | 3853 | 3 de 7 |

O resultado comprova a numeração para C=F. A prova de datas públicas dos casos 45–47 exige ainda construção, leitura e comparação independente dos cinco campos. A abertura do ano −1 pertence ao ano −2 e fica fora deste orçamento. Prosseguir com a extensão em QA, preservando a compilação habitual. A campanha não decide a aceitação de toda a etapa nem a decisão 8. Sem fusão, main ou publicação.
