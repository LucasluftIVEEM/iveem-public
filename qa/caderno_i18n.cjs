"use strict";
// Exercita também os modelos que não aparecem no ano e município iniciais.
const fs=require("node:fs"),assert=require("node:assert/strict");
const src=fs.readFileSync("analises/idiomas.js","utf8");
const rows=JSON.parse(src.match(/const rows=(\[[\s\S]*?\n\]);/)[1]);
const locales=JSON.parse(src.match(/const locales=(\[.*?\]);/)[1]);
global.window={};
require("../analises/idiomas.js");
const tr=window.IVEEM_RESEARCH_TEXT;
const params=s=>(s.match(/\{\d\}/g)||[]).sort();
const fill=s=>s.replace(/\{(\d)\}/g,(_,k)=>"Z"+k+"Ω");
const digits=s=>(s.replace("10⁻¹⁰","").match(/\d+/g)||[]).sort();
assert.equal(new Set(rows.map(r=>r[0])).size,rows.length);
assert.equal(rows.length,355);
let checks=0;
for(const row of rows){
 assert.equal(row.length,11);
 const key=row[0],example=fill(key);
 for(const l of [...locales,"en-GB"]){
  const expected=row[locales.indexOf(l==="en-GB"?"en-US":l)];
  assert.ok(expected.trim()&&!/⁇|�|9281\d/.test(expected),key+" "+l);
  assert.deepEqual(params(expected),params(key),key+" "+l);
  assert.equal(tr(example,l),fill(expected),key+" "+l);
  if(!l.startsWith("pt")){
    const original=digits(row[1]);
    if(l==="zh"&&/December/.test(row[1]))original.push("12");
    assert.deepEqual(digits(expected),original.sort(),key+" "+l);
  }
  checks++;
 }
}
for(const lang of [...locales,"en-GB"]){
 const flags="Confronto fiscal parcial em A03 | FF recuperada na lista A03 | A DCA não contém o par de contas necessário à conferência. Consulte o tratamento da FF.";
 const sample="RREO do último bimestre convertido à base equivalente bruta. O tratamento usa RC de R$ 24.263.008,35 e RT de R$ 2.338.923,80. A FF calculada com o RREO é 0,90360124. Soma-se o ajuste mediano de +0,00550617 ponto, estimado com 8 anos. A equivalência é uma aproximação.";
 for(const raw of [flags,sample,"FF de 2023 menos 2022","Simulação · 2007 · 0,5342","· Transição RAIS/eSocial"]){
  const value=tr(raw,lang);
  assert.ok(value,lang+" "+raw);
  assert.deepEqual(digits(value),digits(raw),lang);
  if(!lang.startsWith("pt"))assert.notEqual(value,raw,lang);
 }
}
console.log(rows.length,"textos ou modelos e",checks,"combinações de idioma verificadas.");
