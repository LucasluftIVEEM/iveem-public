# 4 · Identificação e capacidade preditiva

## A diferença de crescimento mudou em 2020?

Fixamos os 80 maiores e os 80 menores IVEEM de 2019. O desfecho é 100 × variação anual do log do PIB municipal nominal em mil reais. As unidades são pontos logarítmicos multiplicados por 100. Não representam variação real de produção. As diferenças abaixo usam o grupo de índice maior menos o grupo de índice menor. Erros agrupados pelas 28 regiões imediatas presentes, com correção de amostra finita e quantis t de 27 graus de liberdade.

| Contraste | Diferença | IC 95% |
|---|---:|---:|
| Crescimento em 2018 | −2,36 | −7,46 a +2,73 |
| Crescimento em 2019 | −1,63 | −5,61 a +2,35 |
| Crescimento em 2020 | +9,23 | +2,47 a +16,00 |
| Placebo, 2019 menos 2018 | +0,74 | −7,60 a +9,07 |
| Mudança, 2020 menos 2019 | +10,86 | +1,65 a +20,07 |
| Sensibilidade, 2020 menos a média anterior | +11,23 | +3,33 a +19,13 |

A diferença aumentou no sentido contrário ao de maior perda entre municípios com índice mais alto. O placebo tem intervalo amplo. O resultado não estabelece tendências paralelas, tampouco descarta diferenças de composição ou choques de preços setoriais. Não há atribuição aleatória nem grupo sem exposição à pandemia. O índice histórico também usa extremos do painel completo. **O efeito causal permanece não identificado.** Os intervalos são pontuais, sem ajuste pela multiplicidade dos diagnósticos.

## O índice ajuda a prever o crescimento nominal do PIB?

Para prever o ano t, treinamos com anos de destino de 2008 até t−1. Os preditores são o log do PIB em t−1, o crescimento em t−1 e, no terceiro modelo, a variante do índice calculada com os extremos de IEXP e ESE observados até t−1. As razões fiscais devem ser diretas, evitando interpolações ou acertos que dependem de anos posteriores. O arquivo 04-expansivo.json traz somente essa variante de teste por código na ordem 2006–23. Nulo indica exclusão. A versão pública permanece inalterada.

| Previsão para 2016–23 | Erro absoluto médio | Raiz do erro quadrático médio |
|---|---:|---:|
| Média histórica do treino | 9,4376 | 12,8740 |
| Nível e crescimento defasados | 9,3341 | 12,4515 |
| Referência mais índice experimental | 9,3379 | 12,4593 |

Nos 3.106 pares avaliáveis de 3.192, a inclusão do índice reduziu o erro absoluto médio em cinco dos oito anos. No conjunto, a diferença de erro foi +0,0038. O intervalo de 95% vai de −0,0208 a +0,0267, por 4.999 reamostragens das regiões com os resíduos históricos pareados, sem reestimar os modelos. Não se demonstrou ganho preditivo adicional para este desfecho. As edições retrospectivas não simulam atrasos de divulgação nem revisões em tempo real. O diagnóstico não é previsão individual. Consulte os [resultados anuais](04-tempo.json).
