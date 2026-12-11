/* Exact centavo optimizer. Independent algorithm from the Fraction-based Python vertex oracle. */
(function(root,f){const lib=f();if(typeof module==='object'&&module.exports)module.exports=lib;else root.LabSolver=lib;})(globalThis,()=>{
'use strict';
const gcd=(a,b)=>b?gcd(b,a%b):a,lcm=(a,b)=>a/gcd(a,b)*b;
const isInt=(x,lo,hi)=>Number.isSafeInteger(x)&&x>=lo&&x<=hi;
const round=(n,den)=>{let a=n<0n?-n:n;const k=(2n*a+den)/(2n*den);return Number(n<0n?-k:k);};
const counter=(a)=>a.filter(x=>x>0).length;
function better(a,b){if(!b)return true;if(a.net!==b.net)return a.net>b.net;const n=counter(a.allocation),m=counter(b.allocation);if(n!==m)return n<m;if(a.used_boost!==b.used_boost)return !a.used_boost;for(let i=0;i<a.allocation.length;i++)if(a.allocation[i]!==b.allocation[i])return a.allocation[i]>b.allocation[i];return false;}
function prepare(d,q){
const {days,mode,drag,transfers,enabled}=q, banks=d.banks, ids=banks.map(b=>b.id), span=(Date.parse(d.end)-Date.parse(d.start))/864e5+1;
const limit=q.max_banks===undefined?banks.length:q.max_banks;
if(!isInt(limit,1,banks.length))throw Error('Choose a funded-bank limit from 1 to '+banks.length+'.');
if(!isInt(days,1,span)||!['base',...Object.keys(d.boosts)].includes(mode)||!isInt(drag,0,100000000)||!Array.isArray(transfers)||transfers.length!==5||!transfers.every(x=>isInt(x,0,100))||!Array.isArray(enabled)||!enabled.length||new Set(enabled).size!==enabled.length||!enabled.every(x=>ids.includes(x)))throw Error('Choose at least one bank and valid scenario inputs.');
const lc=banks.reduce((v,b)=>lcm(v,BigInt(b.basis)),1n),den=lc*100000000n;
const lists=banks.map((b,idx)=>{
 let list=[{lo:0,hi:0,s:0n,k:0n,boost:false}]; if(!enabled.includes(b.id)||(b.max_daily_tx!==null&&transfers[idx]>b.max_daily_tx))return list;
 const profs=[{...b,boost:false}];if(d.boosts[mode]?.bank===b.id)profs.push({...d.boosts[mode],boost:true,min_cents:Math.max(b.min_cents,d.boosts[mode].min_cents)});
 const fee=Math.max(0,transfers[idx]-b.free_transfers)*b.fee_cents;
 for(let p of profs){let prev=0,accrued=0n;
  for(let seg of p.bands){let hi=seg.through??d.max_cents,lo=Math.max(p.min_cents,prev),s=BigInt(days)*BigInt(10000-d.tax_bp)*BigInt(seg.bp)*(lc/BigInt(b.basis));
   if(lo<=hi) list.push({lo,hi,s,k:accrued-BigInt(prev)*s-BigInt(fee+(p.boost?drag:0))*den,boost:p.boost});
   accrued+=BigInt(hi-prev)*s;prev=hi;
  }
 }return list;});
 const boxes=[];function walk(i,box){if(i<lists.length){for(const z of lists[i])walk(i+1,[...box,z]);return;}const low=box.map(z=>z.lo),lo=low.reduce((a,b)=>a+b),hi=box.reduce((a,z)=>a+z.hi,0);if(!hi||lo>d.max_cents)return;
 const order=box.map((_,i)=>i).sort((a,b)=>box[a].s===box[b].s?a-b:(box[a].s>box[b].s?-1:1));
 boxes.push({box,low,lo,hi,order,fixed:box.reduce((v,z)=>v+z.s*BigInt(z.lo)+z.k,0n),boost:box.some(z=>z.boost)});
 }walk(0,[]);
 return function solve(deposit){
 if(!isInt(deposit,d.min_cents,d.max_cents))throw Error('Deposit must be between ₱5,000 and ₱5,000,000, to the centavo.');
 let best=null,single=null,single_by={};for(const t of boxes){
 if(deposit<t.lo||deposit>t.hi)continue;let rem=deposit-t.lo,net=t.fixed,a=[...t.low];for(let i of t.order){if(!rem)break;let v=Math.min(t.box[i].hi-a[i],rem);a[i]+=v;rem-=v;net+=BigInt(v)*t.box[i].s;}
 const res={net,allocation:a,used_boost:t.boost};const funded=counter(a);if(funded<=limit&&better(res,best))best=res;
 if(funded===1){const id=ids[a.findIndex(x=>x>0)];if(better(res,single_by[id]))single_by[id]=res;if(better(res,single))single=res;}
 }if(!best)throw Error('No feasible allocation.');return {best,single,single_by,den};};
}
return {prepare,round};
});