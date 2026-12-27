# IVEEM Paraná — versão de divulgação 2026.12.22-r13-recup.1

## Atualização de 26/12/2026

A [reprodução](../analises/01-reproducao.md) confrontou a matriz com a R13 recuperada e reagrupou as 18 edições históricas de Comex Stat e VAF. Consulte as [receitas em separado](receitas/README.md), o [dicionário atualizado](../analises/02-dicionario.md) e os [tratamentos da FF](../analises/05-contas.md). Os registros abaixo documentam o estado das verificações na época de cada edição.

## Identificação e citação
Resultados de pesquisa de Lucas Luft, monografia de Ciências Econômicas, Universidade Estadual de Ponta Grossa (UEPG), 2026, orientação da Profa. Dra. Augusta Pelinski Raiher. Portal de divulgação, não institucional. Citar autor, monografia, versão e data de acesso. https://iveem.com.br/

## Dados e dicionário
O arquivo iveem.json é uma matriz JSON de 7.182 registros; cada linha tem oito elementos, nesta ordem:
1. codigo_ibge_7d (texto, sete dígitos)
2. ano (inteiro, 2006–2023)
3. cp (Concentração produtiva)
4. ff (Fragilidade fiscal)
5. bsof (Baixa sofisticação setorial)
6. dext (Exposição externa)
7. iveem (média simples das quatro dimensões)
8. flags (lista de sinalizadores textuais)

Escores de 0 a 1; null significa ausência. Não interpretar como probabilidades ou percentuais. Valores de origem mantidos na precisão numérica de ponto flutuante; apresentação truncada em quatro casas. Os filtros não recalculam pesos ou normalização.

## Proveniência e QA (22/12/2026)
A matriz foi extraída do protótipo de homologação WEB V2, anteriormente confrontado com a R13 na reauditoria G7 de 04/11/2026. O arquivo R13 original não estava acessível pelo ID antigo; não se afirma identidade binária com ele. A única diferença material documentada no confronto G7 foi Bela Vista do Paraíso/2014: FF 0,90038803169778403 e IVEEM 0,52047367973092051 na WEB V2. Restaurados os valores da referência R13 registrados no parecer: FF 0,89804080904538885; IVEEM 0,51988687406782175. O cenário A06 continua não incorporado. A monografia, os arquivos originais e os protótipos privados permanecem intactos.
Verificações desta rodada: 399 códigos IBGE correspondentes ao catálogo; 399 por ano, 18 anos, 7.182 chaves únicas; 7.179 escores completos, erro máximo da média 2,220446049250313e-16; três ausências esperadas em 2008 (Farol, Nova Prata do Iguaçu, Pato Branco). SHA-256 do JSON: 79fab0daaec6c3aeb8583769d79d39ef2cab8ae5045b7c7563de9ccf1956c9c8. Não equivale a nova extração/reprodução de todas as fontes primárias.

## Sinalizadores
- FF_INTERPOLADA: 15 valores estimados por interpolação.
- A03_DOCUMENTACAO_INCOMPLETA: 52 confrontos fiscais incompletos, não 52 erros nem ausências.
- FF_RECUPERADA: 2 registros com origem TCE indicada na lista A03.
- FF_AJUSTADA: 3 preenchimentos com RREO identificados na lista A03; não abrange automaticamente as 88 intervenções fiscais documentadas na R13.
- A06_CENARIO_NAO_INCORPORADO: Bela Vista do Paraíso/2014.
- CNAE_INCOMPLETA e DEXT_AUSENTE: 3 linhas de 2008; CP, BSOF, DEXT e IVEEM nulos; FF permanece.
- RAIS_ESOCIAL: 798 linhas de 2022–2023.
- CLASSIFICACAO_FISCAL_2018: 399 linhas de 2018.
Ausência de flag não é certificação de inexistência de limitação.

## Fontes e condições de uso
- MTE / RAIS: https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/microdados-rais-e-caged
- STN / FINBRA / SICONFI: https://www.tesourotransparente.gov.br/consultas/consultas-siconfi/siconfi-api-de-dados-abertos
- MDIC / Comex Stat: https://www.gov.br/mdic/pt-br/assuntos/comercio-exterior/estatisticas/base-de-dados-bruta
- BCB / SGS 1: https://dadosabertos.bcb.gov.br/dataset/1-taxa-de-cambio---livre---dolar-americano-venda---diario — ODbL 1.0: https://opendatacommons.org/licenses/odbl/1-0/
- SEFA-PR / IPM/VAF: https://www.fazenda.pr.gov.br/servicos/Economia-e-Financas/Municipios/Consultar-Indice-de-Participacao-dos-Municipios-no-ICMS-ybrzggo4
- Portal de Dados Abertos PR / IPARDES: https://www.dados.pr.gov.br/
- IBGE / CNAE: https://concla.ibge.gov.br/

Publicação de resultados analíticos agregados autorizada pelo autor em 22/12/2026. Atribuir as fontes e respeitar as licenças aplicáveis, inclusive ODbL quando incidente. Não se concede licença sobre arquivos de terceiros nem se afirma conclusão jurídica sobre a classificação de todos os derivados. A identificação das fontes e a consulta pública não certificam as edições históricas usadas. O pacote não contém microdados, contagens setoriais, denominadores de emprego, exportações, VAF, câmbio diário ou rubricas fiscais brutas. A desagregação fica restrita até avaliação de direitos e risco de inferência; a agregação reduz exposição, sem garantir risco nulo. A licença do código é independente. Consulte a [licença de acesso e uso dos resultados agregados, v1.0](https://iveem.com.br/licenca-dados-v1.html), que explicita a autorização limitada de consulta, download e análise, sem conceder direitos de terceiros nem substituir suas condições.

## Limitações abertas
Autenticação integral histórica de Comex e VAF e identidade binária dos arquivos de câmbio; médias anuais e contagens BCB já revalidadas; conciliação de cinco rejeições FINBRA, 52 confrontos A03, A06 e demais diferenças de perímetro; identificação completa de todos os 88 ajustes fiscais; direitos específicos dos relatórios VAF; teste de divulgação de pequenas células; validação prospectiva e externa. Sem nova evidência, não substituir dados nem eliminar alertas. Resultados retrospectivos não estabelecem causalidade ou previsão de crises.

## Exportações e QA da interface
O portal gera CSV completo ou da seleção municipal, com separador ponto e vírgula, vírgula decimal, nome e código do município, ano, cinco escores, sinalizadores e versão. Campos vazios são ausências. A tabela de contribuição aritmética mostra escore × 0,25 somente quando o índice completo existe. As comparações temporais não alteram o painel nem recalculam parâmetros. Veja [registro de QA de 22/12/2026](../qa/2026-12-22.json). A etapa inicial foi executada com DOM simulado. As etapas posteriores foram executadas em Chromium real, local e no domínio de produção, inclusive em larguras de 320 e 390 px; o teste automatizado axe-core não identificou violações em quatro estados de cada ambiente. Não equivale a certificação WCAG.


## Reauditoria externa e arquivística (22/12/2026)
- BCB SGS 1: 18/18 médias anuais e contagens confirmadas por reconsulta oficial das 4.517 cotações diárias. Erro máximo absoluto 4,78087649402390438247011952 × 10⁻¹³ R$/US$ diante da precisão registrada na A15. A igualdade das médias e contagens não equivale à identidade de todas as cotações ou dos bytes dos CSV originais. Resultados e hashes das respostas: [qa/source-results-2026-12-22.json](../qa/source-results-2026-12-22.json). Fonte BCB, SGS 1, ODbL 1.0.
- MDIC Comex Stat: 18/18 URLs anuais oficiais foram consultadas; as duas tentativas (domínio atual e legado) falharam na validação do certificado TLS. Nenhum certificado ignorado e nenhuma divergência inferida. Evidência [execução 51056134104](https://github.com/LucasluftIVEEM/iveem-public/actions/runs/51056134104).
- VAF: 18/18 capturas HTML do Drive têm SHA-256 idêntico aos hashes anotados na matriz A15; 18 tabelas com 399 códigos FPM distintos por ano e cabeçalhos do próprio ano-base, totalizando 7.182 linhas. As 18 capturas incluem elementos ocultos de uma extensão de tradução, fora da tabela fiscal; não há elementos com display:none ou visibility:hidden inline na tabela examinada. Nenhum script dos originais foi executado, e nenhum HTML bruto ou valor desagregado foi republicado. A comparação com a publicação ao vivo permanece aberta; as capturas são do navegador, não bytes originais do servidor. A A08 documentou a reprodução numérica anterior, não reexecutada integralmente agora.
- QA visual e funcional: [execução 51056360402](https://github.com/LucasluftIVEEM/iveem-public/actions/runs/51056360402). Atributos ARIA redundantes nos 399 caminhos SVG removidos, mantendo título e seletor textual. Sem violações automatizadas nos oito estados, com contraste marcado para avaliação manual. Nenhuma alteração aos escores.

## Atualização da conferência em 27/12/2026

A [API municipal do Comex Stat](../analises/01-comex.json) confirmou os 7.182 pares de valor FOB e peso líquido. A [verificação complementar](../analises/05-contas.md) identifica o alcance das consultas ao Tesouro e do teste dos cinco limiares. O histórico de tentativas de download permanece registrado.
