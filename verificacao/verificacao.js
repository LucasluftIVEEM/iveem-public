(()=>{
"use strict";
const $=id=>document.getElementById(id), lang=window.IVEEM_LANGUAGE;
const locales=["pt","en","es","fr","zh","id","ar","hi","bn","ur"];
const text=key=>{
 const locale=lang.locale;
 if(locale==="pt-PT"&&window.IVEEM_AUDIT_PT[key])return window.IVEEM_AUDIT_PT[key];
 const words=window.IVEEM_AUDIT_TEXT[key]?.split("|");
 if(!words)throw new Error(key);
 return words[locales.indexOf(locale.split("-")[0])]||words[0];
};
const el=(tag,value="",cls="")=>{
 const node=document.createElement(tag);
 node.textContent=value;
 if(cls)node.className=cls;
 return node;
};
function link(label,url){
 const node=el("a",label);node.href=url;return node;
}
function renderText(){
 for(const node of document.querySelectorAll("[data-i]"))node.textContent=text(node.dataset.i);
 document.title=text("title")+" · IVEEM Paraná";
}
const fold=s=>s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");
let consulted=false,notice='';
let catalog,report,snapshot,items=[],page=0,external=false,busy=false;
const perPage=10;
function localize(){
 items=Object.entries(catalog.itens).map(([id,r])=>{
  let q=r.pergunta,a=r.resposta;
  if(lang.locale!=="pt-BR"){
   if(id.startsWith("faq-")){
    q=lang.translateText(q);a=lang.translateText(a);
   }else{
    const entry=window.IVEEM_MARIE_MATCHER.record(id,lang.locale);
    q=entry.q;a=entry.a;
   }
  }
  return {id,q,a,r,index:fold([id,q,a,r.pergunta,r.resposta,r.parecer].join(" "))};
 });
}
function card({id,q,a,r},active){
 const box=el("details"),summary=el("summary"),code=el("b",id);
 code.dir="ltr";box.id="entry-"+id;
 summary.append(code,el("span",q));box.append(summary);
 const panel=el("div","","inside"),answer=el("p",a),note=el("div","","note");
 answer.dir="auto";
 note.append(el("strong",text("note")+" · pt-BR"));
 const body=el("p",r.parecer);body.lang="pt-BR";body.dir="ltr";note.append(body);
 const refs=el("div","","refs");
 for(const key of r.referencias){
  const [label,url]=catalog.fontes[key],a=link(label,url);
  a.lang="pt-BR";a.dir="ltr";refs.append(a);
 }
 const direct=link(text("link")+" · "+id,"#"+id);
 refs.append(direct);
 panel.append(answer,note,refs);box.append(panel);
 if(active)box.open=true;
 return box;
}
function search(active="",move=false){
 const terms=fold($("term").value.trim()).split(/\s+/);
 const rows=items.filter(r=>(!$("changed").checked||catalog.mudancas.includes(r.id))&&terms.every(w=>r.index.includes(w)));
 if(active)page=Math.floor(rows.findIndex(r=>r.id===active)/perPage);
 const n=Math.ceil(rows.length/perPage);
 page=Math.max(0,Math.min(n-1,page));
 const start=page*perPage;
 $("results").replaceChildren(...rows.slice(start,start+perPage).map(r=>card(r,r.id===active)));
 $("count").textContent=text("results")+" · "+rows.length+" / "+items.length;
 $("pages").textContent=(n?page+1:0)+" / "+n;
 $("prev").disabled=page===0;
 $("next").disabled=page>=n-1;
 if(move){
  const dest=active?$("entry-"+active):$("results").firstElementChild;
  if(dest){dest.firstElementChild.focus({preventScroll:true});dest.scrollIntoView({block:"start"});}
 }
}
const remote="https://raw.githubusercontent.com/LucasluftIVEEM/iveem-public/monitoramento/verificacao/fontes.json";
const names=["RAIS","FINBRA/Siconfi","Comex Stat","BCB","VAF"];
function valid(data){
 const now=data?.em_curso, years=data?.anos;
 if(!Array.isArray(years)||!years.length||years.length>100||data.ultimo_oficial!==2023)return false;
 if(now&&(now.ano!==years.at(-1).ano+1||now.situacao!=="em_curso"||now.entra_no_calculo!==false||
   now.primeira_tentativa!==String(now.ano+1)+"-01-05"||!now.BCB||!now["Comex Stat"]))return false;
 const count=n=>Number.isInteger(n)&&n>=0&&n<=399;
 for(const row of years){
  const t=row.teste_parcial,p=row.pit,s=row.fontes?.["FINBRA/Siconfi"];
  if(s?.conciliados!=null){
   const o=s.origens;
   if(s.conciliados!==399||s.estado!=="conferida"||!o||![o.dca,o.rreo,o.tce].every(count)||
     o.dca+o.rreo+o.tce!==399||!(/^[0-9a-f]{64}$/).test(s.sha256_decisoes))return false;
  }
  if(t&&(!count(t.municipios)||t.publicacao_autorizada!==false||!["incompleto","intervalo"].includes(row.situacao)||
   !["limites","ensaio_dca"].includes(t.estado)||(t.estado==="ensaio_dca"&&(!t.municipios||
   (t.municipios===399)!==(row.situacao==="intervalo")||!(/^[0-9a-f]{64}$/).test(t.sha256)))))return false;
  if(p&&(!count(p.solicitados)||!count(p.conferidos)||p.conferidos>p.solicitados||p.substituicao_automatica!==false))return false;
  if(!["revisao","incompleto","intervalo","limites"].includes(row.situacao))return false;
 }
 return data.referencia==="2026.12.22-r13-recup.1"&&data.serie_preservada===true&&
 data.publicacao_autorizada===false&&Number.isFinite(Date.parse(data.verificado_utc))&&data.anos.length>0&&
 data.anos.every((row,i)=>row.ano===2024+i&&names.every(n=>["conferida","pendente","preliminar"].includes(row.fontes[n]?.estado)));
}
function describe(name,s){
 if(name==="FINBRA/Siconfi"&&s.municipios!=null)return "DCA "+s.municipios+"/399 · RREO "+s.rreo+"/399";
 if(s.meses)return s.meses+" "+text("months")+" · "+s.municipios+"/399";
 if(s.cotacoes)return s.cotacoes+" "+text("rates");
 if(s.municipios===399)return "399/399";
 return text(["conexao","sem_arquivo","sem_definitivo"].includes(s.motivo)?s.motivo:"validacao");
}
function calendar(){
 const box=$("openYear"),current=report.em_curso;
 box.replaceChildren();box.hidden=!current;
 if(!current)return;
 const date=iso=>new Date(iso+"T12:00:00Z").toLocaleDateString(lang.locale,{dateStyle:"medium",timeZone:"UTC"});
 const head=el("div","","year");
 head.append(el("h3",current.ano),el("span",text("open"),"hold"));
 box.append(head,el("p",text("coverage")));
 for(const key of ["Comex Stat","BCB"]){
  const item=current[key],wire=el("div","","item");
  let title=text("validacao");
  if(key==="Comex Stat"&&item.meses>0&&item.meses<=12)title=item.meses+"/12 "+text("months");
  if(key==="BCB"&&item.cotacoes>0&&item.ultima_data)title=item.cotacoes+" "+text("rates")+" · "+date(item.ultima_data);
  wire.append(el("bdi",key),el("strong",text(item.estado==="parcial"?"partial":"pending"),"hold"),el("span",title));
  box.append(wire);
 }
 box.append(el("p",text("first")+" · "+date(current.primeira_tentativa),"note"));
}
// A consulta por município usa a edição datada, independente do monitor mensal.
const decisions=new Map();
function showCity(){
 const row=decisions.get($("place").value);
 if(!row)return;
 const labels={dca:"DCA",rreo:text("adjusted"),tce:"PIT/TCE-PR"};
 $("origins").replaceChildren(...[2024,2025].map(year=>{
  const line=el("div");line.append(el("bdi",year),el("strong",labels[row[year].src]));
  if(row[year].net)line.append(el("p",text("netWarning"),"hold"));
  return line;
 }));
}
async function loadCities(){
 try{
  const response=await fetch("conciliacao/decisoes.csv",{cache:"no-cache",credentials:"omit",signal:AbortSignal.timeout(20000)});
  if(!response.ok)throw new Error("csv");
  const bytes=await response.arrayBuffer();
  const hash=await crypto.subtle.digest("SHA-256",bytes);
  const hex=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,"0")).join("");
  if(hex!==snapshot.anos[0].fontes["FINBRA/Siconfi"].sha256_decisoes)throw new Error("version");
  const cities=new Map(window.IVEEM_CITIES);
  const lines=new TextDecoder().decode(bytes).trimEnd().split(/\r?\n/).slice(1);
  if(lines.length!==798||cities.size!==399)throw new Error("coverage");
  for(const line of lines){
   const cells=line.split(";"),[year,code]=cells,src=cells[7],pair=decisions.get(code)||{};
   if(cells.length!==12||!cities.has(code)||!["2024","2025"].includes(year)||pair[year]||
    !["dca","rreo","tce"].includes(src))throw new Error("decision");
   pair[year]={src,net:cells[9]==="1"};decisions.set(code,pair);
  }
  const place=$("place");
  for(const [code,name] of [...cities].sort((a,b)=>a[1].localeCompare(b[1],"pt-BR"))){
   place.add(new Option(name,code));
  }
  place.value="4108908";place.onchange=showCity;showCity();$("lookup").hidden=false;
 }catch{decisions.clear();$("choiceFailed").hidden=false;}
}
function updates(){
 showCity();
 calendar();
 $("latest").textContent=text(external?"snapshot":"latest");
 $("version").textContent=report.referencia;
 $("reports").replaceChildren();
 $("status").textContent=(external?"GitHub":"IVEEM")+" · "+text("update")+" · "+
  new Date(report.verificado_utc).toLocaleString(lang.locale,{dateStyle:"medium",timeStyle:"short"});
 if(notice)$("status").textContent+=" · "+text(notice);
 $("json").href=external?remote:"fontes.json";
 $("json").textContent=text("data")+" · JSON";
 for(const row of report.anos){
  const box=el("article","","panel"),head=el("div","","year");
  const heading=el("h3",String(row.ano));heading.dir="ltr";
  const reason={intervalo:"intervalo",limites:"limites",revisao:"review"}[row.situacao]||"hold";
  head.append(heading,el("span",text(reason),"hold"));box.append(head);
  for(const name of names){
   const s=row.fontes[name],wire=el("div","","item");
   // A primeira execução não incluía códigos. Só reutilizar a lista para a mesma conferência fiscal.
   const cached=snapshot.anos.find(item=>item.ano===row.ano)?.fontes[name];
   const fiscal=name==="FINBRA/Siconfi"&&!s.lacunas_dca&&s.sha256&&s.sha256===cached?.sha256?cached:s;
   const status={conferida:"checked",preliminar:"partial",pendente:"pending"}[s.estado];
   const label=el("bdi",name),value=el("span",describe(name,s));value.dir="auto";
   wire.append(label,el("strong",text(status),status==="checked"?"ok":"hold"),value);
   if(name==="RAIS"&&s.sha256_tabelas_mte){
    value.append(el("br"),link(text("release"),"https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-"+row.ano));
   }
   box.append(wire);
   if(name==="FINBRA/Siconfi"&&(fiscal.lacunas_dca?.length||fiscal.lacunas_rreo?.length)){
    const gaps=el("details"),inside=el("div","","inside"),cities=new Map(window.IVEEM_CITIES);
    const summary=el("summary");summary.append(el("span",text("missing")));gaps.append(summary);
    for(const [label,codes] of [["DCA",fiscal.lacunas_dca],["RREO",fiscal.lacunas_rreo]]){
     if(!codes?.length)continue;
     const line=el("p",label+" · "+codes.map(c=>cities.get(c)).join(", "));line.dir="ltr";line.lang="pt-BR";
     inside.append(line);
    }
    gaps.append(inside);box.append(gaps);
   }
  }
  const f=row.fontes["FINBRA/Siconfi"];
  if(f.conciliados===399){
   const o=f.origens,line=el("p","","note");
   line.append(el("strong",text("reconciled")+" · 399/399"),el("br"),el("bdi","DCA "+o.dca+" · RREO "+o.rreo+" · PIT/TCE-PR "+o.tce));
   box.append(line);
  }else if(row.pit){
   const p=row.pit;
   box.append(el("p","PIT · "+p.conferidos+"/"+p.solicitados+" · "+text("pit")));
  }
  if(row.teste_parcial){
   const trial=row.teste_parcial;
   box.append(el("p",trial.estado==="limites"?text("limites"):text("testDca")+" · "+trial.municipios+"/399","note"));
  }
  $("reports").append(box);
 }
}
function render(move=false){
 const hash=location.hash.slice(1),sources=hash==="fontes";
 $("review").hidden=sources||!catalog;$("updates").hidden=!sources||!report;
 for(const [id,current] of [["tabMarie",!sources],["tabData",sources]]){
  if(current)$(id).setAttribute("aria-current","page");else $(id).removeAttribute("aria-current");
 }
 $("problem").hidden=!!(sources?report:catalog);
 $("latest").disabled=!report||busy;
 if(sources&&report&&!consulted){consulted=true;loadCities();refresh();}
 if(sources||!catalog)return;
 const active=Object.hasOwn(catalog.itens,hash)?hash:"";
 if(active){$("term").value="";$("changed").checked=false;}
 search(active,move&&!!active);
}
function filter(){
 if(location.hash!=="#marie")history.replaceState(null,"","#marie");
 page=0;search();
}
async function load(url){
 const r=await fetch(url,{cache:"no-cache",credentials:"omit",referrerPolicy:"no-referrer",signal:AbortSignal.timeout(20000)});
 if(!r.ok)throw new Error("HTTP "+r.status);
 return r.json();
}
async function refresh(){
 if(busy||!report)return;
 notice="";
 if(external){report=snapshot;external=false;updates();return;}
 busy=true;$("latest").disabled=true;
 try{
  const data=await load(remote);
  if(!valid(data))throw new Error("report");
  if(Date.parse(data.verificado_utc)>=Date.parse(snapshot.verificado_utc)){
   report=data;external=true;updates();
  }else{notice="prior";updates();}
 }catch{report=snapshot;external=false;notice="offline";updates();}
 finally{busy=false;$("latest").disabled=false;}
}
async function start(){
 renderText();
 // Um arquivo fora do ar não deve desativar as duas consultas.
 const results=await Promise.allSettled([load("marie.json"),load("fontes.json")]);
 try{
  catalog=results[0].value;
  localize();
 }catch{catalog=null;$("find").hidden=true;}
 try{
  if(!valid(results[1].value))throw new Error("version");
  snapshot=report=results[1].value;updates();
 }catch{snapshot=report=null;}
 render(true);
 $("term").addEventListener("input",filter);
 $("changed").addEventListener("change",filter);
 $("find").addEventListener("reset",e=>{e.preventDefault();$("term").value="";$("changed").checked=false;filter();$("term").focus();});
 $("find").addEventListener("submit",e=>{e.preventDefault();filter();search("",true);});
 for(const [id,step] of [["prev",-1],["next",1]]){
  $(id).onclick=()=>{history.replaceState(null,"","#marie");page+=step;search("",true);};
 }
 $("latest").onclick=refresh;
 window.addEventListener("hashchange",()=>render(true));
 document.addEventListener("iveem:languagechange",()=>{renderText();if(catalog)localize();if(report)updates();render();});
}
start().catch(()=>{$("problem").hidden=false;});
})();
