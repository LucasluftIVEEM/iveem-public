"use strict";
const fs=require("node:fs"),assert=require("node:assert/strict");
const M=require("../analises/analise.js");
const data=JSON.parse(fs.readFileSync("data/iveem.json","utf8"));
const y=n=>data.filter(r=>r[1]===n);
const city=(code,year)=>data.find(r=>r[0]===code&&r[1]===year);
assert.equal(M.weights([0,0,0,0]),null);
assert.equal(M.weights([1,-1,2,3]),null);
assert.equal(M.weights([0,NaN,0,1]),null);
assert.deepEqual(M.weights([0,2,0,2]),[0,.5,0,.5]);
assert.equal(M.spearman([2,2,2],[1,2,3]),null);
assert.equal(M.spearman([1,2,2],[2,1,1]),-1);
assert.equal(M.median([2,6,1,4]),3);
assert.equal(M.median([]),null);
for(const r of data){
 assert.equal(M.scenario(r,M.weights([25,25,25,25])),r[6]);
 assert.equal(M.scenario(r,[0,1,0,0]),r[6]===null?null:r[3]);
}
for(let n=2006;n<=2023;n++){
 const obs=y(n),v=M.sensitivity(obs,[1,1,1,1]);
 assert.equal(v.n,n===2008?396:399);assert.equal(v.rho,1);assert.equal(v.max,0);
 for(let i=0;i<4;i++){
   const s=M.sensitivity(obs,[0,1,2,3].map(j=>Number(i!==j)));
   const dif=obs.filter(M.complete).map(r=>Math.abs((r[2]+r[3]+r[4]+r[5]-r[i+2])/3-r[6]));
   assert.ok(Math.abs(s.max-Math.max(...dif))<1e-12);
   assert.ok(Math.abs(s.mae-M.mean(dif))<1e-12);
 }
}
console.log("Robustez conferida em 18 anos e 72 cenários de exclusão.");
for(let year=2006;year<=2023;year++){
 const refs=y(year).map(r=>r[3]).sort((a,b)=>a-b);
 for(const code of y(year).map(r=>r[0])){
  const r=city(code,year),f=M.fiscal(data,code,year);
  assert.equal(f.med,refs[199]);
  assert.equal(f.n,399);
  assert.equal(f.contribution,r[6]===null?null:r[3]/4);
  assert.equal(f.annual,year===2006?null:r[3]-city(code,year-1)[3]);
  assert.ok(Math.abs(f.implied+100*r[3]-100)<1e-10);
 }
}
assert.equal(M.fiscal(data,"4107553",2008).contribution,null);
console.log("FF, mediana, participação e variação conferidas.");
const fixture=[["A",2023,0,0,0,0,0,[]],["C",2023,1,0,0,0,.25,[]],["B",2023,0,1,0,0,.25,[]],["D",2022,0,0,0,0,0,[]]];
assert.deepEqual(M.neighbors(fixture,"A",2023).map(x=>[x.r[0],x.dist]),[["B",.5],["C",.5]]);
assert.deepEqual(M.neighbors(data,"4118501",2008),[]);
let distances=0;
for(let yr=2006;yr<=2023;yr++){
 const a=y(yr);
 for(const r of a.filter(M.complete)){
  const candidates=M.neighbors(a,r[0],yr);
  assert.equal(candidates.length,yr===2008?395:398);
  assert.equal(new Set(candidates.map(t=>t.r[0])).size,candidates.length);
  for(const [i,t] of candidates.entries()){
   distances++;
   assert.equal(t.r[1],yr);
   for(let k=0;k<4;k++)assert.equal(t.dif[k],t.r[k+2]-r[k+2]);
   assert.notEqual(t.r[0],r[0]);
   assert.ok(t.dist>=0&&t.dist<=1);
   if(i>0)assert.ok(t.dist>=candidates[i-1].dist);
   assert.ok(Math.abs(t.dist-Math.hypot(...t.dif)/2)<1e-12);
  }
 }
}
assert.equal(distances,17*399*398+396*395);
console.log("Similaridade conferida nos 18 anos, inclusive empates, perfis ausentes e",distances,"distâncias direcionais.");
const issue=M.bulletin(data,2006,2023);
assert.equal(issue.n,399);
assert.deepEqual(issue.counts,[343,39,15,2]);
assert.equal(issue.values[4].down,358);
assert.equal(issue.values[1].down,382);
assert.equal(M.bulletin(data,2008,2023).n,396);
assert.ok(Math.abs(issue.values.slice(0,4).reduce((s,d)=>s+d.contribution,0)-issue.values[4].avg)<1e-12);
assert.ok(Math.abs(issue.values[1].contribution/issue.values[4].avg-.26700841608035)<1e-12);
for(const p of issue.pairs){
 assert.ok(Math.abs(p.change.slice(0,4).reduce((s,x)=>s+x/4,0)-p.change[4])<1e-12);
 if(p.change[1]<0&&p.change[4]>0)assert.ok(p.change[0]+p.change[2]+p.change[3]>-p.change[1]);
}
console.log("Boletim conferido, incluindo os 39 casos de direções opostas.");

global.window={};
require("../analises/limiares.js");
const {limiares,decisoes,n,alteracoes}=window.IVEEM_LIMIARES;
assert.deepEqual(limiares,[.01,.02,.03,.04,.05]);
assert.deepEqual(decisoes,[[202,4,47],[84,4,47],[49,4,47],[32,4,47],[26,4,47]]);
const annualFiscal=data.filter(r=>r[1]>=2015);
assert.equal(n,3591);
assert.equal(n,annualFiscal.length);
assert.equal(Object.keys(alteracoes).length,176);
const changes=limiares.map(()=>0);
for(const [code,year,,ff] of annualFiscal){
 const scores=alteracoes[code+"/"+year]||limiares.map(()=>null);
 assert.equal(scores.length,5);
 assert.equal(scores[1],null);
 scores.forEach((value,i)=>{
   if(value===null)return;
   assert.ok(Number.isFinite(value)&&value>=0&&value<=1&&Math.abs(ff-value)>1e-10);
   changes[i]++;
 });
}
assert.deepEqual(changes,[118,0,35,52,58]);
console.log("Verificadas",n*5,"posições de cenário e 176 pares com variação fiscal.");
