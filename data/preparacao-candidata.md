# Atualização das bases e preparação de candidatas

O [painel público](https://iveem.com.br/verificacao/#fontes) mostra o último retrato incorporado ao site. Ao abrir a seção de fontes, a página faz uma requisição ao GitHub, sem credenciais e sem enviar perguntas da Marie, para procurar o [registro mais recente](https://github.com/LucasluftIVEEM/iveem-public/blob/monitoramento/verificacao/fontes.json). Se a resposta falhar ou for anterior à conferência salva, o painel mantém o arquivo local com a data da verificação. O botão permite alternar as conferências.

A referência é a edição 2026.12.22-r13-recup.1, de 2006 a 2023. **Conferida** indica que a fonte passou nos controles definidos para a coleta. **Preliminar** indica, por exemplo, uma razão fiscal da DCA que ainda exige conciliação. A inclusão de um novo ano depende de revisão científica, do tratamento das contas e da autorização de uso das fontes. Nenhum teste promove a candidata à série oficial.

## Calendário e arquivos

A [rotina histórica](../.github/workflows/reconsulta-fontes.yml) confere BCB, IBGE, Comex Stat e os 52 casos A03 no dia 5, às 12h23 UTC. A [rotina de atualização](../.github/workflows/atualizar-bases.yml) está agendada para o dia 5, às 12h43 UTC. Também admite execução manual no GitHub Actions. O horário é de agendamento e pode haver fila. Para cada ano civil encerrado após a referência, o programa tenta as cinco fontes. Uma interrupção em uma fonte não apaga as demais. Uma lacuna impede incorporar o ano à candidata e impede saltá-lo.

O trabalho de coleta tem acesso de leitura ao repositório. Um trabalho separado registra apenas `fontes.json` em `monitoramento`, restrito a execuções da ramificação principal. O histórico de commits conserva os retratos. O artefato agregado da execução tem retenção solicitada de 90 dias. Pedidos de incorporação executam apenas testes isolados. O servidor temporário descarta os arquivos de trabalho ao terminar. Uma rotina privada tenta reproduzir as candidatas e os ensaios parciais para revisão. O prazo de retenção é limitado. O repositório não armazena microdados, arquivos fiscais brutos ou escores candidatos.

## Controles das cinco fontes

| Fonte | Entrada e verificação | Limite |
|---|---|---|
| [RAIS](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/microdados-rais-e-caged) | Arquivo não identificado do MTE para PR ou Sul, via FTP. Agregação em memória por município e divisão da CNAE 2.0 dos vínculos ativos em 31/12. Suporte a agregados autorizados com manifesto. | O FTP pode estar indisponível e não autentica a edição. A Tabela 2 por HTTPS precisa confirmar o estoque do Paraná antes da exclusão da divisão 84. Esse controle não valida cada célula municipal. |
| [FINBRA/Siconfi](https://apidatalake.tesouro.gov.br/docs/siconfi/) | Consulta por município e ano da DCA I-C, receitas brutas realizadas, e do RREO 01 até o sexto bimestre, inclusive modalidade simplificada se necessário. Validação de chave, coluna, unidade em centavos, RC positiva e RT entre zero e RC. | Conta ausente permanece ausente. O painel informa quantas consultas retornaram as duas contas. Indisponibilidade de resposta não autoriza concluir que o município deixou de prestar contas. |
| [Comex Stat](https://api-comexstat.mdic.gov.br/cities) | Catálogo dos 399 códigos, exportações por município e checagem de FOB e kg contra os doze totais mensais estaduais. Só depois são atribuídos zeros a municípios sem linha de exportação. | Duas agregações da mesma API podem compartilhar erros de origem. |
| [BCB](https://dadosabertos.bcb.gov.br/dataset/1-taxa-de-cambio---livre---dolar-americano-venda---diario) | SGS 1, venda em reais por dólar, média das cotações disponíveis. Conferência de ano, datas únicas, cobertura mensal, extremos do calendário, quantidade e positividade. | A contagem anual plausível não certifica cada dia útil. |
| [SEFA-PR](https://www.sefanet.pr.gov.br/FPM_DFC/Internet/frmConsultaIndFPM1.asp) | Primeiro o recálculo definitivo e, quando esse não existe, o definitivo. Conferência do ano-base na coluna do VAF, dos 399 municípios e da positividade. | Não se aproveita uma prévia nem se troca o ano-base pelo exercício de vigência. |

Para o VAF, `sha256` identifica o HTML recebido, inclusive a hora de impressão. O campo `sha256_valores` identifica apenas as 399 linhas de código e VAF, no formato detalhado no [controle de 2024](../verificacao/vaf-2024.json). Comparar o mesmo ano-base e a mesma edição. A mudança do hash do HTML, isoladamente, não demonstra revisão dos valores.

### Decisão para 2024 e 2025

A [revisão fiscal e da RAIS](../verificacao/conciliacao/README.md) documenta os 798 casos, as exceções e o recorte de 2023 para medir a variação de 2024. A edição oficial de 2006 a 2023 continua disponível sem alterações. Para o emprego, o leitor usa a divisão da subclasse válida da CNAE e recorre à classe quando necessário. Divergências de divisão bloqueiam a nova coleta. Sem indicador de abandono no arquivo de 2022, não se extrapola o filtro.

A opção `--revisadas` é usada pelo monitor mensal. Para 2024 e 2025 sem arquivo de FF fornecido, ela [reaplica as decisões](../qa/reaplicar_fiscal.py) somente quando coincidem os hashes da conferência Siconfi, dos ZIP do PIT das lacunas, das decisões e do arquivo fiscal reconstruído. Uma alteração suspende a reutilização. O relatório distingue a cobertura inicial da DCA do total conciliado. Para outros anos, é preciso conferir novamente as contas. O procedimento da candidata usa a mediana fixa de 2015 a 2023 e os dois anos anteriores para a trajetória e a escala.

### Tratamento fiscal

A DCA fornece uma razão inicial de 1 − RT/RC. Também se conserva, na área restrita, a diferença para a razão bruta do RREO. Essas medidas podem ter perímetros distintos. A falta de uma conta, por si só, não autoriza o uso do RREO. O limiar ajustado da R13 exige descontar a diferença municipal habitual. Com 399 razões da DCA é possível ensaiar uma candidata preliminar. A equivalência fiscal precisa ser verificada antes da publicação. Para usar a conciliação documentada, selecionar `--revisadas` ou fornecer o arquivo de decisões descrito abaixo. As [regras históricas](../analises/05-contas.md) e os [cinco cenários de sensibilidade](../qa/verificar_limiares.py) continuam disponíveis.

### Escala e cálculo

O [código de coleta](../qa/fontes_anuais.py) usa as listas de 22 divisões sofisticadas e 19 expostas da [segunda implementação](../qa/ciencia/reconstruir.py). A divisão 84 sai do denominador. CP é o HHI ajustado para 86 divisões. BSOF é a parcela fora dos setores selecionados. A exposição combina a parcela de emprego exposta e as exportações em reais divididas pelo VAF.

O [gerador](../qa/atualizar_bases.py) usa os [extremos de 2006–2023](../ciencia/01-reconstrucao.json) para testar a extensão na mesma escala. Se surgir um novo extremo, registra `limites` e bloqueia a extensão. Reestimar os limites exige reprocessar a história e explicar o efeito. A média dos quatro pilares usa pesos iguais. O programa valida o esquema compact-v1, as chaves, as lacunas, os sinalizadores e as diferenças frente à referência. Uma diferença histórica superior a 10⁻¹⁰ impede a conclusão do teste.

## Execução reproduzível

Usar Python 3.12, lxml, openpyxl 3.1.5, defusedxml e 7-Zip atualizado. O diretório de saída deve ser novo, externo ao repositório e separado dos insumos. A coleta completa consulta centenas de relatórios fiscais. Antes de repetir, verificar se uma coleta autorizada já foi preservada.

```bash
python qa/test_atualizar.py -v
python qa/validar_candidata.py --self-test
python qa/atualizar_bases.py /area-privada/rodada-nova --monitorar --revisadas
python qa/atualizar_bases.py /area-privada/revisao --ate 2024 --insumos /area-privada/entradas
```

O diretório de entradas é opcional. Em cada subpasta de ano, a presença de arquivos preservados evita nova requisição para esses arquivos. O uso de `--insumos` constitui reprocessamento e não comprova a disponibilidade atual da fonte.

- `rais.csv` usa UTF-8, separador ponto e vírgula e os campos ano, codigo_ibge_7d, divisao_cnae e vinculos_ativos. Cada par município-divisão é único. A origem deve assegurar a completude da extração, incluindo a distinção entre zero e omissão.
- `ff.csv` usa o mesmo formato, com codigo_ibge_7d, ano, rc, rt, ajuste, ff, origem e evidencia. Há uma linha por município. RC e RT usam a mesma unidade, com ponto decimal. A razão é recalculada com o ajuste em pontos de FF. Só a origem rreo aceita ajuste diferente de zero. As outras origens aceitas são dca e tce. Conservar a decisão e a evidência de origem.
- Os arquivos acima exigem, respectivamente, `rais.csv.json` e `ff.csv.json`. Cada manifesto contém ano inteiro, sha256, proveniencia, licenca e tratamento. A partir de 2024, o manifesto da RAIS deve registrar também os inteiros `ativos_antes` e `abandonados`. O campo `sha256_fonte` identifica o arquivo do MTE. A planilha de controle é `rais-tabelas.xlsx`. A comparação de hashes detecta alteração em relação ao manifesto e não autentica o declarante.
- Podem ser reutilizadas as capturas `bcb.json`, `vaf.html`, `mdic/` e `siconfi/` produzidas pelo programa. Comparar edição, origem e direito de uso antes de reaproveitá-las. Uma pasta de saída parcial nunca serve de aprovação.

Quando há uma candidata, o programa grava candidato.json, manifesto.json, inventários de fonte e comparacao.json na área privada. A rechecagem, sempre com um destino novo, é feita assim.

```bash
python qa/validar_candidata.py --candidato /area-privada/revisao/candidato.json --manifesto /area-privada/revisao/manifesto.json --saida /area-privada/revisao/segunda-conferencia.json
```

## Teste retrospectivo

Para repetir o [ensaio de 2023](../verificacao/retrospectiva.json), fornecer os agregados originais `2023/rais.csv`, o VAF arquivado, o SGS 1 e a captura da API do MDIC do mesmo ano, além da tabela fiscal A24 03B de limiar 0,02. Os hashes das cinco referências são conferidos antes do recálculo.

```bash
python qa/atualizar_bases.py /area-privada/retrospectiva --insumos /area-privada/historico --repetir-2023 /area-privada/a24-03b.csv
```

O programa retirou 2023 da matriz, recalculou as quatro dimensões e o IVEEM com os parâmetros históricos e comparou os resultados dos 399 municípios. A diferença absoluta máxima no índice foi 3,33 × 10⁻¹⁶. Os sinalizadores foram preservados. Esse ensaio usa agregados e tratamentos históricos e não testa, por si só, a chegada de novos microdados ou a validade prospectiva do índice.

## Ampliação anual a partir de 2024

O [calendário](../qa/calendario_anual.py) usa a data civil do Paraná. Em cada rodada, o último ano elegível é o ano anterior. Os dados do exercício aberto ficam em uma pasta separada. A contagem de cotações do BCB e a de meses consecutivos de exportações do estado servem apenas para acompanhamento. A rotina não anualiza dados parciais. A primeira tentativa de calcular 2026 está programada para 5 de janeiro de 2027, sem garantia de que as cinco fontes já estejam completas nessa data.

A execução pública mensal verifica todos os exercícios encerrados desde a edição de referência e conserva um relatório por commit. O relatório traz o ano em curso, a primeira tentativa programada, a data da verificação, as lacunas e a disponibilidade de cálculos. Falta de conexão, atraso de uma fonte e reprovação nas verificações podem impedir o avanço. Uma data de consulta não é a data de publicação da fonte. A escala histórica, o último exercício oficial e os arquivos de referência precisam ser revistos a cada nova edição homologada.

### Como são tratados os resultados

1. **Exercício em andamento.** A rotina não produz IVEEM anual.
2. **Ensaio parcial.** Em cada ano encerrado, se RAIS, Comex Stat, BCB e VAF passaram nas verificações e a DCA tem cobertura incompleta sem falhas técnicas pendentes, a rotina ensaia o cálculo apenas nos municípios com o par fiscal bruto. O arquivo local `teste-parcial.json` fica separado por ano. Se a DCA cobre 399 municípios e falta um exercício anterior, o ano recebe a situação `intervalo` e pode ser testado isoladamente com a DCA bruta. Uma segunda conta decimal precisa conferir antes de registrar a rodada automática. Para cada ensaio, o relatório só informa a situação, a quantidade calculada e o hash. Não há ranking, substituição de contas ou preenchimento das demais cidades.
3. **Candidata.** Somente uma sequência de anos completos, com os 399 municípios e os limites históricos respeitados, pode formar uma extensão. O programa recalcula os componentes, valida a grade, compara o histórico e identifica a candidata por SHA-256. A DCA sem conciliação continua preliminar.
4. **Revisão privada.** No dia 6 de cada mês às 12h43 UTC, uma segunda rotina verifica o relatório público. Quando há uma candidata ou um ensaio parcial e ainda não há uma cópia válida com mais de 31 dias de retenção restante, a rotina tenta reproduzir o cálculo com uma versão fixa do código. O [controle de retenção](../qa/retencao.py) confere cada hash e a preservação da série. Só copia os relatórios e cálculos previstos para o arquivo privado. O prazo solicitado para o artefato é de 90 dias. Mudança nas fontes, falha de acesso ou divergência de cálculo interrompem esse arquivamento. A rotina não aprova nem publica os escores.
5. **Edição oficial.** A conciliação fiscal, a leitura das limitações, a conferência dos direitos de uso e a revisão científica precedem qualquer decisão de incorporar novos anos. Anos posteriores ainda são consultados se um anterior estiver bloqueado.

### Controles da RAIS e das contas do Paraná

O FTP do MTE usa caracteres fora de UTF-8 em sua listagem. O leitor trata os arquivos históricos separados por ponto e vírgula e o CSV com aspas e vírgulas observado nas edições de 2024 e 2025. Os campos que terminam em “Código” são identificados pela coluna completa. O recorte utiliza Município do estabelecimento e distingue Município Trab. Para volumes grandes, lê três trechos pelo protocolo FTP e confere o tamanho, a descompactação e o esquema. O arquivo original e o CSV agregado têm hashes distintos. A classificação fiscal e o período de transição da RAIS para o eSocial continuam exigindo atenção.

Para os anos novos, o leitor seleciona vínculos ativos em 31 de dezembro, exige o indicador de abandono e retira aqueles marcados com 1. O MTE descreve a separação na [Nota Técnica da RAIS de 2025](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-2025/nota-tecnica-rais-2025.zip), seção 16, item 1. São registros sem desligamento formal, sem remuneração informada no ano e com o CNPJ do empregador em situação diferente de ativa. A soma municipal antes de retirar a administração pública tem de coincidir com a linha Paraná na coluna do ano da Tabela 2. Falta de indicador, mudança de leiaute ou diferença no total impede aceitar a fonte. A reprodução da edição histórica continua usando o agregado arquivado na pesquisa.

O [PIT do TCE-PR](https://pit.tce.pr.gov.br/Dados/DadosConsulta/Consolidado) fornece uma verificação adicional. A coleta mensal busca os casos sem o par da DCA quando há até 40 lacunas. Acima disso, o relatório da DCA permanece disponível para exame. O estudo separado de 2024 e 2025 cobriu todos os 798 registros. Em arquivos ZIP anuais, o leitor busca os pacotes de receitas municipais, valida os CRCs e usa os valores acumulados de dezembro no XML consolidado. As contas 5020 e 5030 são confrontadas com os grupos que as compõem e com os valores da DCA e do RREO em centavos. Rubricas ausentes não são registradas como zeros. O cadastro de Munhoz de Melo, código IBGE 4116307, consta como Munhoz de Mello no PIT, código 16307 e entidade 12402. A exceção de grafia vale apenas para essa identificação.

O [confronto PIT](../verificacao/confronto-pit.json) mede a diferença simples na razão de fragilidade fiscal. A [triagem prospectiva](../verificacao/triagem-fiscal.json) é um teste diferente. Para cada município com pelo menos três observações históricas, subtrai da diferença assinada de FF entre DCA e RREO a mediana das diferenças de 2015 a 2023. Valores absolutos acima de 0,02 merecem revisão. A mediana foi fixada antes dos dois anos testados. A triagem não executa todas as decisões da R13 e não determina qual conta está correta.

Para reproduzir os controles, substitua os caminhos pelos da área autorizada. A conferência de um ensaio parcial usa os agregados da RAIS identificados pelo manifesto e exige o arquivo do ensaio. O cálculo em decimal reutiliza os mesmos insumos, a grade e a extração do VAF. O arquivo fiscal de referência é a tabela A24 03B de limiar 0,02. A opção `--revisao` produz uma planilha interna em caminho novo fora do repositório.

```bash
python qa/atualizar_bases.py /area-privada/rodada --monitorar
python qa/pit_anual.py 2024 /area-privada/rodada/2024/conferencia-fiscal.json /area-privada/pit
python qa/pit_anual.py 2025 /area-privada/rodada/2025/conferencia-fiscal.json /area-privada/pit
python qa/triagem_fiscal.py /area-privada/rodada /area-privada/a24-03b.csv --revisao /area-privada/triagem.csv
python qa/conferir_parcial.py /area-privada/rodada 2024
```


### Comparações iniciais da rodada de 29/12/2026, antes da conciliação

O [controle da RAIS](../qa/ponte_rais.py) confere os agregados com e sem o filtro de abandono, as somas por divisão e a publicação do MTE. A pasta anterior contém a subpasta de 2023 com os arquivos históricos do recálculo e as subpastas de 2024 e 2025 com agregados de todos os ativos e manifestos. A pasta filtrada contém o agregado de 2023 com o indicador de abandono igual a zero e o manifesto. A rodada reúne os insumos filtrados de 2024 e 2025, o ensaio de 2024 e os arquivos de controle. A medição de sensibilidade usa os mesmos limites e congela os demais componentes de cada ano.

O [cenário do PIT](../qa/cenario_pit.py) é uma análise separada. Usa o PIT para todos os municípios de 2024 e confere os hashes contra o inventário da rodada. Cada diferença no índice tem de corresponder a um quarto da diferença na FF, com tolerância de 10⁻¹⁰. Se faltar qualquer município, a comparação é interrompida. O parâmetro opcional `--revisao` guarda os escores experimentais apenas em arquivo novo fora do repositório. O retrato e o calendário públicos não importam essas simulações.

```bash
python qa/ponte_rais.py /area-privada/anterior /area-privada/filtrada /area-privada/rodada
python qa/cenario_pit.py /area-privada/rodada /area-privada/pit
```

O [relatório de 29/12](../verificacao/README.md) distingue as reconsultas, os reprocessamentos de dados preservados, a simulação de virada do ano e os testes com insumos reais. O histórico operacional em `monitoramento` pode conter também conferências consolidadas manualmente. O título de cada commit distingue essas conferências das execuções agendadas.
