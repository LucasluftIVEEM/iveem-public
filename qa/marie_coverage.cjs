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
const tr=(s,l)=>l==="pt-PT"?w.IVEEM_NATIVE_I18N[s]?.[1]??s:l.startsWith("en-")?w.IVEEM_NATIVE_I18N[s]?.[0]??s:w.IVEEM_NATIVE_EXTRA[s]?.[l]??s;
const known=new Set(orig.map(r=>r.id));
for(const id of Object.keys(w.IVEEM_MARIE_LOCAL_RECORDS))assert.ok(known.has(id),"Unknown ID "+id);
const originalFormulations=new Set([...faq.map(r=>r[2]),...orig.flatMap(r=>[r.q,...r.aliases])].map(s=>m.norm(s,"pt-BR")));
const report={kind:"native_catalog_coverage_not_certification",originalFormulations:originalFormulations.size,baseAnswers:faq.length+orig.length,locales:{}};
for(const l of locales){
 const rows=faq.map(r=>({id:"faq-"+r[1],q:tr(r[2],l),a:tr(r[3],l),phrases:[tr(r[2],l),r[2]]}));
 const missing=[],aliasMissing=[];let specialized=0,translatedAliases=0,aliasTotal=0;
 for(const r of orig){
  const v=m.record(r.id,l);
  aliasTotal+=r.aliases.length;
  // A source-language alias is not counted as a localized alias.
  for(const s of r.aliases){
   if(tr(s,l)!==s)translatedAliases++;else aliasMissing.push({id:r.id,alias:s});
  }
  if(!v?.q||!v?.a){missing.push(r.id);continue;}
  if(r.id.startsWith("M"))assert.ok(v.objection,"Missing counterpoint "+r.id+" "+l);
  if(r.id.startsWith("B"))assert.ok(v.source,"Missing source "+r.id+" "+l);
  specialized++;
  rows.push({id:r.id,q:v.q,a:v.a,phrases:[v.q,r.q,...r.aliases,...r.aliases.map(s=>tr(s,l))]});
 }
 let exact=0,ambiguous=0;
 for(const e of rows){
  assert.ok(e.q&&e.a);
  const hit=m.match(e.q,rows,l);
  if(hit.kind==="exact"&&hit.entry.id===e.id)exact++;
  else if(hit.kind==="suggest"&&hit.entries.some(x=>x.id===e.id))ambiguous++;
  else assert.fail("Unreachable canonical question "+l+" "+e.id);
 }
 report.locales[l]={nativeBaseAnswers:rows.length,specialized,exact,ambiguous,missing,translatedAliases,aliasTotal,aliasMissing};
}
const complete=Object.values(report.locales).every(r=>r.missing.length===0&&r.aliasMissing.length===0);
report.completeCatalog=complete;
fs.mkdirSync("marie-coverage",{recursive:true});
fs.writeFileSync("marie-coverage/report.json",JSON.stringify(report,null,2)+"\n");
console.log(JSON.stringify({originalFormulations:report.originalFormulations,baseAnswers:report.baseAnswers,completeCatalog:complete,locales:Object.fromEntries(Object.entries(report.locales).map(([l,r])=>[l,{nativeBaseAnswers:r.nativeBaseAnswers,missing:r.missing.length,exact:r.exact,ambiguous:r.ambiguous,translatedAliases:r.translatedAliases,aliasTotal:r.aliasTotal}]))},null,2));
if(process.argv.includes("--require-complete"))assert.ok(complete,"Native catalog is incomplete; do not remove the partial-translation notice");
