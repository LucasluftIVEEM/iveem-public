"use strict";
const fs=require('node:fs'), assert=require('node:assert/strict');
global.window={};
require('../../assets/iveem-native-i18n.js');
require('../../analises/idiomas.js');
const src=fs.readFileSync('analises/idiomas.js','utf8');
const rows=JSON.parse(src.match(/const rows=(\[[\s\S]*?\n\]);/)[1]);
const med=/median|médian|中位|وسيط|माध्यिका|মধ্যক|وسطانی|میڈین|মিডিয়ান/i;
const odds=/chances|momios|cotes|odds|比值比|أرجحية|ऑड्स|অডস|اوڈز/i;
const neg=/\b(?:no|not|ne|ni|cannot|tidak|nem|não|pas|nor|doesn.t)\b|لا |ليس|不|无|नहीं|न तो|নয়|না|نہیں|نہ |无法|不能/iu;
const entries=Object.keys(window.IVEEM_NATIVE_I18N).filter(k=>/mediana/i.test(k));
const locales=['pt-BR','pt-PT','en-US','en-GB','es','fr','zh','id','ar','hi','bn','ur'];
const report=[];
for(const lang of locales){
 const tr=i=>window.IVEEM_RESEARCH_TEXT(rows[i][0],lang);
 const numbers=rows.map((r,i)=>i).filter(i=>/median[ao]/i.test(rows[i][0]));
 for (const i of numbers)assert.ok(med.test(tr(i)),lang+' #'+i+' '+tr(i));
 for(const k of entries){
  const v=lang==='pt-BR'?k:lang==='pt-PT'?window.IVEEM_NATIVE_I18N[k][1]:lang.startsWith('en')?window.IVEEM_NATIVE_I18N[k][0]:window.IVEEM_NATIVE_EXTRA[k][lang];
  assert.ok(med.test(v),lang+' '+k.slice(0,30))
 }
 for(const i of [9,29])assert.ok(odds.test(tr(i)),lang+' '+i);
 for(const i of [29,85,111,215,310])assert.ok(neg.test(tr(i)),lang+' '+i+' '+tr(i));
 assert.ok(/0[.,]10/.test(tr(29)),lang);
 report.push({idioma:lang,mediana_painel:entries.length,mediana_caderno:numbers.length,razao_chances:2,negacao:5,incremento:1})
}
console.log(JSON.stringify(report,null,2))
