/* IVEEM language preferences and optional on-device translation. No remote translation requests. */
(()=>{"use strict";
const key="iveem-language",languages={"pt-BR":"Português (Brasil)","pt-PT":"Português (Portugal)","en-US":"English (United States)","en-GB":"English (United Kingdom)",zh:"中文（普通话）",hi:"हिन्दी",es:"Español",ar:"العربية الفصحى",fr:"Français",bn:"বাংলা",id:"Bahasa Indonesia",ur:"اردو"};
const flags={"pt-BR":"🇧🇷","pt-PT":"🇵🇹","en-US":"🇺🇸","en-GB":"🇬🇧",zh:"🇨🇳",hi:"🇮🇳",es:"🇪🇸",ar:"🇸🇦",fr:"🇫🇷",bn:"🇧🇩",id:"🇮🇩",ur:"🇵🇰"};
const primary=locale=>locale.split("-")[0];
const source="pt-BR",originalTitle=document.title;
function normalize(tag){if(typeof tag!=="string")return null;const lower=tag.toLowerCase().replaceAll("_","-");if(lower==="pt-pt")return "pt-PT";if(lower==="en-gb")return "en-GB";const code=lower.split("-")[0];if(code==="pt")return source;if(code==="en")return "en-US";return Object.hasOwn(languages,code)?code:null;}
const copy={
pt:["Idioma","Automático (navegador)","Traduzir no dispositivo","Tradução automática: a versão científica de referência é a portuguesa.","Tradução local indisponível neste navegador. Use a tradução de páginas do seu navegador ou, se desejar, abra o serviço externo.","Preparando a tradução…","Tradução externa (nova aba)","O serviço externo tem política própria e pode não preservar os recursos interativos. Não compartilhe dados pessoais.","Alguns trechos podem permanecer em português."],
en:["Language","Automatic (browser)","Translate on device","Machine translation: the authoritative scientific version is in Portuguese.","On-device translation is unavailable here. Use your browser’s page translation, or optionally open the external service.","Preparing translation…","External translation (new tab)","The external service has its own privacy policy and may not preserve interactive features. Do not share personal data.","Some passages may remain in Portuguese."],
es:["Idioma","Automático (navegador)","Traducir en el dispositivo","Traducción automática: la versión científica de referencia está en portugués.","La traducción local no está disponible. Utilice la traducción del navegador o abra el servicio externo si lo desea.","Preparando la traducción…","Traducción externa (nueva pestaña)","El servicio externo tiene su propia política y puede no conservar las funciones interactivas. No comparta datos personales.","Algunos fragmentos pueden permanecer en portugués."],
de:["Sprache","Automatisch (Browser)","Auf dem Gerät übersetzen","Maschinelle Übersetzung: Maßgeblich ist die portugiesische Fassung.","Lokale Übersetzung nicht verfügbar. Nutzen Sie die Browserübersetzung oder optional den externen Dienst.","Übersetzung wird vorbereitet…","Externe Übersetzung (neuer Tab)","Externer Dienst mit eigener Datenschutzrichtlinie; interaktive Funktionen können eingeschränkt sein. Keine personenbezogenen Daten eingeben.","Einige Abschnitte können auf Portugiesisch bleiben."],
fr:["Langue","Automatique (navigateur)","Traduire sur l’appareil","Traduction automatique : la version scientifique de référence est en portugais.","Traduction locale indisponible. Utilisez la traduction du navigateur ou le service externe facultatif.","Préparation de la traduction…","Traduction externe (nouvel onglet)","Le service externe a sa propre politique et peut limiter les fonctions interactives. Ne partagez pas de données personnelles.","Certains passages peuvent rester en portugais."],
it:["Lingua","Automatico (browser)","Traduci sul dispositivo","Traduzione automatica: la versione scientifica di riferimento è in portoghese.","Traduzione locale non disponibile. Usa la traduzione del browser o il servizio esterno facoltativo.","Preparazione della traduzione…","Traduzione esterna (nuova scheda)","Il servizio esterno ha una propria informativa e può limitare le funzioni interattive. Non condividere dati personali.","Alcuni passaggi possono restare in portoghese."]};
const browser=()=>{for(const tag of navigator.languages?.length?navigator.languages:[navigator.language||source]){const code=normalize(tag);if(code)return code;}return source;};
let pref="auto";try{const s=localStorage.getItem(key);if(s==="auto")pref=s;else if(s)pref=normalize(s)||"auto";}catch{}
let lang=pref==="auto"?browser():pref,engine=null,reverse=null,reversePending=null,generation=0,observer=null,timer=0,running=false,failed=false;
const saved=new Map(),cache=new Map(),pending=new Set();
const excluded="script,style,noscript,textarea,input,select,option,code,pre,kbd,samp,svg,.formula,.abbr-text,.brand,.assistant-message.user,[aria-busy=true],[translate=no],#iveem-language-control,#iveem-language-note,#citation-text,[contenteditable=true],#municipio-sugestoes,#assistant-messages,a[href^=mailto]";
let control,note,status,applyButton,external,choice,summary,warning,capability="unchecked",activating=false,activationController=null;
const nativeLocales=new Set(Object.keys(languages).filter(l=>l!==source));
const nativeAttributes=new Map();
const patterns=(window.IVEEM_NATIVE_PATTERNS||[]).map(([pattern,template,kind])=>[new RegExp(pattern,"u"),pattern,template,kind]);
let nativeObserver=null;
// The portal composes these strings from complete sentences, flags and
// numerical fragments. Only combine translations when every part is known.
function compose(key,locale,depth){
 const tr=s=>nativeText(s,locale,depth+1);
 const join=(parts,separator=" ")=>{
  const values=parts.map(tr);
  return values.every(v=>v!==null)?values.join(separator):undefined;
 };
 let m;
 if((m=key.match(/^([3-7])\. (.+)$/u))){
  const n={"IVEEM agregado":4,"Entenda os resultados do município":5,"Compare dois anos do mesmo município (opcional)":6,"Leitura orientada":7}[m[2]];
  if(n&&m[1]!==String(n))return tr(n+". "+m[2])?.replace(String(n),m[1]);
 }
 if((m=key.match(/^(.+?) — (.+)\. Mostrar explicação$/u))){
  const term=m[1]==="IVEEM agregado"?tr(m[1]):m[1],definition=tr(m[2]),action=tr("Mostrar explicação");
  if(term&&definition&&action)return term+" — "+definition+". "+action;
 }
 if((m=key.match(/^(.+ · IBGE \d{7} · 20\d\d–20\d\d(?: · |\. ))(.+)$/u))){
  const status=tr(m[2]);
  if(status!==null)return m[1]+status;
 }
 if((m=key.match(/^(Paraná inteiro · 20\d\d–20\d\d · panorama dos 399 municípios)\. (.+)$/u)))return join([m[1],m[2]],". ");
 if((m=key.match(/^(.+) (Os avisos seguintes descrevem limitações conhecidas da pesquisa\.)$/u)))return join([m[1],m[2]]);
 if(key==="Escolha dois anos diferentes.")return tr("Escolha dois anos distintos.")??undefined;
 if((m=key.match(/^(.+?) \(nova aba\)$/u)))return join([m[1],"(nova aba)"]);
 if((m=key.match(/^(.+?\/20\d\d: )(.+)$/u))){
  const note=tr(m[2]);
  if(note!==null)return m[1]+note;
 }
 if((m=key.match(/^(.+?) (Ausência não é zero\.|Consulte a proveniência e o tratamento\.|Todos os municípios disponíveis têm peso igual dentro de cada ano\.|Isso não demonstra mudança contínua ou causalidade\.)$/u))){
  return join([m[2].startsWith("Consulte")?m[1].replace(/\.$/u,""):m[1],m[2]]);
 }
 if((m=key.match(/^(.+?)\. (Diferença B − A|Variação do IVEEM): ([-−+\d,]+)(\.$| ponto do índice\. ?)(.*)$/u))){
  const first=m[1],label=tr(m[2]),points=m[4].startsWith(" ")?tr(m[3]+" ponto do índice."):m[3]+".";
  const lead=/\p{L}/u.test(first)&&!/^.+: [\d,]+ · .+: [\d,]+$/u.test(first)?tr(first+"."):first+".";
  const end=m[5]?tr(m[5]):"";
  if(lead&&label&&points&&end!==null)return [lead,label+": "+points,end].filter(Boolean).join(" ");
 }
 if((m=key.match(/^(20\d\d: [\d,]+) · (mediana estadual: [\d,]+|variação: [-−\d,]+ ponto)(?: · (variação: [-−\d,]+ ponto))?\.$/u))){
  const items=[m[1],m[2].startsWith("mediana")?m[2].replace("mediana estadual",tr("mediana estadual")):tr(m[2])];
  if(m[3])items.push(tr(m[3]));
  if(items.every(Boolean))return items.join(" · ")+".";
 }
 if((m=key.match(/^(.+?): ([\d,]+ → [\d,]+\. )(O escore .+)$/u))){
  const title=tr(m[1]),description=tr(m[3]);
  if(title&&description)return title+": "+m[2]+description;
 }
 if(key.startsWith("Resultado misto: ")||/^\d+ indicadores /u.test(key)){
  const normalized=key.replace("indicadores melhoraram","indicador melhorou").replace("indicadores pioraram","indicador piorou").replace("pioraram.","piorou.");
  if(normalized!==key)return locale==="pt-PT"?key:tr(normalized)??undefined;
 }
 if(key.startsWith("Melhora ou piora refere-se apenas")&&key.includes("Consulte os alertas")){
  return join(key.split(/ (?=São médias municipais|Não foi calculado|Consulte os alertas)/u));
 }
 if(key.endsWith("série temporal.")){
  const title=tr(key.slice(0,-1));
  if(title)return title+".";
 }
 if(key.includes(") e ")&&key.endsWith(")"))return join(key.split(/(?<=\)) e /u)," "+tr("e")+" ");
 if(key.includes("; ")&&!key.includes(". "))return join(key.split("; "),locale==="ar"||locale==="ur"?"، ":", ");
 if(key.includes(". ")){
  const sentences=key.split(/(?<=\.) (?=[A-ZÀ-Ú])/u);
  if(sentences.length>1)return join(sentences);
 }
}
// Explicit regional review of selected scientific interface phrases. Do not
// rewrite proper names, quoted sources or arbitrary Portuguese text globally.
const ptPortugal=Object.freeze({
 "Média dos escores anuais de exposição externa, que combinam intensidade exportadora e exposição setorial normalizadas; não é porcentagem de exportações.":"Média das pontuações anuais de exposição externa, que combinam intensidade exportadora e exposição setorial normalizadas; não é uma percentagem de exportações.",
 "Selecione município e período para consultar os escores.":"Selecione o município e o período para consultar as pontuações.",
 "Não é possível dizer se o IVEEM melhorou ou piorou: falta um dos escores.":"Não é possível dizer se o IVEEM melhorou ou piorou: falta uma das pontuações.",
 "Falta escore no ano inicial ou final.":"Falta a pontuação do ano inicial ou final.",
 "O painel contém escores agregados, não microdados nem rubricas brutas. Consulte o":"O painel contém pontuações agregadas, não microdados nem rubricas brutas. Consulte o"
});
const britishWords=Object.freeze({labor:"labour",catalog:"catalogue",dialog:"dialogue",gray:"grey",analyze:"analyse",analyzing:"analysing",analyzes:"analyses",analyzed:"analysed",specialization:"specialisation",specialized:"specialised",realized:"realised",stabilize:"stabilise",normalization:"normalisation",normalized:"normalised",normalizing:"normalising",defense:"defence",neighbors:"neighbours",neighbor:"neighbour",neighborhood:"neighbourhood",behavior:"behaviour",modeling:"modelling",modeled:"modelled",favorable:"favourable",unfavorable:"unfavourable"});
function regionalEnglish(value){
 // Keep links, email addresses, and code-like identifiers intact.
 return value.split(/(https?:\/\/[^\s<>"']+|mailto:[^\s<>"']+|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,})/u).map((part,i)=>{
  if(i%2)return part;
  const adapt=(m)=>{const word=britishWords[m.toLowerCase()];return m===m.toUpperCase()?word.toUpperCase():m[0]===m[0].toUpperCase()?word[0].toUpperCase()+word.slice(1):word;};
  return part.replace(/\b(?:labor|catalog|dialog|gray|analyze|analyzing|analyzes|analyzed|specialization|specialized|realized|stabilize|normalization|normalized|normalizing|defense|neighbors|neighbor|neighborhood|behavior|modeling|modeled|favorable|unfavorable)\b/gi,adapt)
   // British English distinguishes the noun licence from the verb license.
   .replace(/\b(third-party|open|data|redistribution|use|source|BCB|general) licenses?\b/gi,m=>m.replace(/licenses?$/i,x=>x.toLowerCase()==="licenses"?"licences":"licence"))
   .replace(/\b(a|an|the|this|its|any) license\b/gi,m=>m.replace(/license$/i,"licence"))
   .replace(/\blicense conditions\b/gi,m=>m.replace(/license/i,"licence"));
 }).join("");
}
function nativeText(raw,locale,depth=0){
 if(depth>6||!raw||!/[a-zÀ-ÿ]/i.test(raw))return null;
 const key=raw.trim(),hit=window.IVEEM_NATIVE_I18N?.[key],english=locale==="en-US"||locale==="en-GB";
 let value=english?hit?.[0]:locale==="pt-PT"?hit?.[1]:window.IVEEM_NATIVE_EXTRA?.[key]?.[locale];
 if(value===undefined && window.IVEEM_RESEARCH_TEXT)value=window.IVEEM_RESEARCH_TEXT(key,locale);
 if(value===undefined){
  for(const [regex,pattern,template,kind] of patterns){
   const m=key.match(regex);if(!m)continue;
   if(kind==="heading"){
    const title=english?window.IVEEM_NATIVE_I18N?.[m[1]]?.[0]:locale==="pt-PT"?window.IVEEM_NATIVE_I18N?.[m[1]]?.[1]:window.IVEEM_NATIVE_EXTRA?.[m[1]]?.[locale];
    if(!title)continue;value=title+" · "+m[2];
   }else{
    const local=english?template:window.IVEEM_LOCALIZED_PATTERNS?.[pattern]?.[locale];if(!local)continue;
    const parts={};let missing=false;
    if(Array.isArray(kind))for(const n of kind){const translated=nativeText(m[n],locale,depth+1);if(translated===null){missing=true;break;}parts[n]=translated;}
    if(missing)continue;
    value=local.replace(/\{(\d+)\}/g,(_,n)=>parts[Number(n)]??m[Number(n)]);
   }break;
  }
 }
 if(value===undefined)value=compose(key,locale,depth);
 if(value===undefined)return null;if(locale==="pt-PT"&&Object.hasOwn(ptPortugal,key))value=ptPortugal[key];if(locale==="en-GB")value=regionalEnglish(value);return raw.replace(key,()=>value);
}
// Static editorial strings have an immutable Portuguese source. Browser page
// translation and repeated locale changes must never become their new source.
function syncStatic(locale){
 for(const el of document.querySelectorAll("[data-iveem-source]")){
  const sourceText=el.getAttribute("data-iveem-source");
  const value=locale===source?sourceText:(nativeText(sourceText,locale)??sourceText);
  if(el.textContent!==value)el.textContent=value;
  el.lang=value===sourceText?source:locale;
 }
}
function nativeTranslate(root){
 if(!root||!nativeLocales.has(lang))return;
 const denied='script,style,noscript,textarea,input,code,pre,kbd,samp,.formula,.abbr-text,.brand,.assistant-message.user,[aria-busy=true],[translate=no],#iveem-language-control,#iveem-language-note,#citation-text,[contenteditable=true],#municipio-sugestoes,#assistant-messages,option:not([value])';
 const skipAttributes='#iveem-language-control,#iveem-language-note,#assistant-messages *,.abbr-text,[translate=no]';
 function node(n){
  if(!n.parentElement||n.parentElement.closest(denied))return;
  const raw=n.nodeValue,r=saved.get(n);
  if(r&&raw===r.translated)return;
  const value=nativeText(raw,lang);
  if(value!==null&&value!==raw){
   saved.set(n,{original:raw,translated:value});
   n.nodeValue=value;
  }
 }
 if(root.nodeType===Node.TEXT_NODE){node(root);return;}
 if(root.nodeType!==Node.ELEMENT_NODE&&root.nodeType!==Node.DOCUMENT_NODE)return;
 const element=root.nodeType===Node.ELEMENT_NODE;
 if(element&&root.closest(skipAttributes))return;
 if(!element||!root.closest(denied)){
  const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
  while(walker.nextNode())node(walker.currentNode);
 }
 // A newly inserted form control can be the root of a mutation. Translate its
 // accessible name and hint while leaving the value and any user text alone.
 const elements=[...(element?[root]:[]),...root.querySelectorAll('[aria-label],[placeholder],[title],[alt]')];
 for(const el of elements){
  if(el.closest(skipAttributes))continue;
  for(const attr of ['aria-label','placeholder','title','alt']){
   const raw=el.getAttribute(attr);
   if(!raw)continue;
   const existing=nativeAttributes.get(el)?.[attr];
   if(existing&&raw===existing.translated)continue;
   const value=nativeText(raw,lang);
   if(value!==null&&value!==raw){
    const attrs=nativeAttributes.get(el)||{};
    attrs[attr]={original:raw,translated:value};
    nativeAttributes.set(el,attrs);
    el.setAttribute(attr,value);
   }
  }
 }
}
function startNative(){
 nativeTranslate(document.body);
 nativeObserver=new MutationObserver(records=>{
  const changed=new Set();
  for(const record of records){
   if(record.type==="childList"){
    for(const n of record.addedNodes)changed.add(n);
   }else changed.add(record.target);
  }
  for(const n of saved.keys())if(!n.isConnected)saved.delete(n);
  for(const el of nativeAttributes.keys())if(!el.isConnected)nativeAttributes.delete(el);
  syncStatic(lang);
  for(const n of changed)if(n.isConnected&&!changed.has(n.parentNode))nativeTranslate(n);
 });
 nativeObserver.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:["aria-label","placeholder","title","alt","aria-busy"]});
}
function stopNative(){nativeObserver?.disconnect();nativeObserver=null;for(const [el,attrs] of nativeAttributes){if(!el.isConnected)continue;for(const [attr,r] of Object.entries(attrs))if(el.getAttribute(attr)===r.translated)el.setAttribute(attr,r.original);}nativeAttributes.clear();}
function nativeNotice(){
 return window.IVEEM_NATIVE_NOTICES?.[lang]||(lang==="pt-PT"
  ?"Adaptação ao português europeu em revisão. Alguns trechos podem manter a redação original. A referência científica é a versão em português do Brasil."
  :"Translation under review. Some passages may remain in Portuguese. The Brazilian Portuguese version is the scientific reference.");
}

function add(tag,txt,attrs={}){const el=document.createElement(tag);if(txt)el.textContent=txt;for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);return el;}
function text(){const base=copy[primary(lang)]||copy.en,own=window.IVEEM_LANGUAGE_CONTROL_COPY?.[primary(lang)];return own?[...own,...base.slice(3)]:base;}
function original(){stopNative();document.dispatchEvent(new CustomEvent("iveem:beforelanguagechange"));generation++;activationController?.abort();activationController=null;activating=false;capability="unchecked";observer?.disconnect();observer=null;clearTimeout(timer);pending.clear();running=false;for(const [n,r] of saved){if(n.isConnected&&n.nodeValue===r.translated)n.nodeValue=r.original;}saved.clear();cache.clear();syncStatic(source);engine?.destroy?.();reverse?.destroy?.();engine=reverse=null;reversePending=null;document.documentElement.lang="pt-BR";}
function setNote(msg){if(msg&&primary(lang)==="en"&&!nativeLocales.has(lang))msg+=" Automatic translation is generic English; US/UK spelling is not guaranteed.";status.textContent=msg;note.hidden=!msg;status.lang=window.IVEEM_NATIVE_NOTICES?.[lang]||copy[primary(lang)]?lang:"en";status.dir=["ar","ur"].includes(lang)?"rtl":"auto";}
// Retain the published Portuguese metadata for repeated switches and reset.
// The server's canonical URL and scientific metadata stay unchanged.
const originalMeta=new WeakMap();
function syncMetadata(){
 const selector='meta[name="description"],meta[property="og:description"],meta[name="twitter:description"],meta[property="og:title"],meta[name="twitter:title"]';
 for(const el of document.head.querySelectorAll(selector)){
  if(!originalMeta.has(el))originalMeta.set(el,el.content);
  const raw=originalMeta.get(el);
  el.content=lang===source?raw:(nativeText(raw,lang)??raw);
 }
 const locale=document.head.querySelector('meta[property="og:locale"]');
 if(locale){
  if(!originalMeta.has(locale))originalMeta.set(locale,locale.content);
  const region=new Intl.Locale(lang).maximize().region;
  locale.content=lang===source?originalMeta.get(locale):primary(lang)+"_"+region;
 }
}
function refresh(){
 document.documentElement.lang=lang;
 syncMetadata();
 const rtl=["ar","ur"].includes(lang);
 for(const el of document.querySelectorAll("main, footer, #assistant-panel"))el.dir=rtl?"rtl":"ltr";
 note.querySelector("button").setAttribute("aria-label",text()[0]);
 document.title=lang===source?originalTitle:(nativeText(originalTitle,lang)??originalTitle);const c=text();summary.setAttribute("aria-label",c[0]+": "+languages[lang]);summary.title=c[0];summary.querySelector(".iveem-globe").style.display=pref==="auto"?"":"none";const flag=summary.querySelector(".iveem-flag");flag.hidden=pref==="auto";flag.textContent=pref==="auto"?"":flags[lang];summary.querySelector(".iveem-language-code").textContent=pref==="auto"?"AUTO":lang.toUpperCase();choice.value=pref;choice.setAttribute("aria-label",c[0]);choice.options[0].textContent="🌐 "+(window.IVEEM_NATIVE_AUTO?.[lang]||c[1]);applyButton.textContent=c[2];external.textContent=c[6]+" ↗";warning.textContent=c[7];applyButton.hidden=true;external.hidden=warning.hidden=true;const u=new URL("https://translate.google.com/translate");u.searchParams.set("sl","pt");u.searchParams.set("tl",lang==="zh"?"zh-CN":primary(lang));u.searchParams.set("u",location.origin+location.pathname);external.href=u.href;control.lang=copy[primary(lang)]||window.IVEEM_LANGUAGE_CONTROL_COPY?.[primary(lang)]?lang:"en";syncStatic(lang);if(lang===source)setNote("");else if(nativeLocales.has(lang))setNote(nativeNotice());}
function valid(n){const p=n.parentElement,raw=n.nodeValue?.trim()||"",r=saved.get(n);return n.isConnected&&p&&!p.closest(excluded)&&!(r&&r.translated===n.nodeValue)&&nativeText(n.nodeValue,lang)===null&&/\p{L}{2}/u.test(raw)&&raw.length<=4000&&!/^(IVEEM|RAIS|IBGE|SICONFI|HHI|ECI|CNAE|CP|FF|BSOF|DEXT|Paraná|Lucas Luft|Marie)$/i.test(raw)&&!(window.IVEEM_CITIES||[]).some(x=>x[1]===raw)&&!/^https?:\/\/|^[\w.+-]+@[\w.-]+\.\w+$/.test(raw)&&!/^[A-Z0-9 .·/–−+()=²³%*-]{2,}$/.test(raw);}
function enqueue(root){if(!root)return;if(root.nodeType===3){if(valid(root))pending.add(root);return;}if(root.nodeType!==1&&root.nodeType!==9)return;if(root.nodeType===1&&root.closest(excluded))return;const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);while(walker.nextNode())if(valid(walker.currentNode))pending.add(walker.currentNode);}
function digits(s){return s.match(/\d+(?:[.,]\d+)*/g)||[];}
function acceptable(a,b){const ids=s=>(s.match(/\b(?:IVEEM|CP|FF|BSOF|DEXT|HHI|CNAE|ECI|VAF|SOF|IEXP|ESE|RAIS|IBGE|UEPG|SICONFI|FINBRA|BCB|FOB|RT|RC)\b/g)||[]).sort();return typeof b==="string"&&b.trim()&&JSON.stringify(digits(a))===JSON.stringify(digits(b))&&JSON.stringify(ids(a))===JSON.stringify(ids(b));}
async function pump(){if(running||!engine)return;running=true;const g=generation,e=engine;while(pending.size&&g===generation){const n=pending.values().next().value;pending.delete(n);if(!valid(n))continue;const a=n.nodeValue,r=saved.get(n);if(r&&a===r.translated)continue;const raw=a.trim();try{let b=cache.get(raw);if(b===undefined){b=await e.translate(raw);if(g!==generation)break;if(!acceptable(raw,b)){failed=true;continue;}if(cache.size<3000&&!n.parentElement?.closest("#assistant-messages"))cache.set(raw,b);}if(g!==generation||!n.isConnected||n.nodeValue!==a||!valid(n))continue;const translated=a.replace(raw,()=>b);if(translated!==a){saved.set(n,{original:a,translated});n.nodeValue=translated;}}catch{if(g===generation)failed=true;}}
if(g===generation){running=false;setNote(hybridNotice("active"));if(pending.size)schedule();}}
function schedule(){clearTimeout(timer);timer=setTimeout(()=>{for(const n of saved.keys())if(!n.isConnected)saved.delete(n);pump();},250);}
function startObserver(){observer=new MutationObserver(records=>{for(const m of records){if(m.type==="characterData"){const old=saved.get(m.target);if(old&&old.translated===m.target.nodeValue)continue;enqueue(m.target);}else if(m.type==="attributes"){if(m.target.getAttribute("aria-busy")!=="true")enqueue(m.target);}else for(const n of m.addedNodes)enqueue(n);}if(pending.size)schedule();});observer.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:["aria-busy"]});}
function hybridNotice(state){const msgs=window.IVEEM_HYBRID_NOTICES?.[lang]||window.IVEEM_HYBRID_NOTICES?.["en-US"];return msgs?.[state]||nativeNotice();}
async function activate(gesture=false){
 if(lang===source)return;
 if(!nativeObserver)startNative();
 if(primary(lang)==="pt"){capability="native";setNote(nativeNotice());return;}
 if(engine||activating)return;
 const g=generation,target=primary(lang),api=globalThis.Translator;
 if(!api||typeof api.availability!=="function"||typeof api.create!=="function"){capability="unavailable";setNote(nativeNotice());return;}
 activating=true;
 const controller=new AbortController();activationController=controller;
 try{
  const opts={sourceLanguage:"pt",targetLanguage:target};
  const available=await api.availability(opts);if(g!==generation)return;
  capability=available;
  if(!["available","downloadable","downloading"].includes(available)){setNote(nativeNotice());return;}
  if(available!=="available"&&(!gesture||navigator.userActivation?.isActive===false)){applyButton.hidden=false;setNote(hybridNotice("download"));return;}
  applyButton.hidden=true;applyButton.disabled=true;setNote(hybridNotice("preparing"));
  const e=await api.create({...opts,signal:controller.signal});
  if(g!==generation){e.destroy?.();return;}
  engine=e;capability="active";failed=false;nativeTranslate(document.body);enqueue(document.body);startObserver();schedule();setNote(hybridNotice("active"));
 }catch{if(g===generation){capability="unavailable";setNote(nativeNotice());}}
 finally{if(g===generation){activating=false;applyButton.disabled=false;activationController=null;}}
}
// Aplicar o catálogo de imediato. Baixar um modelo opcional só pelo botão.
function select(next){original();pref=next;lang=next==="auto"?browser():next;try{localStorage.setItem(key,pref);}catch{}applyButton.disabled=false;refresh();control.open=false;if(lang!==source)void activate();document.dispatchEvent(new CustomEvent("iveem:languagechange",{detail:{locale:lang}}));}
window.IVEEM_LANGUAGE={sourceText(node){const r=saved.get(node);return r&&r.translated===node.nodeValue?r.original:node.nodeValue;},get current(){return primary(lang);},get locale(){return lang;},get active(){return Boolean(engine);},get capability(){return capability;},translateText(value,locale=lang){return locale===source?value:(nativeText(String(value),locale)??value);},async fromPortuguese(value){
 const text=String(value),native=nativeText(text,lang);
 if(lang===source||primary(lang)==="pt")return native??text;
 if(native!==null&&native!==text)return native;
 if(!engine)return null;
 const g=generation,e=engine,translated=await e.translate(text);
 if(g!==generation||e!==engine)throw Error("Language changed");
 return acceptable(text,translated)&&translated!==text?translated:null;
},clearAssistant(){for(const n of saved.keys())if(!n.isConnected||n.parentElement?.closest("#assistant-messages"))saved.delete(n);for(const n of pending)if(!n.isConnected||n.parentElement?.closest("#assistant-messages"))pending.delete(n);},async toPortuguese(value){if(primary(lang)==="pt"||!engine)return value;const g=generation;if(!reversePending&&!reverse){const api=globalThis.Translator;reversePending=api.create({sourceLanguage:primary(lang),targetLanguage:"pt"}).then(r=>{if(g!==generation){r.destroy?.();throw Error("Language changed");}reverse=r;return r;}).finally(()=>{if(g===generation)reversePending=null;});}const r=reverse||await reversePending;const translated=await r.translate(value);if(g!==generation)throw Error("Language changed");return translated;}};
function mount(){const nav=document.getElementById("main-nav"),toggle=document.getElementById("nav-toggle"),header=document.querySelector("header");if(!header)return;control=add("details","",{id:"iveem-language-control",translate:"no"});summary=add("summary","");summary.innerHTML='<svg class="iveem-globe" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18M5 7h14M5 17h14"/></svg><span class="iveem-flag" aria-hidden="true" hidden></span><span class="iveem-language-code" aria-hidden="true"></span>';const options=add("div","",{class:"iveem-language-options"});choice=add("select","");choice.append(add("option","🌐 Automatic",{value:"auto"}));for(const [v,n] of Object.entries(languages))choice.append(add("option",flags[v]+" "+n,{value:v,lang:v}));applyButton=add("button","",{type:"button"});external=add("a","",{target:"_blank",rel:"noopener noreferrer"});warning=add("small","");options.append(choice,applyButton,external,warning);control.append(summary,options);
const compact=matchMedia("(max-width: 1100px)");function place(){if(nav&&toggle){const target=compact.matches?toggle.parentElement:nav;if(control.parentElement!==target){control.open=false;if(compact.matches)target.insertBefore(control,toggle);else nav.insertBefore(control,document.getElementById("theme-menu")?.parentElement===nav?document.getElementById("theme-menu"):null);}}else (header.firstElementChild||header).append(control);}place();compact.addEventListener?.("change",place);
note=add("aside","",{id:"iveem-language-note",translate:"no","aria-live":"polite"});status=add("span","");const reopen=add("button","🌐",{type:"button","aria-label":"Language"});reopen.addEventListener("click",()=>{control.open=true;summary.focus();});note.append(status,reopen);header.after(note);note.hidden=true;choice.addEventListener("change",()=>select(choice.value));applyButton.addEventListener("click",()=>activate(true));document.addEventListener("click",e=>{if(control.open&&!control.contains(e.target)&&!note.contains(e.target))control.open=false;});control.addEventListener("keydown",e=>{if(e.key==="Escape"){control.open=false;summary.focus();}});refresh();if(lang!==source)activate();}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",mount,{once:true});else mount();
})();