# IVEEM · Conferências de 28 e 29 de dezembro de 2026

Horário de Brasília. Os arquivos de coleta usam UTC. A série de referência é 2026.12.22-r13-recup.1.

## 03 · Respostas da Marie

[Abrir a busca](https://iveem.com.br/verificacao/#marie) · [Pareceres e referências](marie.json) · [Planilha](../analises/03-matriz.csv) · [Escopo e cálculos](../analises/03-marie.md)

Foram examinadas as 358 respostas do catálogo em português do Brasil. Cada ficha apresenta a pergunta, a resposta, o parecer interno assistido por IA e as referências. Quatro redações foram corrigidas nas 12 opções de idioma. Veja [faq-034](https://iveem.com.br/verificacao/#faq-034), [M039](https://iveem.com.br/verificacao/#M039), [M044](https://iveem.com.br/verificacao/#M044) e [M068](https://iveem.com.br/verificacao/#M068).

Os testes do formulário verificaram o texto principal e o link para a ficha em 4.296 consultas. O controle dos 3.938 pares de respostas traduzidas compara sequências de algarismos. Nenhum desses testes certifica equivalência semântica em todas as línguas, resposta a qualquer frase livre ou revisão independente por pares.

## 08 · Atualização das bases

[Abrir o painel](https://iveem.com.br/verificacao/#fontes) · [Arquivo da conferência](fontes.json) · [Código e método](../data/preparacao-candidata.md) · [Execuções mensais](https://github.com/LucasluftIVEEM/iveem-public/actions/workflows/atualizar-bases.yml)

### Decisões da revisão de 29/12

**[Conciliação fiscal e comparabilidade da RAIS](conciliacao/README.md)** · [Decisões em 798 registros](conciliacao/decisoes.csv) · [Comparação dos recortes](conciliacao/comparabilidade.json)

| Fonte da FF após a revisão | 2024 | 2025 |
|---|---:|---:|
| DCA | 392 | 383 |
| RREO ajustado | 6 | 10 |
| PIT do TCE-PR | 1 | 6 |
| Total | 399 | 399 |

Em 2024, a candidata em revisão cobre os 399 municípios. Em 2025, falta o VAF definitivo. As contas fiscais dos dois anos foram conciliadas. Para comparar 2023 e 2024, aplicamos o estoque principal da RAIS nos dois anos. Usar critérios distintos mudaria o sentido da variação em 14 municípios. A série oficial até 2023 permanece preservada.

A consulta por município apresenta a origem usada em cada ano e sinaliza os [seis casos](conciliacao/deducoes.json) que inviabilizam apenas a razão líquida alternativa. Os números da coleta abaixo medem a cobertura antes das decisões. Os ensaios com DCA bruta e PIT isolado continuam disponíveis para análise de sensibilidade.

| Indicador da coleta | 2024 | 2025 |
|---|---:|---:|
| DCA com receita corrente e tributária | 397 | 388 |
| RREO com as duas contas | 396 | 392 |
| Municípios com os dois pares | 395 | 387 |
| Sem par na DCA e no RREO | 1 | 6 |
| Falhas técnicas remanescentes nas consultas fiscais | 0 | 0 |
| Meses conciliados no Comex Stat | 12 | 12 |
| Municípios com registro de exportação | 231 | 234 |
| Cotações do dólar no SGS 1 | 253 | 252 |
| Municípios com VAF definitivo verificado | 399 | 0 |
| RAIS por município e divisão da CNAE | 399 | 399 |

As consultas fiscais cobrem 399 municípios em cada ano. Cobertura de ambos os pares não implica igualdade de saldos. As tentativas que falharam inicialmente foram refeitas. Mirador em 2024 e cinco municípios em 2025 dispõem do par do RREO sem o da DCA. Guairaçá em 2024 e seis municípios em 2025 estão sem par nas duas consultas. Os códigos por relatório estão em [fontes.json](fontes.json).

## Ampliação para 2024, 2025 e 2026 · 29 de dezembro de 2026

A série oficial segue de 2006 a 2023. Esta conferência combina as respostas fiscais e comerciais preservadas na rodada de 29/12 com a reconsulta das lacunas, novas extrações da RAIS e a checagem do VAF. A hora no [relatório](fontes.json) identifica o processamento. Os horários de publicação e de coleta variam entre fontes. A página consulta o relatório de monitoramento ao abrir. O retrato do site continua disponível se o GitHub estiver indisponível ou tiver um relatório anterior.

### Emprego formal

O leitor passou a reconhecer a codificação do catálogo FTP, o formato CSV e o código do município do estabelecimento. O primeiro teste com todos os vínculos ativos superestimou o estoque principal. A seção 16 da [nota técnica do MTE](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-2025/nota-tecnica-rais-2025.zip) explica a segregação dos vínculos classificados como abandonados. A nova extração reproduziu os totais da Tabela 2 das [planilhas de 2025](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-2025) e os de 2023 e 2024 na [edição de 2024](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-2024).

| Vínculos em 31/12 no Paraná | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Ativos antes do filtro | 3.607.518 | 3.717.135 | 3.846.728 |
| Classificados como abandonados | 29.449 | 37.359 | 40.491 |
| Estoque principal e total publicado pelo MTE | 3.578.069 | 3.679.776 | 3.806.237 |
| Diferença após a separação | 0 | 0 | 0 |

A divisão 84 da CNAE sai depois dessa verificação. O controle é estadual e usa uma segunda divulgação da mesma fonte. A conferência de totais não certifica cada célula municipal.

**Comparabilidade com 2023.** O agregado histórico inclui o grupo separado no novo recorte. Mantendo o restante fixo, o [teste de sensibilidade](rais.json) indicou mudança superior a 10⁻¹⁰ ponto em 345 dos 399 resultados de 2023. A diferença média absoluta foi 0,000675 e a máxima foi 0,010979. Nos 397 pares do ensaio de 2024, os valores foram 0,000790 e 0,011574. A [comparação com 399 municípios](conciliacao/comparabilidade.json) resolveu o recorte desta candidata. Nenhuma nota histórica mudou.

### Ensaios anteriores à conciliação

- **2024.** O [ensaio com DCA bruta](ensaio-2024.json) cobriu 397 municípios. Faltou o par de receitas da DCA em Guairaçá e Mirador. Mirador tem o par no RREO simplificado. Uma segunda conta com 40 dígitos decimais, os mesmos insumos e o mesmo leitor do VAF encontrou diferença máxima de 1,65 × 10⁻¹⁶ ponto no índice. A repetição reproduziu o arquivo por SHA-256. Essa verificação mede consistência aritmética. O [novo teste decimal](conciliacao/decimal-2024.json) cobre os 399 municípios após a conciliação.
- **2025.** Faltaram 11 pares da DCA. A consulta à SEFA-PR retornou ausência de índice definitivo para o ano-base. Não houve cálculo anual do IVEEM.
- **2026.** O exercício ainda estava aberto, com 11 meses consecutivos do Comex Stat e 247 cotações do SGS 1 até 29/12. A primeira tentativa de fechamento está programada para 05/01/2027. A disponibilidade depende das cinco fontes.

### Perímetro das contas fiscais

A [planilha de disponibilidade](cobertura-fiscal.csv) mostra as duas contas por município e por ano. O [confronto com o PIT do TCE-PR](confronto-pit.json) conferiu 798 pares de receita corrente e tributária. Os dois totais em centavos coincidiram com a DCA bruta em 3 de 397 casos em 2024 e 2 de 388 em 2025. Com o RREO, a coincidência foi de 313 em 396 e 339 em 392. Diferenças na forma de contabilizar deduções podem afetar essa comparação.

No [cenário alternativo de 2024](cenario-pit.json), usamos o PIT para os 399 municípios, sem misturar fontes fiscais. Nas 397 cidades com DCA, a diferença absoluta entre os índices teve média de 0,002640, mediana de 0,002411 e máximo de 0,018714 ponto. Em 11 casos ultrapassou 0,005 ponto. O cenário é experimental e não integra uma candidata.

A [triagem em relação ao histórico](triagem-fiscal.json) comparou a diferença de fragilidade fiscal entre DCA e RREO com a mediana de cada município de 2015 a 2023. Excederam 0,02 ponto, em valor absoluto, 7 dos 395 pares em 2024 e 9 dos 387 em 2025. Os 16 casos foram examinados na [conciliação](conciliacao/fiscal.json). O teste não identifica, por si só, qual fonte adotar nem demonstra erro de prestação de contas.

A rotina do dia 5 consulta as cinco fontes para cada exercício encerrado. Uma lacuna em ano anterior permite ensaios isolados e impede estender a série por cima dela. A rotina privada do dia 6 tenta reproduzir cálculos novos ou perto do vencimento. Divulgamos controles agregados e a origem das decisões por município sem os escores em revisão. Os testes de mudança de ano e de falhas usam casos simulados. Consulte o [procedimento e os requisitos](../data/preparacao-candidata.md).


O [teste retrospectivo](retrospectiva.json) reconstituiu 2023 para os 399 municípios usando insumos históricos de referência. O erro máximo no IVEEM foi de 3,33 × 10⁻¹⁶. O teste exercita o processamento dos agregados, os cálculos e o confronto com a referência. Os controles de falhas e de extensão sintética em pasta temporária são separados desse ensaio real.

## Histórico da primeira coleta automática de 29 de dezembro

A [execução no GitHub](https://github.com/LucasluftIVEEM/iveem-public/actions/runs/52424401506) terminou nas duas etapas. A [saída preservada](https://github.com/LucasluftIVEEM/iveem-public/blob/b96e9122c1523050e142abcb19dfe44054b60e6e/verificacao/fontes.json) confirma as contagens de cobertura. Os hashes fiscais, do Comex Stat e do BCB coincidiram nos dois anos. A primeira execução registrou a RAIS como pendente. Na coleta local, o FTP não respondeu e as planilhas gerais não ofereciam o recorte necessário.

O HTML do VAF de 2024 traz a hora de emissão. A primeira coleta automática só registrou o hash do arquivo, portanto a igualdade dos valores daquela execução não pode ser comprovada a partir dele. Em [duas coletas locais](vaf-2024.json), a única linha diferente foi a da data e hora. Os 399 valores municipais coincidiram. A partir desta revisão preservamos tanto o hash do arquivo quanto o dos valores ordenados por código. O teste adicional varia separadamente a emissão, a ordem e uma observação. Naquela etapa, os 12 testes locais passaram. A ampliação posterior totaliza 27 testes.

No painel, o visitante pode alternar entre o relatório do site e o do GitHub. Quando o relatório anterior à inclusão das listas por município não traz os códigos, a página só usa a lista do site se a conferência fiscal tiver o mesmo SHA-256. A tradução nativa do catálogo continua imediata. Quando o modelo opcional do navegador exige download, a instalação pode ser iniciada pelo botão de tradução no dispositivo.

## Como conferir

Os [testes e suas contagens](testes.json) acompanham os arquivos. Para a interface, iniciar um servidor local na raiz com `python -m http.server 8765 --bind 127.0.0.1`. Usar Python 3.12 com lxml, Playwright e Chromium, além de Node.js. Os demais requisitos e o acesso controlado aos insumos estão no procedimento de atualização.

```bash
python qa/pareceres.py
python qa/consultas_marie.py
python qa/marie_ciencia.py
python qa/marie_motivacao.py
python qa/verificacao_site.py
python qa/test_atualizar.py -v
python qa/validar_candidata.py --self-test
python qa/validar_painel.py --testar
sha256sum -c verificacao/SHA256SUMS
```

O arquivo de integridade desta pasta corresponde ao retrato versionado na ramificação principal. A ramificação de monitoramento guarda relatórios operacionais posteriores e pode ter uma data distinta.
