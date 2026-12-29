# Atualização das bases e preparação de candidatas

O [painel público](https://iveem.com.br/verificacao/#fontes) mostra o último retrato incorporado ao site. O botão de consulta faz uma requisição ao GitHub, sem credenciais e sem enviar perguntas da Marie, para procurar o [registro mais recente](https://github.com/LucasluftIVEEM/iveem-public/blob/monitoramento/verificacao/fontes.json). Se não houver resposta, o painel mantém o arquivo local com a data da verificação.

A referência é a edição 2026.12.22-r13-recup.1, de 2006 a 2023. **Conferida** indica que a fonte passou nos controles definidos para a coleta. **Preliminar** indica, por exemplo, uma razão fiscal da DCA que ainda exige conciliação. A inclusão de um novo ano depende de revisão científica, do tratamento das contas e da autorização de uso das fontes. Nenhum teste promove a candidata à série oficial.

## Calendário e arquivos

A [rotina histórica](../.github/workflows/reconsulta-fontes.yml) confere BCB, IBGE, Comex Stat e os 52 casos A03 no dia 5, às 12h23 UTC. A [rotina de atualização](../.github/workflows/atualizar-bases.yml) está agendada para o dia 5, às 12h43 UTC. Também admite execução manual no GitHub Actions. O horário é de agendamento e pode haver fila. Para cada ano civil encerrado após a referência, o programa tenta as cinco fontes. Uma interrupção em uma fonte não apaga as demais. A falta de dados bloqueia o cálculo daquele ano e a extensão que criaria um intervalo.

O trabalho de coleta tem acesso de leitura ao repositório. Um trabalho separado registra apenas `fontes.json` em `monitoramento`, restrito a execuções da ramificação principal. O histórico de commits conserva os retratos. O artefato agregado da execução tem retenção solicitada de 90 dias. Pedidos de incorporação executam apenas testes isolados. O servidor temporário descarta os arquivos de trabalho ao terminar. Para conservar uma candidata para análise, execute a rotina em área autorizada e persistente. O repositório não armazena microdados, arquivos fiscais brutos ou escores candidatos.

## Controles das cinco fontes

| Fonte | Entrada e verificação | Limite |
|---|---|---|
| [RAIS](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/microdados-rais-e-caged) | Arquivo não identificado do MTE para PR ou Sul, via FTP. Agregação em memória por município e divisão da CNAE 2.0 dos vínculos ativos em 31/12. Suporte a agregados autorizados com manifesto. | O FTP pode estar indisponível e não autentica a edição. A planilha pública de síntese, quando localizada por HTTPS, é registrada à parte. Ela não fornece a matriz necessária. |
| [FINBRA/Siconfi](https://apidatalake.tesouro.gov.br/docs/siconfi/) | Consulta por município e ano da DCA I-C, receitas brutas realizadas, e do RREO 01 até o sexto bimestre, inclusive modalidade simplificada se necessário. Validação de chave, coluna, unidade em centavos, RC positiva e RT entre zero e RC. | Conta ausente permanece ausente. O painel informa quantas consultas retornaram as duas contas. Indisponibilidade de resposta não autoriza concluir que o município deixou de prestar contas. |
| [Comex Stat](https://api-comexstat.mdic.gov.br/cities) | Catálogo dos 399 códigos, exportações por município e checagem de FOB e kg contra os doze totais mensais estaduais. Só depois são atribuídos zeros a municípios sem linha de exportação. | Duas agregações da mesma API podem compartilhar erros de origem. |
| [BCB](https://dadosabertos.bcb.gov.br/dataset/1-taxa-de-cambio---livre---dolar-americano-venda---diario) | SGS 1, venda em reais por dólar, média das cotações disponíveis. Conferência de ano, datas únicas, cobertura mensal, extremos do calendário, quantidade e positividade. | A contagem anual plausível não certifica cada dia útil. |
| [SEFA-PR](https://www.sefanet.pr.gov.br/FPM_DFC/Internet/frmConsultaIndFPM1.asp) | Primeiro o recálculo definitivo e, quando esse não existe, o definitivo. Conferência do ano-base na coluna do VAF, dos 399 municípios e da positividade. | Não se aproveita uma prévia nem se troca o ano-base pelo exercício de vigência. |

Para o VAF, `sha256` identifica o HTML recebido, inclusive a hora de impressão. O campo `sha256_valores` identifica apenas as 399 linhas de código e VAF, no formato detalhado no [controle de 2024](../verificacao/vaf-2024.json). Comparar o mesmo ano-base e a mesma edição. A mudança do hash do HTML, isoladamente, não demonstra revisão dos valores.

### Tratamento fiscal

A DCA fornece uma razão inicial de 1 − RT/RC. Também se conserva, na área restrita, a diferença para a razão bruta do RREO. Essas medidas podem ter perímetros distintos. A rotina nunca substitui automaticamente uma lacuna pelo RREO nem interpreta a diferença bruta como o limiar ajustado da R13. Com 399 razões da DCA é possível ensaiar uma candidata preliminar. A equivalência fiscal precisa ser verificada antes da publicação. Para usar a conciliação documentada, fornecer o arquivo de decisões descrito abaixo. As [regras históricas](../analises/05-contas.md) e os [cinco cenários de sensibilidade](../qa/verificar_limiares.py) continuam disponíveis.

### Escala e cálculo

O [código de coleta](../qa/fontes_anuais.py) usa as listas de 22 divisões sofisticadas e 19 expostas da [segunda implementação](../qa/ciencia/reconstruir.py). A divisão 84 sai do denominador. CP é o HHI ajustado para 86 divisões. BSOF é a parcela fora dos setores selecionados. A exposição combina a parcela de emprego exposta e as exportações em reais divididas pelo VAF.

O [gerador](../qa/atualizar_bases.py) usa os [extremos de 2006–2023](../ciencia/01-reconstrucao.json) para testar a extensão na mesma escala. Se surgir um novo extremo, registra `limites` e bloqueia a extensão. Reestimar os limites exige reprocessar a história e explicar o efeito. A média dos quatro pilares usa pesos iguais. O programa valida o esquema compact-v1, as chaves, as lacunas, os sinalizadores e as diferenças frente à referência. Uma diferença histórica superior a 10⁻¹⁰ impede a conclusão do teste.

## Execução reproduzível

Usar Python 3.12, lxml e 7-Zip atualizado. O diretório de saída deve ser novo, externo ao repositório e separado dos insumos. A coleta completa consulta centenas de relatórios fiscais. Antes de repetir, verificar se uma coleta autorizada já foi preservada.

```bash
python qa/test_atualizar.py -v
python qa/validar_candidata.py --self-test
python qa/atualizar_bases.py /area-privada/rodada-nova
python qa/atualizar_bases.py /area-privada/revisao --ate 2024 --insumos /area-privada/entradas
```

O diretório de entradas é opcional. Em cada subpasta de ano, a presença de arquivos preservados evita nova requisição para esses arquivos. O uso de `--insumos` constitui reprocessamento e não comprova a disponibilidade atual da fonte.

- `rais.csv` usa UTF-8, separador ponto e vírgula e os campos ano, codigo_ibge_7d, divisao_cnae e vinculos_ativos. Cada par município-divisão é único. A origem deve assegurar a completude da extração, incluindo a distinção entre zero e omissão.
- `ff.csv` usa o mesmo formato, com codigo_ibge_7d, ano, rc, rt, ajuste, ff, origem e evidencia. Há uma linha por município. RC e RT usam a mesma unidade, com ponto decimal. A razão é recalculada com o ajuste em pontos de FF. Só a origem rreo aceita ajuste diferente de zero. As outras origens aceitas são dca e tce. Conservar a decisão e a evidência de origem.
- Os arquivos acima exigem, respectivamente, `rais.csv.json` e `ff.csv.json`. Cada manifesto contém ano inteiro, sha256, proveniencia, licenca e tratamento. A comparação de hashes detecta alteração em relação ao manifesto e não autentica o declarante.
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
