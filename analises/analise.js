"use strict";
// Funções sem I/O. A série de entrada permanece intacta.
const Analise = (() => {
 const mean=a=>a.length?a.reduce((s,x)=>s+x,0)/a.length:null;
 const median=a=>{
   if(!a.length)return null;
   const b=[...a].sort((x,y)=>x-y),m=Math.floor(b.length/2);
   return b.length%2?b[m]:(b[m-1]+b[m])/2;
 };
 const complete=r=>!!r&&r.slice(2,7).length===5&&r.slice(2,7).every(Number.isFinite);
 function weights(raw){
   if(raw.length!==4||!raw.every(x=>Number.isFinite(x)&&x>=0))return null;
   const total=raw.reduce((s,x)=>s+x,0);
   return total>0&&Number.isFinite(total)?raw.map(x=>x/total):null;
 }
 function scenario(r,w){
   if(!complete(r)||!w)return null;
   if(w.every(x=>x===.25))return r[6];
   return w.reduce((s,x,i)=>s+x*r[i+2],0);
 }
 function ranks(xs){
   const order=xs.map((x,i)=>({x,i})).sort((a,b)=>a.x-b.x),ans=[];
   for(let i=0;i<xs.length;){
     let j=i+1;
     while(j<xs.length&&order[j].x===order[i].x)j++;
     for(let k=i;k<j;k++)ans[order[k].i]=(i+j+1)/2;
     i=j;
   }
   return ans;
 }
 function spearman(xs,ys){
   if(xs.length!==ys.length||xs.length<2)return null;
   const a=ranks(xs),b=ranks(ys),mid=(a.length+1)/2;
   let xy=0,xx=0,yy=0;
   for(let i=0;i<a.length;i++){
     const x=a[i]-mid,y=b[i]-mid;
     xy+=x*y;xx+=x*x;yy+=y*y;
   }
   return xx&&yy?Math.min(1,Math.max(-1,xy/Math.sqrt(xx*yy))):null;
 }
 function sensitivity(rows,raw){
   const w=weights(raw);
   if(!w)return null;
   const obs=rows.filter(complete),x=obs.map(r=>r[6]),y=obs.map(r=>scenario(r,w));
   const diff=y.map((v,i)=>Math.abs(v-x[i]));
   return {w,n:x.length,base:mean(x),sim:mean(y),mae:mean(diff),max:x.length?Math.max(...diff):null,rho:spearman(x,y)};
 }
 function fiscal(rows,code,year){
   const annual=rows.filter(r=>r[1]===year&&Number.isFinite(r[3]));
   const obs=annual.find(r=>r[0]===code);
   if(!obs)return null;
   const prior=rows.find(r=>r[0]===code&&r[1]===year-1),ff=obs[3];
   const med=median(annual.map(r=>r[3]));
   return {ff,med,n:annual.length,implied:100*(1-ff),gap:ff-med,
    annual:prior&&Number.isFinite(prior[3])?ff-prior[3]:null,contribution:complete(obs)?ff/4:null};
 }
 function neighbors(rows,code,year){
   const target=rows.find(r=>r[0]===code&&r[1]===year);
   if(!complete(target))return [];
   return rows.filter(r=>r[0]!==code&&r[1]===year&&complete(r)).map(r=>{
     const dif=r.slice(2,6).map((v,i)=>v-target[i+2]);
     return {r,dif,dist:Math.sqrt(mean(dif.map(x=>x*x)))};
   }).sort((a,b)=>a.dist-b.dist||a.r[0].localeCompare(b.r[0]));
 }
 function bulletin(rows,start,end){
   const baseline=new Map(rows.filter(r=>r[1]===start&&complete(r)).map(r=>[r[0],r]));
   const pairs=rows.filter(r=>r[1]===end&&complete(r)&&baseline.has(r[0])).map(r=>{
     const a=baseline.get(r[0]),change=r.slice(2,7).map((v,i)=>v-a[i+2]);
     return {code:r[0],a,b:r,change};
   });
   if(!pairs.length||end<=start)throw Error("Intervalo sem pares válidos");
   const values=[0,1,2,3,4].map(i=>{
     const vals=pairs.map(t=>t.change[i]),avg=mean(vals);
     return {start:mean(pairs.map(t=>t.a[i+2])),end:mean(pairs.map(t=>t.b[i+2])),avg,
       contribution:i<4?avg/4:avg,down:vals.filter(v=>v<0).length,up:vals.filter(v=>v>0).length};
   });
   const both=(x,y)=>pairs.filter(t=>Math.sign(t.change[1])===x&&Math.sign(t.change[4])===y).length;
   return {pairs,values,n:pairs.length,counts:[both(-1,-1),both(-1,1),both(1,-1),both(1,1)]};
 }
 return {mean,median,complete,weights,scenario,spearman,sensitivity,fiscal,neighbors,bulletin};
})();
if(typeof module!=="undefined")module.exports=Analise;
