'use strict';
const D=globalThis.RATES, L=globalThis.LabSolver,$=s=>document.getElementById(s),fmt=(n,places=2)=>new Intl.NumberFormat('en-PH',{minimumFractionDigits:places,maximumFractionDigits:places}).format(n),
peso=(c,dec=2)=>(c<0?'−':'')+'₱'+fmt(Math.abs(c)/100,dec),amt=c=>peso(c,c%100?2:0),
ink=['#963b23','#353933','#5b655e','#4d5e71','#735940'],ids=D.banks.map(b=>b.id),elem=(tag,cl,txt)=>{let e=document.createElement(tag);if(cl)e.className=cl;if(txt!==undefined)e.textContent=txt;return e;};
let active=null,frame=0,baseName='',lastConfig='';
function cents(str){const s=String(str).trim();if(!/^(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?$/.test(s))return NaN;let [whole,sub='']=s.replace(/,/g,'').split('.');let v=Number(whole)*100+Number(sub.padEnd(2,'0'));return Number.isSafeInteger(v)?v:NaN;}
function integer(e){let s=e.value;return /^\d+$/.test(s)?Number(s):NaN;}
function makeInputs(){
 const end=new Date(D.end+'T00:00:00Z'),start=new Date(D.start+'T00:00:00Z'),n=(end-start)/864e5+1,sd=new Intl.DateTimeFormat('en-PH',{year:'numeric',month:'short',day:'numeric',timeZone:'UTC'});
 const niceBP=v=>Number((v/100).toFixed(2))+'%';
 $('taxDisplay').textContent=niceBP(D.tax_bp);
 $('editionDate').textContent=new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'}).format(start);
 for(const [k,label] of [['wallet','Existing account: wallet boost'],['new','Eligible new user']])$('mode').querySelector('[value="'+k+'"]').textContent=label+' ('+niceBP(D.boosts[k].bands[0].bp)+')';
 $('days').max=n;$('days').value=n;$('maxday').textContent=n+' days';$('dates').textContent='Rate period: '+sd.format(start)+' to '+sd.format(end)+', inclusive. Promotional rates stop at the end of their dated terms. Tax assumes an eligible resident individual. Check your own eligibility.';
 for(const [i,b] of D.banks.entries()){
 let row=elem('div','bankopt'),lab=elem('label'),ch=elem('input');ch.type='checkbox';ch.checked=true;ch.id='use-'+b.id;lab.append(ch,' '+b.name);let tx=elem('input');tx.id='count-'+b.id;tx.type='number';tx.min=0;tx.max=100;tx.placeholder='same';tx.setAttribute('aria-label',b.name+' outgoing transfer count override');row.append(lab,tx);$('bankOptions').append(row);
 let o=elem('option',null,b.name+' only');o.value=b.id;$('basebank').append(o);
 let sr=elem('div','src'),rates=b.bands.map(s=>(s.bp/100).toFixed(2)+'%').join(' → ');sr.append(elem('b',null,b.name+': '),' '+rates+' p.a., actual/'+b.basis+'. ');b.sources.forEach((id,j)=>{const a=elem('a',null,id);a.href=D.sources[id].url;if(j)sr.append(', ');sr.append(a)});$('sources').append(sr);
 }
 let tax=elem('a',null,niceBP(D.tax_bp)+' tax: '+D.tax_source);tax.href=D.sources[D.tax_source].url;$('sources').append(tax);
 $('dslider').value=Math.round(1000*Math.log10(cents($('deposit').value)/D.min_cents));
}
function config(){return {days:integer($('days')),mode:$('mode').value,drag:cents($('cost').value),enabled:ids.filter(id=>$('use-'+id).checked),transfers:ids.map(id=>$('count-'+id).value===''?integer($('tx')):integer($('count-'+id)))};}
const queue=()=>{if(!frame)frame=requestAnimationFrame(()=>{frame=0;draw()});};
function renderCurve(calc,amount,r,b,q){
 let svg=$('curve'),w=Math.max(240,svg.clientWidth),h=svg.clientHeight||210,ml=53,mr=16,mt=17,mb=33,x0=D.min_cents,x1=D.max_cents,span=Math.log(x1/x0),xl=(v)=>ml+(w-ml-mr)*Math.log(v/x0)/span,ref=s=>b==='best'?s.single:s.single_by[b];let points=[amount,x0,x1,10000000,100000000];for(let i=0;i<=70;i++)points.push(Math.round(x0*Math.exp(span*i/70)));points=[...new Set(points)].sort((a,b)=>a-b);
 const arr=points.map(k=>{let result=k===amount?r:calc(k),s=ref(result);return [k,s?L.round(result.best.net-s.net,result.den)/100:0]});let vMax=Math.max(0,...arr.map(a=>a[1])),raw=Math.max(1,vMax)/2,pow=10**Math.floor(Math.log10(raw)),t=[1,2,2.5,5,10].map(v=>v*pow).find(v=>v>=raw),top=2*t,y=v=>mt+(h-mb-mt)*(1-v/top);
 svg.setAttribute('viewBox','0 0 '+w+' '+h);svg.replaceChildren();let add=(name,attrs,txt)=>{let n=document.createElementNS('http://www.w3.org/2000/svg',name);for(let [k,v] of Object.entries(attrs))n.setAttribute(k,v);if(txt!==undefined)n.textContent=txt;svg.append(n);return n;};
 add('title',{},'Extra net earnings versus '+baseName);for(const v of [0,t,top]){add('line',{x1:ml,y1:y(v),x2:w-mr,y2:y(v),stroke:'#c4c1b5'});add('text',{x:ml-6,y:y(v)+4,'text-anchor':'end'},'₱'+new Intl.NumberFormat('en-PH',{notation:v>=10000?'compact':'standard',maximumFractionDigits:2}).format(v));}
 const ticks=w<500?[[500000,'5k'],[10000000,'100k'],[500000000,'5m']]:[[500000,'5k'],[2000000,'20k'],[10000000,'100k'],[50000000,'500k'],[100000000,'1m'],[500000000,'5m']];
 for(const [v,l] of ticks){let xx=xl(v);add('line',{x1:xx,x2:xx,y1:h-mb,y2:h-mb+4,stroke:'#8c887b'});add('text',{x:xx,y:h-12,'text-anchor':v===x1?'end':v===x0?'start':'middle'},'₱'+l);}
 let path=arr.map(([x,v],i)=>(i?'L':'M')+xl(x).toFixed(2)+' '+y(v).toFixed(2)).join(' ');add('path',{d:path+' L'+xl(x1)+' '+(h-mb)+' L'+xl(x0)+' '+(h-mb)+' Z',fill:'#eee5da'});add('path',{d:path,fill:'none',stroke:'#963b23','stroke-width':2.6});
 let z=arr.find(a=>a[0]===amount);add('line',{x1:xl(amount),x2:xl(amount),y1:y(z[1]),y2:h-mb,stroke:'#5c5a50','stroke-dasharray':'3 3'});add('circle',{cx:xl(amount),cy:y(z[1]),r:5.5,fill:'#f8f6ef',stroke:'#963b23','stroke-width':3});svg.setAttribute('aria-label','Extra earnings versus '+baseName+' at '+amt(amount)+': '+peso(Math.round(z[1]*100))+'.');
}
function draw(){try{
 const q=config(),amount=cents($('deposit').value),cmp=$('basebank').value,calc=L.prepare(D,q),r=calc(amount);
 for(let o of $('basebank').options)o.disabled=o.value!=='best'&&!r.single_by[o.value];
 let b=cmp==='best'||r.single_by[cmp]?cmp:'best';$('basebank').value=b;const bench=b==='best'?r.single:r.single_by[b];if(!bench)throw Error('No feasible single-bank benchmark.');const i=bench.allocation.findIndex(x=>x),nm=D.banks[i].name;baseName=b==='best'?'best single bank':nm;
 $('error').hidden=true;$('results').hidden=false;$('curveSec').hidden=false;$('dval').textContent=q.days;$('dslider').value=Math.round(1000*Math.log10(amount/D.min_cents));$('cslider').value=Math.min(1000,q.drag/100);
 $('eligtext').textContent=q.mode==='wallet'?'The wallet boost requires ₱35,000 in qualifying spend. Enter only the extra cost beyond purchases you already planned.':q.mode==='new'?'The December offer requires signup and upgrade, at least ₱1,000 in wallet cash-in and a qualifying savings deposit.':'The base rate has no mission cost.';
 $('profit').textContent=peso(L.round(r.best.net,r.den));let delta=L.round(r.best.net-bench.net,r.den);const tiny=r.best.net>bench.net&&delta===0;$('gain').textContent=tiny?'<₱0.01':(delta>0?'+':'')+peso(delta);$('gainLabel').textContent='above '+nm+' alone';$('principal').textContent=amt(amount);$('sheet-title').textContent='The '+amt(amount)+' split';
 $('ledger').replaceChildren();$('strips').replaceChildren();
 D.banks.forEach((bank,j)=>{let c=r.best.allocation[j],isAvail=!!r.single_by[bank.id],row=elem('div','row'+(c?'':' zero')),left=elem('div','left'),dot=elem('span','dot');row.setAttribute('role','listitem');dot.setAttribute('aria-hidden','true');dot.style.setProperty('--c',ink[j]);let names=elem('div'),sub=!q.enabled.includes(bank.id)?'Excluded by you':!isAvail?'Transfer count not feasible':bank.product;names.append(elem('b',null,bank.name),elem('span','account',sub));left.append(dot,names);row.append(left,elem('span','amt',amt(c)));$('ledger').append(row);if(c){let strip=elem('span');strip.style.width=(c/amount*100)+'%';strip.style.backgroundColor=ink[j];strip.dataset.bank=bank.name;strip.dataset.amount=amt(c);$('strips').append(strip);}});
 const bands=[...$('strips').children],showAmounts=bands.every(band=>band.getBoundingClientRect().width>205);for(const band of bands){const w=band.getBoundingClientRect().width;if(w>101){let label=elem('b',null,band.dataset.bank);if(showAmounts)label.textContent+=' · '+band.dataset.amount;band.append(label);}}
 const act=counterOf(r.best.allocation),fee=D.banks.reduce((n,z,i)=>n+(r.best.allocation[i]?Math.max(0,q.transfers[i]-z.free_transfers)*z.fee_cents:0),0),cost=r.best.used_boost?q.drag:0;
 $('explain').textContent=(act===1?'One account is enough.':tiny?'The exact split wins by less than one centavo; the difference rounds to zero.':'The model funds '+act+' accounts.')+' Transfer fees: '+amt(fee)+'. Extra mission cost: '+amt(cost)+'. '+(r.best.used_boost?'Maya earns its boost.':q.mode==='base'?'Maya uses its base rate.':'The model skips the boost.');
 $('benchmark').textContent='All '+amt(amount)+' in '+nm+' earns '+peso(L.round(bench.net,r.den))+' over '+q.days+(q.days===1?' day.':' days.')+' The difference is rounded once, after subtraction.';
 active={q,r,amount,bench,nm,baseName,fee,cost,delta,tiny};renderCurve(calc,amount,r,b,q);
 }catch(e){active=null;$('sheet-title').textContent='Your deposit split';$('results').hidden=true;$('curveSec').hidden=true;$('error').hidden=false;$('error').textContent=e.message;}}
const counterOf=a=>a.filter(x=>x>0).length;
function snap(){if(!active)return;const {q,r,amount,bench,nm,baseName,fee,cost,delta,tiny}=active,c=document.createElement('canvas');c.width=1200;c.height=880;let g=c.getContext('2d');g.fillStyle='#f8f6ef';g.fillRect(0,0,1200,880);
 const tx=(txt,x,y,font,color='#292921')=>{g.fillStyle=color;g.font=font;g.fillText(txt,x,y);},line=(y)=>{g.fillStyle='#c4c1b5';g.fillRect(60,y,1080,1);};
 tx('Peso Split',60,66,'42px Georgia');tx('Rate snapshot: '+D.start+' to '+D.end,630,65,'23px Arial');line(90);
 tx(amt(amount)+' to allocate',60,164,'60px Georgia');tx(peso(L.round(r.best.net,r.den))+' net earnings',60,234,'50px Georgia','#963b23');tx((tiny?'<₱0.01':(delta>0?'+':'')+peso(delta))+' vs '+nm+' alone ('+peso(L.round(bench.net,r.den))+')',60,280,'30px Georgia');line(312);
 D.banks.forEach((b,i)=>{let yy=356+i*57;g.fillStyle=r.best.allocation[i]?ink[i]:'#c4c1b5';g.fillRect(61,yy-17,9,17);tx(b.name,85,yy,'29px Georgia');g.textAlign='right';tx(amt(r.best.allocation[i]),1140,yy,'28px Consolas');g.textAlign='left';line(yy+16);});
 tx(q.days+' earning days; '+Number((D.tax_bp/100).toFixed(2))+'% tax; '+amt(fee)+' transfer fees; '+amt(cost)+' mission cost incurred',60,670,'23px Arial');
 tx('Maya: '+(q.mode==='base'?'base only':q.mode==='wallet'?'wallet boost eligible':'new-user boost eligible')+'; '+(r.best.used_boost?'boost used':'not used')+'; entered cost '+amt(q.drag),60,710,'23px Arial');
 tx('Feasible in this model: '+D.banks.filter(b=>r.single_by[b.id]).map(b=>b.name).join(', '),60,750,'22px Arial');
 tx('Outgoing counts, in shown bank order: '+q.transfers.join(' / '),60,786,'22px Arial');
 tx('Constant principal. Accrual estimate, not a bank posting or personal advice.',60,839,'22px Arial','#5c5a50');
 c.toBlob(blob=>{if(!blob)return;const a=elem('a');a.href=URL.createObjectURL(blob);a.download='peso-split-snapshot.png';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),2000);},'image/png');
}
makeInputs();document.addEventListener('input',e=>{if(e.target===$('dslider')){const v=Math.round(D.min_cents*10**(Number(e.target.value)/1000)/100)*100;$('deposit').value=fmt(v/100,0);}if(e.target===$('cslider'))$('cost').value=e.target.value;queue();});document.addEventListener('change',queue);$('export').addEventListener('click',snap);window.addEventListener('resize',queue);draw();
