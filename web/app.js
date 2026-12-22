(function freight(){
'use strict'
const rows=__RECORDS__,flags=__FLAGS__
const $=id=>document.getElementById(id),fmt=n=>n.toLocaleString('en-US'),money=n=>n==null?'—':(n/100).toLocaleString('en-US',{style:'currency',currency:'USD'}),pct=(n,d)=>d?(100*n/d).toFixed(2)+'%':'—'
const sum=(a,k)=>a.reduce((t,r)=>t+r[k],0)
const months='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ')
const palette={'Delivered':'#2858dd','Delayed':'#ef9048','In Transit':'#14a695','Lost':'#d8526c','Returned':'#8b78ce'}
const nav=[...document.querySelectorAll('nav button')]
const titles=['Network overview','Carrier performance','Route analysis','Data quality','Shipment register']
const state={page:0,mode:'Shipments',sort:'Delayed',index:0,search:'',issue:'',saving:5}
const filters={carrier:'All carriers',hub:'All origins',city:'All destinations',month:'All months'}
for(const r of rows)r.month=months[+r.sent.slice(5,7)-1]
const unique=(a,k)=>[...new Set(a.map(r=>r[k]))].sort()
$('filters').innerHTML=Object.entries(filters).map(([key,label])=>`<select id="${key}" aria-label="${label.slice(4)}"><option value="">${label}</option>${(key==='month'?months:unique(rows,key)).map(v=>`<option>${v}</option>`).join('')}</select>`).join('')+'<button id="reset" class="link">Reset</button><small class="right" id="count"></small>'
let selection=[]
function stats(a){
 const priced=a.filter(r=>r.cents!==null),cost=priced.length?sum(priced,'cents'):null
 const count=v=>a.filter(r=>r.status===v).length
 return {n:a.length,cost,priced:priced.length,mile:priced.length?cost/sum(priced,'miles'):null,
 delayed:count('Delayed'),delivered:count('Delivered'),lost:count('Lost'),flags:a.filter(r=>r.flags.length).length}
}
const paths=['M3 7l9-4 9 4v10l-9 4-9-4z M3 7l9 5 9-5 M12 12v9 M8 5l9 5','M3 5h18v14H3z M3 10h18 M6 15h4','M3 17L9 11l4 4 8-9 M15 6h6v6','M12 3a9 9 0 1 0 .1 0 M12 7v6l4 2']
const cards=items=>`<div class="cards">${items.map(([l,n,s],i)=>`<article class="kpi"><span><svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="${paths[i]}"/></svg>${l}</span><strong>${n}</strong><small>${s}</small></article>`).join('')}</div>`
const link=(l,k,v)=>`<button class="link" data-${k}="${v}">${l}</button>`
const segment=(k,opts)=>`<div class="segment">${opts.map(o=>`<button data-${k}="${o}" aria-pressed="${state[k]===o}">${o}</button>`).join('')}</div>`
const panel=(title,body,act='')=>`<article><div class="title"><h2>${title}</h2>${act}</div>${body}</article>`
const table=(cols,data)=>`<div class="scroll" tabindex="0"><table><thead><tr>${cols.map(c=>`<th scope="col">${c}</th>`).join('')}</tr></thead><tbody>${data.map(a=>`<tr>${a.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
function chart(a){
 const spend=state.mode==='Spend'
 const data=months.map(month=>stats(a.filter(r=>r.month===month)))
 const vals=data.map(v=>spend?v.cost:v.n)
 const val=v=>spend?money(v):fmt(v)
 const top=Math.max(...vals),step=Math.max(1,Math.ceil(top/4/(spend?10000:5)))*(spend?10000:5)
 if(!top)return '<p>No recorded spend for this selection.</p>'
 const hint=i=>`${months[i]} · ${fmt(data[i].n)} shipments · ${money(data[i].cost)} recorded · ${data[i].delayed} delayed`
 return `<div class="graph">${[0,1,2,3,4].map(i=>`<div class="grid" style="bottom:${25*i}%"><span>${spend?'$'+fmt(step*i/100):fmt(step*i)}</span></div>`).join('')}${vals.map((v,i)=>`<button data-month="${months[i]}" data-hint="${hint(i)}" title="${hint(i)}" aria-label="${hint(i)}" ${data[i].n?'':'disabled'}><i class="${v===top?'peak':''}" style="height:${100*v/(4*step)}%"></i><label>${months[i]}</label></button>`).join('')}</div><div class="hint" id="hint">${hint(vals.indexOf(top))}</div>`
}
function ring(a,s){
 let end=0
 const counts=Object.keys(palette).map(k=>[k,a.filter(r=>r.status===k).length])
 const stops=counts.map(([k,n])=>`${palette[k]} ${end}% ${(end+=100*n/s.n)}%`)
 return `<div class="ring" style="background:conic-gradient(${stops})"><div><strong>${pct(s.delivered,s.n)}</strong><small>Delivered</small></div></div>`+counts.map(([k,n])=>`<button class="legend" data-status="${k}" ${n?'':'disabled'}><i style="background:${palette[k]}"></i>${k}<b class="right">${fmt(n)}</b><small>${pct(n,s.n)}</small></button>`).join('')
}
function breakdown(a,key){
 const groups=unique(a,key).map(k=>({k,...stats(a.filter(r=>r[key]===k))}))
 const value=g=>state.sort==='Spend'?g.cost||0:state.sort==='Delay share'?g.delayed/g.n:g.delayed
 groups.sort((x,y)=>value(y)-value(x)||y.n-x.n)
 return table([key==='carrier'?'Carrier':'Destination','Shipments','Delayed','Delay share','Lost','Recorded cost','Cost / mi','Missing costs'],groups.map(g=>[
 link(g.k,key,g.k),g.n,g.delayed,`<span class="meter"><i style="width:${100*g.delayed/g.n}%"></i></span>${pct(g.delayed,g.n)}`,g.lost,money(g.cost),money(g.mile),g.n-g.priced]))
}
const order=()=>segment('sort',['Delayed','Delay share','Spend'])
function summary(a,s){
 return cards([['Shipments',fmt(s.n),`${unique(a,'carrier').length} carriers · ${unique(a,'city').length} destinations`],['Recorded spend',money(s.cost),`${s.n-s.priced} missing costs`],['Cost per mile',money(s.mile),`${fmt(s.priced)} priced shipments`],['Delayed share',pct(s.delayed,s.n),`${s.delayed} marked delayed`]])+
 `<div class="pair">${panel('Monthly activity',`<small>Select a month to filter the report.</small>${chart(a)}`,segment('mode',['Shipments','Spend']))}${panel('Shipment status',ring(a,s),link('View records ↗','page',4))}</div>`+
 panel('Carrier comparison',breakdown(a,'carrier'),link('Compare carriers →','page',1))+
 `<div class="note"><b>${s.flags} shipments need a data check.</b> Resolve incomplete costs or dates before using totals to review carrier contracts. ${link('Inspect flags →','page',3)}</div>`
}
function carriers(a,s){
 return panel('Carrier comparison',`<p>Compare the number delayed with its share of shipments. Select a carrier to inspect its records.</p>${breakdown(a,'carrier')}`,order())+
 `<div class="note"><h2>Cost scenario</h2><p>Filter to the carrier or route you want to review. Apply a hypothetical reduction to recorded spend while holding volume fixed.</p>
 <label>Reduction <input type="range" id="saving" min="0" max="20" value="${state.saving}"> <output id="scenario"></output></label>
 <p>${s.n-s.priced} missing costs excluded. The estimate assumes every included charge is eligible.</p></div>`+
 panel('Review before renegotiating',`<p>Check route mix, shipment weight and the largest charges in the register. The file provides no contract rates or service commitments.</p>${link('View routes →','page',2)}`)
}
function routes(a){
 const lanes=new Map()
 for(const r of a){const k=r.hub+' → '+r.city;if(!lanes.has(k))lanes.set(k,[]);lanes.get(k).push(r)}
 const ranked=[...lanes].map(([k,g])=>({k,...stats(g)})).sort((x,y)=>y.n-x.n||y.delayed-x.delayed||x.k.localeCompare(y.k))
 return panel('Busiest routes',`<p>Showing ${Math.min(10,ranked.length)} of ${ranked.length} warehouse–destination pairs. Select a route for the shipment register.</p>`+table(['Route','Shipments','Delayed','Delay share','Recorded cost','Cost / mile'],ranked.slice(0,10).map(g=>[link(g.k,'lane',g.k),g.n,g.delayed,pct(g.delayed,g.n),money(g.cost),money(g.mile)])))+
 `<div style="margin-top:18px">${panel('Destinations',breakdown(a,'city'),order())}</div>`
}
function quality(a,s){
 const groups=flags.map(f=>a.filter(r=>r.flags.includes(f)))
 return cards(groups.map((g,i)=>[flags[i],g.length,`${pct(g.length,s.n)} of selection`]))+
 panel('Reconciliation queue',`<p>${s.flags} unique shipments have at least one flag. An order can appear in multiple groups. The original values stay in the export.</p>`+
 table(['Issue','Rows','Suggested check'],groups.map((g,i)=>[link(flags[i],'issue',flags[i]),g.length,['Reconcile the carrier invoice','Confirm status and event history','Verify both date fields','Check unit and scale entry'][i]])),link('All flagged rows →','issue','Flagged'))+
 `<div class="note">A missing delivery date can be valid for an open shipment. Verify status before correcting it. These flags identify records to inspect.</div>`
}
const headers=['Shipment_ID','Origin_Warehouse','Destination','Carrier','Shipment_Date','Delivery_Date','Weight_kg','Cost','Status','Distance_miles','Transit_Days','Review_flags']
function register(){
 const n=selection.length,offset=state.index*15
 $('matches').textContent=fmt(n)+' records'
 $('results').innerHTML=n?table(['Shipment','Sent','Origin','Destination','Carrier','Status','Cost','Miles','kg','Delivery date','Transit days','Review flags'],selection.slice(offset,offset+15).map(r=>[r.id,r.sent,r.hub,r.city,r.carrier,r.status,money(r.cents),fmt(r.miles),r.kg,r.end||'—',r.days,r.flags.join(' · ')||'—']))+
 `<div class="pages"><button data-step="-1" ${offset?'':'disabled'}>Previous</button>${offset+1}–${Math.min(n,offset+15)} of ${fmt(n)}<button data-step="1" ${offset+15>=n?'disabled':''}>Next</button></div>`:'<p>No records match. Clear the search or reset the filters.</p>'
}
function render(searchOnly=false){
 const a=rows.filter(r=>Object.keys(filters).every(k=>!$(k).value||$(k).value===r[k]))
 const s=stats(a)
 selection=a
 if(state.page===4)selection=a.filter(r=>(!state.status||r.status===state.status)&&(!state.issue||(state.issue==='Flagged'?r.flags.length:r.flags.includes(state.issue)))&&r.id.toLowerCase().includes(state.search.trim().toLowerCase())).sort((x,y)=>(y.cents??-1)-(x.cents??-1))
 $('count').textContent=`${fmt(selection.length)} of ${fmt(rows.length)} shipments`
 $('export').disabled=!selection.length
 if(searchOnly){register();return}
 tabsUpdate()
 $('title').textContent=titles[state.page]
 const page4=()=>panel('Shipment detail',`<div class="row"><input id="search" type="search" placeholder="Find shipment ID" aria-label="Shipment ID"><select id="status" aria-label="Status"><option value="">All statuses</option>${Object.keys(palette).map(k=>`<option>${k}</option>`).join('')}</select><select id="issue" aria-label="Review flag"><option value="">All records</option>${['Flagged',...flags].map(f=>`<option>${f}</option>`).join('')}</select><small id="matches"></small></div><div id="results"></div>`)
 $('content').innerHTML=a.length?[summary,carriers,routes,quality,page4][state.page](a,s):'<article>No shipments match these filters. Use Reset to restore the full sample.</article>'
 if(!a.length)return
 if(state.page===4){
  for(const k of ['search','status','issue']){$(k).value=state[k]||'';$(k).oninput=e=>{state[k]=e.target.value;state.index=0;render(true)}}
  register()
 }
 if(state.page===1){
  const calc=()=>{state.saving=+$('saving').value;$('scenario').textContent=state.saving+'% · '+(s.cost==null?'No costs recorded':money(Math.round(s.cost*state.saving/100))+' potential savings')}
  $('saving').oninput=calc;calc()
 }
}
function tabsUpdate(){nav.forEach((b,i)=>b.setAttribute('aria-current',i===state.page?'page':'false'))}
function go(page,props={}){
 Object.assign(state,{page,index:0,issue:'',status:'',search:''},props)
 render();window.scrollTo(0,0)
}
nav.forEach((b,i)=>b.onclick=()=>go(i))
for(const k in filters)$(k).onchange=()=>{state.index=0;render()}
$('reset').onclick=()=>{for(const k in filters)$(k).value='';go(state.page,{mode:'Shipments',sort:'Delayed',saving:5})}
$('content').onclick=e=>{
 const b=e.target.closest('button')
 if(!b)return
 const d=b.dataset
 if(d.page)go(+d.page)
 else if(d.status||d.issue)go(4,{...d})
 else if(d.lane){[$('hub').value,$('city').value]=d.lane.split(' → ');go(4)}
 else if(d.carrier||d.city){const k=d.city?'city':'carrier';$(k).value=d[k];go(4)}
 else if(d.month){$('month').value=d.month;render()}
 else if(d.step){state.index+=+d.step;register()}
 else if(d.sort||d.mode){Object.assign(state,d);render()}
}
for(const event of ['mouseover','focusin'])$('content').addEventListener(event,e=>{const b=e.target.closest('[data-hint]');if(b)$('hint').textContent=b.dataset.hint})
$('export').onclick=()=>{
 const csv=[headers,...selection.map(r=>[r.id,'Warehouse_'+r.hub,r.city,r.carrier,r.sent,r.end,r.kg,r.cents==null?'':(r.cents/100).toFixed(2),r.status,r.miles,r.days,r.flags.join(' | ')])].map(line=>line.join(',')).join('\r\n')
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));a.download='freight-selection.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
render()
})()
