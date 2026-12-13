# Etapa 55 — verificação da cadeia até ao ano 3975

PROJECT_ID=PC-BRANCH-OBJECT-PASCAL-PORTUGUESE  
ULTIMA_ETAPA_ACEITE=54  
ETAPA55=NOT_ACCEPTED  
BASE_PRODUCAO=d9e5399bf33aa47c57c3fd57eb9e523169e01638

Em 13 de dezembro de 2026 confirmei o [contrato da V3](STAGE55_CADEIA_V3_20261213.md). O candidato `1c2906ed09f38d670c31913e58efed156cfcf6c7` acrescentou apenas seis ficheiros de QA, fluxo e documentação. A árvore `184351d8aebaf6b80d4fd664eedf58affeafb7db`, o pai `3603bd0c82a1412b3461d3d38cdac920364f0b11`, as árvores de src e test, o ramo e a execução conferem com o recibo. Produção e catálogo intactos.

- [Native 49104999942, tarefa 151051480562](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104999942/job/151051480562) e [catálogo 49104999803, tarefa 151051479777](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104999803/job/151051479777), ambos com sucesso na tentativa 1, registos consultados no SHA exato. O catálogo não produz ZIP.
- [ZIP 16672797970](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/49104999942/artifacts/16672797970), 377483 bytes, SHA256 recalculado `74901c45176d55e728d6f5fb72011750cf2d668c1b9a51725bbe4a4c7ebf3976`, igual ao log e à API. CRC e UTF-8 1083/1083. Manifesto 1082/1082, SHA256 `bd9b0109c90e30fbad5a34bebcd75a731f31237ceb616d17be875b99471ac281`. Conferidos os 149 manifestos de lote, as 298 entradas de fontes e o resumo das escolhas. SHA256 de anos.tsv com 1028 linhas `15847928512d3918cd862c1cae73fe44df0bbfab6f97a754304b4a7dd8ec98c1`.
- FPC 3.2.2, -B -O2 -Cr -Co, cinco avisos preexistentes e cinco de conversão implícita nas mensagens do novo verificador. A V4 deve corrigir estes diagnósticos sem alterar o cálculo. Teto de 2 GiB e limites individuais de 120 s e 30 s para oráculo. Saída 0 e stderr vazio em todos os 308 processos medidos.

| Processo | Quantidade | Tempo real por processo (s) | RSS máximo (KiB) |
|---|---:|---:|---:|
| Produzir 64 intervalos | 149 | 4,78–8,74 | 1196 |
| Recalcular 64 intervalos | 149 | 4,13–7,62 | 1068 |
| Coordenar | 1 | 77,40 | 1964 |
| Auditar até 128 escolhas | 9 | 0,27–15,28 | 2604 |

149 pares de lotes iguais, 9536 valores em cada via, 147 sobreposições, 9389 índices distintos e 9390 portões com origem. Confirmadas 11 recusas de lote, sete de escolha e duas de percurso. As nove fatias cobrem exatamente as 1026 posições, incluindo a âncora. A verificação suplementar dos ficheiros reconstruiu os portões a partir dos intervalos e enumerou os pares por índices, ordenando por duração e abertura. As 1026 famílias e os 6327 candidatos coincidiram integralmente. O cálculo do molho e a verificação independente das posições foram realizados em Pascal. A conferência suplementar do ZIP e dos TSV usou Python, sem interferir na execução.

| Passo | Ano | Índices | Abertura | Fecho | Posição e total |
|---:|---:|---|---:|---:|---:|
| 0 | 5000 | −4 a 4 | −15057703 | −15053459 | 15 de 43 |
| 480 | 4520 | −4088 a −4078 | −17092257 | −17088845 | 5 de 10 |
| 481 | 4519 | −4100 a −4088 | −17097837 | −17092257 | 7 de 7 |
| 1024 | 3976 | −8802 a −8795 | −19446450 | −19443774 | 2 de 10 |
| 1025 | 3975 | −8811 a −8802 | −19449658 | −19446450 | 4 de 10 |

A restrição temporária a −4096 no fornecedor de QA recusou exatamente −4097 sem consumir o passo 481. Após remover a restrição temporária, a família inteira foi calculada. O limite de 1024 por chamada foi respeitado e a tentativa de pedir 1025 de uma só vez foi recusada. A procura pública antiga continua intacta. A experiência comprova a extensão no seletor de QA. Ainda faltam 3976 recuos, validação entre processos anuais, integração dos cinco campos e outras reservas da auditoria. Prosseguir com a V4 em trechos de até 896 escolhas, preservando a família integral e sem importar cursor. Sem decisão 8, fusão, main ou publicação.
