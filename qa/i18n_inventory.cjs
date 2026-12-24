"use strict";
// Only public source files. No visitor input, user data, or remote translation requests.
const fs = require("node:fs");
const vm = require("node:vm");
const acorn = require("acorn");
const parse5 = require("parse5");
const paths = ["index.html","consulta/index.html","comparador/index.html","metodologia/index.html","dados/index.html","perguntas/index.html","sobre/index.html","contato/index.html","privacidade/index.html","boletim-semanal/index.html","informacoes-legais.html","licenca-dados-v1.html"];
const locales = ["pt-PT","en-US","en-GB","es","fr","zh","hi","ar","bn","id","ur"];
const read = f => fs.readFileSync(f,"utf8");
const ctx = vm.createContext({window: Object.create(null)});
for (const file of ["assets/iveem-native-i18n.js","assets/marie-banca.js","assets/marie-repertorio.js","assets/portal-catalogo.js"]) {
  vm.runInContext(read(file),ctx,{filename:file,timeout:2000});
}
const w = ctx.window, dict = w.IVEEM_NATIVE_I18N || {}, extra = w.IVEEM_NATIVE_EXTRA || {};
const proper = new Set(["Paraná","IVEEM","Marie","Lucas Luft","Lucas Luft.","UEPG","RAIS","IBGE","CP","FF","BSOF","DEXT","HHI","CNAE","ECI","VAF","SOF","IEXP","ESE","ORCID","LinkedIn","GitHub","GitHub Pages","WCAG","ODbL 1.0","Comex Stat","Comex Stat/MDIC","SICONFI/STN","IBGE/CONCLA","RAIS/MTE","SEFA-PR","TCE-PR","CONCLA/CNAE","FINBRA / SICONFI / STN — FF","SEFA-PR / IPARDES — VAF","MTE — RAIS","MDIC — Comex Stat","SEFA-PR — IPM/VAF","IBGE — CONCLA/CNAE","(ODbL 1.0).","OCDE (2025), Place-Based Policies for the Future","MDIC, Acesse o Mundo","Vulnerabilidade econômica estrutural nos municípios do Paraná: construção e validação do IVEEM (2006–2023)","Vulnerabilidade econômica estrutural nos municípios do Paraná: construção e validação do IVEEM (2006–2023).","LUFT, Lucas. IVEEM Paraná: Índice de Vulnerabilidade Econômica Estrutural Municipal (2006–2023). 2026. Disponível em: https://iveem.com.br/.","IVEEM Paraná: painel de resultados agregados, 2006–2023"]);
for (const item of w.IVEEM_CITIES || []) proper.add(item[1]);
const candidate = new Map(), ignored = new Map();
function add(value, source, type) {
  if(typeof value!=="string") return;
  const key=value.trim();
  if(!/\p{L}{2}/u.test(key)) return;
  if(proper.has(key)||/^(?:https?:\/\/|mailto:|@)|^[\w.+-]+@[\w.-]+\.\w+$|^[A-Z0-9 .·/–−+()=²³%*-]{2,}$/u.test(key)){
    ignored.set(key,"identifier_or_original_reference");return;
  }
  const row=candidate.get(key)||{key,types:[],sources:[]};
  if(!row.types.includes(type))row.types.push(type);
  if(!row.sources.includes(source))row.sources.push(source);
  candidate.set(key,row);
}
const excluded = new Set(["script","style","noscript","code","pre","kbd","samp","svg","template","textarea"]);
function scanHTML(node,file,skip=false){
  const attr=Object.fromEntries((node.attrs||[]).map(x=>[x.name,x.value]));
  const cl=(attr.class||"").split(/\s+/);
  const excludedNode=skip||excluded.has(node.tagName)||attr.translate==="no"||cl.includes("brand")||cl.includes("formula")||attr.id==="citation-text"||attr.contenteditable==="true";
  if(excludedNode)return;
  if(node.nodeName==="#text")add(node.value,file,"html");
  if(node.tagName==="input"||node.tagName==="select"||node.tagName==="option") {
    // Stable option values, IDs and user-provided values are never translated.
    if(node.tagName==="option"&&!Object.hasOwn(attr,"value"))return;
  }
  for(const a of ["aria-label","placeholder","title","alt"])if(attr[a])add(attr[a],file,"attribute");
  for(const child of node.childNodes||[])scanHTML(child,file,false);
}
for(const file of paths){const html=parse5.parse(read(file));scanHTML(html,file);}
for(const [label,list] of [["marie-repertorio",w.IVEEM_MARIE_REPERTOIRE],["marie-banca",w.IVEEM_DEFENSE_FAQ]]) {
  for(const r of list||[]){
    for(const field of ["q","a","objection","source"])add(r[field],label+":"+r.id+":"+field,"marie");
    for(const alias of r.aliases||[])add(alias,label+":"+r.id+":alias","marie_alias");
  }
}
function visit(n,parent,file){
  if(!n||typeof n!=="object")return;
  const natural=s=>typeof s==="string"&&s.length>=5&&/\p{L}{2}/u.test(s)&&(/\s/u.test(s)||/[áéíóúãõçâêôà]/i.test(s))&&!/^(?:https?:|\/|#|[.][a-z]|data:|[a-z][a-z0-9_-]+$)/.test(s)&&!/[<>{}]/.test(s);
  if(n.type==="Literal"&&natural(n.value))add(n.value,file+":"+n.loc.start.line,"runtime_literal_candidate");
  if(n.type==="TemplateLiteral"&&n.expressions.length===0){const s=n.quasis[0].value.cooked;if(natural(s))add(s,file+":"+n.loc.start.line,"runtime_literal_candidate");}
  if(n.type==="BinaryExpression"&&n.operator==="+"&&!(parent?.type==="BinaryExpression"&&parent.operator==="+")){
    const pieces=[];let slot=0;
    function flatten(x){if(x.type==="BinaryExpression"&&x.operator==="+"){flatten(x.left);flatten(x.right);}else if(x.type==="Literal"&&typeof x.value==="string")pieces.push(x.value);else pieces.push("{"+(++slot)+"}");}
    flatten(n);const s=pieces.join("");
    if(slot&&natural(s.replace(/\{\d+\}/g,""))&&s.length>=15)add(s,file+":"+n.loc.start.line,"dynamic_template_requires_review");
  }
  if(n.type==="TemplateLiteral"&&n.expressions.length){const s=n.quasis.map((q,i)=>q.value.cooked+(i<n.expressions.length?"{"+(i+1)+"}":"")).join("");if(natural(s.replace(/\{\d+\}/g,"")))add(s,file+":"+n.loc.start.line,"dynamic_template_requires_review");}
  for(const [k,v] of Object.entries(n)){if(["loc","start","end"].includes(k))continue;if(Array.isArray(v))for(const e of v)visit(e,n,file);else if(v&&typeof v==="object"&&v.type)visit(v,n,file);}
}
for(const file of ["portal.js","assets/glossario.js"]){visit(acorn.parse(read(file),{ecmaVersion:"latest",locations:true,sourceType:"script"}),null,file);}
function existing(key,locale){const val=locale==="pt-PT"?dict[key]?.[1]:locale==="en-US"||locale==="en-GB"?dict[key]?.[0]:extra[key]?.[locale];return typeof val==="string"&&val.trim()&&val!==key?val:null;}
const rows=[...candidate.values()].sort((a,b)=>a.key.localeCompare(b.key,"pt-BR")).map(r=>({...r,existing:Object.fromEntries(locales.map(l=>[l,existing(r.key,l)]).filter(([,v])=>v))}));
const coverage=Object.fromEntries(locales.map(l=>[l,{entries:rows.filter(r=>r.existing[l]).length,missingOrUnverified:rows.filter(r=>!r.existing[l]).length,staticEntries:rows.filter(r=>r.types.some(t=>t==="html"||t==="attribute")&&r.existing[l]).length}]));
const result={schema:1,scope:"Public source text inventory; candidates, not certification of translation completeness or quality",locales,total:rows.length,staticCandidates:rows.filter(r=>r.types.some(t=>t==="html"||t==="attribute")).length,marieCandidates:rows.filter(r=>r.types.some(t=>t.startsWith("marie"))).length,dynamicCandidates:rows.filter(r=>r.types.includes("dynamic_template_requires_review")).length,coverage,ignored:[...ignored].map(([key,reason])=>({key,reason})),rows};
fs.mkdirSync("i18n-review",{recursive:true});
fs.writeFileSync("i18n-review/inventory.json",JSON.stringify(result,null,2)+"\n");
console.log(JSON.stringify({total:result.total,staticCandidates:result.staticCandidates,marieCandidates:result.marieCandidates,dynamicCandidates:result.dynamicCandidates,coverage},null,2));
