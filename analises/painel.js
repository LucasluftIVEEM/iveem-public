"use strict";
(async()=>{
 const $=id=>document.getElementById(id), M=Analise;
 const put=(id,s)=>{$(id).innerHTML=s;};
 const safe=v=>String(v).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[c]);
 const num=x=>Number.isFinite(x)?x.toLocaleString("pt-BR"):"—";
 const fmt=(x,d=4)=>Number.isFinite(x)?(Math.trunc(x*10**d)/10**d).toFixed(d).replace(".",","):"—";
 const signed=x=>!Number.isFinite(x)?"—":x!==0&&Math.abs(x)<.0001?(x<0?"−":"+ ")+"< 0,0001":(x>0?"+":"")+fmt(x);
 const delta=(x,y)=>Number.isFinite(x)&&Number.isFinite(y)?x-y:null;
 const metric=(label,v,note)=>"<div><span>"+label+"</span><strong>"+v+"</strong><small>"+note+"</small></div>";
 const metrics=items=>'<div class="metrics">'+items.map(r=>metric(...r)).join("")+'</div>';
 const pair=(k,x,k2,y)=>'<div class="pair"><div><span>'+k+'</span><b class="number">'+x+'</b></div><div><span>'+k2+'</span><b class="number highlight">'+y+'</b></div></div>';
 const table=(title,head,body,cls="")=>'<div class="scroll" role="region" aria-label="'+safe(title)+'" tabindex="0"><table class="'+cls+'" aria-label="'+safe(title)+'"><thead><tr>'+head.map(k=>'<th scope="col">'+safe(k)+'</th>').join("")+'</tr></thead><tbody>'+body.map(r=>"<tr>"+r.map((x,i)=>i?"<td>"+safe(x)+"</td>":'<th scope="row">'+safe(x)+'</th>').join("")+"</tr>").join("")+"</tbody></table></div>";
 const opt=(v,label)=>'<option value="'+safe(v)+'">'+safe(label)+'</option>';
 const note=(s,warning=false)=>'<p class="'+(warning?"warning":"hint")+'">'+safe(s)+'</p>';
 const dims=["CP","FF","BSOF","DEXT"],labels=["Concentração produtiva","Fragilidade fiscal","Baixa sofisticação setorial","Exposição externa"];
 const flags={FF_INTERPOLADA:"FF interpolada entre exercícios",FF_AJUSTADA:"FF ajustada por RREO na lista A03",FF_RECUPERADA:"FF recuperada na lista A03",A03_DOCUMENTACAO_INCOMPLETA:"Confronto fiscal parcial em A03",A06_CENARIO_NAO_INCORPORADO:"Cenário A06 fora da referência",CNAE_INCOMPLETA:"Classificação CNAE incompleta",DEXT_AUSENTE:"Exposição externa ausente",RAIS_ESOCIAL:"Transição RAIS/eSocial",CLASSIFICACAO_FISCAL_2018:"Mudança de classificação fiscal"};
 const filename="2026.12.22-r13-recup.1";
 const digest="79fab0daaec6c3aeb8583769d79d39ef2cab8ae5045b7c7563de9ccf1956c9c8";
 const years=Array.from({length:18},(_,i)=>2006+i);
 const embedded=$("review-data");
 async function file(path){
   const response=await fetch(path,{cache:"no-store"});
   if(!response.ok)throw Error("Arquivo indisponível");
   return response.text();
 }
 async function read(){
   if(embedded)return JSON.parse(embedded.textContent);
   const [raw,release,catalog,proof,review,matrix]=await Promise.all(["../data/iveem.json","../release.json","../assets/portal-catalogo.js","01-resultados.json","03-resultados.json","03-matriz.csv"].map(file));
   const cities=JSON.parse(catalog.match(/^window\.IVEEM_CITIES=(.*);$/m)[1]);
   const langs=languageList.map(([l])=>[l,answerIDs.map(id=>{
    const r=l==="pt-BR"?[...window.IVEEM_MARIE_REPERTOIRE,...window.IVEEM_DEFENSE_FAQ].find(r=>r.id===id):window.IVEEM_MARIE_MATCHER.record(id,l);
    return [id,r.q,r.a];
   })]);
   return {raw,release:JSON.parse(release),cities,proof:JSON.parse(proof),review:JSON.parse(review),matrix,answers:Object.fromEntries(langs)};
 }
 const answerIDs=["M164","M041","M078","M080","B44","B66","A40","B45","A41"];
 const languageList=[["pt-BR","Português · Brasil"],["pt-PT","Português · Portugal"],["en-US","English · US"],["en-GB","English · UK"],["es","Español"],["fr","Français"],["zh","中文"],["hi","हिन्दी"],["ar","العربية"],["bn","বাংলা"],["id","Bahasa Indonesia"],["ur","اردو"]];
 const {raw,release,cities,proof,review,matrix,answers,contas}=await read();
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",new TextEncoder().encode(raw))),b=>b.toString(16).padStart(2,"0")).join("");
 if(hash!==digest||release.sha256!==hash||release.version!==filename||proof.versao!==filename||proof.alertas.length)throw Error("A série e a referência não conferem");
 const rows=JSON.parse(raw),names=new Map(cities);
 const data=new Map(rows.map(r=>[r[0]+"/"+r[1],r]));
 const row=(c,y)=>data.get(c+"/"+y),yearRows=y=>rows.filter(r=>r[1]===y);
 if(names.size!==399||data.size!==7182||cities.some(([c])=>years.some(y=>!row(c,y))))throw Error("Cobertura incompleta");
 function save(text,name,type="text/csv"){
   const url=URL.createObjectURL(new Blob([text],{type:type+";charset=utf-8"}));
   const a=document.createElement("a");a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),5000);
 }
 function csv(name,header,body){
   const field=x=>'"'+String(x==null?"":typeof x==="number"?String(x).replace(".",","):x).replace(/"/g,'""')+'"';
   save("\uFEFF"+[header,...body].map(r=>r.map(field).join(";")).join("\r\n")+"\r\n",name+".csv");
 }
 function chart(lines,title){
   const vals=lines.flatMap(d=>d[1]).filter(Number.isFinite);
   if(!vals.length)return note("Sem dados para desenhar a série.");
   const lo=Math.max(0,Math.floor((Math.min(...vals)-.02)*20)/20);
   const hi=Math.min(1,Math.ceil((Math.max(...vals)+.02)*20)/20);
   const x=i=>60+i*422/17,y=v=>14+(hi-v)*167/(hi-lo);
   let svg='<svg class="chart" viewBox="0 0 504 215" role="img" aria-label="'+safe(title)+'"><title>'+safe(title)+'</title>';
   for(let j=0;j<=2;j++){
     const yy=14+167*j/2;
     svg+='<path d="M60 '+yy+'H482" stroke="#d3dfea"/><text x="50" y="'+(yy+5)+'" text-anchor="end">'+(hi-(hi-lo)*j/2).toFixed(3).replace(".",",")+'</text>';
   }
   for(const i of [0,6,12,17])svg+='<text x="'+x(i)+'" y="205" text-anchor="middle">'+years[i]+'</text>';
   lines.forEach(([name,a],index)=>{
     let path="",dots="",move=true;
     const color=index?"#006e65":"#155d97";
     a.forEach((v,i)=>{
       if(!Number.isFinite(v)){move=true;return;}
       path+=(move?"M":"L")+x(i)+" "+y(v)+" ";move=false;
       dots+='<circle cx="'+x(i)+'" cy="'+y(v)+'" r="'+(i===17?4:2.5)+'" fill="'+color+'"><title>'+safe(name)+" · "+years[i]+" · "+fmt(v)+'</title></circle>';
     });
     svg+='<path fill="none" d="'+path+'" stroke="'+color+'" stroke-width="' + (index?2.5:3.4)+'" '+(index?'stroke-dasharray="6 5"':'')+'/>'+dots;
   });
   return svg+'</svg><div class="chart-label">'+lines.map(([n],i)=>'<span class="key '+(i?'alt':'')+'">'+safe(n)+'</span>').join("")+'</div>';
 }
 put("checks",table("Testes de reprodução",["Comparação","Pares","Nulos divergentes","Fora do limite","Erro máximo"],Object.entries(proof.comparacoes).map(([k,r])=>[k,num(r.pares),r.ausencias_divergentes,r.acima_tolerancia,r.erro_maximo.toExponential(2).replace(".",",")])));
 const odds=proof.tabela_15;
 put("logit",table("Associações históricas",["Perda","Eventos","Sem porte","Com porte"],[0,5,10].map(k=>{
   const a=odds.filter(r=>r.limiar===k);
   return [k?"≥ "+k+"%":"Qualquer queda",a[0].eventos,...[false,true].map(b=>a.find(r=>r.porte===b).truncada.replace(".",","))];
 })));
 put("counts",[["Municípios",names.size,"Paraná"],["Registros",num(rows.length),"18 anos por município"],["Com índice",num(rows.filter(M.complete).length),"Três ausências em 2008"],["Com FF",num(rows.filter(r=>Number.isFinite(r[3])).length),"Inclui tratamentos"]].map(m=>metric(...m)).join(""));
 put("annual",table("Disponibilidade",["Ano","IVEEM","FF"],years.map(y=>[y,yearRows(y).filter(M.complete).length,yearRows(y).length])));
 put("flags",table("Sinalizadores",["Sinalizador","Registros"],Object.entries(flags).map(([k,l])=>[l,rows.filter(r=>r[7].includes(k)).length])));
 put("dictionary",table("Campos",["Campo","Interpretação"],[["Código IBGE","Texto com sete dígitos"],["Ano","Ano-base do município"],...dims.map((d,i)=>[d,labels[i]]),["IVEEM","Média dos quatro componentes com pesos iguais"],["Marcas","Lista de ressalvas desta versão"]],"left")+note("Farol, Nova Prata do Iguaçu e Pato Branco têm FF em 2008. A classificação CNAE incompleta impede o cálculo de CP, BSOF, DEXT e IVEEM."));
 $("hash").textContent="SHA-256 · "+hash;
 put("rho",table("Teste de Spearman",["Episódio","Municípios","ρ","Valor p"],[["2007–09",2007],["2013–16",2013],["2019–20",2019]].map(([k,y])=>{
   const r=review.recalculos[y];return [k,r.n,fmt(r.rho),fmt(r.p_bilateral_assintotico)];
 })));
 put("answer-language",languageList.map(a=>opt(...a)).join(""));
 function renderAnswers(){
   const l=$("answer-language").value;
   $("question").placeholder=answers[l].find(a=>a[0]==="M164")[1];
   $("question").dir="auto";
   put("answers",answers[l].map(([id,q,a],i)=>'<details lang="'+l+'" dir="auto" '+(!i?"open":"")+'><summary>'+safe(q)+'</summary><p>'+safe(a)+'</p><small>'+id+'</small></details>').join(""));
 }
 $("answer-language").onchange=()=>{put("reply","");renderAnswers();};
 function syncAnswerLanguage(){
   const lang=window.IVEEM_LANGUAGE?.locale;
   if(answers[lang])$("answer-language").value=lang;
   $("answer-language").onchange();
 }
 syncAnswerLanguage();
 document.addEventListener("iveem:languagechange",syncAnswerLanguage);
 $("try-marie").onsubmit=e=>{
   e.preventDefault();
   const q=$("question").value.trim(),locale=$("answer-language").value;
   const [id,question,answer]=answers[locale].find(a=>a[0]==="M164");
   const matches=window.IVEEM_MARIE_PURPOSE(q,locale)||q===question;
   $("reply").translate=!matches;
   $("reply").lang=matches?locale:"pt-BR";$("reply").dir="auto";
   put("reply",matches?note(answer):note("O teste abrange somente a criação do índice. Experimente perguntar por que criar um novo índice se já existe o IDHM.",true));
 };
 $("matrix").onclick=()=>save("\uFEFF"+matrix.replace(/^\uFEFF/,""),"IVEEM-Marie-catalogo.csv");
 put("city",cities.map(([id,name])=>opt(id,name)).join(""));
 put("year",years.map(y=>opt(y,y)).reverse().join(""));
 const params=new URLSearchParams(location.search);
 $("city").value=names.has(params.get("municipio"))?params.get("municipio"):"4106902";
 $("year").value=years.includes(+params.get("ano"))?params.get("ano"):"2023";
 put("weights",dims.map((d,i)=>'<div class="controls"><label class="slider" for="w'+i+'">'+labels[i]+'<output id="weight'+i+'" for="w'+i+'"></output></label><input type="range" min="0" max="100" step="1" id="w'+i+'" value="25"></div>').join(""));
 const controls=dims.map((_,i)=>$("w"+i));
 const getWeights=()=>controls.map(e=>+e.value);
 function lab(c,y){
   const a=yearRows(y),obs=row(c,y),rawWeights=getWeights(),s=M.sensitivity(a,rawWeights);
   $("lab-title").textContent=names.get(c)+" · "+y;
   controls.forEach((el,i)=>{$("weight"+i).textContent=el.value+" → "+(s?(s.w[i]*100).toFixed(1).replace(".",",")+"%":"—");});
   $("export-sim").disabled=!s;
   if(!s){
     put("local",note("Escolha pelo menos um peso positivo para calcular o cenário.",true));
     for(const id of ["lab-chart","lab-warning","aggregate"])put(id,"");
   }else{
     const x=M.scenario(obs,s.w);
     put("local",pair("Publicado",fmt(obs[6]),"Simulação",fmt(x))+(x===null?note("IVEEM ausente por CNAE incompleta. A simulação mantém a lacuna.",true):note("Diferença no índice do município em pontos = "+signed(x-obs[6]))));
     const l=years.map(k=>row(c,k)),series=l.map(r=>M.scenario(r,s.w));
     put("lab-chart",chart([["Publicado",l.map(r=>r[6])],["Simulação",series]],"IVEEM de 2006 a 2023 em "+names.get(c))+
       '<details><summary>Valores por ano</summary>'+table("Série do cenário",["Ano","Publicado","Simulado","Diferença"],l.map((r,i)=>[r[1],fmt(r[6]),fmt(series[i]),signed(delta(series[i],r[6]))]))+'</details>');
     $("lab-warning").textContent="Séries idênticas se sobrepõem. A comparação atravessa a mudança fiscal de 2018 e a transição RAIS/eSocial.";
     put("aggregate","<h3>Paraná · "+s.n+" municípios com índice em "+y+"</h3>"+metrics([
       ["Média simulada",fmt(s.sim),"Publicada em "+fmt(s.base)],["Mudança média",fmt(s.mae),"Em valor absoluto"],["Maior mudança",fmt(s.max),"Em valor absoluto"],["Spearman",fmt(s.rho),"Associação entre posições"]
     ])+note("Simulação exploratória. Os escores da série publicada permanecem intactos."));
   }
   put("omit-table",table("Sensibilidade por exclusão",["Retirar","Média","Mudança média absoluta","Máxima absoluta","Spearman"],dims.map((d,i)=>{
     const t=M.sensitivity(a,dims.map((_,j)=>+(i!==j)));
     return [d,fmt(t.sim),fmt(t.mae),fmt(t.max),fmt(t.rho)];
   })));
 }
 $("export-sim").onclick=()=>{
   const w=M.weights(getWeights()),y=+$("year").value;
   if(!w)return;
   csv("IVEEM-simulacao-"+y,["versao","natureza","codigo_ibge","municipio","ano",...dims.map(d=>"peso_"+d),"publicado","simulado","delta","marcas"],yearRows(y).map(r=>{
     const v=M.scenario(r,w);return [filename,"simulação exploratória",r[0],names.get(r[0]),y,...w,r[6],v,delta(v,r[6]),r[7].join(" | ")];
   }));
 };
 controls.forEach(el=>el.oninput=()=>render());
 function setWeights(w){controls.forEach((el,i)=>el.value=w[i]);render();}
 $("reset").onclick=()=>setWeights([25,25,25,25]);
 $("omit").onclick=()=>setWeights([1,0,1,1]);
 const notesByCity={
   "Guaratuba/2023":"A DCA arquivada reproduz o resultado. Uma consulta posterior registra R$ 350 mil adicionais em Transferência Especial da União. A série conserva a edição do estudo.",
   "Terra Boa/2021":"Recuperação documentada nas contas do TCE-PR/SIM após rejeição das rubricas originais.",
   "Miraselva/2023":"Recuperação documentada com receita corrente do TCE-PR e receita tributária detalhada no Siconfi.",
   "Jataizinho/2017":"O confronto documental fiscal continua pendente.",
   "Godoy Moreira/2019":"O RREO arquivado corrobora a conta. A documentação da recuperação permanece parcial."
 };
 for(const k of ["Paranaguá/2007","Pinhais/2007","Inajá/2008","Colombo/2009","Pato Branco/2012"])notesByCity[k]="Valor FINBRA original rejeitado. A confirmação contábil independente permanece pendente.";
 function fiscalNotes(r){
   const list=r[7].filter(k=>/^(FF_|A03_|A06_|CLASSIFICACAO_)/.test(k)).map(k=>flags[k]);
   if(r[7].includes("A03_DOCUMENTACAO_INCOMPLETA")){
     const [code,year]=r;
     list.push(code==="4117503" && year===2023?"Falta a receita tributária no RREO. A FF usa a DCA.":
       r[7].includes("FF_RECUPERADA")||r[7].includes("FF_AJUSTADA")?"A DCA não contém o par de contas necessário à conferência. Consulte o tratamento da FF.":"O RREO não trouxe linhas nas duas modalidades consultadas. A FF usa a DCA.");
   }
   if(r[7].includes("FF_AJUSTADA"))list.push("O uso de mediana no ajuste do RREO não demonstra equivalência contábil.");
   const extra=notesByCity[names.get(r[0])+"/"+r[1]];
   if(extra)list.push(extra);
   return list;
 }
 const renderLedger=await contasMunicipais({$,put,note,table,fmt,num,safe,opt,csv,signed,names,row,rows,M,filename,contas});
 function renderThresholds(c,y){
   const button=$("thresholds-csv");
   button.hidden=true;button.onclick=null;
   if(y<2015){
     put("thresholds-output",note("Simulações fiscais disponíveis de 2015 a 2023."));
     return;
   }
   const {limiares,alteracoes}=window.IVEEM_LIMIARES;
   const base=row(c,y)[3],alternatives=alteracoes[c+"/"+y];
   const results=limiares.map((t,i)=>{
     const adjusted=alternatives?.[i]??base,diff=adjusted-base;
     return [t,adjusted,diff,diff/4];
   });
   const labels=["Limiar","FF no cenário","Mudança na FF","Mudança no IVEEM"];
   put("thresholds-output",table("Quanto o critério fiscal altera o resultado?",labels,
     results.map(([t,f,d,id])=>[fmt(t,2),fmt(f,6),signed(d),signed(id)]))+
     (alternatives?"":note("A FF é igual nos cinco cenários deste município e ano.")));
   button.hidden=false;
   button.onclick=()=>csv("IVEEM-limiares-"+c+"-"+y,
      ["versao","codigo_ibge","municipio","ano","limiar","ff_cenario","mudanca_ff","mudanca_iveem"],
      results.map(r=>[filename,c,names.get(c),y,...r]));
 }
 function fiscal(c,y){
   renderThresholds(c,y);
   renderLedger(c,y);
   const all=years.map(year=>M.fiscal(rows,c,year)),v=all[y-2006];
   const notes=fiscalNotes(row(c,y));
   const gap=Math.abs(v.gap)<.0001?"praticamente na mediana":v.gap>0?"acima da mediana":"abaixo da mediana";
   put("fiscal-summary",metrics([
    ["FF de "+safe(names.get(c)),fmt(v.ff),"Exercício de "+y],
    ["Mediana municipal",fmt(v.med),v.n+" municípios com FF"],
    ["Parcela tributária implícita",fmt(v.implied,2)+"%","100 × (1 − FF)"],
    ["Variação em um ano",signed(v.annual),v.annual===null?"Início da série":"FF de "+y+" menos "+(y-1)]
   ]));
   put("fiscal-chart",chart([[names.get(c),all.map(d=>d.ff)],["Mediana",all.map(d=>d.med)]],"Fragilidade fiscal e mediana por ano, de 2006 a 2023"));
   put("fiscal-notes","<p>Em "+y+", a FF de "+safe(names.get(c))+" ficou "+gap+" dos municípios do Paraná. A diferença, em pontos de FF, foi de "+signed(v.gap)+".</p><p>"+(v.contribution===null?"O IVEEM está ausente. A FF segue disponível de forma isolada.":"A contribuição aritmética da dimensão para o IVEEM foi de "+fmt(v.contribution)+" ponto, com peso de 25%.")+"</p>"+(notes.length?note(notes.join(" • "),true):note("Sem ressalva fiscal específica nas marcas consultadas. Isso não confirma que todos os valores foram observados diretamente."))+"<p class='sub'>A participação é implícita no escore tratado. Ela não separa todas as transferências nem avalia solvência.</p>");
   const records=all.map((t,i)=>[years[i],t.ff,t.med,t.gap,t.implied,t.annual,t.contribution,fiscalNotes(row(c,years[i])).join(" | ")]);
   put("fiscal-data",table("Série fiscal de "+names.get(c),["Ano","FF","Mediana","Diferença","RT/RC implícita","Variação anual","FF × 0,25","Ressalvas"],records.map(([year,ff,med,gap,rt,annual,part,msg])=>[year,fmt(ff),fmt(med),signed(gap),fmt(rt,2)+"%",signed(annual),fmt(part),msg||"—"])));
   $("export-fiscal").onclick=()=>csv("IVEEM-fiscal-"+c,["versao","codigo_ibge","municipio","ano","ff","mediana_ff","ff_menos_mediana","participacao_tributaria_implicita_pct","variacao_anual_ff","contribuicao_ff","ressalvas"],records.map(r=>[filename,c,names.get(c),...r]));
 }
 function similarity(c,y){
   const ref=row(c,y),all=M.neighbors(rows,c,y);
   const top=all.slice(0,+$("peers-count").value);
   const empty=top.length===0;
   $("peer-box").hidden=empty;$("export-peers").disabled=empty;
   $("peers-info").textContent=empty?"Perfil incompleto.":"Comparação de "+names.get(c)+" com "+all.length+" outros municípios em "+y+".";
   if(empty){
     put("peers",note("Em "+y+", "+names.get(c)+" tem apenas FF disponível. Para calcular a distância, selecione outro ano ou município.",true));
     put("peer","");put("bars","");put("diffs","");$("export-peers").onclick=null;return;
   }
   const displayRow=(r,d)=>[names.get(r[0]),d,...r.slice(2,7).map(v=>fmt(v))];
   put("peers",table("Perfis do ano",["Município","Distância",...dims,"IVEEM"],[displayRow(ref,"Referência"),...top.map(t=>displayRow(t.r,fmt(t.dist,5)))])+
     '<p class="sub">A menor distância indica o perfil mais próximo nas quatro dimensões. Os resultados usam precisão integral antes da exibição.</p>');
   put("peer",top.map(({r})=>opt(r[0],names.get(r[0]))).join(""));
   function comparePeer(){
     const {r,dif,dist}=top.find(t=>t.r[0]===$("peer").value);
     const a=names.get(c),b=names.get(r[0]),squared=dif.map(x=>x*x),ss=squared.reduce((s,x)=>s+x,0);
     const highest=Math.max(...squared);
     const important=dims.filter((_,i)=>squared[i]===highest);
     const label=(v,other)=>'<div class="bar-row"><div class="rail"><i class="'+(other?"alt":"")+'" style="width:'+(100*v)+'%"></i></div><span>'+fmt(v)+'</span></div>';
     put("bars",'<div class="chart-label"><span class="key">'+safe(a)+'</span><span class="key alt">'+safe(b)+'</span></div>'+dims.map((d,i)=>'<div class="bars"><b>'+labels[i]+'</b>'+label(ref[i+2],false)+label(r[i+2],true)+'</div>').join("")+'<p class="sub">Todas as barras usam uma escala de zero a um.</p>');
     const explain=ss===0?"Os quatro componentes são idênticos.":"Maior participação na distância ao quadrado em "+important.join(" + ")+".";
     const marks=t=>t[7].map(k=>flags[k]).join(", ");
     put("diffs",'<p>'+safe(b)+' menos '+safe(a)+' em '+y+'. Diferenças expressas em pontos de cada componente.</p>'+table("Participação nas diferenças",["Dimensão","Diferença","Parcela do quadrado"],dims.map((d,i)=>[d,signed(dif[i]),ss>0?fmt(100*squared[i]/ss,1)+"%":"—"]))+
       note("Distância = "+fmt(dist,5)+". "+explain)+[ref,r].map(t=>marks(t)?'<p class="sub"><b>'+safe(names.get(t[0]))+"</b> · "+safe(marks(t))+'</p>':"").join(""));
   }
   $("peer").onchange=comparePeer;comparePeer();
   $("export-peers").onclick=()=>csv("IVEEM-similaridade-"+c+"-"+y,
    ["versao","ano","metodo","ibge_base","nome_base","ibge_par","nome_par","distancia",...dims.map(d=>d+"_base"),...dims.map(d=>d+"_par"),...dims.map(d=>"delta_"+d),"marcas_base","marcas_par"],
    top.map(({r,dif,dist})=>[filename,y,"raiz da média dos quadrados das diferenças",c,names.get(c),r[0],names.get(r[0]),dist,...ref.slice(2,6),...r.slice(2,6),...dif,ref[7].join("|"),r[7].join("|")]));
 }
 $("peers-count").onchange=()=>render();
 function renderBulletin(){
   const issue=M.bulletin(rows,2006,2023),before=M.bulletin(rows,2006,2021),[dd,du,ud,uu]=issue.counts;
   const [cp,ff,bs,de,iv]=issue.values;
   const contribution=ff.contribution/iv.avg*100;
   if(issue.n!==399||[dd,du,ud,uu].join()!=="343,39,15,2"||fmt(iv.start)!=="0,5758"||fmt(iv.end)!=="0,5393"||
      fmt(before.values[4].end)!=="0,5429"||fmt(iv.avg)!=="-0,0365"||fmt(ff.contribution)!=="-0,0097"||
      contribution.toFixed(1)!=="26.7"||cp.contribution>=Math.min(ff.contribution,bs.contribution,de.contribution)){
      put("boletim",note("O boletim está indisponível porque os controles da edição não conferem com a série.",true));return;
   }
   put("issue-head",[
    ["Municípios",issue.n,"2006 e 2023 completos"],["Queda da FF",ff.down,"Fragilidade fiscal menor"],
    ["Queda do IVEEM",iv.down,"Índice menor"],["Direções opostas",du+ud,"FF e IVEEM"]
   ].map(x=>metric(...x)).join(""));
   put("cross",table("Sentidos de mudança",["Municípios","IVEEM caiu","IVEEM subiu","Total"],[["FF caiu",dd,du,dd+du],["FF subiu",ud,uu,ud+uu],["Total",dd+ud,du+uu,issue.n]]));
   put("pieces",table("Médias e decomposição",["Dimensão","2006","2023","Mudança média","Contribuição ao índice"],issue.values.map((v,i)=>[dims[i]||"IVEEM",fmt(v.start),fmt(v.end),signed(v.avg),fmt(v.contribution,6)]))+
    '<p class="sub">Contribuição de cada dimensão = mudança média ÷ 4. Pequenas diferenças na soma dos valores exibidos decorrem da precisão de apresentação.</p>');
   const selected=issue.pairs.filter(t=>t.change[1]<0&&t.change[4]>0).sort((a,b)=>names.get(a.code).localeCompare(names.get(b.code),"pt-BR"));
   put("opposite",table("Casos de FF menor e índice maior",["Município","CP ÷ 4 (Δ)","FF ÷ 4 (Δ)","BSOF ÷ 4 (Δ)","DEXT ÷ 4 (Δ)","Δ IVEEM"],selected.map(t=>[names.get(t.code),...t.change.slice(0,4).map(v=>signed(v/4)),signed(t.change[4])])));
   $("issue-export").onclick=()=>csv("IVEEM-boletim-2006-2023",["versao","codigo_ibge","municipio","ff_2006","ff_2023","iveem_2006","iveem_2023","delta_ff","delta_iveem",...dims.map(d=>"contribuicao_"+d),"marcas_2006","marcas_2023"],issue.pairs.map(t=>[filename,t.code,names.get(t.code),t.a[3],t.b[3],t.a[6],t.b[6],t.change[1],t.change[4],...t.change.slice(0,4).map(v=>v/4),t.a[7].join("|"),t.b[7].join("|")]));
   $("issue-text").onclick=()=>save([...$("boletim").querySelectorAll("h2,.intro,.edition,.story")].map(n=>n.innerText).join("\n\n"),"Boletim-IVEEM-2006-2023.txt","text/plain");
 }
 renderBulletin();
 // A URL mantém os filtros nas seções municipais.
 const actions={similaridade:similarity,fiscal:fiscal,laboratorio:lab};
 const links=[...document.querySelectorAll("#app nav a")];
 function render(focus=false){
   const active=links.find(a=>a.hash===location.hash)||links[0],page=active.hash.slice(1);
   const c=$("city").value,y=+$("year").value;
   for(const a of links){
     $(a.hash.slice(1)).hidden=a!==active;
     if(a===active)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current");
   }
   $("selection").hidden=!actions[page];
   if(!embedded&&actions[page]){
     const url=new URL(location.href);
     url.searchParams.set("municipio",c);url.searchParams.set("ano",y);
     history.replaceState(null,"",url);
     $("consult-city").href="/consulta/?municipio="+c+"&inicio="+y+"&fim="+y;
   }
   put("municipio-info","<b>IBGE "+c+" · "+y+"</b>"+(M.complete(row(c,y))?"IVEEM publicado em "+fmt(row(c,y)[6]):"IVEEM indisponível"));
   if(actions[page])actions[page](c,y);
   if(focus){
     $(page).querySelector("h2").focus({preventScroll:true});
     document.querySelector("nav").scrollIntoView({block:"start",behavior:"instant"});
   }
 }
 for(const el of [$("city"),$("year")])el.onchange=()=>render();
 addEventListener("hashchange",()=>render(true));
 addEventListener("popstate",()=>{
   const query=new URLSearchParams(location.search),code=query.get("municipio"),year=query.get("ano");
   if(!embedded&&names.has(code)&&years.includes(+year)){
     $("city").value=code;$("year").value=year;render();
   }
 });
 $("state").textContent="Integridade da série confirmada";
 $("app").hidden=false;
 render(!!location.hash);
})().catch(e=>{
 document.getElementById("state").textContent="Não foi possível validar os dados. Recarregue a página para tentar novamente.";
 document.getElementById("app").hidden=true;
 console.error(e);
});
