# Tabela 11 · Reprodução histórica e nova verificação

A segunda implementação de 27/12 registrou p = 0,1076 e 0,0066 nos dois primeiros limiares por microrregião. Recuperamos o notebook 15_RODADA4_AUDITORIAS_SUPLEMENTARES_FINAL.ipynb, a versão R13 de 1.197 eventos, a visão auditada equivalente e o mapa histórico da Rodada 4. Os hashes dos insumos conferem com os manifestos originais. O código original (célula 11) reproduziu os seis valores da monografia. Uma implementação vetorizada independente da mesma rotina reproduziu os seis valores tanto com R13 quanto com a visão auditada.

| Agrupamento | Contração | Monografia | Reprodução histórica | Ordenação por código IBGE |
|---|---:|---:|---:|---:|
| Microrregião | > 0% | 0,1120 | 0,1120 | 0,1076 |
| Microrregião | ≥ 5% | 0,0050 | 0,0050 | 0,0066 |
| Microrregião | ≥ 10% | 0,0002 | 0,0002 | 0,0002 |
| Região imediata | > 0% | 0,0926 | 0,0926 | 0,0926 |
| Região imediata | ≥ 5% | 0,0012 | 0,0012 | 0,0012 |
| Região imediata | ≥ 10% | 0,0002 | 0,0002 | 0,0002 |

**Causa identificada.** Os identificadores históricos de microrregião 413–451 correspondem biunivocamente aos 39 códigos oficiais do IBGE. O agrupamento dos 399 municípios é idêntico. Os códigos de região imediata são iguais. A ordem crescente dos identificadores históricos difere da ordem crescente dos códigos oficiais. Com o mesmo gerador e a mesma semente, a permutação dos rótulos atribui pesos de Rademacher diferentes a cada grupo. A mudança é da simulação de Monte Carlo. A composição dos grupos, a hipótese e os escores permanecem iguais. A resposta da API de Localidades tem o mesmo SHA-256 registrado em 02-fontes.json.

O algoritmo original usa LPM com intercepto e indicadores de episódio, hipótese nula imposta, teste t bilateral com covariância agrupada CR1, B=4.999, semente 20260813 e p=(K+1)/(B+1). As contagens K históricas são 559, 24, 0 por microrregião e 462, 5, 0 por região imediata. A ampliação para 499.999 sorteios com os códigos oficiais é uma análise de sensibilidade de Monte Carlo. Obtivemos p = 0,107912, 0,004946, 0,000024 (micro) e 0,085554, 0,000896, 0,000012 (imediata). Nenhuma decisão a 5% mudou.

A série, o manuscrito e o PDF histórico da edição 0.4.0 permanecem inalterados. O arquivo [09-bootstrap.json](09-bootstrap.json) documenta os resultados agregados e os hashes. Os dados de emprego e o notebook original permanecem no acervo interno de acesso controlado. Não há certificação integral de microdados nem identificação causal.

## Verificação de 28 de dezembro

Recalculamos os 1.197 eventos com os estoques de emprego e o IVEEM reconstruídos. A planilha de mapeamento da Rodada 4 foi confrontada município por município com a resposta do IBGE. Houve correspondência de todos os 399 códigos. Os identificadores históricos de 413 a 451 preservam os mesmos 39 grupos. As 29 regiões imediatas coincidem diretamente.

Uma nova implementação calcula as contribuições por grupo em blocos, com conferência das cinco primeiras réplicas de cada execução por regressão direta. Os 18 resultados conferem com a referência de 27/12, incluindo os testes por código oficial com 4.999 e 499.999 sorteios. K é a contagem de estatísticas simuladas pelo menos tão extremas quanto a observada em valor absoluto.

O [arquivo da nova verificação](09-rechecagem.json) inclui os códigos do IBGE na ordem histórica, as contagens e os hashes da planilha e da consulta. A planilha XLSX utilizada nesta etapa tem identificação própria, distinta do arquivo de mapeamento da etapa anterior. O confronto estabelece equivalência de agrupamentos. Não pressupõe igualdade binária dos dois arquivos.
