# IVEEM Paraná · Ciência e modelos · 0.4.0

[Site](https://iveem.com.br/ciencia/) · [Relatório de leitura](https://iveem.com.br/ciencia/relatorio.html) · [PDF atualizado](relatorio-rev1.pdf) · [PDF original](relatorio.pdf) · [Programas e instruções](../qa/ciencia/README.md) · [Plano anterior aos desfechos](protocolo.md)

Os resultados abaixo complementam a pesquisa original de Lucas Luft. A execução e a revisão computacional foram assistidas por IA. Não houve revisão independente por pares. Edição técnica de 27/12/2026, com série [2026.12.22-r13-recup.1](../release.json) inalterada.

| Etapa | Evidências e arquivos |
|---|---|
| [1 · Reprodução](01-metodo.md) | [Componentes e hashes](01-reconstrucao.json), [estatísticas e regressões](01-tabelas.json), [espaço](01-espaco.json), [AUC e bootstrap](../analises/03-tabela10.json). Duas discrepâncias identificadas na primeira reimplementação foram resolvidas; [nota e resultados](09-bootstrap.md). |
| [2 · Validação externa](02-validacao.md) | [Fontes e URLs](02-fontes.json), [agregados](ibge.json), [resultados](02-validacao.json). Resultado principal em sentido contrário à hipótese. |
| [3 · Revisão semântica](03-revisao.md) | [Controles](03-semantica.json), [catálogo do caderno](../analises/idiomas.js). Revisão dirigida, sem certificação humana integral. |
| [4 · Identificação e previsão](04-tempo.md) | [Contrastes e erros anuais](04-tempo.json), [escores experimentais](04-expansivo.json). Sem identificação causal ou ganho preditivo demonstrado. |
| [5 · Similaridade](05-similaridade.md) | [Pares para três critérios](05-vizinhos.csv). Referência fixa de 2021–22. |
| [6 · Acessibilidade](06-acessibilidade.md) | [Portal](06-portal.json), [cores](06-contraste.json), [antes](06-antes.json), [após recorte do catálogo](06-navegador.json), [com laboratório](08-navegador.json). Telefones físicos por testar. |
| [7 · Citação e DOI](07-citacao.md) | [CFF](../CITATION.cff), [BibLaTeX](iveem.bib), [pré-depósito](07-pre-deposito.json). Sem DOI registrado. |
| [8 · Modelos](08-modelos.md) | [Dados da simulação](08-fluxos.json), [testes](08-testes.json), [funções de cálculo](modelos.js). Simulações contábeis, sem substituir o índice. |

No JSON de tabelas, o campo “porte” indica inclusão do log do emprego inicial. A chave “mod” é a variação absoluta. Em T2, os cinco menores códigos por escore vêm antes dos cinco maiores, que estão em ordem decrescente de escore. A ordem das dimensões em T4 é CP, FF, BSOF e DEXT. Em T5, o IVEEM vem primeiro, seguido das quatro dimensões. Em T3, os pares representam I e p bilateral. Consulte a [nota sobre os dados](../data/README.md), o [diagnóstico fiscal](../analises/05-contas.md) e a [licença](../licenca-dados-v1.html).

Os documentos técnicos e os resultados numéricos têm o português do Brasil como referência. O painel interativo tem doze opções de idioma. O arquivo SHA256SUMS permite verificar a entrega sem acesso ao Drive.

A nota de resolução de 27/12/2026 complementa a edição original preservada na tag v0.4.0. O PDF original registra o estado da investigação antes dessa resolução.

Em 28/12/2026, a [nova implementação](../qa/ciencia/bootstrap.py) conferiu os [18 resultados da Tabela 11 e das análises de sensibilidade](09-rechecagem.json). A revisão de leitura inclui a resolução e preserva o PDF original.
