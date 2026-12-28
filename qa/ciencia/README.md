# Reprodução da edição 0.4.0

Execute a partir da raiz do repositório em uma cópia de trabalho. A saída dos programas de cálculo substitui os resultados correspondentes dessa cópia. Guarde a referência sob a tag v0.4.0. Para interpretar os resultados consulte [o catálogo](../../ciencia/README.md). Nenhum programa deve carregar dados privados para o site.

## Com os arquivos públicos

Em Linux use Python 3.11 ou posterior, Node 22 ou posterior e as dependências numpy, scipy, lxml, jsonschema, PyYAML, pyshp, shapely (2.1 ou posterior), pyproj, Markdown, playwright. Nessa execução foram usados NumPy 2.3.5 e SciPy 1.17.0 para a análise estatística. O laboratório usa JavaScript local sem API externa. Para repetir os testes com os dados fixados:

```sh
sha256sum -c ciencia/SHA256SUMS
python qa/validar_painel.py --testar
python qa/ciencia/validacao.py
python qa/ciencia/tempo.py
python qa/ciencia/fluxos.py
node qa/ciencia/vizinhos.cjs
node qa/ciencia/modelos.cjs
node qa/ciencia/semantica.cjs
node qa/caderno_i18n.cjs
node qa/site_i18n.cjs
node qa/marie_i18n.cjs
node qa/marie_numeros.cjs
node qa/revisao.cjs
python qa/ciencia/conferir.py
```

Os arquivos de saída em ponto flutuante podem variar nos últimos dígitos com a versão das bibliotecas. Verifique a integridade antes da reexecução. Os testes de navegador requerem Chromium e axe-core 4.10.3. Sirva a raiz via localhost na porta 8765. O caminho de um Chromium do sistema pode ser informado em CHROME ao script navegador.py.

```sh
npm install --prefix /tmp/iveem-axe --no-save --ignore-scripts axe-core@4.10.3
python -m playwright install chromium
python -m http.server 8765 --bind 127.0.0.1 &
python qa/accessibility.py
python qa/ciencia/navegador.py /tmp/iveem-navegador.json
python qa/ciencia/contraste.py /tmp/iveem-contraste.json
python qa/analises_idiomas.py
```

## Coletas e reconstrução

Use um diretório de cache externo vazio para cada coleta. A edição arquivada corresponde ao dia 27/12/2026. Uma fonte revisada exige registro de nova data e novos hashes. A incidência em meses e anos de classificações fiscais diferentes deve ser tratada antes de qualquer substituição de série.

```sh
mkdir -p ../cache-iveem
python qa/ciencia/ibge.py ../cache-iveem
python qa/ciencia/cambio.py ../cache-iveem/bcb
curl -fLsS https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/UFs/PR/PR_Municipios_2022.zip -o ../cache-iveem/pr22.zip
python qa/ciencia/espaco.py ../cache-iveem/pr22.zip
curl -fLsS https://raw.githubusercontent.com/citation-file-format/citation-file-format/1.2.0/schema.json -o ../cache-iveem/cff.json
python qa/ciencia/citacao.py ../cache-iveem/cff.json
python qa/ciencia/relatorio.py /tmp/iveem-relatorio.pdf
```

Para a reconstrução histórica completa dos agregados é necessário acesso autorizado aos insumos originais. Arquivos esperados no diretório externo INSUMOS — base.zip com rais_pr_municipio_divisao_AAAA.csv, rais_2011.csv, fontes_rais.json, metadados_rais.json, a07_brutos.json, a08.json, comex_AAAA.csv e vaf_AAAA.html para os 18 anos. A24 é o caminho da conciliação R13 com limiar 0,02. As razões fiscais diretas usam as rubricas públicas. As consultas dos demais limiares e a verificação de AUC usam ainda a mestra e os cinco CSV documentados na revisão anterior.

```sh
python qa/ciencia/reconstruir.py "$INSUMOS" ../cache-iveem/bcb "$A24" ../cache-iveem/matriz.json
OPENBLAS_NUM_THREADS=1 python qa/ciencia/tabelas.py ../cache-iveem/matriz.json ../cache-iveem/regioes.json
python qa/ciencia/expansivo.py ../cache-iveem/matriz.json
python qa/verificar_tabela10.py "$INSUMOS/mestra.csv"
python qa/verificar_limiares.py "$TAU01" "$A24" "$TAU03" "$TAU04" "$TAU05"
```

O arquivo intermediário matriz.json é de uso restrito. Os registros têm a ordem código, ano, emprego elegível, CP, FF, BSOF, ESE, IEXP, entropia setorial auxiliar, tipo de FF, DEXT, índice, DEXT expansiva e índice expansivo. As referências numéricas no arquivo referencias.json são inteiros em unidades de 0,0001 transcritos de células selecionadas da monografia. Os scripts não executam programas dos pacotes históricos. A cópia local das entradas autorizadas e os microdados da RAIS não são parte do repositório público.

## Reprodução histórica do bootstrap

A divergência da Tabela 11 foi resolvida. Consulte [09-bootstrap.md](../../ciencia/09-bootstrap.md) e os hashes em [09-bootstrap.json](../../ciencia/09-bootstrap.json). Para reproduzir os seis valores-p, preserve a ordem crescente dos identificadores históricos (413–451), em vez de ordenar pelos códigos oficiais do IBGE. Os insumos e a rotina original estão no pacote interno de reprodução de 27/12/2026. A primeira reimplementação com códigos oficiais permanece como sensibilidade Monte Carlo.

### Conferência de 28/12/2026

O programa adicional usa a matriz reconstruída localmente na primeira etapa. Com a planilha de mapeamento PR autorizada, instale openpyxl antes de executar o comando.

```sh
OPENBLAS_NUM_THREADS=1 python qa/ciencia/bootstrap.py ../cache-iveem/matriz.json ../cache-iveem/regioes.json "$MAPA_PR_XLSX"
```

Sem a planilha, omita o último argumento para conferir os resultados com a ordem dos códigos publicada em 09-rechecagem.json. Nesse caso o verificador não reescreve a evidência de origem. Em ambos os modos é necessário o arquivo de trabalho de emprego. Não o copie ao repositório. O teste público em conferir.py valida as contagens, os denominadores e os resultados do documento sem os insumos privados. A nova edição do relatório se chama relatorio-rev1.pdf. Preserve o PDF de 27/12 na raiz de ciencia.
