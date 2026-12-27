"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const w={},ctx=vm.createContext({window:w,document:{title:"IVEEM",readyState:"loading",addEventListener(){}},navigator:{languages:["pt-BR"]},localStorage:{getItem(){return null;}}});
for(const f of ["assets/iveem-native-i18n.js","assets/iveem-language.js"])vm.runInContext(fs.readFileSync(f,"utf8"),ctx,{filename:f});
const fixtures=[
 ["média de 396 municípios com escore disponível",["396"]],
 ["diferença Abatiá menos Curitiba: 0,1474",["Abatiá","Curitiba","0,1474"]],
 ["Fonte: base pública do IVEEM. Escores não são probabilidades de crise.",["IVEEM"]],
 ["Abatiá · IBGE 4100103 · 2022–2023 · Não foi possível carregar os dados. Use o botão de nova tentativa.",["Abatiá","IBGE","4100103","2022","2023"]],
 ["Paraná inteiro · 2006–2023 · panorama dos 399 municípios. Carregando e verificando os resultados científicos…",["2006","2023","399"]],
 ["Não foi possível carregar os dados. Use o botão de nova tentativa. Os avisos seguintes descrevem limitações conhecidas da pesquisa.",[]],
 ["Dados verificados: 399 municípios, 2006–2023, 7.182 registros.",["399","2006","2023"]],
 ["Disponível · Atenção: Mudança de classificação fiscal de 2018",["2018"]],
 ["Pato Branco/2008: CP, BSOF, DEXT e IVEEM indisponíveis por classificação CNAE incompleta; FF calculável. Ausência não é zero.",["Pato Branco","2008","CP","BSOF","DEXT","IVEEM","CNAE","FF"]],
 ["Indicadores selecionados por ano; escala de 0 a 1; série temporal. Use as setas esquerda e direita para consultar os valores de cada ano; Home e End para os extremos; Escape para fechar.",["0","1","Home","End"]],
 ["2023 · Fragilidade fiscal: 0,9412",["2023","0,9412"]],
 ["Escore de 2023: 0,9189. A participação implícita nessas atividades (1 − BSOF) é 8,1081% dos vínculos elegíveis; 91,8918% estão fora da classificação adotada.",["2023","0,9189","BSOF","8,1081","91,8918"]],
 ["Concentração produtiva (CP): 0,5412 → 0,3211. O escore diminuiu (B − A = -0,2201). Quanto maior, mais concentrados os vínculos formais em poucas atividades. Contribuição para a diferença agregada: -0,0550 ponto.",["CP","0,5412","0,3211","-0,2201","-0,0550"]],
 ["Abatiá tem emprego formal mais concentrado segundo o HHI do que Adrianópolis. Diferença B − A: -0,0124 ponto do índice.",["Abatiá","HHI","Adrianópolis","-0,0124"]],
 ["Maior contribuição aritmética em valor absoluto para a diferença: Fragilidade fiscal (FF) e Exposição externa (DEXT). Contribuições positivas elevam B − A; negativas reduzem essa diferença. Elas podem se compensar.",["FF","DEXT"]],
 ["Autonomia tributária implícita (RT/RC): Abatiá = 7,6541%; Adrianópolis = 4,7056%. Valores derivados do complemento do escore publicado, não de nova consulta aos insumos.",["RT/RC","Abatiá","7,6541","Adrianópolis","4,7056"]],
 ["Sinais de atenção: acima da mediana estadual; escore aumentou no intervalo.",[]],
 ["Resultado misto: 2 indicadores melhoraram e 1 piorou.",["2","1"]],
 ["Paraná inteiro · 2006–2023 · panorama dos 399 municípios",["2006","2023","399"]],
 ["7.179 de 7.182 observações município-ano disponíveis.",["7.179","7.182"]],
 ["2006: 0,5758 → 2023: 0,5393. Diferença B − A: -0,0365 ponto do índice. A média final é menor, indicando menor vulnerabilidade estrutural medida entre os municípios disponíveis. Isso não demonstra mudança contínua ou causalidade.",["2006","2023","0,5758","0,5393","-0,0365"]],
 ["Entre 2006 e 2023, o IVEEM diminuiu de 0,5643 para 0,5370 (diferença: -0,0272 ponto). Essa comparação é descritiva, não uma tendência contínua ou evidência causal.",["IVEEM","2006","2023","0,5643","0,5370","-0,0272"]],
 ["Antes de agir: Conferir receitas correntes e tributárias no Siconfi e nos demonstrativos municipais, capacidade arrecadatória e regras vigentes.",["Siconfi"]],
 ["Referência Paraná (2023): mediana 0,1234 entre 399 municípios com escore disponível. O município está acima da mediana, considerando a precisão integral disponível. Essa comparação é descritiva, não um limite de segurança.",["2023","0,1234","399"]],
 ["A consulta apresenta os resultados de 2023. A escala vai de 0 a 1: valores maiores representam maior vulnerabilidade medida, não uma porcentagem de risco.",["2023","0","1"]],
 ["HHI médio implícito: 0,1234. É a média dos HHI anuais implícitos, não a concentração calculada sobre o emprego somado do período.",["HHI","0,1234"]],
 ["2022: 0,1234 → 2023: 0,2345. Diferença: 0,1111 ponto do índice. Entre os dois anos, o escore aumentou, indicando maior concentração do emprego formal no ano final em relação ao inicial.",["2022","2023","0,1234","0,2345","0,1111"]],
 ["Escore: 0,1234 · mediana: 0,2345",["0,1234","0,2345"]],
 ["Concentração produtiva (CP): comparação indisponível; ausência não equivale a zero.",["CP"]],
 ["Possibilidades de ação orientadas pelos indicadores selecionados em 2022–2023. Os dados são históricos; confirme a situação atual antes de agir.",["2022–2023"]]
];
const locales=["pt-PT","en-US","en-GB","es","fr","zh","hi","ar","bn","id","ur"];
// A fallback to the original text must not mask missing catalogue entries.
// An explicit identical translation is valid, especially for pt-PT.
const keys=new Set([...Object.keys(w.IVEEM_NATIVE_I18N),...Object.keys(w.IVEEM_NATIVE_EXTRA)]);
for(const source of keys){
  const pair=w.IVEEM_NATIVE_I18N[source],extra=w.IVEEM_NATIVE_EXTRA[source];
  for(const l of locales){
    const entry=l==="pt-PT"?pair?.[1]:l.startsWith("en-")?pair?.[0]:extra?.[l];
    assert.ok(typeof entry==="string"&&entry.trim(),l+" missing translation for "+source);
  }
}
console.log("OK:",keys.size,"catalogue entries in all translated locale options.");
for(const l of locales)for(const [source,required] of fixtures){const actual=w.IVEEM_LANGUAGE.translateText(source,l);assert.ok(actual&&typeof actual==="string");if(l!=="pt-PT")assert.notEqual(actual,source,l+" "+source);for(const value of required)assert.ok(actual.includes(value),l+" "+actual+" missing "+value);}
for(const [pattern,en,kind] of w.IVEEM_NATIVE_PATTERNS){const re=new RegExp(pattern,"u");assert.ok(re);if(kind==="heading")continue;const placeholder=s=>[...s.matchAll(/\{(\d+)\}/g)].map(x=>x[1]).sort().join(",");for(const l of locales.filter(l=>!l.startsWith("en-"))){const target=w.IVEEM_LOCALIZED_PATTERNS[pattern]?.[l];assert.ok(target,l+" missing "+pattern);assert.equal(placeholder(target),placeholder(en),l+" placeholder mismatch "+pattern);}}
console.log("OK: native dynamic consultation fixtures and template placeholders in all 11 translated locale options.");

// Regional review: exact scientific statements, not global PT spelling changes.
const reviewedPortugal=[
 ["Média dos escores anuais de exposição externa, que combinam intensidade exportadora e exposição setorial normalizadas; não é porcentagem de exportações.","Média das pontuações anuais de exposição externa, que combinam intensidade exportadora e exposição setorial normalizadas; não é uma percentagem de exportações."],
 ["Selecione município e período para consultar os escores.","Selecione o município e o período para consultar as pontuações."],
 ["Não é possível dizer se o IVEEM melhorou ou piorou: falta um dos escores.","Não é possível dizer se o IVEEM melhorou ou piorou: falta uma das pontuações."],
 ["Falta escore no ano inicial ou final.","Falta a pontuação do ano inicial ou final."],
 ["O painel contém escores agregados, não microdados nem rubricas brutas. Consulte o","O painel contém pontuações agregadas, não microdados nem rubricas brutas. Consulte o"]
];
for(const [source,expected] of reviewedPortugal){
 assert.ok(w.IVEEM_NATIVE_I18N[source],source);
 assert.equal(w.IVEEM_LANGUAGE.translateText(source,"pt-PT"),expected);
 assert.equal(w.IVEEM_LANGUAGE.translateText(source,"pt-BR"),source);
}
// Synthetic catalogue entry in memory only: exercise the British adapter without
// changing the scientific catalogue, published data or original Portuguese text.
const regionalSource="Teste regional sintético";
const us="Analyze labor, modeling, defense, neighbors and normalization. The data license permits analysis. The policy may license use. See https://example.org/labor/normalization and labor@example.org.";
w.IVEEM_NATIVE_I18N[regionalSource]=[us,regionalSource];
assert.equal(w.IVEEM_LANGUAGE.translateText(regionalSource,"en-US"),us);
assert.equal(w.IVEEM_LANGUAGE.translateText(regionalSource,"en-GB"),"Analyse labour, modelling, defence, neighbours and normalisation. The data licence permits analysis. The policy may license use. See https://example.org/labor/normalization and labor@example.org.");
delete w.IVEEM_NATIVE_I18N[regionalSource];
console.log("OK: selected regional scientific phrases, British spelling and intact links.");
