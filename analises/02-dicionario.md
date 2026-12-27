# 2 · Base de dados e dicionário de uso

**Versão 2026.12.22-r13-recup.1.** O arquivo é um painel anual de 399 municípios do Paraná, de 2006 a 2023. Cada município tem 18 linhas. A chave é o par código IBGE e ano, independente da ordem dos registros. Há 7.182 chaves únicas e 7.179 índices. Os dados de uma linha não descrevem a situação atual do município.

| Posição | Campo | Tipo e leitura |
|---|---|---|
| 1 | codigo_ibge_7d | Texto de sete dígitos, presente no catálogo municipal. |
| 2 | ano | Inteiro do ano-base. |
| 3 | cp | HHI normalizado dos vínculos elegíveis da RAIS. Quanto maior, maior a concentração. |
| 4 | ff | Fragilidade fiscal. Parte de 1 − receita tributária / receita corrente, com tratamentos conforme a versão. |
| 5 | bsof | Complemento da participação dos vínculos nas divisões classificadas como sofisticadas. |
| 6 | dext | Média das medidas normalizadas de intensidade exportadora e exposição setorial. |
| 7 | iveem | Média simples das quatro dimensões, com peso de 25% para cada uma. |
| 8 | flags | Lista de sinalizadores que podem coexistir. Uma lista vazia não atesta ausência de tratamento fiscal. |

Os escores são adimensionais no intervalo fechado de zero a um. Comparar valores sem truncá-los antes dos cálculos. Uma diferença de 0,01 é expressa em pontos do índice. Os valores não medem probabilidade de crise. Em 2008, Farol, Nova Prata do Iguaçu e Pato Branco mantêm FF, mas têm CP, BSOF, DEXT e IVEEM nulos. O denominador de uma média municipal do índice nesse ano é 396. Os outros anos têm 399 escores. Médias municipais simples atribuem o mesmo peso a cada município.

## Como interpretar as marcas

| Sinalizador | Linhas | Leitura |
|---|---:|---|
| RAIS_ESOCIAL | 798 | Em 2022 e 2023, considerar a transição de captação da RAIS pelo eSocial nas comparações. |
| CLASSIFICACAO_FISCAL_2018 | 399 | Mudança na classificação das receitas. Cautela em comparações que atravessam 2018. |
| A03_DOCUMENTACAO_INCOMPLETA | 52 | Confronto fiscal parcial. DCA sem contas utilizáveis em 4 casos e RT insuficiente em 1. RREO sem contas utilizáveis em 46 e RT insuficiente em 1. Há FF nos 52. |
| FF_INTERPOLADA | 15 | Estimativa entre exercícios de referência. Não tratar como observação direta. |
| FF_AJUSTADA | 3 | Subconjunto dos 52 com ajuste por RREO. O universo de decisões R13 tem 88 chaves, com apenas três em comum com os 52. |
| FF_RECUPERADA | 2 | A03 identificou Santa Cecília do Pavão em 2015 e Godoy Moreira em 2019. A recuperação por plausibilidade de Terra Boa e Miraselva é registrada em outra etapa. |
| A06_CENARIO_NAO_INCORPORADO | 1 | Bela Vista do Paraíso em 2014 conserva FF 0,8980 e IVEEM 0,5198 da referência R13. |
| CNAE_INCOMPLETA e DEXT_AUSENTE | 3 cada | Mesmas linhas de 2008. Preservar os nulos inclusive em simulações com pesos zero. |

Há 1.264 linhas com pelo menos uma marca. Conferência restrita por chave das listas A03, das 88 decisões R13 e das interpolações concluída sem alterar o JSON. Para rastrear o tratamento de uma linha específica, consultar o registro de decisão da versão. Não deduzir a origem de uma rubrica pelo valor do escore.

## Como verificar

Na raiz do projeto, executar `python qa/validar_painel.py --testar`. O programa usa somente a biblioteca padrão e os arquivos públicos. Exige o SHA-256 da versão, confere manifesto, catálogo, grade, tipos, limites, valores nulos, média e sinalizadores. As 15 falhas artificiais em cópias na memória foram detectadas. O controle de integridade está fixado nesta edição e deve ser revisto explicitamente em uma versão futura.

Consultar [os resultados da execução](02-resultados.json), [a reprodução](01-reproducao.md) e [o histórico de fontes, citação e uso](../data/README.md).
