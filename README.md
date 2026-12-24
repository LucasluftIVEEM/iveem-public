# IVEEM | Portal científico

Portal de divulgação da monografia de Ciências Econômicas de Lucas Luft na UEPG (2026), sob orientação da Profa. Dra. Augusta Pelinski Raiher. Não é um site institucional da universidade.

- Domínio: https://iveem.com.br/
- Versão do portal: **v0.2** (arquitetura multipágina, início introdutório e consulta municipal em `/consulta/`)
- Versão da base científica: 2026.12.22-r13-recup.1
- Escopo: 399 municípios, 2006–2023, 7.182 registros, 7.179 escores completos.
- [Dicionário, proveniência e limitações](data/README.md)
- [Manifesto de integridade](release.json)
- [Resultados agregados](data/iveem.json)

Publicação descritiva autorizada pelo autor, com ressalvas explícitas. O pacote não contém microdados nem contagens setoriais ou rubricas brutas. Não constitui certificação integral das fontes, validação prospectiva ou licença sobre dados de terceiros.

Contato: iveem.lucasluft@gmail.com

## IndexNow

O workflow [IndexNow](.github/workflows/indexnow.yml) notifica a URL canônica `https://iveem.com.br/` após alterações nos arquivos públicos relevantes em `main`. Antes do envio, compara a versão publicada com o repositório e verifica a chave pública do protocolo. Também pode ser executado manualmente em Actions. HTTP 200 significa recebimento e HTTP 202 significa recebimento com verificação pendente; nenhum dos dois garante indexação. Nenhuma informação de visitantes é enviada. O Google Search Console continua sendo utilizado separadamente.
