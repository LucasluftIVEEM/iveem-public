# IVEEM 0.4.0 · Evidências da versão pública

> **Conciliação fiscal e RAIS de 29/12/2026.** Consulte a [nota técnica](2026-12-29-conciliacao/IVEEM-conciliacao-e-RAIS.pdf), as [798 decisões municipais](2026-12-29-conciliacao/01-contas/decisoes.csv) e o [relatório com as verificações](2026-12-29-conciliacao/README.md). A candidata de 2024 cobre os 399 municípios e permanece em revisão.

> **Ampliação anual de 29/12/2026.** Consulte o [suplemento de 2024 a 2026](2026-12-29-expansao/README.md), a [cobertura de 798 registros](2026-12-29-expansao/01-cobertura/cobertura-fiscal.csv) e os [testes do portal](2026-12-29-expansao/03-testes/acoes-publicas.json). A série oficial permanece de 2006 a 2023.

> **Atualização de 29/12/2026.** Consulte o [suplemento da Marie e da atualização das bases](2026-12-29/README.md), os [358 pareceres](2026-12-29/03-marie/03-matriz.csv) e a [cobertura fiscal por município](2026-12-29/08-bases/cobertura-municipal.csv).

> **Atualização de 28/12/2026.** A ordem histórica das microrregiões reproduziu os seis valores-p da Tabela 11. Leia o [suplemento com as três publicações](2026-12-28/README.md), o [PDF atualizado](2026-12-28/01-reproducao/relatorio-rev1.pdf) e os registros de testes. Os arquivos abaixo preservam a edição de 27/12.

Data de execução e conferência — 27 de dezembro de 2026. Commit 32f16314c53208163cfca64bee43fa539f299c34. Série original 2026.12.22-r13-recup.1.

O relatório reúne oito etapas e está disponível em https://iveem.com.br/ciencia/relatorio.html. A pasta ciencia contém as notas por etapa, a versão em PDF, dados e resultados calculados. A pasta qa/ciencia documenta os programas e insumos. A pasta publicacao contém os testes realizados após a implantação, tabelas em CSV com separador ponto e vírgula e decimal por vírgula e os cinco identificadores das execuções do GitHub Actions. O código completo está em https://github.com/LucasluftIVEEM/iveem-public/tree/v0.4.0.

Os 99 arquivos conferidos no site coincidem com a árvore publicada. As cinco execuções do GitHub terminaram com sucesso. Em produção foram realizados 336 testes numéricos e conceituais da Marie em 12 idiomas, além de 31 formas de perguntar sobre a motivação e 16 controles. O caderno e a nova página foram verificados nas 12 opções de idioma. O axe não encontrou violações automáticas nos 17 estados verificados do portal. Seis estados pedem revisão adicional do contraste em sobreposições ou textos curtos. Larguras móveis foram emuladas. Não houve teste em telefone físico.

O manifesto CHECKSUMS.txt é relativo a este arquivo ZIP. O manifesto ciencia/SHA256SUMS é relativo ao repositório completo e deve ser executado na raiz da versão. Para repetir todos os testes use o código completo e leia qa/ciencia/README.md. A reprodução histórica de fontes restritas requer os insumos originais autorizados. Os dados não tiveram alteração de licença. Nenhum registro externo de DOI foi efetuado.

## Downloads

- [Relatório em PDF](IVEEM-040-relatorio.pdf) · [Evidências completas](IVEEM-040-evidencias.zip) · [Hashes dos quatro arquivos](IVEEM-040-SHA256SUMS.txt)
- [Verificação em produção](09-portal-publicado.json) · [GitHub Actions](09-GitHub-Actions.json) · [Auditoria de acessibilidade](06-axe-dominio.json)
- [Estatísticas anuais](01-estatisticas-anuais.csv) · [Regressões](01-contracoes.csv) · [Validação externa](02-associacoes-externas.csv) · [Placebo](04-contrastes.csv) · [Previsão](04-erros-de-previsao.csv) · [Carregamento](06-carregamento-producao.csv)

Esta área de evidências acrescenta as medições tomadas depois da publicação. A árvore do site na tag v0.4.0 não foi alterada por esse registro.
