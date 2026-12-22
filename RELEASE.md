# Publicação do portal — controle de release

A página pública contém apresentação, catálogo territorial, filtros de consulta, estrutura de resultados, gráfico e tabelas de escores, comparador, metodologia preliminar, dados e perguntas básicas. O mapa consulta diretamente a API de malhas do IBGE (solicitação para 2022) e valida a correspondência dos 399 códigos; se a consulta falhar, informa indisponibilidade.

## Estado atual

`release.json` está em `pending`. Não há arquivo de dados científicos publicado. Os gráficos e as tabelas indicam não publicado sem substituir a ausência por zero. As séries desagregadas e a FAQ completa não integram o release.

## Contrato de futura liberação do painel agregado

Apenas depois da homologação científica, autorização do autor, avaliação de direitos/privacidade e testes reais, inserir o arquivo aprovado `data/iveem.json` e atualizar `release.json` com `status: released`, versão, nome do arquivo e SHA-256 dos bytes publicados.

Formato do arquivo: vetor JSON de 7182 registros únicos com código IBGE de sete dígitos (texto), ano inteiro de 2006 a 2023, e cinco campos numéricos ou null: cp, ff, bsof, dext, iveem. A versão precisa vir acompanhada de metadados, flags de qualidade e documentação científica aprovados. O leitor verifica hash, cobertura, chave, escala e coerência da agregação; essa checagem não substitui homologação da fonte. Este contrato inicial ainda precisa de aprovação científica e ampliação para flags específicas antes de liberar resultados.

Não colocar arquivos privados, credenciais, microdados, produtos com direitos pendentes ou registros setoriais não autorizados neste repositório. A publicação é pública desde o commit, mesmo sem ativação do Pages.

## Testes pendentes

Navegadores, mapa real (disponibilidade/CORS e período), comportamento móvel, leitor de tela, contraste, qualidade dos links, revisão metodológica, testes completos com dados aprovados e verificação de deploy. Nenhuma certificação WCAG é alegada.
