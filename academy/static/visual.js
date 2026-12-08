/* Chart Studio: separate practice history and marks. */
let visualLevel='Beginner',visualId='V-B1',visualResult=null,visualMessage='',visualHint='',visualSolution='',visualTargetVisible=true,visualLastSql=null;
const targetCache=new Map();
const visualKey='ocean-blue-chart-studio-v1';
let visualSaved={drafts:{},history:{},assisted:{}};
try{const previous=JSON.parse(localStorage.getItem(visualKey)||'null');if(previous?.drafts&&previous?.history&&previous?.assisted)visualSaved=previous}catch(_){}
function visualSave(){try{localStorage.setItem(visualKey,JSON.stringify(visualSaved))}catch(_){}}
function visualRemember(){const editor=el('visual-editor');if(editor){visualSaved.drafts[visualId]=editor.value;visualSave();visualQueryState()}}
function visualTask(){return course.visual.find(t=>t.id===visualId)}
function visualHistory(){return visualSaved.history[visualId]||[]}
function visualBest(id){return Math.max(0,...(visualSaved.history[id]||[]).filter(x=>!x.assisted).map(x=>x.score))}
function visualResetView(){visualResult=null;visualMessage='';visualHint='';visualSolution='';visualLastSql=null}
function visualReset(){visualSaved={drafts:{},history:{},assisted:{}};visualSave();visualResetView()}
const visualType={bar:'Column chart',hbar:'Horizontal bar chart',line:'Line chart',multi:'Two-series line chart',grouped:'Grouped columns',stacked:'Stacked columns',scatter:'Scatter plot',funnel:'Funnel'};
const chartColors=['#164ec0','#c77b19','#297d83'];
const fmt=v=>Number(v).toLocaleString('en-GB',{maximumFractionDigits:2,notation:Math.abs(v)>=100000?'compact':'standard'});
function chartSVG(data,comparison=null){
    if(!data)return '<div class="chart-empty">Your query must return the requested columns with numeric values before a chart can be drawn.</div>';
    const {kind,columns,rows}=data;
    if(!rows.length)return '<div class="chart-empty">No rows to plot.</div>';
    const W=620,H=310,left=kind==='scatter'?110:76,right=28,top=20,bottom=80,pw=W-left-right,ph=H-top-bottom;
    const at=(x,y,s,extra='')=>'<text x="'+x+'" y="'+y+'" '+extra+'>'+esc(s)+'</text>';
    const line=(x1,y1,x2,y2,style='gridline')=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" class="'+style+'"/>';
    const rect=(x,y,w,h,color,tip)=>'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+Math.max(0,h)+'" rx="3" fill="'+color+'"><title>'+esc(tip)+'</title></rect>';
    let marks='',axes='',legend='';
    const domainRows=comparison?.kind===kind?[...rows,...comparison.rows]:rows;
    const values=domainRows.flatMap(r=>r.slice(1));
    const min=Math.min(0,...values),max=Math.max(0,...values);
    function domain(lo,hi){if(lo===hi)return [lo,hi+1];return [lo,hi]}
    const [rawLo,rawHi]=domain(kind==='stacked'?Math.min(min,...domainRows.map(r=>r.slice(1).reduce((a,v)=>a+Math.min(0,v),0))):min,kind==='stacked'?Math.max(...domainRows.map(r=>r.slice(1).reduce((a,v)=>a+Math.max(0,v),0)),max):max);
    const increment=Math.max(rawHi-rawLo,1)/4;
    const power=Math.pow(10,Math.floor(Math.log10(increment)));
    const stepSize=[1,2,2.5,5,10].map(m=>m*power).find(x=>x>=increment)||power*10;
    const lo=Math.floor(rawLo/stepSize)*stepSize,hi=Math.max(lo+stepSize,Math.ceil(rawHi/stepSize)*stepSize);
    const y=v=>top+ph-(v-lo)/(hi-lo)*ph;
    if(kind==='scatter'){
        const [xmin,xmax]=domain(Math.min(...domainRows.map(r=>r[1])),Math.max(...domainRows.map(r=>r[1])));
        const [ymin,ymax]=domain(Math.min(...domainRows.map(r=>r[2])),Math.max(...domainRows.map(r=>r[2])));
        const sx=v=>left+(v-xmin)/(xmax-xmin)*pw,sy=v=>top+ph-(v-ymin)/(ymax-ymin)*ph;
        for(let i=0;i<=4;i++){const xx=left+pw*i/4,yy=top+ph*i/4;axes+=line(left,yy,W-right,yy)+line(xx,top,xx,top+ph)+at(left-9,yy+4,fmt(ymax-(ymax-ymin)*i/4),'text-anchor="end"')+at(xx,top+ph+18,fmt(xmin+(xmax-xmin)*i/4),'text-anchor="middle"')}
        marks=rows.map(r=>'<circle cx="'+sx(r[1])+'" cy="'+sy(r[2])+'" r="5" fill="'+chartColors[0]+'" fill-opacity=".8"><title>'+esc(r[0]+': '+columns[1]+' '+fmt(r[1])+', '+columns[2]+' '+fmt(r[2]))+'</title></circle>').join('');
        axes+=at(left+pw/2,H-18,columns[1],'class="axis-title" text-anchor="middle"')+at(17,top+ph/2,columns[2],'class="axis-title" text-anchor="middle" transform="rotate(-90 17 '+(top+ph/2)+')"');
    }else if(kind==='hbar'||kind==='funnel'){
        const l=152,p=W-l-(kind==='hbar'?85:right),step=(H-42)/rows.length,limit=Math.max(1,...domainRows.map(r=>Math.abs(r[1]))),low=Math.min(0,...domainRows.map(r=>r[1])),high=Math.max(0,...domainRows.map(r=>r[1]),1),x=v=>l+(v-low)/(high-low)*p;
        rows.forEach((r,i)=>{const yy=10+i*step+step*.14;const w=kind==='funnel'?Math.abs(r[1])/limit*p:Math.abs(x(r[1])-x(0));const xx=kind==='funnel'?l+(p-w)/2:Math.min(x(0),x(r[1]));axes+=at(l-10,yy+step*.38,String(r[0]).slice(0,25),'text-anchor="end"');marks+=rect(xx,yy,w,Math.max(2,step*.64),chartColors[0],r[0]+': '+fmt(r[1]));if(rows.length<=12)marks+=at(kind==='funnel'?l+p/2:Math.min(W-4,Math.max(l+8,x(r[1])+6)),yy+step*.42,fmt(r[1]),kind==='funnel'?'text-anchor="middle" class="inside-label"':'class="bar-label"')});
        if(kind==='hbar')axes+=line(x(0),8,x(0),H-25,'axisline')+at(l,H-12,columns[1],'class="axis-title"');
    }else{
        for(let v=lo;v<=hi+stepSize/1000;v+=stepSize){const yy=y(v);axes+=line(left,yy,W-right,yy)+at(left-9,yy+4,fmt(v),'text-anchor="end"')}
        axes+=line(left,y(0),W-right,y(0),'axisline');
        const step=pw/rows.length,cx=i=>left+step*(i+.5);
        const stride=Math.max(1,Math.ceil(rows.length/8));
        rows.forEach((r,i)=>{if(i===rows.length-1||(i%stride===0&&i<rows.length-1-stride/2)){const tx=cx(i),ty=top+ph+19,short=rows.length<=6&&String(r[0]).length<=14;axes+=at(tx,ty,String(r[0]).slice(0,20),short?'text-anchor="middle"':'text-anchor="end" transform="rotate(-36 '+tx+' '+ty+')"')}});
        axes+=at(left+pw/2,H-8,columns[0],'text-anchor="middle" class="axis-title"');
        if(kind==='line'||kind==='multi'){
            for(let j=1;j<columns.length;j++){marks+='<polyline points="'+rows.map((r,i)=>cx(i)+','+y(r[j])).join(' ')+'" stroke="'+chartColors[j-1]+'" stroke-width="2.7" fill="none" stroke-linejoin="round" stroke-linecap="round"/>';rows.forEach((r,i)=>{marks+='<circle cx="'+cx(i)+'" cy="'+y(r[j])+'" r="3.4" fill="'+chartColors[j-1]+'"><title>'+esc(r[0]+': '+columns[j]+' '+fmt(r[j]))+'</title></circle>'})}
        }else{
            rows.forEach((r,i)=>{const totalWidth=Math.min(step*.75,44);let pos=0,neg=0;for(let j=1;j<columns.length;j++){const v=r[j];let a=0,z=v,xx=cx(i)-totalWidth/2,ww=totalWidth;if(kind==='stacked'){a=v>=0?pos:neg;z=a+v;if(v>=0)pos=z;else neg=z}else if(kind==='grouped'){ww=totalWidth/(columns.length-1);xx+=ww*(j-1)}marks+=rect(xx,Math.min(y(a),y(z)),Math.max(1,ww-1),Math.abs(y(a)-y(z)),chartColors[j-1],r[0]+': '+columns[j]+' '+fmt(v))}});
        }
    }
    if(kind!=='scatter')legend='<div class="chart-legend">'+columns.slice(1).map((c,i)=>'<span><i style="background:'+chartColors[i]+'"></i>'+esc(c)+'</span>').join('')+'</div>';
    return '<div class="chart-figure"><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+esc(visualType[kind]+': '+columns.join(', '))+'">'+axes+marks+'</svg>'+legend+'</div>';
}
function chartPanel(data,title,comparison=null){
    return '<div class="chart-head"><h3>'+esc(title)+'</h3>'+(data?'<span>'+data.rows.length+' rows</span>':'')+'</div>'+chartSVG(data,comparison)+(data?'<details class="chart-data"><summary>View chart data</summary>'+table(data.columns,data.rows)+'</details>':'');
}
function targetRender(){
    const destination=el('visual-target');
    if(!destination)return;
    if(!visualTargetVisible){destination.innerHTML='<div class="chart-empty">Target chart hidden. Try working from the brief alone.</div>';return}
    const data=targetCache.get(visualId);
    destination.innerHTML=data?chartPanel(data,'Target chart',visualResult?.chart):'<div class="chart-empty">Preparing the target chart…</div>';
}
async function loadTarget(){
    const id=visualId;
    if(targetCache.has(id)||!visualTargetVisible){targetRender();return}
    try{const data=await call({action:'visual_target',id});if(data.error)throw Error(data.error);targetCache.set(id,data);if(mode==='visual'&&visualId===id){targetRender();visualOutput()}}
    catch(e){if(mode==='visual'&&visualId===id&&el('visual-target'))el('visual-target').textContent=e.message}
}
function visualQueryState(){
    const node=el('visual-query-state'),editor=el('visual-editor');
    if(!node||!editor)return;
    const stale=visualLastSql!==null&&editor.value!==visualLastSql;
    node.dataset.state=stale?'stale':visualResult?'current':'empty';
    node.textContent=stale?'Query edited. Run or submit again to update your result.':visualResult?'Result matches the last executed query.':'Run your SQL to compare the results.';
}
function visualOutput(){
    const out=el('visual-output'),score=el('visual-score'),history=el('visual-history');
    if(!out)return;
    out.innerHTML=visualResult?chartPanel(visualResult.chart,'Your chart',visualTargetVisible?targetCache.get(visualId):null)+(!visualResult.chart&&visualResult.actual?table(visualResult.actual.columns,visualResult.actual.rows):''):'<div class="chart-empty"><strong>Nothing plotted yet</strong><span>Write a query and run it to see your chart here.</span></div>';
    const attempts=visualHistory(),best=visualBest(visualId),grade=visualResult?.breakdown?visualResult:null;
    score.innerHTML=grade?'<div class="score-line"><strong>'+grade.score+'<small>/100</small></strong><div><h3>'+ (grade.passed?'All checks passed':'Review your result')+'</h3><p>'+esc(grade.message)+'</p></div></div><div class="score-breakdown">'+grade.breakdown.map(x=>'<div><span>'+esc(x.label)+'</span><b>'+x.points+' / '+x.max+'</b><div class="mark-track"><i style="width:'+100*x.points/x.max+'%"></i></div></div>').join('')+'</div>':'<div class="score-line"><strong>'+best+'<small>/100</small></strong><div><h3>Best independent score</h3><p>Submit your SQL to receive a detailed mark.</p></div></div>';
    history.innerHTML=attempts.length?'<div class="history-list">'+attempts.slice(-10).reverse().map((a,i)=>'<div><span>Attempt '+(attempts.length-i)+(a.assisted?' (Assisted)':'')+'</span><strong>'+a.score+' / 100</strong></div>').join('')+'</div>':'<p>No scored attempts yet.</p>';
    el('visual-message').textContent=visualMessage;
    el('visual-help').innerHTML=(visualHint?'<div class="note">'+esc(visualHint)+'</div>':'')+(visualSolution?'<div class="note">Reference opened. Future scores for this task are marked as assisted.</div><pre class="example">'+esc(visualSolution)+'</pre><button id="visual-use">Use reference</button>':'');
    if(el('visual-use'))el('visual-use').onclick=()=>{el('visual-editor').value=visualSolution;visualRemember();el('visual-editor').dispatchEvent(new Event('sqlrefresh'))};
    el('visual-attempt-count').textContent=attempts.length+(attempts.length===1?' scored attempt':' scored attempts');
    el('studio-attempted').textContent=course.visual.filter(q=>(visualSaved.history[q.id]||[]).length>0).length+'/20';
    el('studio-perfect').textContent=course.visual.filter(q=>visualBest(q.id)===100).length+'/20';
    el('visual-best').textContent=best+'/100';
    visualQueryState();
    const shared=visualTargetVisible&&visualResult?.chart&&targetCache.get(visualId)?.kind===visualResult.chart.kind;
    el('visual-scale-note').textContent=shared?'Target and output use a shared numeric scale.':'Compare the plotted values with the target when it is visible.';
}
async function visualAction(actionName){
    if(busy)return;
    visualRemember();busy=true;
    const editor=el('visual-editor'),buttons=[...el('content').querySelectorAll('button,select,textarea')];buttons.forEach(x=>x.disabled=true);
    visualMessage=actionName==='visual_grade'?'Checking both datasets…':'Working…';el('visual-message').textContent=visualMessage;
    try{
        const reply=await call({action:actionName,id:visualId,sql:editor.value});if(reply.error)throw Error(reply.error);
        if(actionName==='visual_hint'){visualHint=reply.hint;visualMessage='Hint opened.'}
        else if(actionName==='visual_solution'){visualSolution=reply.solution;visualSaved.assisted[visualId]=true;visualSave();visualMessage='Reference opened.'}
        else{visualResult=reply;visualLastSql=editor.value;visualMessage=actionName==='visual_grade'?reply.message:'Query ran. Submit it when you are ready for a score.';if(actionName==='visual_grade'){const history=visualSaved.history[visualId]||[];history.push({score:reply.score,assisted:!!visualSaved.assisted[visualId],passed:reply.passed});visualSaved.history[visualId]=history;visualSave()}}
    }catch(e){visualMessage=e.message; if(actionName==='visual_grade'||actionName==='visual_run'){visualResult=null;visualLastSql=null}}
    finally{busy=false;buttons.forEach(x=>x.disabled=false);targetRender();visualOutput();renderVisualChallengeList()}
}
function renderVisualChallengeList(){
    const node=el('visual-list');if(!node)return;
    node.innerHTML=course.visual.filter(t=>t.level===visualLevel).map(t=>'<button data-visual="'+t.id+'" aria-current="'+(t.id===visualId)+'"><span><small>'+esc(t.id)+'</small><strong>'+esc(t.title)+'</strong></span><b>'+visualBest(t.id)+'<small>/100</small></b></button>').join('');
    node.querySelectorAll('button').forEach(b=>b.onclick=()=>{if(busy)return;visualRemember();visualId=b.dataset.visual;visualResetView();renderVisual()});
}
function renderVisual(){
    const t=visualTask(),attempted=course.visual.filter(q=>(visualSaved.history[q.id]||[]).length>0).length,completed=course.visual.filter(q=>visualBest(q.id)===100).length;
    el('content').innerHTML='<div class="studio-heading"><div><div class="eyebrow">Independent assessment</div><h2>Chart Studio</h2><p>Turn a business question into a chart by writing SQL. We check the data behind the chart, not its appearance.</p></div><div class="studio-stats"><div><small>Attempted</small><strong id="studio-attempted">'+attempted+'/20</strong></div><div><small>Perfect scores</small><strong id="studio-perfect">'+completed+'/20</strong></div></div></div>'+
        '<div class="studio-catalogue"><label for="visual-level">Challenge level</label><select id="visual-level">'+levels.map(v=>'<option '+(v===visualLevel?'selected':'')+'>'+v+'</option>').join('')+'</select><div id="visual-list"></div></div>'+
        '<div class="studio-brief"><div class="brief-meta"><span>'+esc(t.level)+' / '+esc(t.id)+'</span><span>'+esc(visualType[t.kind])+'</span></div><h3>'+esc(t.title)+'</h3><p>'+esc(t.prompt)+'</p><div class="column-contract"><span>Return columns in this order</span>'+t.columns.map((v,i)=>'<b>'+String(i+1).padStart(2,'0')+' '+esc(v)+'</b>').join('')+'</div></div>'+
        '<nav class="studio-jump" aria-label="Chart Studio workspace shortcuts"><span>Workspace</span><a href="#visual-target">Target</a><a href="#visual-editor">SQL query</a><a href="#visual-output">Your chart</a><a href="#visual-score">Assessment</a></nav><p id="visual-scale-note" class="scale-note"></p><div class="studio-main"><div class="studio-charts">'+panel('<div class="target-control"><button id="visual-toggle" class="quiet" aria-controls="visual-target" aria-expanded="'+visualTargetVisible+'">'+(visualTargetVisible?'Hide target':'Show target')+'</button></div><div id="visual-target" tabindex="-1"></div>','chart-panel target-panel')+panel('<div id="visual-output" tabindex="-1"></div>','chart-panel output-panel')+'</div>'+
        '<div class="studio-workbench">'+panel('<div class="workbench-heading"><div><div class="eyebrow">SQL workspace</div><h3>Write your query</h3></div><span>SQLite</span></div><label class="sr" for="visual-editor">SQL answer for chart challenge</label><textarea id="visual-editor" class="editor" spellcheck="false" autocapitalize="off" autocomplete="off" placeholder="SELECT ...">'+esc(visualSaved.drafts[visualId]||'')+'</textarea><div class="button-row"><button id="visual-run">Run &amp; plot</button><button id="visual-grade" class="primary">Submit for score</button><button id="visual-hint">Hint</button><button id="visual-reference">Reference</button></div><p id="visual-query-state" class="query-state" role="status"></p><p id="visual-message" role="status" aria-live="polite"></p><div id="visual-help"></div>','studio-editor')+
        '<div class="stack studio-marks">'+panel('<div class="eyebrow">Assessment</div><div id="visual-score" tabindex="-1"></div><p class="keynote">10 marks for columns, 40 for the visible dataset and 50 for a second dataset. Aliases do not affect the score.</p>','score-panel')+panel('<div class="history-head"><h3>Attempt history</h3><span id="visual-attempt-count"></span></div><div id="visual-history"></div><div class="history-best"><span>Best independent score</span><strong id="visual-best"></strong></div>')+'</div></div></div>';
    renderVisualChallengeList();targetRender();loadTarget();visualOutput();
    const editor=el('visual-editor');editor.oninput=visualRemember;enhanceSqlEditor(editor,course.schema);editor.onkeydown=e=>{if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();visualAction('visual_run')}};
    el('visual-level').onchange=e=>{if(busy)return;visualRemember();visualLevel=e.target.value;visualId=course.visual.find(t=>t.level===visualLevel).id;visualResetView();renderVisual()};
    el('visual-toggle').onclick=()=>{visualTargetVisible=!visualTargetVisible;el('visual-toggle').textContent=visualTargetVisible?'Hide target':'Show target';el('visual-toggle').setAttribute('aria-expanded',String(visualTargetVisible));loadTarget();visualOutput()};
    for(const [id,actionName] of [['visual-run','visual_run'],['visual-grade','visual_grade'],['visual-hint','visual_hint'],['visual-reference','visual_solution']])el(id).onclick=()=>visualAction(actionName);
}
