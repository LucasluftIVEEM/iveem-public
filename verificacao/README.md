# IVEEM · Conferência de 28 de dezembro de 2026

Horário de Brasília. Os arquivos de coleta usam UTC. A série de referência é 2026.12.22-r13-recup.1.

## 03 · Respostas da Marie

[Abrir a busca](https://iveem.com.br/verificacao/#marie) · [Pareceres e referências](marie.json) · [Planilha](../analises/03-matriz.csv) · [Escopo e cálculos](../analises/03-marie.md)

Foram examinadas as 358 respostas do catálogo em português do Brasil. Cada ficha apresenta a pergunta, a resposta, o parecer interno assistido por IA e as referências. Quatro redações foram corrigidas nas 12 opções de idioma. Veja [faq-034](https://iveem.com.br/verificacao/#faq-034), [M039](https://iveem.com.br/verificacao/#M039), [M044](https://iveem.com.br/verificacao/#M044) e [M068](https://iveem.com.br/verificacao/#M068).

Os testes do formulário verificaram o texto principal e o link para a ficha em 4.296 consultas. O controle dos 3.938 pares de respostas traduzidas compara sequências de algarismos. Nenhum desses testes certifica equivalência semântica em todas as línguas, resposta a qualquer frase livre ou revisão independente por pares.

## 08 · Atualização das bases

[Abrir o painel](https://iveem.com.br/verificacao/#fontes) · [Arquivo da conferência](fontes.json) · [Código e método](../data/preparacao-candidata.md) · [Execuções mensais](https://github.com/LucasluftIVEEM/iveem-public/actions/workflows/atualizar-bases.yml)

| Indicador da coleta | 2024 | 2025 |
|---|---:|---:|
| DCA com receita corrente e tributária | 397 | 388 |
| RREO com as duas contas | 396 | 392 |
| Municípios com os dois pares | 395 | 387 |
| Sem nenhum par utilizável | 1 | 6 |
| Falhas técnicas remanescentes nas consultas fiscais | 0 | 0 |
| Meses conciliados no Comex Stat | 12 | 12 |
| Municípios com registro de exportação | 231 | 234 |
| Cotações do dólar no SGS 1 | 253 | 252 |
| Municípios com VAF definitivo verificado | 399 | 0 |
| RAIS por município e divisão da CNAE | Acesso pendente | Acesso pendente |

As consultas fiscais cobrem 399 municípios em cada ano. Cobertura de ambos os pares não implica igualdade de saldos. As tentativas que falharam inicialmente foram refeitas. Mirador em 2024 e cinco municípios em 2025 dispõem do par do RREO sem o da DCA. Guairaçá em 2024 e seis municípios em 2025 estão sem par nas duas consultas. Os códigos por relatório estão em [fontes.json](fontes.json).

O MTE disponibilizou as duas planilhas de síntese, identificadas por SHA-256. O canal FTP para os dados de vínculos ficou inacessível nesta coleta. A SEFA-PR informou que não havia índice definitivo para o ano-base 2025. Não utilizamos valores provisórios, estimativas de empregos ou contas fiscais de outro perímetro para completar artificialmente as lacunas. A publicação dos anos novos ficou bloqueada.

O [teste retrospectivo](retrospectiva.json) reconstituiu 2023 para os 399 municípios usando insumos históricos de referência. O erro máximo no IVEEM foi de 3,33 × 10⁻¹⁶. O teste exercita o processamento dos agregados, os cálculos e o confronto com a referência. Os controles de falhas e de extensão sintética em pasta temporária são separados desse ensaio real.

## 29 de dezembro · Rechecagem das fontes

A [execução no GitHub](https://github.com/LucasluftIVEEM/iveem-public/actions/runs/52424401506) terminou nas duas etapas. A [saída preservada](https://github.com/LucasluftIVEEM/iveem-public/blob/b96e9122c1523050e142abcb19dfe44054b60e6e/verificacao/fontes.json) confirma as contagens de cobertura. Os hashes fiscais, do Comex Stat e do BCB coincidiram nos dois anos. A primeira execução registrou a RAIS como pendente. Na coleta local, o FTP não respondeu e as planilhas gerais não ofereciam o recorte necessário.

O HTML do VAF de 2024 traz a hora de emissão. A primeira coleta automática só registrou o hash do arquivo, portanto a igualdade dos valores daquela execução não pode ser comprovada a partir dele. Em [duas coletas locais](vaf-2024.json), a única linha diferente foi a da data e hora. Os 399 valores municipais coincidiram. A partir desta revisão preservamos tanto o hash do arquivo quanto o dos valores ordenados por código. O teste adicional varia separadamente a emissão, a ordem e uma observação. Os 12 testes locais da atualização passaram.

No painel, o visitante pode alternar entre o relatório do site e o do GitHub. Quando o relatório anterior à inclusão das listas por município não traz os códigos, a página só usa a lista do site se a conferência fiscal tiver o mesmo SHA-256. A tradução nativa do catálogo continua imediata. Quando o modelo opcional do navegador exige download, a instalação pode ser iniciada pelo botão de tradução no dispositivo.

## Como conferir

Os [testes e suas contagens](testes.json) acompanham os arquivos. Para a interface, iniciar um servidor local na raiz com `python -m http.server 8765 --bind 127.0.0.1`. Usar Python 3.12 com lxml, Playwright e Chromium, além de Node.js. Os demais requisitos e o acesso controlado aos insumos estão no procedimento de atualização.

```bash
python qa/pareceres.py
python qa/consultas_marie.py
python qa/marie_ciencia.py
python qa/marie_motivacao.py
python qa/verificacao_site.py
python qa/test_atualizar.py -v
python qa/validar_candidata.py --self-test
python qa/validar_painel.py --testar
sha256sum -c verificacao/SHA256SUMS
```

O arquivo de integridade desta pasta corresponde ao retrato versionado na ramificação principal. A ramificação de monitoramento guarda relatórios operacionais posteriores e pode ter uma data distinta.
