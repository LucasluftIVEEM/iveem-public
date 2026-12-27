# 2 · O que se observa fora da base do IVEEM?

A hipótese era que maior IVEEM inicial acompanhasse perdas maiores. Em cada janela, comparamos os postos do índice e de ln(valor inicial / valor final) nos 399 municípios do Paraná. Uma perda positiva indica queda e uma perda negativa indica crescimento. Fonte externa é origem de dados, não garantia de independência estatística ou de ausência de insumos comuns.

| Desfecho e período | Spearman | IC 95% regional | p ajustado |
|---|---:|---:|---:|
| PIB nominal 2019–20, principal | −0,2340 | −0,3878 a −0,0696 | 0,0078 |
| PIB nominal 2015–16 | −0,1208 | −0,2204 a −0,0004 | 0,0636 |
| PIB nominal 2022–23 | −0,1296 | −0,2737 a +0,0315 | 0,0992 |
| População 2010–22, secundário | +0,4793 | +0,3689 a +0,5744 | fora da família |

**O resultado principal contraria a hipótese.** Em 2019–20, os municípios com IVEEM maior tenderam a ter maior crescimento nominal do PIB. O sinal das outras duas janelas foi o mesmo, sem rejeição a 5% após correção. Variações de preços, peso do setor agropecuário, composição das atividades e tamanho do município podem influir. O PIB corrente não mede produção real, renda familiar nem perda de emprego. A presença de informações econômicas administrativas em fontes distintas também limita a independência do confronto.

O sinal demográfico é compatível com maior perda ou crescimento mais lento de população, com p bilateral regional de 0,0002 em análise secundária. Usa a base populacional de 2010 compatibilizada pelo IBGE, obtida subtraindo a variação absoluta do total de 2022. Migração, fecundidade, mortalidade e escala municipal impedem atribuição ao índice. Os testes não dão uma validação geral de previsão de crises.

## Como conferir

O [plano](protocolo.md) antecedeu a leitura dos desfechos. Os dados são do [IBGE](02-fontes.json), SIDRA 5938, 4714 e 4709, unidos por código, sem imputação. Em 4.999 reamostragens com reposição das 29 regiões imediatas, os postos foram recalculados com empates médios. O IC percentil é pontual. O p bilateral usa |rho* − rho| ≥ |rho|, com correção de uma réplica, e o ajuste de Holm cobre apenas as três janelas de PIB. São aproximações com poucos grupos, sujeitos a dependência entre regiões. O JSON ainda mostra p assintótico sob independência municipal para comparação.
