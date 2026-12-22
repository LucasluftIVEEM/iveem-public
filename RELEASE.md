# Estado de publicação — 22/12/2026

## Portal público

Apresentação, metodologia baseada na monografia, 100 respostas introdutórias, mapa municipal com 399 geometrias simplificadas da Malha Municipal Digital do IBGE (2022), busca, filtros, painéis de escores e comparador. O mapa é servido como ativo estático com crédito e fonte pública; não contém indicadores econômicos.

`release.json` permanece em `pending`. Nenhum arquivo com escores municipais ou contagens setoriais foi enviado ao repositório público.

## Revisão local

`revisao.html` é uma rota noindex, não um painel oficial nem uma área autenticada. Não hospeda os dados: o usuário seleciona três arquivos locais (JSON candidato, CSV setorial e CSV FF/DEXT). O código valida cobertura, consistência, ausências e confrontos, e exibe os registros na memória do navegador, sem transferir os arquivos ao servidor. Não publicar as bases privadas.

## Contrato do futuro painel agregado

Após decisão científica e editorial, avaliação de redistribuição e teste real, colocar somente o JSON mínimo aprovado em `data/iveem.json`, atualizar `release.json` com status released, versão e hash SHA-256 dos bytes, e disponibilizar metadados e condições de uso. Cada registro contém apenas `codigo_ibge_7d`, `ano`, `cp`, `ff`, `bsof`, `dext`, `iveem` e `flags`. O leitor verifica 7.182 chaves, escala, integridade, média e três ausências documentadas; os indicadores não são recalculados pelos filtros.

A revisão de 22/12 confirmou que a base mestre e a referência R13 coincidem numericamente dentro de 1e-10 e seus hashes correspondem ao manifesto arquivado. O payload WEB anterior incluía uma variante fiscal não incorporada à referência principal. Usar a base mestre como referência, não substituir valores silenciosamente. O novo candidato e relatório ficam privados.

## Pendências de lançamento científico

- Testar o build efetivamente hospedado, inclusive arquivos locais, mapas, celular, teclado e acessibilidade. Testes em DOM simulado e recomputação independente não substituem o navegador real.
- Aceite científico da versão, inclusive ressalvas fiscais e comparabilidade RAIS/eSocial. Confirmar condições de redistribuição dos derivados e metadados por fonte.
- Avaliar risco de pequenas células e inferência por diferença antes de qualquer divulgação setorial. Não é suficiente ocultar dados visualmente se o arquivo integral for enviado ao visitante.
- Revisar referências de leitura complementar por pergunta (as respostas atuais foram revisadas editorialmente, não se afirma conferência atual de todos os links originais).
- Definir contrato e política de liberação específica dos componentes, sem disponibilizar os CSVs privados.

Nenhuma declaração de homologação integral ou conformidade WCAG é feita.
