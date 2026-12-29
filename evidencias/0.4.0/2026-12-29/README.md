# IVEEM Paraná · Respostas da Marie e atualização das bases

**Suplemento de 29 de dezembro de 2026** · [Pareceres da Marie](https://iveem.com.br/verificacao/#marie) · [Situação das fontes](https://iveem.com.br/verificacao/#fontes) · [Versão publicada 8d4ec9c](https://github.com/LucasluftIVEEM/iveem-public/tree/8d4ec9ce9b5fdb84527a6a67c5d0ffc73822e6a8/verificacao)

A série oficial mantém a edição 2026.12.22-r13-recup.1, de 2006 a 2023. O portal passou a mostrar os pareceres individuais e o resultado da coleta das cinco fontes. **Os anos de 2024 e 2025 continuam fora da série.** Nenhum valor estimado foi incluído para preencher as lacunas encontradas nesta rodada.

## 03 · O que a Marie responde

[358 pareceres em CSV](03-marie/03-matriz.csv) · [Referências e fichas em JSON](03-marie/marie.json) · [Catálogo nos 12 idiomas](03-marie/catalogo-12-idiomas.csv) · [Testes em produção](03-marie/consultas-em-producao.txt)

A revisão interna assistida por IA examinou as 358 respostas do catálogo em português do Brasil. Foram registradas 572 remissões a 69 referências. Quatro respostas receberam correções nas 12 opções de idioma.

| Ficha | Ponto esclarecido |
|---|---|
| [faq-034](https://iveem.com.br/verificacao/#faq-034) | Acesso ao código, aos resultados e aos insumos necessários à reprodução |
| [M039](https://iveem.com.br/verificacao/#M039) | Classificação da CNAE a dois dígitos como divisão |
| [M044](https://iveem.com.br/verificacao/#M044) | Efeito de uma transferência quando a receita tributária é nula |
| [M068](https://iveem.com.br/verificacao/#M068) | Disponibilidade de rubricas fiscais agregadas por ano e município |

O teste do formulário em produção comparou a resposta e o link da ficha em 4.296 consultas, com 358 acertos por idioma. Em cada linha do registro, `[]` representa a lista vazia de falhas. Ensaios adicionais cobriram [336 consultas municipais e especializadas](03-marie/testes-cientificos.json) e [31 formulações de propósito e 16 controles](03-marie/motivacao.txt). A ficha [M164](https://iveem.com.br/verificacao/#M164) explica a motivação para criar o índice.

A avaliação cobre o catálogo e os casos exercitados. Verificar o texto esperado, o encaminhamento e os algarismos não garante equivalência de sentido em cada tradução. Não houve revisão externa por pares. Consulte o [escopo e as limitações das verificações científicas](https://github.com/LucasluftIVEEM/iveem-public/blob/8d4ec9ce9b5fdb84527a6a67c5d0ffc73822e6a8/analises/03-marie.md).

## 08 · O que já pode ser atualizado

[Planilha por município](08-bases/cobertura-municipal.csv) · [Relatório do portal](08-bases/fontes.json) · [Primeira coleta pelo GitHub](08-bases/primeira-execucao-github.json) · [Rechecagem local](08-bases/conferencia-local.json) · [Método](https://github.com/LucasluftIVEEM/iveem-public/blob/8d4ec9ce9b5fdb84527a6a67c5d0ffc73822e6a8/data/preparacao-candidata.md)

| Cobertura observada na coleta | 2024 | 2025 |
|---|---:|---:|
| Municípios consultados no Paraná | 399 | 399 |
| Receita corrente e tributária na declaração anual (DCA) | 397 | 388 |
| Mesmo par de contas no relatório orçamentário (RREO) | 396 | 392 |
| Par disponível nos dois relatórios | 395 | 387 |
| Sem o par em qualquer dos relatórios | 1 | 6 |
| Meses conciliados no Comex Stat | 12 | 12 |
| Cotações diárias do dólar no BCB | 253 | 252 |
| Municípios com VAF definitivo conferido | 399 | 0 |
| RAIS por município e divisão da CNAE | Pendente | Pendente |

Na planilha, cada linha representa um município em um ano. Os campos `par_dca` e `par_rreo` indicam se as duas contas foram recuperadas e passaram nos controles da coleta. Um “não” indica uma lacuna na consulta. Isso não equivale a receita zero nem prova omissão do município. A presença dos dois pares tampouco prova que os saldos sejam iguais. A planilha cruza as listas de lacunas do portal com o catálogo de códigos IBGE.

O acesso aos vínculos da RAIS por FTP falhou na coleta local e as planilhas de síntese não tinham o recorte necessário. A SEFA-PR não apresentou VAF definitivo de 2025. Para 2024, [duas capturas locais](08-bases/vaf-2024.json) coincidiram nos 399 valores, apesar da hora de emissão diferente. A primeira coleta do GitHub preservou somente o hash do HTML do VAF e a cobertura, o que impede comparar os valores dessa execução. Os hashes fiscais, de exportações e de câmbio coincidiram entre os relatórios nos dois anos.

A [coleta inicial no GitHub](https://github.com/LucasluftIVEEM/iveem-public/actions/runs/52424401506) usou a versão 5805e2a. As etapas de coleta e registro terminaram com sucesso. A [rotina](https://github.com/LucasluftIVEEM/iveem-public/actions/workflows/atualizar-bases.yml) está agendada para o dia 5 de cada mês às 12h43 UTC. O registro automático publica o estado das fontes. Uma extensão da série exige revisão científica antes da publicação.

O [teste de 2023](08-bases/retrospectiva.json) usou os agregados históricos de referência e recalculou os 399 municípios. A maior diferença absoluta no IVEEM foi 3,33 × 10⁻¹⁶, abaixo da tolerância de 10⁻¹⁰. Esse ensaio verifica o processamento dos agregados. Os [12 testes da automação](08-bases/testes-automacao.txt) cobrem também cenários simulados.

## Conferência do portal e dos arquivos

- As [sete execuções da versão publicada](00-portal/execucoes-github.json) terminaram com sucesso. Os [23 arquivos examinados no domínio](00-portal/site-e-github.txt) coincidiram com o código publicado. A [série em produção](00-portal/serie-em-producao.txt) manteve a referência.
- O [painel](00-portal/painel-em-producao.txt) foi testado nas 12 opções de idioma em larguras de 320, 360 e 1.360 pixels CSS. A [alternância entre os dois relatórios](08-bases/alternancia-em-producao.txt) preservou as listas municipais. As listas anteriores ausentes no GitHub só são recuperadas do portal quando os hashes fiscais coincidem.
- Houve uma falha intermitente ao trocar de idioma e recarregar a página no Chromium 156. Após a correção, a [navegação local](00-portal/navegacao-local.txt) passou e as [três repetições em produção](00-portal/recarga-em-producao.txt) concluíram as consultas em inglês, espanhol e francês. Foram janelas de navegador com dimensões simuladas.
- Na pasta descompactada, execute `sha256sum -c SHA256SUMS.txt` e `python3 validar.py`. O primeiro comando verifica a integridade dos arquivos e o segundo confere a consistência dos resultados arquivados, sem conexão à internet. Os CSV usam UTF-8 e ponto e vírgula.
- Para repetir os ensaios originais, consulte os [procedimentos e requisitos](https://github.com/LucasluftIVEEM/iveem-public/blob/8d4ec9ce9b5fdb84527a6a67c5d0ffc73822e6a8/verificacao/README.md). Os testes adicionais usam Playwright e Chromium em Linux. Execute `python3 00-portal/teste_recarga.py` e `python3 08-bases/teste_relatorios.py https://iveem.com.br`. Execute `conferir_site.py` a partir da raiz do código da versão examinada. Os testes de produção dependem do conteúdo disponível na data de execução.
