"use strict";
// A saída portátil inclui somente a série de divulgação e recursos públicos ou agregados da revisão.
const fs=require("node:fs"),vm=require("node:vm"),path=require("node:path");
if(!process.argv[2])throw Error("Informe o arquivo HTML de saída");
const read=name=>fs.readFileSync(path.join(__dirname,"..",name),"utf8");
const review=name=>read("analises/"+name);
const window={},ctx=vm.createContext({window});
for(const file of ["portal-catalogo","marie-banca","marie-repertorio","marie-i18n"]){
 vm.runInContext(read("assets/"+file+".js"),ctx);
}
const records=[...window.IVEEM_MARIE_REPERTOIRE,...window.IVEEM_DEFENSE_FAQ];
const langs="pt-BR pt-PT en-US en-GB es fr zh hi ar bn id ur".split(" ");
const answers=Object.fromEntries(langs.map(l=>[l,["M164","M041","M078","M080","B44","B66","A40","B45","A41"].map(id=>{
 const r=l==="pt-BR"?records.find(r=>r.id===id):window.IVEEM_MARIE_MATCHER.record(id,l);
 return [id,r.q,r.a];
})]));
const payload={answers,cities:window.IVEEM_CITIES,raw:read("data/iveem.json"),release:JSON.parse(read("release.json")),
 proof:JSON.parse(review("01-resultados.json")),review:JSON.parse(review("03-resultados.json")),matrix:review("03-matriz.csv")};
if(process.argv[3])payload.contas=fs.readFileSync(process.argv[3],"utf8");
else {
 const manifest=JSON.parse(read("data/receitas/manifesto.json"));
 payload.contas="{"+Object.keys(manifest.anos).map(year=>JSON.stringify(year)+":"+read("data/receitas/"+year+".json").trim()).join(",")+"}";
}
const brand=Buffer.from(read("assets/parana-marca.svg")).toString("base64");
const intent=window.IVEEM_MARIE_PURPOSE.toString();
const script=name=>inlineJS(review(name).replace("../data/receitas/manifesto.json","https://iveem.com.br/data/receitas/manifesto.json"));
const inlineJS=code=>"<script>"+code.replaceAll(/<\/script/gi,"<\\/script")+"</script>";
const lang=["assets/iveem-native-i18n.js","analises/idiomas.js","assets/iveem-language.js"].map(f=>inlineJS(read(f))).join("");
const content=review("index.html").replace(/\?v=20261227-1/g,"")
 .replace(/<script defer src="idiomas[^"]+"><\/script>/,"")
 .replace(/href="(0[135]-[^"]+\.json)"/g,(_,f)=>'download="'+f+'" href="data:application/json;base64,'+Buffer.from(review(f)).toString("base64")+'"').replace('../assets/parana-marca.svg','data:image/svg+xml;base64,'+brand)
 .replace(/<script defer src="\.\.\/assets\/iveem-[^"]+"><\/script>\s*|<link rel="(?:icon|stylesheet)" href="(?:\.\.\/assets\/iveem-language[^"]+|\/favicon.ico)">\s*/g,"")
 .replace("</head>",()=>"<style>"+read("assets/iveem-language.css")+"</style></head>")
 .replace("</body>",()=>lang+"</body>")
 .replaceAll('href="/','href="https://iveem.com.br/')
 .replace('<link rel="stylesheet" href="painel.css">',()=>'<style>'+review("painel.css")+'</style>')
 .replace(/<script src="\.\.\/assets\/marie-[^"]+"><\/script>\s*/g,"")
 .replace('<script src="limiares.js"></script>',()=>script("limiares.js"))
 .replace('<script src="analise.js"></script>',()=>'<script type="application/json" id="review-data">'+JSON.stringify(payload).replaceAll("<","\\u003c")+'</script><script>window.IVEEM_MARIE_PURPOSE='+intent+';</script>'+script("analise.js"))
 .replace('<script src="contas.js"></script>',()=>script("contas.js"))
 .replace('<script src="painel.js"></script>',()=>script("painel.js"));
if(/<script src=|<link rel="stylesheet"/.test(content))throw Error("O arquivo possui dependências externas");
fs.writeFileSync(process.argv[2],content);
