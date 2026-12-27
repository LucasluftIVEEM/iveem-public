"use strict";
// This is a catalog audit, not a linguistic certification or free-conversation benchmark.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const w={},ctx=vm.createContext({window:w});
for(const f of ["assets/marie-repertorio.js","assets/marie-banca.js","assets/iveem-native-i18n.js","assets/marie-i18n.js"])vm.runInContext(fs.readFileSync(f,"utf8"),ctx,{filename:f});
const m=w.IVEEM_MARIE_MATCHER,orig=[...w.IVEEM_MARIE_REPERTOIRE,...w.IVEEM_DEFENSE_FAQ];
const locales=["pt-PT","en-US","en-GB","es","fr","zh","hi","ar","bn","id","ur"];
const faq=[...fs.readFileSync("perguntas/index.html","utf8").matchAll(/<details class="faq-item" data-faq-id="faq-(\d+)"><summary>([^<]+)<\/summary><p>([^<]+)<\/p>/g)];
assert.equal(faq.length,100);
assert.equal(new Set(orig.map(r=>r.id)).size,orig.length);
const localized=(s,l)=>l==="pt-PT"?w.IVEEM_NATIVE_I18N[s]?.[1]:l.startsWith("en-")?w.IVEEM_NATIVE_I18N[s]?.[0]:w.IVEEM_NATIVE_EXTRA[s]?.[l];
const tr=(s,l)=>localized(s,l)??s;
const source=[...faq.map(r=>({id:"faq-"+r[1],q:r[2],a:r[3]})),...orig];
assert.equal(source.length,358);
assert.equal(new Set(source.map(r=>r.id)).size,358);
const catalog={};vm.runInNewContext(fs.readFileSync("assets/portal-catalogo.js","utf8"),{window:catalog});
const html=["metodologia","consulta","dados","sobre","contato"].map(p=>fs.readFileSync(p+"/index.html","utf8")).join("\n");
const byId=Object.fromEntries(source.map(r=>[r.id,r]));
function digits(s){
 // Comparar sequências numéricas entre alfabetos, sem inferir equivalência linguística.
 const text=s.normalize("NFKC").replace(/[٠-٩۰-۹০-৯०-९]/gu,d=>[0x660,0x6f0,0x9e6,0x966].map(n=>d.codePointAt(0)-n).find(v=>v>=0&&v<=9));
 return (text.replace(/[.,٫٬\u00a0\u202f ](?=\d)/gu,"").match(/\d+/g)||[]).sort();
}
for(const r of source){
 assert.ok(r.a.trim() && r.q.trim());
 if(r.href)assert.ok(html.includes('id="'+r.href.slice(1)+'"'),r.id+" link");
 if(r.id.startsWith("faq-"))assert.ok(catalog.IVEEM_FAQ_HTML.includes(r.a),r.id+" texto divergente");
 if(/^[BA]/.test(r.id))assert.ok(r.source.endsWith("questão "+Number(r.id.slice(1))),r.id);
 for(const l of locales){
  const a=r.id.startsWith('faq-')?localized(r.a,l):m.record(r.id,l)?.a;
  assert.ok(a?.trim(),r.id+" "+l);
  assert.deepEqual(digits(a),digits(r.a),r.id+" "+l);
 }
}
if(process.argv[2]){
 const field=s=>'"'+String(s).replaceAll('"','""')+'"';
 const rows=[["id","idioma","pergunta","resposta"]];
 for(const r of source)for(const l of ["pt-BR",...locales]){
  const t=l==="pt-BR"?r:r.id.startsWith("faq-")?{q:localized(r.q,l),a:localized(r.a,l)}:m.record(r.id,l);
  assert.ok(t.q?.trim()&&t.a?.trim(),r.id+" "+l);
  rows.push([r.id,l,t.q,t.a]);
 }
 fs.writeFileSync(process.argv[2],"\uFEFF"+rows.map(row=>row.map(field).join(";")).join("\n")+"\n");
}
const series=JSON.parse(fs.readFileSync("data/iveem.json","utf8"));
const avg=y=>{const a=series.filter(r=>r[1]===y&&r[6]!==null);return a.reduce((v,r)=>v+r[6],0)/a.length;};
const fmt=x=>(Math.trunc(x*10000)/10000).toFixed(4).replace(".",",");
const expect=(id,text)=>assert.ok(byId[id].a.includes(text),id+" "+text);
for(const y of [2006,2023])expect("B01",fmt(avg(y)));
assert.ok(avg(2021)<avg(2006),"B23 e A38");
expect("B57",fmt(series.find(r=>r[0]==="4109609"&&r[1]===2023)[6]));
for(const key of [series.length,series.filter(r=>r[6]!=null).length])expect("M073",key.toLocaleString("pt-BR"));
for(const row of series.filter(r=>r[6]===null))expect("M072",new Map(catalog.IVEEM_CITIES).get(row[0]));
for(const [id,x] of [["M024",(.2+.8+.6+.4)/4],["M031",(.5-1/86)/(1-1/86)],["M040",1-20/100],["M050",1-300/1000]])expect(id,fmt(x));
for(const [id,t] of [["M058","19 divisões"],["M054","22 divisões"],["M030","86"],["M063","SGS 1"],["B22","não significa 70%"],["B15","reprodução integral"],["A39","exploratório"],["M042","Solvência"],["B60","exploratórias"]])expect(id,t);
console.log(JSON.stringify({respostas:source.length,pares_numericos:source.length*locales.length,com_algarismos:source.filter(r=>digits(r.a).length).length,media_2006:avg(2006),media_2021:avg(2021),media_2023:avg(2023)},null,2));
