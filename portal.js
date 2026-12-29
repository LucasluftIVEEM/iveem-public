"use strict";
(() => {
const $=id=>document.getElementById(id), NS="http://www.w3.org/2000/svg", dims=[["cp","CP","#0057b8",""],["ff","FF","#c52232","12 6"],["bsof","BSOF","#08783e","2 8"],["dext","DEXT","#986600","14 5 3 5"]];
const hasConsulta=Boolean($("municipio"));const city=$("municipio")||document.createElement("select"), first=$("ano-inicial")||document.createElement("input"), last=$("ano-final")||document.createElement("input"), search=$("municipio-busca")||document.createElement("input");if(!hasConsulta){city.append(new Option("Selecione",""));for(const [code,name] of window.IVEEM_CITIES||[])city.append(new Option(name+" · "+code,code));city.value="";}
function linkAnalyses(){
 for(const a of document.querySelectorAll("a[data-analise]")){
   const url=new URL("/analises/",location.origin);
   if(catalog.has(city.value)&&!isPR())url.searchParams.set("municipio",city.value);
   if(+last.value>=2006&&+last.value<=2023)url.searchParams.set("ano",last.value);
   url.hash=a.dataset.analise;
   a.href=url.href;
 }
}
const selectedPeriod=()=>Boolean(first.value&&last.value)&&Number(first.value)>=2006&&Number(last.value)<=2023&&Number(first.value)<=Number(last.value);
const catalog=new Map(Array.from(city.options).filter(o=>o.value).map(o=>[o.value,o.textContent.split(" · ")[0]]));
if(catalog.size!==399){if($("map-status"))$("map-status").textContent="Catálogo territorial indisponível.";if($("data-load-status"))$("data-load-status").textContent="Falha no catálogo territorial. Recarregue a página.";return;}
const state={rows:new Map(),released:false,version:null,map:null,mode:"public",loading:false,error:false};
const MUNICIPAL_SOURCE="https://www.administracao.pr.gov.br/Pagina/Integra_Parana";
let municipalLinks=new Map();
let municipalCatalogLoaded=false;
function profileUrl(name){const slug=name.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/['’]/g,"").replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"");return "https://www.ibge.gov.br/cidades-e-estados/pr/"+slug+".html";}
function validMunicipalUrl(url){try{const u=new URL(url);return u.protocol==="https:"&&!u.username&&!u.password&&!u.port&&!u.search&&!u.hash&&(/^[a-z0-9.-]+\.(pr\.gov\.br|atende\.net)$/.test(u.hostname))&&!u.hostname.includes("camara")&&/^\/(?:cidadao\/?)?$/.test(u.pathname);}catch(e){return false;}}
function renderMunicipalLinks(){const root=$("municipality-links");if(!root)return;const code=city.value,name=catalog.get(code);const site=$("municipal-website"),ibge=$("municipal-ibge"),note=$("municipal-links-note");root.hidden=!name;if(!name){site.removeAttribute("href");ibge.removeAttribute("href");return;}const link=municipalLinks.get(code);site.href=link||MUNICIPAL_SOURCE;site.textContent=link?"Site da Prefeitura de "+name+" (nova aba)":"Localizar prefeitura no catálogo estadual (nova aba)";ibge.href=profileUrl(name);ibge.textContent="Perfil de "+name+" no IBGE (nova aba)";note.textContent=link?"Endereço informado em fonte institucional (catálogo de 22/12/2026); o destino pode mudar. Links externos não integram o cálculo do IVEEM.":municipalCatalogLoaded?"Endereço direto indisponível. Consulte a lista oficial do Estado.":"Catálogo direto não carregado. Consulte a lista oficial do Estado.";}
async function loadMunicipalLinks(){if(!$("municipality-links"))return;try{const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),10000);let doc;try{const r=await fetch("/assets/municipal-links.json",{signal:controller.signal,cache:"no-cache"});if(!r.ok)throw Error("HTTP");doc=await r.json();}finally{clearTimeout(timer);}const entries=Object.entries(doc.urls||{});if(doc.source!==MUNICIPAL_SOURCE||entries.length!==399||new Set(entries.map(x=>x[1])).size!==399||entries.some(([c,u])=>!catalog.has(c)||!validMunicipalUrl(u)))throw Error("catalog");municipalLinks=new Map(entries);municipalCatalogLoaded=true;}catch(e){municipalLinks=new Map();municipalCatalogLoaded=false;}renderMunicipalLinks();}

const flagLabels={"FF_INTERPOLADA":"FF interpolada","FF_RECUPERADA":"FF recuperada documentalmente","FF_AJUSTADA":"FF ajustada na série de referência","A03_DOCUMENTACAO_INCOMPLETA":"Confronto fiscal documental pendente","A06_CENARIO_NAO_INCORPORADO":"Bela Vista/2014: cenário de correção não incorporado","CNAE_INCOMPLETA":"CNAE incompleta","DEXT_AUSENTE":"DEXT ausente","RAIS_ESOCIAL":"Atenção à RAIS/eSocial","CLASSIFICACAO_FISCAL_2018":"Mudança de classificação fiscal de 2018"};
const expectedMissing=new Set(["4107553/2008","4117255/2008","4118501/2008"]);
const opt=(v,t)=>{const e=document.createElement("option");e.value=v;e.textContent=t;return e;};
const svg=(tag,attrs={},text)=>{const e=document.createElementNS(NS,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,String(v)));if(text!==undefined)e.textContent=text;return e;};
const years=Array.from({length:18},(_,i)=>2006+i), fmt=n=>Number.isFinite(n)?new Intl.NumberFormat("pt-BR",{minimumFractionDigits:4,maximumFractionDigits:4}).format(Math.trunc(n*10000)/10000):"—";
for(const id of ["focal-year","sector-a","sector-b","compare-year"]){if(!$(id))continue;for(const y of years)$(id).append(opt(String(y),String(y)));$(id).value=$("temporal-comparison")&&["sector-a","sector-b"].includes(id)?"":id==="sector-a"?"2006":"2023";}
for(const id of ["compare-a","compare-b"]){if(!$(id))continue;$(id).append(opt("","Selecione"));for(const [code,name] of catalog)$(id).append(opt(code,name));}
function table(id,rows,flagged=new Set()){const b=$(id);b.replaceChildren();for(const [rowIndex,values] of rows.entries()){const tr=document.createElement("tr");if(flagged.has(rowIndex))tr.className="scientific-flag";for(const [i,v] of values.entries()){const cell=document.createElement(i===0?"th":"td");if(i===0)cell.scope="row";cell.textContent=v;tr.append(cell);}b.append(tr);}}
function empty(id,message){$(id).chartCursorHide=null;const node=document.createElement("p");node.className="empty-state";node.textContent=message;$(id).replaceChildren(node);}
function get(code,y){return state.rows.get(code+"/"+y);}
const reason=()=>state.released?"Selecione um município e um intervalo válido.":state.error?"Não foi possível carregar os dados. Use o botão de nova tentativa.":state.loading?"Carregando e verificando os resultados científicos…":"Resultados científicos indisponíveis neste ambiente.";
const chosenDims=()=>dims.filter(([k])=>document.querySelector('input[data-dim="'+k+'"]').checked);
const includeAggregateInChart=()=>Boolean($("include-aggregate")?.checked);
const completeScale=(selected,control)=>dims.every(([k])=>selected.some(d=>d[0]===k))||Boolean($(control)?.checked);
const aggregateSeries=["iveem","IVEEM","#374151","20 6 3 6 3 6"];
const chartSeries=()=>[...chosenDims(),...(includeAggregateInChart()?[aggregateSeries]:[])];
const showAggregate=()=>chosenDims().length===dims.length||includeAggregateInChart();
const readingKeys=()=>[...(showAggregate()?["iveem"]:[]),...chosenDims().map(d=>d[0])];
function axisBounds(values,full,single){
 if(full||!values.length)return {lo:0,hi:1,step:.25};
 const min=Math.min(...values),max=Math.max(...values),pad=Math.max(.05,max-min)*.1;
 const low=single?0:Math.max(0,min-pad),high=Math.min(1,max+pad);
 const target=Math.max(.01,(high-low)/4),power=10**Math.floor(Math.log10(target));
 const step=([1,2,2.5,5,10].find(v=>v*power>=target-1e-12)||10)*power;
 let lo=single?0:Math.max(0,Math.floor((low+1e-12)/step)*step),hi=Math.min(1,Math.ceil((high-1e-12)/step)*step);
 if(hi<=lo){lo=Math.max(0,lo-step);hi=Math.min(1,hi+step);}
 return {lo,hi,step};
}
const axisText=n=>new Intl.NumberFormat("pt-BR",{maximumFractionDigits:4}).format(n);
const chartTermNames={"iveem":"Índice de Vulnerabilidade Econômica Estrutural Municipal","cp":"Concentração produtiva","ff":"Fragilidade fiscal","bsof":"Baixa sofisticação setorial","dext":"Exposição externa"};
// A posição horizontal identifica o ano mais próximo, inclusive quando faltam escores.
function attachChartCursor(root,g,rows,series,X,Y,left,top,w,h){
 const guide=svg("line",{class:"chart-year-guide",x1:left,x2:left,y1:top,y2:top+h,"aria-hidden":"true","pointer-events":"none"});
 const markers=svg("g",{class:"chart-year-markers","aria-hidden":"true","pointer-events":"none"});
 const hit=svg("rect",{class:"chart-year-hit",x:left-4,y:top,width:w+8,height:h,fill:"transparent","pointer-events":"all","aria-hidden":"true"});
 guide.style.display="none";markers.style.display="none";g.append(guide,markers,hit);
 const tip=document.createElement("div");tip.className="chart-year-tooltip";tip.hidden=true;tip.setAttribute("aria-hidden","true");
 const live=document.createElement("span");live.className="chart-year-live";live.setAttribute("role","status");live.setAttribute("aria-live","polite");live.setAttribute("aria-atomic","true");
 root.append(tip,live);
 g.setAttribute("tabindex","0");g.setAttribute("aria-label",g.getAttribute("aria-label")+". Use as setas esquerda e direita para consultar os valores de cada ano; Home e End para os extremos; Escape para fechar.");
 let current=-1,keyboard=false;
 function hide(){current=-1;guide.style.display="none";markers.style.display="none";tip.hidden=true;tip.removeAttribute("data-year");live.textContent="";for(const el of g.querySelectorAll(".chart-year-label.active"))el.classList.remove("active");}
 function place(x){
  const matrix=g.getScreenCTM();if(!matrix)return;
  const p=new DOMPoint(x,top).matrixTransform(matrix),r=root.getBoundingClientRect();
  const width=tip.offsetWidth,max=Math.max(8,root.clientWidth-width-8);
  const right=p.x-r.left+12,leftSide=p.x-r.left-width-12;
  tip.style.left=Math.max(8,Math.min(max,right<=max?right:leftSide))+"px";
  tip.style.top=Math.max(8,p.y-r.top+8)+"px";
 }
 function select(i,announce=false){
  if(i<0||i>=rows.length)return;
  const row=rows[i],x=X(row.ano);
  if(current!==i||tip.hidden){
   current=i;guide.setAttribute("x1",x);guide.setAttribute("x2",x);guide.style.display="";
   for(const el of g.querySelectorAll(".chart-year-label"))el.classList.toggle("active",el.dataset.year===String(row.ano));
   markers.replaceChildren();markers.style.display="";
   const heading=document.createElement("strong");heading.className="chart-year-title";heading.textContent=String(row.ano);tip.replaceChildren(heading);
   for(const [key,name] of series){
    const v=row[key],line=document.createElement("div");line.className="chart-year-value";line.dataset.indicator=key;
    const dot=document.createElement("span");dot.className="chart-year-dot";dot.dataset.series=key;
    const term=document.createElement("span");term.className="chart-year-name";term.textContent=name;
    const number=document.createElement("b");number.textContent=Number.isFinite(v)?fmt(v):"Indisponível";
    line.append(dot,term,number);tip.append(line);
    if(Number.isFinite(v))markers.append(svg("circle",{cx:x,cy:Y(v),r:7,class:"chart-year-marker","data-cursor-series":key,"data-series":key}));
   }
   tip.dataset.year=String(row.ano);tip.hidden=false;
  }
  place(x);
  if(announce)live.textContent=row.ano+". "+series.map(([k,n])=>localize(n)+": "+(Number.isFinite(row[k])?fmt(row[k]):localize("indisponível"))).join("; ");
 }
 function fromPointer(e){
  const matrix=g.getScreenCTM();if(!matrix)return;
  const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(matrix.inverse());
  if(p.x<left-4||p.x>left+w+4||p.y<top-1||p.y>top+h+1)return;
  let best=0;for(let i=1;i<rows.length;i++)if(Math.abs(X(rows[i].ano)-p.x)<Math.abs(X(rows[best].ano)-p.x))best=i;
  keyboard=false;select(best,e.pointerType==="touch"&&e.type==="pointerdown");
 }
 hit.addEventListener("pointermove",fromPointer);
 hit.addEventListener("pointerdown",fromPointer);
 hit.addEventListener("pointerleave",e=>{if(e.pointerType!=="touch"&&!keyboard)hide();});
 hit.addEventListener("pointercancel",()=>{if(!keyboard)hide();});
 g.addEventListener("keydown",e=>{
  let next=current;
  if(e.key==="Escape"){if(current>=0){e.preventDefault();e.stopPropagation();hide();}return;}
  if(e.key==="ArrowRight")next=current<0?0:Math.min(rows.length-1,current+1);
  else if(e.key==="ArrowLeft")next=current<0?rows.length-1:Math.max(0,current-1);
  else if(e.key==="Home")next=0;else if(e.key==="End")next=rows.length-1;else if(e.key==="Enter"||e.key===" ")next=current<0?0:current;else return;
  e.preventDefault();keyboard=true;select(next,true);
 });
 g.addEventListener("blur",()=>{if(keyboard){keyboard=false;hide();}});
 root.chartCursorHide=hide;
}
document.addEventListener("pointerdown",e=>{
 for(const root of document.querySelectorAll(".chart-area"))if(!root.contains(e.target)&&typeof root.chartCursorHide==="function")root.chartCursorHide();
});

// Exportações locais: não enviam a consulta, imagens ou relatórios a servidores.
// Exported documents are outside the page translation observer.
const localize=value=>window.IVEEM_LANGUAGE?.translateText(value)??value;
function downloadBlob(blob,name){const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);}
function citation(includeVersion=false){
 return "LUFT, Lucas. IVEEM Paraná: Índice de Vulnerabilidade Econômica Estrutural Municipal (2006–2023). "+(includeVersion&&state.version?"Versão "+state.version+". ":"")+"2026. Disponível em: https://iveem.com.br/. Acesso em: "+new Intl.DateTimeFormat("pt-BR",{day:"numeric",month:"short",year:"numeric"}).format(new Date())+".";
}
function exportContext(){const pr=isPR(),a=Number(first.value),b=Number(last.value),code=city.value;return {pr,a,b,code,name:pr?localize("Paraná — médias municipais"):catalog.get(code),period:a===b?String(a):a+"–"+b};}
function scientificSvg(original,title,ctx,series){
 title=localize(title);
 const clone=original.cloneNode(true);clone.querySelectorAll(".chart-year-guide,.chart-year-markers,.chart-year-hit").forEach(e=>e.remove());clone.removeAttribute("tabindex");
 clone.setAttribute("aria-hidden","true");
 clone.removeAttribute("aria-label");
 for(const t of clone.querySelectorAll("title"))t.textContent=localize(t.textContent);
 const colors=Object.fromEntries([...dims,aggregateSeries].map(([k,n,c])=>[k,c]));
 for(const e of clone.querySelectorAll("text")){e.setAttribute("fill","#374151");e.setAttribute("font-size",e.classList.contains("chart-year-label")?"10.5":"12");e.setAttribute("font-family","Arial, sans-serif");e.removeAttribute("class");}
 for(const e of clone.querySelectorAll(".gridline,.axis,.chart-year-tick")){e.setAttribute("stroke","#d1d5db");e.setAttribute("stroke-width","1");}
 for(const e of clone.querySelectorAll("[data-series]")){const c=colors[e.getAttribute("data-series")];if(!c)continue;if(e.tagName==="path"){e.setAttribute("stroke",c);e.setAttribute("stroke-linecap","round");e.setAttribute("stroke-linejoin","round");e.removeAttribute("vector-effect");}else{e.setAttribute("fill",c);if(e.tagName==="circle"){e.setAttribute("stroke","#fff");e.setAttribute("stroke-width","1");}}}
 const box=original.getAttribute("viewBox").split(/\s+/).map(Number),w=1000,plotW=940,plotH=plotW*box[3]/box[2],legendRows=Math.ceil(series.length/2),top=108+legendRows*26,H=Math.ceil(top+plotH+78);
 const out=svg("svg",{xmlns:NS,direction:"ltr",viewBox:"0 0 "+w+" "+H,width:w,height:H,role:"img","aria-label":title+" — "+ctx.name+" — "+ctx.period});
 out.append(svg("rect",{width:w,height:H,fill:"#fff"}),svg("text",{x:30,y:35,fill:"#0b2340","font-size":24,"font-weight":700,"font-family":"Arial, sans-serif"},"IVEEM Paraná · "+title),svg("text",{x:30,y:63,fill:"#374151","font-size":17,"font-family":"Arial, sans-serif"},ctx.name+" | "+ctx.period),svg("text",{x:30,y:88,fill:"#374151","font-size":14,"font-family":"Arial, sans-serif"},localize("Escala: "+axisText(Number(original.dataset.scaleMin))+"–"+axisText(Number(original.dataset.scaleMax))+" · Valores maiores = maior vulnerabilidade medida")));
 series.forEach(([k,n,c,dash],i)=>{const x=30+(i%2)*470,y=112+Math.floor(i/2)*26;out.append(svg("line",{x1:x,x2:x+42,y1:y-4,y2:y-4,stroke:c,"stroke-width":4,"stroke-dasharray":dash||"none","stroke-linecap":"round"}),svg("text",{x:x+52,y,fill:"#0b2340","font-size":15,"font-family":"Arial, sans-serif"},n+" — "+localize(k==="iveem"?"Índice agregado":chartTermNames[k])));});
 clone.setAttribute("x",30);clone.setAttribute("y",top);clone.setAttribute("width",plotW);clone.setAttribute("height",plotH);out.append(clone);
 out.append(svg("text",{x:30,y:H-45,fill:"#374151","font-size":14,"font-family":"Arial, sans-serif"},localize("Fonte: LUFT, Lucas (2026), IVEEM Paraná · "+state.version)),svg("text",{x:30,y:H-23,fill:"#374151","font-size":13,"font-family":"Arial, sans-serif"},"https://iveem.com.br/ · "+localize("Resultados descritivos; ausência não é zero; não representa probabilidade de crise.")));
 return out;
}
async function downloadChart(id,format){
 const status=$("download-chart-status-"+id),original=$(id)?.querySelector("svg[data-chart-type]");if(!original||!state.released||state.mode!=="public")return;
 const ctx=exportContext(),series=id==="pr-plot"?prSeries():id==="aggregate-plot"?[aggregateSeries]:chartSeries(),title=id==="aggregate-plot"?"Índice agregado":id==="pr-plot"?"Panorama estadual":"Indicadores selecionados";
 try{const out=scientificSvg(original,title,ctx,series),serialized=new XMLSerializer().serializeToString(out),blob=new Blob([serialized],{type:"image/svg+xml;charset=utf-8"}),name="IVEEM_"+(ctx.pr?"PR":ctx.code)+"_"+ctx.a+"-"+ctx.b+"_"+id+"_"+state.version;
 if(format==="svg")downloadBlob(blob,name+".svg");else{const url=URL.createObjectURL(blob);try{const img=new Image();img.src=url;await img.decode();const canvas=document.createElement("canvas");canvas.width=Number(out.getAttribute("width"))*2;canvas.height=Number(out.getAttribute("height"))*2;const c=canvas.getContext("2d");c.fillStyle="#fff";c.fillRect(0,0,canvas.width,canvas.height);c.drawImage(img,0,0,canvas.width,canvas.height);const png=await new Promise(resolve=>canvas.toBlob(resolve,"image/png"));if(!png)throw Error("PNG");downloadBlob(png,name+".png");}finally{URL.revokeObjectURL(url);}}
 status.textContent="Arquivo preparado para download.";}catch(e){status.textContent="Não foi possível exportar. Tente novamente ou utilize SVG.";}
}
function updateExportControls(){
 for(const id of ["dim-plot","aggregate-plot","pr-plot"]){const group=$("download-chart-"+id);if(group){group.hidden=!state.released||state.mode!=="public"||!$(id).querySelector("svg[data-chart-type]");for(const b of group.querySelectorAll("button"))b.disabled=group.hidden;}}
 const report=$("export-report");if(report)report.disabled=!state.released||state.mode!=="public"||!selectedPeriod()||isPR()||!catalog.has(city.value);
 const ref=$("citation-text");if(ref)ref.textContent=citation();
}
function showReport(){
 if(!state.released||state.mode!=="public"||isPR()||!selectedPeriod()||!catalog.has(city.value))return;
 const ctx=exportContext(),rows=years.filter(y=>y>=ctx.a&&y<=ctx.b).map(y=>get(ctx.code,y)||{ano:y}),series=[...dims,aggregateSeries];
 const win=window.open("","_blank");if(!win){$("report-status").textContent="Permita a abertura de uma nova aba para visualizar e salvar o relatório.";return;}
 win.opener=null;const d=win.document;d.documentElement.lang=window.IVEEM_LANGUAGE?.locale||"pt-BR";d.documentElement.dir=["ar","ur"].includes(d.documentElement.lang)?"rtl":"ltr";d.title="IVEEM — "+ctx.name+" — "+ctx.period;
 const style=d.createElement("style");style.textContent="@page{size:A4;margin:16mm}*{box-sizing:border-box}body{margin:0;background:#fff;color:#17283d;font:11pt/1.5 Arial,sans-serif}main{max-width:850px;margin:24px auto;padding:0 24px}h1{font-size:23pt;line-height:1.2}h2{font-size:15pt;margin-top:24px;break-after:avoid}p{margin:8px 0}table{width:100%;border-collapse:collapse;font-size:9pt}thead{display:table-header-group}th,td{border:1px solid #aeb9c5;padding:5px;text-align:right}th:first-child,td:first-child{text-align:left}th{background:#eef2f6}tr{break-inside:avoid}figure{margin:12px 0;break-inside:avoid}figure svg{display:block;width:100%;height:auto}figcaption{font-size:9pt}a{color:#155d97;overflow-wrap:anywhere}.note{padding:10px;border:1px solid #aeb9c5}button{padding:10px 14px;font:inherit;cursor:pointer}.tools{background:#edf4fa;padding:12px;position:sticky;top:0}li{margin:5px 0}@media print{main{max-width:none;margin:0;padding:0}.tools{display:none}body{print-color-adjust:exact;-webkit-print-color-adjust:exact}}";d.head.append(style);
 const add=(parent,tag,t)=>{const e=d.createElement(tag);if(t!==undefined)e.textContent=localize(t);parent.append(e);return e;};
 const tools=add(d.body,"div");tools.className="tools";const print=add(tools,"button","Imprimir / Salvar como PDF");print.addEventListener("click",()=>win.print());add(tools,"p","Na janela de impressão, selecione Salvar como PDF. O relatório é produzido apenas no seu navegador.");
 const main=add(d.body,"main");main.id="iveem-report";add(main,"p","IVEEM Paraná | Relatório municipal descritivo");add(main,"h1",ctx.name+" · "+ctx.period);add(main,"p","Código IBGE: "+ctx.code+" · Base: "+state.version+" · Emissão: "+new Date().toLocaleDateString(d.documentElement.lang));
 add(main,"p","Pesquisa de Lucas Luft, desenvolvida na monografia de Ciências Econômicas da UEPG, sob orientação de Augusta Pelinski Raiher. Não é documento oficial da prefeitura ou da UEPG. Inclui as quatro dimensões e o IVEEM oficial, independentemente dos filtros visuais.");
 add(main,"h2","1. Metodologia e escopo");add(main,"p","IVEEM = (CP + FF + BSOF + DEXT) / 4. Cada dimensão tem peso de 25%. Escala de 0 a 1; valores maiores indicam maior vulnerabilidade medida. CP: concentração produtiva; FF: fragilidade fiscal; BSOF: baixa sofisticação setorial; DEXT: exposição externa. Não é probabilidade de crise.");
 add(main,"h2","2. Resultados: gráficos e tabela");
 for(const [label,list] of [["Quatro dimensões",dims],["Índice agregado",[aggregateSeries]]]){const temp=document.createElement("div");chart("report-plot",rows,list,label,true,temp);const original=temp.querySelector("svg");if(original){const fig=add(main,"figure");fig.append(d.importNode(scientificSvg(original,label,ctx,list),true));add(fig,"figcaption",label+" — escala completa (0–1).");}else add(main,"p",label+": sem valores disponíveis.");}
 const table=add(main,"table"),head=add(table,"thead"),hr=add(head,"tr");for(const label of ["Ano","CP","FF","BSOF","DEXT","IVEEM"])add(hr,"th",label).scope="col";const tbody=add(table,"tbody");
 for(const row of rows){const tr=add(tbody,"tr");add(tr,"th",String(row.ano)).scope="row";for(const [k] of series)add(tr,"td",fmt(row[k]));}
 add(main,"p","Valores exibidos com quatro casas decimais, truncados somente na apresentação. Traço (—) indica ausência. O CSV público contém a precisão disponível.");
 add(main,"h2","3. Interpretação e discussão");
 const ul=add(main,"ul");for(const [k,n] of series){const observed=rows.filter(r=>Number.isFinite(r[k])),start=rows[0][k],end=rows[rows.length-1][k],desc=focusDescriptions[k];const mean=observed.length?observed.reduce((sum,r)=>sum+r[k],0)/observed.length:null;add(ul,"li",desc.title+": média "+fmt(mean)+" ("+observed.length+" de "+rows.length+" anos). "+desc.direction+(ctx.a!==ctx.b&&Number.isFinite(start)&&Number.isFinite(end)?" Diferença entre os extremos: "+fmt(end-start)+" ponto do índice.":""));}
 add(main,"h2","4. Limitações e conclusão descritiva");
 const warning=add(main,"p","As alterações podem refletir mudanças de mensuração. O índice não mede diretamente bem-estar, pobreza ou risco de crise. Não há inferência causal nem validação prospectiva; a reprodução integral das fontes primárias permanece em revisão.");warning.className="note";
 const notes=notices(ctx.code,ctx.a,ctx.b);if(notes.length){const list=add(main,"ul");for(const note of [...new Set(notes)])add(list,"li",note);}
 const x=rows[0].iveem,y=rows[rows.length-1].iveem;add(main,"p",ctx.a===ctx.b?"Um único ano não permite avaliar evolução.":!Number.isFinite(x)||!Number.isFinite(y)?"Não é possível comparar o IVEEM entre os extremos: há escore ausente.":"Entre "+ctx.a+" e "+ctx.b+", o IVEEM "+(y<x?"diminuiu":y>x?"aumentou":"permaneceu igual")+" de "+fmt(x)+" para "+fmt(y)+" (diferença: "+fmt(y-x)+" ponto). Essa comparação é descritiva, não uma tendência contínua ou evidência causal.");
 add(main,"h2","5. Referências e transparência");add(main,"p",citation(true));for(const [label,url] of [["Metodologia","https://iveem.com.br/#metodologia"],["Transparência científica","https://iveem.com.br/#transparencia"],["Dados e proveniência","https://iveem.com.br/data/README.md"],["Licença de acesso e uso","https://iveem.com.br/licenca-dados-v1.html"]]){const p=add(main,"p"),link=add(p,"a",localize(label)+" — "+url);link.href=url;}
 $("report-status").textContent="Relatório aberto em nova aba. Escolha Imprimir / Salvar como PDF.";
}
function initExports(){
 if($("export-report")){
 for(const id of ["dim-plot","aggregate-plot","pr-plot"])for(const b of $("download-chart-"+id).querySelectorAll("button"))b.addEventListener("click",()=>downloadChart(id,b.dataset.format));
 $("export-report").addEventListener("click",showReport);}
 if($("copy-citation")){const refreshCitation=()=>{$("citation-text").textContent=citation();};window.addEventListener("pageshow",refreshCitation);window.addEventListener("focus",refreshCitation);document.addEventListener("visibilitychange",()=>{if(!document.hidden)refreshCitation();});let citationDay=new Date().toDateString();setInterval(()=>{const today=new Date().toDateString();if(today!==citationDay){citationDay=today;refreshCitation();}},30000);
 $("copy-citation").addEventListener("click",async()=>{refreshCitation();const text=citation(true);try{await navigator.clipboard.writeText(text);$("citation-status").textContent="Referência copiada.";}catch(e){const selection=window.getSelection(),range=document.createRange();$("citation-text").textContent=text;range.selectNodeContents($("citation-text"));selection.removeAllRanges();selection.addRange(range);$("citation-status").textContent="Referência completa selecionada. Use Ctrl+C ou a opção Copiar.";}});}
 $("copy-public-link")?.addEventListener("click",async()=>{try{await navigator.clipboard.writeText("https://iveem.com.br/");$("public-link-status").textContent="Link copiado.";}catch(e){$("public-link-status").textContent="Compartilhe: https://iveem.com.br/";}});
 updateExportControls();
}
function chart(id,rows,series,label,full=true,exportRoot=null){
 const root=exportRoot||$(id);root.chartCursorHide=null;
 const values=rows.flatMap(r=>series.map(d=>r[d[0]])).filter(Number.isFinite),single=rows.length===1;
 const {lo,hi,step}=axisBounds(values,full,single);
 if(id==="dim-plot"&&$("chart-scale-label"))$("chart-scale-label").textContent=!values.length?"Escala do índice: 0–1":(full?"Escala completa: ":"Escala automática: ")+axisText(lo)+"–"+axisText(hi);
 if(!series.length){if(!exportRoot)empty(id,"Marque pelo menos um subíndice para visualizar o gráfico.");return;}
 if(!rows.length||!values.length){if(!exportRoot)empty(id,state.released?"Nenhum valor disponível para esta seleção.":reason());return;}
 const compact=!exportRoot&&typeof window!=="undefined"&&window.matchMedia("(max-width: 640px)").matches;
 const g=svg("svg",{viewBox:compact?(single?"0 0 320 272":"0 0 320 294"):"0 0 720 310",role:"img","aria-label":label+"; escala de "+axisText(lo)+" a "+axisText(hi)+(single?"; gráfico de barras":"; série temporal"),"data-scale-min":lo,"data-scale-max":hi,"data-chart-type":single?"bar":"line"});
 const left=compact?46:58,top=18,w=compact?250:635,h=compact?220:250,a=rows[0].ano,b=rows[rows.length-1].ano;
 const X=y=>left+w*(a===b?.5:(y-a)/(b-a)),Y=v=>top+h*(hi-v)/(hi-lo);
 const ticks=[lo];for(let v=lo+step;v<hi-1e-9&&ticks.length<20;v+=step)ticks.push(v);ticks.push(hi);
 for(const v of ticks)g.append(svg("line",{x1:left,y1:Y(v),x2:left+w,y2:Y(v),class:"gridline"}),svg("text",{x:left-9,y:Y(v)+4,"text-anchor":"end"},axisText(v)));
 if(single){const slot=w/series.length,bar=Math.min(slot*.48,compact?46:85);for(const [i,[key,name,color]] of series.entries()){const x=left+slot*(i+.5),v=rows[0][key];g.append(svg("text",{x,y:compact?260:294,"text-anchor":"middle",class:"chart-bar-name","data-term":name},name));if(!Number.isFinite(v)){g.append(svg("text",{x,y:Y(lo)-6,"text-anchor":"middle",class:"chart-bar-value"},"—"));continue;}const rect=svg("rect",{x:x-bar/2,y:Y(v),width:bar,height:Math.max(0,Y(lo)-Y(v)),fill:color,"data-series":key,"data-value":v,rx:2});rect.append(svg("title",{},a+" · "+(chartTermNames[key]||name)+": "+fmt(v)));g.append(rect,svg("text",{x,y:Math.max(12,Y(v)-5),"text-anchor":"middle",class:"chart-bar-value"},fmt(v)));}root.replaceChildren(g);return;}
 for(const row of rows){const y=row.ano,x=X(y);g.append(svg("line",{x1:x,x2:x,y1:top+h,y2:top+h+4,class:"chart-year-tick"}),svg("text",{x,y:compact?248:294,"text-anchor":compact?"end":"middle",class:"chart-year-label","data-year":y,...(compact?{transform:"rotate(-90 "+x+" 248)"}:{})},String(y)));}
 for(const [key,name,color,dash] of series){let d="",on=false;for(const r of rows){const n=r[key];if(!Number.isFinite(n)){on=false;continue;}d+=(on?"L":"M")+X(r.ano)+","+Y(n)+" ";on=true;}g.append(svg("path",{d,fill:"none",stroke:color,"stroke-width":key==="iveem"?5:4,"stroke-dasharray":dash||"none","vector-effect":"non-scaling-stroke","data-series":key}));for(const r of rows){if(!Number.isFinite(r[key]))continue;const c=svg("circle",{cx:X(r.ano),cy:Y(r[key]),r:4.5,fill:color,"data-series":key,"data-value":r[key]});c.append(svg("title",{},r.ano+" · "+(chartTermNames[key]||name)+": "+fmt(r[key])));g.append(c);}}root.replaceChildren(g);if(!exportRoot)attachChartCursor(root,g,rows,series,X,Y,left,top,w,h);
}
function renderDimensionLayout(valid,a,b,rows){
 if(!$("all-dimensions-panel"))return;
 const selected=chosenDims(),all=selected.length===dims.length,aggregate=showAggregate(),any=selected.length>0||aggregate;
 if($("chart-comparability")){const notes=[];if(valid&&(aggregate||selected.some(d=>["cp","bsof","dext"].includes(d[0])))&&b>=2022)notes.push("A transição RAIS/eSocial em 2022 e 2023 exige cautela na leitura das dimensões baseadas no emprego formal.");if(valid&&(aggregate||selected.some(d=>d[0]==="ff"))&&a<=2018&&b>=2018)notes.push("Em 2018 houve mudança na classificação contábil das receitas.");$("chart-comparability").hidden=!notes.length;$("chart-comparability-text").textContent=notes.join(" ")+(notes.length?" Variações não devem ser interpretadas automaticamente como mudanças econômicas reais.":"");}if(!valid)$("chart-scale-label").textContent="Escala do índice: 0–1";
 $("full-scale-option").hidden=all;$("scale-explanation").textContent=all?"A escala completa de 0 a 1 permite comparar as quatro dimensões na mesma referência.": "A escala automática aproxima os valores exibidos, sem alterar os escores. Marque a escala completa para comparar magnitudes entre consultas.";$("aggregate-option").hidden=false;$("all-dimensions-panel").hidden=!all;$("aggregate-panel").hidden=!aggregate;$("leitura-municipal").hidden=!any;$("guided-reading-panel").hidden=!any;$("contribution-note").hidden=!aggregate;
 $("dimensions-heading").textContent=valid&&a===b?"2. Indicadores selecionados · "+a:"2. Evolução dos indicadores selecionados";
 $("dimension-selection-note").hidden=any;$("dimension-selection-note").textContent=any?"":"Nenhum indicador selecionado. Marque um subíndice ou escolha o IVEEM oficial.";
 let n=3;if(all)n++;if(aggregate)$("aggregate-heading").textContent=(n++)+". IVEEM agregado";$("reading-heading").textContent=(n++)+". Entenda os resultados do município";$("temporal-heading").textContent=(n++)+". Compare dois anos do mesmo município (opcional)";$("guided-reading-heading").textContent=n+". Leitura orientada";
 for(const [k] of dims){const p=$("detail-"+k);if(p)p.closest("details").hidden=!selected.some(d=>d[0]===k);}
 const displayed=chartSeries();const detail=$("selected-table-details");detail.hidden=all||!displayed.length||!valid||!state.released;
 const head=$("selected-table-head");head.replaceChildren();for(const name of ["Ano",...displayed.map(d=>d[1])]){const th=document.createElement("th");th.scope="col";th.textContent=name;head.append(th);}
 table("selected-table-body",detail.hidden?[]:rows.map(r=>[r.ano,...displayed.map(d=>fmt(r[d[0]]))]),new Set(rows.map((r,i)=>displayed.some(d=>!Number.isFinite(r[d[0]]))?i:-1).filter(i=>i>=0)));
}
const fiscalCases=new Map([
["Paranaguá/2007","FINBRA: valor original rejeitado; confirmação contábil independente pendente."],
["Pinhais/2007","FINBRA: valor original rejeitado; confirmação contábil independente pendente."],
["Inajá/2008","FINBRA: valor original rejeitado; confirmação contábil independente pendente."],
["Colombo/2009","FINBRA: valor original rejeitado; confirmação contábil independente pendente."],
["Pato Branco/2012","FINBRA: valor original rejeitado; confirmação contábil independente pendente."],
["Conselheiro Mairinck/2013","FF interpolada; não constitui observação direta."],
["Bela Vista do Paraíso/2014","Divergência fiscal A06: cenário de correção não incorporado à referência."],
["Curiúva/2015","FF preenchida via RREO com ajuste de mediana; equivalência contábil não demonstrada."],
["Congonhinhas/2016","FF preenchida via RREO com ajuste de mediana; equivalência contábil não demonstrada."],
["Jataizinho/2016","FF preenchida via RREO com ajuste de mediana; equivalência contábil não demonstrada."],
["Jataizinho/2017","Conciliação fiscal: residual documental permanece pendente."],
["Godoy Moreira/2019","FF corroborada aritmeticamente pelo RREO arquivado; origem documental da recuperação pendente."]
]);
function notices(code,a,b,keys=null){
 const all=!keys||keys.includes("iveem"),fiscal=all||keys.includes("ff"),labor=all||keys.some(k=>["cp","bsof","dext"].includes(k));
 if(!catalog.has(code)||!Number.isInteger(a)||!Number.isInteger(b)||a>b)return [];
 const name=catalog.get(code),out=[];
 if(labor&&a<=2023&&b>=2022)out.push("RAIS/eSocial: a captação mudou em 2022 e 2023; comparações entre anos podem refletir mudanças de cobertura ou classificação.");
 if(fiscal&&a<=2018&&b>=2018)out.push("2018: mudança de classificação fiscal; diferenças de FF exigem cautela.");
 for(let y=a;y<=b;y++){
  if(labor&&expectedMissing.has(code+"/"+y))out.push(name+"/"+y+": "+(all?"CP, BSOF, DEXT e IVEEM indisponíveis por classificação CNAE incompleta; FF calculável.":keys.filter(k=>["cp","bsof","dext"].includes(k)).map(k=>k.toUpperCase()).join(", ")+" indisponível(is) por classificação CNAE incompleta.")+" Ausência não é zero.");
  const note=fiscalCases.get(name+"/"+y);if(fiscal&&note)out.push(name+"/"+y+": "+note);
  const flags=get(code,y)?.flags||[];
  const relevant=flags.filter(f=>!["CNAE_INCOMPLETA","DEXT_AUSENTE","RAIS_ESOCIAL","CLASSIFICACAO_FISCAL_2018","A06_CENARIO_NAO_INCORPORADO"].includes(f));
  if(fiscal&&relevant.length)out.push(name+"/"+y+": "+relevant.map(f=>flagLabels[f]||f).join("; ")+". Consulte a proveniência e o tratamento.");
 }
 return out;
}
function paintNotice(id,messages){const el=$(id);if(!el)return;el.replaceChildren();el.hidden=!messages.length;if(!messages.length)return;const title=document.createElement("strong");title.textContent="Atenção — limitações da seleção";const ul=document.createElement("ul");for(const message of [...new Set(messages)]){const li=document.createElement("li");li.textContent=message;ul.append(li);}el.append(title,ul);}
function rowFlag(code,r){return expectedMissing.has(code+"/"+r.ano)||fiscalCases.has(catalog.get(code)+"/"+r.ano)||r.ano===2018||r.ano>=2022||(Array.isArray(r.flags)&&r.flags.length>0);}
function exportCSV(records,suffix){if(!state.released||state.mode!=="public"||!records.length)return;const num=n=>n===null?"":String(n).replace(".",",");const escapeCSV=v=>'"'+String(v).replace(/"/g,'""')+'"';const lines=["codigo_ibge_7d;municipio;ano;cp;ff;bsof;dext;iveem;flags;versao",...records.map(r=>[r.codigo_ibge_7d,escapeCSV(catalog.get(r.codigo_ibge_7d)),r.ano,...[r.cp,r.ff,r.bsof,r.dext,r.iveem].map(num),escapeCSV(r.flags.join("|")),escapeCSV(state.version)].join(";"))];const url=URL.createObjectURL(new Blob(["\uFEFF"+lines.join("\r\n")+"\r\n"],{type:"text/csv;charset=utf-8"}));const link=document.createElement("a");link.href=url;link.download="IVEEM_"+suffix+"_"+state.version+".csv";document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function addReading(parent,tag,value,cls){const el=document.createElement(tag);if(cls)el.className=cls;el.textContent=value;parent.append(el);return el;}
const focusDescriptions={
 cp:{title:"Concentração produtiva (CP)",direction:"Quanto maior, mais concentrados os vínculos formais em poucas atividades.",reading:v=>"O escore está na escala de concentração de 0 (distribuição uniforme entre 86 divisões) a 1 (todos os vínculos em uma única divisão). O HHI implícito antes do reescalonamento é "+fmt(v*(1-1/86)+1/86)+". Não significa "+fmt(v*100)+"% dos empregos em uma atividade.",limit:"Especialização pode gerar produtividade; a CP não identifica os setores dominantes nem mede o PIB."},
 ff:{title:"Fragilidade fiscal (FF)",direction:"Quanto maior, menor a autonomia tributária relativa medida.",reading:v=>"A autonomia tributária implícita (1 − FF) é "+fmt(100*(1-v))+"%. Em termos intuitivos, essa é a parcela tributária própria implícita nas receitas correntes segundo o escore tratado da pesquisa. Não é uma nova consulta às contas da prefeitura.",limit:"O restante não equivale necessariamente a transferências. FF não mede insolvência ou eficiência administrativa."},
 bsof:{title:"Baixa sofisticação setorial (BSOF)",direction:"Quanto maior, menor a participação nas atividades classificadas como sofisticadas.",reading:v=>"A participação implícita nessas atividades (1 − BSOF) é "+fmt(100*(1-v))+"% dos vínculos elegíveis; "+fmt(100*v)+"% estão fora da classificação adotada.",limit:"É uma proxy setorial fixa, não uma avaliação da qualificação dos trabalhadores, inovação ou produtividade das empresas."},
 dext:{title:"Exposição externa (DEXT)",direction:"Quanto maior, maior a exposição externa medida.",reading:v=>"O escore de "+fmt(v)+" é a média de dois componentes normalizados: intensidade exportadora em relação ao VAF e exposição setorial do emprego formal. Não representa porcentagem de exportações ou de empregos expostos.",limit:"Exportar também pode gerar renda e diversificação; a DEXT não prevê perdas de uma crise. O VAF não é PIB."},
 iveem:{title:"IVEEM agregado",direction:"Quanto maior, maior a vulnerabilidade estrutural medida pelo índice.",reading:v=>"O resultado de "+fmt(v)+" é a média dos quatro subíndices, cada um com peso de 25%. Escores maiores em uma dimensão podem ser compensados por escores menores em outra.",limit:"Não é probabilidade de crise, medida de pobreza, ranking de qualidade de governo ou classificação de uma economia como boa ou ruim."}
};
function annualMedian(k,y){const vals=[];for(const c of catalog.keys()){const x=get(c,y)?.[k];if(Number.isFinite(x))vals.push(x);}vals.sort((a,b)=>a-b);if(!vals.length)return null;const i=Math.floor(vals.length/2);return vals.length%2?vals[i]:(vals[i-1]+vals[i])/2;}
function periodStats(code,k,a,b){const values=years.filter(y=>y>=a&&y<=b).map(y=>({y,v:get(code,y)?.[k]})).filter(r=>Number.isFinite(r.v));if(!values.length)return null;const mean=values.reduce((sum,r)=>sum+r.v,0)/values.length;const refs=values.map(r=>annualMedian(k,r.y));const reference=refs.every(Number.isFinite)?refs.reduce((sum,v)=>sum+v,0)/refs.length:null;const min=Math.min(...values.map(r=>r.v)),max=Math.max(...values.map(r=>r.v));return {values,mean,reference,min,max,minYears:values.filter(r=>r.v===min).map(r=>r.y),maxYears:values.filter(r=>r.v===max).map(r=>r.y),start:get(code,a)?.[k],end:get(code,b)?.[k]};}
const periodDirections={cp:["maior concentração do emprego formal","menor concentração do emprego formal"],ff:["menor autonomia tributária relativa","maior autonomia tributária relativa"],bsof:["menor participação nas divisões classificadas como sofisticadas","maior participação nas divisões classificadas como sofisticadas"],dext:["maior exposição externa medida","menor exposição externa medida"],iveem:["maior vulnerabilidade estrutural medida","menor vulnerabilidade estrutural medida"]};
function periodExplanation(k,v){if(k==="cp")return "HHI médio implícito: "+fmt(v*(1-1/86)+1/86)+". É a média dos HHI anuais implícitos, não a concentração calculada sobre o emprego somado do período.";if(k==="ff")return "Autonomia tributária implícita média: "+fmt(100*(1-v))+"%. É a média das razões anuais implícitas, não a razão entre receitas somadas.";if(k==="bsof")return "Participação média implícita nas divisões sofisticadas: "+fmt(100*(1-v))+"% dos vínculos elegíveis por ano. Não é uma participação calculada sobre vínculos somados.";if(k==="dext")return "Média dos escores anuais de exposição externa, que combinam intensidade exportadora e exposição setorial normalizadas; não é porcentagem de exportações.";return "Média aritmética dos IVEEM anuais calculáveis, cada um composto por quatro dimensões de peso 25%. Não é um novo índice estimado para o intervalo.";}
let readingSelection="";
function renderPeriodReading(code,a,b,valid){const panel=$("period-reading"),details=$("annual-reading-details");if(!panel||!details)return;const multi=valid&&a<b;const key=valid?code+"/"+a+"/"+b:"";if(readingSelection!==key){readingSelection=key;details.open=!multi;}details.classList.toggle("single-year",!multi);details.hidden=!valid;panel.hidden=!multi;$("municipal-reading-intro").textContent=!valid?"Escolha um município e um período para entender os resultados.":multi?"A visão geral considera todos os anos de "+a+" a "+b+". Para investigar um ano isolado, abra a consulta anual abaixo.": "A consulta apresenta os resultados de "+a+". A escala vai de 0 a 1: valores maiores representam maior vulnerabilidade medida, não uma porcentagem de risco.";
const root=$("period-summary");root.replaceChildren();paintNotice("period-reading-alert",[]);if(!multi)return;$("period-reading-context").textContent=catalog.get(code)+" · "+a+"–"+b+" · "+(b-a+1)+" anos selecionados. Médias, extremos e diferenças entre os anos inicial e final, quando disponíveis.";if(!state.released){addReading(root,"p",reason());return;}
for(const k of readingKeys()){const d=focusDescriptions[k],stats=periodStats(code,k,a,b),tile=document.createElement("div");tile.className="focus-card"+(k==="iveem"?" focus-aggregate":"");tile.dataset.dimension=k;root.append(tile);addReading(tile,"h4",d.title+" · "+a+"–"+b);if(!stats){addReading(tile,"strong","Indisponível");addReading(tile,"p","Nenhum ano com escore disponível. Ausências não equivalem a zero.");continue;}addReading(tile,"span","Média dos anos disponíveis");addReading(tile,"strong",fmt(stats.mean));addReading(tile,"p",stats.values.length+" de "+(b-a+1)+" anos com escore disponível.","period-coverage");addReading(tile,"p",d.direction);addReading(tile,"p",periodExplanation(k,stats.mean));if(Number.isFinite(stats.start)&&Number.isFinite(stats.end)){const delta=stats.end-stats.start;const interpretation=delta===0?"O escore é igual nas duas pontas.":Math.abs(delta)<0.0001?"A diferença é inferior a 0,0001 ponto.":"Entre os dois anos, o escore "+(delta>0?"aumentou":"diminuiu")+", indicando "+periodDirections[k][delta>0?0:1]+" no ano final em relação ao inicial.";addReading(tile,"p",a+": "+fmt(stats.start)+" → "+b+": "+fmt(stats.end)+". Diferença: "+fmt(delta)+" ponto do índice. "+interpretation,"period-stat");}else addReading(tile,"p","A comparação entre "+a+" e "+b+" não está disponível porque pelo menos uma das pontas não tem escore. Não foi substituída por outro ano.");addReading(tile,"p","Menor escore: "+fmt(stats.min)+" ("+stats.minYears.join(", ")+"); maior escore: "+fmt(stats.max)+" ("+stats.maxYears.join(", ")+").","period-extremes");if(Number.isFinite(stats.reference)){const direction=stats.mean===stats.reference?"igual à":stats.mean>stats.reference?"acima da":"abaixo da";addReading(tile,"p","Referência Paraná: média das medianas municipais anuais nos mesmos "+stats.values.length+" anos disponíveis = "+fmt(stats.reference)+". A média do município está "+direction+" referência; não é classificação de risco.","focus-reference");}addReading(tile,"p",d.limit);const link=addReading(tile,"a","Entenda a metodologia");link.href="/metodologia/#metodologia-"+(k==="iveem"?"agregacao":k);}
paintNotice("period-reading-alert",notices(code,a,b,readingKeys()));}
function peerReference(k,y,v){const vals=[];for(const c of catalog.keys()){const x=get(c,y)?.[k];if(Number.isFinite(x))vals.push(x);}vals.sort((a,b)=>a-b);if(!vals.length)return "";const i=Math.floor(vals.length/2),median=vals.length%2?vals[i]:(vals[i-1]+vals[i])/2;const direction=v===median?"igual à":v>median?"acima da":"abaixo da";return "Referência Paraná ("+y+"): mediana "+fmt(median)+" entre "+vals.length+" municípios com escore disponível. O município está "+direction+" mediana, considerando a precisão integral disponível. Essa comparação é descritiva, não um limite de segurança.";}
function renderFocus(code,y,focal,valid){
 const box=$("focus-summary");box.replaceChildren();
 if(!valid||!state.released){addReading(box,"p",!valid?"Selecione município e período para consultar os escores.":reason());return;}
 for(const k of readingKeys()){
  const d=focusDescriptions[k],v=focal?.[k],tile=document.createElement("div");tile.className="focus-card"+(k==="iveem"?" focus-aggregate":"");tile.dataset.dimension=k;box.append(tile);
  addReading(tile,"h4",d.title+" · "+y);addReading(tile,"strong",Number.isFinite(v)?fmt(v):"Indisponível");
  addReading(tile,"p",d.direction,"focus-meaning");
  if(Number.isFinite(v)){
   const track=document.createElement("div");track.className="score-track";track.setAttribute("aria-hidden","true");const fill=document.createElement("span");fill.className="score-fill";fill.style.width=(100*v)+"%";track.append(fill);tile.append(track);
   const labels=document.createElement("div");labels.className="score-labels";labels.setAttribute("aria-hidden","true");addReading(labels,"span","0 · menor");addReading(labels,"span","1 · maior");tile.append(labels);
   addReading(tile,"p",d.reading(v));
   addReading(tile,"p",peerReference(k,y,v),"focus-reference");
   if(showAggregate()&&k!=="iveem"&&Number.isFinite(focal?.iveem))addReading(tile,"p","Contribuição aritmética ao IVEEM: "+fmt(v/4)+" ponto (peso de 25%).");
  }else addReading(tile,"p","Não há escore disponível nesta observação. Ausência não equivale a zero; se faltar uma dimensão, o IVEEM agregado não é calculado.");
  addReading(tile,"p",d.limit);
  const link=addReading(tile,"a","Entenda a metodologia");link.href="/metodologia/#metodologia-"+(k==="iveem"?"agregacao":k);
 }
}
let temporalSelection="";
function renderTemporal(code,valid){
 const panel=$("temporal-comparison-panel"),details=$("temporal-comparison");if(!panel||!details)return;
 const key=valid?code+"/"+first.value+"/"+last.value:"";
 if(temporalSelection!==key){temporalSelection=key;details.open=false;$("sector-a").value="";$("sector-b").value="";}
 panel.hidden=!valid||!readingKeys().length;const sa=Number($("sector-a").value),sb=Number($("sector-b").value),chosen=Boolean($("sector-a").value&&$("sector-b").value)&&years.includes(sa)&&years.includes(sb);
 const ok=valid&&readingKeys().length>0&&details.open&&state.released&&chosen&&sa!==sb;
 $("sector-note").textContent=!chosen?"Escolha dois anos distintos.":sa===sb?"Escolha dois anos diferentes.":!state.released?reason():"Comparação de "+sa+" (A) com "+sb+" (B). Valores positivos indicam aumento do escore; negativos indicam redução em B em relação a A.";
 $("temporal-results").hidden=!ok;const reading=$("temporal-reading");reading.replaceChildren();
 if(!ok){table("year-compare-table",[]);paintNotice("year-compare-alert",[]);return;}
 const ra=get(code,sa),rb=get(code,sb);table("year-compare-table",[...chosenDims(),...(showAggregate()?[["iveem","IVEEM"]]:[])].map(([k,n])=>[n,fmt(ra?.[k]),fmt(rb?.[k]),Number.isFinite(ra?.[k])&&Number.isFinite(rb?.[k])?fmt(rb[k]-ra[k]):"—"]));
 paintNotice("year-compare-alert",notices(code,Math.min(sa,sb),Math.max(sa,sb),readingKeys()));
 addReading(reading,"h4","O que mudou entre os anos?");
 const complete=Number.isFinite(ra?.iveem)&&Number.isFinite(rb?.iveem);
 for(const k of readingKeys()){const d=focusDescriptions[k],va=ra?.[k],vb=rb?.[k];if(!Number.isFinite(va)||!Number.isFinite(vb)){addReading(reading,"p",d.title+": comparação indisponível; ausência não equivale a zero.");continue;}const delta=vb-va;const trend=delta===0?"permaneceu igual":Math.abs(delta)<0.0001?"variou menos de 0,0001 ponto":delta>0?"aumentou":"diminuiu";addReading(reading,"p",d.title+": "+fmt(va)+" → "+fmt(vb)+". O escore "+trend+" (B − A = "+fmt(delta)+"). "+d.direction+(showAggregate()&&complete&&k!=="iveem"?" Contribuição para a diferença agregada: "+fmt(delta/4)+" ponto.":""));}
 addReading(reading,"p",!showAggregate()?"A comparação apresenta apenas os subíndices selecionados. Mudanças podem refletir alterações econômicas ou de mensuração, não efeitos causais.":complete?"A variação agregada resulta da soma das contribuições das quatro dimensões, inclusive as não exibidas. Mudanças podem refletir alterações econômicas ou de mensuração, não efeitos causais.":"Pelo menos um IVEEM está ausente. Não é possível decompor a diferença agregada; as dimensões disponíveis podem ser comparadas.");
}
function renderPublicExtras(code,a,b,focalYear,focal,valid){
 if(!$("focus-summary"))return;
 $("export-selection").disabled=!state.released||!valid||state.mode!=="public";if($("export-all"))$("export-all").disabled=!state.released||state.mode!=="public";if($("share-selection"))$("share-selection").disabled=!valid||state.mode!=="public";
 renderPeriodReading(code,a,b,valid);renderFocus(code,focalYear,focal,valid);paintNotice("focus-alert",valid&&state.released?notices(code,focalYear,focalYear,readingKeys()):[]);
 if($("focal-year-field"))$("focal-year-field").hidden=valid&&a===b;
 if($("temporal-comparison")){renderTemporal(code,valid);return;}
 const sa=Number($("sector-a").value),sb=Number($("sector-b").value),ok=state.released&&valid&&sa!==sb;const ra=ok?get(code,sa):null,rb=ok?get(code,sb):null;
 $("sector-note").textContent=!valid?"Selecione um município e intervalo válido.":sa===sb?"Escolha dois anos distintos.":!state.released?reason():"Comparação de escores de "+sa+" e "+sb+". Os anos da comparação são independentes do intervalo do gráfico; diferenças não são taxas de crescimento.";
 table("year-compare-table",[...dims,["iveem","IVEEM"]].map(([k,n])=>[n,fmt(ra?.[k]),fmt(rb?.[k]),Number.isFinite(ra?.[k])&&Number.isFinite(rb?.[k])?fmt(rb[k]-ra[k]):"—"]));
 paintNotice("year-compare-alert",ok?notices(code,Math.min(sa,sb),Math.max(sa,sb)):[]);
}
const isPR=()=>$("territory-scope")?.value==="parana";
const prSeries=()=>[...dims,["iveem","IVEEM","#374151","20 6 3 6 3 6"]].filter(([k])=>document.querySelector('input[data-pr-dim="'+k+'"]')?.checked);
function prAnnual(k,y){
 const vals=[];for(const code of catalog.keys()){const v=get(code,y)?.[k];if(Number.isFinite(v))vals.push(v);}
 vals.sort((a,b)=>a-b);const n=vals.length,i=Math.floor(n/2);
 return {n,mean:n?vals.reduce((sum,v)=>sum+v,0)/n:null,median:n?(n%2?vals[i]:(vals[i-1]+vals[i])/2):null,min:n?vals[0]:null,max:n?vals[n-1]:null};
}
function prRows(a,b){return years.filter(y=>y>=a&&y<=b).map(ano=>({ano,stats:Object.fromEntries([...dims,["iveem"]].map(([k])=>[k,prAnnual(k,ano)]))}));}
function prAlerts(a,b,keys){
 const all=keys.includes("iveem"),labor=all||keys.some(k=>["cp","bsof","dext"].includes(k)),fiscal=all||keys.includes("ff"),out=[];
 if(labor&&a<=2023&&b>=2022)out.push("RAIS/eSocial: mudanças de captação em 2022 e 2023 podem afetar a comparação temporal.");
 if(labor&&a<=2008&&b>=2008)out.push("2008: Farol, Nova Prata do Iguaçu e Pato Branco não possuem CP, BSOF, DEXT e IVEEM calculáveis; as médias dessas séries usam 396 municípios, enquanto FF usa 399. A cobertura muda entre anos.");
 if(fiscal&&a<=2018&&b>=2018)out.push("2018: mudança de classificação contábil das receitas; interprete as diferenças fiscais com cautela.");
 if(fiscal)out.push("A fragilidade fiscal e o IVEEM incluem tratamentos e ressalvas documentais municipais; consulte a proveniência da versão publicada.");
 return out;
}
function changeDirection(start,end){
 if(!Number.isFinite(start)||!Number.isFinite(end))return "unknown";
 const delta=end-start;
 if(delta===0)return "equal";
 if(Math.abs(delta)<0.0001)return "tiny";
 return delta<0?"improved":"worsened";
}
const policySources={regional:["OCDE (2025) — desenvolvimento territorial","https://doi.org/10.1787/e5ff6716-en"],productive:["Latin American Economic Outlook 2025 — transformação produtiva","https://www.oecd.org/en/publications/latin-american-economic-outlook-2025_80e48de5-en/full-report/towards-strong-production-transformation-strategies_9fbe9710.html"],fiscal:["TCU (2022) — gestão tributária municipal","https://portal.tcu.gov.br/publicacoes-institucionais/cartilha-manual-ou-tutorial/10-passos-para-aprimoramento-da-gestao-tributaria"],trade:["MDIC — Acesse o Mundo","https://acesseomundo.mdic.gov.br/"]};
const policyOptions={
 cp:{title:"Diversificar a economia sem perder suas especializações",actions:["Mapear os setores e cadeias locais, suas dependências e oportunidades de fornecedores e serviços complementares.","Apoiar pequenos negócios e novas atividades compatíveis com as competências locais, avaliando infraestrutura e demanda."],diagnosis:"Verificar vínculos por divisão CNAE, concentração empresarial, salários e demanda regional.",monitor:"Acompanhar CP, diversidade do emprego formal, novos negócios, empregos e renda.",actors:"Desenvolvimento econômico municipal, associações empresariais e parceiros regionais.",source:["regional","productive"],caution:"Não enfraquecer atividades produtivas bem-sucedidas apenas para reduzir a concentração."},
 ff:{title:"Fortalecer a autonomia financeira com justiça tributária",actions:["Revisar cadastros e processos tributários, melhorar atendimento, transparência e conformidade, sem pressupor aumento de alíquotas.","Examinar a composição das receitas, a previsibilidade das transferências e alternativas de expansão sustentável da base tributária."],diagnosis:"Conferir receitas correntes e tributárias no Siconfi e nos demonstrativos municipais, capacidade arrecadatória e regras vigentes.",monitor:"Acompanhar RT/RC, arrecadação própria real, custos administrativos, equidade e qualidade dos serviços.",actors:"Secretaria municipal de Fazenda, controle interno e Legislativo, conforme suas competências.",source:["fiscal"],caution:"Transferências são legítimas; não cortar serviços ou rejeitar receitas para melhorar artificialmente a razão."},
 bsof:{title:"Ampliar competências, inovação e valor agregado",actions:["Identificar demandas de qualificação das empresas e articular formação técnica com instituições de ensino.","Apoiar digitalização, inovação e encadeamentos produtivos, inclusive em setores tradicionais com potencial de agregar valor."],diagnosis:"Mapear ocupações, vagas, competências, produtividade e atividades da classificação adotada; confirmar gargalos com empresas e trabalhadores.",monitor:"Acompanhar BSOF, conclusão de cursos, inserção profissional, produtividade e qualidade dos empregos.",actors:"Município, instituições de ensino, empresas e entidades de apoio à inovação.",source:["productive","regional"],caution:"A classificação setorial não mede a qualidade individual de trabalhadores ou empresas; evitar privilegiar atividades apenas pela classificação."},
 dext:{title:"Aumentar a capacidade de enfrentar choques externos",actions:["Mapear produtos, destinos, compradores e dependências de insumos; estudar alternativas de mercado e fornecimento.","Articular capacitação exportadora, planejamento de contingência e gestão de riscos pelas empresas, sem desestimular exportações competitivas."],diagnosis:"Conferir Comex Stat, VAF, emprego setorial e informações das empresas; identificar quais riscos são efetivamente relevantes.",monitor:"Acompanhar DEXT, diversidade de mercados e produtos, volatilidade do emprego e desempenho exportador.",actors:"Desenvolvimento econômico municipal, empresas, governo estadual e programas federais.",source:["regional","trade"],caution:"Diversificar mercados pode reduzir riscos sem reduzir DEXT; exportar mais pode aumentar o escore sem piorar o bem-estar."}
};
function policySignal(start,end,ref,multi){
 const available=Number.isFinite(end),above=available&&Number.isFinite(ref)&&end>ref,worse=multi&&changeDirection(start,end)==="worsened";
 return {available,above,worse,attention:Number(above)+Number(worse)};
}
function renderPolicies({valid,a,b,keys,territory,read,statewide=false}){
 const panel=$("policy-suggestions"),root=$("policy-cards");if(!panel||!root)return;
 root.replaceChildren();panel.hidden=!valid||!state.released||!keys.length;if(panel.hidden)return;
 $("policy-heading").textContent=statewide?"O que pode melhorar nos municípios do Paraná?":"O que pode melhorar em "+territory+"?";
 $("policy-context").textContent="Possibilidades de ação orientadas pelos indicadores selecionados em "+(a===b?String(a):a+"–"+b)+". Os dados são históricos; confirme a situação atual antes de agir.";
 const list=keys.filter(k=>Object.hasOwn(policyOptions,k)).map(k=>{const start=read(k,a),end=read(k,b),ref=statewide?null:annualMedian(k,b);return {k,start,end,ref,...policySignal(start,end,ref,a!==b)};}).sort((x,y)=>Number(y.available)-Number(x.available)||y.attention-x.attention);
 $("policy-priority").textContent=list.length?(statewide?"A ordem destaca dimensões cuja média municipal aumentou no intervalo, quando há dois anos.":"A ordem destaca sinais de atenção: escore acima da mediana no ano final e piora entre os anos escolhidos."):"Selecione os subíndices para identificar áreas de atuação; o IVEEM agregado, sozinho, não identifica a ação adequada.";
 for(const x of list){
  const d=policyOptions[x.k],tile=document.createElement("article");tile.className="policy-card";tile.dataset.policyDimension=x.k;tile.dataset.attention=String(x.attention);root.append(tile);
  addReading(tile,"h4",focusDescriptions[x.k].title);
  if(!x.available){addReading(tile,"p","Dados insuficientes no ano final. Priorize verificar a cobertura e a qualidade dos dados antes de formular ações.","policy-signal");addReading(tile,"p","O que investigar: "+d.diagnosis);continue;}
  const signals=[x.above?"acima da mediana estadual":null,x.worse?"escore aumentou no intervalo":null].filter(Boolean);
  addReading(tile,"p",b+": "+fmt(x.end)+(Number.isFinite(x.ref)?" · mediana estadual: "+fmt(x.ref):"")+(a!==b&&Number.isFinite(x.start)?" · variação: "+fmt(x.end-x.start)+" ponto":"")+".","policy-signal");
  addReading(tile,"p",signals.length?"Sinais de atenção: "+signals.join("; ")+".":"Sem os sinais de atenção definidos nesta triagem. Ações preventivas ainda podem ser avaliadas.");
  if(a!==b&&!Number.isFinite(x.start))addReading(tile,"p","A evolução não pôde ser avaliada: escore inicial ausente.");
  addReading(tile,"p",d.title,"policy-label");
  addReading(tile,"p","Antes de agir: "+d.diagnosis);
  const ul=document.createElement("ul");for(const action of d.actions)addReading(ul,"li",action);tile.append(ul);
  addReading(tile,"p","Quem pode participar: "+(statewide?"Governos municipais e estadual em coordenação. ":"")+d.actors);
  addReading(tile,"p","Como acompanhar: "+d.monitor);
  addReading(tile,"p","Cuidado: "+d.caution);
  for(const id of d.source){const [label,url]=policySources[id];const p=document.createElement("p"),link=addReading(p,"a",label+" (nova aba)");link.href=url;link.target="_blank";link.rel="noopener noreferrer";tile.append(p);}
 }
}
function renderQuickVerdict({valid,a,b,keys,territory,read,statewide=false}){
 renderPolicies({valid,a,b,keys,territory,read,statewide});
 const panel=$("quick-verdict"),root=$("quick-verdict-content");if(!panel||!root)return;
 root.replaceChildren();panel.hidden=!valid||!state.released||!keys.length;if(panel.hidden)return;
 const single=a===b,items=keys.map(k=>({k,start:read(k,a),end:read(k,b)})),aggregate=items.find(x=>x.k==="iveem");
 $("quick-verdict-heading").textContent=single?"Como está a vulnerabilidade em "+a+"?":"Melhorou ou piorou entre "+a+" e "+b+"?";
 const headline=addReading(root,"p","","quick-headline");
 if(single){
  headline.textContent="Um único ano não permite dizer se melhorou ou piorou.";
  headline.dataset.direction="unknown";
 }else{
  const assessed=aggregate?[aggregate]:items;
  const directions=assessed.map(x=>changeDirection(x.start,x.end));
  const known=directions.filter(x=>x!=="unknown"),improved=known.filter(x=>x==="improved").length,worsened=known.filter(x=>x==="worsened").length,tiny=known.filter(x=>x==="tiny").length;
  let direction="unknown",label;
  const subject=statewide?"A vulnerabilidade média dos municípios":"A vulnerabilidade de "+territory;
  if(aggregate){direction=directions[0];label=direction==="improved"?subject+" diminuiu (melhora no IVEEM).":direction==="worsened"?subject+" aumentou (piora no IVEEM).":direction==="equal"?"O IVEEM não mudou entre os dois anos.":direction==="tiny"?"O IVEEM apresentou uma diferença inferior a 0,0001 ponto.":"Não é possível dizer se o IVEEM melhorou ou piorou: falta um dos escores.";}
  else if(!known.length)label="Não há dados suficientes para comparar os indicadores escolhidos.";
  else if(improved&&worsened){direction="mixed";label="Resultado misto: "+improved+" "+(improved===1?"indicador melhorou":"indicadores melhoraram")+" e "+worsened+" "+(worsened===1?"piorou":"pioraram")+".";}
  else if(improved){direction="improved";label=improved+" "+(improved===1?"indicador melhorou":"indicadores melhoraram")+"; nenhum dos demais comparáveis apresentou piora de 0,0001 ponto ou mais.";}
  else if(worsened){direction="worsened";label=worsened+" "+(worsened===1?"indicador piorou":"indicadores pioraram")+"; nenhum dos demais comparáveis apresentou melhora de 0,0001 ponto ou mais.";}
  else {direction=tiny?"tiny":"equal";label=tiny?"Os indicadores comparáveis apresentaram diferenças nulas ou inferiores a 0,0001 ponto.":"Os indicadores comparáveis não mudaram entre os dois anos.";}
  headline.textContent=label;headline.dataset.direction=direction;
  if(aggregate&&Number.isFinite(aggregate.start)&&Number.isFinite(aggregate.end))addReading(root,"p",a+": "+fmt(aggregate.start)+" → "+b+": "+fmt(aggregate.end)+". Variação do IVEEM: "+fmt(aggregate.end-aggregate.start)+" ponto do índice.");
  if(!aggregate&&directions.includes("unknown"))addReading(root,"p","Há indicador(es) sem dados em uma das pontas; não foi possível avaliar sua evolução.");
 }
 const list=document.createElement("div");list.className="quick-verdict-list";root.append(list);
 for(const x of items){
  const tile=document.createElement("div");tile.className="quick-verdict-item";tile.dataset.indicator=x.k;list.append(tile);
  addReading(tile,"div",x.k==="iveem"?(statewide?"IVEEM médio municipal":"IVEEM agregado"):focusDescriptions[x.k].title);
  if(single){
   const v=x.end,ref=!statewide?annualMedian(x.k,a):null;
   const message=!Number.isFinite(v)?"Sem dados":statewide?"Média municipal: "+fmt(v):Number.isFinite(ref)?(v<ref?"Abaixo da mediana estadual":v>ref?"Acima da mediana estadual":"Igual à mediana estadual"):"Sem referência estadual disponível";
   tile.dataset.direction="unknown";addReading(tile,"div",message,"quick-direction");
   if(!statewide&&Number.isFinite(v))addReading(tile,"p","Escore: "+fmt(v)+(Number.isFinite(ref)?" · mediana: "+fmt(ref):""));
  }else{
   const direction=changeDirection(x.start,x.end),delta=x.end-x.start;tile.dataset.direction=direction;
   const message=direction==="improved"?"↓ Melhorou no indicador":direction==="worsened"?"↑ Piorou no indicador":direction==="equal"?"Sem mudança":direction==="tiny"?"Diferença inferior a 0,0001":"Comparação indisponível";
   addReading(tile,"div",message,"quick-direction");
   if(Number.isFinite(x.start)&&Number.isFinite(x.end)){addReading(tile,"p",fmt(x.start)+" → "+fmt(x.end)+" ("+(delta>0?"+":"")+fmt(delta)+")");if(direction==="improved"||direction==="worsened")addReading(tile,"p",periodDirections[x.k][delta>0?0:1]+".");}else addReading(tile,"p","Falta escore no ano inicial ou final.");
  }
 }
 $("quick-verdict-note").textContent=single?(statewide?"As médias não definem se a economia é boa ou ruim. Selecione dois anos para avaliar a evolução.":"A mediana é uma referência descritiva, não um limite de segurança. Selecione um intervalo para avaliar a evolução."):("Melhora ou piora refere-se apenas à vulnerabilidade medida: escores menores indicam menor vulnerabilidade segundo o IVEEM. A comparação é entre as pontas, não uma tendência contínua nem prova de mudança econômica real ou causalidade. "+(statewide?"São médias municipais não ponderadas; a cobertura pode variar entre anos. ":"")+(!aggregate?"Não foi calculado um índice parcial. ":"")+"Consulte os alertas científicos acima. Diferenças inferiores a 0,0001 ponto são destacadas por precisão de apresentação, não por significância estatística.");
}
function renderPR(a,b){
 const valid=selectedPeriod(),selected=prSeries(),keys=selected.map(d=>d[0]),available=valid&&state.released,rows=available?prRows(a,b):[];
 $("pr-full-scale-option").hidden=dims.every(([k])=>keys.includes(k));
 $("consulta-status").textContent=!valid?"Paraná inteiro · escolha o ano inicial e final.":"Paraná inteiro · "+a+"–"+b+" · panorama dos 399 municípios"+(state.released?"":". "+reason());
 $("export-selection").disabled=!available||state.mode!=="public";$("share-selection").disabled=!valid||state.mode!=="public";if($("export-all"))$("export-all").disabled=!state.released||state.mode!=="public";
 $("export-selection").textContent="Baixar estatísticas do Paraná (CSV)";
 $("export-description").textContent="O CSV contém médias, medianas, extremos e cobertura anual dos cinco indicadores, mesmo quando a visualização está filtrada.";
 paintNotice("selection-alert",valid?prAlerts(a,b,keys):[]);
 $("pr-table-panel").hidden=!available||!keys.length;$("pr-reading-panel").hidden=!available||!keys.length;
 renderQuickVerdict({valid,a,b,keys,territory:"Paraná",statewide:true,read:(k,y)=>rows.find(r=>r.ano===y)?.stats[k]?.mean});
 const root=$("pr-summary");root.replaceChildren();
 const points=rows.map(r=>({ano:r.ano,...Object.fromEntries(keys.map(k=>[k,r.stats[k].mean]))}));
 if(!valid)empty("pr-plot","Escolha um período para consultar o Paraná inteiro.");
 else if(!state.released)empty("pr-plot",reason());
 else chart("pr-plot",points,selected,"Médias municipais anuais do Paraná",completeScale(selected,"pr-full-scale"));
 const graph=$("pr-plot").querySelector("svg");
 $("pr-chart-status").textContent=!valid?"Escolha o período.":!available?reason():!keys.length?"Marque pelo menos um indicador.":"Paraná · "+a+"–"+b+" · médias municipais anuais"+(graph?" · escala "+axisText(Number(graph.getAttribute("data-scale-min")))+"–"+axisText(Number(graph.getAttribute("data-scale-max"))):"");
 table("pr-table",rows.flatMap(r=>selected.map(([k,n])=>{const v=r.stats[k];return [r.ano,n,v.n+" de 399",fmt(v.mean),fmt(v.median),fmt(v.min),fmt(v.max)];})));
 $("pr-reading-intro").textContent=a===b?"Resultados de "+a+": média e mediana dos municípios com escore disponível.":"Período "+a+"–"+b+": médias das médias anuais, com peso igual para cada ano, e diferença entre os anos inicial e final.";
 if(!available)return;
 for(const k of [...(keys.includes("iveem")?["iveem"]:[]),...keys.filter(k=>k!=="iveem")]){
  const d=focusDescriptions[k],observed=rows.filter(r=>Number.isFinite(r.stats[k].mean)),tile=document.createElement("div");tile.className="focus-card"+(k==="iveem"?" focus-aggregate":"");tile.dataset.prDimension=k;root.append(tile);addReading(tile,"h4",d.title+" · "+(a===b?a:a+"–"+b));if(!observed.length){addReading(tile,"p","Sem escore disponível.");continue;}
  const mean=observed.reduce((sum,r)=>sum+r.stats[k].mean,0)/observed.length,med=observed.reduce((sum,r)=>sum+r.stats[k].median,0)/observed.length;
  addReading(tile,"span",a===b?"Média municipal":"Média das médias municipais anuais");addReading(tile,"strong",fmt(mean));
  addReading(tile,"p",d.direction);
  const explanation=k==="cp"?"HHI médio implícito entre os municípios: "+fmt(mean*(1-1/86)+1/86)+". Não é o HHI calculado sobre o emprego estadual somado.":k==="ff"?"Autonomia tributária municipal média implícita: "+fmt(100*(1-mean))+"%. Não corresponde à razão entre as receitas somadas do estado.":k==="bsof"?"Participação municipal média implícita nas divisões sofisticadas: "+fmt(100*(1-mean))+"%. Não corresponde à participação calculada sobre todos os vínculos do Paraná.":k==="dext"?"Média dos escores municipais de exposição externa, não uma porcentagem de exportações do Paraná.":"Média dos IVEEM municipais calculáveis, cada qual composto por quatro dimensões de peso 25%. Não é um IVEEM estimado para a economia estadual agregada.";addReading(tile,"p",explanation+" Todos os municípios disponíveis têm peso igual dentro de cada ano.");
  addReading(tile,"p",(a===b?"Mediana municipal: ":"Média das medianas municipais anuais: ")+fmt(med)+".");
  const n=observed.reduce((sum,r)=>sum+r.stats[k].n,0);addReading(tile,"p",n.toLocaleString("pt-BR")+" de "+(399*(b-a+1)).toLocaleString("pt-BR")+" observações município-ano disponíveis.","period-coverage");
  if(a!==b){const start=rows[0].stats[k].mean,end=rows.at(-1).stats[k].mean;if(Number.isFinite(start)&&Number.isFinite(end)){const delta=end-start;addReading(tile,"p",a+": "+fmt(start)+" → "+b+": "+fmt(end)+". Diferença B − A: "+fmt(delta)+" ponto do índice. "+(delta===0?"As médias são iguais nas pontas.":delta>0?"A média final é maior, indicando "+periodDirections[k][0]+" entre os municípios disponíveis.":"A média final é menor, indicando "+periodDirections[k][1]+" entre os municípios disponíveis.")+" Isso não demonstra mudança contínua ou causalidade.","period-stat");}else addReading(tile,"p","Comparação entre as pontas indisponível.");const min=Math.min(...observed.map(r=>r.stats[k].mean)),max=Math.max(...observed.map(r=>r.stats[k].mean));addReading(tile,"p","Menor média anual: "+fmt(min)+" ("+observed.filter(r=>r.stats[k].mean===min).map(r=>r.ano).join(", ")+"); maior: "+fmt(max)+" ("+observed.filter(r=>r.stats[k].mean===max).map(r=>r.ano).join(", ")+").");}
  addReading(tile,"p",d.limit);const link=addReading(tile,"a","Entenda a metodologia municipal");link.href="/metodologia/#metodologia-"+(k==="iveem"?"agregacao":k);
 }
}
function exportPR(a,b){
 if(!state.released||state.mode!=="public"||!selectedPeriod())return;
 const num=v=>Number.isFinite(v)?String(v).replace(".",","):"";
 const lines=["ano;indicador;municipios_disponiveis;municipios_total;media_municipal;mediana;minimo;maximo;versao;metodo",...prRows(a,b).flatMap(r=>[...dims,["iveem","IVEEM"]].map(([k,name])=>{const v=r.stats[k];return [r.ano,name,v.n,399,num(v.mean),num(v.median),num(v.min),num(v.max),state.version,"media municipal nao ponderada"].join(";");}))];
 const url=URL.createObjectURL(new Blob(["\uFEFF"+lines.join("\r\n")+"\r\n"],{type:"text/csv;charset=utf-8"}));const link=document.createElement("a");link.href=url;link.download="IVEEM_PR_panorama_"+a+"-"+b+"_"+state.version+".csv";document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function initAssistant(){
 const launch=$("assistant-launch"),panel=$("assistant-panel"),log=$("assistant-messages"),input=$("assistant-input");if(!launch||!panel)return;
 const norm=v=>String(v).normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim();
 const names=[...catalog].map(([code,name])=>({code,name,n:norm(name)})).sort((a,b)=>b.n.length-a.n.length);
 const defense=Array.isArray(window.IVEEM_DEFENSE_FAQ)?window.IVEEM_DEFENSE_FAQ:[];
 const knowledgeNorm=v=>norm(v).replace(/\boque\b/g,"o que").replace(/\bfirjam\b/g,"firjan").replace(/\b(?:vc|vcs)\b/g,"voce");
 const defenseExact=new Map();for(const r of defense)for(const phrase of [r.q,...r.aliases]){const k=knowledgeNorm(phrase);if(!defenseExact.has(k))defenseExact.set(k,r);}
 const auditLink=id=>[localize("Consultar verificação")+" · "+id,"/verificacao/#"+id];
 const defenseAnswer=r=>{debateTopic={q:r.q,a:r.a+"\n\nFonte: "+r.source+".",objection:"A resposta depende das hipóteses e evidências descritas na documentação. Os resultados históricos da defesa não representam nova validação da versão pública recuperada.",href:"#metodologia"};return result(r.a+"\n\nFonte: "+r.source+". As conclusões empíricas do material de defesa são históricas; não representam nova validação da versão pública recuperada.",[auditLink(r.id),...(r.links||[]),["Metodologia e limitações","#metodologia"],["Perguntas e respostas","#perguntas"]]);};
 function findDefense(q,allowFuzzy=false){
  const k=knowledgeNorm(q),exact=defenseExact.get(k);if(exact)return exact;
  // A high-specificity comparison alias also accepts common misspellings.
  if(/\b(?:ifdm|firjan|idhm)\b/.test(k)&&!/\bifgf\b/.test(k)&&/\b(?:diferenca|diferente|diferencia|compara|comparacao|comparar|versus|vs|outros indices|outro indice)\b/.test(k)&&!/\b(?:calcule|calcular|ranking|valor em|valores em)\b/.test(k))return defense.find(r=>r.id==="B19");
  if(!allowFuzzy)return null;
  const stop=new Set("o a os as e de do da dos das em no na nos nas um uma que qual quais como se por para sobre significa ser sao tem quero saber me explique esse essa este esta isso isto voce foi foram pode podemos podemos usar trabalho pesquisa iveem indice indices".split(" "));
  const words=t=>[...new Set(knowledgeNorm(t).split(" ").filter(w=>w.length>2&&!stop.has(w)))];
  const terms=words(k);if(terms.length<2)return null;
  const scored=defense.map(r=>{let best=0,matched=0;for(const phrase of [r.q,...r.aliases]){const w=words(phrase),n=terms.filter(t=>w.includes(t)).length;const score=n/Math.max(terms.length,w.length,1);if(score>best){best=score;matched=n;}}return {r,score:best,n:matched};}).sort((a,b)=>b.score-a.score||b.n-a.n);
  return scored[0]?.n>=2&&scored[0].score>=.85&&(!scored[1]||scored[0].score-scored[1].score>=.15)?scored[0].r:null;
 }
 const faqRoot=window.IVEEM_FAQ_HTML?new DOMParser().parseFromString(window.IVEEM_FAQ_HTML,"text/html"):document;const faq=[...faqRoot.querySelectorAll(".faq-item")].map(el=>({question:el.querySelector("summary")?.textContent||"",answer:[...el.querySelectorAll("p")].map(p=>p.textContent).join("\n"),id:el.dataset.faqId})).filter(r=>r.question&&r.answer);
 const repertoire=Array.isArray(window.IVEEM_MARIE_REPERTOIRE)?window.IVEEM_MARIE_REPERTOIRE:[];
 const repertoireExact=new Map();
 for(const r of repertoire)for(const phrase of [r.q,...r.aliases])repertoireExact.set(knowledgeNorm(phrase),r);
 const canonical=new Map([...defense,...repertoire].map(r=>[knowledgeNorm(r.q),r]));
 const publicFaqExact=new Map(faq.map(r=>[knowledgeNorm(r.question),r]));
 let debateTopic=null;
 let localDebate=null,localChoices=new Map();
 function cleanRepertoireQuery(raw){
  return knowledgeNorm(raw).replace(/^(?:marie|por favor|me diga|voce pode me dizer|gostaria de saber|queria saber|me explique|me explica|me responda|pode me dizer) (?=.)/,"").replace(/(?: por favor| marie)$/,"").trim();
 }
 const researchPurpose=window.IVEEM_MARIE_PURPOSE||(()=>false);
 function findRepertoire(raw){
  const q=cleanRepertoireQuery(raw),exact=repertoireExact.get(q);
  if(exact)return exact;
  if(/\b(?:iveem|esse indice|este indice|o indice|projeto iveem)\b/.test(q)&&/\b(?:confi\w*|credibilidade|de fiar)\b/.test(q)&&!/\b(?:19|20)\d{2}\b|\b(?:lucas|autor|criador|ranking|municipio|valor|escore|pix|golpe|fraude)\b/.test(q)&&!names.some(n=>(" "+q+" ").includes(" "+n.n+" ")))return repertoire[0];
  return null;
 }
 const specificObjection=q=>/^(?:discordo (?:porque|pois|que|de|do|da)|nao concordo (?:porque|pois|que|com)|minha (?:critica|objecao) (?:e|seria)|meu argumento (?:e|seria)|tenho uma objecao|quero debater|quero discutir)(?: |$)/.test(q);
 const debateIntent=q=>/^(?:discordo(?: de voce| disso)?|nao concordo(?: com voce| com isso)?|nao acredito(?: nisso)?|isso nao faz sentido|qual (?:e )?(?:a |o )?(?:limitacao|contraponto|objecao|problema)(?: disso| desse argumento)?|quais (?:sao )?(?:as )?limitacoes(?: disso)?|e se estiver errado|mas e se estiver errado|por que|por que isso|pq|explique melhor|pode explicar melhor|tem certeza|como (?:eu )?posso verificar(?: isso)?|como verificar(?: isso)?|qual (?:e )?a fonte(?: disso)?|quais (?:sao )?as fontes(?: disso)?|tem (?:alguma )?evidencia(?: disso)?|qual (?:seria|e) (?:o )?argumento contrario|me mostre o outro lado|existe outra interpretacao|o que poderia refutar isso|qual (?:e )?a hipotese alternativa|como testar isso|quero entender melhor|nao entendi|pode dar mais detalhes)$/.test(q);
 const repertoireAnswer=r=>{debateTopic=r;return result(r.a,[auditLink(r.id),["Fonte e contexto no portal",r.href],["Perguntas e respostas","#perguntas"]]);};
 function debateAnswer(q){
  if(!debateTopic||(!debateIntent(q)&&!specificObjection(q)))return null;
  const r=debateTopic;
  if(specificObjection(q)){return result("Vamos discutir com cuidado! 🦉 Nosso tema é: "+r.q+"\n\nUm contraponto previsto na minha base é: "+r.objection+"\n\nNão consigo avaliar automaticamente toda objeção inédita nem verificar fontes externas em tempo real. Para avançarmos, identifique se sua crítica é sobre a definição, a mensuração, a interpretação ou a evidência empírica. Você pode escrever uma pergunta específica ou encaminhar sua crítica fundamentada ao autor. Não vou presumir que seu argumento esteja incorreto.",[["Conferir o contexto",r.href],["Enviar crítica ao autor","#contato"]]);}
  if(/\b(?:verificar|fonte|fontes|evidencia|testar|refutar)\b/.test(q))return result("Vamos verificar juntos. 🦉 O ponto que estamos discutindo é: "+r.q+"\n\n"+r.a+"\n\nConfira a seção indicada. "+r.objection,[["Consultar a documentação",r.href],["Transparência científica","#transparencia"]]);
  if(/\b(?:discordo|concordo|acredito|sentido|contraponto|objecao|limitacao|limitacoes|problema|errado|certeza|contrario|outro lado|outra interpretacao|hipotese alternativa)\b/.test(q))return result("É válido questionar. 😊 Sobre a pergunta “"+r.q+"”, um contraponto importante é: "+r.objection+" Se você tiver uma objeção específica, diga qual ponto considera incorreto e por quê. Posso ajudar a confrontá-lo com a documentação.",[["Conferir o contexto",r.href],["Enviar uma crítica fundamentada","#contato"]]);
  return result("Claro! Vamos aprofundar o ponto. "+r.a+"\n\n"+r.objection,[["Leia mais",r.href]]);
 }
 // Conservative spelling suggestions; confirmation is required before changing a query.
 const domainTerms=[
 ["iveem","IVEEM (Índice de Vulnerabilidade Econômica Estrutural Municipal)"],["firjan","IFDM (Índice FIRJAN de Desenvolvimento Municipal)"],["ifdm","IFDM (Índice FIRJAN de Desenvolvimento Municipal)"],["idhm","IDHM (Índice de Desenvolvimento Humano Municipal)"],["rais","RAIS (Relação Anual de Informações Sociais)"],["esocial","eSocial"],["siconfi","Siconfi"],["vulnerabilidade","vulnerabilidade"],["resiliencia","resiliência"],["diversificacao","diversificação"],["especializacao","especialização"],["concentracao","concentração"],["produtiva","produtiva"],["fragilidade","fragilidade"],["fiscal","fiscal"],["sofisticacao","sofisticação"],["setorial","setorial"],["exposicao","exposição"],["externa","externa"],["exportacao","exportação"],["exportacoes","exportações"],["tributaria","tributária"],["economica","econômica"],["economico","econômico"],["municipio","município"],["municipios","municípios"],["melhorou","melhorou"],["piorou","piorou"],["comparacao","comparação"],["comparar","comparar"],["correlacao","correlação"],["causalidade","causalidade"],["metodologia","metodologia"],["normalizacao","normalização"],["indicador","indicador"],["indicadores","indicadores"],["indice","índice"],["indices","índices"],["desenvolvimento","desenvolvimento"],["pearson","Pearson"],["spearman","Spearman"],["moran","Moran"],["shannon","Shannon"],["entropia","entropia"],["regressao","regressão"],["robustez","robustez"],["emprego","emprego"],["informalidade","informalidade"],["parana","Paraná"],["inflacao","inflação"],["desemprego","desemprego"],["produtividade","produtividade"],["arrecadacao","arrecadação"],["transferencias","transferências"],["autonomia","autonomia"],["politicas","políticas"],["publicas","públicas"]
 ].map(([n,label])=>({n,label,type:"term"}));
 const spellAliases=new Map([["firjam","firjan"],["iveen","iveem"],["ivem","iveem"],["ieevm","iveem"],["ifmd","ifdm"],["idmh","idhm"],["raiz","rais"],["siconf","siconfi"],["esocail","esocial"]]);
 const knownWords=new Set([...faq.map(r=>r.question),...repertoire.flatMap(r=>[r.q,...r.aliases]),...defense.map(r=>r.q),...defense.flatMap(r=>r.aliases),...domainTerms.map(x=>x.n),"sim nao certo correta correto exatamente isso obrigado obrigada ola oi bom boa dia tarde noite tchau marie favor voce tudo bem minha consulta selecionada sim nao resposta outro outra outras qual quais como quando onde quem que e de do da dos das por para em no na um uma os as o a entre ate quero saber mostra mostre veja ver me fala pode posso mais menos valor valores ano anos periodo inteiro estado cidade cidades dados resultados sei nao calor ceu receita bolo cor raiz"].flatMap(t=>norm(t).split(" ")));
 function editDistance(a,b){
  const d=Array.from({length:a.length+1},()=>Array(b.length+1).fill(0));
  for(let i=0;i<=a.length;i++)d[i][0]=i;for(let j=0;j<=b.length;j++)d[0][j]=j;
  for(let i=1;i<=a.length;i++)for(let j=1;j<=b.length;j++){d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+Number(a[i-1]!==b[j-1]));if(i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])d[i][j]=Math.min(d[i][j],d[i-2][j-2]+1);}
  return d[a.length][b.length];
 }
 function spellingSuggestion(raw){
  const tokens=[...raw.matchAll(/[\p{L}\p{N}]+/gu)].map(m=>({n:norm(m[0]),raw:m[0],start:m.index,end:m.index+m[0].length}));
  if(!tokens.length)return null;
  const whole=tokens.map(t=>t.n).join(" "),territorial=/\b(?:19|20)\d{2}\b|\b(municipio|cidade|compare|comparar|melhorou|piorou)\b/.test(whole);
  const protectedPositions=new Set();
  for(const n of names){const words=n.n.split(" ");for(let i=0;i<=tokens.length-words.length;i++)if(words.every((w,j)=>tokens[i+j].n===w))for(let j=0;j<words.length;j++)protectedPositions.add(i+j);}
  const proposals=[];
  const push=(i,len,candidates,priority)=>{if(!candidates.length)return;const start=tokens[i].start,end=tokens[i+len-1].end;proposals.push({original:raw.slice(start,end),priority,i,choices:candidates.slice(0,5).map(c=>({label:c.label,corrected:raw.slice(0,start)+(c.replacement||c.n)+raw.slice(end),type:c.type}))});};
  for(let i=0;i<tokens.length;i++){
   if(protectedPositions.has(i))continue;
   const w=tokens[i].n;
   const alias=spellAliases.get(w);
   // "raiz" is an ordinary Portuguese word; do not reinterpret it as RAIS.
   if(alias&&w!=="raiz"){const term=domainTerms.find(t=>t.n===alias);if(term){const label=w==="firjam"&&/\bifgf\b/.test(whole)?"Firjan (instituição responsável pelo IFGF e pelo IFDM)":term.label;push(i,1,[{...term,label}],0);continue;}}
   if(w.length<4||/\d/.test(w)||knownWords.has(w))continue;
   const hits=domainTerms.filter(t=>t.n.length>=4&&Math.abs(t.n.length-w.length)<=1&&editDistance(w,t.n)===1);
   // Do not guess very short acronyms outside the explicit alias list.
   if(w.length>=5&&hits.length)push(i,1,hits,2);
  }
  if(territorial||tokens.length<=4){
   for(let i=0;i<tokens.length;i++){
    if(protectedPositions.has(i))continue;
    const candidates=[];
    for(const n of names){const parts=n.n.split(" "),len=parts.length;if(i+len>tokens.length||parts.some((_,j)=>protectedPositions.has(i+j)))continue;
     const source=tokens.slice(i,i+len).map(t=>t.n);
     if(len===1&&(source[0].length<5||knownWords.has(source[0])))continue;
     if(source.some(w=>/\d/.test(w)))continue;
     const mismatches=parts.map((w,j)=>w===source[j]?0:((Math.abs(w.length-source[j].length)<=1&&source[j].length>=4)?editDistance(w,source[j]):99));
     if(mismatches.reduce((a,b)=>a+b,0)!==1)continue;
     if(len>1&&mismatches.filter(x=>x===0).length<1)continue;
     candidates.push({n:n.n,label:n.name+" (município do Paraná)",replacement:n.name,type:"city",len});
    }
    if(candidates.length){const longest=Math.max(...candidates.map(c=>c.len));push(i,longest,candidates.filter(c=>c.len===longest),1);}
   }
  }
  proposals.sort((a,b)=>a.priority-b.priority||a.i-b.i);
  return proposals[0]||null;
 }
 let pendingClarification=null;
 const fallback="Desculpe, não consegui identificar uma resposta segura nas informações públicas do IVEEM. Você pode tentar perguntar de outra forma. Se preferir, será um prazer encaminhar você aos contatos de Lucas Luft, autor da pesquisa, para esclarecer sua dúvida.";
 const contacts=[["Falar com o autor","#contato"]];
 const result=(message,links=[])=>({message,links});
 const unknown=()=>result(fallback,contacts);
 // Progressive visual rendering; announce the complete answer only once for assistive technology.
 let activeTyping=null;
 function finishTyping(){if(activeTyping)activeTyping.finish();}
 function message(role,content,links=[],choices=[],animate=role==="bot"){
  const language=window.IVEEM_LANGUAGE;
  const tr=s=>language?.translateText?.(s)??s;
  if(role==="bot"){const full=tr(content);content=full!==content?full:content.split("\n").map(tr).join("\n");links=links.map(([label,href])=>[tr(label),href]);choices=choices.map(([label,value])=>[tr(label),value]);}
  finishTyping();
  const item=document.createElement("div");item.className="assistant-message "+role;
  const p=document.createElement("p");p.dir="auto";item.append(p);
  const scroll=()=>{log.scrollTop=log.scrollHeight;};
  function appendActions(){for(const [label,href] of links){const link=document.createElement("a");link.href=window.iveemLink?window.iveemLink(href):href;link.textContent=label;if(href.startsWith("#"))link.addEventListener("click",()=>setOpen(false,false));item.append(link);}if(choices.length){const group=document.createElement("div");group.className="assistant-choices";for(const [label,value] of choices){const btn=document.createElement("button");btn.type="button";btn.textContent=label;btn.addEventListener("click",()=>{if(btn.disabled)return;send(value,label);input.focus();});group.append(btn);}item.append(group);}}
  // The visitor can skip progressive text explicitly, even on devices with reduced motion enabled.
  if(!animate||panel.hidden){p.textContent=content;appendActions();log.append(item);while(log.children.length>40)log.firstElementChild.remove();scroll();return;}
  item.setAttribute("aria-busy","true");log.append(item);while(log.children.length>40)log.firstElementChild.remove();
  const chars=Array.from(content),duration=Math.min(9000,Math.max(650,chars.length*22)),leadIn=220;let frame=0,start=null,done=false;
  p.textContent=tr("Digitando…");
  const skip=document.createElement("div");skip.className="assistant-choices";
  const skipButton=document.createElement("button");skipButton.type="button";skipButton.textContent=tr("Exibir resposta completa");skip.append(skipButton);item.append(skip);
  const finish=()=>{if(done)return;done=true;cancelAnimationFrame(frame);p.textContent=content;skip.remove();appendActions();item.removeAttribute("aria-busy");activeTyping=null;scroll();};
  activeTyping={finish};skipButton.addEventListener("click",finish);scroll();
  function tick(now){if(start===null)start=now;const elapsed=now-start-leadIn;if(elapsed<0){frame=requestAnimationFrame(tick);return;}const count=Math.min(chars.length,Math.max(1,Math.ceil(chars.length*elapsed/duration)));p.textContent=chars.slice(0,count).join("");scroll();if(count>=chars.length)finish();else frame=requestAnimationFrame(tick);}
  frame=requestAnimationFrame(tick);
 }
 let privacyTimer=null,privacySeen=false;
 function cancelPrivacyTimer(){if(privacyTimer!==null){clearTimeout(privacyTimer);privacyTimer=null;}}
 function showPrivacy(show){cancelPrivacyTimer();$("assistant-disclaimer").hidden=!show;$("assistant-privacy").setAttribute("aria-expanded",String(show));}
 function previewPrivacy(){showPrivacy(true);privacyTimer=setTimeout(()=>{showPrivacy(false);},10000);}
 let languageTicket=0;
 function reset(){languageTicket++;finishTyping();pendingClarification=null;debateTopic=null;localDebate=null;localChoices.clear();input.value="";log.replaceChildren();window.IVEEM_LANGUAGE?.clearAssistant();message("bot","Olá! Seja bem-vindo ao IVEEM! 🦉 Sou Marie, sua assistente virtual. Estou aqui para ajudar você a entender os indicadores, conhecer a economia dos municípios paranaenses e explorar possibilidades de melhoria. Também posso apresentar a trajetória profissional do autor, Lucas Luft. Fique à vontade para perguntar! Qual é a sua dúvida?");}
 function setOpen(open,focus=true){if(!open){languageTicket++;finishTyping();}panel.hidden=!open;if(open&&!privacySeen){privacySeen=true;previewPrivacy();}else if(!open&&privacyTimer!==null){showPrivacy(false);}launch.hidden=open;launch.setAttribute("aria-expanded",String(open));if(focus)(open?input:launch).focus();}
 function findFAQ(q){
  const exact=faq.find(r=>norm(r.question)===q);if(exact)return exact;
  const stop=new Set("o a os as e de do da dos das em no na nos nas um uma que qual quais como se por para sobre significa ser sao tem quero saber me explique".split(" "));
  const words=t=>[...new Set(norm(t).split(" ").filter(w=>w.length>2&&!stop.has(w)))];
  const terms=words(q);if(terms.length<2)return null;
  const scored=faq.map(r=>{const w=words(r.question),n=terms.filter(t=>w.includes(t)).length;return {r,n,score:n/Math.max(terms.length,w.length,1)};}).sort((a,b)=>b.score-a.score||b.n-a.n);
  return scored[0]?.n>=2&&scored[0].score>=.8&&(!scored[1]||scored[0].score-scored[1].score>=.12)?scored[0].r:null;
 }
 // Usa apenas o relógio local do dispositivo, sem geolocalização ou requisições externas.
 function localClock(now=new Date()){
  const hour=now.getHours(),period=hour<5?"madrugada":hour<12?"manha":hour<18?"tarde":"noite";
  return {period,greeting:{madrugada:"Boa madrugada!",manha:"Bom dia!",tarde:"Boa tarde!",noite:"Boa noite!"}[period],time:new Intl.DateTimeFormat("pt-BR",{hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).format(now),date:new Intl.DateTimeFormat("pt-BR",{weekday:"long",day:"numeric",month:"long",year:"numeric"}).format(now)};
 }
 function friendlyGreeting(key,onlyGreeting,now=new Date()){
  const ordinary={"oi":"Oi!","ola":"Olá!","opa":"Olá!","e ai":"Olá!"};
  if(ordinary[key])return ordinary[key];
  const clock=localClock(now),expected={"bom dia":"manha","boa tarde":"tarde","boa noite":"noite","boa madrugada":"madrugada"}[key];
  // Não corrigir o visitante se ele estiver desejando uma boa noite na madrugada.
  const compatible=expected===clock.period||(clock.period==="madrugada"&&expected==="noite");
  if(compatible||!onlyGreeting)return compatible?({"bom dia":"Bom dia!","boa tarde":"Boa tarde!","boa noite":"Boa noite!","boa madrugada":"Boa madrugada!"}[key]):clock.greeting;
  if(clock.period==="madrugada"&&expected==="tarde"){
   const japanHour=Number(new Intl.DateTimeFormat("en-GB",{timeZone:"Asia/Tokyo",hour:"2-digit",hourCycle:"h23"}).format(now));
   if(japanHour>=12&&japanHour<18)return "Boa madrugada! 🦉 Boa tarde no Japão, talvez? 😄 Pelo relógio do seu dispositivo, são "+clock.time+".";
  }
  return clock.greeting+" 😄 Pelo relógio do seu dispositivo, são "+clock.time+". Será que nossos cumprimentos estão em fusos diferentes?";
 }
 // Perfil público do autor: somente informações acadêmicas e profissionais selecionadas.
 const authorLinks=[["Sobre o autor","#lucas-luft"],["Currículo Lattes","https://busca-cv-lattes.cnpq.br/curriculo/4641673322979102"],["ORCID","https://orcid.org/0009-0008-7414-8733"],["Contato e perfis públicos","#contato"]];
 const authorProfile={
  introduction:"Lucas Luft é bacharel em Ciências Econômicas pela Universidade Estadual de Ponta Grossa (UEPG), formado em 2026, e autor do IVEEM. Sua trajetória acadêmica começou na área de Física e, posteriormente, ele direcionou seus estudos à Economia. Seus interesses incluem desenvolvimento econômico, instituições, políticas públicas e análise de dados. Criou o IVEEM a partir de sua monografia, orientada pela professora Augusta Pelinski Raiher, e desenvolveu este portal para tornar a pesquisa acessível gratuitamente à sociedade.",
  trajectory:"Lucas iniciou seus estudos universitários em Física na UEPG em 2019 e depois migrou para Ciências Econômicas, concluindo a graduação em 2026. Durante a formação, adquiriu experiência prática em finanças públicas na UEPG, com atividades relacionadas à execução orçamentária, à documentação financeira e à conciliação. Sua monografia resultou no IVEEM, um índice de vulnerabilidade econômica estrutural dos municípios paranaenses. Ele pretende continuar sua formação acadêmica e desenvolver pesquisas aplicadas à realidade econômica brasileira.",
  research:"Seus interesses acadêmicos incluem economia institucional, desenvolvimento econômico, políticas públicas, macroeconomia, econometria aplicada e análise de dados. Lucas busca compreender como estruturas produtivas, finanças públicas e instituições se relacionam com as condições de desenvolvimento regional. Seu objetivo profissional declarado é construir uma trajetória de pesquisa e ensino em Economia, com trabalhos rigorosos, verificáveis e úteis à sociedade.",
  origin:"Segundo o relato do próprio Lucas Luft, ele cresceu no interior do Paraná, perdeu a mãe aos quatro anos e enfrentou dificuldades familiares e econômicas. Começou a trabalhar ainda criança, por volta dos oito anos, assumindo responsabilidades precoces. Ele considera que essas experiências contribuíram para sua valorização da educação, da humildade e do acesso ao conhecimento. A trajetória universitária começou na Física e prosseguiu na Economia, na UEPG, onde concluiu a graduação em 2026. O IVEEM expressa seu propósito de compartilhar conhecimento científico de maneira gratuita e didática, sem tratar ninguém como inferior.",
  trust:"A confiabilidade de Lucas Luft como pesquisador deve ser avaliada pela qualidade, transparência e integridade de seu trabalho científico. 🦉 Lucas declara valorizar a humildade acadêmica, a honestidade intelectual, fontes verificáveis, a replicabilidade, o reconhecimento das limitações e a abertura a críticas. Considera essencial identificar, comunicar e corrigir erros diante de novas evidências. Esses compromissos devem ser avaliados na prática, não aceitos apenas por declaração. Como assistente do IVEEM, não sou uma avaliadora independente do autor e não posso atestar seu caráter pessoal. Nenhum pesquisador, inclusive Lucas, está acima do questionamento científico. Convido você a consultar a metodologia, os dados disponíveis e as limitações do IVEEM, examinar os resultados e formular suas próprias conclusões. A confiança científica deve ser construída com evidências, e não com autoridade pessoal.",
  values:"Lucas afirma valorizar a humildade acadêmica, a honestidade intelectual, o pensamento crítico e a abertura a novas evidências. Para ele, reconhecer um erro e corrigi-lo faz parte do trabalho científico: nenhuma conclusão deve ser mantida apenas por orgulho ou convicção pessoal. Ele procura distinguir evidências, hipóteses e opiniões, respeitar interpretações divergentes e acolher críticas construtivas. Esses são compromissos que o próprio autor declara buscar, não uma avaliação independente de seu caráter.",
  motivation:"O IVEEM nasceu da monografia de Ciências Econômicas de Lucas Luft na UEPG. Seu propósito é ajudar cidadãos, estudantes, pesquisadores e gestores a compreender características estruturais das economias municipais. O portal amplia o acesso aos resultados e apresenta metodologia, limitações, dados agregados e recursos educativos gratuitamente. Lucas entende que a divulgação científica deve aproximar a pesquisa da sociedade, sem transformar resultados descritivos em promessas ou conclusões causais não demonstradas.",
  privacy:"Lucas Luft prefere manter sua vida privada reservada. Posso conversar sobre sua trajetória acadêmica, experiência profissional, pesquisas e os valores científicos que ele declara seguir, mas não divulgo informações íntimas, documentos pessoais, datas de nascimento, números de telefone particulares ou detalhes de familiares. 😊 Para assuntos profissionais, utilize os canais públicos do projeto."
 };
 function authorAnswer(q){
  const named=/\b(?:lucas(?:\s+luft)?|luft|autor(?: do iveem| da pesquisa| do projeto| do site| da monografia)?|criador(?: do iveem| do portal| do site)?)\b/.test(q);
  const privateTopic=/\b(?:idade|quantos anos|nascimento|nasceu|aniversario|mora|moradia|reside|residencia|onde vive|endereco|localizacao|cpf|rg|documentos? pessoais?|telefone|celular|whatsapp|email pessoal|familia\w*|pais dele|mae|pai|irmao|irma|filhos?|casado|solteiro|namor\w*|esposa|marido|religiao|religioso|politica partidaria|vota|partido|saude|doenca|diagnostico|medicamento|salario|quanto ganha|renda pessoal|patrimonio|conta bancaria|chave pix pessoal|vida amorosa|vida intima|vida pessoal|segredos?)\b/.test(q);
  const followup=/\b(?:dele|dela|ele|seus pais|sua mae|seu pai)\b/.test(q);
  const barePrivate=/^(?:(?:qual (?:e )?(?:a |o )?|me (?:diga|passe|informe) (?:a |o )?)?(?:idade|endereco|cpf|rg|telefone|celular|whatsapp|data de nascimento|nome (?:do pai|da mae|dos pais)|vida pessoal|email pessoal)(?: por favor)?|onde mora|quando nasceu|quantos anos tem)$/.test(q);
  const creatorQuestion=/^(?:quem (?:e|foi) (?:o )?(?:autor|criador|responsavel)(?: (?:do|da) (?:iveem|projeto|pesquisa|site|portal|monografia))?|quem (?:criou|desenvolveu|fez|idealizou|fundou) (?:o )?(?:iveem|site|portal|projeto)|quem esta por tras (?:do|deste) (?:iveem|site|projeto|portal))$/.test(q);
  if((privateTopic&&(named||followup))||barePrivate)return result(authorProfile.privacy,[["Canais públicos de contato","#contato"]]);
  const trustQuestion=/\b(?:confiavel|confianca|confiar|credibilidade|honesto|honesta|idoneo|idonea|de confianca|de fiar|boa pessoa|bom carater|boa indole|e uma pessoa boa|e gente boa)\b/.test(q);
  const trustFollowup=/^(?:(?:voce acha que )?ele e (?:confiavel|honesto|de confianca|uma boa pessoa)|(?:eu )?posso confiar nele|(?:voce )?confia nele)$/.test(q);
  if((named&&trustQuestion)||trustFollowup)return result(authorProfile.trust,[...authorLinks,["Metodologia do IVEEM","#metodologia"],["Transparência científica","#transparencia"]]);
  if(!named&&!creatorQuestion)return null;
  if(/\b(?:pix|golpe\w*|fraude\w*|doa\w*|arrecada\w*|cobranca|pagamento|bc protege|registrato)\b/.test(q))return null;
  if(/\b(?:lattes|orcid|linkedin|instagram|contato|email|falar com)\b/.test(q))return result("Os perfis acadêmicos e os canais públicos de contato de Lucas Luft estão disponíveis nestes links. Para assuntos relacionados ao IVEEM, prefira o e-mail oficial do projeto.",authorLinks);
  if(/\b(?:carater|personalidade|humildade|valores|principios|etica|erros?|criticas?|mente aberta|cabeca aberta|pensamento critico|honestidade|como (?:ele|lucas) pensa|como e (?:o )?lucas)\b/.test(q))return result(authorProfile.values,authorLinks);
  if(/\b(?:interesses|areas? de (?:pesquisa|estudo|atuacao)|linha de pesquisa|pesquisa sobre|objetivos? (?:academicos?|profissionais?)|carreira futura|planos? (?:academicos?|profissionais?)|mestrado|doutorado|pretende)\b/.test(q))return result(authorProfile.research,authorLinks);
  if(/\b(?:livro|autobiografia)\b/.test(q))return null;
  if(/\b(?:historia(?: de vida)?|biografia|origem|infancia|superacao|dificuldades|trajetoria de vida)\b/.test(q))return result(authorProfile.origin,authorLinks);
  if(/\b(?:trajetoria|curriculo|formacao|graduacao|faculdade|universidade|estudou|estagio|experiencia|carreira|trabalho anterior|fisica|formado|formou|curso)\b/.test(q))return result(authorProfile.trajectory,authorLinks);
  if(/\b(?:motivacao|motivo|por que|porque|pq|objetivo|proposito|criou|desenvolveu|idealizou)\b/.test(q)&&/\b(?:iveem|site|portal|projeto)\b/.test(q)&&!creatorQuestion)return result(authorProfile.motivation,authorLinks);
  if(creatorQuestion||/^(?:(?:quem (?:e|foi)|me conte sobre|fale (?:um pouco )?sobre|conte sobre|conhece|o que voce sabe sobre|o que sabe sobre|me fale sobre) (?:o )?)?(?:lucas(?: luft)?|luft|o autor|autor do iveem|autor da pesquisa|criador do iveem)$/.test(q)||/\b(?:profissao|o que faz|trabalha com|economista|bacharel)\b/.test(q))return result(authorProfile.introduction,authorLinks);
  return null;
 }
 function capabilitiesQuestion(q){
  q=q.replace(/^(?:oi|ola|opa|bom dia|boa tarde|boa noite|boa madrugada)(?: marie)? /,"").replace(/^(?:marie|por favor) /,"").replace(/(?: por favor| marie)$/,"").trim();
  return /^(?:(?:o que|que) (?:voce |tu )?(?:pode|consegue|sabe|faz|costuma) (?:fazer|responder|explicar|me ensinar|me mostrar|me ajudar|consultar|informar)(?: (?:aqui|por mim|para mim|no iveem))?|(?:o que|que) (?:voce |tu )?faz(?: aqui)?|(?:como|de que forma|em que|com o que|no que) (?:voce )?(?:pode |consegue )?(?:me ajudar|ajudar|ser util)|(?:quais|qual) (?:sao |e )?(?:as |a |os |o )?(?:suas? |seus? )?(?:funcoes|funcao|capacidades|capacidade|habilidades|recursos|utilidade|perguntas que (?:voce )?(?:responde|pode responder))|(?:o que|que) (?:eu )?posso (?:te |lhe )?(?:perguntar|consultar)(?: (?:a voce|para voce|aqui))?|(?:sobre o que|sobre quais assuntos) (?:voce )?(?:fala|responde|pode falar|pode responder)|(?:para que|pra que) (?:voce )?serve|como (?:usar|utilizar) (?:a assistente|marie|voce))$/.test(q);
 }
 function capabilitiesAnswer(){return result("Posso ajudar você a explorar o IVEEM de maneira simples e gratuita! 🦉\n\n• Consultar os resultados dos 399 municípios paranaenses, de 2006 a 2023.\n• Comparar municípios, anos e dimensões da vulnerabilidade econômica.\n• Explicar indicadores, conceitos econômicos, fórmulas e a metodologia do índice.\n• Discutir limitações, testes de robustez e perguntas sobre a pesquisa.\n• Apresentar possíveis caminhos para políticas públicas, sem confundir associação com causalidade.\n• Explicar a trajetória acadêmica do autor e indicar os recursos e contatos oficiais do projeto.\n\nFunciono localmente por regras e uma base de conhecimento, sem IA generativa. Não faço buscas livres na internet nem garanto respostas para todos os assuntos. Quando não consigo responder com segurança, procuro esclarecer a dúvida ou indicar uma fonte pertinente. 😊\n\nQue tal começarmos? Você pode perguntar, por exemplo: “O que é o IVEEM?”, “Qual é o IVEEM de Curitiba em 2023?” ou “Como funciona a concentração produtiva?”",[["Explorar resultados","#resultados"],["Conhecer a metodologia","#metodologia"],["Perguntas frequentes","#perguntas"]]);}
 function memeQuestion(q){return /^(?:la ele(?: mil vezes| 1000 vezes| mil| 1000)?|la nele)(?: (?:kkkk+|kk|haha(?:ha)*|rs(?:rs)*|marie))*$/.test(q.replace(/^marie /,"").trim());}
 function superiorityQuestion(q){
  q=q.replace(/^(?:oi|ola|bom dia|boa tarde|boa noite|boa madrugada)(?: marie)? /,"").replace(/^(?:marie|por favor) /,"").replace(/(?: por favor| marie)$/,"").replace(/\b(?:pq|porq|porque)\b/g,"por que").trim();
  const idx="(?:o )?(?:iveem|(?:esse|este|o) indice)";
  const comp="(?: (?:do que|que|em relacao a|em comparacao com|ao|aos|a) (?:o |os |a |as )?(?:ifdm|firjan|idhm|ifgf|outros indices(?: compostos)?|demais indices|outros indicadores|demais indicadores))?";
  return new RegExp("^(?:(?:por que )?"+idx+" (?:e|seria|pode ser) (?:o )?(?:melhor|superior|mais confiavel|mais completo|mais preciso|mais robusto)"+comp+"(?: por que| mesmo)?|(?:por que|porque) (?:usar|escolher|preferir|utilizar) "+idx+"(?: (?:em vez de|ao inves de|no lugar de) (?:o |os )?(?:ifdm|firjan|idhm|ifgf|outros indices|outros indicadores))?|(?:qual|quais) (?:e |sao )?(?:o |os |a |as )?(?:diferenciais?|vantagens?|pontos fortes) (?:do|de|desse|deste) (?:iveem|indice)(?: em relacao aos outros indices)?|"+idx+" (?:supera|substitui|e superior a|e superior ao|e superior aos) (?:o |os )?(?:ifdm|firjan|idhm|ifgf|outros indices|demais indices)|(?:qual|o que) (?:e )?melhor (?:o )?(?:iveem ou (?:o )?(?:ifdm|firjan|idhm|ifgf)|(?:ifdm|firjan|idhm|ifgf) ou (?:o )?iveem))$").test(q);
 }
 function superiorityAnswer(q){
  const short=/\b(?:ifgf)\b/.test(q);
  const comparison=short?" O IFGF examina aspectos da gestão fiscal municipal; o IVEEM inclui uma dimensão fiscal, mas seu objeto é mais amplo e diferente.":" Por exemplo, o IDHM avalia dimensões do desenvolvimento humano, e o IFDM acompanha aspectos socioeconômicos, como emprego e renda, educação e saúde.";
  return result("Boa pergunta! 🦉 O IVEEM não é necessariamente melhor do que outros índices. Depende do que você deseja investigar. Seu diferencial é procurar diagnosticar vulnerabilidades estruturais da economia municipal por meio de quatro dimensões: concentração produtiva, fragilidade fiscal, baixa sofisticação setorial e exposição externa."+comparison+" Um município pode apresentar bons indicadores de desenvolvimento e ainda depender fortemente de poucas atividades econômicas. O IVEEM ajuda a investigar essa outra questão. Os indicadores são complementares, não concorrentes diretos. Os testes de robustez do IVEEM não demonstram superioridade universal nem garantem capacidade de prever crises. Para defender superioridade em uma finalidade específica, seria necessário definir critérios e realizar uma comparação empírica apropriada. Recomendo escolher o indicador conforme a pergunta de pesquisa e examinar sua metodologia e limitações. 😊",[["Metodologia do IVEEM","#metodologia"],["Transparência científica","#transparencia"],["Perguntas e respostas","#perguntas"]]);
 }
 function owlQuestion(q){
  q=q.replace(/^(?:oi|ola|opa|bom dia|boa tarde|boa noite|boa madrugada)(?: marie)? /,"").replace(/^(?:marie|por favor) /,"").replace(/(?: por favor| marie)$/,"").replace(/\b(?:pq|porq|porque)\b/g,"por que").trim();
  return /\bcoruj(?:a|inha|as|inhas)\b/.test(q)&&(/^(?:(?:uma|a) )?coruj(?:a|inha)$/.test(q)||/\b(?:por que|pra que|para que|simbolo|simboliza|representa|significa|significado|escolh\w*|motivo|mascote|logo|logotipo|icone|sabedoria|conhecimento|identidade visual|voce e|voce tem|marie e|assistente e)\b/.test(q))&&!/\b(?:municipio|cidade|escore|ranking|pib|populacao|exportacao|alimentacao|habitat|especie|predador|ave de rapina)\b/.test(q);
 }
 function owlAnswer(){return result("Boa pergunta! 🦉 A coruja foi escolhida como símbolo da Marie porque, em diferentes tradições culturais, especialmente na tradição ocidental associada à deusa Atena da mitologia grega, ela representa a sabedoria e o conhecimento. Na identidade da assistente, a coruja simboliza também a curiosidade, a observação cuidadosa, o pensamento crítico e a busca pelo aprendizado. Esses valores combinam com a proposta do IVEEM de aproximar o conhecimento científico da sociedade, de maneira gratuita e acessível. A ideia não é que a Marie saiba tudo, mas que incentive as pessoas a fazer perguntas, examinar evidências e reconhecer os limites do que sabemos. Afinal, aprender também é saber questionar! 😊");}
 function answer(raw){
  let q=knowledgeNorm(raw);if(!q)return unknown();
  // A formulação publicada tem prioridade sobre apelidos e intenções genéricas.
  const known=canonical.get(q);
  if(known)return known.source?defenseAnswer(known):repertoireAnswer(known);
  const directPublicFaq=publicFaqExact.get(q);if(directPublicFaq){debateTopic={q:directPublicFaq.question,a:directPublicFaq.answer,objection:"Esta explicação é introdutória. O mecanismo econômico precisa ser confrontado com dados, hipóteses e evidências do caso concreto.",href:"#perguntas"};return result(directPublicFaq.answer,[auditLink(directPublicFaq.id),["Perguntas e respostas","#perguntas"]]);}
  // Conversational courtesy is separate from scientific intent recognition.
  let greeting="";
  const opening=q.match(/^(?:(?:oi|ola|opa|e ai)(?: marie)? )?(bom dia|boa tarde|boa noite|boa madrugada)(?= |$)|^(oi|ola|opa|e ai)(?= |$)/);
  if(opening){q=q.slice(opening[0].length).trim().replace(/^marie(?= |$)/,"").trim();greeting=friendlyGreeting(opening[1]||opening[2],!q);}
  const clockQuestion=q.replace(/^marie /,"").replace(/ por favor$/,"");
  if(/^(?:que horas sao(?: agora)?|que horas e(?: agora)?|qual (?:e )?(?:o )?horario(?: de agora| atual)?|qual (?:e )?a hora(?: agora| atual)?|que dia e hoje|que dia (?:da semana )?e(?: hoje)?|qual (?:e )?(?:a )?data(?: de hoje| atual)?|qual (?:e )?o dia de hoje|qual (?:e )?o dia da semana(?: hoje)?|hoje e que dia|qual (?:e )?(?:a )?data e (?:a )?hora(?: de hoje| atual)?|qual (?:e )?(?:o )?dia e (?:a )?hora(?: de hoje)?)$/.test(clockQuestion)){
   const c=localClock();return result((greeting?greeting+" ":"")+"Hoje é "+c.date+", e são "+c.time+", de acordo com o relógio e o fuso horário do seu dispositivo. 🦉 Qual é a sua dúvida sobre o IVEEM?");
  }
  const social=/^(?:(?:tudo bem|tudo bom|como vai|como voce esta|como esta|como voce vai|tudo certo|tudo tranquilo)(?: e (?:voce|vc))?)$/;
  const welcome="Que bom ter você por aqui! 😊 Qual é a sua dúvida? Estou à disposição para ajudar.";
  if(greeting&&!q)return result(greeting+" "+welcome);
  if(social.test(q))return result((greeting?greeting+" ":"")+"Estou aqui e pronta para ajudar! 😊 E você, tudo bem? Qual é a sua dúvida?");
  if(/^(?:(?:muito |muitissimo )?(?:obrigado|obrigada)|valeu|agradeco|muito grato|muito grata|obg|obrigad[ao] pela ajuda|obrigad[ao] marie|obrigad[ao] pela resposta|valeu marie)(?: mesmo)?$/.test(q))return result((greeting?greeting+" ":"")+"Por nada! 😊 Fico feliz em ajudar. Se surgir outra dúvida, pode contar comigo!");
  if(/^(?:tchau|ate logo|ate mais|ate breve|ate amanha|boa noite e ate mais|falou|nos vemos)(?: marie)?$/.test(q))return result("Até mais! Foi um prazer conversar com você. Volte sempre ao IVEEM! 🦉");
  if(/^(?:quem e voce|qual (?:e )?seu nome|como voce se chama|voce e uma ia|voce e inteligencia artificial|voce e um robo|quem e (?:a )?marie|voce pode me ajudar|pode me ajudar|preciso de ajuda|quero ajuda)$/.test(q))return result((greeting?greeting+" ":"")+"Sou Marie, a assistente virtual gratuita do IVEEM! 🦉 Posso ajudar com dados, conceitos econômicos e a metodologia da pesquisa. Também sou embaixadora digital do projeto e da trajetória profissional de seu autor, Lucas Luft. Funcionamento por regras, sem IA generativa. Qual é a sua dúvida?");
  // Origem do nome da assistente: homenagem histórica, sem romantizar riscos à saúde.
  const nameQuestion=q.replace(/^marie (?=.)/,"").replace(/\b(?:pq|porq|porque)\b/g,"por que").trim();
  if(/^(?:(?:por que|qual (?:e )?(?:a )?razao (?:de|do)|qual (?:e )?(?:o )?motivo (?:de|do)) (?:o )?(?:(?:seu nome|teu nome) (?:e )?marie|voce se chama marie|se chama marie|voce tem esse nome|seu nome(?: e esse)?|nome marie|nome da assistente(?: ser marie)?|escolheram (?:(?:o nome )?marie|esse nome|este nome)|lucas escolheu (?:(?:o nome )?marie|esse nome|este nome)|marie)|(?:qual (?:e )?(?:a )?origem|qual (?:e )?(?:o )?significado|qual (?:e )?(?:a )?historia) (?:do|de) (?:seu nome|nome marie|nome da assistente)|(?:quem (?:foi|e)|me conte sobre|fale sobre) marie curie|curie|marie curie|(?:voce foi|seu nome foi) (?:inspirada|inspirado) em marie curie)$/.test(nameQuestion)){
   return result((greeting?greeting+" ":"")+"Que boa pergunta! 🦉 Meu nome é uma homenagem a Marie Skłodowska-Curie, cientista pioneira no estudo da radioatividade. Ela foi a primeira mulher a receber um Nobel e é a única pessoa a conquistar o prêmio em duas áreas científicas distintas: Física (1903) e Química (1911). Lucas Luft escolheu esse nome pela dedicação, perseverança e rigor científico que marcaram sua trajetória, apesar das dificuldades e renúncias. Marie Curie morreu em 1934 de anemia aplástica, associada à exposição prolongada à radiação durante seu trabalho. Sua história inspira a busca pelo conhecimento e a disposição de dedicar tempo e esforço a objetivos importantes, mas também nos lembra de que a ciência deve preservar a saúde e a segurança das pessoas. A homenagem celebra sua contribuição à humanidade, não o adoecimento como condição para o sucesso.",[["Marie Curie — American Institute of Physics","https://history.aip.org/exhibits/curie/brief/05_campaigns/campaigns_3.html"],["Prêmios Nobel em áreas distintas — IUCr","https://www.iucr.org/what-we-do/awards-and-prizes/nobel-prize/pauling"]]);
  }
  // Retain scientific questions that follow a greeting, without greeting tokens.
  q=q.replace(/^(?:tudo bem|tudo bom|como vai|tudo certo)(?: e (?:voce|vc))?(?= |$)/,"").trim().replace(/^(?:marie|por favor)(?= |$)/,"").trim().replace(/(?: por favor| obrigado| obrigada)$/,"").trim();
  if(!q)return result((greeting?greeting+" ":"Olá! ")+welcome);
  if(memeQuestion(q))return result((greeting?greeting+" ":"")+"Lá ele! 😂 Até a corujinha conhece esse meme. Mas e aí, qual é a sua dúvida sobre o IVEEM? 🦉");
  if(capabilitiesQuestion(q)){const out=capabilitiesAnswer();return greeting?{...out,message:greeting+" "+out.message}:out;}
  if(superiorityQuestion(q)){debateTopic=null;const out=superiorityAnswer(q);return greeting?{...out,message:greeting+" "+out.message}:out;}
  if(owlQuestion(q)){debateTopic=null;const out=owlAnswer();return greeting?{...out,message:greeting+" "+out.message}:out;}
  const follow=debateAnswer(q);if(follow)return follow;
  debateTopic=null;
  const profile=authorAnswer(q);
  const purpose=repertoire.find(r=>r.id==="M164");
  if(purpose&&researchPurpose(q)&&!defenseExact.has(knowledgeNorm(q))&&!repertoireExact.has(knowledgeNorm(q))&&!publicFaqExact.has(q)){
   if(profile?.message===authorProfile.privacy)return profile;
   const response=repertoireAnswer(purpose);
   if(/\b(?:lucas|luft|autor|criador)\b/.test(q)){
    response.message+=" O trabalho nasceu da monografia de Lucas Luft na UEPG. Ao divulgar os dados, o autor busca aproximar a pesquisa da sociedade.";
    response.links.push(...authorLinks);
   }
   return response;
  }
  if(profile)return greeting?{...profile,message:greeting+" "+profile.message}:profile;
  const extra=findRepertoire(q);if(extra)return repertoireAnswer(extra);
  const padded=" "+q+" ";
  // General scientific questions must not fall through to a municipal score query.
  const generalComparison=/\b(?:iveem|esse indice|este indice|o indice)\b/.test(q)&&/\b(?:difer\w*|distingu\w*|compar\w*|versus|vs)\b/.test(q)&&/\b(?:outros? indices|outr[oa]s? indicadore?s?|outro indice|indices compostos|ifdm|firjan|idhm|indices de desenvolvimento)\b/.test(q)&&!/\b(?:19|20)\d{2}\b|\b(?:ranking|escore|escores|valor numerico|calcule|calcular|consulta selecionada)\b/.test(q)&&!names.some(n=>padded.includes(" "+n.n+" ")||padded.includes(" "+n.code+" "));
  const shortAnswer=/\b(?:em poucas palavras|resumidamente|em resumo|brevemente|resuma|resumir|resposta curta|de forma simples)\b/.test(q);
  if(generalComparison&&!/\bifgf\b/.test(q)){
   const entry=defense.find(r=>r.id==="B19");
   if(shortAnswer)return result("O IVEEM é um índice composto que mede vulnerabilidades estruturais da economia municipal em quatro dimensões: concentração produtiva, fragilidade fiscal, baixa sofisticação setorial e exposição externa. Diferentemente de índices como o IDHM e o IFDM, que acompanham aspectos do desenvolvimento humano e socioeconômico, o IVEEM diagnostica fragilidades da estrutura econômica. Os índices são complementares; o IVEEM não prevê crises.",[...(entry?.links||[]),["Metodologia","#metodologia"]]);
   if(entry)return defenseAnswer(entry);
  }
  const definition=/\b(?:o que (?:e|significa)(?: o)? iveem|qual (?:e )?(?:o )?significado (?:do|de) iveem|definicao (?:do|de) iveem|explique (?:o )?iveem|me explique (?:o )?iveem|o que (?:o )?iveem mede|para que serve (?:o )?iveem|como funciona (?:o )?iveem)\b/.test(q);
  if(shortAnswer&&definition&&!/\b(?:19|20)\d{2}\b/.test(q)&&!names.some(n=>padded.includes(" "+n.n+" ")||padded.includes(" "+n.code+" ")))return result("O IVEEM (Índice de Vulnerabilidade Econômica Estrutural Municipal) mede características que podem tornar uma economia municipal mais vulnerável: concentração produtiva, fragilidade fiscal, baixa sofisticação setorial e exposição externa. Vai de 0 a 1; escores maiores indicam maior vulnerabilidade medida, não probabilidade de crise.",[["Metodologia","#metodologia"]]);
  const directDefense=findDefense(q);if(directDefense)return defenseAnswer(directDefense);

  if(/\b(?:firjan|ifdm)\b/.test(q)&&! /\bifgf\b/.test(q)&&/^(?:(?:o que e|o que significa|qual e|explique|indice|o indice|me fale sobre|fale sobre) )?(?:(?:o )?indice )?(?:firjan|ifdm)(?: de desenvolvimento municipal)?$/.test(q)){const entry=defense.find(r=>r.id==="B19");if(entry)return result("O IFDM é o Índice FIRJAN de Desenvolvimento Municipal. Ele acompanha emprego e renda, educação e saúde. É diferente do IVEEM, que diagnostica fragilidades da estrutura econômica. Os dois índices são complementares. 😊",entry.links||[]);}
  if(/\b(?:bc\s*protege|banco central protege|registrato|vazamento (?:de |dos? |meus? )?(?:dados|cpf|cnpj)|(?:dados|cpf|cnpj) (?:vazad\w*|vazou|vazaram)|(?:proteger|bloquear|protecao (?:do|de|da)) (?:meu |minha |o |a )?(?:cpf|cnpj)|(?:abrir|abriram|abertura de) contas? (?:em meu nome|no meu nome|indevid\w*|fraudulent\w*))\b/.test(q))return result("O BC PROTEGE+ é gratuito e permite impedir a abertura de novas contas e a inclusão como titular ou representante nas contas abrangidas pelo serviço enquanto a proteção estiver ativa. Acesse o Meu BC com sua conta gov.br prata ou ouro e verificação em duas etapas. Você pode ativar a proteção mesmo sem vazamento de dados e desativá-la quando precisar abrir uma conta. Para verificar relacionamentos bancários já existentes, consulte o Registrato (relatório CCS). A proteção não elimina dados vazados nem impede todos os golpes. Se houver fraude em andamento, procure imediatamente seu banco. Nunca pague pelo serviço nem compartilhe suas credenciais.",[["BC PROTEGE+ — serviço oficial","https://www.gov.br/pt-br/servicos/proteger-se-com-o-bc-protege"],["Registrato — contas e relacionamentos","https://www.bcb.gov.br/meubc/relatoriocontasrelacionamentos/"],["Orientações de segurança do IVEEM","#protecao-dados-financeiros"]]);
  if(/\b(?:pix|vaquinha|doa\w*|arrecada\w*|golpe\w*|fraude\w*|pagamento\w*|pagar|cobran\w*|transferencia\w*|contribuicao financeira)\b/.test(q)&&(/\b(?:iveem|projeto|marie|site|portal|lucas|autor|voc[eê]|golpe\w*|fraude\w*|vaquinha|doa\w*|arrecada\w*)\b/.test(q)||/^(?:pix|pagamento|posso pagar|tem pix|qual (?:e )?a chave pix|como pagar|e pago|e gratuito)$/.test(q)))return result("O IVEEM é gratuito e não possui vaquinha, campanha de arrecadação ou chave Pix para doações. Se alguém pedir dinheiro em nome do projeto, não pague nem forneça dados pessoais. Confira os canais oficiais ou peça ajuda a uma pessoa de confiança. Se já fez um Pix suspeito, procure imediatamente seu banco, solicite a análise pelo MED e registre boletim de ocorrência; não aguarde resposta do projeto. Lucas Luft pode oferecer orientação educativa geral e indicar os órgãos competentes.",[["Prevenção de golpes e contatos oficiais","#prevencao-golpes"],["Banco Central — golpes e fraudes","https://www.bcb.gov.br/meubc/faqs/p/o-que-fazer-em-caso-de-golpe-fraude-ou-um-crime"],["Registrar BO de estelionato — Polícia Civil do Paraná","https://www.policiacivil.pr.gov.br/servicos/Servicos/BOs/Registrar-Boletim-de-Ocorrencia-de-estelionato-JGoMW930"]]);
  if(/\b(contato|contatos|email|instagram|linkedin|lattes|falar com|autor da pesquisa)\b/.test(q))return result("Claro! Você pode conversar com Lucas Luft pelo e-mail do projeto: iveem.lucasluft@gmail.com. Na seção Contato, também encontrará o Lattes, o LinkedIn e o Instagram dele. Espero que consiga esclarecer sua dúvida!",contacts);
  const mentioned=[];let remaining=padded;
  // Reconhecer primeiro os nomes longos, preservando a posição original para calcular o segundo menos o primeiro.
  for(const n of names){
   const tokens=[" "+n.n+" "," "+n.code+" "];
   const positions=tokens.map(t=>remaining.indexOf(t)).filter(pos=>pos>=0);
   if(!positions.length)continue;
   mentioned.push({...n,position:Math.min(...positions)});
   for(const token of tokens)remaining=remaining.replace(token," ".repeat(token.length));
  }
  mentioned.sort((a,b)=>a.position-b.position);
  const pr=/\b(parana inteiro|todo o parana|estado do parana|media do parana|parana como um todo|panorama estadual|parana)\b/.test(remaining)&&!mentioned.length;
  const explicitYears=[...new Set((raw.match(/\b(?:19|20)\d{2}\b/g)||[]).map(Number))];
  if(explicitYears.some(y=>y<2006||y>2023))return result("Gostaria de poder ajudar com esse período, mas a versão pública possui escores de 2006 a 2023. Não tenho resultados para os anos fora desse intervalo. Que tal consultar um ano disponível?",[["Dados e limitações","#dados"]]);
  if(explicitYears.length>2)return result("Informe um ano ou dois anos que delimitem o período. Para outras comparações, consulte o portal.",[["Explorar o IVEEM","#resultados"]]);
  const aliases={cp:/\b(cp|concentracao produtiva|hhi)\b/,ff:/\b(ff|fragilidade fiscal|autonomia tributaria)\b/,bsof:/\b(bsof|baixa sofisticacao setorial|sofisticacao setorial)\b/,dext:/\b(dext|exposicao externa)\b/,iveem:/\b(iveem|vulnerabilidade)\b/};
  const asked=Object.keys(aliases).filter(k=>aliases[k].test(q));
  const policy=/\b(o que pode melhorar|como melhorar|sugestoes|politicas publicas|possiveis melhorias)\b/.test(q);
  const trend=/\b(melhorou|piorou|evolucao|variacao|mudou|comparar|compare|comparacao)\b/.test(q);
  const conceptual=(definition||/\b(?:o que (?:e|sao|significa)|qual (?:e a )?definicao|como (?:se )?calcula|explique|qual o significado)\b/.test(q))&&!explicitYears.length&&!mentioned.length&&!pr&&!q.includes("consulta selecionada");
  if(definition&&conceptual&&!/\b(?:difer\w*|compar\w*|versus|vs|pobreza|qualidade de vida|preve|previsao|calcula\w*)\b/.test(q)&&asked.length===1&&asked[0]==="iveem")return result("O IVEEM (Índice de Vulnerabilidade Econômica Estrutural Municipal) mede quatro características da economia municipal: concentração produtiva, fragilidade fiscal, baixa sofisticação setorial e exposição externa. Os quatro escores de 0 a 1 recebem peso igual de 25%. Quanto maior o resultado, maior a vulnerabilidade estrutural medida. Não é uma previsão de crise.",[["Metodologia","#metodologia"]]);
  const found=findFAQ(q);
  if(!explicitYears.length&&!mentioned.length&&!pr&&!q.includes("consulta selecionada")){const advanced=findDefense(q,true);if(advanced)return defenseAnswer(advanced);}

  if(conceptual&&found)return result(found.answer,[auditLink(found.id),["Perguntas e respostas","#perguntas"]]);
  if(conceptual&&asked.length===1){const k=asked[0],d=focusDescriptions[k];return result(d.title+". "+d.direction+" "+d.limit+(k==="iveem"?" IVEEM = (CP + FF + BSOF + DEXT) / 4.":""),[["Metodologia","#metodologia-"+(k==="iveem"?"agregacao":k)]]);}
  const context=/\b(consulta selecionada|minha consulta|municipio selecionado|cidade selecionada|periodo selecionado|meu municipio|minha cidade)\b/.test(q)||(!conceptual&&(explicitYears.length>0||/\b(?:escores?|valor(?:es)?|qual (?:e )?o iveem|quanto (?:e|foi)|consulte|consultar|mostre|resultados|melhorou|piorou|evolucao)\b/.test(q)));
  if(!mentioned.length&&!pr&&!context&&asked.length>0&&!conceptual&&!found)return result("Posso ajudar com a metodologia ou com os escores de um município. 😊 Você quer entender um conceito do IVEEM ou consultar resultados de uma cidade? Se for uma dúvida conceitual, pode reformulá-la sem indicar município.",[["Metodologia","#metodologia"],["Perguntas e respostas","#perguntas"]]);
  // Never substitute the currently selected municipality for an unidentified place.
  const explicitContext=/\b(consulta selecionada|minha consulta|municipio selecionado|cidade selecionada|periodo selecionado|meu municipio|minha cidade)\b/.test(q);
  if(!pr&&!explicitContext&&explicitYears.length&&mentioned.length<2){
   const geographicRest=remaining.replace(/\b(?:19|20)\d{2}\b/g," ").replace(/\b(?:iveem|cp|ff|bsof|dext|hhi|vulnerabilidade|concentracao|produtiva|fragilidade|fiscal|baixa|sofisticacao|setorial|exposicao|externa|autonomia|tributaria|qual|quais|como|esta|sao|foi|os|as|o|a|de|da|do|dos|das|em|entre|e|ate|no|na|nos|nas|municipio|municipios|cidade|cidades|consulta|dados|resultados|escore|escores|pontuacao|pontuacoes|ibge|pr|parana|sem|indicadores|indices|indice|valor|valores|economicos|economica|economico|mostre|ver|consultar|quero|saber|me|diga|dizer|pode|por|favor|compare|comparar|comparacao|melhorou|piorou|evolucao|variacao|mudou|melhorar|sugestoes|politicas|publicas|possiveis|melhorias|ano|anos|periodo|durante|versus|vs|para|com|que|quanto|qualquer|tem|teve|ser|e|historico|serie|todo|inteiro|completa)\b/g," ").trim();
   if(geographicRest&&(!mentioned.length||(asked.length&&!policy&&!trend)||/\b(compare|comparar|comparacao|versus|vs)\b/.test(q)))return result("Quero ter certeza de que vou consultar o município correto. 😊 Não identifiquei com segurança todos os termos da sua pergunta. Pode confirmar o nome do município ou reformular a pergunta? Não vou usar outro município no lugar.",[["Escolher município","#resultados"]]);
  }
  const hasTerritory=mentioned.length||pr||context;
  if(!hasTerritory)return found?result(found.answer,[auditLink(found.id),["Perguntas e respostas","#perguntas"]]):unknown();
  if(!mentioned.length&&!pr&&!context)return unknown();
  if(!mentioned.length&&!pr&&context&&(!explicitContext||(!isPR()&&!catalog.has(city.value))))return result("Com prazer! Para eu consultar os dados corretos, você pode me informar o nome do município ou selecioná-lo nos filtros?",[["Escolher município","#resultados"]]);
  if(/\b(por que|causa|causou|culpa|previsao|prever|prefeito|partido|populacao|pib|salario|desemprego|ranking|melhor cidade|pior cidade|maior municipio|menor municipio|quantos empregos|quantos habitantes)\b/.test(q)&&!policy)return unknown();
  if(!state.released||state.mode!=="public")return result("Os dados públicos verificados ainda não estão disponíveis nesta sessão. Não posso informar escores sem verificá-los.",[["Dados publicados","#dados"]]);
  const usePR=pr||(!mentioned.length&&isPR()),targets=mentioned.length?mentioned:usePR?[{code:null,name:"Paraná (média municipal)"}]:[{code:city.value,name:catalog.get(city.value)}];
  if(targets.length>2)return result("Posso comparar até dois municípios por vez.",[["Comparador","#comparador"]]);
  let a,b;if(explicitYears.length){a=explicitYears[0];b=explicitYears.at(-1);}else if(/\b(todo o periodo|periodo inteiro|serie completa)\b/.test(q)){a=2006;b=2023;}else if(selectedPeriod()){a=Number(first.value);b=Number(last.value);}else return result("Claro! Qual ano ou período você gostaria de analisar? Pode ser um único ano, como 2023, ou um intervalo, como 2006 a 2023.",[["Escolher período","#resultados"]]);
  if(a>b)return result("Parece que os anos ficaram invertidos. O ano inicial não pode ser maior que o ano final. Pode me informar o período novamente?");
  if(targets.length===2&&a!==b)return result("Para comparar dois municípios, informe um único ano de referência.",[["Comparador","#comparador"]]);
  const residue=remaining.replace(/\b(?:19|20)\d{2}\b/g," ").replace(/\b(parana|estado|inteiro|todo|periodo|serie|completa|como|esta|qual|quais|sao|foi|os|as|o|a|de|da|do|em|entre|e|ate|no|na|municipio|cidade|consulta|selecionada|selecionado|minha|dados|resultados|escores|indicadores|indices|indice|valor|valores|economicos|economica|economico|mostre|ver|consultar|quero|saber)\b/g," ").trim();if(!asked.length&&!policy&&!trend&&residue)return unknown();
  return scoreAnswer(targets,asked,a,b,policy,trend);
 }
 // Reuse the same data, precision, coverage notes and comparisons in every
 // language. Translate the individual statements before inserting proper names.
 function scoreAnswer(targets,asked,a,b,policy=false,trend=false){
  const tr=localize,source=!window.IVEEM_LANGUAGE||window.IVEEM_LANGUAGE.locale==="pt-BR";
  const usePR=!targets[0].code;
  const keys=asked.length?asked:["iveem","cp","ff","bsof","dext"];
  const lines=[],warnings=new Set();
  const value=(t,k,y)=>t.code?get(t.code,y)?.[k]:prAnnual(k,y).mean;
  const points=n=>source?fmt(n)+" ponto.":tr(fmt(n)+" ponto do índice.");
  for(const t of targets){
   lines.push((t.code?t.name:tr(t.name))+" · "+(a===b?a:a+"–"+b));
   if(policy){
    const klist=asked.length?asked.filter(k=>k!=="iveem"):["cp","ff","bsof","dext"];
    if(!klist.length)lines.push(tr("Examine os quatro subíndices para orientar possibilidades de atuação."));
    for(const k of klist){
     const d=policyOptions[k],v=value(t,k,b),title=tr(focusDescriptions[k].title);
     if(!Number.isFinite(v)){lines.push(title+": "+tr("dados insuficientes; investigue a cobertura."));continue;}
     lines.push(title+" ("+fmt(v)+"): "+d.actions.map(tr).join(" ")+" "+tr("Cuidado: "+d.caution));
    }
    lines.push(tr("São possibilidades de investigação, não políticas com eficácia causal demonstrada neste município. Confirme o diagnóstico atual."));
   }else for(const k of keys){
    const d=focusDescriptions[k],x=value(t,k,a),y=value(t,k,b);
    const title=tr(d.title)+": ";
    if(a===b){
     if(!Number.isFinite(y)){
      lines.push(title+(source?"indisponível; ausência não é zero.":tr("indisponível")+". "+tr("Ausência não é zero.")));
     }else{
      const context=t.code?". "+tr(d.reading(y)):" ("+tr("média de "+prAnnual(k,b).n+" municípios com escore disponível")+").";
      lines.push(title+fmt(y)+context);
     }
    }else{
     const vals=years.filter(n=>n>=a&&n<=b).map(n=>value(t,k,n)).filter(Number.isFinite);
     const direction=changeDirection(x,y);
     let line=title+fmt(x)+" → "+fmt(y)+". ";
     if(direction==="unknown")line+=tr("Comparação indisponível")+".";
     else{
      const change={improved:tr("Redução da vulnerabilidade medida."),worsened:tr("Aumento da vulnerabilidade medida."),
       equal:tr("Sem mudança")+".",tiny:source?"Diferença inferior a 0,0001 ponto.":tr("Diferença inferior a 0,0001")+"."};
      line+=(source?"Diferença: "+points(y-x):tr("Diferença entre os extremos: "+fmt(y-x)+" ponto do índice."))+" "+change[direction];
     }
     if(vals.length){
      const count=source?vals.length+"/"+(b-a+1)+" anos":tr(vals.length+" de "+(b-a+1)+" anos com escore disponível.").replace(/[.。।۔]$/u,"");
      line+=" "+tr("Média dos anos disponíveis")+": "+fmt(vals.reduce((u,v)=>u+v,0)/vals.length)+" ("+count+").";
     }
     lines.push(line);
    }
   }
   for(const note of (t.code?notices(t.code,a,b,keys):prAlerts(a,b,keys)))warnings.add(tr(note));
  }
  if(targets.length===2&&!policy)for(const k of keys){
   const x=value(targets[0],k,a),y=value(targets[1],k,a);
   const delta=Number.isFinite(x)&&Number.isFinite(y)?points(y-x):tr("indisponível")+".";
   lines.push(tr(focusDescriptions[k].title)+" — "+tr("diferença "+targets[1].name+" menos "+targets[0].name+": "+delta));
  }
  if(usePR)lines.push(tr("A média municipal não ponderada não é um IVEEM calculado a partir dos insumos estaduais agregados."));
  if(a!==b)lines.push(tr("A comparação entre pontas não demonstra tendência contínua nem causalidade."));
  if(a===b&&trend)lines.push(source?"Um único ano não permite avaliar melhora ou piora temporal.":tr("Um único ano não permite avaliar evolução."));
  if(warnings.size)lines.push(tr("Atenção:")+" "+[...warnings].join(" "));
  lines.push(tr("Fonte: base pública do IVEEM. Escores não são probabilidades de crise."));
  const href=targets.length===2?"#comparador":"?"+(usePR?"escopo=parana":"municipio="+targets[0].code)+"&inicio="+a+"&fim="+b+(policy?"#policy-suggestions":"#resultados");
  const label=policy?"Possibilidades de ação no portal":targets.length===2?"Abrir comparador":"Consultar resultados no portal";
  return {localized:true,...result(lines.join("\n\n"),[[tr(label),href],[tr("Metodologia"),"#metodologia"]])};
 }
 function clarifyOrAnswer(raw,depth=0){
  // Reconhecer perguntas biográficas antes da correção de nomes de municípios.
  if(owlQuestion(knowledgeNorm(raw))||superiorityQuestion(knowledgeNorm(raw))||memeQuestion(knowledgeNorm(raw))||capabilitiesQuestion(knowledgeNorm(raw))||authorAnswer(knowledgeNorm(raw))||findRepertoire(raw)||debateIntent(cleanRepertoireQuery(raw))||(debateTopic&&specificObjection(cleanRepertoireQuery(raw))))return answer(raw);
  const suggestion=depth<3?spellingSuggestion(raw):null;
  if(!suggestion)return answer(raw);
  pendingClarification={...suggestion,depth};
  if(suggestion.choices.length===1){const c=suggestion.choices[0];return {...result("Só para eu entender certinho: quando você escreveu “"+suggestion.original+"”, estava se referindo a "+c.label+"? 😊"),choices:[["Sim","Sim"],["Não","Não"]]};}
  return {...result("Encontrei mais de uma possibilidade para “"+suggestion.original+"”. Qual delas você quis dizer?"),choices:[...suggestion.choices.map((c,i)=>[c.label,String(i+1)]),["Nenhuma","Nenhuma"]]};
 }
 function resolveInput(raw){
  const pending=pendingClarification;pendingClarification=null;
  if(pending){
   const q=norm(raw);
   if(/^(nao|nenhuma|nao e isso|nao obrigado|nao obrigada)$/.test(q))return result("Sem problema! 😊 Pode escrever a pergunta novamente, com o termo ou município que você quis dizer?");
   const positive=/^(sim|isso|isso mesmo|exatamente|correto|correta|sim por favor|sim e isso|pode ser)$/.test(q);
   const idx=/^[1-5]$/.test(q)?Number(q)-1:pending.choices.findIndex(c=>norm(c.label)===q);
   if(pending.choices.length===1&&positive)return clarifyOrAnswer(pending.choices[0].corrected,pending.depth+1);
   if(idx>=0&&idx<pending.choices.length)return clarifyOrAnswer(pending.choices[idx].corrected,pending.depth+1);
   if(positive)return {...result("Qual das opções você quis dizer? Escolha uma delas ou escreva novamente a pergunta."),choices:[...pending.choices.map((c,i)=>[c.label,String(i+1)]),["Nenhuma","Nenhuma"]],reopen:pending};
   // A new question cancels the old clarification; do not reuse its context.
  }
  return clarifyOrAnswer(raw);
 }

 function localEntries(locale){
  const lang=window.IVEEM_LANGUAGE,m=window.IVEEM_MARIE_MATCHER,tr=s=>lang.translateText(s,locale),rows=[];
  for(const r of faq){const first=r.answer.split("\n")[0],q=tr(r.question),a=tr(first);if(a===first&&locale!=="pt-PT")continue;rows.push({id:r.id,q,a,phrases:[q,r.question],href:"/perguntas/"});}
  for(const r of [...repertoire,...defense]){const rec=m.record(r.id,locale);if(rec)rows.push({id:r.id,...rec,phrases:[rec.q,r.q,...r.aliases,...r.aliases.map(tr)],href:r.href||"#metodologia"});else{const q=tr(r.q),a=tr(r.a);if(q===r.q||a===r.a)continue;const ob=r.objection?tr(r.objection):"";rows.push({id:r.id,q,a,objection:ob===r.objection?"":ob,phrases:[q,r.q,...r.aliases,...r.aliases.map(tr)],href:r.href||"#metodologia"});}}
  return rows;
 }
 // Offline score questions require an explicit territory and year. Reject
 // unrecognised words so an unknown place cannot become the selected city.
 const queryWords={
  pt:"qual foi e o a os as de da do dos das em no na para entre ate compare comparar pontuacao pontuacoes valor valores escore escores municipio municipios",
  en:"what was is are were the in of for from to between and score scores compare show me municipality municipalities",
  es:"cual fue es el la de del para en entre a y puntuacion puntuaciones municipio municipios comparar compara",
  fr:"quel quelle est etait le la l de du d en pour entre a et score scores commune communes comparer comparez",
  id:"berapa nilai skor di tahun pada untuk dari hingga dan antara bandingkan munisipalitas",
  hi:"का की के में और से तक स्कोर क्या था है वर्ष तुलना करें",
  ar:"ما هي هو كان كانت درجة درجات في عام سنة لعام بين من إلى و مقارنة قارن",
  ur:"کا کے کی میں اور سے تک اسکور کیا تھا ہے سال موازنہ کریں",
  bn:"এর ও এবং থেকে পর্যন্ত স্কোর কত ছিল সালে সালের তুলনা করুন",
  zh:"年 的 在 得分 是 多少 查询 比较 和 与 到 至"
 };
 function localScoreQuery(raw,locale){
  if(raw.length>300)return null;
  const lang=locale.split("-")[0];
  // Use the same Latin spelling as the IBGE catalogue. Keep other scripts:
  // the Portuguese keyword normalizer alone would silently discard them.
  const normalizeQuery=s=>s.normalize("NFKC").toLowerCase().replace(/\p{Script=Latin}+/gu,norm)
   .replace(/[٠-٩۰-۹०-९০-৯]/gu,d=>{
    const code=d.codePointAt(0);
    return String(code-[0x660,0x6f0,0x966,0x9e6].find(zero=>code>=zero&&code<zero+10));
   })
   .replace(/\p{Script=Han}+/gu,m=>" "+m+" ").replace(/[\p{P}\s–−]+/gu," ").trim();
  let text=normalizeQuery(raw);
  if(!/(?:^| )(?:19|20)\d\d(?: |$)/.test(text))return null;
  const targets=[];
  text=" "+text+" ";
  for(const n of names){
   const match=[" "+n.n+" "," "+n.code+" "].find(v=>text.includes(v));
   if(!match)continue;
   targets.push({...n,index:text.indexOf(match)});
   text=text.replace(match," ".repeat(match.length));
  }
  targets.sort((a,b)=>a.index-b.index);
  if(!targets.length&&text.includes(" parana ")){
   targets.push({code:null,name:"Paraná (média municipal)"});
   text=text.replace(" parana "," ");
  }
  if(!targets.length||targets.length>2)return null;
  // Accept the same translated labels that appear in the indicator legend.
  for(const [key,title] of Object.entries(chartTermNames)){
   const label=normalizeQuery(localize(title));
   text=lang==="zh"?text.replace(label," "+key+" "):text.replace(" "+label+" "," "+key+" ");
  }
  const words=new Set((queryWords[lang]||"").split(" "));
  const asked=new Set(),dates=[];
  for(const token of text.trim().split(/\s+/u)){
   if(/^(?:19|20)\d\d$/.test(token))dates.push(Number(token));
   else if(Object.hasOwn(focusDescriptions,token))asked.add(token);
   else if(!words.has(token)&&token!=="vs"&&token!=="ibge"&&!(lang==="zh"&&/^(?:年|的|在|得分|是|多少|查询|比较|和|与|到|至)+$/u.test(token)))return null;
  }
  if(!dates.length||dates.length>2)return null;
  const a=dates[0],b=dates.at(-1);
  if(dates.some(y=>!years.includes(y)))return result(localize("Escolha um ano entre 2006 e 2023."));
  if(a>b)return result(localize("O ano inicial não pode ser maior que o ano final."));
  if(targets.length>1&&a!==b)return result(localize("Para comparar dois municípios, informe um único ano de referência."));
  if(!state.released||state.mode!=="public")return result(localize("Resultados científicos indisponíveis neste ambiente."));
  return scoreAnswer(targets,[...asked],a,b);
 }
 function tryLocal(raw,display=raw){
  const locale=window.IVEEM_LANGUAGE?.locale,m=window.IVEEM_MARIE_MATCHER;if(!locale||locale==="pt-BR"||!m)return false;const c=m.copy(locale);if(!c)return false;
  const q=m.norm(raw,locale),eq=terms=>terms.some(t=>m.norm(t,locale)===q);
  const begin=()=>{languageTicket++;finishTyping();pendingClarification=null;debateTopic=null;for(const b of log.querySelectorAll(".assistant-choices button"))b.disabled=true;message("user",display);input.value="";};
  const reply=e=>{localDebate=e;localChoices.clear();message("bot",e.a+(e.source?"\n\n"+e.source:""),[auditLink(e.id),[c.docs,e.href],[c.faq,"/perguntas/"]]);};
  if(localChoices.has(raw)){const e=localChoices.get(raw);begin();reply(e);return true;}
  if(eq(c.greet)||eq(c.thanks)){begin();localChoices.clear();message("bot",eq(c.greet)?c.hello:c.welcome);return true;}
  if(eq(c.debate)&&localDebate){const e=localDebate;begin();localChoices.clear();message("bot",e.objection||c.caution,[[c.docs,e.href]]);return true;}
  const entries=localEntries(locale);
  const exact=entries.find(e=>m.norm(e.q,locale)===q);
  if(exact){begin();reply(exact);return true;}
  const hit=m.match(raw,entries,locale);
  if(hit.kind==="exact"){begin();reply(hit.entry);return true;}
  if(researchPurpose(raw,locale)){const e=localEntries(locale).find(r=>r.id==="M164");if(e){begin();reply(e);return true;}}
  const scores=localScoreQuery(raw,locale);
  if(scores){begin();localChoices.clear();localDebate=null;message("bot",scores.message,scores.links);return true;}
  if(hit.kind==="suggest"){begin();localChoices=new Map(hit.entries.map(e=>["__marie_local_"+e.id,e]));message("bot",c.suggest,[],hit.entries.map(e=>[e.q,"__marie_local_"+e.id]));return true;}
  localChoices.clear();localDebate=null;return false;
 }
 function send(text,display=text){const raw=String(text).trim().slice(0,300);if(!raw)return;if(tryLocal(raw,String(display).trim().slice(0,300)))return;finishTyping();for(const b of log.querySelectorAll(".assistant-choices button"))b.disabled=true;message("user",String(display).trim().slice(0,300));input.value="";let out;try{out=resolveInput(raw);if(out.reopen)pendingClarification=out.reopen;}catch(e){pendingClarification=null;out=unknown();}const language=window.IVEEM_LANGUAGE;
 if(out.localized||!language||language.locale==="pt-BR"||language.locale==="pt-PT"){message("bot",out.message,out.links,out.choices);return;}
 const ticket=++languageTicket,locale=language.locale,copy=window.IVEEM_MARIE_MATCHER?.copy(locale);
 const fallbackText="Ainda não consigo interpretar todas as perguntas neste idioma. Escolha uma das perguntas frequentes disponíveis na sua língua ou escreva em português. Nenhuma pergunta é enviada a um serviço externo.";
 const tr=s=>language.translateText(s,locale);
 const fallback=()=>{pendingClarification=null;debateTopic=null;message("bot",tr(fallbackText),[[copy?.faq||"FAQ","/perguntas/"]]);};
 const stable=()=>ticket===languageTicket&&language.locale===locale&&!panel.hidden;
 const parts=out.message.split("\n"),direct=tr(out.message);
 const nativeParts=parts.map(s=>s.trim()?tr(s):s);
 const complete=direct!==out.message||parts.every((s,i)=>!s.trim()||nativeParts[i]!==s);
 if(complete){message("bot",direct!==out.message?direct:nativeParts.join("\n"),(out.links||[]).map(([s,h])=>[tr(s)===s?(copy?.docs||s):tr(s),h]),(out.choices||[]).map(([s,v])=>[tr(s),v]));return;}
 if(!language.active||typeof language.fromPortuguese!=="function"){fallback();return;}
 // Translation remains on the device. Reject altered scientific identifiers and numeric values.
 void (async()=>{try{
  const content=await language.fromPortuguese(out.message);
  if(!stable())return;if(!content){fallback();return;}
  const links=await Promise.all((out.links||[]).map(async([label,href])=>[await language.fromPortuguese(label)||copy?.docs||label,href]));
  const choices=await Promise.all((out.choices||[]).map(async([label,value])=>[await language.fromPortuguese(label),value]));
  if(!stable())return;
  if(choices.some(([label])=>!label)){fallback();return;}
  message("bot",content,links,choices);
 }catch{if(stable())fallback();}})();
 }
 launch.addEventListener("click",()=>setOpen(true));$("assistant-close").addEventListener("click",()=>setOpen(false));$("assistant-reset").addEventListener("click",()=>{reset();input.focus();});$("assistant-privacy").addEventListener("click",()=>showPrivacy($("assistant-disclaimer").hidden));$("assistant-form").addEventListener("submit",async e=>{e.preventDefault();const raw=input.value.trim();if(!raw)return;if(tryLocal(raw,raw))return;const language=window.IVEEM_LANGUAGE;if(language?.locale&&language.locale!=="pt-BR"&&language.translateText){const localNorm=s=>String(s).normalize("NFKC").toLocaleLowerCase(language.locale).replace(/[\p{P}\p{S}]+/gu," ").replace(/\s+/g," ").trim();const q=localNorm(raw);const found=faq.filter(r=>{const translated=language.translateText(r.question);return (translated!==r.question||language.locale==="pt-PT")&&localNorm(translated)===q;});if(found.length===1){const r=found[0],paragraphs=r.answer.split("\n"),primaryAnswer=language.translateText(paragraphs[0]);if(primaryAnswer!==paragraphs[0]||language.locale==="pt-PT"){finishTyping();pendingClarification=null;debateTopic=null;for(const b of log.querySelectorAll(".assistant-choices button"))b.disabled=true;message("user",raw);input.value="";message("bot",primaryAnswer+(paragraphs.length>1?"\n\n"+paragraphs.slice(1).join("\n"):""),[[language.translateText("Perguntas frequentes"),"/perguntas/"],[language.translateText("Metodologia e limitações"),"/metodologia/"]]);return;}}if(!language.active&&language.locale!=="pt-PT"){const pt=knowledgeNorm(raw);if(publicFaqExact.has(pt)||repertoireExact.has(pt)||defenseExact.has(pt)){send(raw);return;}finishTyping();pendingClarification=null;debateTopic=null;message("user",raw);input.value="";message("bot",language.translateText("Ainda não consigo interpretar todas as perguntas neste idioma. Escolha uma das perguntas frequentes disponíveis na sua língua ou escreva em português. Nenhuma pergunta é enviada a um serviço externo."),[[language.translateText("Perguntas frequentes"),"/perguntas/"]]);return;}}if(!language?.active||language.current==="pt"){send(raw);return;}const ticket=++languageTicket,selectedLanguage=language.current,button=$("assistant-form").querySelector('button[type="submit"]');if(button?.disabled)return;if(button)button.disabled=true;try{const translated=await language.toPortuguese(raw);if(ticket!==languageTicket||panel.hidden||input.value.trim()!==raw||language.current!==selectedLanguage)return;send(translated,raw);}catch{if(ticket===languageTicket&&!panel.hidden)message("bot","Não consegui traduzir a pergunta no dispositivo. Tente novamente ou escreva em português.");}finally{if(button)button.disabled=false;}});for(const b of panel.querySelectorAll("[data-assistant-prompt]"))b.addEventListener("click",()=>send(b.dataset.assistantPrompt,b.textContent));panel.addEventListener("keydown",e=>{if(e.key==="Escape"){e.preventDefault();e.stopPropagation();setOpen(false);}});document.addEventListener("iveem:languagechange",()=>{
  // Refresh only the initial greeting, preserving questions, history and drafts.
  if(log.childElementCount===1&&log.firstElementChild.classList.contains("bot")){
   const draft=input.value;reset();input.value=draft;
  }
  localDebate=null;localChoices.clear();languageTicket++;for(const b of log.querySelectorAll(".assistant-choices button"))b.disabled=true;});window.addEventListener("pagehide",()=>{showPrivacy(false);privacySeen=false;reset();setOpen(false,false);});showPrivacy(false);reset();
}
function show(){if(!hasConsulta)return;linkAnalyses();renderMunicipalLinks();const a=Number(first.value),b=Number(last.value),invalidPeriod=Boolean(first.value&&last.value&&a>b),code=city.value,valid=catalog.has(code)&&selectedPeriod();const periodError=$("period-error");if(periodError){periodError.hidden=!invalidPeriod;for(const field of [first,last]){field.setAttribute("aria-invalid",String(invalidPeriod));if(invalidPeriod)field.setAttribute("aria-describedby","period-error");else field.removeAttribute("aria-describedby");}$("consulta-status").hidden=invalidPeriod;}const pr=isPR();if($("state-results")){$("municipal-results").hidden=pr;$("state-results").hidden=!pr;$("municipal-search-field").hidden=pr;$("municipal-city-field").hidden=pr;$("territory-fields").classList.toggle("state-mode",pr);}
if(pr){for(const el of document.querySelectorAll("#home-map .map-shape"))el.classList.remove("selected");const hover=$("home-map-hover");if(hover)hover.textContent="Paraná inteiro selecionado. Clique em uma cidade para consultar o município.";renderPR(a,b);updateExportControls();return;}
$("export-selection").textContent="Baixar série completa do município (CSV)";$("export-description").textContent="O CSV contém os quatro subíndices e o IVEEM oficial para o município e período escolhidos, mesmo quando a visualização está filtrada.";
const rows=valid?years.filter(y=>y>=a&&y<=b).map(y=>get(code,y)||{ano:y}):[];
$("map-selection").textContent=catalog.get(code)||"Nenhum município selecionado";if(valid)$("consulta-status").textContent=catalog.get(code)+" · IBGE "+code+" · "+a+"–"+b+(state.released?(state.mode==="local"?". Revisão local, não publicada.":""):" · "+reason());else if(first.value&&last.value&&a>b)$("consulta-status").textContent="O ano inicial não pode ser maior que o ano final.";else $("consulta-status").textContent=city.disabled?"Nenhum município encontrado para essa busca.":code?catalog.get(code)+" · Escolha o ano inicial e final.":"Escolha um município e o período para começar.";
for(const el of document.querySelectorAll("#result-map .map-shape, #home-map .map-shape"))el.classList.toggle("selected",el.dataset.code===code);
mapMessage("home-map",null);mapMessage("result-map",null);const selection=state.released?rows:[];paintNotice("selection-alert",valid?[...(!state.released?[reason()+" Os avisos seguintes descrevem limitações conhecidas da pesquisa."]:[]),...notices(code,a,b,readingKeys())]:[]);const flagged=new Set(rows.map((r,i)=>rowFlag(code,r)?i:-1).filter(i=>i>=0));if(!valid){empty("dim-plot","Escolha um município e o período para visualizar os gráficos.");empty("aggregate-plot","Escolha um município e o período para visualizar o IVEEM.");}else{chart("dim-plot",selection,chartSeries(),"Indicadores selecionados por ano",completeScale(chosenDims(),"full-scale"));chart("aggregate-plot",selection,showAggregate()?[["iveem","IVEEM","#374151","20 6 3 6 3 6"]]:[],"IVEEM por ano");}
renderDimensionLayout(valid,a,b,rows);renderQuickVerdict({valid,a,b,keys:readingKeys(),territory:catalog.get(code),read:(k,y)=>get(code,y)?.[k]});const status=r=>{const base=!state.released?(state.error?"Falha de carregamento":"Dados indisponíveis"):(!Number.isFinite(r.iveem)?"Incompleto":"Disponível");const tags=[];if(expectedMissing.has(code+"/"+r.ano))tags.push("CNAE incompleta; IVEEM ausente");if(fiscalCases.has(catalog.get(code)+"/"+r.ano))tags.push("Ressalva fiscal");if(r.ano===2018)tags.push("Mudança de classificação fiscal de 2018");if(r.ano>=2022)tags.push("Atenção à RAIS/eSocial");if(Array.isArray(r.flags))tags.push(...r.flags.map(f=>flagLabels[f]||f));return base+(tags.length?" · Atenção: "+[...new Set(tags)].join("; "):"");};
table("annual-table",rows.length?rows.map(r=>[r.ano,...dims.map(d=>fmt(r[d[0]])),status(r)]):[["—","—","—","—","—","Selecione município e período"]],flagged);
table("aggregate-table",rows.length?rows.map(r=>[r.ano,fmt(r.iveem),status(r)]):[["—","—","Selecione município e período"]],flagged);
const focalControl=$("focal-year");focalControl.disabled=!valid;for(const o of focalControl.options)o.disabled=valid&&(Number(o.value)<a||Number(o.value)>b);if(valid&&(Number(focalControl.value)<a||Number(focalControl.value)>b||!focalControl.value))focalControl.value=String(b);const focalYear=Number(focalControl.value);const focal=valid&&focalYear>=a&&focalYear<=b?get(code,focalYear):null;for(const [k] of dims){const v=focal?.[k];$("detail-"+k).textContent=!valid?"Selecione município e período.":!state.released?reason():!Number.isFinite(v)?"Escore indisponível em "+focalYear+". Ausência não equivale a zero.":"Escore de "+focalYear+": "+fmt(v)+". "+focusDescriptions[k].reading(v);}
if(!$("temporal-comparison")){const sa=Number($("sector-a").value),sb=Number($("sector-b").value);$("sector-note").textContent=sa===sb?"Escolha dois anos distintos.":"Comparação de "+sa+" × "+sb+": base setorial não liberada."; }
renderPublicExtras(code,a,b,focalYear,focal,valid);const good=selection.filter(r=>Number.isFinite(r.iveem));$("interpretation").textContent=!showAggregate()?(valid&&chosenDims().length?"A consulta apresenta apenas "+chosenDims().map(d=>d[1]).join(", ")+". Consulte a interpretação acima. As dimensões mantêm seus escores originais; não foi calculado um índice parcial.":"Escolha indicadores e período para a leitura orientada."):!code?"Selecione um município.":!state.released?reason():!valid?"Escolha um período válido.":!good.length?"Não há IVEEM calculável no período selecionado.":good.length===1?catalog.get(code)+", "+good[0].ano+": IVEEM "+fmt(good[0].iveem)+". É a média das quatro dimensões; consulte a interpretação detalhada acima. Não representa chance de crise.":catalog.get(code)+": "+good[0].ano+" ("+fmt(good[0].iveem)+") a "+good[good.length-1].ano+" ("+fmt(good[good.length-1].iveem)+"). Comparação descritiva, sem inferência causal.";renderLocalDetails();updateExportControls();}
const comparisonDescriptions={
 cp:{title:"Concentração produtiva (CP)",meaning:"Mede quanto o emprego formal elegível se concentra em poucas divisões CNAE (HHI reescalado).",higher:"tem emprego formal mais concentrado segundo o HHI",lower:"tem emprego formal mais distribuído entre divisões",why:"A diferença resulta da distribuição dos vínculos entre atividades. Especialização pode também gerar produtividade e economias de aglomeração; o índice não identifica sozinho os setores responsáveis."},
 ff:{title:"Fragilidade fiscal (FF)",meaning:"Mede a parcela das receitas correntes que não corresponde à receita tributária própria: FF = 1 − RT/RC.",higher:"apresenta menor autonomia tributária relativa, segundo a razão RT/RC",lower:"apresenta maior autonomia tributária relativa, segundo a razão RT/RC",why:"A diferença decorre da composição das receitas consideradas na pesquisa. Transferências podem estabilizar as finanças; FF não é indicador direto de dívida, insolvência ou qualidade da gestão."},
 bsof:{title:"Baixa sofisticação setorial (BSOF)",meaning:"Mede a proporção do emprego formal elegível fora das 22 divisões classificadas como sofisticadas pela pesquisa.",higher:"tem menor participação do emprego formal nas divisões classificadas como sofisticadas",lower:"tem maior participação do emprego formal nas divisões classificadas como sofisticadas",why:"A diferença reflete a composição setorial do emprego e a taxonomia adotada. Não mede diretamente inovação, produtividade, escolaridade ou complexidade econômica (ECI)."},
 dext:{title:"Exposição externa (DEXT)",meaning:"Combina a intensidade de exportações em relação ao VAF e a participação do emprego em divisões externamente expostas, ambos normalizados no painel completo.",higher:"apresenta maior exposição externa medida pela combinação dos dois componentes",lower:"apresenta menor exposição externa medida pela combinação dos dois componentes",why:"A diferença pode vir de um ou dos dois componentes. Exportar também pode gerar renda, produtividade e diversificação de mercados; exposição não significa necessariamente fragilidade realizada."}
};
function comparisonDifference(n){return Number.isFinite(n)?fmt(n===0?0:n):"—";}
function renderComparisonReading(a,b,y,ra,rb,ok){
 const root=$("compare-reading");if(!root)return;root.replaceChildren();
 const append=(parent,tag,value,cls)=>{const e=document.createElement(tag);if(cls)e.className=cls;e.textContent=value;parent.append(e);return e;};
 if(!ok||!state.released){append(root,"p",!ok?"Selecione dois municípios distintos para ver a interpretação de cada dimensão.":reason());return;}
 const nameA=catalog.get(a),nameB=catalog.get(b),complete=Number.isFinite(ra?.iveem)&&Number.isFinite(rb?.iveem);
 const summary=document.createElement("div");summary.className="compare-summary";root.append(summary);
 const diff=complete?rb.iveem-ra.iveem:null;
 append(summary,"h4","IVEEM agregado · "+y);
 if(complete){
  const higher=diff>0?nameB:nameA,lower=diff>0?nameA:nameB;
  const differenceSmall=diff!==0&&Math.abs(diff)<0.0001;
  append(summary,"p",nameA+": "+fmt(ra.iveem)+" · "+nameB+": "+fmt(rb.iveem)+". Diferença B − A: "+comparisonDifference(diff)+".","comparison-value");
  append(summary,"p",diff===0?"Os municípios têm o mesmo IVEEM na precisão numérica disponível. Isso não implica perfis dimensionais iguais.":differenceSmall?"A diferença é inferior a 0,0001 ponto do índice e não aparece integralmente nas quatro casas exibidas.":higher+" tem IVEEM maior, indicando maior vulnerabilidade estrutural medida, enquanto "+lower+" tem IVEEM menor. Isso não significa que um município seja melhor em todos os aspectos.");
  const parts=dims.map(([k])=>({k,delta:(rb[k]-ra[k])/4}));const nonzero=parts.filter(p=>Math.abs(p.delta)>=0.000025);const max=Math.max(...parts.map(p=>Math.abs(p.delta)));const strongest=parts.filter(p=>Math.abs(Math.abs(p.delta)-max)<1e-12);
  if(nonzero.length){append(summary,"p","Maior contribuição aritmética em valor absoluto para a diferença: "+strongest.map(p=>comparisonDescriptions[p.k].title).join(" e ")+". Contribuições positivas elevam B − A; negativas reduzem essa diferença. Elas podem se compensar.");}
  else append(summary,"p","As contribuições dimensionais são nulas ou muito pequenas na precisão de apresentação.");
 }else append(summary,"p","IVEEM agregado indisponível para pelo menos um município. Não é possível concluir qual apresenta maior vulnerabilidade agregada nem decompor essa diferença. As dimensões com dados nos dois municípios continuam comparáveis.");
 const grid=document.createElement("div");grid.className="compare-reading-grid";root.append(grid);
 for(const [k] of dims){
  const m=comparisonDescriptions[k],card=document.createElement("article");card.className="compare-dimension";card.dataset.dimension=k;grid.append(card);
  append(card,"h4",m.title);append(card,"p",m.meaning);
  const va=ra?.[k],vb=rb?.[k];const available=Number.isFinite(va)&&Number.isFinite(vb);
  append(card,"p",nameA+": "+fmt(va)+" · "+nameB+": "+fmt(vb)+".","comparison-value");
  if(!available){append(card,"p","Comparação indisponível: pelo menos um dos escores está ausente. Ausência não equivale a zero.");continue;}
  const delta=vb-va;
  if(delta===0)append(card,"p","Os dois escores são iguais na precisão numérica disponível.");
  else if(Math.abs(delta)<0.0001)append(card,"p","A diferença é inferior a 0,0001 ponto do índice; a apresentação em quatro casas não expressa toda a diferença.");
  else append(card,"p",(delta>0?nameB:nameA)+" "+m.higher+" do que "+(delta>0?nameA:nameB)+". Diferença B − A: "+comparisonDifference(delta)+" ponto do índice.");
  if(k==="ff"||k==="bsof"){
   const label=k==="ff"?"Autonomia tributária implícita (RT/RC)":"Participação implícita nas divisões classificadas como sofisticadas";
   const pct=v=>fmt(100*(1-v))+"%";
   append(card,"p",label+": "+nameA+" = "+pct(va)+"; "+nameB+" = "+pct(vb)+". Valores derivados do complemento do escore publicado, não de nova consulta aos insumos.");
  }else if(k==="cp"){
   append(card,"p","HHI implícito antes do reescalonamento: "+nameA+" = "+fmt(va*(1-1/86)+1/86)+"; "+nameB+" = "+fmt(vb*(1-1/86)+1/86)+". O HHI não é a participação de um único setor.");
  }else if(k==="dext")append(card,"p","O valor de DEXT é uma média de dois indicadores normalizados; não equivale à porcentagem de exportações, de empregos expostos ou de risco de crise.");
  append(card,"p",m.why);
  if(complete)append(card,"p","Contribuição para a diferença agregada (peso de 25%): "+comparisonDifference(delta/4)+" ponto do IVEEM.","comparison-contribution");
 }
}
function compare(){if(!$("compare-a"))return;const a=$("compare-a").value,b=$("compare-b").value,y=Number($("compare-year").value);const ok=catalog.has(a)&&catalog.has(b)&&a!==b;paintNotice("compare-alert",ok?[...notices(a,y,y),...notices(b,y,y)]:[]);const ra=ok&&state.released?get(a,y):null,rb=ok&&state.released?get(b,y):null;$("compare-status").textContent=!ok?"Selecione dois municípios distintos.":!state.released?reason():catalog.get(a)+" × "+catalog.get(b)+" · "+y;table("compare-table",[...dims,["iveem","IVEEM"]].map(([k,n])=>[n,fmt(ra?.[k]),fmt(rb?.[k]),Number.isFinite(ra?.[k])&&Number.isFinite(rb?.[k])?comparisonDifference(rb[k]-ra[k]):"—"]));renderComparisonReading(a,b,y,ra,rb,ok);}

for(const el of [city,first,last,$("territory-scope"),$("pr-full-scale"),...document.querySelectorAll("input[data-pr-dim]"),$("focal-year"),$("sector-a"),$("sector-b"),...document.querySelectorAll("input[data-dim]"),$("full-scale"),$("include-aggregate")].filter(Boolean))el.addEventListener("change",show);if($("temporal-comparison"))$("temporal-comparison").addEventListener("toggle",()=>renderTemporal(city.value,catalog.has(city.value)&&selectedPeriod()));search.addEventListener("input",show);for(const id of ["compare-a","compare-b","compare-year"])$(id)?.addEventListener("change",compare);
function choose(code,fromHome=false){if(!catalog.has(code))return;if(fromHome&&!hasConsulta){location.assign("/consulta/?municipio="+encodeURIComponent(code)+"#resultados");return;}if($("territory-scope"))$("territory-scope").value="municipio";search.value="";search.dispatchEvent(new Event("input"));city.value=code;city.dispatchEvent(new Event("change"));if(fromHome||!selectedPeriod()){if(fromHome) $("resultados").scrollIntoView({block:"start"});if(!selectedPeriod())(first.value?last:first).focus({preventScroll:false});else city.focus({preventScroll:true});}}
function mapMessage(id,code){const el=$(id+"-hover");if(el)el.textContent=code?catalog.get(code)+" · IBGE "+code+" — clique ou toque para selecionar.":isPR()?"Paraná inteiro selecionado. Clique em uma cidade para consultar o município.":city.value?"Selecionado: "+catalog.get(city.value)+". Passe o mouse sobre outra cidade para identificá-la.":"Passe o mouse para identificar um município; clique ou toque para selecioná-lo.";}
async function loadMap(){const retry=$("map-retry"),status=$("map-status");if(retry)retry.disabled=true;if(status)status.textContent="Carregando e validando a malha municipal...";try{const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),15000);let geo;try{const r=await fetch("/assets/mapa-pr-2022.json",{signal:controller.signal,cache:"force-cache"});if(!r.ok)throw Error("HTTP");geo=await r.json();}finally{clearTimeout(timer);}if(geo.year!==2022||geo.viewBox!=="0 0 760 510"||!Array.isArray(geo.features)||geo.features.length!==399)throw Error("cobertura");const seen=new Set();for(const f of geo.features){if(!catalog.has(f.code)||seen.has(f.code)||typeof f.path!=="string"||!/^M[0-9.,MLZ -]+Z$/.test(f.path))throw Error("geometria");seen.add(f.code);}for(const id of ["home-map","result-map"]){if(!$(id))continue;const v=svg("svg",{viewBox:geo.viewBox,role:"img","aria-label":id==="home-map"?"Mapa do Paraná: os 399 municípios abrangidos estão em azul. Clique para escolher; use o seletor textual como alternativa pelo teclado.":"Mapa municipal do Paraná. A seleção textual por nome ou código é alternativa ao clique."});for(const {code,path} of geo.features){const p=svg("path",{d:path,class:"map-shape","fill-rule":"evenodd"});p.dataset.code=code;p.append(svg("title",{},catalog.get(code)+" ("+code+")"));p.addEventListener("pointerenter",()=>mapMessage(id,code));p.addEventListener("pointerleave",()=>mapMessage(id,null));p.addEventListener("click",()=>{choose(code,id==="home-map");mapMessage(id,null);});v.append(p);}$(id).replaceChildren(v);} if(status)status.textContent="Fonte: IBGE, Malha Municipal Digital, Paraná, 2022; 399 códigos conferidos. Derivação simplificada para visualização.";show();}catch(e){if($("home-map"))empty("home-map","Mapa temporariamente indisponível. Use o botão Explore seu município.");if($("result-map"))empty("result-map","Não foi possível carregar e validar a malha. A busca por nome ou código continua disponível.");if(status)status.textContent="A consulta cartográfica não foi concluída. Tente novamente ou use o seletor textual.";}finally{if(retry)retry.disabled=false;}}
function validateRecords(list){if(!Array.isArray(list)||list.length!==7182)throw Error("cobertura");const indexed=new Map();for(const r of list){if(!r||typeof r!=="object"||Object.keys(r).some(k=>!["codigo_ibge_7d","ano","cp","ff","bsof","dext","iveem","flags"].includes(k)))throw Error("campos não autorizados");if(!catalog.has(r.codigo_ibge_7d)||!Number.isInteger(r.ano)||r.ano<2006||r.ano>2023)throw Error("chave");const key=r.codigo_ibge_7d+"/"+r.ano;if(indexed.has(key))throw Error("duplicata");for(const [k] of [...dims,["iveem"]])if(r[k]!==null&&(!Number.isFinite(r[k])||r[k]<0||r[k]>1))throw Error("escore");if(!Array.isArray(r.flags)||new Set(r.flags).size!==r.flags.length||r.flags.some(f=>typeof f!=="string"||!Object.prototype.hasOwnProperty.call(flagLabels,f)))throw Error("flags");if(expectedMissing.has(key)){if(r.cp!==null||r.bsof!==null||r.dext!==null||r.iveem!==null||!Number.isFinite(r.ff)||!r.flags.includes("CNAE_INCOMPLETA")||!r.flags.includes("DEXT_AUSENTE"))throw Error("ausência documentada");}else if([r.cp,r.ff,r.bsof,r.dext,r.iveem].some(x=>!Number.isFinite(x)))throw Error("ausência não documentada");const values=dims.map(d=>r[d[0]]);if(values.every(Number.isFinite)){if(!Number.isFinite(r.iveem)||Math.abs(r.iveem-values.reduce((s,v)=>s+v,0)/4)>1e-10)throw Error("agregação");}else if(r.iveem!==null)throw Error("ausência");indexed.set(key,r);}return indexed;}
function installRecords(indexed,version,mode){state.rows=indexed;state.released=true;state.version=version;state.mode=mode;show();compare();if($("export-all"))$("export-all").disabled=mode!=="public";updateExportControls();}
async function digest(bytes){return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes))).map(b=>b.toString(16).padStart(2,"0")).join("");}
async function loadRelease(){if(state.loading)return;const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),30000);state.loading=true;state.error=false;const retry=$("data-retry"),status=$("data-load-status");if(retry){retry.hidden=true;retry.disabled=true;}if(status)status.textContent="Carregando e conferindo os resultados científicos…";show();try{const response=await fetch("/release.json",{cache:"no-cache",signal:controller.signal});if(!response.ok)throw Error("manifesto");const m=await response.json();if(m.status!=="released")throw Error("manifesto sem publicação");if(typeof m.version!=="string"||m.file!=="data/iveem.json"||!/^[a-f0-9]{64}$/.test(m.sha256))throw Error("manifesto inválido");const f=await fetch("/"+m.file,{cache:"no-cache",signal:controller.signal});if(!f.ok)throw Error("arquivo");const bytes=await f.arrayBuffer(),hash=await digest(bytes);if(hash!==m.sha256)throw Error("hash divergente");const payload=JSON.parse(new TextDecoder().decode(bytes));if(m.schema!=="compact-v1"||!Array.isArray(payload)||payload.some(r=>!Array.isArray(r)||r.length!==8))throw Error("esquema");const indexed=validateRecords(payload.map(([codigo_ibge_7d,ano,cp,ff,bsof,dext,iveem,flags])=>({codigo_ibge_7d,ano,cp,ff,bsof,dext,iveem,flags})));installRecords(indexed,m.version,"public");if($("release-status"))$("release-status").textContent="Integridade dos dados conferida · divulgação descritiva com ressalvas.";const dl=$("download-results");if(dl){dl.href="/"+m.file;dl.hidden=false;}if(status)status.textContent="Dados verificados: 399 municípios, 2006–2023, 7.182 registros.";}catch(e){state.rows=new Map();state.released=false;state.version=null;state.error=true;if($("download-results"))$("download-results").hidden=true;if($("release-status"))$("release-status").textContent="Arquivo de resultados não disponibilizado ou falha de integridade. Nenhum valor será exibido.";if($("export-all"))$("export-all").disabled=true;if(status)status.textContent="Não foi possível verificar os resultados. Nenhum escore será exibido. Tente novamente." ;if(retry)retry.hidden=false;show();compare();}finally{clearTimeout(timer);state.loading=false;if(retry)retry.disabled=false;}}

const cnaeNames={"10":"FABRICAÇÃO DE PRODUTOS ALIMENTÍCIOS","11":"FABRICAÇÃO DE BEBIDAS","12":"FABRICAÇÃO DE PRODUTOS DO FUMO","13":"FABRICAÇÃO DE PRODUTOS TÊXTEIS","14":"CONFECÇÃO DE ARTIGOS DO VESTUÁRIO E ACESSÓRIOS","15":"PREPARAÇÃO DE COUROS E FABRICAÇÃO DE ARTEFATOS DE COURO, ARTIGOS PARA VIAGEM E CALÇADOS","16":"FABRICAÇÃO DE PRODUTOS DE MADEIRA","17":"FABRICAÇÃO DE CELULOSE, PAPEL E PRODUTOS DE PAPEL","18":"IMPRESSÃO E REPRODUÇÃO DE GRAVAÇÕES","19":"FABRICAÇÃO DE COQUE, DE PRODUTOS DERIVADOS DO PETRÓLEO E DE BIOCOMBUSTÍVEIS","20":"FABRICAÇÃO DE PRODUTOS QUÍMICOS","21":"FABRICAÇÃO DE PRODUTOS FARMOQUÍMICOS E FARMACÊUTICOS","22":"FABRICAÇÃO DE PRODUTOS DE BORRACHA E DE MATERIAL PLÁSTICO","23":"FABRICAÇÃO DE PRODUTOS DE MINERAIS NÃO-METÁLICOS","24":"METALURGIA","25":"FABRICAÇÃO DE PRODUTOS DE METAL, EXCETO MÁQUINAS E EQUIPAMENTOS","26":"FABRICAÇÃO DE EQUIPAMENTOS DE INFORMÁTICA, PRODUTOS ELETRÔNICOS E ÓPTICOS","27":"FABRICAÇÃO DE MÁQUINAS, APARELHOS E MATERIAIS ELÉTRICOS","28":"FABRICAÇÃO DE MÁQUINAS E EQUIPAMENTOS","29":"FABRICAÇÃO DE VEÍCULOS AUTOMOTORES, REBOQUES E CARROCERIAS","30":"FABRICAÇÃO DE OUTROS EQUIPAMENTOS DE TRANSPORTE, EXCETO VEÍCULOS AUTOMOTORES","31":"FABRICAÇÃO DE MÓVEIS","32":"FABRICAÇÃO DE PRODUTOS DIVERSOS","33":"MANUTENÇÃO, REPARAÇÃO E INSTALAÇÃO DE MÁQUINAS E EQUIPAMENTOS","35":"ELETRICIDADE, GÁS E OUTRAS UTILIDADES","36":"CAPTAÇÃO, TRATAMENTO E DISTRIBUIÇÃO DE ÁGUA","37":"ESGOTO E ATIVIDADES RELACIONADAS","38":"COLETA, TRATAMENTO E DISPOSIÇÃO DE RESÍDUOS; RECUPERAÇÃO DE MATERIAIS","39":"DESCONTAMINAÇÃO E OUTROS SERVIÇOS DE GESTÃO DE RESÍDUOS","41":"CONSTRUÇÃO DE EDIFÍCIOS","42":"OBRAS DE INFRA-ESTRUTURA","43":"SERVIÇOS ESPECIALIZADOS PARA CONSTRUÇÃO","45":"COMÉRCIO E REPARAÇÃO DE VEÍCULOS AUTOMOTORES E MOTOCICLETAS","46":"COMÉRCIO POR ATACADO, EXCETO VEÍCULOS AUTOMOTORES E MOTOCICLETAS","47":"COMÉRCIO VAREJISTA","49":"TRANSPORTE TERRESTRE","50":"TRANSPORTE AQUAVIÁRIO","51":"TRANSPORTE AÉREO","52":"ARMAZENAMENTO E ATIVIDADES AUXILIARES DOS TRANSPORTES","53":"CORREIO E OUTRAS ATIVIDADES DE ENTREGA","55":"ALOJAMENTO","56":"ALIMENTAÇÃO","58":"EDIÇÃO E EDIÇÃO INTEGRADA À IMPRESSÃO","59":"ATIVIDADES CINEMATOGRÁFICAS, PRODUÇÃO DE VÍDEOS E DE PROGRAMAS DE TELEVISÃO; GRAVAÇÃO DE SOM E EDIÇÃO DE MÚSICA","60":"ATIVIDADES DE RÁDIO E DE TELEVISÃO","61":"TELECOMUNICAÇÕES","62":"ATIVIDADES DOS SERVIÇOS DE TECNOLOGIA DA INFORMAÇÃO","63":"ATIVIDADES DE PRESTAÇÃO DE SERVIÇOS DE INFORMAÇÃO","64":"ATIVIDADES DE SERVIÇOS FINANCEIROS","65":"SEGUROS, RESSEGUROS, PREVIDÊNCIA COMPLEMENTAR E PLANOS DE SAÚDE","66":"ATIVIDADES AUXILIARES DOS SERVIÇOS FINANCEIROS, SEGUROS, PREVIDÊNCIA COMPLEMENTAR E PLANOS DE SAÚDE","68":"ATIVIDADES IMOBILIÁRIAS","69":"ATIVIDADES JURÍDICAS, DE CONTABILIDADE E DE AUDITORIA","70":"ATIVIDADES DE SEDES DE EMPRESAS E DE CONSULTORIA EM GESTÃO EMPRESARIAL","71":"SERVIÇOS DE ARQUITETURA E ENGENHARIA; TESTES E ANÁLISES TÉCNICAS","72":"PESQUISA E DESENVOLVIMENTO CIENTÍFICO","73":"PUBLICIDADE E PESQUISA DE MERCADO","74":"OUTRAS ATIVIDADES PROFISSIONAIS, CIENTÍFICAS E TÉCNICAS","75":"ATIVIDADES VETERINÁRIAS","77":"ALUGUÉIS NÃO-IMOBILIÁRIOS E GESTÃO DE ATIVOS INTANGÍVEIS NÃO-FINANCEIROS","78":"SELEÇÃO, AGENCIAMENTO E LOCAÇÃO DE MÃO-DE-OBRA","79":"AGÊNCIAS DE VIAGENS, OPERADORES TURÍSTICOS E SERVIÇOS DE RESERVAS","80":"ATIVIDADES DE VIGILÂNCIA, SEGURANÇA E INVESTIGAÇÃO","81":"SERVIÇOS PARA EDIFÍCIOS E ATIVIDADES PAISAGÍSTICAS","82":"SERVIÇOS DE ESCRITÓRIO, DE APOIO ADMINISTRATIVO E OUTROS SERVIÇOS PRESTADOS ÀS EMPRESAS","84":"ADMINISTRAÇÃO PÚBLICA, DEFESA E SEGURIDADE SOCIAL","85":"EDUCAÇÃO","86":"ATIVIDADES DE ATENÇÃO À SAÚDE HUMANA","87":"ATIVIDADES DE ATENÇÃO À SAÚDE HUMANA INTEGRADAS COM ASSISTÊNCIA SOCIAL, PRESTADAS EM RESIDÊNCIAS COLETIVAS E PARTICULARES","88":"SERVIÇOS DE ASSISTÊNCIA SOCIAL SEM ALOJAMENTO","90":"ATIVIDADES ARTÍSTICAS, CRIATIVAS E DE ESPETÁCULOS","91":"ATIVIDADES LIGADAS AO PATRIMÔNIO CULTURAL E AMBIENTAL","92":"ATIVIDADES DE EXPLORAÇÃO DE JOGOS DE AZAR E APOSTAS","93":"ATIVIDADES ESPORTIVAS E DE RECREAÇÃO E LAZER","94":"ATIVIDADES DE ORGANIZAÇÕES ASSOCIATIVAS","95":"REPARAÇÃO E MANUTENÇÃO DE EQUIPAMENTOS DE INFORMÁTICA E COMUNICAÇÃO E DE OBJETOS PESSOAIS E DOMÉSTICOS","96":"OUTRAS ATIVIDADES DE SERVIÇOS PESSOAIS","97":"SERVIÇOS DOMÉSTICOS","99":"ORGANISMOS INTERNACIONAIS E OUTRAS INSTITUIÇÕES EXTRATERRITORIAIS","01":"AGRICULTURA, PECUÁRIA E SERVIÇOS RELACIONADOS","02":"PRODUÇÃO FLORESTAL","03":"PESCA E AQÜICULTURA","05":"EXTRAÇÃO DE CARVÃO MINERAL","06":"EXTRAÇÃO DE PETRÓLEO E GÁS NATURAL","07":"EXTRAÇÃO DE MINERAIS METÁLICOS","08":"EXTRAÇÃO DE MINERAIS NÃO-METÁLICOS","09":"ATIVIDADES DE APOIO À EXTRAÇÃO DE MINERAIS"};
const sophisticatedCodes=new Set(["20","21","26","27","28","29","30","58","59","60","61","62","63","64","65","66","69","70","71","72","73","74"]);
const localData={sector:null,components:null,generation:0};
const localNumber=s=>{const t=String(s??"").trim();if(t==="")return null;const v=Number(t.replace(",","."));if(!Number.isFinite(v))throw Error("número inválido");return v;};
const integerFmt=new Intl.NumberFormat("pt-BR",{maximumFractionDigits:0}),moneyFmt=new Intl.NumberFormat("pt-BR",{style:"currency",currency:"BRL"}),pctFmt=new Intl.NumberFormat("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2});
const human=n=>n===null||n===undefined?"—":integerFmt.format(n),money=n=>n===null||n===undefined?"—":moneyFmt.format(n),pct=n=>n===null||n===undefined?"—":pctFmt.format(n)+"%";
function visitLocalCSV(text,required,visit){
  text=text.replace(/^\uFEFF/,"");let row=[],v="",quoted=false,head=null,count=0;
  function emit(){row.push(v.replace(/\r$/,""));v="";if(row.every(x=>x==="")){row=[];return;}if(!head){head=row;for(const k of required)if(!head.includes(k))throw Error("coluna ausente");if(new Set(head).size!==head.length)throw Error("colunas duplicadas");}else{if(row.length!==head.length)throw Error("colunas inconsistentes");const idx=Object.fromEntries(head.map((k,i)=>[k,i]));visit(k=>row[idx[k]],++count);}row=[];}
  for(let i=0;i<text.length;i++){const c=text[i];if(quoted){if(c==='"'){if(text[i+1]==='"'){v+='"';i++;}else quoted=false;}else v+=c;}else if(c==='"'&&!v)quoted=true;else if(c===";"){row.push(v);v="";}else if(c==="\n")emit();else v+=c;}
  if(quoted)throw Error("CSV incompleto");if(v||row.length)emit();return count;
}
function validateSectorCSV(text){
  const groups=new Map(),seen=new Set(),divs=new Set();
  const count=visitLocalCSV(text,["codigo_ibge_7d","ano","divisao_cnae","vinculos_ativos","atividade_cnae_2d","status_cnae","participacao_total_pct","participacao_hhi_pct"],read=>{
    const code=read("codigo_ibge_7d"),year=Number(read("ano")),key=code+"/"+year,div=String(read("divisao_cnae")).padStart(2,"0"),n=localNumber(read("vinculos_ativos")),status=read("status_cnae"),name=cnaeNames[div];
    if(!state.rows.has(key)||!Object.prototype.hasOwnProperty.call(cnaeNames,div)||!Number.isInteger(n)||n<0||!name||seen.has(key+"/"+div))throw Error("chave setorial");
    seen.add(key+"/"+div);divs.add(div);
    if(!groups.has(key))groups.set(key,{status,items:[],total:0,eligible:0});
    const g=groups.get(key);if(g.status!==status)throw Error("estado setorial");
    g.items.push({div,name,n,p:localNumber(read("participacao_total_pct")),pCP:localNumber(read("participacao_hhi_pct"))});g.total+=n;if(div!=="84")g.eligible+=n;
  });
  if(count!==238004||groups.size!==7182||divs.size!==87||!divs.has("84")||[...sophisticatedCodes].some(x=>!divs.has(x)))throw Error("cobertura setorial");
  for(const [key,g] of groups){const r=state.rows.get(key);if(!g.total||!g.eligible)throw Error("denominador");g.items.sort((a,b)=>b.n-a.n||a.div.localeCompare(b.div));g.complete=g.status==="COMPLETO_NO_CHECKPOINT";if(expectedMissing.has(key)){if(g.complete||g.items.some(x=>x.p!==null||x.pCP!==null))throw Error("CNAE incompleta");continue;}
    if(!g.complete||g.items.some(x=>x.p===null||(x.div!=="84"&&x.pCP===null)))throw Error("CNAE");
    let p=0,pc=0,hhi=0,sof=0;
    for(const x of g.items){p+=x.p;if(Math.abs(x.p-100*x.n/g.total)>1e-7)throw Error("participação total");if(x.div!=="84"){pc+=x.pCP;if(Math.abs(x.pCP-100*x.n/g.eligible)>1e-7)throw Error("participação CP");hhi+=(x.n/g.eligible)**2;if(sophisticatedCodes.has(x.div))sof+=x.n;}}
    if(Math.abs(p-100)>1e-7||Math.abs(pc-100)>1e-7||Math.abs((hhi-1/86)/(1-1/86)-r.cp)>1e-10||Math.abs(1-sof/g.eligible-r.bsof)>1e-10)throw Error("confronto CP/BSOF");
    g.hhi=hhi;g.sof=sof;
  }return groups;
}
function validateComponentCSV(text){
  const out=new Map(),numeric=["ff","dext","rc_dca_bruta_reais","rt_dca_bruta_reais","rc_rreo_reais","rt_rreo_reais","vl_fob_usd","vl_fob_brl","vaf","cambio_medio_brl_usd","iexp","iexp_n","ese","ese_n"];
  const count=visitLocalCSV(text,["status_publicacao","codigo_ibge_7d","ano","status_ff","status_dext","metodo_ff","fonte_ff_final_a24",...numeric],read=>{
    const key=read("codigo_ibge_7d")+"/"+Number(read("ano")),r=state.rows.get(key);if(!r||out.has(key)||read("status_publicacao")!=="NAO_PUBLICAR")throw Error("chave componentes");
    const c=Object.fromEntries(numeric.map(k=>[k,localNumber(read(k))]));c.status_ff=read("status_ff");c.status_dext=read("status_dext");c.metodo_ff=read("metodo_ff");c.fonte=read("fonte_ff_final_a24");
    for(const k of ["ff","dext"])if((c[k]===null)!==(r[k]===null)||(c[k]!==null&&Math.abs(c[k]-r[k])>1e-10))throw Error("confronto FF/DEXT");
    if(c.dext!==null){if(c.iexp_n===null||c.ese_n===null||Math.abs(c.dext-(c.iexp_n+c.ese_n)/2)>1e-10)throw Error("agregação DEXT");}
    out.set(key,c);
  });if(count!==7182||out.size!==7182)throw Error("cobertura FF/DEXT");return out;
}
function localText(text,tag="p"){const n=document.createElement(tag);n.textContent=text;return n;}
function localTable(head,rows,caption){const wrap=document.createElement("div");wrap.className="table-wrap local-detail-table";const t=document.createElement("table"),cap=localText(caption,"caption"),thead=document.createElement("thead"),tr=document.createElement("tr"),body=document.createElement("tbody");for(const label of head){const th=localText(label,"th");th.scope="col";tr.append(th);}thead.append(tr);for(const row of rows){const tr=document.createElement("tr");row.forEach((v,i)=>{const td=localText(String(v),i===0?"th":"td");if(i===0)td.scope="row";tr.append(td);});body.append(tr);}t.append(cap,thead,body);wrap.append(t);return wrap;}
function localBars(entries){const wrap=document.createElement("div");for(const [name,val] of entries){const line=document.createElement("div"),track=document.createElement("div"),fill=document.createElement("div");line.className="local-bar";track.className="local-track";fill.className="local-fill";fill.style.width=Math.max(0,Math.min(100,val))+"%";track.setAttribute("aria-hidden","true");track.append(fill);line.append(localText(name,"span"),track,localText(pct(val),"span"));wrap.append(line);}return wrap;}
function renderLocalDetails(){
  if(!$("local-release-file"))return;
  const code=city.value,y=Number($("focal-year").value),g=localData.sector?.get(code+"/"+y),c=localData.components?.get(code+"/"+y);
  const cp=$("local-cp-data"),bs=$("local-bsof-data"),ff=$("local-ff-data"),dx=$("local-dext-data"),cmp=$("local-sector-comparison");
  for(const el of [cp,bs,ff,dx,cmp])el.replaceChildren();
  if(!state.released||state.mode!=="local"||!code){for(const el of [cp,bs,ff,dx,cmp])el.append(localText("Selecione a base candidata e um município."));return;}
  if(!g){cp.append(localText("Importe o CSV setorial privado."));bs.append(localText("Importe o CSV setorial privado."));}
  else if(!g.complete){cp.append(localText("CNAE incompleta: distribuição percentual definitiva e CP indisponíveis."));bs.append(localText("BSOF indisponível por classificação incompleta."));}
  else{
    cp.append(localText(human(g.total)+" vínculos classificados; "+human(g.eligible)+" elegíveis para HHI, excluída CNAE 84. HHI bruto: "+fmt(g.hhi)+"."));
    const top=g.items.slice(0,10).map(x=>[x.div+" · "+x.name,100*x.n/g.total]),rest=g.items.slice(10).reduce((s,x)=>s+x.n,0);
    if(rest)top.push(["Demais atividades",100*rest/g.total]);cp.append(localBars(top));
    const all=document.createElement("details");all.append(localText("Ver todas as atividades registradas","summary"),localTable(["Divisão","Atividade","Vínculos","% total","% elegível HHI"],g.items.map(x=>[x.div,x.name,human(x.n),pct(100*x.n/g.total),x.div==="84"?"Excluída":pct(100*x.n/g.eligible)]),"Composição do emprego formal, revisão local"));cp.append(all);
    bs.append(localText("Vínculos sofisticados: "+human(g.sof)+" de "+human(g.eligible)+". SOF: "+fmt(g.sof/g.eligible)+" · BSOF: "+fmt(1-g.sof/g.eligible)+"."));
    bs.append(localBars([["Atividades sofisticadas",100*g.sof/g.eligible],["Demais elegíveis",100*(1-g.sof/g.eligible)]]),localTable(["Divisão","Atividade","Vínculos","% elegível"],g.items.filter(x=>sophisticatedCodes.has(x.div)).map(x=>[x.div,x.name,human(x.n),pct(100*x.n/g.eligible)]),"Divisões sofisticadas registradas, universo de 22 divisões"));
  }
  const a=Number($("sector-a").value),b=Number($("sector-b").value),ga=localData.sector?.get(code+"/"+a),gb=localData.sector?.get(code+"/"+b);
  if(a!==b&&ga?.complete&&gb?.complete){
    $("sector-note").textContent="Comparação local de "+a+" e "+b+". Participações relativas ao emprego formal classificado total; diferenças em pontos percentuais. "+((Math.min(a,b)<=2022&&Math.max(a,b)>=2022)?"Atenção à mudança RAIS/eSocial.":"");
    const ma=new Map(ga.items.map(x=>[x.div,x])),mb=new Map(gb.items.map(x=>[x.div,x])),keys=[...new Set([...ma.keys(),...mb.keys()])];
    const rows=keys.map(k=>{const x=ma.get(k),z=mb.get(k),na=x?.n??0,nb=z?.n??0,pa=100*na/ga.total,pb=100*nb/gb.total;return {name:k+" · "+(x?.name??z.name),na,nb,pa,pb};}).sort((x,z)=>z.nb-x.nb);
    cmp.append(localTable(["Atividade","Vínculos A","Vínculos B","Δ vínculos","% A","% B","Δ p.p."],rows.map(x=>[x.name,human(x.na),human(x.nb),human(x.nb-x.na),pct(x.pa),pct(x.pb),pctFmt.format(x.pb-x.pa)]),"Comparação descritiva de dois anos"));
  }else cmp.append(localText("Importe a base setorial e escolha dois anos distintos com classificação completa."));
  if(!c){ff.append(localText("Importe o CSV privado de FF/DEXT."));dx.append(localText("Importe o CSV privado de FF/DEXT."));return;}
  ff.append(localTable(["Variável","Valor"],[["FF de referência",fmt(c.ff)],["Receita corrente DCA",money(c.rc_dca_bruta_reais)],["Receita tributária DCA",money(c.rt_dca_bruta_reais)],["Receita corrente RREO",money(c.rc_rreo_reais)],["Receita tributária RREO",money(c.rt_rreo_reais)],["Estado",c.status_ff||"—"],["Tratamento",c.metodo_ff||"—"],["Fonte A24",c.fonte||"—"]],"Detalhamento fiscal privado; rubricas ausentes não são reconstruídas"));
  dx.append(localTable(["Variável","Valor"],[["DEXT",fmt(c.dext)],["FOB, US$","US$ "+(c.vl_fob_usd===null?"—":pctFmt.format(c.vl_fob_usd))],["FOB, R$",money(c.vl_fob_brl)],["VAF",money(c.vaf)],["Câmbio médio (R$/US$)",fmt(c.cambio_medio_brl_usd)],["IEXP bruta",fmt(c.iexp)],["IEXP normalizada",fmt(c.iexp_n)],["ESE bruta",fmt(c.ese)],["ESE normalizada",fmt(c.ese_n)],["Estado",c.status_dext||"—"]],"Composição da exposição externa, revisão local"));
  if(c.dext!==null)dx.append(localBars([["IEXP normalizada",100*c.iexp_n],["ESE normalizada",100*c.ese_n]]));
}
function resetLocalDetails(){if(!$("local-sector-file"))return;localData.generation++;localData.sector=null;localData.components=null;for(const [input,status] of [["local-sector-file","local-sector-status"],["local-components-file","local-components-status"]]){$(input).value="";$(status).textContent="Carregue primeiro o JSON candidato.";}}
function initLocalDetails(){if(!$("local-sector-file"))return;for(const [input,status,key,max,validate] of [["local-sector-file","local-sector-status","sector",50000000,validateSectorCSV],["local-components-file","local-components-status","components",10000000,validateComponentCSV]]){$(input).addEventListener("change",async()=>{const file=$(input).files?.[0];if(!file)return;localData[key]=null;show();if(!state.released||state.mode!=="local"){$(status).textContent="Importe primeiro a base JSON candidata.";$(input).value="";return;}const ticket=localData.generation;$(status).textContent="Validando dados localmente...";try{if(file.size>max)throw Error("tamanho");const text=await file.text();if(ticket!==localData.generation)return;const result=validate(text);if(ticket!==localData.generation)return;localData[key]=result;$(status).textContent="Base privada conferida com o painel: "+result.size.toLocaleString("pt-BR")+" município-anos. Nenhum arquivo enviado ao servidor.";show();}catch(e){if(ticket!==localData.generation)return;$(status).textContent="Arquivo recusado: falha de cobertura, formato ou confronto numérico. "+e.message;localData[key]=null;show();}});}}
function localReview(){const input=$("local-release-file"),msg=$("local-review-status"),reset=$("local-review-reset");let generation=0;function clear(){generation++;resetLocalDetails();state.rows=new Map();state.released=false;state.mode="local";state.version=null;show();compare();$("release-status").textContent="Nenhum resultado oficial publicado neste ambiente de revisão.";msg.textContent="Selecione o arquivo JSON candidato no seu computador.";input.value="";}reset.addEventListener("click",clear);input.addEventListener("change",async()=>{const file=input.files?.[0];if(!file)return;const ticket=++generation;resetLocalDetails();state.rows=new Map();state.released=false;show();compare();msg.textContent="Validando arquivo local...";try{if(file.size>4000000)throw Error("tamanho");const bytes=await file.arrayBuffer();const records=validateRecords(JSON.parse(new TextDecoder().decode(bytes)));const hash=await digest(bytes);if(ticket!==generation)return;installRecords(records,"CANDIDATO LOCAL · NÃO PUBLICADO","local");msg.textContent="Arquivo local validado: "+records.size.toLocaleString("pt-BR")+" registros. SHA-256: "+hash+". Nenhum arquivo enviado ao servidor.";$("release-status").textContent="Visualização local de revisão, não lançamento científico.";}catch(e){if(ticket!==generation)return;msg.textContent="Arquivo recusado: formato, cobertura, consistência ou integridade não passaram na validação.";state.rows=new Map();state.released=false;show();compare();}});clear();}
if($("share-selection"))$("share-selection").addEventListener("click",async()=>{const code=city.value,a=Number(first.value),b=Number(last.value);if((!isPR()&&!catalog.has(code))||!selectedPeriod())return;const url=new URL(location.href);url.search="";if(isPR()){url.searchParams.set("escopo","parana");url.searchParams.set("prdim",prSeries().map(d=>d[0]).join(","));if($("pr-full-scale").checked)url.searchParams.set("prescala","completa");}else url.searchParams.set("municipio",code);url.searchParams.set("inicio",String(a));url.searchParams.set("fim",String(b));if(!isPR()){if(chosenDims().length!==dims.length)url.searchParams.set("dim",chosenDims().map(d=>d[0]).join(","));if($("include-aggregate")?.checked)url.searchParams.set("agregado","1");if($("full-scale")?.checked)url.searchParams.set("escala","completa");}url.hash="resultados";try{await navigator.clipboard.writeText(url.href);$("share-status").textContent="Link da consulta copiado.";}catch(e){$("share-status").textContent="Copie o link abaixo:";const input=document.createElement("input");input.type="url";input.readOnly=true;input.value=url.href;input.setAttribute("aria-label","Link da consulta");input.style.maxWidth="100%";$("share-status").append(input);input.select();}});if(typeof window!=="undefined"&&window.matchMedia){const media=window.matchMedia("(max-width: 640px)");if(media.addEventListener)media.addEventListener("change",show);}if($("full-period"))$("full-period").addEventListener("click",()=>{first.value="2006";last.value="2023";show();});if($("clear-selection"))$("clear-selection").addEventListener("click",()=>{if($("territory-scope"))$("territory-scope").value="municipio";search.value="";search.dispatchEvent(new Event("input"));city.value="";first.value="";last.value="";$("share-status").textContent="";show();});$("map-retry")?.addEventListener("click",loadMap);if($("data-retry"))$("data-retry").addEventListener("click",loadRelease);if($("export-selection"))$("export-selection").addEventListener("click",()=>{const a=Number(first.value),b=Number(last.value);if(isPR()){exportPR(a,b);return;}if(catalog.has(city.value)&&selectedPeriod())exportCSV(years.filter(y=>y>=a&&y<=b).map(y=>get(city.value,y)).filter(Boolean),city.value+"_"+a+"-"+b);});if($("export-all"))$("export-all").addEventListener("click",()=>exportCSV([...state.rows.values()],"PR_2006-2023"));if($("full-scale")){const q=new URLSearchParams(location.search);if($("territory-scope")&&q.get("escopo")==="parana")$("territory-scope").value="parana";if(q.has("prdim")){const keys=new Set((q.get("prdim")||"").split(","));for(const input of document.querySelectorAll("input[data-pr-dim]"))input.checked=keys.has(input.dataset.prDim);}if($("pr-full-scale"))$("pr-full-scale").checked=q.get("prescala")==="completa";if(q.has("dim")){const keys=new Set((q.get("dim")||"").split(","));for(const [k] of dims)document.querySelector('input[data-dim="'+k+'"]').checked=keys.has(k);}$("include-aggregate").checked=q.get("agregado")==="1";$("full-scale").checked=q.get("escala")==="completa";}initAssistant();initExports();show();compare();if($("home-map")||$("result-map"))loadMap();if(hasConsulta)loadMunicipalLinks();if($("local-release-file")){initLocalDetails();localReview();}else loadRelease();
})();
