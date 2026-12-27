# 8 · Laboratório de modelos econômicos

O simulador apresenta dois exercícios de contabilidade municipal. A escolha de −50% a +50%, em passos de um ponto percentual, delimita o controle da interface. Não se trata de faixa provável. Os valores são nominais no ano escolhido. Restaurar as variações para zero recupera a referência.

## Modelo de receitas municipais · 2006–2023

A receita corrente (RC) é decomposta em tributária (RT), transferências correntes (T) e saldo de outras receitas correntes (O = RC − RT − T). As subcontas, como IPTU, ISS e cotas de transferência, já estão nos totais. Somá-las novamente duplicaria valores. Aplicam-se as três taxas separadamente, com arredondamento em centavos por grupo. As identidades usadas são as seguintes.

- RC simulada = RT simulada + T simulada + O simulada.
- FF simulada = 1 − RT simulada / RC simulada.
- IVEEM simulado = IVEEM de referência + (FF simulada − FF de referência) / 4, com CP, BSOF e DEXT fixos.

Com receita tributária fixa, mais transferências podem elevar a FF ao mesmo tempo que aumentam os recursos disponíveis. Com os outros grupos fixos, elevar a arrecadação tributária reduz a FF. Essa é uma propriedade da fórmula. O resultado não informa saldo orçamentário, solvência, eficiência ou mérito da administração. A classificação de receitas mudou em 2018. Não se devem combinar percentuais entre exercícios sem conferir o perímetro das contas.

A matriz 08-fluxos.json tem posições anuais de 2006 a 2023 por código IBGE. Cada posição contém RC, RT e T em centavos e o índice de referência. Estão disponíveis 7.044 pares diretos. Os 138 demais, com tratamento fiscal específico, ficam nulos para evitar misturar perímetros. Para os três casos sem CNAE de 2008, somente as receitas e a FF são calculadas. O painel remete ao diagnóstico com o mesmo município e ano.

## Modelo de valor adicionado bruto · 2021

Os quatro valores setoriais do IBGE recebem taxas próprias. O VAB simulado é o total original mais a soma das variações dos setores. O pequeno resíduo de arredondamento do total original permanece constante. Os valores em mil reais da tabela 5938 foram convertidos para reais. O modelo não supõe efeitos indiretos, migração de empregos, reação fiscal ou multiplicador. VAB não é PIB.

## Controles

Foram testadas todas as combinações de −50%, zero e +50% em cada grupo, totalizando 190.188 cenários de receitas e 32.319 de VAB. Verificaram-se identidade com choque zero, sinal da FF, preservação das lacunas, soma e recomposição do índice a 10⁻¹⁰. O CSV exporta valores do exercício, parâmetros e versão com ponto decimal, separador ponto e vírgula e NA para índice ausente.
