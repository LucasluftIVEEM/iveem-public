# Catálogo de análises do IVEEM Paraná

[Portal de análises](https://iveem.com.br/analises/) · Versão 0.3 de 26/12/2026 · Lucas Luft, UEPG, 2026.

A série [2026.12.22-r13-recup.1](../release.json) foi preservada. Os 399 municípios têm 7.182 registros em 18 anos, com 7.179 índices completos. As simulações usam a precisão disponível antes do truncamento dos escores.

| Seção do site | O que conferir | Arquivos públicos |
|---|---|---|
| [01 · Reprodução](https://iveem.com.br/analises/#reproducao) | 54 verificações e seis razões de chances da Tabela 15 | [Relatório](01-reproducao.md) · [Resultados](01-resultados.json) |
| [02 · Base](https://iveem.com.br/analises/#base) | Cobertura por ano, campos, ausências e decisões | [Dicionário](02-dicionario.md) · [Controles](02-resultados.json) · [Série](../data/iveem.json) |
| [03 · Marie](https://iveem.com.br/analises/#marie) | 358 respostas em 12 opções de idioma. Perguntas sobre criação, finalidade e outros índices | [Escopo](03-marie.md) · [Inventário](03-matriz.csv) · [Recálculos](03-resultados.json) |
| [04 · Robustez](https://iveem.com.br/analises/#laboratorio) | Pesos livres normalizados e exclusão de uma dimensão por vez | [Fórmulas](analise.js) · [Testes](../qa/revisao.cjs) |
| [05 · Diagnóstico fiscal](https://iveem.com.br/analises/#fiscal) | Contas, tratamentos, comparação de dois municípios, medianas e notas | [Conciliação](05-contas.md) · [18 exercícios](../data/receitas/) · [Tabela CSV](../data/receitas/conferencia.csv) · [Leitor](contas.js) |
| [06 · Similaridade](https://iveem.com.br/analises/#similaridade) | Distância quadrática média com raiz nas quatro dimensões, por exercício | [Cálculos](analise.js) · [Interface](painel.js) |
| [07 · Boletim](https://iveem.com.br/analises/#boletim) | Decomposição da mudança de 2006 a 2023, 39 casos de FF menor e IVEEM maior | [Texto](07-boletim.txt) · [Memória de cálculo](07-memoria.csv) |

## Repetir as conferências

Use Python 3 e Node.js recentes, a partir da raiz do repositório.

```sh
python qa/validar_painel.py --testar
python qa/verificar_receitas.py
node qa/revisao.cjs
node qa/marie_numeros.cjs
node qa/marie_coverage.cjs --require-complete
node qa/site_i18n.cjs
node qa/gerar_caderno.cjs caderno-teste.html
python -m http.server 8765 --bind 127.0.0.1
```

Acesse [a página local](http://127.0.0.1:8765/analises/). Com Playwright e Chromium instalados, rode em outro terminal `python qa/caderno_navegador.py` e repita com `--portatil`. O teste `python qa/analises_publicacao.py` confere o boletim, o carregamento de todos os anos e a reação a um arquivo inválido. Os testes da conversa são `python qa/marie_ciencia.py` e `python qa/marie_motivacao.py`. O HTML portátil inclui toda a base de receitas. Os links externos exigem conexão.

A comparação com uma nova edição do MDIC ficou em aberto após o erro HTTP 503. A validação integral de microdados e a revisão linguística por falantes estão além das verificações automatizadas. Dados originais restritos, documentos internos e históricos de trabalho ficam fora do repositório.
