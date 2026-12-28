# IVEEM Paraná · Suplemento de 28 de dezembro de 2026

[Site](https://iveem.com.br/ciencia/) · [Relatório atualizado](01-reproducao/relatorio-rev1.pdf) · [Resultados da Tabela 11](01-reproducao/Tabela-11.csv) · [Código final](https://github.com/LucasluftIVEEM/iveem-public/tree/d21bcf16256fa6499376ef0a93ac7961c364bce5) · [Oito estudos](https://github.com/LucasluftIVEEM/iveem-public/tree/d21bcf16256fa6499376ef0a93ac7961c364bce5/ciencia)

Este suplemento documenta três publicações posteriores à edição 0.4.0. A série 2026.12.22-r13-recup.1 e o arquivo da versão inicial foram preservados. A revisão foi assistida por IA e não passou por avaliação externa por pares. As rotinas e os resultados individuais permitem verificar o alcance de cada conclusão.

| Ordem de publicação | Versão do portal | Arquivos públicos iguais à cópia testada | Execuções do GitHub |
|---|---|---:|---|
| Reprodução da Tabela 11 | [1d8cda5](https://github.com/LucasluftIVEEM/iveem-public/commit/1d8cda53e5de52d5f03332d6691b905152bb4d49) | [115 de 115](01-reproducao/publicacao.json) | [Registro](01-reproducao/GitHub-Actions.json) |
| Acessibilidade | [a023bf5](https://github.com/LucasluftIVEEM/iveem-public/commit/a023bf5a995211f36d31e172aa6449e40dc0eb64) | [117 de 117](06-acessibilidade/publicacao.json) | [Registro](06-acessibilidade/GitHub-Actions.json) |
| Traduções do boletim | [d21bcf1](https://github.com/LucasluftIVEEM/iveem-public/commit/d21bcf16256fa6499376ef0a93ac7961c364bce5) | [120 de 120](03-idiomas/publicacao.json) | [Registro](03-idiomas/GitHub-Actions.json) |

Cada contagem é relativa à amostra identificada no respectivo JSON. Um mesmo arquivo pode aparecer nas três medições. Os resultados anteriores à publicação do boletim permanecem no [acervo original](https://github.com/LucasluftIVEEM/iveem-public/tree/deaa396796a18d25c898a1dfa253c727bc16fb78/evidencias/0.4.0).

## 01 · A divergência da Tabela 11 foi resolvida

A ordenação histórica das 39 microrregiões permitiu reproduzir os seis valores-p da monografia com 4.999 sorteios. As unidades geográficas são as mesmas nas duas codificações. Uma nova implementação verificou os 1.197 eventos reconstruídos em três execuções por teste. Os seis resultados históricos, os seis com códigos do IBGE e os seis com 499.999 sorteios conferiram com as respectivas referências. Nenhuma decisão a 5% mudou.

A [nota](01-reproducao/09-bootstrap.md) documenta a causa e o limite da comparação. O CSV usa ponto e vírgula como separador e vírgula decimal. K conta as réplicas com estatística tão extrema quanto a observada ou mais extrema. O teste usa p = (K + 1) / (B + 1). O [programa](https://github.com/LucasluftIVEEM/iveem-public/blob/d21bcf16256fa6499376ef0a93ac7961c364bce5/qa/ciencia/bootstrap.py) depende dos agregados de emprego de acesso controlado. O acervo público não contém esses insumos. Os resultados da validação com o PIB nominal e as limitações dos testes de causalidade e previsão permanecem os mesmos.

## 06 · Verificação do boletim e do relatório

A [inspeção inicial](06-acessibilidade/antes.json) incluiu as duas páginas adicionais. O axe apontou uma área acionável insuficiente na referência ao IVEEM e um nome acessível sem função definida no quadro de princípios. Os links das referências receberam espaço próprio e o quadro passou a identificar um grupo. Os dados econômicos e o PDF do boletim foram preservados.

Os verificadores cobriram 19 estados da interface com axe-core, navegação pelo teclado e o botão do glossário junto ao link de dados em sete larguras. O arquivo [de contraste](06-acessibilidade/contraste.json) contém as cores calculadas em três temas. O mínimo nessa amostra sem sobreposição foi de 6,05 para 1, arredondado para baixo. Rótulos curtos, setas decorativas e elementos parcialmente cobertos exigem inspeção complementar. [Teste final de acessibilidade](03-idiomas/axe-producao.json) · [Teste de teclado e alvos](03-idiomas/alvos-producao.json).

## 03 · Traduções do boletim

O inventário registrou segmentos sem tradução distinta ou equivalência explícita em ao menos uma opção. Na apresentação passaram de 82 para 4 entre 117 segmentos. Restaram os nomes IVEEM, PARANÁ, IVEEM Paraná e uma descrição do IPCA em português europeu. Essa triagem inclui nomes, siglas, referências, fragmentos de código e coincidências legítimas. Os totais não são taxas de erro ou de equivalência semântica.

Foram testadas 121 entradas do boletim e três chamadas na página inicial. As 72 combinações incluem três páginas, duas larguras e doze opções de idioma. Cobrem direção da escrita, restauração do português, permanência de Curitiba no mapa, unidades em pontos percentuais, entrada inválida e restauração dos valores. [Inventário anterior](03-idiomas/inventario-antes.json) · [Inventário posterior](03-idiomas/inventario-producao.json) · [Telas em produção](03-idiomas/idiomas-producao.json).

Na [primeira tentativa em produção](03-idiomas/primeira-execucao.txt), a página inicial não apresentou o título esperado no prazo de 30 segundos ao passar de 320 para 1.366 px. A causa não foi estabelecida. Duas novas execuções completas, sem mudança no código, concluíram as 72 combinações e geraram arquivos idênticos. O [histórico](03-idiomas/rodadas.json) conserva os horários e as somas de verificação. A falha inicial permanece documentada.

Na edição nº 001, o texto editorial, as referências e o PDF permanecem no idioma original. A revisão da interface e dos alertas não certifica todo o conteúdo em doze variantes. O teste com dispositivos móveis utilizou emulação. A avaliação em telefones físicos, a validação linguística integral por falantes nativos e o registro de DOI continuam pendentes.

## Como repetir

Na raiz da cópia de código indicada, siga as [instruções científicas](https://github.com/LucasluftIVEEM/iveem-public/blob/d21bcf16256fa6499376ef0a93ac7961c364bce5/qa/ciencia/README.md) e o [procedimento dos idiomas](https://github.com/LucasluftIVEEM/iveem-public/blob/d21bcf16256fa6499376ef0a93ac7961c364bce5/qa/I18N-REVIEW.md). O manifesto em 01-reproducao/SHA256SUMS-pesquisa.txt refere-se à raiz do código. O manifesto SHA256SUMS.txt nesta pasta refere-se aos arquivos do suplemento.

Com Playwright, Chromium e axe-core 4.10.3, defina BASE_URL=https://iveem.com.br/ e indique em AXE_JS o caminho de axe.min.js. Para conferir uma versão fixa, use o servidor HTTP local descrito nos roteiros. O domínio público pode mudar após a data da medição. Use CHROME para indicar um executável do Chromium quando necessário.

```sh
python qa/boletim_idiomas.py /tmp/idiomas.json
python qa/alvos_boletim.py /tmp/alvos.json
AXE_REPORT=/tmp/axe.json python qa/accessibility.py
python qa/ciencia/navegador.py /tmp/painel.json
python qa/ciencia/conferir.py
sha256sum -c ciencia/SHA256SUMS
```

Os dois programas auxiliares em 03-idiomas podem ser executados a partir da raiz de uma cópia Git com o histórico até e8b97a5. O inventário consulta o domínio em português do Brasil no Chromium. A verificação dos arquivos compara o conteúdo servido por HTTPS com os arquivos locais. Cada relatório inclui sua amostra ou a identifica por página.
