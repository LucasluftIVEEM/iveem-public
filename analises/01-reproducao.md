# 1 · Reprodutibilidade científica

**Conferência de 26/12/2026.** Referência de divulgação `2026.12.22-r13-recup.1`. A análise mantém o período, a população, os pesos e os tratamentos do estudo de Lucas Luft (UEPG, 2026).

## Qual série foi testada?

A matriz de divulgação foi comparada por código IBGE e ano com a base mestra auditada e o painel R13 encontrado nos dois pacotes de reprodução. Os arquivos de referência coincidem com os hashes de seus manifestos. A condição de candidato nos arquivos de origem permanece registrada. Diferenças de serialização entre CSV e JSON foram avaliadas numericamente com tolerância absoluta de 10⁻¹⁰, incluindo a posição das ausências.

| Referência | SHA-256 |
|---|---|
| JSON de divulgação | `79fab0daaec6c3aeb8583769d79d39ef2cab8ae5045b7c7563de9ccf1956c9c8` |
| Painel R13 | `5923f6a1ee39b6e662b11232ad14616291309400f4eb7c9b02bb48f4ee013138` |
| Mestra | `5f7505a6a2721b7ab162e271db3b390d19d4d5148497fa9808ec5327d593fdcb` |

## O que foi recalculado?

- RAIS. A partir dos vínculos por município e divisão, excluir a divisão 84, calcular HHI normalizado com 86 divisões, BSOF como complemento da fração em 22 divisões e ESE como fração em 19 divisões. O arquivo de 2011 faltava no pacote. O exemplar recuperado no processamento original coincide com o SHA-256 de referência, como os demais 17. Três registros de 2008 têm CNAE incompleta. Os totais elegíveis também reproduzem o emprego dos episódios.
- Câmbio e exposição. As 4.517 cotações da série 1 do BCB reproduzem contagens e médias dos 18 anos, com diferença máxima de 4,781 × 10⁻¹³ frente à A15. IEXP = FOB em dólares × câmbio médio / VAF. A DEXT é a média de IEXP e ESE após normalização pelo mínimo e máximo da série inteira. Não recalcular os extremos a cada filtro.
- Fiscal. Reaplicar 1 − RT/RC em 7.077 pares de rubricas, usar a estimativa equivalente bruta do RREO em 87, conferir 15 interpolações entre extremos, duas recuperações documentais e uma DCA retificada. Os 88 registros da intervenção R13 correspondem a 82 substituições e seis preenchimentos. As 52 pendências de confronto A03 têm outra definição.
- Agregação. Os cinco escores da divulgação coincidem com as duas referências. A reconstrução dos quatro componentes a partir dos intermediários reproduziu as 7.182 FF e os 7.179 índices completos, com diferença máxima no IVEEM de aproximadamente 3,33 × 10⁻¹⁶. As ausências não entram como zero.

## Três reconciliações fiscais

| Município e ano | Evidência | Conclusão |
|---|---|---|
| Terra Boa, 2021 | A DCA bruta repete a anomalia original. A recuperação registrada usou RC de R$ 71.209.543,80 e RT de R$ 9.784.169,58 do TCE-PR/SIM. | FF reproduzida em 0,8626. |
| Miraselva, 2023 | A DCA bruta também repete a anomalia original. O tratamento usou RC de R$ 22.913.002,67 do TCE-PR e RT detalhada de R$ 1.171.096,34 do Siconfi. | FF reproduzida em 0,9488. |
| Guaratuba, 2023 | A DCA arquivada, conferida por SHA-256, traz RC de R$ 320.856.075,85. A consulta de 26/12 traz R$ 321.206.075,85. A conta 1.7.1.9.57.0.0, Transferência Especial da União, aumentou R$ 350.000,00. RT total de R$ 121.636.523,71 em ambas. | A edição arquivada reproduz 0,6209. Aplicar a outra edição isoladamente daria 0,6213 e alteraria o IVEEM em cerca de +0,000103. Nenhuma substituição. |

Em Guaratuba, a DCA e o RREO originais foram confrontados com os hashes da decisão R13. A diferença entre edições está localizada nas rubricas. Os dados disponíveis não identificam o motivo administrativo da mudança. Para Terra Boa e Miraselva, foram usadas as recuperações registradas na auditoria, sem nova certificação de todas as contas pelo Tribunal.

## Tabela 15 da monografia

Foram reestimados seis modelos logísticos em 1.197 pares município–episódio (2007–09, 2013–16 e 2019–20). O emprego elegível exclui a divisão 84. A perda é (estoque inicial − final) / inicial. Os modelos incluem indicadores de episódio e, quando indicado, o logaritmo do emprego inicial. As razões de chances se referem a um acréscimo de 0,10 ponto de IVEEM. A exibição segue o truncamento em quatro casas da referência.

| Perda de emprego | Eventos | Sem controle de porte | Com controle de porte |
|---|---:|---:|---:|
| Estritamente positiva | 431 | 1,2650 | 1,6075 |
| Pelo menos 5% | 244 | 1,6511 | 1,8015 |
| Pelo menos 10% | 140 | 2,0334 | 2,1557 |

Os sete pares de 2019 que diferiam em uma cópia anterior foram conferidos contra o registro de correções e a visão corrigida. As seis estimativas pontuais coincidem. O teste não reproduz intervalos, significância, validação fora da amostra ou causalidade.

## Conferência das fontes e limites

As 18 bases anuais municipais do Comex Stat arquivadas coincidem com os hashes A07 e A15. Foram reagrupadas 1.237.797 linhas do Paraná. FOB e peso líquido conferem para os 7.182 pares, inclusive zeros sem registro de exportação. As 18 capturas de relatórios da SEFA-PR coincidem com os hashes A08. Nas tabelas fiscais, foram lidos os 399 códigos FPM distintos por ano, com o VAF do ano-base. Os 7.182 valores conferem por nome normalizado e três equivalências de grafia.

A execução interna completou 54 comparações numéricas sem alertas, além das verificações de integridade e cobertura. O pacote de reprodução restrita contém o programa, os parâmetros, as instruções e resultados agregados. Os insumos privados não acompanham a revisão.

Em 27/12/2026, a [API municipal do Comex Stat](https://api-comexstat.mdic.gov.br/cities) permitiu concluir a comparação numérica mesmo com o erro HTTP 503 dos links de arquivos. As 18 consultas de janeiro a dezembro de cada ano, com fluxo de exportação, filtro Paraná e detalhe por município, confirmaram os 14.364 valores de FOB em dólares e peso líquido em kg. O código de Paraná foi resolvido pela lista de estados do próprio serviço. O catálogo de cidades retornou os 399 códigos esperados. Apenas após validar a resposta anual atribuímos zero às cidades sem linha de exportação. Não houve divergência com os totais arquivados.

O [resumo anual](01-comex.json) traz as somas, a quantidade de municípios sem linha e o SHA-256 das 399 linhas de cada ano em ordem de código IBGE. Cada linha tem código, FOB e kg separados por ponto e vírgula, em UTF-8 e com fim de linha LF. O comando `python qa/verificar_comex.py` refaz a consulta sem exigir o acervo interno. A opção `--historico` aceita os totais históricos autorizados. A identidade numérica não estabelece igualdade binária entre arquivos anuais.

Os HTMLs do VAF são capturas de relatórios, inclusive recálculos. Não houve nova emissão pela SEFA-PR, reprocessamento de microdados da RAIS nem nova coleta integral das contas fiscais. Médias de câmbio confirmadas não garantem identidade de cada cotação. As medianas de ajuste e referências de interpolação vieram do processamento fiscal.

**Resultado.** Mantivemos a série e as ressalvas já publicadas. A etapa seguinte, de conferência das receitas em centavos, encontrou 36 diferenças entre as parcelas e o total declarado em 2006–2008. A [nota de atenção](05-contas.md) identifica o limite dessa verificação. Nenhum desses casos muda as quatro casas da FF.
