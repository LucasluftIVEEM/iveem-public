# 3 · Auditoria científica da Marie

**Edição de 26/12/2026.** O [inventário](03-matriz.csv) reúne as 100 respostas introdutórias, as 164 complementares e as 94 adaptadas dos guias de defesa. Cada linha informa o alcance da conferência. Os [resultados](03-resultados.json) separam cobertura, testes de consulta e recálculos. O inventário não equivale a 358 pareceres científicos individuais.

## Conferências executadas

- As 100 respostas da seção de perguntas coincidem com o catálogo embutido. Foram verificados os destinos temáticos das 164 respostas complementares e a numeração das 94 referências de defesa. As formulações principais e as 645 alternativas foram testadas nas 11 opções traduzidas. As sequências de algarismos de 3.938 pares de respostas foram comparadas após normalização de escrita. Esse teste não identifica traduções com mudança de sentido, unidade, sinal ou separador decimal.
- Foram exercitadas 19 consultas municipais e testes das cinco respostas revisadas e da nova resposta em cada uma das 12 línguas em Chromium. O português do Brasil reconhecia cidades por comprimento do nome e podia inverter a ordem de comparação pedida. A correção preserva a ordem da pergunta e calcula a segunda menos a primeira. Em 2023, Abatiá menos Curitiba resulta em +0,1474 e a inversa em −0,1474. Os 300 casos passaram, incluindo consulta por código, anos inválidos, ausências de 2008 e avisos de cobertura.
- Médias municipais de 0,5758 em 2006, 0,5429 em 2021 e 0,5393 em 2023, Guaratuba em 2023 com 0,4246, exemplos de média, CP, FF e BSOF, contagens e nomes das três ausências conferidos. O estudo cobre vínculos formais elegíveis. A exposição externa combina dois indicadores normalizados. Razões de chances não são probabilidades.
- Para B07, B42 e A39, a correlação de Spearman do IVEEM inicial com a perda contínua em cada episódio produziu ρ de 0,0660, 0,0347 e −0,0188. Os valores p bilaterais assintóticos foram 0,1886, 0,4889 e 0,7085, respectivamente, com 399 municípios por episódio. São testes simples, sem ajuste espacial. Ausência de significância não demonstra ausência de relação. Os modelos exploratórios por limiar da etapa 1 respondem a outra pergunta.

## Por que criar o IVEEM se já existem outros índices?

A nova resposta M164 explica o objetivo documentado da pesquisa com um exemplo de dependência de poucos setores mesmo em uma cidade com bons indicadores sociais. Ela distingue o foco do IVEEM dos objetivos do IDHM e do IFDM. O reconhecimento usa expressões de propósito, criação, necessidade e existência de outros índices. Perguntas de autoria, cálculo e resultados municipais seguem fluxos próprios. O teste adicional `python qa/marie_motivacao.py` conferiu 30 perguntas de propósito e 14 de controle em largura de 360 px, inclusive as duas formulações originais. A cobertura é de um conjunto finito de frases.

## Redações já aplicadas no catálogo

| ID | Texto em português |
|---|---|
| M041 | Uma FF de 0,8 indica participação tributária implícita de 20% na medida adotada. Os outros 80% podem incluir transferências e outras receitas. Se houve ajuste ou interpolação, consulte o tratamento antes de interpretar essa razão como dado contábil observado. |
| M078 | As marcas indicam limitações ou tratamentos específicos. As 52 pendências A03 têm FF disponível. A marca FF_AJUSTADA cobre três delas. Para identificar as 88 decisões fiscais R13, consulte a documentação da versão. |
| M080 | Os arquivos históricos de exportações e as capturas do VAF conferiram com as referências arquivadas. As médias anuais de câmbio também foram confirmadas. Permanecem limitações na comparação com novas edições das fontes e na documentação fiscal. |
| B44 | A validação compartilha a RAIS com o índice. A perda usa o emprego do ano inicial e do ano final. O estoque inicial também participa da construção dos componentes, o que permite erros de medição comuns. Outra fonte de resultado ajudaria a testar essa dependência. |
| B66 | A divisão 52 inclui armazenagem e atividades auxiliares dos transportes. Ao retirá-la da exposição setorial e normalizar novamente essa medida, a mudança absoluta média no índice foi de cerca de 0,00056 ponto. Em um caso chegou a 0,0427. A estabilidade geral admite diferenças locais. |

O exercício B66 usou os indicadores setoriais arquivados, manteve a intensidade exportadora e os demais componentes e examinou 7.179 pares. O ρ de Spearman entre as alternativas foi 0,9988. As cinco redações foram adaptadas nas outras 11 opções. Os testes automáticos de conteúdo e algarismos não substituem a revisão de sentido por falantes de cada língua.

## Limites e repetição

O inventário assinala as questões de validação temporal, placebo, inferência por agrupamentos, componentes individuais, autocorrelação espacial, exclusão de imputações, limiar fiscal e reamostragem que exigem exame adicional dos procedimentos históricos. Outras respostas conceituais e históricas receberam triagem. A conferência não certifica todas as referências originais, as traduções ou perguntas inéditas.

Executar `node qa/marie_numeros.cjs`, `node qa/marie_coverage.cjs --require-complete` e, com Playwright, Chromium e o servidor local na porta 8765, `python qa/marie_ciencia.py`. Os testes de Spearman e da divisão 52 usam `verificar_marie.py` do pacote restrito.
