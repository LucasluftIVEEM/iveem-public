# IVEEM Paraná · Conciliação fiscal e comparabilidade da RAIS

**29 de dezembro de 2026, horário de Brasília** · [Consulta por município](https://iveem.com.br/verificacao/#fontes) · [798 decisões em CSV](decisoes.csv) · [Situação das cinco fontes](../fontes.json)

A revisão fiscal cobre os **399 municípios em 2024 e em 2025**. A candidata de 2024 passou pelos testes de cálculo e permanece em revisão. As 7.182 observações de 2006 a 2023 continuam iguais às da edição 2026.12.22-r13-recup.1. Em 2025 ainda falta o VAF definitivo do ano-base. O exercício de 2026 segue em andamento.

## Qual conta foi usada

| Decisão | 2024 | 2025 | Total |
|---|---:|---:|---:|
| DCA dentro do limite frente ao RREO ajustado | 388 | 378 | 766 |
| DCA mantida depois de examinar a diferença | 2 | 4 | 6 |
| DCA sem par utilizável no RREO | 2 | 1 | 3 |
| RREO ajustado após divergência com a DCA | 5 | 5 | 10 |
| RREO ajustado por ausência do par na DCA | 1 | 5 | 6 |
| PIT do TCE-PR sem par nas duas fontes anteriores | 1 | 6 | 7 |
| **Total** | **399** | **399** | **798** |

A fragilidade fiscal (FF) usa 1 − RT/RC. RC é a receita corrente e RT reúne impostos, taxas e contribuições de melhoria. A divisão usa as contas do mesmo relatório e do mesmo ano. Uma diferença de perímetro entre relatórios pode mudar a razão. A escolha de uma fonte para o cálculo não certifica as contas municipais.

1. No [Siconfi](https://apidatalake.tesouro.gov.br/docs/siconfi/), usamos a DCA, Anexo I-C, receitas brutas realizadas, e o RREO, Anexo 01, acumulado até o sexto bimestre, inclusive a modalidade simplificada quando necessária. Reconferimos os 785 pares completos de contas da DCA com suas rubricas em centavos. Uma conta ausente permanece ausente.
2. Para o [PIT do TCE-PR](https://pit.tce.pr.gov.br/Dados/DadosConsulta/Consolidado), verificamos 798 arquivos municipais. Conferimos a entidade, os grupos das contas 5020 e 5030, a soma de 12 movimentos mensais e os acumulados de dezembro por período no XML de receitas consolidadas. Apenas 7 pares entraram como fonte final, sempre sem par anterior. A consulta de Peabiru de 2025, por exemplo, tem RC na DCA e falta RT. Não atribuímos zero.
3. A [reconsulta](reconsulta.json) cobriu 84 respostas do Tesouro em 32 casos de lacuna ou excesso e os 13 arquivos do PIT correspondentes às lacunas da DCA. Os hashes coincidiram. Os totais do MTE e os 399 valores do VAF de 2024 também foram reconferidos. O horário no HTML da [SEFA-PR](https://www.sefanet.pr.gov.br/FPM_DFC/Internet/frmConsultaIndFPM1.asp) pode mudar o hash do arquivo mesmo com os valores preservados.

### Como decidimos nos casos divergentes

A [regra aplicada](../../qa/conciliacao_fiscal.py) é uma **adaptação prospectiva da R13-v2** para esta candidata. Mantém a referência de 2015 a 2023 e evita depender de anos futuros na escolha. A [regra retrospectiva](../../analises/05-contas.md) usa vizinhos antes e depois do ano em exame. Essa diferença exige registro ao decidir sobre a próxima edição oficial.

- Para cada município, calculamos a mediana **h** de FF da DCA bruta menos FF do RREO, com três ou mais pares de 2015 a 2023. Somamos h à FF do RREO para aproximar o perímetro bruto. O valor não é um ajuste na arrecadação declarada.
- Se a distância entre a DCA e essa estimativa é de até 0,02 ponto de FF, mantemos a DCA. Acima do limite, o RREO precisa ter escala plausível e se aproximar mais da trajetória municipal. Em empate, permanece a DCA. Nas 13 lacunas, usamos o RREO ajustado se disponível e plausível com referência de trajetória. O PIT resolve os demais sete casos documentados.
- Para a escala, dividimos cada conta do RREO pela respectiva mediana disponível nos dois anos anteriores, exigindo ao menos uma observação. RC deve ficar entre 0,5 e 2 e RT entre 1/3 e 3. A referência de trajetória requer as duas observações anteriores da FF inicial. Usamos o painel histórico e, em 2024 como referência para 2025, a DCA bruta, seguida do RREO ou PIT quando necessário. A estimativa deve ficar entre 0 e 1.
- O código sinaliza RREO com `FF_AJUSTADA` e PIT com `FF_RECUPERADA`. Não houve interpolação. Em 2024, Guairaçá usa o PIT e Mirador usa o RREO simplificado ajustado. Em 2025, os dois usam o PIT.

**Atenção ao cenário líquido.** Uma [segunda consulta das DCA e dos RREO](deducoes.json) confirmou os mesmos documentos para seis casos. Descontar todas as deduções declaradas das receitas correntes brutas deixa saldo zero em Lupionópolis, Miraselva e Ventania em 2024 e em Nova Laranjeiras e Santa Lúcia em 2025. Em Miraselva em 2025 o saldo fica negativo. As somas dos grupos conferem, mas os documentos não permitem estabelecer a causa. A razão líquida alternativa ficou sem cálculo. A DCA **bruta** passou nos controles de composição e de comparação com o RREO ajustado nos seis casos. O aviso se restringe às respectivas consultas no portal.

### Sensibilidade e precisão

O [resumo fiscal](fiscal.json) traz as distâncias entre a FF selecionada e cada fonte bruta, além dos cenários abaixo. Contamos mudanças superiores a 10⁻¹⁰ ponto de FF. Cada cenário modifica uma condição por vez.

| Cenário | Mudanças em 2024 | Mudanças em 2025 |
|---|---:|---:|
| Limite 0,01 | 7 | 2 |
| Limite 0,02 de referência | 0 | 0 |
| Limite 0,03 | 1 | 0 |
| Limite 0,04 | 1 | 1 |
| Limite 0,05 | 3 | 1 |
| Vizinhos disponíveis até 2025 | 0 | 0 |
| Incluir o ano anterior na calibração quando posterior a 2023 | 0 | 10 |

No último cenário, a maior diferença foi de 0,001122 ponto de FF, arredondada para cima. No confronto com a DCA bruta de 2024, a mudança máxima de FF foi de 0,08336 ponto. Com peso de um quarto e os outros pilares fixos, isso equivale a aproximadamente 0,02084 ponto do IVEEM. Esse efeito mostra por que se conservam as decisões individuais.

No [CSV](decisoes.csv), `dca`, `rreo` e `pit` indicam presença do par e `origem` identifica a fonte usada. `ajuste_rreo` é h apenas nos casos aplicados. `liquida_nao_calculavel` marca os seis casos descritos acima. `sensivel_limiar` indica mudança em pelo menos um dos quatro limites alternativos e `sensivel_janela` considera a inclusão de vizinhos disponíveis. Os campos de marcação usam 1 para sim e 0 para não. O arquivo é UTF-8 com separador ponto e vírgula e ponto decimal.

A [segunda conta de 2024](decimal-2024.json) usou 40 dígitos decimais e cobriu todos os componentes nos 399 municípios. Diferença máxima no índice de 1,69 × 10⁻¹⁶ ponto e zero divergências acima de 10⁻¹⁰. Reutilizamos os insumos e o leitor do VAF. Esse teste mede consistência aritmética e não equivale a uma validação externa das fontes.

## Comparabilidade da RAIS

**Decisão para a variação 2023–2024**. Usar o estoque principal de vínculos em ambos os anos. A base comparativa de 2023 é recalculada para esse fim. A observação oficial de 2023 e os anos anteriores permanecem intactos. Em 2025, o emprego já segue o mesmo filtro. Ainda não há variação anual do IVEEM de 2025.

| Paraná em 31/12 | Ativos antes do filtro | Abandonados | Estoque principal | Diferença frente à Tabela 2 |
|---|---:|---:|---:|---:|
| 2022 | 3.461.341 | Indicador ausente | Indisponível neste arquivo | Não testada |
| 2023 | 3.607.518 | 29.449 | 3.578.069 | 0 |
| 2024 | 3.717.135 | 37.359 | 3.679.776 | 0 |
| 2025 | 3.846.728 | 40.491 | 3.806.237 | 0 |

A [nota técnica da RAIS](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-2025/nota-tecnica-rais-2025.zip), seção 16, item 1, descreve a categoria de vínculos abandonados. Comparamos o total antes de excluir a divisão 84 da CNAE com a [Tabela 2 do MTE](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-2025). A transição para o eSocial e possíveis revisões de registros ainda limitam a interpretação. Duas divulgações do MTE podem compartilhar erros.

A [recontagem](../../qa/revisar_rais.py) usou o município do estabelecimento e a divisão da subclasse da CNAE 2.0, recorrendo à classe na falta de subclasse válida. Uma primeira leitura apenas por classe havia parado em 2022. A regra do processamento arquivado recuperou a divisão pela subclasse. As matrizes de ativos de 2022 e 2023 reproduziram exatamente as 14.719 e 14.881 células não nulas históricas. Nos quatro anos, nenhuma divisão ficou sem identificação e não houve divergência entre as divisões válidas de classe e subclasse. Em 2022, a ausência do indicador de abandono impede estender retrospectivamente o novo filtro. Ausência do indicador não significa ausência desses vínculos.

O [estudo de comparabilidade](comparabilidade.json) conserva as demais fontes de cada ano, a conciliação de 2024 e os limites históricos. Compara as variações em 399 municípios, classificando diferenças de até 10⁻¹⁰ ponto como nulas.

- Misturar o IVEEM oficial de 2023 com a candidata filtrada de 2024 muda o sentido da variação em **14 municípios** frente ao recorte uniforme. A diferença absoluta máxima é 0,010979 ponto.
- Usar todos os ativos nos dois anos muda o sentido em 6 municípios frente ao estoque principal em ambos. A diferença absoluta máxima entre as variações é 0,008319 ponto.
- Trocar somente o filtro altera 345 resultados de 2023 e 364 de 2024. Os valores e as posições em revisão ficam fora do painel oficial.

## Como repetir

Usar os [requisitos e o formato das entradas](../../data/preparacao-candidata.md). As pastas ficam fora do repositório. A repetição exata requer as edições indicadas pelos hashes, inclusive a tabela histórica R13-v2 e os agregados históricos. Revisões nas fontes públicas podem impedir a reprodução dessa captura. O repositório contém controles, código e decisões. Não redistribui microdados da RAIS nem as notas candidatas.

```bash
python qa/test_atualizar.py -v
python qa/validar_candidata.py --self-test
python qa/conciliacao_fiscal.py "$COLETA" "$PIT" "$TAU_002" "$AUDITADA"
python qa/reconsultar_fontes.py "$NOVA_CONSULTA"
python qa/reconsultar_deducoes.py "$COLETA" "$NOVA_CONSULTA_DEDUCOES"
python qa/atualizar_bases.py "$RODADA" --insumos "$ENTRADAS" --ate 2025 --revisadas
python qa/conferir_parcial.py "$RODADA" 2024 --candidata
mkdir -p "$CONTROLE"
for ano in 2022 2023 2024 2025
do
  python qa/revisar_rais.py "$ano" > "$CONTROLE/rais-$ano.json"
done
python qa/comparabilidade.py "$ANTERIOR" "$FILTRADO" "$RODADA" "$CONTROLE" "$PONTE"
sha256sum -c verificacao/SHA256SUMS
```

`COLETA` contém as pastas de 2024 e 2025 com capturas Siconfi e conferências fiscais. `PIT` reúne os 798 ZIP de receitas. `TAU_002` identifica a tabela com SHA-256 registrado em [fiscal.json](fiscal.json). `ENTRADAS` reúne as cinco fontes por ano, sem FF pré-calculada. `ANTERIOR` contém os agregados de todos os ativos de 2022 a 2025 e os demais insumos históricos de 2023. `FILTRADO` contém o estoque principal de 2023. As demais variáveis apontam para novas pastas de saída. Em `CONTROLE`, a assinatura de cada matriz usa as linhas não nulas ordenadas por código IBGE e divisão numérica, no formato `código;divisão;contagem` com quebra LF.

A [automação](../../.github/workflows/atualizar-bases.yml) tenta reaplicar as decisões **apenas para as edições verificadas de 2024 e 2025**. Confere o arquivo de decisões, a captura do Siconfi, as lacunas, os arquivos do PIT necessários e o resultado fiscal. Um teste de alteração de um byte na cópia de uma DCA bloqueou a formação da candidata. Edições diferentes exigem nova conferência. O monitoramento mensal não publica notas automaticamente.
