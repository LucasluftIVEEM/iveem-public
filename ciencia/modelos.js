"use strict";
// O módulo de cálculo não lê a página. Testes do navegador e de linha de comando usam o mesmo código.
globalThis.IVEEM_SCIENCE=(()=>{
 const check=(ok)=>{if(!ok)throw Error("Dados incompatíveis");};
 const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
 const profile=r=>[r.pop2022,r.densidade,...r.vab2021.slice(1).map(x=>100*x/r.vab2021[0])];
 function study(data){
  const codes=Object.keys(data).sort();
  check(codes.length===399);
  const vectors=codes.map(c=>{
   const [p,d,...s]=profile(data[c]);
   check(p>0&&d>0&&s.length===4&&s.every(x=>Number.isFinite(x)&&x>=0)&&Math.abs(s.reduce((a,b)=>a+b,0)-100)<.05);
   return [Math.log(p),Math.log(d),...s];
  });
  const dev=vectors[0].map((_,i)=>{
   const col=vectors.map(v=>v[i]),avg=mean(col);
   return Math.sqrt(mean(col.map(x=>(x-avg)**2)));
  });
  check(dev.every(x=>x>0&&Number.isFinite(x)));
  return function nearby(key,mode="all"){
   const a=vectors[codes.indexOf(key)];
   check(a&&["all","population","sector"].includes(mode));
   return codes.map((c,i)=>{
    const [p,d,...shares]=a.map((x,j)=>((x-vectors[i][j])/dev[j])**2);
    const dims=mode==="all"?[p,d,mean(shares)]:mode==="sector"?[mean(shares)]:[p,d];
    return {code:c,distance:Math.sqrt(mean(dims))};
   }).filter(r=>r.code!==key).sort((x,y)=>x.distance-y.distance||x.code.localeCompare(y.code));
  };
 }
 function adjust(v,pct){
  check(Number.isSafeInteger(v)&&v>=0&&Number.isInteger(pct)&&Math.abs(pct)<=50);
  check(Number.isSafeInteger(v*(100+pct)));
  return Math.round(v*(100+pct)/100);
 }
 function finance(row,rates){
  check(row?.length===4&&rates.length===3);
  const [rc,rt,tr,index]=row;
  check(rc>0&&rt+tr<=rc&&(index===null||Number.isFinite(index)&&index>=0&&index<=1));
  const amounts=[rt,tr,rc-rt-tr],changed=amounts.map((v,i)=>adjust(v,rates[i]));
  const total=changed.reduce((a,b)=>a+b,0);
  const ff0=1-rt/rc,ff=1-changed[0]/total;
  return {base:[...amounts,rc,ff0,index],sim:[...changed,total,ff,index===null?null:index+(ff-ff0)/4]};
 }
 function sectors(v,rates){
  check(v.length===5&&rates.length===4);
  const [total,...parts]=v.map(n=>n*100000);
  const sim=parts.map((v,i)=>adjust(v,rates[i]));
  const delta=sim.reduce((a,v,i)=>a+v-parts[i],0);
  return {base:[...parts,total],sim:[...sim,total+delta]};
 }
 return {study,profile,finance,sectors};

})();
