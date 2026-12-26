"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const w={},ctx=vm.createContext({window:w,document:{title:"IVEEM",readyState:"loading",addEventListener(){}},navigator:{languages:["pt-BR"]},localStorage:{getItem(){return null;}}});
for(const f of ["assets/iveem-native-i18n.js","assets/iveem-language.js"])vm.runInContext(fs.readFileSync(f,"utf8"),ctx,{filename:f});
const fixtures=[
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
for(const l of locales)for(const [source,required] of fixtures){const actual=w.IVEEM_LANGUAGE.translateText(source,l);assert.ok(actual&&typeof actual==="string");if(l!=="pt-PT")assert.notEqual(actual,source,l+" "+source);for(const value of required)assert.ok(actual.includes(value),l+" "+actual+" missing "+value);}
for(const [pattern,en,kind] of w.IVEEM_NATIVE_PATTERNS){const re=new RegExp(pattern,"u");assert.ok(re);if(kind==="heading")continue;const placeholder=s=>[...s.matchAll(/\{(\d+)\}/g)].map(x=>x[1]).sort().join(",");for(const l of locales.filter(l=>!l.startsWith("en-"))){const target=w.IVEEM_LOCALIZED_PATTERNS[pattern]?.[l];assert.ok(target,l+" missing "+pattern);assert.equal(placeholder(target),placeholder(en),l+" placeholder mismatch "+pattern);}}
console.log("OK: native dynamic consultation fixtures and template placeholders in all 11 translated locale options.");
