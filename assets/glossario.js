"use strict";
// A ajuda é local: não transmite perguntas, cliques ou outros dados.
(() => {
 const terms = {
  "IVEEM agregado": [
    "Resultado geral do índice",
    "Agregado significa reunir várias informações em um único resultado. É a média das quatro dimensões: CP, FF, BSOF e DEXT, cada uma com peso de 25%. Somamos os quatro escores e dividimos por quatro. O valor oficial não muda ao marcar ou desmarcar dimensões no gráfico. Quanto maior o resultado, maior a vulnerabilidade estrutural medida; não é uma probabilidade de crise."
  ],
  "IVEEM": [
    "Índice de Vulnerabilidade Econômica Estrutural Municipal",
    "Reúne quatro dimensões da estrutura econômica municipal, com peso de 25% cada. Escore maior indica maior vulnerabilidade medida, não probabilidade de crise."
  ],
  "CP": [
    "Concentração produtiva",
    "Mede quanto os vínculos formais de trabalho estão concentrados em poucas atividades econômicas. Escore maior indica maior concentração."
  ],
  "FF": [
    "Fragilidade fiscal",
    "Mede a baixa participação da receita tributária própria nas receitas correntes municipais. Escore maior indica menor autonomia tributária medida; não significa insolvência."
  ],
  "BSOF": [
    "Baixa sofisticação setorial",
    "Mede a baixa participação dos vínculos formais elegíveis nas atividades classificadas como sofisticadas na pesquisa. Escore maior indica menor participação dessas atividades."
  ],
  "DEXT": [
    "Exposição externa",
    "Combina intensidade exportadora e exposição setorial normalizadas. Escore maior indica maior exposição medida; não significa que exportar seja ruim."
  ],
  "HHI": [
    "Índice Herfindahl-Hirschman",
    "Soma dos quadrados das participações setoriais. Mede concentração; é a base do cálculo da CP."
  ],
  "RAIS": [
    "Relação Anual de Informações Sociais",
    "Fonte de informações sobre vínculos formais de trabalho. Não abrange diretamente todo o emprego informal."
  ],
  "CNAE": [
    "Classificação Nacional de Atividades Econômicas",
    "Organiza as atividades econômicas em categorias. O IVEEM utiliza divisões da CNAE 2.0."
  ],
  "SOF": [
    "Sofisticação setorial",
    "Participação dos vínculos elegíveis nas atividades classificadas como sofisticadas na pesquisa. BSOF = 1 − SOF."
  ],
  "VAF": [
    "Valor Adicionado Fiscal",
    "Medida fiscal da atividade econômica utilizada na composição da exposição externa. Não equivale ao PIB."
  ],
  "IEXP": [
    "Intensidade exportadora",
    "Componente da exposição externa que relaciona exportações FOB convertidas em reais ao VAF, conforme a metodologia."
  ],
  "ESE": [
    "Exposição setorial externa",
    "Componente da exposição externa baseado na participação do emprego elegível em divisões selecionadas pela pesquisa."
  ],
  "PIB": [
    "Produto Interno Bruto",
    "Valor dos bens e serviços finais produzidos em um território durante determinado período."
  ],
  "FOB": [
    "Free on Board (livre a bordo)",
    "Convenção de valoração das exportações que exclui frete e seguro internacionais posteriores ao embarque."
  ],
  "IBGE": [
    "Instituto Brasileiro de Geografia e Estatística",
    "Instituição responsável por estatísticas oficiais e referências territoriais utilizadas no portal."
  ],
  "IFDM": [
    "Índice FIRJAN de Desenvolvimento Municipal",
    "Acompanha emprego e renda, educação e saúde. Complementa, mas não substitui, o IVEEM."
  ],
  "IDHM": [
    "Índice de Desenvolvimento Humano Municipal",
    "Avalia longevidade, educação e renda. Mede outro aspecto do desenvolvimento, distinto do IVEEM."
  ],
  "IFGF": [
    "Índice FIRJAN de Gestão Fiscal",
    "Avalia aspectos da gestão fiscal municipal. Não equivale à dimensão FF do IVEEM."
  ],
  "SICONFI": [
    "Sistema de Informações Contábeis e Fiscais do Setor Público Brasileiro",
    "Sistema do Tesouro Nacional para informações contábeis e fiscais de entes públicos."
  ],
  "FINBRA": [
    "Finanças do Brasil",
    "Base de informações contábeis e fiscais dos entes federativos."
  ],
  "RREO": [
    "Relatório Resumido da Execução Orçamentária",
    "Demonstrativo periódico de receitas, despesas e execução orçamentária."
  ],
  "DCA": [
    "Declaração de Contas Anuais",
    "Conjunto de informações contábeis anuais disponibilizadas pelo Siconfi."
  ],
  "STN": [
    "Secretaria do Tesouro Nacional",
    "Instituição responsável pelo Siconfi e por informações de finanças públicas."
  ],
  "MDIC": [
    "Ministério do Desenvolvimento, Indústria, Comércio e Serviços",
    "Instituição responsável pelas estatísticas do Comex Stat."
  ],
  "BCB": [
    "Banco Central do Brasil",
    "Fonte da série de câmbio empregada na pesquisa."
  ],
  "ECI": [
    "Economic Complexity Index (Índice de Complexidade Econômica)",
    "Indicador associado à diversidade e à ubiquidade das atividades ou produtos. Não é equivalente à BSOF."
  ],
  "IPCA": [
    "Índice Nacional de Preços ao Consumidor Amplo",
    "Indicador de inflação calculado pelo IBGE."
  ],
  "eSocial": [
    "Sistema de Escrituração Digital das Obrigações Fiscais, Previdenciárias e Trabalhistas",
    "Sistema de registro de informações trabalhistas; sua adoção afeta a comparabilidade histórica da RAIS."
  ]
};
 const roots=[document.getElementById("principal"),document.getElementById("assistant-messages")].filter(Boolean);
 // Keep a complete source sentence for each decorated run, even after a language switch.
 const originals=new WeakMap();
 const tr=value=>window.IVEEM_LANGUAGE?.translateText(value)??value;
 const label=term=>tr(term)+" — "+tr(terms[term][0]);
 // A translated multi-word term may place the acronym last. Match the whole
 // label first, including in scripts that do not separate words with spaces.
 let pattern,labels;
 function setTerms(){
  labels=new Map(Object.keys(terms).map(term=>[tr(term),term]));
  const names=[...labels.keys()].sort((a,b)=>b.length-a.length).map(t=>t.replace(/[.*+?^${}()|[\]\\]/g,"\\$&"));
  pattern=new RegExp("(?<![\\p{Script=Latin}0-9_])(?:"+names.join("|")+")(?![\\p{Script=Latin}0-9_])","gu");
 }
 setTerms();
 const blocked="a,button,label,summary,.abbr-text,.assistant-message.user,[aria-busy=true],#citation-text,select,option,input,textarea,script,style,code,pre,svg,.formula,.abbr-tooltip,[contenteditable=true],[role=button],[role=option],[role=listbox],.chart-year-tooltip,.chart-year-live";
 const tooltip=document.createElement("div");tooltip.id="abbr-tooltip";tooltip.className="abbr-tooltip";tooltip.setAttribute("role","tooltip");tooltip.hidden=true;
 const heading=document.createElement("strong"),body=document.createElement("p");tooltip.append(heading,body);document.body.append(tooltip);
 let active=null,pinned=false,timer=null;
 function button(term,parent){
  const b=document.createElement("button");b.type="button";b.className="abbr-help";b.dataset.term=term;b.textContent=tr(term);b.setAttribute("aria-label",label(term)+". "+tr("Mostrar explicação"));b.setAttribute("aria-expanded","false");
  // Repetições na tabela estadual não devem criar dezenas de paradas de Tab.
  // Os mesmos termos permanecem acessíveis pelo teclado nas legendas e nos filtros.
  if(parent.closest("#pr-table"))b.tabIndex=-1;
  return b;
 }
 function decorate(text){
  const parent=text.parentElement;if(!parent||!parent.isConnected||parent.closest(blocked)||!roots.some(r=>r.contains(parent)))return;
  const source=window.IVEEM_LANGUAGE?.sourceText(text)??text.nodeValue;
  pattern.lastIndex=0;
  if(!pattern.test(text.nodeValue))return;
  pattern.lastIndex=0;
  const display=parent.closest("#assistant-messages")?text.nodeValue:tr(source);
  const matches=[...display.matchAll(pattern)];if(!matches.length)return;
  const fragment=document.createDocumentFragment();let start=0;
  for(const m of matches){fragment.append(display.slice(start,m.index),button(labels.get(m[0]),parent));start=m.index+m[0].length;}
  fragment.append(display.slice(start));
  const span=document.createElement("span");
  span.className="abbr-text";
  span.append(fragment);
  originals.set(span,source);
  text.replaceWith(span);
 }
 function scan(node){
  if(node.nodeType===Node.TEXT_NODE){decorate(node);return;}
  if(node.nodeType!==Node.ELEMENT_NODE||node.closest(blocked)||!node.isConnected)return;
  const walk=document.createTreeWalker(node,NodeFilter.SHOW_TEXT),texts=[];while(walk.nextNode())texts.push(walk.currentNode);
  for(const text of texts)decorate(text);
 }
 function cancel(){if(timer!==null){clearTimeout(timer);timer=null;}}
 function hide(){cancel();if(active){active.removeAttribute("aria-describedby");if(active.tagName==="BUTTON")active.setAttribute("aria-expanded","false");}active=null;pinned=false;tooltip.hidden=true;}
 function place(){
  if(!active||!active.isConnected){hide();return;}
  const r=active.getBoundingClientRect(),vw=document.documentElement.clientWidth,vh=window.innerHeight;
  if(r.bottom<=0||r.top>=vh||r.right<=0||r.left>=vw||(!r.width&&!r.height)){hide();return;}
  const w=tooltip.offsetWidth,h=tooltip.offsetHeight;
  const left=Math.max(10,Math.min(vw-w-10,r.left+(r.width-w)/2));
  const below=r.bottom+7,above=r.top-h-7;
  const top=below+h<=vh-10?below:Math.max(10,above);
  tooltip.style.left=left+"px";tooltip.style.top=top+"px";
 }
 function show(el,pin=false){
  cancel();const key=el.dataset.term;if(!terms[key])return;
  if(active===el){pinned=pinned||pin;place();return;}
  hide();active=el;pinned=pin;heading.textContent=label(key);body.textContent=tr(terms[key][1]);tooltip.dir=["ar","ur"].includes(window.IVEEM_LANGUAGE?.locale)?"rtl":"ltr";tooltip.hidden=false;
  if(el.tagName==="BUTTON"){el.setAttribute("aria-expanded","true");el.setAttribute("aria-describedby",tooltip.id);}
  place();
 }
 function target(node){const el=node instanceof Element?node.closest(".abbr-help, .chart-bar-name[data-term]"):null;return el&&terms[el.dataset.term]?el:null;}
 function deferHide(){cancel();timer=setTimeout(()=>{if(!pinned&&!tooltip.matches(":hover")&&!(active&&active.matches(":hover,:focus-visible")))hide();},140);}
 function scanAll(){setTerms();for(const root of roots)scan(root);}
 // The language selector is mounted on DOMContentLoaded, after deferred scripts.
 if(document.readyState==="complete")scanAll();
 else document.addEventListener("DOMContentLoaded",scanAll,{once:true});
 document.addEventListener("iveem:beforelanguagechange",()=>{
  hide();
  for(const span of document.querySelectorAll(".abbr-text")){
   if(originals.has(span))span.replaceWith(originals.get(span));
  }
 });
 document.addEventListener("iveem:languagechange",scanAll);
 const observer=new MutationObserver(records=>{
  for(const record of records){if(record.type==="characterData")decorate(record.target);else if(record.type==="attributes")scan(record.target);else for(const node of record.addedNodes)scan(node);}
  if(active&&!active.isConnected)hide();
 });
 for(const root of roots)observer.observe(root,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:["aria-busy"]});
 document.addEventListener("pointerover",e=>{const el=target(e.target);if(el&&e.pointerType!=="touch"&&!el.contains(e.relatedTarget)&&(!pinned||active===el))show(el);});
 document.addEventListener("pointerout",e=>{const el=target(e.target);if(el&&el===active&&!el.contains(e.relatedTarget)&&!tooltip.contains(e.relatedTarget))deferHide();});
 tooltip.addEventListener("pointerenter",cancel);tooltip.addEventListener("pointerleave",deferHide);
 document.addEventListener("focusin",e=>{const el=target(e.target);if(el)show(el);else if(active&&!pinned)hide();});
 document.addEventListener("focusout",e=>{if(active&&target(e.target)===active&&!pinned)deferHide();});
 document.addEventListener("click",e=>{
  const el=target(e.target);if(el){e.preventDefault();if(active===el&&pinned)hide();else show(el,true);return;}
  if(!tooltip.contains(e.target))hide();
 });
 document.addEventListener("keydown",e=>{if(e.key==="Escape"&&active){e.preventDefault();e.stopPropagation();hide();}},true);
 document.addEventListener("scroll",()=>{if(active)place();},true);
 window.addEventListener("resize",()=>{if(active)place();});
 window.addEventListener("pagehide",hide);
})();
