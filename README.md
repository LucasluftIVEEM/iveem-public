# IVEEM | Portal científico

## Ciência e modelos · 27/12/2026

[Estudos e arquivos](ciencia/README.md) · [Aplicação](https://iveem.com.br/ciencia/) · [Relatório com suplemento](ciencia/relatorio-rev1.pdf) · [Reprodução](qa/ciencia/README.md) · [Citação](CITATION.cff)

Os testes externos não demonstraram ganho de previsão do PIB nominal. Consulte as limitações antes de interpretar os resultados. A [reprodução histórica da Tabela 11](ciencia/09-bootstrap.md) confirmou os seis valores-p; a divergência anterior foi explicada pela ordem dos identificadores das microrregiões.

## Portal

Portal de divulgação da monografia de Ciências Econômicas de Lucas Luft na UEPG (2026), sob orientação da Profa. Dra. Augusta Pelinski Raiher. Não é um site institucional da universidade.

- Domínio: https://iveem.com.br/
- Versão do portal: **v0.4.0** (arquitetura multipágina, início introdutório e consulta municipal em `/consulta/`)
- Versão da base científica: 2026.12.22-r13-recup.1
- Escopo: 399 municípios, 2006–2023, 7.182 registros, 7.179 escores completos.
- [Dicionário, proveniência e limitações](data/README.md)
- [Manifesto de integridade](release.json)
- [Resultados agregados](data/iveem.json)

Publicação descritiva autorizada pelo autor, com ressalvas explícitas. O pacote inclui contas públicas agregadas de receitas municipais, preservando o sigilo de microdados e de pequenas contagens setoriais. Não constitui certificação integral das fontes, validação prospectiva ou licença sobre dados de terceiros.

Contato: iveem.lucasluft@gmail.com

## [Edição 0.3.1 de 27 de dezembro de 2026](analises/00-revisao.md)

- [Catálogo dos sete módulos, fontes e testes](analises/README.md)
- [Portal de análises](https://iveem.com.br/analises/) e [diagnóstico fiscal](https://iveem.com.br/analises/#fiscal)
- [Dicionário das receitas](data/receitas/README.md) e [conferência dos 7.182 registros fiscais](data/receitas/conferencia.csv)
- [Marie e cobertura dos idiomas](analises/03-marie.md)
- [Análise histórica do boletim](analises/07-boletim.txt) e [memória por município](analises/07-memoria.csv)

## IndexNow

O workflow [IndexNow](.github/workflows/indexnow.yml) notifica as URLs canônicas do início, da consulta, das análises e do boletim após alterações nos arquivos públicos relevantes em `main`. Antes do envio, compara a versão publicada com o repositório e verifica a chave pública do protocolo. Também pode ser executado manualmente em Actions. HTTP 200 significa recebimento e HTTP 202 significa recebimento com verificação pendente; nenhum dos dois garante indexação. Nenhuma informação de visitantes é enviada. O Google Search Console continua sendo utilizado separadamente.


## Reconsulta periódica de fontes

O workflow [Reconsulta periódica das fontes oficiais](.github/workflows/reconsulta-fontes.yml) compara mensalmente as referências históricas de BCB, IBGE, Comex Stat e os 52 confrontos A03 do Siconfi. Os relatórios de cada fonte ficam nos artefatos da execução, com data, escopo e estado de conferência. Uma falha de consulta não demonstra erro nos dados históricos. A execução não altera a série oficial, não publica novos dados e não substitui revisão científica.

A [atualização anual](.github/workflows/atualizar-bases.yml) consulta RAIS, FINBRA/Siconfi, Comex Stat, BCB e VAF para os anos encerrados após 2023. Cada rodada informa lacunas, limitações de acesso e quais anos podem ser calculados como candidatos. O [procedimento](data/preparacao-candidata.md) mantém os insumos e candidatos fora do site. A série oficial só muda após revisão da versão.

## Consulta das verificações

- [Marie](https://iveem.com.br/verificacao/#marie) reúne 358 pareceres internos em português do Brasil, busca por assunto e 12 versões do catálogo de respostas. Consulte também o [escopo](analises/03-marie.md) e a [matriz](analises/03-matriz.csv).
- [Atualização das bases](https://iveem.com.br/verificacao/#fontes) mostra a cobertura por ano e fonte. O registro mais recente fica na ramificação `monitoramento`. O [teste retrospectivo de 2023](verificacao/retrospectiva.json) compara os resultados recalculados com a série oficial.


## Fechamento técnico interno e avaliação futura

O [controle integral do caderno e da Marie](.github/workflows/qa-caderno-marie.yml) reexecuta as nove especificações de robustez e as descritivas a partir dos escores públicos, verifica os catálogos de idiomas e testa o caderno online e portátil e as respostas da assistente. O relatório de robustez compara os resultados com a reconstrução histórica; pequenas diferenças de ordenação podem decorrer de empates e da precisão de ponto flutuante, não de mudança da série.

A preparação interna antecede a avaliação independente. A revisão externa, o registro formal (incluindo DOI), e a validação por falantes proficientes ou participantes externos não são pressupostos para desenvolver o código, nem podem ser substituídos por testes automatizados. O roteiro de revisão em dispositivos físicos permanece em [acessibilidade](ciencia/06-acessibilidade.md). A reprodução literal dos seis valores-p do wild bootstrap foi confirmada em 27/12/2026; consulte [a nota de resolução](ciencia/09-bootstrap.md). A auditoria dos dados brutos exige acesso controlado aos insumos já arquivados e não autoriza sua exposição pública.

O [procedimento de preparação de séries candidatas](data/preparacao-candidata.md) permite conferir cobertura, integridade, alterações históricas e justificativas sem publicar ou substituir o painel. Os testes de virada do ano usam casos simulados. Os controles das [contas de 2024 e 2025](verificacao/confronto-pit.json) e da [cobertura municipal](verificacao/cobertura-fiscal.csv) usam dados observados. O exercício aberto permanece fora do cálculo anual.
