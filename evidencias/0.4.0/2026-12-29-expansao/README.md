# IVEEM Paraná · Ampliação anual de 2024 a 2026

Conferência concluída em 29/12/2026. O [painel do site](https://iveem.com.br/verificacao/#fontes) mostra a situação mais recente. Este suplemento preserva a coleta consolidada de dezembro, mesmo após novas rodadas.

**Resultado.** A edição 2026.12.22-r13-recup.1 continua de 2006 a 2023. Os 7.182 registros permanecem idênticos. Não há escores experimentais por município neste suplemento.

| Exercício | Evidência disponível | Limite para a série |
|---|---|---|
| 2024 | Ensaio com DCA bruta em 397 cidades e cenário separado com PIT nas 399. | Faltam os dois totais da DCA em Guairaçá e Mirador. Rever a conciliação fiscal e o recorte da RAIS. |
| 2025 | RAIS de 399 municípios, 12 meses de comércio exterior, 252 cotações do dólar, 388 pares da DCA. | Faltam 11 pares da DCA e o VAF definitivo na consulta estadual. |
| 2026 | 11 meses consecutivos do Comex Stat e 247 cotações até 29/12. | Ano aberto. Primeira tentativa em 05/01/2027, sujeita à disponibilidade. |

## O que mudou nos dados

- O [controle de emprego](02-controles/rais.json) reproduziu os estoques da Tabela 2 do Ministério para 2023, 2024 e 2025. Os registros de vínculos classificados como abandonados explicam as diferenças estaduais de 29.449, 37.359 e 40.491. A administração pública é retirada só depois da comparação. O máximo de variação no IVEEM de 2023 sob o novo recorte foi de 0,010979 ponto. O [recálculo com os agregados originais](02-controles/recalculo-2023.json) reproduz o índice publicado dentro da tolerância de 10⁻¹⁰.
- A [verificação decimal](02-controles/ensaio-2024.json) reproduziu o ensaio de 397 municípios dentro da tolerância, com os mesmos dados e o leitor de VAF compartilhado. O [teste PIT](02-controles/cenario-pit.json) usou uma única fonte fiscal para todas as 399 cidades. No conjunto comum, a diferença média absoluta entre os dois índices foi de 0,002640 e a máxima de 0,018714 ponto. Esses valores medem sensibilidade à escolha da fonte.
- A [conferência do PIT](02-controles/confronto-pit.json) cobriu as 798 combinações de ano e município. A [triagem fiscal](02-controles/triagem-fiscal.json) identificou 7 de 395 comparações em 2024 e 9 de 387 em 2025 com diferença absoluta de FF acima de 0,02 ponto, descontada a mediana municipal de 2015–2023. O sinal indica necessidade de revisão. A [planilha de disponibilidade](01-cobertura/cobertura-fiscal.csv) permite identificar lacunas por cidade. A fonte fiscal não foi substituída automaticamente.

## Versões e rotinas

- [Código do site e testes](https://github.com/LucasluftIVEEM/iveem-public/tree/b38885d0f94b53f097b19f1aecf607024036c084) · [Procedimento, fontes e regras](https://github.com/LucasluftIVEEM/iveem-public/blob/b38885d0f94b53f097b19f1aecf607024036c084/data/preparacao-candidata.md)
- [Relatório desta rodada](01-cobertura/fontes.json) · [Cópia de monitoramento](https://github.com/LucasluftIVEEM/iveem-public/blob/e49b59409c4114de76fb545ea2c8178f65eca717/verificacao/fontes.json) · [Execução de teste](https://github.com/LucasluftIVEEM/iveem-public/actions/runs/52605017038)
- A rodada combinou as capturas de Siconfi e Comex Stat da mesma data, a reconsulta de lacunas, extrações em ambiente privado da RAIS e conferências de VAF e câmbio. O relatório foi consolidado e registrado manualmente. A execução de teste acima cobriu testes sem rede e o catálogo do MTE em uma ramificação. Nenhum desses passos equivale a observar o próximo ciclo mensal.
- Dia 5, às 12h43 UTC, o sistema consulta os anos civis encerrados e verifica a cobertura do ano em andamento. Um ano anterior em aberto admite ensaios isolados. Só anos completos e consecutivos integram uma candidata. O dia 6 é reservado para reproduzir resultados novos ou próximos do vencimento em ambiente privado. A aprovação científica continua manual. Mudanças nas fontes, indisponibilidade, limites da escala ou divergência de hashes podem interromper o processo.

## Como auditar o suplemento

Em uma cópia integral desta pasta, execute `python validar.py` ou `sha256sum -c SHA256SUMS.txt`. O programa verifica a consistência entre as tabelas, o inventário e as contagens. Os cálculos completos dependem dos insumos autorizados descritos no procedimento. O arquivo `03-testes/SHA256SUMS-portal.txt` corresponde à raiz do código do site no commit indicado.

Veja [execuções públicas](03-testes/acoes-publicas.json), [27 testes locais](03-testes/27-testes.txt), [30 arquivos em produção](03-testes/https.txt) e [teste da interface](03-testes/interface-producao.txt). Em Chromium foram examinados 12 idiomas nas larguras de 320, 360 e 1.360 pixels, com simulação de falhas e mudança de ano. As capturas de 375 pixels usam o endereço real e o GitHub sem simulação de resposta. As larguras móveis foram emuladas em computador. As verificações de interface não certificam a tradução nem substituem testes em aparelhos físicos.

O [teste com axe-core 4.10.3](03-testes/axe.json) na seção de fontes com os detalhes fiscais abertos não encontrou violações automáticas nem itens inconclusivos nos três estados avaliados. As combinações foram português do Brasil a 375 pixels, árabe a 320 e inglês britânico a 1.360. O [script](03-testes/acessibilidade.py) lê os caminhos de Chromium e do arquivo axe.min.js das variáveis CHROME e AXE. Essa amostra não certifica a acessibilidade do site.

A [repetição a partir dos agregados](03-testes/repeticao-agregados.txt) exercitou a gravação dos arquivos por município e divisão da CNAE, com o retorno da extração substituído pelas contagens previamente conferidas. Os hashes dos dois agregados e do ensaio de 2024 coincidiram. O teste não refez a transferência dos arquivos de vínculos.
