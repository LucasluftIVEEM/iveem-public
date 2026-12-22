# IVEEM Paraná — versão de divulgação 2026.12.22-r13-recup.1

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

Publicação de resultados analíticos agregados autorizada pelo autor em 22/12/2026. Atribuir as fontes e respeitar as licenças aplicáveis, inclusive ODbL quando incidente. Não se concede licença sobre arquivos de terceiros nem se afirma conclusão jurídica sobre a classificação de todos os derivados. A identificação das fontes e a consulta pública não certificam as edições históricas usadas. O pacote não contém microdados, contagens setoriais, denominadores de emprego, exportações, VAF, câmbio diário ou rubricas fiscais brutas. A desagregação fica restrita até avaliação de direitos e risco de inferência; a agregação reduz exposição, sem garantir risco nulo. A licença do código é independente.

## Limitações abertas
Autenticação integral histórica de Comex/VAF/BCB; conciliação de cinco rejeições FINBRA, 52 confrontos A03, A06 e demais diferenças de perímetro; identificação completa de todos os 88 ajustes fiscais; direitos específicos dos relatórios VAF; teste de divulgação de pequenas células; validação prospectiva e externa. Sem nova evidência, não substituir dados nem eliminar alertas. Resultados retrospectivos não estabelecem causalidade ou previsão de crises.

## Exportações e QA da interface
O portal gera CSV completo ou da seleção municipal, com separador ponto e vírgula, vírgula decimal, nome e código do município, ano, cinco escores, sinalizadores e versão. Campos vazios são ausências. A tabela de contribuição aritmética mostra escore × 0,25 somente quando o índice completo existe. As comparações temporais não alteram o painel nem recalculam parâmetros. Veja [registro de QA de 22/12/2026](../qa/2026-12-22.json). Foram executadas verificações em DOM simulado, não uma certificação do navegador ou domínio.
