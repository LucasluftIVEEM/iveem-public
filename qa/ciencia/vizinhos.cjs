"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs");
require("../../ciencia/modelos.js");
const a=global.IVEEM_SCIENCE,d=require("../../ciencia/ibge.json"),cities=Object.keys(d).sort();
const near=a.study(d),out=["ibge;perfil;vizinho;distancia"],totals={};
for(const mode of ["all","population","sector"]){
 const matrix=new Map();
 let same=0;
 for(const c of cities){
  const rows=near(c,mode);
  assert.equal(rows.length,398);
  assert.equal(new Set(rows.map(r=>r.code)).size,398);
  const measure=new Map();
  let prev=0;
  for(const r of rows){
   assert.notEqual(r.code,c);
   assert.ok(Number.isFinite(r.distance)&&r.distance>=prev);
   if(matrix.has(r.code))assert.equal(matrix.get(r.code).get(c),r.distance);
   measure.set(r.code,r.distance);
   prev=r.distance;
  }
  matrix.set(c,measure);
  const {code,distance}=rows[0];
  if(d[c].regiao===d[code].regiao)same++;
  out.push([c,mode,code,distance.toFixed(9)].join(";"));
 }
 totals[mode]={distancias:399*398,mais_proximo_na_mesma_regiao:same};
}
const bad=structuredClone(d);
bad[cities[0]].densidade=0;
assert.throws(()=>a.study(bad));
assert.throws(()=>near("9999999"));
const equal=structuredClone(d);
equal[cities[2]]=equal[cities[1]]=equal[cities[0]];
assert.deepEqual(a.study(equal)(cities[0]).slice(0,2).map(r=>r.code),cities.slice(1,3));
fs.writeFileSync('ciencia/05-vizinhos.csv',out.join("\n")+"\n");
console.log(JSON.stringify(totals));
