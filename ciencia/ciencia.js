"use strict";
(()=>{
 const $=id=>document.getElementById(id);
 const loc=()=>window.IVEEM_LANGUAGE.locale;
 const langs="pt-BR pt-PT en-US es fr zh id ar hi bn ur".split(" ");
 const t=key=>IVEEM_CIENCIA_I18N[key][langs.indexOf(loc()==="en-GB"?"en-US":loc())];
 const num=(n,k=2)=>n.toLocaleString(loc(),{maximumFractionDigits:k,minimumFractionDigits:k});
 const node=(tag,s)=>{const el=document.createElement(tag);if(s!==undefined)el.textContent=s;return el};
 const cities=new Map(window.IVEEM_CITIES);
 const models=window.IVEEM_SCIENCE;
 let near,data;
 function download(name,data,type){
  const a=node("a"),href=URL.createObjectURL(new Blob([data],{type}));
  a.download=name;
  a.href=href;
  document.body.append(a);
  a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(href),30000);
 }
 let lcp=null;
 if(window.PerformanceObserver?.supportedEntryTypes?.includes("largest-contentful-paint")){
  new PerformanceObserver(list=>{lcp=list.getEntries().at(-1)?.startTime??lcp}).observe({type:"largest-contentful-paint",buffered:true});
 }
 $("measure").onclick=()=>{
  const nav=performance.getEntriesByType("navigation")[0];
  const fcp=performance.getEntriesByName("first-contentful-paint")[0]?.startTime??null;
  const snapshot={versao:"0.4.0",pagina:"/ciencia/",largura:innerWidth,altura:innerHeight,
   excesso_horizontal_px:Math.max(0,document.documentElement.scrollWidth-document.documentElement.clientWidth),
   fcp_ms:fcp,lcp_ate_clique_ms:lcp,dom_ms:nav?.domContentLoadedEventEnd||null,carga_ms:nav?.loadEventEnd||null,
   movimento_reduzido:matchMedia("(prefers-reduced-motion: reduce)").matches};
  $("measurement").textContent=" · "+innerWidth+" × "+innerHeight+" px · FCP "+(fcp==null?"—":num(fcp,0)+" ms");
  download("IVEEM-dispositivo.json",JSON.stringify(snapshot,null,2),"application/json");
 };
 async function load(url,hash){
  const response=await fetch(url);
  if(!response.ok)throw Error("HTTP "+response.status);
  const buf=await response.arrayBuffer();
  const sig=new Uint8Array(await crypto.subtle.digest("SHA-256",buf));
  if(Array.from(sig,v=>v.toString(16).padStart(2,"0")).join("")!==hash)throw Error("SHA-256");
  return JSON.parse(new TextDecoder().decode(buf));
 }
 function render(){
  const key=$("city").value,mode=$("mode").value;
  const peers=[{code:key,distance:0},...near(key,mode).slice(0,5)];
  const cards=peers.map(({code,distance},i)=>{
   const card=node("article"),name=node("h3",cities.get(code)),list=node("dl");
   card.className="peer";
   const values=models.profile(data[code]);
   const labels=[t("pop")+" · 2022","/ km² · 2022",...["farm","ind","services","public"].map(k=>t(k)+" · 2021")];
   labels.forEach((key,j)=>{
    const line=node("div");
    const dd=node("dd",num(values[j],j===0?0:2)+(j>1?" %":""));
    dd.dir="ltr";
    line.append(node("dt",key),dd);
    list.append(line);
   });
   card.append(name,node("p",i?t("distance")+" · "+num(distance,4):"IBGE · "+code),list);
   return card;
  });
  $("near").replaceChildren(...cards);
 }
 function language(){
  document.querySelectorAll("[data-key]").forEach(n=>n.textContent=t(n.dataset.key));
  document.title=t("title")+" · IVEEM Paraná";
  if(near)render();
 }
 document.addEventListener("iveem:languagechange",language);
 document.addEventListener("DOMContentLoaded",language);
 language();
 async function start(){
  data=await load("ibge.json","e5ce7e0b6998abad352bf53c4efdbbe8bdbcf20cabf2e496288b8781b82ddf5c");
  if(cities.size!==399||![...cities.keys()].every(c=>data[c]))throw Error("IBGE");
  near=models.study(data);
  for(const [code,name] of cities)$("city").add(new Option(name,code));
  const query=new URLSearchParams(location.search).get("ibge");
  $("city").value=cities.has(query)?query:"4119905";
  $("city").onchange=()=>{render();history.replaceState(null,"","?ibge="+$("city").value+location.hash)};
  $("mode").onchange=render;
  render();
  $("state").hidden=true;
  $("tools").hidden=false;
 }
 start().catch(()=>{near=null;$("state").dataset.key="error";language()});
})();
