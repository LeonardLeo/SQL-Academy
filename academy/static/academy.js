'use strict';
const el=id=>document.getElementById(id);
const esc=x=>String(x??'NULL').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const levels=['Beginner','Intermediate','Advanced','Mastery'];
let course,mode='overview',moduleId='B1',exerciseId='B1-1',labId='L1',tableName='orders',busy=false,result=null,feedback=null,showHint=false,showSolution=false,solution='',search='',projectLevel='Beginner',projectId='B-P1',labLevel='Beginner',schemaSearch='',nativeLevel='Beginner',nativeId='B-X1',nativeEngine='postgres',nativeReveal=false;
const key='ocean-blue-sql-academy-v1';
let stored={passed:{},assisted:{},drafts:{},attempted:{}};
try{const saved=JSON.parse(localStorage.getItem(key)||'null');if(saved&&saved.passed&&saved.drafts&&saved.assisted)stored={attempted:{},...saved}}catch(_){}
const save=()=>{try{localStorage.setItem(key,JSON.stringify(stored))}catch(_){}};
const activeModule=()=>course.modules.find(m=>m.id===moduleId);
const activeExercise=()=>activeModule().exercises.find(e=>e.id===exerciseId)||activeModule().exercises[0];
const activeLab=()=>course.labs.find(l=>l.id===labId);
const currentId=()=>mode==='labs'?labId:activeExercise().id;
const status=id=>stored.passed[id]?(stored.assisted[id]?'Assisted':'Passed'):stored.attempted[id]?'In progress':'Not attempted';
const stateClass=id=>stored.passed[id]?(stored.assisted[id]?'assisted':'done'):'';
const n=x=>Number(x).toLocaleString('en-GB');
const panel=(body,cls='')=>'<section class="panel '+cls+'">'+body+'</section>';
const heading=(title,desc,tag)=>'<div class="page-head"><div><div class="eyebrow">'+esc(tag)+'</div><h2>'+esc(title)+'</h2><p>'+esc(desc)+'</p></div></div>';
function clearTransient(){result=null;feedback=null;showHint=false;showSolution=false;solution=''}
function remember(){if(mode==='visual'){visualRemember();return}const editor=el('editor');if(editor){stored.drafts[currentId()]=editor.value;save();editor.dispatchEvent(new Event('sqlrefresh'))}}
function updateProgress(){const ids=[...course.modules.flatMap(m=>m.exercises.map(e=>e.id)),...course.labs.map(l=>l.id)];const done=ids.filter(id=>stored.passed[id]).length;el('progress').max=ids.length;el('progress').value=done;el('progress-label').textContent=done+' / '+ids.length}
function renderPath(){const q=search.toLowerCase().trim();el('path').innerHTML=levels.map(level=>{const modules=course.modules.filter(m=>m.level===level);const matches=modules.filter(m=>!q||[m.title,m.lesson,...m.exercises.map(e=>e.title)].join(' ').toLowerCase().includes(q));if(!matches.length)return '';const total=modules.flatMap(m=>m.exercises).filter(e=>stored.passed[e.id]).length;return '<div><div class="level-label"><span>'+level+'</span><span>'+total+'/'+modules.reduce((n,m)=>n+m.exercises.length,0)+'</span></div>'+matches.map(m=>'<button class="module-button" data-module="'+m.id+'" aria-current="'+(moduleId===m.id)+'"><span>'+m.id+' '+esc(m.title)+'</span><small>'+m.exercises.filter(e=>stored.passed[e.id]).length+'/'+m.exercises.length+'</small></button>').join('')+'</div>'}).join('')||'<p>No matching lessons.</p>';el('path').querySelectorAll('button').forEach(b=>b.onclick=()=>{if(busy)return;remember();moduleId=b.dataset.module;exerciseId=activeModule().exercises[0].id;mode='learn';clearTransient();render();closeMobilePath()});updateProgress()}
function setMode(next){if(busy)return;remember();mode=next;clearTransient();render();closeMobilePath();el('main').focus({preventScroll:true});window.scrollTo(0,0)}
function openExercise(id){if(busy)return;remember();exerciseId=id;mode='practice';clearTransient();render()}
function exerciseButtons(m){return '<div class="exercise-list">'+m.exercises.map((e,i)=>'<button class="exercise-button" data-exercise="'+e.id+'" aria-current="'+(exerciseId===e.id)+'"><strong>'+String(i+1).padStart(2,'0')+' '+esc(e.title)+'</strong><span class="state '+stateClass(e.id)+'">'+status(e.id)+'</span></button>').join('')+'</div>'}
function bindExercises(){el('content').querySelectorAll('[data-exercise]').forEach(b=>b.onclick=()=>openExercise(b.dataset.exercise))}
function renderOverview(){
    const descriptions=['Read and filter tables, then combine data with joins.','Summarise business activity and use subqueries and window functions.','Work with complex analytical questions and database performance.','Bring multiple techniques together in demanding business problems.'];
    const selected=course.modules.find(m=>m.exercises.some(e=>!stored.passed[e.id]))||course.modules[0];
    const completed=course.modules.flatMap(m=>m.exercises).filter(e=>stored.passed[e.id]).length;
    const totals=[['Lessons',course.modules.length],['SQL exercises',course.modules.reduce((n,m)=>n+m.exercises.length,0)],['Writable labs',course.labs.length],['Projects',course.projects.length],['Chart challenges',course.visual.length]];
    el('content').innerHTML='<section class="course-intro"><div><p class="eyebrow">Ocean Blue Sentries</p><h2>Learn SQL by working with a business database.</h2><p>Explore the sales, stock, payments and customer activity of a fictional retailer. Start with a simple query and work towards solving complete business problems.</p><button class="primary" id="resume-course">'+(completed?'Continue learning':'Start learning')+'</button><p class="resume-caption">Next lesson: '+esc(selected.title)+'</p></div><div class="course-terminal" aria-label="Example SQL query"><div class="terminal-label">sales_by_channel.sql</div><pre><span>SELECT</span> channel, COUNT(*)\n<span>FROM</span> orders\n<span>GROUP BY</span> channel;</pre><div class="terminal-caption">A question you can answer with the training database</div></div></section><div class="course-totals">'+totals.map(([label,num])=>'<div><strong>'+num+'</strong><span>'+label+'</span></div>').join('')+'</div><h3 class="course-section-title">Your learning path</h3><div class="course-levels">'+levels.map((level,i)=>{const ms=course.modules.filter(m=>m.level===level),es=ms.flatMap(m=>m.exercises),done=es.filter(e=>stored.passed[e.id]).length;return '<section class="course-level"><span class="course-number">0'+(i+1)+'</span><div><h3>'+esc(level)+'</h3><p>'+esc(descriptions[i])+'</p><p class="keynote">'+ms.length+' lessons · '+done+' of '+es.length+' exercises passed</p><progress value="'+done+'" max="'+es.length+'" aria-label="'+esc(level)+' exercise progress"></progress></div><button data-start-module="'+esc(ms.find(m=>m.exercises.some(e=>!stored.passed[e.id]))?.id||ms[0].id)+'">Open level</button></section>'}).join('')+'</div>';
    function start(id){moduleId=id;const m=activeModule();exerciseId=(m.exercises.find(e=>!stored.passed[e.id])||m.exercises[0]).id;setMode('learn')}
    el('resume-course').onclick=()=>start(selected.id);
    el('content').querySelectorAll('[data-start-module]').forEach(b=>b.onclick=()=>start(b.dataset.startModule));
}
function inlineReference(){
    return '<h3>Database reference</h3><label class="filter-label">Table or view<select id="reference-table">'+course.schema.map(t=>'<option value="'+esc(t.name)+'" '+(t.name===tableName?'selected':'')+'>'+esc(t.name)+'</option>').join('')+'</select></label><div id="reference-columns"></div><button id="database-link">Open database explorer</button>';
}
function bindReference(){
    const select=el('reference-table');
    const draw=()=>{const t=course.schema.find(x=>x.name===select.value);tableName=t.name;el('reference-columns').innerHTML='<p class="keynote">'+n(t.rows)+' rows</p><div class="reference-columns">'+t.columns.map(c=>'<div><code>'+esc(c.name)+'</code><span>'+esc(c.type)+(c.pk?' · PK':'')+'</span></div>').join('')+'</div>'+(t.foreign_keys.length?'<h4>References</h4>'+t.foreign_keys.map(f=>'<p class="reference-key"><code>'+esc(f.column)+'</code> → '+esc(f.table)+'.'+esc(f.target)+'</p>').join(''):'')};
    select.onchange=draw;draw();
}
function lessonNavigation(m){
    const i=course.modules.indexOf(m),prev=course.modules[i-1],next=course.modules[i+1],remaining=m.exercises.find(e=>!stored.passed[e.id]),passed=m.exercises.filter(e=>stored.passed[e.id]).length;
    return '<section class="lesson-progression" aria-label="Lesson navigation"><div><strong>Lesson '+(i+1)+' of '+course.modules.length+'</strong><span>'+passed+' of '+m.exercises.length+' exercises passed</span><progress aria-label="Lesson progress" value="'+passed+'" max="'+m.exercises.length+'"></progress></div><div class="button-row"><button id="previous-lesson" '+(!prev?'disabled':'')+'>Previous lesson</button><button id="lesson-practice" class="primary">'+(remaining?'Practise this lesson':'Review exercises')+'</button><button id="next-lesson" '+(!next?'disabled':'')+'>Next lesson</button></div></section>';
}
function bindLessonNavigation(m){
    const i=course.modules.indexOf(m);
    const go=offset=>{if(busy)return;const target=course.modules[i+offset];if(!target)return;moduleId=target.id;exerciseId=(target.exercises.find(e=>!stored.passed[e.id])||target.exercises[0]).id;clearTransient();render();window.scrollTo(0,0);};
    el('previous-lesson').onclick=()=>go(-1);el('next-lesson').onclick=()=>go(1);
    el('lesson-practice').onclick=()=>openExercise((m.exercises.find(e=>!stored.passed[e.id])||m.exercises[0]).id);
}
function relationExplorer(t){
    const outgoing=t.foreign_keys.map(f=>({name:f.table,from:f.column,to:f.target}));
    const incoming=course.schema.flatMap(r=>r.foreign_keys.filter(f=>f.table===t.name).map(f=>({name:r.name,from:f.column,to:f.target})));
    const nodes=items=>items.length?items.map(f=>'<button class="relation-node" data-related="'+esc(f.name)+'"><strong>'+esc(f.name)+'</strong><code>'+esc(f.from+' → '+f.to)+'</code></button>').join(''):'<p class="keynote">No declared relationships</p>';
    return '<section class="panel relation-explorer"><h3>Table relationships</h3><p>Select a connected table to explore its columns. Arrows show the direction of declared foreign keys, not row counts.</p><div class="relation-graph"><div class="relation-side"><h4>References this table</h4>'+nodes(incoming)+'</div><div class="relation-arrow" aria-hidden="true">→</div><div class="relation-focus"><small>Selected '+esc(t.kind)+'</small><strong>'+esc(t.name)+'</strong><span>'+n(t.rows)+' rows</span></div><div class="relation-arrow" aria-hidden="true">→</div><div class="relation-side"><h4>Referenced tables</h4>'+nodes(outgoing)+'</div></div></section>';
}
function renderLearn(){const m=activeModule();el('content').innerHTML=heading(m.title,m.lesson,m.level+' / '+m.id)+lessonNavigation(m)+ '<div class="lesson-grid"><div class="stack">'+panel('<h3>The idea</h3><div class="plain-explanation">'+esc(m.plain)+'</div><div class="lesson-section"><h4>How this connects</h4><p>'+esc(m.connection)+'</p></div><div class="lesson-section"><h4>Before you begin</h4><p>'+esc(m.prerequisite)+'</p></div><h3 class="lesson-title">How it works</h3>'+m.sections.map(s=>'<div class="lesson-section"><h4>'+esc(s.heading)+'</h4><p>'+esc(s.body)+'</p></div>').join('')+'<div class="lesson-section"><h4>Other SQL engines</h4><div class="note">'+esc(m.dialect)+'</div></div>')+'</div><div class="stack">'+panel('<h3>Worked example</h3><pre class="example">'+esc(m.example)+'</pre>'+'<div class="lesson-section"><h4>Work through a small example</h4><pre class="example">'+esc(m.mini_example.sql)+'</pre><h4>Expected rows</h4>'+table(m.mini_example.rows[0].map((_,i)=>'Column '+(i+1)),m.mini_example.rows)+'<p>'+esc(m.mini_example.explanation)+'</p></div>'+'<div class="button-row example-action"><button id="example" class="primary">Try the example</button></div><p class="keynote">Open the example in the live editor, then inspect its result.</p>')+panel('<h3>Common pitfalls</h3>'+m.pitfalls.map(p=>'<p class="pitfall">'+esc(p)+'</p>').join(''))+panel('<h3>Practise this lesson</h3>'+exerciseButtons(m))+'</div></div>';bindLessonNavigation(m);bindExercises();el('example').onclick=()=>{remember();mode='practice';exerciseId=m.exercises[0].id;if(!stored.drafts[exerciseId]||confirm('Replace the draft for this exercise with the worked example?'))stored.drafts[exerciseId]=m.example;clearTransient();save();render()}}
function table(columns,rows){if(!columns.length)return '<p>No tabular result.</p>';return '<div class="scroll" tabindex="0" role="region" aria-label="SQL results"><table><thead><tr>'+columns.map(c=>'<th scope="col">'+esc(c)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(v=>'<td class="'+(typeof v==='number'?'num':'')+'">'+esc(v)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'+(rows.length?'':'<p>The query returned no rows.</p>')}
function renderResult(){const target=el('results');if(!target)return;if(!result){target.innerHTML='<h3>Query results</h3><p>Run a query to see its columns and rows. Up to 100 rows are displayed; grading checks the full bounded result.</p>';return}if(result.trace){target.innerHTML='<h3>Lab execution trace</h3>'+result.trace.map((t,i)=>'<h4>Statement '+(i+1)+'</h4><pre class="example">'+esc(t.statement)+'</pre>'+table(t.columns,t.rows)).join('')+'<h4>Resulting inventory</h4>'+table((result.inventory[0]||[]).map((_,i)=>['id','name','stock','price_cents','reorder_point'][i]||'column '+(i+1)),result.inventory);return}target.innerHTML='<div class="result-head"><h3>Query results</h3><span>'+n(result.row_count)+' rows, showing '+n(result.rows.length)+'</span></div>'+table(result.columns,result.rows)+(result.truncated?'<p>Preview limited to the first 100 rows.</p>':'')}
function renderFeedback(){const target=el('feedback');if(target){target.className='feedback '+(feedback?feedback.ok?'ok':'bad':'');target.textContent=feedback?feedback.message:'Write your query, run it, then check your answer.'}if(el('hint-box'))el('hint-box').innerHTML=showHint?'<div class="note">'+esc(mode==='labs'?activeLab().hint:activeExercise().hint)+'</div>':'';if(el('solution-box'))el('solution-box').innerHTML=showSolution?'<div class="note">You opened the answer. A later pass will be marked as assisted.</div><pre class="example">'+esc(solution)+'</pre><button id="use-solution">Use solution in editor</button>':'';if(el('use-solution'))el('use-solution').onclick=()=>{el('editor').value=solution;remember()};renderResult()}
function bindEditor(){const editor=el('editor');editor.oninput=remember;enhanceSqlEditor(editor,mode==='labs'?null:course.schema);editor.onkeydown=e=>{if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();action(mode==='labs'?'lab':'run')}};el('hint').onclick=()=>{showHint=!showHint;renderFeedback()};el('solution').onclick=async()=>{if(showSolution){showSolution=false;renderFeedback();return}await action('solution')};el('clear').onclick=()=>{if(busy)return;editor.value='';remember();feedback=null;result=null;renderFeedback()};if(el('run'))el('run').onclick=()=>action('run');el('check').onclick=()=>action(mode==='labs'?'lab':'grade');renderFeedback()}
const editorHtml=(id,lab=false)=>'<label for="editor" class="keynote">SQL editor: '+(lab?'up to 12 statements in a disposable database':'one read-only statement')+'</label><textarea id="editor" class="editor" spellcheck="false" autocapitalize="off" autocomplete="off" placeholder="'+(lab?'Write your SQL script here…':'SELECT ...')+'">'+esc(stored.drafts[id]||'')+'</textarea><div class="button-row">'+(lab?'':'<button id="run">Run query</button>')+'<button id="check" class="primary">'+(lab?'Run &amp; check lab':'Check answer')+'</button><button id="hint">Hint</button><button id="solution">Solution</button><button id="clear">Clear editor</button></div><div id="feedback" class="feedback" role="status" aria-live="polite"></div><div id="hint-box" style="margin-top:8px"></div><div id="solution-box" style="margin-top:8px"></div>';
function renderPractice(){const m=activeModule(),e=activeExercise();exerciseId=e.id;el('content').innerHTML=heading(e.title,e.prompt,m.level+' / '+e.id)+'<div class="practice-grid"><div class="stack">'+panel('<h3>Your query</h3><p class="keynote">'+(e.ordered?'Exact row order is assessed.':'Row order is ignored. Duplicate counts matter.')+' Return columns in the requested order. Column aliases may differ.</p>'+editorHtml(e.id))+panel('<div id="results"></div>')+'</div><div class="stack">'+panel('<h3>Lesson exercises</h3>'+exerciseButtons(m))+panel('<details class="reference-disclosure" open><summary>Table and column details</summary>'+inlineReference()+'</details>','inline-reference')+'</div></div>';bindExercises();bindEditor();bindReference();el('database-link').onclick=()=>setMode('schema')}
function renderLabs(){const l=activeLab();el('content').innerHTML=heading('Writable SQL labs','Practise changing data and schema in a small disposable database. Each submission starts from the same fixture.','40 practical labs / '+l.level)+'<div class="practice-grid"><div class="stack">'+panel('<div class="eyebrow">'+esc(l.level+' / '+l.id)+'</div><h3>'+esc(l.title)+'</h3><p>'+esc(l.prompt)+'</p>'+editorHtml(l.id,true))+panel('<div id="results"></div>')+'</div><div class="stack">'+panel('<h3>Choose a lab</h3><label class="filter-label">Level<select id="lab-level">'+levels.map(v=>'<option '+(v===labLevel?'selected':'')+'>'+v+'</option>').join('')+'</select></label><div class="lab-list">'+course.labs.filter(x=>x.level===labLevel).map(x=>'<button class="lab-card" data-lab="'+x.id+'" aria-current="'+(l.id===x.id)+'"><span>'+esc(x.level+' / '+x.id)+'</span><strong>'+esc(x.title)+'</strong><span class="'+stateClass(x.id)+'">'+status(x.id)+'</span></button>').join('')+'</div>')+panel('<h3>Starting tables</h3><p>Each lab begins with three items and two purchases. Foreign keys are enabled.</p><pre class="example">'+esc(course.lab_fixture)+'</pre>')+'</div></div>';el('content').querySelectorAll('[data-lab]').forEach(b=>b.onclick=()=>{if(busy)return;remember();labId=b.dataset.lab;labLevel=activeLab().level;clearTransient();render()});el('lab-level').onchange=e=>{remember();labLevel=e.target.value;labId=course.labs.find(x=>x.level===labLevel).id;clearTransient();render()};bindEditor()}
function renderSchema(){const tables=course.schema.filter(t=>t.kind==='table');const t=course.schema.find(x=>x.name===tableName)||tables[0];const count=name=>course.schema.find(t=>t.name===name).rows;el('content').innerHTML=heading('Explore the training database','Explore the fictional retail database. Select a table to see its columns, keys and sample records.','Data dictionary / generated records')+'<div class="schema-summary">'+[['Customers',count('customers')],['Products',count('products')],['Orders',count('orders')],['Order lines',count('order_lines')],['Tables',tables.length],['Physical records',tables.reduce((n,t)=>n+t.rows,0)],['Web sessions',count('web_sessions')],['Web events',count('web_events')]].map(([k,v])=>'<div class="stat"><small>'+k+'</small><strong>'+n(v)+'</strong></div>').join('')+'</div>'+relationExplorer(t)+'<div class="lesson-grid">'+panel('<h3>Tables and views</h3><label class="filter-label">Find a table<input type="search" id="schema-search" value="'+esc(schemaSearch)+'" placeholder="Filter relations"></label><div class="schema-list">'+course.schema.map(x=>'<button class="schema-button" data-table="'+esc(x.name)+'" aria-current="'+(x.name===t.name)+'"><strong>'+esc(x.name)+'</strong><span>'+n(x.rows)+' '+esc(x.kind==='view'?'view rows':'rows')+'</span></button>').join('')+'</div>')+'<div class="stack">'+panel('<div class="eyebrow">'+esc(t.kind)+': '+n(t.rows)+' rows</div><h3>'+esc(t.name)+'</h3>'+table(['Column','Type','Nullable','Key'],t.columns.map(c=>[c.name,c.type,c.nullable?'Yes':'No',c.pk?'PK '+c.pk:'—']))+'<div class="lesson-section"><h4>Foreign keys</h4>'+(t.foreign_keys.length?table(['Column','References','Target'],t.foreign_keys.map(f=>[f.column,f.table,f.target])):'<p>No declared foreign keys for this relation.</p>')+'</div><button id="sample" class="primary">Preview first 10 rows</button>')+'</div>'+panel('<div id="results"></div>','schema-results')+'</div>';el('content').querySelectorAll('[data-related]').forEach(b=>b.onclick=()=>{if(busy)return;tableName=b.dataset.related;result=null;renderSchema()});el('content').querySelectorAll('[data-table]').forEach(b=>b.onclick=()=>{if(busy)return;tableName=b.dataset.table;result=null;renderSchema()});el('schema-search').oninput=e=>{schemaSearch=e.target.value;el('content').querySelectorAll('[data-table]').forEach(b=>b.hidden=!b.dataset.table.includes(schemaSearch.toLowerCase()))};el('content').querySelectorAll('[data-table]').forEach(b=>b.hidden=!b.dataset.table.includes(schemaSearch.toLowerCase()));el('sample').onclick=async()=>{if(busy)return;busy=true;el('sample').disabled=true;try{result=await call({action:'run',sql:'SELECT * FROM "'+t.name+'" LIMIT 10'});if(result.error)throw Error(result.error);renderResult()}catch(e){el('results').textContent=e.message}finally{busy=false;el('sample').disabled=false}};renderResult()}
function renderProjects(){
    const projects=course.projects.filter(p=>p.level===projectLevel);
    const p=projects.find(x=>x.id===projectId)||projects[0];projectId=p.id;
    const list=(items,ordered=false)=>'<'+(ordered?'ol':'ul')+' class="project-steps">'+items.map(s=>'<li>'+esc(s)+'</li>').join('')+'</'+(ordered?'ol':'ul')+'>';
    const brief='<div class="project-brief-intro"><h3>Business brief</h3><p>'+esc(p.scenario)+'</p><p class="keynote">Prerequisites: '+esc(p.prerequisites)+'</p></div><h3>Tasks</h3><ol class="project-task-list">'+p.tasks.map((task,n)=>'<li><span>'+esc(task)+'</span><button type="button" data-project-task="'+n+'">Open task '+(n+1)+'</button></li>').join('')+'</ol><details class="project-submission-section" open><summary>What to submit</summary>'+list(p.deliverables)+'</details><details class="project-submission-section"><summary>Reconciliation checks</summary>'+list(p.checks)+'</details><details class="project-submission-section"><summary>Marking rubric · '+p.rubric.reduce((n,x)=>n+x.marks,0)+' marks</summary>'+table(['Criterion','Marks'],p.rubric.map(x=>[x.criterion,x.marks]))+'</details><div class="project-pane-next"><button type="button" class="primary" data-project-jump="work">Open query notebook</button></div>';
    const guidance='<section class="project-guidance"><h3>Need a nudge?</h3><p>Choose a task and request one hint at a time. The first is a question to consider; the second suggests an approach without giving the SQL.</p><label class="filter-label" for="project-hint-task">Task<select id="project-hint-task">'+p.tasks.map((_,n)=>'<option value="'+(n+1)+'">Task '+(n+1)+'</option>').join('')+'</select></label><p id="project-hint-prompt"></p><ol class="project-hints" id="project-hint-list" aria-label="Revealed hints"></ol><button type="button" id="project-hint-next" aria-controls="project-hint-list">Show hint 1 of 2</button><button type="button" id="project-return-draft">Return to SQL draft</button><p id="project-hint-status" role="status" aria-live="polite"></p></section><section class="project-reference-panel"><h3>Worked reference</h3><p>Attempt the assignment and use its checks first. Reveal the reference only when you are ready to compare your work.</p><button type="button" id="project-reveal" aria-expanded="false" aria-controls="project-answer">Reveal worked answer</button><div id="project-answer" hidden></div><p id="project-answer-status" role="status" aria-live="polite"></p></section>';
    el('content').innerHTML=heading('Independent projects','Choose an assignment, investigate the data, then review your evidence.','20 business assignments / 5 per level')+
        '<div class="project-workspace project-redesign">'+panel('<details id="project-catalogue-disclosure" open><summary>Project catalogue <span class="project-catalogue-active">'+esc(p.id)+'</span></summary><label class="filter-label">Level<select id="project-level">'+levels.map(l=>'<option '+(l===projectLevel?'selected':'')+'>'+l+'</option>').join('')+'</select></label><div class="exercise-list">'+projects.map(x=>'<button class="exercise-button" data-project="'+x.id+'" aria-current="'+(x.id===p.id)+'"><strong>'+esc(x.id+' '+x.title)+'</strong><span class="project-catalogue-progress">'+ProjectWorkspace.progress(x,ProjectWorkspace.load(x).state).completed+'/'+x.tasks.length+' tasks</span></button>').join('')+'</div></details>','project-catalogue')+
        panel(ProjectWorkspace.markup(p,brief,guidance),'project-submission')+'</div>';
    const compact=window.matchMedia('(max-width:1000px)').matches;
    const catalogue=el('project-catalogue-disclosure');catalogue.open=!compact;
    el('project-level').onchange=e=>{projectLevel=e.target.value;renderProjects();el('project-catalogue-disclosure').open=true;el('project-level').focus()};
    el('content').querySelectorAll('[data-project]').forEach(b=>b.onclick=()=>{projectId=b.dataset.project;renderProjects();const catalogue=el('project-catalogue-disclosure');if(catalogue.open)el('content').querySelector('[data-project="'+projectId+'"]').focus();else catalogue.querySelector('summary').focus()});
    ProjectWorkspace.bind(p,course.version,course.schema);bindProjectHints(p);bindProjectAnswer(p.id);
    const names=['brief','work','review','guidance'];
    const tabs=names.map(name=>el('project-tab-'+name));
    function open(name,focusId){
        if(!names.includes(name))return;
        names.forEach((item,i)=>{
            const selected=item===name;el('project-pane-'+item).hidden=!selected;
            tabs[i].setAttribute('aria-selected',String(selected));tabs[i].tabIndex=selected?0:-1;
        });
        if(name==='work')el('project-draft-sql').dispatchEvent(new Event('sqlrefresh'));
        const target=focusId?el(focusId):el('project-tab-'+name);
        if(target)target.focus();
    }
    tabs.forEach((tab,i)=>{
        tab.onclick=()=>open(names[i]);
        tab.onkeydown=e=>{
            let next=i;
            if(e.key==='ArrowRight')next=(i+1)%names.length;
            else if(e.key==='ArrowLeft')next=(i+names.length-1)%names.length;
            else if(e.key==='Home')next=0;
            else if(e.key==='End')next=names.length-1;
            else return;
            e.preventDefault();open(names[next]);
        };
    });
    el('content').querySelectorAll('[data-project-jump]').forEach(b=>b.onclick=()=>open(b.dataset.projectJump));
    el('content').querySelectorAll('[data-project-task]').forEach(b=>b.onclick=()=>{
        const select=el('project-draft-task');select.value=b.dataset.projectTask;select.dispatchEvent(new Event('change'));open('work','project-draft-sql');
    });
    el('project-get-hint').onclick=()=>{
        const select=el('project-hint-task');
        select.value=String(Number(el('project-draft-task').value)+1);
        select.dispatchEvent(new Event('change'));
        open('guidance','project-hint-next');
    };
    el('project-return-draft').onclick=()=>open('work','project-draft-sql');
    el('project-draft-sql').addEventListener('project-open-work',()=>open('work','project-query-select'));
}

function bindProjectAnswer(id){
    const button=el('project-reveal'),answer=el('project-answer'),status=el('project-answer-status');
    const active=()=>mode==='projects' && projectId===id && button.isConnected;
    let loaded=false,loading=false;
    button.onclick=async()=>{
        if(loading)return;
        if(button.getAttribute('aria-expanded')==='true'){
            answer.hidden=true;button.setAttribute('aria-expanded','false');
            button.textContent='Reveal worked answer';status.textContent='Reference hidden.';return;
        }
        if(!loaded){
            loading=true;button.setAttribute('aria-disabled','true');status.textContent='Loading reference…';
            try{
                const response=await fetch('/api/projects/'+encodeURIComponent(id)+'/walkthrough',{cache:'no-store'});
                if(!response.ok)throw Error('Reference unavailable');
                const data=await response.json();
                if(!active())return;
                if(data.id!==id || !Array.isArray(data.blocks))throw Error('Invalid reference');
                answer.replaceChildren();
                let target=answer,sectionCount=0;
                for(const block of data.blocks){
                    if(block.kind==='heading'){
                        const disclosure=document.createElement('details'),summary=document.createElement('summary');
                        disclosure.className='project-reference-section';disclosure.open=sectionCount===0;
                        summary.textContent=block.text;disclosure.appendChild(summary);answer.appendChild(disclosure);
                        target=disclosure;sectionCount++;continue;
                    }
                    const node=document.createElement(block.kind==='sql'?'pre':'p');
                    if(block.kind==='sql'){node.className='example';node.tabIndex=0;node.setAttribute('aria-label','SQL worked example')}
                    node.textContent=block.text;target.appendChild(node);
                }
                loaded=true;
            }catch(error){
                if(active())status.textContent='Unable to load the reference. Try again.';
                return;
            }finally{loading=false;if(active())button.removeAttribute('aria-disabled')}
        }
        if(!active())return;
        const project=course.projects.find(p=>p.id===id);
        if(project){
            ProjectWorkspace.markAssisted(project);
            el('project-draft-sql')?.dispatchEvent(new Event('project-assistance-change'));
        }
        answer.hidden=false;button.setAttribute('aria-expanded','true');
        button.textContent='Hide worked answer';status.textContent='Reference revealed. Open each section as needed and use the original marking rubric.';
    };
}

function bindProjectHints(project){
    const task=el('project-hint-task'),prompt=el('project-hint-prompt'),list=el('project-hint-list');
    const button=el('project-hint-next'),status=el('project-hint-status');
    const hints=new Map(),pending=new Set();
    const active=()=>mode==='projects' && projectId===project.id && task.isConnected;
    function renderHints(){
        const n=Number(task.value),revealed=hints.get(n)||[],loading=pending.has(n);
        prompt.textContent=project.tasks[n-1];
        list.replaceChildren();
        revealed.forEach((value,i)=>{
            const item=document.createElement('li'),heading=document.createElement('strong');
            heading.textContent=i===0?'Think about it':'Try this approach';
            const body=document.createElement('p');body.textContent=value;
            item.append(heading,body);list.appendChild(item);
        });
        button.textContent=revealed.length===2?'Both hints revealed':'Show hint '+(revealed.length+1)+' of 2';
        if(loading || revealed.length===2)button.setAttribute('aria-disabled','true');
        else button.removeAttribute('aria-disabled');
        status.textContent=loading?'Loading hint…':revealed.length+' of 2 hints revealed for task '+n+'.';
    }
    task.onchange=renderHints;
    button.onclick=async()=>{
        const n=Number(task.value),revealed=hints.get(n)||[],step=revealed.length+1;
        if(step>2||pending.has(n))return;
        pending.add(n);renderHints();
        let error=false;
        try{
            const response=await fetch('/api/projects/'+encodeURIComponent(project.id)+'/hints/'+n+'/'+step,{cache:'no-store'});
            if(!response.ok)throw Error('Hint unavailable');
            const data=await response.json();
            if(!active())return;
            if(data.id!==project.id||data.task!==n||data.step!==step||typeof data.text!=='string')throw Error('Invalid hint');
            hints.set(n,[...revealed,data.text]);
        }catch(e){error=true}
        finally{
            pending.delete(n);
            if(active()&&Number(task.value)===n){
                renderHints();
                if(error)status.textContent='Unable to load the hint. Try again.';
            }
        }
    };
    renderHints();
}
function nativeCoveragePanel(){
    const entries=course.native_coverage;
    const selected=entries.filter(x=>x.level===nativeLevel);
    const available=entries.filter(x=>x.status==='implemented').length;
    const covered=selected.filter(x=>x.status==='implemented').length;
    const opts=selected.map(x=>'<option value="'+esc(x.id)+'">'+esc(x.id+' · '+course.modules.find(m=>m.id===x.module).exercises.find(e=>e.id===x.id).title+(x.status==='implemented'?'':' — not ported'))+'</option>').join('');
    return panel('<div class="eyebrow">Original curriculum</div><h3>Native course coverage</h3><p>Reference implementations exist for '+available+' of '+entries.length+' assessed course exercises. These are separate from the '+course.engines.length+' additional native challenges. Implementation does not imply validation on every dataset.</p><progress max="'+entries.length+'" value="'+available+'" aria-label="Original course native implementation coverage"></progress><p class="keynote">'+esc(nativeLevel)+': '+covered+' of '+selected.length+' implemented</p><label class="filter-label" for="native-course-exercise">Course exercise<select id="native-course-exercise">'+opts+'</select></label><div id="native-course-prompt"></div><button type="button" id="native-course-reveal" aria-expanded="false" aria-controls="native-course-reference">Reveal native course reference</button><div id="native-course-reference" hidden></div><p id="native-course-status" role="status" aria-live="polite"></p>','native-coverage-panel');
}
function bindNativeCoverage(){
    const select=el('native-course-exercise'),prompt=el('native-course-prompt'),button=el('native-course-reveal'),reference=el('native-course-reference'),status=el('native-course-status');
    let revision=0,pending=false;
    function draw(){
        revision++;pending=false;reference.hidden=true;reference.replaceChildren();status.textContent='';
        button.setAttribute('aria-expanded','false');button.textContent='Reveal native course reference';button.removeAttribute('aria-disabled');
        const item=course.native_coverage.find(x=>x.id===select.value);
        const exercise=course.modules.find(m=>m.id===item.module).exercises.find(e=>e.id===item.id);
        const h=document.createElement('h4');h.textContent=exercise.title;
        const p=document.createElement('p');p.textContent=exercise.prompt;
        prompt.replaceChildren(h,p);
        if(item.status==='implemented'){
            const command=document.createElement('pre');command.className='example';command.textContent='python -m academy.engines practice '+nativeEngine+' --file answer.sql --exercise '+item.id;prompt.appendChild(command);button.disabled=false;
        }else{
            const message=document.createElement('p');message.textContent='No native reference has been implemented for this exercise yet.';prompt.appendChild(message);button.disabled=true;
        }
    }
    select.onchange=draw;
    button.onclick=async()=>{
        if(pending||button.disabled)return;
        if(!reference.hidden){reference.hidden=true;button.setAttribute('aria-expanded','false');button.textContent='Reveal native course reference';return}
        const id=select.value,dialect=nativeEngine,version=++revision;
        pending=true;button.setAttribute('aria-disabled','true');status.textContent='Loading native reference…';
        try{
            const response=await fetch('/api/native/course/'+encodeURIComponent(id)+'/'+encodeURIComponent(dialect),{cache:'no-store'});
            const data=await response.json();
            if(!select.isConnected||version!==revision)return;
            if(!response.ok||data.id!==id||data.dialect!==dialect||typeof data.sql!=='string')throw Error('Reference unavailable');
            const pre=document.createElement('pre');pre.className='example';pre.textContent=data.sql;pre.tabIndex=0;
            const note=document.createElement('p');note.textContent=data.note;
            reference.replaceChildren(pre,note);reference.hidden=false;button.setAttribute('aria-expanded','true');button.textContent='Hide native course reference';status.textContent='Reference revealed.';
        }catch(e){if(select.isConnected&&version===revision)status.textContent='Unable to load the reference. Try again.'}
        finally{if(select.isConnected&&version===revision){pending=false;button.removeAttribute('aria-disabled')}}
    };
    draw();
}
function nativeLabPanel(){
    const available=course.native_labs,selected=available.filter(l=>l.level===nativeLevel);
    const options=selected.map(l=>'<option value="'+esc(l.id)+'">'+esc(l.id+' · '+l.title)+'</option>').join('');
    return panel('<details id="native-lab-disclosure"><summary>Native writable lab references <span class="keynote"> · '+available.length+' labs</span></summary><p>These references illustrate native database engineering on the small lab fixture. The browser does not execute writable native SQL or grade learner submissions. The fixed-reference verifier is a developer tool for dedicated disposable local containers only.</p><label class="filter-label" for="native-lab-select">Lab<select id="native-lab-select">'+options+'</select></label><div id="native-lab-prompt"></div><button type="button" id="native-lab-reveal" aria-expanded="false" aria-controls="native-lab-reference">Reveal native lab reference</button><div id="native-lab-reference" hidden></div><p id="native-lab-status" role="status" aria-live="polite"></p></details>','native-lab-panel native-coverage-panel');
}
function bindNativeLabs(){
    const select=el('native-lab-select'),prompt=el('native-lab-prompt'),button=el('native-lab-reveal'),reference=el('native-lab-reference'),status=el('native-lab-status');
    let revision=0,pending=false;
    function draw(){
        revision++;pending=false;reference.hidden=true;reference.replaceChildren();status.textContent='';
        button.setAttribute('aria-expanded','false');button.textContent='Reveal native lab reference';button.removeAttribute('aria-disabled');
        const lab=course.labs.find(l=>l.id===select.value);
        const title=document.createElement('h4');title.textContent=lab.title;
        const text=document.createElement('p');text.textContent=lab.prompt;
        const label=document.createElement('p');label.className='keynote';label.textContent='Original SQLite task. Native syntax and assessment details may differ.';
        prompt.replaceChildren(title,text,label);
        const scope=course.native_learner;
        const dml=scope.dml.includes(lab.id),transaction=scope.transactions.includes(lab.id);
        const handoff=document.createElement('div');handoff.className='native-learner-handoff';
        const heading=document.createElement('strong');heading.textContent=dml?'Local learner assessment · DML pilot':transaction?'Local learner assessment · transaction candidate':'Reference study only';
        const detail=document.createElement('p');
        detail.textContent=dml?'The first 15 DML labs passed the two-engine integration pilot. Use a dedicated local Docker environment, not the retail database.':transaction?'This transaction assessment is implemented but requires its current native integration checks to pass. Observe the required intermediate states, not just the final rows.':'This lab has a native reference, but native learner grading is not implemented.';
        handoff.append(heading,detail);
        if(dml||transaction){
            const pre=document.createElement('pre');pre.className='example';pre.textContent='python -m academy.native_learner '+nativeEngine+' --lab '+lab.id+' --file answer.sql --accept-local-container-execution';
            const guide=document.createElement('p');guide.className='keynote';guide.textContent='Prepare the database and worker images using Setup. Local experimental tool only; no execution or grading occurs in this browser.';
            handoff.append(pre,guide);
        }
        prompt.appendChild(handoff);
    }
    select.onchange=draw;
    button.onclick=async()=>{
        if(pending)return;
        if(!reference.hidden){reference.hidden=true;button.setAttribute('aria-expanded','false');button.textContent='Reveal native lab reference';return}
        const id=select.value,dialect=nativeEngine,version=++revision;
        pending=true;button.setAttribute('aria-disabled','true');status.textContent='Loading native lab reference…';
        try{
            const response=await fetch('/api/native/labs/'+encodeURIComponent(id)+'/'+encodeURIComponent(dialect),{cache:'no-store'});
            const data=await response.json();
            if(!select.isConnected||version!==revision)return;
            if(!response.ok||data.id!==id||data.dialect!==dialect||data.mode!=='fixed_reference_only'||!Array.isArray(data.statements)||!data.statements.every(s=>typeof s==='string'))throw Error('Reference unavailable');
            const note=document.createElement('p');note.textContent=data.note;
            const steps=document.createElement('ol');steps.className='native-lab-steps';
            data.statements.forEach((sql,i)=>{
                const li=document.createElement('li'),label=document.createElement('span'),pre=document.createElement('pre');
                label.textContent='Statement '+(i+1);pre.className='example';pre.textContent=sql;pre.tabIndex=0;li.append(label,pre);steps.appendChild(li);
            });
            const warning=document.createElement('p');warning.className='keynote';warning.textContent='Do not execute these writable statements in the retail training database. Use an isolated lab fixture.';
            reference.replaceChildren(note,warning,steps);reference.hidden=false;button.setAttribute('aria-expanded','true');button.textContent='Hide native lab reference';status.textContent='Reference revealed.';
        }catch(e){if(select.isConnected&&version===revision)status.textContent='Unable to load the reference. Try again.'}
        finally{if(select.isConnected&&version===revision){pending=false;button.removeAttribute('aria-disabled')}}
    };
    draw();
}
let nativeSection='course';
function renderEngines(){
    const tasks=course.engines.filter(t=>t.level===nativeLevel);
    const t=tasks.find(x=>x.id===nativeId)||tasks[0];nativeId=t.id;
    const name=nativeEngine==='postgres'?'PostgreSQL 16':'SQL Server 2022';
    const sections=[['course','Course practice'],['challenges','Extra challenges'],['labs','Writable labs'],['setup','Setup']];
    const tabs='<div class="native-stage-tabs" role="tablist" aria-label="Native learning sections">'+sections.map(([id,label])=>'<button type="button" role="tab" id="native-tab-'+id+'" aria-controls="native-pane-'+id+'" aria-selected="'+(nativeSection===id)+'" tabindex="'+(nativeSection===id?'0':'-1')+'">'+label+'</button>').join('')+'</div>';
    const pane=(id,body)=>'<section class="native-pane" role="tabpanel" id="native-pane-'+id+'" aria-labelledby="native-tab-'+id+'"'+(nativeSection===id?'':' hidden')+'>'+body+'</section>';
    const filters=panel('<div class="native-filter-grid"><label class="filter-label" for="native-level">Level<select id="native-level">'+levels.map(v=>'<option '+(v===nativeLevel?'selected':'')+'>'+v+'</option>').join('')+'</select></label><label class="filter-label" for="native-engine">Native engine<select id="native-engine"><option value="postgres" '+(nativeEngine==='postgres'?'selected':'')+'>PostgreSQL</option><option value="sqlserver" '+(nativeEngine==='sqlserver'?'selected':'')+'>SQL Server</option></select></label></div>','native-filters');
    const challenge='<div class="project-workspace native-challenge-grid">'+panel('<h3>Choose a challenge</h3><div class="exercise-list">'+tasks.map(x=>'<button class="exercise-button" data-native="'+x.id+'" aria-current="'+(x.id===t.id)+'"><strong>'+esc(x.id+' · '+x.title)+'</strong></button>').join('')+'</div>')+panel('<div class="eyebrow">'+esc(t.id+' · '+t.level)+'</div><h2>'+esc(t.title)+'</h2><p>'+esc(t.prompt)+'</p><div class="note">'+esc(t.note)+'</div><h3>'+name+' practice</h3><p>Complete the environment setup first, then save your answer as answer.sql.</p><pre class="example">'+esc('python -m academy.engines practice '+nativeEngine+' --file answer.sql --exercise '+t.id)+'</pre><button id="native-solution" aria-expanded="'+nativeReveal+'">'+(nativeReveal?'Hide reference':'Reveal reference SQL')+'</button>'+(nativeReveal?'<pre class="example">'+esc(t[nativeEngine])+'</pre>':''))+'</div>';
    const setup=panel('<h3>Set up '+name+'</h3><p>Use dedicated local database instances only. Configure local passwords and Docker before provisioning. Review SQL Server licence terms if using that engine.</p><pre class="example">'+esc('docker compose -f compose.engines.yml --profile '+nativeEngine+' up -d '+nativeEngine+'\npython -m academy.engines provision '+nativeEngine)+'</pre><p>The read-only course uses the native student account. Writable labs use a separate experimental local learner tool, not this retail database.</p><h3>Local learner pilot setup</h3><p>On a trusted local Docker host, pull the chosen image and build the trusted worker. Review SQL Server Developer licensing if applicable. Do not use this candidate for remote or hostile submissions.</p><pre class="example">'+esc('docker pull '+(nativeEngine==='postgres'?'postgres:16':'mcr.microsoft.com/mssql/server:2022-latest')+'\\ndocker build -f academy/Dockerfile.native-learner -t academy-native-learner:local .')+'</pre><a href="https://github.com/LeonardLeo/SQL-Academy/blob/main/academy/ENGINES.md" target="_blank" rel="noopener noreferrer">Native environment guide</a>');
    el('content').innerHTML=heading('Native SQL environments','Choose the database engine and level, then work through course questions, extra challenges or writable references. Native execution uses local command-line tools.','200 original questions / 40 extra challenges / 40 lab references')+filters+tabs+pane('course',nativeCoveragePanel())+pane('challenges',challenge)+pane('labs',nativeLabPanel())+pane('setup',setup);
    function selectSection(id){
        nativeSection=id;
        for(const [key] of sections){
            const tab=el('native-tab-'+key),selected=key===id;
            tab.setAttribute('aria-selected',String(selected));tab.tabIndex=selected?0:-1;
            el('native-pane-'+key).hidden=!selected;
        }
        if(id==='labs')el('native-lab-disclosure').open=true;
        el('native-tab-'+id).focus();
    }
    sections.forEach(([id],index)=>{
        const tab=el('native-tab-'+id);
        tab.onclick=()=>selectSection(id);
        tab.onkeydown=e=>{
            let next=index;
            if(e.key==='ArrowRight')next=(index+1)%sections.length;
            else if(e.key==='ArrowLeft')next=(index+sections.length-1)%sections.length;
            else if(e.key==='Home')next=0;
            else if(e.key==='End')next=sections.length-1;
            else return;
            e.preventDefault();selectSection(sections[next][0]);
        };
    });
    el('native-level').onchange=e=>{nativeLevel=e.target.value;nativeReveal=false;renderEngines();el('native-level').focus()};
    el('native-engine').onchange=e=>{nativeEngine=e.target.value;nativeReveal=false;renderEngines();el('native-engine').focus()};
    el('native-solution').onclick=()=>{nativeReveal=!nativeReveal;renderEngines();el('native-solution').focus()};
    el('content').querySelectorAll('[data-native]').forEach(b=>b.onclick=()=>{nativeId=b.dataset.native;nativeReveal=false;renderEngines();el('content').querySelector('[data-native="'+nativeId+'"]').focus()});
    bindNativeCoverage();bindNativeLabs();
    if(nativeSection==='labs')el('native-lab-disclosure').open=true;
}

async function call(payload){const response=await fetch('/api/practice',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});return response.json()}
async function action(type){if(busy)return;remember();const id=currentId(),sql=el('editor').value;busy=true;const controls=[...el('content').querySelectorAll('button,select,textarea')];controls.forEach(c=>c.disabled=true);if(type!=='solution'){feedback={ok:true,message:'Executing SQL…'};renderFeedback()}try{const response=await call({action:type,id,sql});if(response.error)throw Error(response.error);if(type==='solution'){solution=response.solution;showSolution=true;if(!stored.passed[id])stored.assisted[id]=true;save()}else if(type==='run'){result=response;feedback={ok:true,message:'Query executed successfully. Run is not an assessed pass.'}}else{if(type==='lab')result=response;else if(response.preview)result=response.preview;stored.attempted[id]=true;save();feedback={ok:response.passed,message:response.message};if(response.passed){stored.passed[id]=true;save()}}}catch(e){feedback={ok:false,message:e.message||'Request failed.'}}finally{busy=false;controls.forEach(c=>c.disabled=false);renderPath();if(mode==='practice'||mode==='labs'){const target=el('feedback');if(target){renderFeedback();el('content').querySelectorAll('[data-exercise],[data-lab]').forEach(b=>{const i=b.dataset.exercise||b.dataset.lab;const s=b.querySelector('.state')||b.lastElementChild;if(s){s.textContent=status(i);s.className='state '+stateClass(i)}})}}}}
function render(){document.body.dataset.workspace=mode;renderPath();document.querySelectorAll('.tabs button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)));({overview:renderOverview,learn:renderLearn,practice:renderPractice,labs:renderLabs,schema:renderSchema,projects:renderProjects,engines:renderEngines,visual:renderVisual})[mode]()}
function closeMobilePath(){el('path-toggle').setAttribute('aria-expanded','false');el('path-toggle').textContent='Show lessons';el('path-body').classList.remove('expanded')}
el('path-toggle').onclick=()=>{const expanded=el('path-body').classList.toggle('expanded');el('path-toggle').setAttribute('aria-expanded',String(expanded));el('path-toggle').textContent=expanded?'Hide lessons':'Show lessons'};
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>setMode(b.dataset.mode));el('search').oninput=e=>{search=e.target.value;renderPath()};el('reset-progress').onclick=()=>{if(busy)return;if(confirm('Clear course progress, practice SQL and Chart Studio scores in this browser? Project submissions are kept; clear them individually in Projects.')){stored={passed:{},assisted:{},drafts:{},attempted:{}};save();visualReset();clearTransient();render()}};
fetch('/api/course').then(r=>{if(!r.ok)throw Error('Course unavailable');return r.json()}).then(data=>{course=data;render()}).catch(e=>{el('content').textContent='Unable to load the academy. Check that the local server is running.'});
