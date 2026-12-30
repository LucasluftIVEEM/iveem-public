# IVEEM · Conciliação fiscal e comparabilidade da RAIS

**29 de dezembro de 2026 em Brasília** · [Nota técnica em PDF](IVEEM-conciliacao-e-RAIS.pdf) · [Portal](https://iveem.com.br/verificacao/#fontes) · [Código e método da edição](https://github.com/LucasluftIVEEM/iveem-public/tree/762af9072f00d48c12ed51dc9a07f0988e34a213/verificacao/conciliacao)

A conciliação fiscal foi concluída para 399 municípios em cada um dos dois anos. O procedimento para a candidata é uma extensão prospectiva da R13-v2, com mediana municipal fixa de 2015 a 2023. As 399 novas observações de 2024 ficam em revisão. A série publicada de 2006 a 2023 mantém as 7.182 observações, incluindo as três lacunas originais. Para 2025, a consulta à SEFA-PR ainda exige o VAF definitivo do ano-base. O exercício de 2026 segue aberto.

## Resultados e documentos

| Arquivo | O que permite conferir |
|---|---|
| [Decisões por município e ano](01-contas/decisoes.csv) | 775 ocorrências da DCA, 16 do RREO ajustado e 7 do PIT do TCE-PR. O CSV usa ponto decimal e separador ponto e vírgula. |
| [Conciliação e sensibilidade](01-contas/fiscal.json) | Nos 16 casos que excederam o limite de 0,02 ponto, mantivemos a DCA em 6 e adotamos o RREO ajustado em 10. Em 13 lacunas da DCA, aproveitamos 6 pares ajustados do RREO e 7 documentados no PIT. |
| [Reconsulta de fontes](01-contas/reconsulta.json) e [deduções](01-contas/deducoes.json) | A reconsulta de 32 casos confirmou os 84 documentos e os 13 ZIP examinados. Outros seis casos tiveram nova conferência da DCA e do RREO. Neles, deduzir todas as rubricas inviabiliza a razão líquida alternativa. A candidata utiliza as receitas brutas verificadas. |
| [Precisão decimal](01-contas/decimal-2024.json) e [comparação estrutural](03-testes/comparacao-estrutural.json) | Mesmos insumos e mesmo leitor de VAF. Erro máximo de 1,69 × 10⁻¹⁶ ponto no IVEEM. Nenhuma alteração histórica. |
| [Recontagem da RAIS](02-rais/recontagem) e [contrastes entre recortes](02-rais/comparabilidade.json) | A variação recomendada usa o estoque principal em 2023 e 2024. Misturar definições inverteria o sentido em 14 municípios. O arquivo de 2022 não traz o indicador de vínculo abandonado. |
| [Controle inicial](02-rais/rais.json) e [cobertura fiscal](01-contas/cobertura-fiscal.csv) | Ensaios anteriores, inclusive a sensibilidade do recorte de emprego nos 397 casos iniciais de 2024. O controle posterior com 399 municípios consta em comparabilidade.json. |
| [Teste do domínio](03-testes/https.txt), [consulta municipal](03-testes/consulta-municipal.json) e [acessibilidade](03-testes/axe.jsonl) | Os 36 arquivos retornados por HTTPS são idênticos aos versionados. Em navegador, as 798 combinações de município e ano e os seis avisos coincidem com o CSV. Os três testes axe são automatizados e não equivalem a certificação integral de acessibilidade. |
| [Rotina mensal](03-testes/reaplicacao.txt) e [testes sem rede](03-testes/testes.txt) | Reprocessamento local dos insumos preservados, conferência das assinaturas e teste de bloqueio com um byte alterado em uma cópia da DCA. O registro inicial de cobertura insuficiente descreve a DCA isolada. A linha de conciliação mostra o estado após verificar as demais fontes. |
| [Execuções públicas](03-testes/acoes-publicas.json) | A execução manual da ramificação exercitou testes e o catálogo do MTE. As demais conferiram a publicação e a versão principal. O ciclo agendado completo com as novas decisões ainda não foi observado. |

Os códigos do portal e da coleta estão no [commit 762af90](https://github.com/LucasluftIVEEM/iveem-public/commit/762af9072f00d48c12ed51dc9a07f0988e34a213). O [registro operacional c4b8040](https://github.com/LucasluftIVEEM/iveem-public/blob/c4b80407ad42a7d8372f746b4c4f305d54deed3c/verificacao/fontes.json) identifica o reprocessamento. As pastas históricas ficam preservadas. As horas dos serviços estão em UTC.

## Conferência local

Na pasta deste suplemento, executar `python3 validar.py` com Python 3.10 ou superior. O programa verifica o [manifesto SHA-256](SHA256SUMS.txt) e as relações entre os resultados, sem rede ou pacotes adicionais. O verificador confere os documentos anexos e não substitui a reextração dos dados. As [instruções de reprocessamento](https://github.com/LucasluftIVEEM/iveem-public/tree/762af9072f00d48c12ed51dc9a07f0988e34a213/verificacao/conciliacao#como-repetir) identificam as entradas necessárias.

Para repetir a consulta ao domínio, usar `python3 03-testes/conferir_portal.py 01-contas` com Playwright e Chromium. A variável CHROME indica o executável do navegador. Em `03-testes/axe.py`, a variável AXE aponta para o arquivo local de axe-core 4.10.3. As capturas representam uma janela de navegador de 375 pixels CSS. Os testes de interface dos 12 idiomas usam 320, 360 e 1.360 pixels CSS.

Os agregados não certificam a correção de cada declaração. Novas edições das fontes exigem nova conferência. Este suplemento não contém microdados da RAIS nem pontuações candidatas.
