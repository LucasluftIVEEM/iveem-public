"use strict";
// A review-only artifact; never publishes or runs visitor input through a model.
const fs=require("node:fs"),vm=require("node:vm"),crypto=require("node:crypto"),path=require("node:path"),assert=require("node:assert/strict");
const w={},ctx=vm.createContext({window:w});
for(const f of ["assets/marie-repertorio.js","assets/marie-banca.js","assets/marie-i18n.js","assets/iveem-native-i18n.js"])vm.runInContext(fs.readFileSync(f,"utf8"),ctx,{filename:f});
const baseLocales=["en-US","es","fr","zh","hi","ar","bn","id","ur"],locales=["pt-PT",...baseLocales,"en-GB"];
const localized=(s,l)=>l==="pt-PT"?w.IVEEM_NATIVE_I18N[s]?.[1]:l.startsWith("en-")?w.IVEEM_NATIVE_I18N[s]?.[0]:w.IVEEM_NATIVE_EXTRA[s]?.[l];
const originals=[...w.IVEEM_MARIE_REPERTOIRE,...w.IVEEM_DEFENSE_FAQ];
const hash=s=>crypto.createHash("sha256").update(s,"utf8").digest("hex");
function tokens(s,re){return (s.match(re)||[]).sort().join("|");}
function verify(source,value){
 if(typeof value!=="string"||!value.trim())return "missing";
 if(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/u.test(value)||/<\s*\/?\s*(?:script|iframe|object|embed|img|svg)\b/i.test(value))return "unsafe_markup";
 if(tokens(source,/\d+(?:[.,]\d+)*/g)!==tokens(value,/\d+(?:[.,]\d+)*/g))return "numbers_changed";
 if(tokens(source,/\b(?:IVEEM|CP|FF|BSOF|DEXT|HHI|CNAE|ECI|VAF|SOF|IEXP|ESE|RAIS|IBGE|UEPG|SICONFI|FINBRA|BCB|FOB|RT|RC)\b/g)!==tokens(value,/\b(?:IVEEM|CP|FF|BSOF|DEXT|HHI|CNAE|ECI|VAF|SOF|IEXP|ESE|RAIS|IBGE|UEPG|SICONFI|FINBRA|BCB|FOB|RT|RC)\b/g))return "scientific_identifier_changed";
 if(source===value)return "identical_requires_review";
 return null;
}
function reviewField(source,approved,proposal,regional=false){
 if(typeof approved==="string"&&approved.trim())return {source,sha256:hash(source),status:"native_existing",translation:approved};
 if(regional)return {source,sha256:hash(source),status:"regional_review_required"};
 if(!proposal)return {source,sha256:hash(source),status:"missing_draft"};
 const reason=proposal.reason||verify(source,proposal.translation);
 return reason?{source,sha256:hash(source),status:"rejected_or_unverified",reason,draft:proposal.translation??null}:{source,sha256:hash(source),status:"draft_needs_semantic_review",draft:proposal.translation};
}
assert.equal(verify("IVEEM 2023","IVEEM 2024"),"numbers_changed");
assert.equal(verify("CP","FF"),"scientific_identifier_changed");
assert.equal(reviewField("abc","existing",{translation:"replace"}).translation,"existing");
assert.equal(reviewField("abc",null,{translation:"def"}).status,"draft_needs_semantic_review");
if(process.argv.includes("--self-test")){console.log("Review guards: OK");process.exit(0);}
const input=process.argv[2]||"i18n-input",out=process.argv[3]||"marie-review";
fs.mkdirSync(out,{recursive:true});
const summary={status:"REVIEW_REQUIRED_NOT_DEPLOYABLE",originalSpecializedRecords:originals.length,locales:{}};
for(const locale of locales){
 const regional=locale==="pt-PT"||locale==="en-GB",lang=locale==="en-US"?"en":locale;
 let draftMap=new Map();
 if(!regional){
  const doc=JSON.parse(fs.readFileSync(path.join(input,lang+".json"),"utf8"));
  if(doc.status!=="REVIEW_REQUIRED_NOT_DEPLOYABLE"||doc.locale!==lang)throw Error("Unexpected review metadata: "+locale);
  for(const r of [...doc.proposals,...doc.rejected])draftMap.set(r.key,r);
 }
 const counts={},records=originals.map(r=>{
  const approved=w.IVEEM_MARIE_MATCHER.record(r.id,locale)||{};
  const fields={};
  const add=(name,source,existing)=>{if(typeof source!=="string"||!source)return;const field=reviewField(source,existing,draftMap.get(source.trim()),regional);fields[name]=field;counts[field.status]=(counts[field.status]||0)+1;};
  for(const k of ["q","a","objection","source"])add(k,r[k],approved[k]);
  r.aliases.forEach((source,i)=>add("alias_"+(i+1),source,localized(source,locale)));
  return {id:r.id,href:r.href||"#metodologia",fields};
 });
 summary.locales[locale]={fields:counts,recordsWithNativeAnswer:records.filter(r=>r.fields.a?.status==="native_existing").length,recordsWithoutNativeAnswer:records.filter(r=>r.fields.a?.status!=="native_existing").length};
 fs.writeFileSync(path.join(out,locale+".json"),JSON.stringify({status:summary.status,locale,records},null,2)+"\n");
}
fs.writeFileSync(path.join(out,"summary.json"),JSON.stringify(summary,null,2)+"\n");
console.log(JSON.stringify(summary,null,2));
