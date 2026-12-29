# 3 · Auditoria científica da Marie

**Revisão de 28/12/2026.** A [consulta pública](https://iveem.com.br/verificacao/#marie) apresenta os 358 pareceres em português do Brasil, com o texto conferido e as referências de cada resposta. A [matriz em CSV](03-matriz.csv) e o [catálogo em JSON](../verificacao/marie.json) cobrem 100 perguntas introdutórias, 164 complementares e 94 adaptadas dos guias de defesa. Os [resultados anteriores](03-resultados.json) documentam o recorte inicial.

## O que a revisão individual cobre

Revisão interna assistida por IA. Para cada texto em português do Brasil, examinamos a afirmação central, a relação com o conceito, a fonte ou a conta aplicável e os limites de interpretação. Os 358 pareceres têm 572 remissões a 69 referências distintas. As remissões incluem documentação primária, tabelas, código, obras de referência e registros bibliográficos. Algumas editoras limitam o acesso direto. Uma indicação bibliográfica não implica que se tenha verificado a íntegra de uma obra. Os exemplos empresariais são ilustrações. Os relatos sobre o autor são atribuídos a ele.

O trabalho não inclui parecer de avaliador externo, autenticação de todas as bases originais nem validação humana em cada idioma. As respostas geradas a partir de consultas municipais e as conversas fora do catálogo têm cobertura própria e limitada. Os cálculos e os testes documentados abaixo têm alcance mais específico que a leitura conceitual.

| Texto corrigido nos 12 idiomas | Motivo |
|---|---|
| faq-034 | O código e os resultados agregados já estão disponíveis. Os insumos necessários à reprodução integral têm condições de acesso próprias. |
| M039 | Dois dígitos identificam a divisão da CNAE. O termo grupo designa outro nível da classificação. |
| M044 | A razão RT/RC só diminui com RC maior e RT positiva fixa. Com RT nula e RC positiva, a FF permanece em um. |
| M068 | As rubricas de receita agregadas por município e ano estão disponíveis. Os arquivos brutos das fontes não são redistribuídos pelo portal. |

O teste de navegador enviou as 358 perguntas principais nos 12 idiomas, conferiu o texto devolvido e o destino do link individual. Passaram 4.296 de 4.296 consultas. A busca inclui a redação local, o texto original, o código e o parecer. O identificador pode ser aberto diretamente, por exemplo [M044](https://iveem.com.br/verificacao/#M044).

`python qa/pareceres.py` compara o texto revisado com o catálogo em uso, verifica referências internas e testa as 18 médias anuais, os resultados históricos de significância, os cortes fiscais e a regra da Tabela 10. Uma mudança na pergunta ou na resposta exige reler e atualizar a ficha antes de gerar o CSV com `python qa/pareceres.py --gerar-csv`. O gerador não redige nem aprova pareceres. Com o servidor na porta 8765, executar também `python qa/consultas_marie.py` e `python qa/verificacao_site.py`.

## Conferências executadas

- As 100 respostas da seção de perguntas coincidem com o catálogo embutido. Foram verificados os destinos temáticos das 164 respostas complementares e a numeração das 94 referências de defesa. As formulações principais e as 645 alternativas foram testadas nas 11 opções traduzidas. As sequências de algarismos de 3.938 pares de respostas foram comparadas após normalização de escrita. Esse teste não identifica traduções com mudança de sentido, unidade, sinal ou separador decimal.
- Foram exercitadas 19 consultas municipais e testes das oito respostas revisadas e da nova resposta em cada uma das 12 línguas em Chromium. O português do Brasil reconhecia cidades por comprimento do nome e podia inverter a ordem de comparação pedida. A correção preserva a ordem da pergunta e calcula a segunda menos a primeira. Em 2023, Abatiá menos Curitiba resulta em +0,1474 e a inversa em −0,1474. Os 336 casos passaram, incluindo consulta por código, anos inválidos, ausências de 2008 e avisos de cobertura.
- Médias municipais de 0,5758 em 2006, 0,5429 em 2021 e 0,5393 em 2023, Guaratuba em 2023 com 0,4246, exemplos de média, CP, FF e BSOF, contagens e nomes das três ausências conferidos. O estudo cobre vínculos formais elegíveis. A exposição externa combina dois indicadores normalizados. Razões de chances não são probabilidades.
- Para B07, B42 e A39, a correlação de Spearman do IVEEM inicial com a perda contínua em cada episódio produziu ρ de 0,0660, 0,0347 e −0,0188. Os valores p bilaterais assintóticos foram 0,1886, 0,4889 e 0,7085, respectivamente, com 399 municípios por episódio. São testes simples, sem ajuste espacial. Ausência de significância não demonstra ausência de relação. Os modelos exploratórios por limiar da etapa 1 respondem a outra pergunta.

## Por que criar o IVEEM se já existem outros índices?

A nova resposta M164 explica o objetivo documentado da pesquisa com um exemplo de dependência de poucos setores mesmo em uma cidade com bons indicadores sociais. Ela distingue o foco do IVEEM dos objetivos do IDHM e do IFDM. O reconhecimento usa expressões de propósito, criação, necessidade e existência de outros índices. Perguntas de autoria, cálculo e resultados municipais seguem fluxos próprios. O teste adicional `python qa/marie_motivacao.py` conferiu 31 perguntas de propósito e 16 de controle em largura de 360 px, inclusive as duas formulações originais. A cobertura é de um conjunto finito de frases.

## Redações já aplicadas no catálogo

| ID | Texto em português |
|---|---|
| M041 | Uma FF de 0,8 indica participação tributária implícita de 20% na medida adotada. Os outros 80% podem incluir transferências e outras receitas. Se houve ajuste ou interpolação, consulte o tratamento antes de interpretar essa razão como dado contábil observado. |
| M078 | As marcas indicam limitações ou tratamentos específicos. As 52 pendências A03 têm FF disponível. A marca FF_AJUSTADA cobre três delas. Para identificar as 88 decisões fiscais R13, consulte a documentação da versão. |
| M080 | Os arquivos históricos de exportações e as capturas do VAF conferiram com as referências arquivadas. As médias anuais de câmbio também foram confirmadas. Permanecem limitações na comparação com novas edições das fontes e na documentação fiscal. |
| B44 | A validação compartilha a RAIS com o índice. A perda usa o emprego do ano inicial e do ano final. O estoque inicial também participa da construção dos componentes, o que permite erros de medição comuns. Outra fonte de resultado ajudaria a testar essa dependência. |
| B66 | A divisão 52 inclui armazenagem e atividades auxiliares dos transportes. Ao retirá-la da exposição setorial e normalizar novamente essa medida, a mudança absoluta média no índice foi de cerca de 0,00056 ponto. Em um caso chegou a 0,0427. A estabilidade geral admite diferenças locais. |

O exercício B66 usou os indicadores setoriais arquivados, manteve a intensidade exportadora e os demais componentes e examinou 7.179 pares. O ρ de Spearman entre as alternativas foi 0,9988. As cinco redações iniciais e as três atualizações abaixo foram adaptadas nas outras 11 opções. Os testes automáticos de conteúdo e algarismos não substituem a revisão de sentido por falantes de cada língua.

## Revisão de 27 de dezembro

Conferimos os onze pontos assinalados para consulta à rotina histórica. A referência é a monografia de Lucas Luft sobre o IVEEM, UEPG, 2026. A revisão distingue a consulta aos documentos de uma reprodução independente. As respostas A40, A41 e B45 receberam nova redação.

| ID | Fonte | Alcance | Resultado |
|---|---|---|---|
| B45 | Monografia, Tabela 14 | Conferência documental | A normalização alternativa de intensidade exportadora e exposição setorial externa usa dados acumulados até 2007, 2013 e 2019, conforme o episódio. Corrigida a abrangência do teste. |
| B47 | Monografia, Tabela 11 | Conferência documental | Para qualquer perda, os valores p agrupados por município, microrregião e região imediata foram 0,0353, 0,0710 e 0,0605. A conclusão a 5% depende do agrupamento. Os cortes de 5% e 10% foram mais estáveis. |
| B49 | Monografia, Tabelas 15 e 16 | Conferência documental | Em 2017–2019 também aparecem associações. O controle pelo log do emprego inicial muda a interpretação. O índice não identifica exclusivamente períodos de crise. |
| B54 | Monografia, Tabelas 12 e 13 e Apêndice F | Conferência documental | A AUC média foi maior com o IVEEM para qualquer perda e no corte de 5% e maior com CP no corte de 10%. Não há ganho geral de previsão demonstrado. |
| B55 | Monografia, Tabela 3 | Conferência documental | A comparação de Queen, Rook e vizinhos mais próximos sustenta a associação positiva dos níveis em 2006 e 2023. Não se estende automaticamente à variação no período. |
| B56 | Monografia, sensibilidade da FF e seção 4.5 | Recálculo de Spearman e conferência documental dos demais testes | Apenas duas interpolações em 2007 e uma em 2013 entram na amostra inicial dos episódios. Após a exclusão, os três testes continuaram sem significância a 5%. |
| B58 | Monografia, Tabela 11 | Conferência documental | O estudo compara agrupamentos por 399 municípios, 39 microrregiões e 29 regiões imediatas. A dependência regional pode mudar as conclusões. |
| B67 | Monografia, análise do Moran Local após a Tabela 3 | Conferência documental, sem repetir todas as permutações | LISA com 99.999 permutações condicionais e semente 20260813. A correção de Benjamini–Hochberg a 5% preservou 14 associações em cada ano extremo. |
| B68 | Monografia, Tabela 3 e análise local | Conferência documental e conceitual | O Moran Global da variação resume o estado. O LISA testa vizinhanças específicas. Um resultado global fraco não exclui associações locais e estas exigem controle de testes múltiplos. |
| A40 | Cenários A24 03B, regra R13-v2 | Recálculo de cinco cenários com os insumos documentados | Foram recalculadas 17.955 decisões condicionadas aos dados de referência. A série usa 0,02. A sensibilidade observada impede apresentar esse limiar como ótimo. |
| A41 | Monografia, Tabela 10 e nota da tabela | Recálculo dos valores por episódio e limiar | Os nove valores de AUC e os 18 limites dos intervalos coincidem a quatro casas por truncamento. Usam-se mil reamostragens de municípios por combinação. |

### Como repetir os recálculos

A [Tabela 10](03-tabela10.json) contém as AUCs e os intervalos percentis por episódio e limiar. O [verificador](../qa/verificar_tabela10.py) usa a base mestra autorizada, com os municípios em ordem de código IBGE. A AUC é obtida pelas posições médias em caso de empate. Para cada limiar de perda, a semente é 20260813 mais o ano inicial e o limiar em pontos percentuais. São mil amostras com reposição de 399 municípios. Os percentis são 2,5 e 97,5. A verificação usa o gerador PCG64 do NumPy e interpolação linear dos quantis. A coincidência dos resultados não identifica por si só a implementação original. Este exercício difere da reestimação de modelos em 999 amostras de outra etapa da pesquisa.

O mesmo arquivo informa os resultados sem FF interpolada. Os tamanhos são 397, 398 e 399. As correlações de Spearman são aproximadamente 0,0724, 0,0357 e −0,0188. Não foram repetidos os experimentos espaciais da monografia. A [nota fiscal](05-contas.md) detalha os cinco limiares.

Executar `node qa/marie_numeros.cjs`, `node qa/marie_coverage.cjs --require-complete` e, com Playwright, Chromium e o servidor local na porta 8765, `python qa/marie_ciencia.py` e `python qa/marie_motivacao.py`. Os recálculos que requerem os arquivos do estudo ficam separados dos testes públicos de navegação. O inventário identifica os casos de triagem temática.
