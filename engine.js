"use strict";
const base={price:120000,saved:40000,pay:3000,n:24,inflation:5,cash:3,debt:7,salary:35000,reserve:true,stable:true,tolerant:true,flexible:false,name:'First bike'};

// Event dates are month ends. Each example starts from the original plan.
const events={base:[0,'Original plan'],dip:[18,'Equity falls 15%'],rally:[12,'Equity rises 25%'],price:[12,'First year price rises 10%'],rate:[6,'Repo rate falls 0.50 pp'],raise:[12,'Salary rises 20%'],pause:[12,'Two months without pay'],credit:[9,'Credit spreads widen'],miss:[12,'One missed deposit'],early:[12,'A bonus covers the target']};

// a = savings, b = debt, w = target debt share, c = this month’s contribution.
function run(p=base,id='base',updated=null,reject=false){
 const t=events[id][0],n=p.n,priceAt=k=>id==='price'&&k>=12?p.price*1.1*(1+p.inflation/100)**((k-12)/12):p.price*(1+p.inflation/100)**(k/12);
 if(t>=n)throw Error("Event must precede the goal.");
 function cap(monthsLeft) {
   if (!p.stable || !p.reserve || !p.tolerant || monthsLeft <= 6) return 0;
   if (monthsLeft <= 12) return 0.5;
   if (monthsLeft > 24 && p.flexible) return 0.9;
   return 0.8;
 }
 let w=cap(n),a=p.saved*(1-w),b=p.saved*w;
 let rows=[];
 for(let i=0;i<=n;i++){
   let c=i===0?0:i>t&&updated!==null?updated:p.pay;
   if(i>t&&((id==='pause'&&i<=t+2)||(id==='miss'&&i===t+1)||(id==='early'&&!reject)))c=0;
   // Apply growth to the existing balance, then add the end-of-month deposit.
   if(i){
     a=a*Math.pow(1+p.cash/100,1/12)+(1-w)*c;
     b=b*Math.pow(1+(p.debt-(i>t&&id==='rate'?.25:0))/100,1/12)+w*c;
   }
   const prior=w,before=a+b;
   if(i===t&&id==='credit')b*=.98;
   if(i===t&&id==='early')a+=Math.max(0,priceAt(n)-a-b);
   // Declining skips this review only. It cannot reverse a missed payment or a loss.
   if(!(reject&&i===t)&&([24,12,6].includes(n-i)||(i===t&&['pause','early'].includes(id)))){
     w=['pause','early'].includes(id)&&i>=t&&!reject?0:cap(n-i);
     if(w!==prior||i===t&&id==='early'){let v=a+b;b=v*w;a=v-b}
   }
   rows.push({i,c,a,b,w,prior,before,v:a+b,price:priceAt(i)});
 }
 return rows;
}

function result(p=base,id='base',reject=false){
 const t=events[id][0],rows=run(p,id,null,reject),goal=rows.at(-1).price,fv=rows.at(-1).v;
 // For a fixed path, final value is linear in each remaining monthly deposit.
 // Two runs, with zero and one rupee, give the intercept and the slope.
 const test=x=>run(p,id,x,reject).at(-1).v;
 const z=test(0),coef=test(1)-z,gap=goal-fv;
 const need=z>=goal-1e-7?0:coef>1e-7?Math.ceil((goal-z)/coef-1e-7):null;
 // After the deadline keep the money in savings and update the price each month.
 let alt=null,altV=fv,altP=goal;
 for(let i=p.n;i<=36;i++){
    if(altV+1e-7>=altP){alt=i;break}
    altV=altV*(1+p.cash/100)**(1/12)+p.pay;altP=altP*(1+p.inflation/100)**(1/12)
 }
 return {rows,e:rows[t],t,fv,goal,need,gap,alt,altV,altP};
}
if(typeof module!=='undefined')module.exports={run,result,base,events}
