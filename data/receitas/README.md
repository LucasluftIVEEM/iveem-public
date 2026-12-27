# Contas municipais do Paraná

A [consulta fiscal](https://iveem.com.br/analises/#fiscal) reúne as receitas dos 399 municípios de 2006 a 2023. Versão das contas `2026.12.26-contas.1`. Os escores continuam vinculados à edição `2026.12.22-r13-recup.1`.

- [Tabela de conferência](conferencia.csv) com 7.182 linhas de dados, códigos IBGE, totais em reais, tratamentos, diferenças e sinalizadores. O separador é ponto e vírgula e a vírgula indica decimais. Filtre `nota_de_atencao` para identificar os 36 resíduos. Uma célula vazia representa ausência.
- [Manifesto de arquivos](manifesto.json) com exercício, coluna principal, quantidade de quadros, número de valores e hashes SHA-256 do derivado e da fonte histórica.
- [Critérios de conciliação, cobertura e limitações](../../analises/05-contas.md) e [controles anuais](../../analises/05-controles.json).

## Proveniência e unidade

Fonte dos demonstrativos anuais, Tesouro Nacional, [FINBRA e Siconfi](https://siconfi.tesouro.gov.br/). O quadro de receitas do FINBRA cobre 2006–2012. O Anexo I-C da DCA usa Receitas Realizadas em 2013 e Receitas Brutas Realizadas a partir de 2014. A classificação mudou em 2018. As edições são as arquivadas pela pesquisa. Retificações posteriores podem alterar totais. Créditos da organização e dos tratamentos, Lucas Luft, IVEEM Paraná, UEPG, 2026.

Os valores monetários nos JSON anuais estão em **centavos inteiros de reais nominais**. Há 7.139 quadros com 1.083.993 valores, dos quais 327.642 são zeros declarados. Contas de capital, deduções, totais, subtotais e parcelas podem aparecer juntos. A soma indiscriminada duplica valores. Os demonstrativos tratam de receitas. Despesa, endividamento e liquidez exigem fontes adicionais.

## Como ler um ano

Em cada arquivo, por exemplo [2023.json](2023.json), `stage` indica a coluna principal e `sha256` identifica o arquivo da fonte. O objeto `accounts` usa o código IBGE de sete algarismos como chave. A lista de cada cidade alterna posição no vetor `labels` (a primeira é zero) e montante em centavos. Uma lista vazia indica falta de quadro. Cada elemento de `labels` contém a coluna, a descrição original e uma chave curta, quando identificada para análise.

As chaves `rc` e `rt` designam as receitas corrente e tributária. A segunda se soma a `contr`, `pat`, `agro`, `ind`, `serv`, `trans` e `outras` para conferir a primeira. A receita de capital tem a chave `cap`. Os detalhes `iptu`, `itbi`, `iss`, `fpm`, `icms` e `ipva` são subcontas.

O objeto `meta` documenta exceções. Sem entrada, use FF = 1 − RT/RC. Os códigos `tce`, `doc`, `dca`, `terra`, `mira` e `outra` são seguidos da RC e da RT recuperadas em centavos. Indicam, respectivamente, TCE-PR, documento oficial, DCA retificada, Terra Boa, Miraselva e RC reconstituída. Em `rreo`, após os dois montantes aparecem o ajuste mediano a somar à FF e o número de anos de referência. Em `interp` aparecem ano inicial, ano final, FF inicial e FF final para interpolação linear. A estimativa de um índice não gera receitas observadas.

## Reprodução

Na raiz, execute `python qa/verificar_receitas.py --csv conferencia-local.csv`. O [verificador](../../qa/verificar_receitas.py) usa a biblioteca padrão, recalcula todas as FF e verifica os arquivos, os controles por ano e as notas. A tolerância é de 10⁻¹⁰ ponto para os escores. Os contratos de uso e os créditos das fontes públicas continuam aplicáveis. A [licença do painel](https://iveem.com.br/licenca-dados-v1.html) não transfere direitos sobre materiais de terceiros.
