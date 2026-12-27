"use strict";
const fs=require("node:fs"),assert=require("node:assert/strict");
require("../../ciencia/modelos.js");
const a=globalThis.IVEEM_SCIENCE,flows=require("../../ciencia/08-fluxos.json"),data=require("../../ciencia/ibge.json");
const rows=require("../../data/iveem.json");
let n=0,skipped=0,missing=0,cases=0,sector=0;
for(const [c,year,cp,ff,bs,de,index] of rows){
 const row=flows[c][year-2006];
 if(!row){skipped++;continue}
 n++;
 if(index===null)missing++;
 for(const tax of [-50,0,50])for(const tr of [-50,0,50])for(const other of [-50,0,50]){
  const {base,sim}=a.finance(row,[tax,tr,other]);
  assert.ok(Math.abs(ff-base[4])<1e-10);
  assert.equal(index,base[5]);
  if(!tax&&!tr&&!other)assert.deepEqual(base,sim);
  assert.equal(sim[3],sim[0]+sim[1]+sim[2]);
  assert.ok(sim[4]>=0&&sim[4]<=1);
  if(index===null)assert.equal(sim[5],null);
  else assert.ok(Math.abs(sim[5]-(cp+sim[4]+bs+de)/4)<1e-10);
  if(!tax&&!other)assert.ok((sim[4]-base[4])*tr>=0);
  if(!tr&&!other)assert.ok((sim[4]-base[4])*tax<=0);
  cases++;
 }
}
for(const r of Object.values(data)){
 for(const i of [-50,0,50])for(const j of [-50,0,50])for(const k of [-50,0,50])for(const l of [-50,0,50]){
  const rates=[i,j,k,l],{base,sim}=a.sectors(r.vab2021,rates);
  assert.equal(sim[4]-base[4],rates.reduce((s,p,t)=>s+p*r.vab2021[t+1]*1000,0));
  if(!i&&!j&&!k&&!l)assert.deepEqual(base,sim);
  sector++;
 }
}
assert.deepEqual([n,skipped,missing],[7044,138,3]);
for(const v of [51,-51,NaN,Infinity,1.5])assert.throws(()=>a.finance([900,100,700,.3],[0,v,0]));
assert.throws(()=>a.finance(null,[0,0,0]));
assert.throws(()=>a.finance([3,2,2,0],[0,0,0]));
console.log(JSON.stringify({diretos:n,bloqueados:skipped,sem_indice:missing,cenarios_receitas:cases,cenarios_vab:sector,entradas_invalidas_bloqueadas:7},null,2))
