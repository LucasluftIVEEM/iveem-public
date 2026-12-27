# 1 · Segunda implementação da metodologia

Referência de 27/12/2026. Lucas Luft, UEPG, 2026, versão de divulgação 2026.12.22-r13-recup.1. Reimplementação computacional no projeto IVEEM. Não houve certificação por equipe externa. Os coeficientes e os escores públicos continuam os mesmos.

A rotina lê os agregados da RAIS por município e divisão, inclusive a recuperação de 2011. Exclui a divisão 84. Calcula CP por (86 Σ n² − N²)/(85 N²), BSOF pela parcela fora das 22 divisões sofisticadas e ESE pelas 19 divisões expostas. As listas constam do código. A RAIS individual e a extração original dos vínculos não foram refeitas. Em 2008, a CNAE de 32 vínculos não permite completar Farol, Nova Prata do Iguaçu e Pato Branco. Os três permanecem sem índice, com FF.

Releitura de 18 arquivos nacionais do Comex Stat e 18 relatórios de VAF da SEFA-PR. As 1.237.797 linhas do Paraná foram totalizadas com zeros apenas após a conferência de cobertura. Controle anual dos totais de FOB e kg por código contra o confronto da API. Nova coleta das 4.517 cotações do SGS 1 do Banco Central do Brasil, licença ODbL. IEXP = FOB × média anual do câmbio / VAF. DEXT = média das reescalas mínimo–máximo de IEXP e ESE no período. A versão de normalização expansiva limita os extremos ao ano de origem.

FF = 1 − tributos / receitas correntes, com contas em centavos e tratamentos documentados. O programa recalcula as 87 medianas municipais sem o próprio ano e as 15 interpolações pelos extremos reconstruídos. As 7.080 demais razões incluem recuperações e edições documentais. A origem são as rubricas do portal e o arquivo de conciliação, sem nova auditoria contábil de cada documento-fonte. Repetição dos 17.955 casos de limiar R13 e das 52 verificações A03 com respostas arquivadas do Tesouro. Resultados idênticos aos arquivos do caderno. A mudança de edição de Guaratuba já está explicada no [histórico](../analises/01-reproducao.md).

O cálculo dos componentes e da média simples antecede a leitura da série de controle. As 7.182 FF e os 7.179 índices completos conferem a 10⁻¹⁰, com erro absoluto máximo no índice de aproximadamente 4,44 × 10⁻¹⁶. Nenhuma ausência deslocada.

## Erros absolutos de reconstrução

| Medida | Pares válidos | Ausentes | Maior diferença |
|---|---:|---:|---:|
| CP · concentração produtiva | 7.179 | 3 | 4,44 × 10⁻¹⁶ |
| FF · fragilidade fiscal | 7.182 | 0 | 3,33 × 10⁻¹⁶ |
| BSOF · baixa sofisticação | 7.179 | 3 | 4,44 × 10⁻¹⁶ |
| DEXT · exposição externa | 7.179 | 3 | 4,58 × 10⁻¹⁶ |
| IVEEM · média simples | 7.179 | 3 | 4,44 × 10⁻¹⁶ |

O limite foi aplicado aos valores antes de qualquer arredondamento de exibição. Uma única ausência em posição diferente interrompe a rotina. O [arquivo de conferência](01-reconstrucao.json) registra também as impressões digitais dos insumos anuais.

## Conferência da monografia

- Tabelas 1–5. Estatísticas anuais, extremos por código, correlações e Moran global. Malha municipal IBGE 2022, vizinhos por vértice, segmento ou 1/5/10 centroides mais próximos em EPSG 5880. Pesos de linha unitários. Teste bilateral centrado em −1/398, com 9.999 permutações, semente 20260813. As cinco matrizes confirmam associação espacial positiva nos níveis. Para a variação, os cinco p são superiores a 0,33.
- Tabela 6. Nove alternativas e quintis calculados por teto de 5 × (posto médio − 0,5)/N. Ordem de cada tripla no JSON — Spearman, mesmo quintil, mesmo ou adjacente. 10 mil sorteios uniformes de 0,125 a 0,375 antes da normalização. Quantis 5%, 50%, 95% das correlações. Semente 20260813.
- Tabelas 7–11. Perdas proporcionais (inicial − final)/inicial em 2007–09, 2013–16 e 2019–20. T7 contém rho, p, média e mediana. Quintis com 80/80/79/80/80 municípios. AUC pela comparação de pares e [checagem de 27 resultados](../analises/03-tabela10.json) com mil reamostragens em cada combinação de episódio e limiar. Logit conjunto com indicadores de episódio, erros agrupados por município, microrregião e região imediata. Testes bilaterais de Wald.
- Tabelas 12–16. Em cada rodada de validação por episódio, ajuste sem indicadores em dois episódios e teste no terceiro, 798/399 pares. AUC mede ordenação e Brier mede erro quadrático das probabilidades. Os modelos conjuntos verificam extremos expansivos, antecipação e postergação do término, porte inicial, janela 2017–19, expansões e variações absolutas. As razões de chances se referem a +0,10 ponto. O exercício por episódios permite treino no futuro em algumas rodadas e não mede previsão em tempo real.
- Apêndices. Descritivas em casos completos, contagens com e sem FF, quartis de porte fixados em 2006, regressão de 2019 e modelos com os quatro componentes. Os controles automáticos de quatro casas por truncamento somam 243 células selecionadas, com repetições entre tabelas e sem discrepâncias. Não abrangem cada célula dos apêndices, seleção bibliográfica, figuras ou a reconstrução integral dos perímetros fiscais históricos.

## Nota histórica · Tabela 11 (primeira reimplementação)

Na reestimação do modelo linear de probabilidade, o wild bootstrap por 39 microrregiões produziu p = 0,1076 para qualquer perda e 0,0066 para perdas de pelo menos 5%. A monografia informa 0,1120 e 0,0050. Foram usadas 4.999 réplicas, hipótese nula imposta, pesos de Rademacher, semente 20260813 e grupos em ordem de código. As três probabilidades por 29 regiões imediatas e o terceiro limiar microrregional conferiram. A ordenação dos grupos afeta o sorteio. As verificações de ordenações alternativas não permitiram atribuir a diferença a uma causa específica. Com 49.999 sorteios por microrregião os valores foram 0,10650, 0,00526 e 0,00004. Nenhuma decisão a 5% mudou. A divergência foi posteriormente explicada pela ordem dos identificadores históricos das microrregiões. Consulte a [resolução de 27/12/2026](09-bootstrap.md): todos os seis valores-p originais foram reproduzidos, sem modificar a semente ou os dados.
