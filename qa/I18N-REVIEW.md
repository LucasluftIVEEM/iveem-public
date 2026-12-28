# Internacionalização do IVEEM — controle de qualidade

O português brasileiro é a versão científica de referência. A seleção inclui dez idiomas-base e doze opções regionais. O portal continua estático, sem envio de perguntas ou seleções municipais a serviços de tradução.

## Fluxo de produção
1. `qa/i18n_inventory.cjs` inventaria os textos HTML e atributos públicos, os repertórios publicados da Marie e candidatos a mensagens dinâmicas. Identificadores, referências originais e fórmulas em HTML são preservados. Candidatos extraídos do código exigem revisão para distinguir textos de interface de fragmentos técnicos.
2. `qa/i18n_drafts.py` gera rascunhos locais utilizando o modelo M2M100 (licença MIT declarada pelo distribuidor, revisão fixada: 55c2e61bbf05dfb8d7abccdc3fae6fc8512fd636; https://huggingface.co/facebook/m2m100_418M). O modelo é obtido no ambiente de desenvolvimento/CI, não no navegador. Não há chamada de inferência remota, e nenhuma pergunta de visitante integra a entrada.
3. Os rascunhos são artefatos de revisão do GitHub Actions. Verificações de números, siglas e marcadores rejeitam alterações detectáveis; passar nesses testes não prova equivalência semântica. Não são incorporados automaticamente ao portal.
4. Revisar conceitos, negações, unidades, números, ressalvas, fontes, nomes próprios e textos legais; adaptar separadamente pt-PT e en-GB. Incorporar apenas traduções aprovadas, com chaves estáveis, e testar a reversão ao português.
5. Validar o fluxo completo de filtros, gráfico, exportação, comparação, acessibilidade, idiomas RTL, busca, perguntas e respostas da Marie, páginas legais e links. Manter a advertência de tradução parcial até que cada área tenha cobertura e revisão verificadas.
6. O SEO multilíngue requer URLs permanentes, metadados e hreflang coerentes com o conteúdo realmente traduzido. Não criar páginas duplicadas ou sinalizar como traduzida uma versão incompleta.

A cobertura de chaves não mede qualidade científica. Não se deve publicar traduções automáticas de termos legais ou interpretações científicas sem revisão. As traduções em português europeu podem coincidir com o texto brasileiro; coincidências não são contadas como revisões linguísticas confirmadas. Não alterar bases, fórmulas, pesos, rankings, parâmetros de normalização ou arquivos de dados para fins de tradução.

## Testes do catálogo publicado

Execute `node qa/site_i18n.cjs` para verificar se todas as chaves têm traduções explícitas nas onze opções do seletor, se os modelos preservam os campos variáveis e se as mensagens de consulta e comparação mantêm os valores e as siglas esperados.

Com o portal servido em `http://127.0.0.1:8765` e o Chromium do Playwright instalado, execute `python qa/i18n_runtime.py`. O teste percorre as doze páginas públicas, alterna os idiomas em consultas e comparações e confere o retorno ao português brasileiro. Inclui o caso de dados ausentes de Pato Branco em 2008 e confere o glossário e o relatório para impressão em inglês britânico e árabe.

Em cada opção, o teste compara o título e as descrições da página com o catálogo e verifica o nome acessível da conversa com a Marie. Sem o tradutor do navegador, a Marie deve responder no idioma da consulta sobre Curitiba em 2023, Pato Branco em 2008 e a variação entre anos. Nomes oficiais, números, referências e siglas são preservados. As perguntas livres fora dos padrões reconhecidos continuam sujeitas às limitações do repertório local.

O arquivo gerado em `qa/i18n-runtime-report.json` reúne os textos que precisam de conferência. O inventário considera a frase inteira, inclusive quando uma sigla abre uma explicação. Nomes, referências e códigos podem permanecer idênticos.

## Consolidação dos rascunhos

Após o término da geração em lote, o workflow `i18n-assemble.yml` reconstrói o inventário da versão atual e consolida os artefatos em `i18n-consolidated-review`. O script `qa/i18n_prepare_review.cjs` preserva as traduções existentes, distingue lacunas e chaves obsoletas e revalida números, siglas e marcadores. O relatório não equivale a aprovação editorial, nem modifica o catálogo público. As variantes pt-PT e en-GB têm filas próprias de revisão. Execute `node qa/i18n_prepare_review.cjs --self-test` para testar as regras de consolidação.

## Revisão interna de variantes regionais

O tradutor nativo do portal passa a utilizar uma lista explícita de cinco frases científicas revistas para pt-PT (pontuações, percentagem e ausência de informação) e amplia a adaptação ortográfica de en-GB. A adaptação britânica preserva URLs e endereços de email; a distinção entre licence (substantivo) e license (verbo) é limitada a contextos nominais identificados. O teste site_i18n.cjs inclui um exemplo artificial para conferir essa distinção. Esta intervenção abrange o tradutor geral do portal; não significa revisão integral do conteúdo da Marie, dos catálogos próprios dos cadernos ou dos documentos científicos. Textos originais, citações e metodologia permanecem inalterados. Mantém-se o aviso de revisão linguística.

## Boletim semanal e destaque da edição nº 001

As 121 entradas de `boletim-semanal/idiomas.js` e as três do destaque na página inicial em `boletim-semanal/destaque.js` complementam o catálogo geral. A ordem dos idiomas está explícita nos dois arquivos. A página inicial carrega somente as três entradas do destaque. Revisar também a data e as chamadas ao lançar outra edição.

A apresentação, o índice de navegação, os controles, avisos, instruções do mapa e unidades do simulador foram adaptados. O artigo assinado, as referências e o PDF mantêm o original brasileiro. A identificação do idioma do artigo aparece no cabeçalho da edição. A revisão assistida por IA cobre termos selecionados e não certifica equivalência humana de todas as traduções. Na comparação de duas taxas, a unidade da diferença é ponto percentual. O simulador usa pesos fixos e não estima o custo de vida efetivo de uma família.

Com o portal servido na porta 8765 e Chromium do Playwright, execute `python qa/boletim_idiomas.py /tmp/idiomas-boletim.json` e `python qa/alvos_boletim.py /tmp/alvos-boletim.json`. Para produção, defina `BASE_URL=https://iveem.com.br/`. O primeiro teste percorre três páginas, doze escolhas de idioma e duas larguras. Verifica retorno ao original, sentido de escrita, valores numéricos, mapa, troca de língua com Curitiba selecionada e pesos do simulador, entrada inválida e restauração. O segundo verifica as referências com teclado, mouse e toque emulado em sete larguras.
