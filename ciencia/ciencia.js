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
 let flows,active=false,rates=[],last,fields=[];
 const fiscal=()=>$("model").value==="fiscal";
 const money=v=>new Intl.NumberFormat(loc(),{style:"currency",currency:"BRL"}).format(v/100);
 function lab(reset=true){
  if(!active)return;
  const code=$("place").value,year=+$("date").value,fin=fiscal();
  const base=fin?flows[code][year-2006]:data[code].vab2021;
  const inputs=fin?["tax","transfers","other"]:["farm","ind","services","public"];
  fields=fin?[...inputs,"revenue","FF","IVEEM"]:[...inputs,"value"];
  $("period").hidden=!fin;
  $("source").href=fin?"/analises/?municipio="+code+"&ano="+year+"#fiscal":"02-fontes.json";
  $("source").textContent=fin?t("finance")+" ↗":"IBGE · 2021 ↗";
  $("context").textContent=t(fin?"taxNote":"sectorNote");
  $("save").hidden=$("clear").hidden=!base;
  $("sliders").replaceChildren();
  if(!base){
   last=null;
   $("outcome").textContent=t("adjusted");
   return;
  }
  if(reset)rates=inputs.map(()=>0);
  function update(){
   last=fin?models.finance(base,rates):models.sectors(base,rates);
   const list=node("div");
   list.className="metrics";
   const order=fin?[3,4,5,0,1,2]:[4,0,1,2,3];
   for(const j of order){
    const x=last.base[j],y=last.sim[j],key=fields[j];
    if(x===null){list.append(node("p",t("missing")));continue;}
    const format=fin&&j>3?v=>num(v,6):money;
    const el=node("div"),items=node("dl");
    el.className="metric";
    el.append(node("h3",["FF","IVEEM"].includes(key)?key:t(key)));
    for(const [name,val] of [["baseline",x],["simulation",y],["change",y-x]]){
     const pair=node("div"),amount=node("dd",format(val));
     amount.dir="auto";
     pair.append(node("dt",t(name)),amount);
     items.append(pair);
    }
    el.append(items);list.append(el);
   }
   $("outcome").replaceChildren(list);
  }
  inputs.forEach((field,i)=>{
   const label=node("label"),input=node("input"),value=node("strong");
   input.type="range";input.min=-50;input.max=50;input.step=1;input.value=rates[i];
   input.id="change-"+field;
   const set=()=>{rates[i]=Number(input.value);value.textContent=(rates[i]>0?"+":"")+num(rates[i],0)+" %";input.setAttribute("aria-valuetext",value.textContent)};
   set();
   value.setAttribute("aria-hidden","true");
   input.oninput=()=>{set();update()};
   label.append(node("span",t(field)),value,input);$("sliders").append(label);
  });
  update();
 }
 $("open-lab").onclick=async()=>{
  const button=$("open-lab");
  button.disabled=true;button.textContent=t("loading");
  try{
   flows=await load("08-fluxos.json","0998efdbc1b5095efd84ccebf3d9cb2dd4476a0bde14fb9dcc8b797a7164940c");
   if(!near||!data)throw Error("IBGE");
   $("place").replaceChildren();$("date").replaceChildren();
   for(const [code,name] of cities)$("place").add(new Option(name,code));
   $("place").value=$("city").value;
   for(let y=2023;y>=2006;y--)$("date").add(new Option(y,y));
   active=true;lab();
   $("lab-body").hidden=false;button.hidden=true;
   $("model").focus({preventScroll:true});
  }catch{
   active=false;button.disabled=false;button.textContent=t("error");
  }
 };
 for(const k of ["model","place","date"])$(k).onchange=()=>lab();
 $("clear").onclick=()=>{rates.fill(0);$("sliders").querySelectorAll("input").forEach(el=>el.value=0);lab()};
 $("save").onclick=()=>{
  if(!last)return;
  const code=$("place").value,year=fiscal()?$("date").value:"2021";
  const rows=["ibge;ano;modelo;variavel;unidade;variacao_pct_aplicada;referencia;simulacao;diferenca;versao"];
  fields.forEach((k,i)=>{
   const x=last.base[i],y=last.sim[i],scalar=["FF","IVEEM"].includes(k);
   const fmt=v=>scalar?v.toFixed(12):(v/100).toFixed(2);
   rows.push([code,year,$("model").value,k,scalar?"ponto":"BRL",rates[i]??"",...(x===null?["NA","NA","NA"]:[fmt(x),fmt(y),fmt(y-x)]),"0.4.0"].join(";"));
  });
  download("IVEEM-"+$("model").value+"-"+code+"-"+year+".csv",rows.join("\r\n")+"\r\n","text/csv");
 };
 function language(){
  document.querySelectorAll("[data-key]").forEach(n=>n.textContent=t(n.dataset.key));
  document.title=t("title")+" · IVEEM Paraná";
  if(near)render();
  if(active)lab(false);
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
  $("open-lab").disabled=false;
 }
 start().catch(()=>{near=null;$("state").dataset.key="error";language()});
})();
