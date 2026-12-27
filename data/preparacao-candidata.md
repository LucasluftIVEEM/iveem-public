# Preparação interna de futuras versões da série

A edição publicada continua sendo a referência 2026.12.22-r13-recup.1 (2006–2023). Este procedimento não coleta novos anos, não modifica escores e não autoriza publicação.

## 1. Preparar uma cópia externa

Reunir as edições autorizadas das cinco fontes (RAIS, FINBRA/Siconfi, Comex Stat, BCB e VAF), documentar a origem, licença, cobertura, tratamentos e SHA-256 dos insumos, inclusive eventual manifesto que consolide vários arquivos. Guardar arquivos brutos e resultados em diretório externo ao repositório. Não incluir microdados, contagens restritas ou identificadores privados nos commits.

## 2. Reconstruir e verificar

Usar o procedimento em [qa/ciencia/README.md](../qa/ciencia/README.md) para reproduzir a edição histórica. O código histórico tem anos fixos; estendê-lo exige revisar as classificações, os perímetros contábeis e a disponibilidade de todas as fontes. Uma atualização da normalização mínimo–máximo pode alterar toda a série histórica: não tratar esse efeito como mera correção de erro.

Gerar um JSON candidato no esquema compact-v1, com 399 códigos municipais em cada ano, de 2006 até o último ano candidato. Não completar artificialmente anos indisponíveis. Criar um manifesto externo contendo:

- status: candidate; schema: compact-v1; reference_version: 2026.12.22-r13-recup.1; version: identificador novo;
- first_year e last_year (inteiros); sha256: digest do arquivo candidato;
- sources: objeto com chaves RAIS, FINBRA/Siconfi, Comex Stat, BCB e VAF; cada fonte contém edition, provenance, licensing, coverage, treatments e sha256 (hash do insumo ou manifesto);
- historical_changes: lista de objetos codigo_ibge_7d, ano, motivo e evidencia, um por chave histórica materialmente alterada.

Os metadados são declarações a conferir, não autenticação automática. Ausências ou sinalizadores novos que não cabem no esquema atual exigem revisão explícita do código e da documentação.

## 3. Executar a comparação offline

```bash
python qa/validar_candidata.py --self-test
python qa/validar_candidata.py --candidato /caminho/externo/candidato.json --manifesto /caminho/externo/manifesto.json --saida /caminho/externo/relatorio.json
```

O relatório identifica cobertura, lacunas, alterações históricas, magnitude das diferenças, novas linhas e justificativas faltantes. A tolerância de 1e-10 serve apenas ao confronto numérico; não representa critério científico de relevância. O teste de expansão usa dados artificiais exclusivamente em memória e não produz escores para 2024.

## 4. Revisar antes de qualquer publicação

Verificar os insumos e seus hashes, reproduzir a metodologia, investigar diferenças, testar sensibilidades, documentar a comparabilidade, atualizar análise e interface de forma versionada, e revisar o direito de redistribuir cada conjunto. A validação estrutural não constitui aprovação científica, editorial ou jurídica. Nenhum script deste fluxo promove a candidata ou altera o manifesto oficial. A revisão independente e os registros formais serão etapas posteriores ao fechamento interno.
