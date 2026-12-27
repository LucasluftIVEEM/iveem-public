# Reprodução da Tabela 11 — divergência resolvida em 27/12/2026

A segunda implementação de 27/12 registrou p = 0,1076 e 0,0066 nos dois primeiros limiares por microrregião. Recuperamos o notebook 15_RODADA4_AUDITORIAS_SUPLEMENTARES_FINAL.ipynb, a versão R13 de 1.197 eventos, a visão auditada equivalente e o mapa histórico da Rodada 4. Os hashes dos insumos conferem com os manifestos originais. O código original (célula 11) reproduziu os seis valores da monografia. Uma implementação vetorizada independente da mesma rotina reproduziu os seis valores tanto com R13 quanto com a visão auditada.

| Agrupamento | Contração | Monografia | Reprodução histórica | Ordenação por código IBGE |
|---|---:|---:|---:|---:|
| Microrregião | > 0% | 0,1120 | 0,1120 | 0,1076 |
| Microrregião | ≥ 5% | 0,0050 | 0,0050 | 0,0066 |
| Microrregião | ≥ 10% | 0,0002 | 0,0002 | 0,0002 |
| Região imediata | > 0% | 0,0926 | 0,0926 | 0,0926 |
| Região imediata | ≥ 5% | 0,0012 | 0,0012 | 0,0012 |
| Região imediata | ≥ 10% | 0,0002 | 0,0002 | 0,0002 |

**Causa identificada.** Os identificadores históricos de microrregião 413–451 correspondem biunivocamente aos 39 códigos oficiais do IBGE. O agrupamento dos 399 municípios é idêntico; os códigos de região imediata são iguais. A ordem crescente dos identificadores históricos difere da ordem crescente dos códigos oficiais. Com o mesmo gerador e a mesma semente, a permutação dos rótulos atribui pesos de Rademacher diferentes a cada grupo. A mudança é da realização Monte Carlo, não da composição dos grupos, da hipótese ou dos escores. A resposta da API de Localidades tem o mesmo SHA-256 registrado em 02-fontes.json.

O algoritmo original usa LPM com intercepto e indicadores de episódio, hipótese nula imposta, teste t bilateral com covariância agrupada CR1, B=4.999, semente 20260813 e p=(K+1)/(B+1). As contagens K históricas são 559, 24, 0 por microrregião e 462, 5, 0 por região imediata. A ampliação para 499.999 sorteios com os códigos oficiais é uma sensibilidade Monte Carlo, não uma alteração da Tabela 11: p = 0,107912, 0,004946, 0,000024 (micro) e 0,085554, 0,000896, 0,000012 (imediata). Nenhuma decisão a 5% mudou.

A série, o manuscrito e o PDF histórico da edição 0.4.0 permanecem inalterados. O arquivo [09-bootstrap.json](09-bootstrap.json) documenta os resultados agregados e os hashes. Os dados de emprego e o notebook original permanecem no acervo interno de acesso controlado. Não há certificação integral de microdados nem identificação causal.
