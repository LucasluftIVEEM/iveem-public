"use strict";
async function contasMunicipais({$,put,note,table,fmt,num,safe,opt,csv,signed,names,row,rows,M,filename,contas}){
 const expectedHash="cf6edc53354d4dc695f6779ac46aae8137f73ac2e96f2e25c669c7c561f8dc47";
 const groupNames={rc:"Receitas correntes",rt:"Receita tributária",contr:"Contribuições",pat:"Patrimonial",agro:"Agropecuária",ind:"Industrial",serv:"Serviços",trans:"Transferências correntes",outras:"Outras correntes",cap:"Receitas de capital",iptu:"IPTU",itbi:"ITBI",iss:"ISS / ISSQN",fpm:"FPM",icms:"Cota do ICMS",ipva:"Cota do IPVA"};
 const top=["rt","contr","pat","agro","ind","serv","trans","outras"];
 const groups=["iptu","itbi","iss","fpm","icms","ipva"];
 const norm=t=>String(t).normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
 const cash=x=>Number.isSafeInteger(x)?(x/100).toLocaleString("pt-BR",{style:"currency",currency:"BRL"}):"—";
 const percent=(v,base)=>Number.isFinite(v)&&base>0?fmt(100*v/base,2)+"%":"—";
 let ledger={},request=0,manifest=null;
 const controls=new Map();
 function accounts(c,y){
   const year=ledger[y],a=year.accounts[c],keys={},records=[];
   for(let i=0;i<a.length;i+=2){
     const [stage,label,key]=year.labels[a[i]],v=a[i+1];
     if(key)keys[key]=v;
     records.push({stage,label,key,v});
   }
   return {records,keys,method:year.meta[c]||["direta"]};
 }
 function check(data,year,ref){
   let count=0,withTable=0;
   for(const r of rows){
     if(year&&r[1]!==year)continue;
     const [c,y]=r,b=data[y],packed=b.accounts[c];
     if(!Array.isArray(packed)||packed.length%2)throw Error("Quadro inválido");
     const seen=new Set();
     for(let i=0;i<packed.length;i+=2){
       if(!b.labels[packed[i]]||seen.has(packed[i])||!Number.isSafeInteger(packed[i+1]))throw Error("Conta inválida");
       seen.add(packed[i]);
     }
     count+=packed.length/2;if(packed.length)withTable++;
     const {keys,method}=accounts(c,y),[k,a,d,v,w]=method;
     if(k!=="direta"&&k!=="interp"&&(!Number.isSafeInteger(a)||a<=0||!Number.isSafeInteger(d)))throw Error("Tratamento monetário inválido");
     let f;
     if(k==="direta")f=1-keys.rt/keys.rc;
     else if(k==="interp")f=v+(w-v)*(y-a)/(d-a);
     else if(k==="rreo")f=1-d/a+v;
     else if(["tce","doc","terra","mira","outra","dca"].includes(k))f=1-d/a;
     if(!Number.isFinite(f)||Math.abs(f-r[3])>1e-10)throw Error("A composição da FF não confere");
   }
   if(count!==(ref?.valores??1083993)||withTable!==(ref?.quadros??7139))throw Error("Cobertura inválida");
 }
 async function verify(text,expected){
   const bytes=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(text));
   if(Array.from(new Uint8Array(bytes),x=>x.toString(16).padStart(2,"0")).join("")!==expected)throw Error("Arquivo fiscal de outra edição");
   return JSON.parse(text);
 }
 const manifestHash="99f8db77e209c67e4830c1e36154802331a29d5083fc003245ecfabbe0d33e1d";
 const pending=new Map();
 async function download(path,hash){
   const response=await fetch("../data/receitas/"+path);
   if(!response.ok)throw Error("Não foi possível carregar as contas");
   return verify(await response.text(),hash);
 }
 async function fetchYear(y){
   if(!manifest)manifest=await download("manifesto.json",manifestHash);
   const ref=manifest.anos[y];
   if(manifest.serie!==filename||ref.arquivo!==y+".json")throw Error("Edição fiscal divergente");
   const data=await download(ref.arquivo,ref.sha256);
   if(data.sha256!==ref.arquivo_fonte_sha256||Object.keys(data.accounts).length!==399)throw Error("Cobertura fiscal divergente");
   ledger[y]=data;
   try{check(ledger,y,ref);}catch(e){delete ledger[y];throw e;}
 }
 if(contas){
   ledger=await verify(contas,expectedHash);
   check(ledger);
 }
 function explain(type,a,b,v,w,year){
   if(type==="direta")return "O par de contas do quadro reproduz a FF do estudo, dentro da tolerância de 0,0000000001.";
   if(type==="interp")return "Interpolação entre "+a+" (FF de "+fmt(v,8)+") e "+b+" (FF de "+fmt(w,8)+"). A fração do intervalo até "+year+" é "+(year-a)+"/"+(b-a)+". O escore foi estimado. A interpolação não produz contas contábeis observadas.";
   const origin={
    tce:"Recuperação documental do TCE-PR",doc:"Recuperação em documento oficial",terra:"TCE-PR/SIM após rejeição das rubricas iniciais",
    mira:"Receita corrente do TCE-PR e tributária detalhada do Siconfi",dca:"DCA retificada arquivada e conferida pelo RREO",
    rreo:"RREO do último bimestre convertido à base equivalente bruta",outra:"Receita corrente reconstruída pela soma das rubricas correntes disponíveis no mesmo arquivo"
   }[type];
   const rule=type==="rreo"?" A FF calculada com o RREO é "+fmt(1-b/a,8)+". Soma-se o ajuste mediano de "+(v>0?"+":"")+fmt(v,8)+" ponto, estimado com "+w+" anos. A equivalência é uma aproximação.":"";
   return origin+". O tratamento usa RC de "+cash(a)+" e RT de "+cash(b)+"."+rule;
 }
 function comparison(y){
   if(controls.has(y))return controls.get(y);
   const rates={trans:[],rt:[]};
   for(const c of names.keys()){
     const {keys,method}=accounts(c,y);
     if(method[0]!=="direta"||!(keys.rc>0))continue;
     for(const key of Object.keys(rates))if(Number.isFinite(keys[key]))rates[key].push(100*keys[key]/keys.rc);
   }
   const result=Object.fromEntries(Object.entries(rates).map(([k,a])=>[k,{n:a.length,median:M.median(a)}]));
   controls.set(y,result);return result;
 }
 function interpret(y,k,type){
   if(type!=="direta")return note("O tratamento aplicado à FF difere do cálculo direto com o quadro original ou faltam rubricas. A composição da fonte original deve ser lida separadamente da medida tratada. A comparação de participações foi suspensa para este registro.",true);
   const base=comparison(y),rate=key=>100*k[key]/k.rc;
   let s="<h3>Comparação das participações no ano</h3>";
   for(const key of ["rt","trans"]){
     if(!Number.isFinite(k[key]))continue;
     const diff=rate(key)-base[key].median,axis=key==="rt"?"A parcela tributária":"A parcela de transferências correntes";
     const gap=Math.abs(diff)<.01?"a menos de 0,01 ponto percentual da mediana":fmt(Math.abs(diff),2)+" pontos percentuais "+(diff>0?"acima":"abaixo")+" da mediana";
     s+="<p>"+axis+" ficou "+gap+" de "+fmt(base[key].median,2)+"% ("+base[key].n+" municípios comparáveis).</p>";
   }
   s+='<p class="sub">Referência restrita aos municípios com cálculo direto da FF e a rubrica informada no mesmo ano. Cada município tem o mesmo peso.</p>';
   if(Number.isFinite(k.trans)&&rate("trans")>base.trans.median){
     s+=note("Para aprofundar, confira quais transferências sustentam essa parcela e quais têm destinação vinculada. FPM e ICMS podem reagir de formas diferentes ao ciclo econômico.");
   }else if(rate("rt")>base.rt.median){
     s+=note("Para aprofundar, compare a participação de IPTU, ISS e ITBI. Variações na atividade imobiliária e no setor de serviços afetam essas receitas de maneiras diferentes.");
   }else{
     s+=note("Para aprofundar, confira as contribuições, as receitas patrimoniais e de serviços. Elas ajudam a explicar a composição além dos tributos e repasses.");
   }
   return s;
 }
 async function render(code,y){
   const ticket=++request;
   $("ledger").hidden=true;
   $("source-title").textContent=names.get(code)+" · "+y;
   if(!ledger[y]){
     $("source-status").textContent="Conferindo as contas do exercício…";
     if(!pending.has(y))pending.set(y,fetchYear(y).finally(()=>pending.delete(y)));
     try{await pending.get(y);}
     catch{
       if(ticket===request){
         put("source-status",note("As contas deste ano não puderam ser verificadas. Os escores permanecem disponíveis. Tente novamente.",true)+'<button id="reload-accounts">Tentar novamente</button>');
         $("reload-accounts").onclick=()=>render(code,y);
       }
       return;
     }
   }
   if(ticket!==request)return;
   $("ledger").hidden=false;
   const book=ledger[y],r=row(code,y),{records,keys:k,method}=accounts(code,y),[type,a,b,v,w]=method;
   const stage=book.stage,total=k.rc,rt=k.rt,raw=total>0&&Number.isFinite(rt)?1-rt/total:null;
   const origin=y<2013?"FINBRA · tabela Receita":"Siconfi · DCA, Anexo I-C";
   $("source-title").textContent=names.get(code)+" · "+y+" · "+origin;
   $("source-status").textContent=(y<2013?"Receitas e deduções na estrutura histórica":stage)+" · "+num(records.length)+" valores na fonte original.";
   const sum=top.reduce((s,x)=>s+(k[x]??0),0);
   const diff=Number.isFinite(total)?total-sum:null;
   const ratio=Number.isFinite(raw)?fmt(raw,8):"Indisponível";
   const signedGap=raw===null?"—":signed(r[3]-raw);
   let proof=table("Cálculo da FF",["Conta ou cálculo","Quadro original","Base da FF do estudo"],[
    ["Receita corrente (RC)",cash(total),type==="direta"?cash(total):type==="interp"?"Estimada apenas a FF":cash(a)],
    ["Receita tributária (RT)",cash(rt),type==="direta"?cash(rt):type==="interp"?"Estimada apenas a FF":cash(b)],
    ["FF",ratio,fmt(r[3],8)]
   ]);
   if(!records.length)proof+=note("O arquivo anual não contém o quadro deste município. O tratamento do estudo é apresentado sem inventar valores para as subcontas.",true);
   proof+=note(explain(type,a,b,v,w,y),type!=="direta");
   proof+='<p class="sub">No quadro original, FF = 1 − RT/RC. Diferença entre a FF do estudo e a do quadro em pontos = '+safe(signedGap)+'. O traço indica ausência. Os cálculos usam valores em centavos antes da apresentação.</p>';
   if(diff!==null&&diff!==0){
     proof+=note("Nota de atenção · O total declarado de receitas correntes menos a soma dos oito grupos é "+cash(diff)+". A diferença é compatível com a precisão observada no arquivo. A causa exata não foi confirmada. Mantivemos o total declarado. A FF exibida em quatro casas permanece igual.",true);
   }
   put("reconciliation",proof);
   put("composition",table("Grupos de receitas correntes",["Grupo","Valor","% da RC"],top.map(key=>[groupNames[key],cash(k[key]),percent(k[key],total)]).concat([["Soma informada",top.some(key=>Number.isFinite(k[key]))?cash(sum):"—","—"]]))+
     '<p class="sub">A soma inclui apenas as rubricas informadas. Receitas de capital ficam fora da RC. O valor de capital registrado é '+cash(k.cap)+'.</p>');
   put("breakdown",table("Subcontas",["Subconta","Valor","% da RC"],groups.map(key=>[(key==="fpm"&&y>=2018?"FPM · cota mensal":groupNames[key]),cash(k[key]),percent(k[key],total)]))+
    '<p class="sub">IPTU, ITBI e ISS compõem a receita tributária. As cotas de FPM, ICMS e IPVA estão entre os repasses. As demais subcontas, inclusive cotas adicionais de FPM quando disponíveis, constam do quadro detalhado.</p>');
   put("reading",interpret(y,k,type));
   put("origin","<p>FINBRA e Siconfi, Tesouro Nacional. Quadro de receitas orçamentárias arquivado para "+y+". Valores nominais do exercício. A estrutura de contas varia por ano. Confira a descrição original e a coluna antes de comparar.</p><p>Em 2006–2012, as deduções seguem os nomes do FINBRA. Em 2013, há receitas realizadas e deduções separadas. De 2014 em diante, a referência usa as receitas brutas realizadas. O quadro preserva os sinais declarados.</p><p>Hash SHA-256 do arquivo anual de origem</p><p class='mono'>"+safe(book.sha256)+"</p><p>A conferência do pacote cobriu os 18 anos. Em 43 registros não havia quadro no arquivo anual e em quatro havia apenas parte do par RC/RT. O cálculo fiscal conserva os tratamentos documentados pela pesquisa.</p><p><a href='https://www.tesourotransparente.gov.br/consultas/finbra-financas-municipais'>Tesouro Nacional · FINBRA</a> · <a href='https://siconfi.tesouro.gov.br/siconfi/index.jsf'>Siconfi</a> · <a href='../data/receitas/manifesto.json'>Manifesto anual</a></p>");
   const prev=$("account-peer").value;
   put("account-peer",opt("","Escolha o município")+Array.from(names).filter(([c])=>c!==code).map(a=>opt(...a)).join(""));
   if(prev&&prev!==code)$("account-peer").value=prev;
   function pair(){
     const c2=$("account-peer").value;
     $("pair-csv").hidden=true;
     if(!c2){put("pair-readout",'<p class="sub">Compare a estrutura das receitas em '+y+' usando a mesma coluna do arquivo anual para ambos.</p>');return;}
     const second=accounts(c2,y),k2=second.keys,other=second.method[0];
     const left=names.get(code),right=names.get(c2);
     const direct=type==="direta"&&other==="direta";
     const values=["rc",...top,...groups,"cap"].map(key=>{
       const title=key==="fpm"&&y>=2018?"FPM · cota mensal":groupNames[key];
       const share=(set)=>key==="cap"||!direct||!Number.isFinite(set[key])||!(set.rc>0)?null:100*set[key]/set.rc;
       const s1=share(k),s2=share(k2);
       const dist=s1!=null&&s2!=null?s2-s1:null;
       return [title,k[key],s1,k2[key],s2,dist];
     });
     const calc=direct?note("Diferenças em pontos percentuais, calculadas como "+right+" menos "+left+". A receita de capital não integra o denominador. Compare municípios do mesmo ano sem confundir tamanho e composição.") :
      note("Pelo menos um dos municípios tem tratamento fiscal. Veja as rubricas originais lado a lado. Suspendemos as participações e diferenças para não misturar tratamentos.",true);
     put("pair-readout",calc+table("Receitas por município",["Conta",left,"Parcela",right,"Parcela","Diferença (p.p.)"],
      values.map(([title,x,s1,z,s2,d])=>[title,cash(x),s1===null?"—":fmt(s1,2)+"%",cash(z),s2===null?"—":fmt(s2,2)+"%",d===null?"—":signed(d)]))+
      '<p class="sub">Totais e subcontas se sobrepõem. Valores em reais nominais do quadro original. Ausências aparecem como traço.</p>'+
      (direct?"":'<p class="sub"><b>'+safe(right)+'</b> · '+safe(explain(...[other,second.method[1],second.method[2],second.method[3],second.method[4],y]))+'</p>'));
     $("pair-csv").hidden=false;
     $("pair-csv").onclick=()=>csv("IVEEM-contas-"+code+"-"+c2+"-"+y,
      ["versao","ano","coluna","codigo_1","municipio_1","codigo_2","municipio_2","conta","valor_1_reais","parcela_1_pct","valor_2_reais","parcela_2_pct","diferenca_pp","tratamento_1","tratamento_2"],
      values.map(([key,x,s1,z,s2,d])=>[filename,y,stage,code,left,c2,right,key,x==null?null:x/100,s1,z==null?null:z/100,s2,d,type,other]));
   }
   $("account-peer").onchange=pair;pair();
   const stages=[...new Set(records.map(o=>o.stage))];
   put("stage",opt("","Todas as colunas")+stages.map(s=>opt(s,s)).join(""));
   $("account-search").value="";$("zero-check").checked=false;
   function filter(){
     const s=$("stage").value,term=norm($("account-search").value.trim()),nozero=$("zero-check").checked;
     const part=records.filter(t=>(!s||t.stage===s)&&(!nozero||t.v!==0)&&norm(t.label+" "+(t.key||"")+" "+(groupNames[t.key]||"")).includes(term));
     $("account-count").textContent=part.length+" de "+records.length+" valores. Totais e subcontas podem se sobrepor.";
     put("account-table",part.length?table("Rubricas e valores declarados",["Conta na fonte","Coluna","R$ nominais"],part.map(t=>[t.label,t.stage,cash(t.v)])).replace("<tbody>",'<tbody translate="no">'):note("Nenhuma conta disponível para esta seleção."));
     $("export-accounts").disabled=part.length===0;
     $("export-accounts").onclick=()=>csv("IVEEM-contas-"+code+"-"+y,["versao","codigo_ibge","municipio","ano","fonte","coluna","conta_original","valor_reais","sha256_fonte"],part.map(t=>[filename,code,names.get(code),y,origin,t.stage,t.label,(t.v/100).toFixed(2).replace(".",","),book.sha256]));
   }
   $("stage").onchange=filter;$("account-search").oninput=filter;$("zero-check").onchange=filter;filter();
 }
 return render;
}
