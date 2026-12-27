# 5 · Diagnóstico fiscal e conferência das receitas

**Edição de 26/12/2026.** A unidade de leitura é um município do Paraná em um exercício. A versão fiscal usa os 18 arquivos de receitas do FINBRA e do Siconfi registrados na execução da R13. Cada arquivo foi validado por SHA-256. A série publicada permanece inalterada. Consulte o [dicionário de receitas e os 18 arquivos anuais](../data/receitas/).

## Cobertura e conciliação

| Situação do arquivo anual | Pares município-ano | Como ler |
|---|---:|---|
| O par RC e RT reproduz a FF diretamente | 7.044 | Conferir os dois totais declarados e a razão. |
| Há RC e RT, mas a fórmula direta difere da FF tratada | 91 | 84 ajustes pelo RREO, cinco interpolações e duas recuperações após rejeição das rubricas. |
| Há quadro, mas falta um dos dois totais | 4 | Uma interpolação, um RREO, uma DCA retificada e a reconstituição em Bela Vista do Paraíso. |
| Não há quadro do município no arquivo anual | 43 | 31 recuperações TCE-PR, uma recuperação documental, nove interpolações e dois RREO. |
| Total | 7.182 | Todos os cálculos da FF foram comparados à série, com tolerância de 10⁻¹⁰. |

Há 7.139 quadros com 1.083.993 valores, entre eles 327.642 zeros explícitos. Os valores incluem totais, rubricas, subcontas e deduções. Essas linhas se sobrepõem. Somá-las indistintamente produz dupla contagem. A coluna de valores da fonte é independente da participação tributária implícita no escore tratado.

O total de 7.077 cálculos por rubrica descrito na etapa 1 inclui 7.044 pares diretos, as 31 recuperações TCE-PR, uma recuperação documental e uma reconstrução. Em Bela Vista do Paraíso, em 2014, a soma das rubricas correntes presentes no arquivo anual é de R$ 31.297.401,54. Com RT de R$ 3.191.057,74, a conta reproduz FF de 0,8980. O cenário A06 continua fora da referência.

## Regras de leitura

- De 2006 a 2012 foram usados o quadro Receita e a associação de códigos municipais do FINBRA. Em 2013, a coluna Receitas Realizadas. De 2014 a 2023, Receitas Brutas Realizadas do Anexo I-C. As deduções mantêm os sinais e as descrições da origem. Os valores estão em reais nominais.
- Para cada município, a ferramenta mostra a edição da fonte, a participação tributária, a parcela de transferências correntes, os grupos de receita e as subcontas disponíveis. A cota mensal do FPM a partir de 2018 permanece separada das parcelas adicionais. Receitas de capital ficam fora da RC. A classificação mudou em 2018.
- A FF original é 1 − RT/RC se ambos os totais existem e RC é positiva. A FF de referência usa as regras documentadas, que podem envolver dados recuperados, interpolação ou RREO ajustado pela diferença mediana. Uma rubrica ausente permanece vazia. Uma FF imputada não produz um valor em reais.
- A comparação de participações usa somente pares que reproduzem a FF diretamente. A mediana de cada rubrica usa os municípios com valor informado para ela. A mediana geral de FF inclui os 399 municípios. Na comparação de dois municípios com tratamento, permanecem acessíveis os valores originais e as diferenças percentuais são suspensas.
- Diagnóstico da composição das receitas não é parecer sobre solvência, dívida, qualidade de gestão ou conformidade legal. Não se infere dependência de transferências por 1 − FF. Para avaliar essas questões, requerem-se informações adicionais e demonstrações atualizadas.

## Nota de atenção restrita a 36 registros de 2006–2008

Em dez quadros de 2006, onze de 2007 e quinze de 2008, a soma das oito categorias correntes difere do total declarado entre R$ 0,01 e R$ 0,46 em valor absoluto. Conferimos os códigos e as identidades do dicionário CT Receitas. Os valores em centavos vieram dos campos monetários originais. As diferenças são compatíveis com uma hipótese de arredondamento a dez algarismos significativos. A documentação examinada não comprova como ocorreu o arredondamento.

O teste somou os meios intervalos de arredondamento das parcelas e do total cuja granularidade observada admite essa hipótese. Em todos os casos a diferença ficou dentro desse limite. Mesmo com o total hipotético calculado pelas partes, a maior mudança absoluta na FF seria inferior a 9,17 × 10⁻¹¹ e nenhuma das 36 FF mudaria nas quatro casas exibidas. Preservamos o total registrado e deixamos o aviso com a diferença individual apenas nos registros afetados.

Em Marialva (2014), o processamento histórico registrou RC recuperada de 72799126,76999998 reais. Na conversão monetária para centavos inteiros, o montante passa a R$ 72.799.126,77. A razão com RT de R$ 12.344.210,88 reproduz a FF da referência dentro da tolerância. Essa normalização aplica-se somente à receita recuperada, sem criar um quadro anual inexistente.

As 91 diferenças entre a razão bruta e o estudo têm tratamento identificado. A falta de quadro e a ausência de uma rubrica são sinalizadas como limitações de cobertura. A conferência interna não autoriza substituir direitos e condições das fontes nem permite apresentar o quadro de pesquisa como certidão atual de contas.

## Comparação com o Siconfi em 27 de dezembro de 2026

O [controle dos 52 registros da A03](05-siconfi.json) identifica a lacuna de cada município e ano. Em 150 consultas, as 52 respostas da DCA e as seis do RREO com hash arquivado coincidiram com o histórico. Em 46 casos consultamos ainda o RREO comum e o simplificado, no encerramento do ano. Ambos vieram sem linhas. Uma resposta vazia indica falta de informação disponível naquela consulta. Não significa que a receita seja zero ou que haja irregularidade.

| Lacuna no confronto | Registros |
|---|---:|
| RREO sem linhas nas duas consultas | 46 |
| RREO sem receita tributária utilizável | 1 |
| DCA sem o par de contas | 4 |
| DCA sem receita tributária utilizável | 1 |

Os 47 cálculos diretos conferem com as rubricas da DCA. Em três casos conferimos a receita corrente e a tributária no RREO e aplicamos o ajuste do estudo. Em dois, a FF foi reconstituída com os valores recuperados do TCE-PR. Conferir essa razão não significa certificar um documento original do TCE-PR. As diferenças de base contábil permanecem identificadas. O [verificador](../qa/verificar_siconfi.py) pode usar uma pasta externa de capturas ou consultar diretamente o Tesouro.

## Sensibilidade do critério fiscal

Nos arquivos A24 03B da regra R13-v2, 399 municípios têm nove exercícios de 2015 a 2023. Recalculamos a FF com as rubricas disponíveis da DCA e do RREO, a mediana das diferenças entre as fontes nos demais anos do município e a decisão nos cinco limiares. A regra exige ao menos três anos para a mediana. O ajuste aproxima o perímetro da DCA. O limiar é expresso em pontos de FF. Ultrapassá-lo só leva à troca quando os critérios de escala e trajetória permitem. A trajetória de referência, as razões de escala e a identificação das recuperações anteriores são as documentadas no estudo.

| Limiar | Substituições | Preenchimentos | Total de decisões de mudança | FF distintas da série publicada |
|---:|---:|---:|---:|---:|
| 0,01 | 202 | 4 | 206 | 118 |
| 0,02 | 84 | 4 | 88 | 0 |
| 0,03 | 49 | 4 | 53 | 35 |
| 0,04 | 32 | 4 | 36 | 52 |
| 0,05 | 26 | 4 | 30 | 58 |

Todas as 17.955 decisões conferiram. Os 47 casos sem comparação na rotina diferem das 52 lacunas de documentação do confronto entre fontes. O total de decisões compara cada cenário com as entradas do tratamento. A última coluna compara o resultado com a série a 0,02. Em 176 pares distintos ao menos um dos outros limiares altera a FF. Com os demais componentes fixos, o efeito em pontos de IVEEM é a variação da FF dividida por quatro. A tabela municipal usa esses pesos de referência mesmo quando o usuário modifica os pesos na simulação do laboratório.

O [arquivo de diferenças](limiares.js) guarda apenas os escores que mudam em relação à referência na precisão adotada. A ausência de uma chave entre 2015 e 2023 indica o mesmo valor nos cinco cenários. Os outros anos estão fora do exercício. O [verificador da regra](../qa/verificar_limiares.py) recebe cinco CSV autorizados na ordem de 0,01 a 0,05. Repetir as decisões com os critérios documentados não comprova que 0,02 seja ideal e não resolve as lacunas das fontes. O exercício não altera a série pública.
