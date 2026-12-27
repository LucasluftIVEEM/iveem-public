# IVEEM | Portal científico

## Ciência e modelos · 27/12/2026

[Estudos e arquivos](ciencia/README.md) · [Aplicação](https://iveem.com.br/ciencia/) · [Relatório completo](ciencia/relatorio.pdf) · [Reprodução](qa/ciencia/README.md) · [Citação](CITATION.cff)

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

Para ampliar o painel a outros anos, reunir edições autorizadas de RAIS, FINBRA/Siconfi, Comex Stat, câmbio e VAF; documentar cobertura, classificação, licenças, hashes e tratamentos; reconstruir uma série candidata em ambiente separado; comparar os escores e as normalizações com a referência; revisar efeitos de mudanças de perímetro e de extremos da normalização. A publicação de uma nova versão exige aprovação científica e manifesto próprio. A reconsulta de RAIS/VAF e a expansão anual não são automatizadas por este workflow.


## Fechamento técnico interno e avaliação futura

O [controle integral do caderno e da Marie](.github/workflows/qa-caderno-marie.yml) reexecuta as nove especificações de robustez e as descritivas a partir dos escores públicos, verifica os catálogos de idiomas e testa o caderno online e portátil e as respostas da assistente. O relatório de robustez compara os resultados com a reconstrução histórica; pequenas diferenças de ordenação podem decorrer de empates e da precisão de ponto flutuante, não de mudança da série.

A preparação interna antecede a avaliação independente. A revisão externa, o registro formal (incluindo DOI), e a validação por falantes proficientes ou participantes externos não são pressupostos para desenvolver o código, nem podem ser substituídos por testes automatizados. O roteiro de revisão em dispositivos físicos permanece em [acessibilidade](ciencia/06-acessibilidade.md). A reprodução literal dos seis valores-p do wild bootstrap foi confirmada em 27/12/2026; consulte [a nota de resolução](ciencia/09-bootstrap.md). A auditoria dos dados brutos exige acesso controlado aos insumos já arquivados e não autoriza sua exposição pública.

O [procedimento de preparação de séries candidatas](data/preparacao-candidata.md) permite conferir cobertura, integridade, alterações históricas e justificativas sem publicar ou substituir o painel. Os testes de expansão usam exclusivamente casos artificiais em memória.

## Reprodução do wild cluster bootstrap

A [rotina de reprodução histórica](qa/ciencia/bootstrap_historico.py) recebe os eventos R13 ou auditados e o mapa histórico do pacote interno de 27/12/2026, por caminho local. Execute `OPENBLAS_NUM_THREADS=1 python qa/ciencia/bootstrap_historico.py /caminho/eventos_R13.csv /caminho/mapa_historico.csv`. O programa confere os hashes e os seis valores-p. Os dados de emprego e o mapa arquivado não são incluídos no GitHub. O teste automatizado `python qa/ciencia/bootstrap_historico.py --self-test` compara a implementação vetorizada com regressões OLS reestimadas em dados artificiais; não substitui a reprodução com dados originais. A ordem histórica dos códigos regionais está documentada no código. Consulte a [nota de resolução](ciencia/09-bootstrap.md).
