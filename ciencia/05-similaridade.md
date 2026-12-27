# 5 · Municípios semelhantes por dados do IBGE

O perfil externo é fixo no tempo. Usa os 399 municípios, população e habitantes por km² do Censo de 2022, e quatro participações no valor adicionado bruto de 2021, último ano com decomposição setorial nessa edição. Cada percentual é o valor da atividade dividido pelo VAB municipal total. Administração inclui defesa, educação e saúde públicas e seguridade social. Outros serviços excluem esse agregado. Pequenas diferenças da soma frente a 100% decorrem da precisão da tabela.

## Distância

Aplicar log natural à população e densidade. Dividir cada diferença pelo desvio-padrão populacional da variável nos 399 municípios. A distância demográfica é a raiz da média dos dois quadrados padronizados. A setorial é a raiz da média dos quatro quadrados das diferenças padronizadas de participação. O perfil conjunto usa a raiz da média de três termos — quadrado padronizado de população, de densidade e da distância setorial. Assim, o bloco setorial tem peso de um terço. Os pesos são escolhas descritivas. As participações são correlacionadas e somam aproximadamente 100%.

O painel mostra os cinco menores valores sem o próprio município. Empates usam código IBGE crescente. A planilha lista o vizinho mais próximo de cada código para os perfis all, population e sector. Os 476.406 pares direcionais passaram pelos testes de ordem, simetria e cobertura. No perfil conjunto, em 48 de 399 casos o primeiro vizinho pertence à mesma região imediata. Proximidade estrutural não equivale a proximidade geográfica ou a um controle causal. A comparação histórica por componentes continua disponível no caderno e não incorpora informação futura do Censo.

## Como a escolha muda os pares

| Perfil | Peso demográfico | Peso setorial | Primeiro par na mesma região imediata |
|---|---:|---:|---:|
| Conjunto | 2/3 | 1/3 | 48 |
| População e densidade | 1 | 0 | 40 |
| Composição setorial | 0 | 1 | 35 |

A região não entra na fórmula. Esses totais servem para descrever a distribuição e não para validar um critério de escolha. O [CSV dos primeiros vizinhos](05-vizinhos.csv) contém os três resultados por município.
