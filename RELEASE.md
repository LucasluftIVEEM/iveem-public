# Estado de publicação da série de 22/12/2026

## Portal 0.4.0 · 27/12/2026

A página [Ciência e modelos](https://iveem.com.br/ciencia/) reúne os [oito estudos](ciencia/README.md), a comparação externa por dados do IBGE e os simuladores de receitas e de valor adicionado. A série do painel não mudou. A execução não registra um DOI nem certifica acessibilidade em aparelhos físicos. [Citações e metadados](ciencia/07-citacao.md).

## Portal 0.3.1 · 27/12/2026

[Escopo da revisão](analises/00-revisao.md). Foram atualizados o caderno multilíngue, a evidência da Marie e o diagnóstico fiscal. A série de escores e o boletim histórico foram preservados.

## Portal 0.3 · 26/12/2026

O [catálogo da edição](analises/README.md) lista as sete seções de análises, os verificadores e o boletim histórico. A divulgação das [receitas](data/receitas/) tem manifesto próprio. O arquivo de escores e o manifesto da série de 22/12 permanecem intactos. A Marie reconhece perguntas sobre os motivos da criação do IVEEM e o papel dos demais índices. As [notas de precisão](analises/05-contas.md) afetam somente 36 quadros de receitas.

## Portal público

Apresentação, metodologia baseada na monografia, 100 respostas introdutórias, mapa municipal com 399 geometrias simplificadas da Malha Municipal Digital do IBGE (2022), busca, filtros, painéis de escores e comparador. O mapa é servido como ativo estático com crédito e fonte pública; não contém indicadores econômicos.

O manifesto `release.json` registra `released` para a versão `2026.12.22-r13-recup.1`. A série de escores está em [data/iveem.json](data/iveem.json). O [dicionário e as ressalvas](data/README.md) acompanham a divulgação descritiva. A publicação da série não implica homologação integral das fontes.

## Revisão local

`revisao.html` é uma rota noindex, não um painel oficial nem uma área autenticada. Não hospeda os dados: o usuário seleciona três arquivos locais (JSON candidato, CSV setorial e CSV FF/DEXT). O código valida cobertura, consistência, ausências e confrontos, e exibe os registros na memória do navegador, sem transferir os arquivos ao servidor. Não publicar as bases privadas.

## Contrato do painel agregado

O manifesto identifica a versão e o SHA-256 dos bytes do JSON mínimo. Cada registro contém apenas `codigo_ibge_7d`, `ano`, `cp`, `ff`, `bsof`, `dext`, `iveem` e `flags`. O leitor verifica 7.182 chaves, escala, integridade, média e três ausências documentadas; os indicadores não são recalculados pelos filtros.

A revisão de 22/12 confirmou que a base mestre e a referência R13 coincidem numericamente dentro de 1e-10 e seus hashes correspondem ao manifesto arquivado. O payload WEB anterior incluía uma variante fiscal não incorporada à referência principal. Usar a base mestre como referência, não substituir valores silenciosamente. Os arquivos de trabalho e relatórios privados permanecem fora do portal.

## Cuidados para novas versões

- Repetir os testes do build efetivamente hospedado, inclusive arquivos locais, mapas, celular, teclado e acessibilidade. Testes em DOM simulado e recomputação independente não substituem o navegador real.
- Aceite científico da versão, inclusive ressalvas fiscais e comparabilidade RAIS/eSocial. Confirmar condições de redistribuição dos derivados e metadados por fonte.
- Avaliar risco de pequenas células e inferência por diferença antes de qualquer divulgação setorial. Não é suficiente ocultar dados visualmente se o arquivo integral for enviado ao visitante.
- Revisar referências de leitura complementar por pergunta (as respostas atuais foram revisadas editorialmente, não se afirma conferência atual de todos os links originais).
- Definir contrato e política de liberação específica dos componentes, sem disponibilizar os CSVs privados.

Nenhuma declaração de homologação integral ou conformidade WCAG é feita.
