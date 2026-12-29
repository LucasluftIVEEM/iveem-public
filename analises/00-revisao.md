# IVEEM 0.3.1 publicado

**27 de dezembro de 2026**
A referência permanece 2026.12.22-r13-recup.1. Esta revisão preserva a base e a escala do índice. A comparação de limiares no diagnóstico é um exercício de sensibilidade. A versão publicada pode ser aberta no caderno portátil gerado com as instruções do [catálogo](README.md).

## Sete etapas

| Etapa | O que foi conferido | Limite da conclusão |
|---|---|---|
| [1. Reprodução](01-reproducao.md) | 54 comparações sem alertas e seis razões de chances da Tabela 15. Os 14.364 valores municipais de exportação e peso coincidiram com a consulta oficial. | Foram usados os agregados históricos da RAIS. Não houve nova extração dos microdados individuais. |
| [2. Base de dados](02-dicionario.md) | 399 municípios em 18 anos. O validador detectou as 15 alterações de teste. | Dos 7.182 registros, 7.179 têm índice completo. A classificação de 2008 não permite calcular o índice de Farol, Nova Prata do Iguaçu e Pato Branco. |
| [3. Marie](03-marie.md) | 358 pareceres, 4.296 consultas do catálogo, 336 testes adicionais no navegador e 11 questões com conferência específica. O teste da Tabela 10 reproduziu 27 valores. | Em 28/12, foram acrescentados 358 pareceres internos em português, incluindo verificações conceituais, documentais e numéricas. As conclusões históricas não permitem prever a crise de uma cidade. |
| [4. Robustez](analise.js) | Pesos editáveis, 72 exclusões de componentes e cinco limiares fiscais em 3.591 registros. | As normalizações da série permanecem fixas. Não há escolha automática de um peso ou limiar ideal. |
| [5. Fiscal](05-contas.md) | 7.044 cálculos diretos e 138 com tratamento. Em cada exercício, as contas, deduções e fontes podem ser consultadas separadamente. | A nota de atenção permanece nos 36 quadros de 2006–2008 com resíduos não explicados de R$ 0,01 a R$ 0,46. Os 52 casos de confronto parcial são identificados individualmente. |
| [6. Similaridade](../qa/revisao.cjs) | 2.856.054 distâncias entre pares ordenados com perfis completos do mesmo ano. | Proximidade em quatro dimensões não comprova equivalência de porte ou causalidade. |
| [7. Boletim](07-boletim.txt) | A memória de cálculo cobre os 399 municípios. Em 39 a FF caiu e o índice subiu. Em 15 ocorreu o inverso. | A edição analisa 2006 e 2023. Não descreve a conjuntura da semana. |

## Alcance das traduções

O seletor oferece português do Brasil e de Portugal, inglês dos Estados Unidos e do Reino Unido, espanhol, francês, chinês simplificado, hindi, árabe, bengali, indonésio e urdu. Há 12 opções regionais, incluindo a versão original. O portal usa catálogos locais. Na revisão do caderno houve tradução assistida por modelo local e revisão direcionada de terminologia estatística, nomes de contas e variáveis. O texto científico de referência continua em português do Brasil.

- O teste do catálogo principal verifica 1.950 entradas e as variáveis das frases dinâmicas. A auditoria em navegador percorreu 12 rotas e cinco estados adicionais. Nomes próprios, referências bibliográficas e siglas podem permanecer idênticos.
- No caderno, 353 entradas foram testadas em cada opção, totalizando 4.236 combinações. As sete seções foram percorridas em todas as opções no servidor local e na versão portátil, com retorno ao português do Brasil. O teste inclui filtros, troca de ano e município, direção de leitura e telas de 360 pixels.
- Na Marie, 358 respostas e 645 formulações alternativas estão cadastradas nas 11 opções traduzidas. Foram conferidos os algarismos em 3.938 pares de respostas. O teste adicional de finalidade cobre 31 formulações e 16 controles.
- As descrições oficiais das rubricas, códigos, identificadores dos testes, colunas técnicas de CSV e arquivos documentais permanecem na língua da fonte. O caderno usa a convenção numérica brasileira nos valores dinâmicos. A busca por conta consulta os nomes e códigos originais.

Cobertura do catálogo, preservação de variáveis e testes de navegação não certificam a equivalência de sentido de toda frase em cada idioma. A revisão integral por falantes e a reprodução independente de todos os procedimentos históricos não foram realizadas.
