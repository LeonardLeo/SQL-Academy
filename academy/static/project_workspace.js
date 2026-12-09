/* Local project submissions. No project drafts are sent to the server except SQL explicitly run. */
'use strict';
const ProjectWorkspace=(()=>{
    const prefix='ocean-blue-project-v1:';
    const cache=new Map();
    const limit={sql:12000,notes:8000,summary:12000};
    const datasets=['standard','alternate'];
    const string=(v,max)=>typeof v==='string'?v.slice(0,max):'';
    const emptyTask=()=>({sql:'',scripts:'',notes:'',done:false,results:{}});
    function fresh(project){
        return {version:1,id:project.id,tasks:project.tasks.map(emptyTask),
            checks:project.checks.map(()=>false),marks:project.rubric.map(()=>null),summary:'',assisted:false,updated:null};
    }
    function evidence(raw){
        if(!raw||typeof raw!=='object'||!datasets.includes(raw.dataset)||
           !Number.isSafeInteger(raw.row_count)||raw.row_count<0||raw.row_count>10000||
           !Array.isArray(raw.columns)||!raw.columns.length||raw.columns.length>100||
           !Array.isArray(raw.rows)||typeof raw.sql!=='string'||!raw.sql.trim()||raw.sql.length>limit.sql||
           !Number.isSafeInteger(raw.seed)||!Number.isSafeInteger(raw.scale))return null;
        const columns=raw.columns.map(c=>string(c,120));
        const rows=[];
        let truncated=raw.rows.length>10||raw.row_count>raw.rows.length;
        if(raw.rows.length>100||raw.rows.length>raw.row_count||raw.seed!==(raw.dataset==='standard'?42:117)||raw.scale!==(raw.dataset==='standard'?1:2))return null;
        for(const row of raw.rows.slice(0,10)){
            if(!Array.isArray(row)||row.length!==columns.length)return null;
            const clean=[];
            for(const cell of row){
                if(cell===null||typeof cell==='boolean'||typeof cell==='number'&&Number.isFinite(cell))clean.push(cell);
                else if(typeof cell==='string'){
                    if(cell.length>200)truncated=true;
                    clean.push(cell.slice(0,200));
                }else return null;
            }
            rows.push(clean);
        }
        // Keep each evidence record small enough for ordinary browser storage.
        while(rows.length&&JSON.stringify({columns,rows}).length>24000){rows.pop();truncated=true}
        return {dataset:raw.dataset,seed:raw.seed,scale:raw.scale,data_version:string(String(raw.data_version??''),80),
            sql:raw.sql,columns,rows,row_count:raw.row_count,
            truncated:truncated||raw.truncated===true,recorded:string(raw.recorded,40)};
    }
    function normalize(project,raw){
        const state=fresh(project);
        if(!raw||raw.version!==1||raw.id!==project.id)return state;
        state.tasks.forEach((task,i)=>{
            const from=Array.isArray(raw.tasks)?raw.tasks[i]:null;
            if(!from||typeof from!=='object')return;
            task.sql=string(from.sql,limit.sql);task.scripts=string(from.scripts,24000);task.notes=string(from.notes,limit.notes);task.done=from.done===true;
            for(const name of datasets){
                const record=evidence(from.results?.[name]);
                if(record&&record.dataset===name)task.results[name]=record;
            }
        });
        state.checks=state.checks.map((_,i)=>raw.checks?.[i]===true);
        state.marks=state.marks.map((_,i)=>{
            const value=raw.marks?.[i];
            return Number.isInteger(value)&&value>=0&&value<=project.rubric[i].marks?value:null;
        });
        state.summary=string(raw.summary,limit.summary);
        state.assisted=raw.assisted===true;
        state.updated=typeof raw.updated==='string'?raw.updated.slice(0,40):null;
        return state;
    }
    function load(project){
        if(cache.has(project.id))return cache.get(project.id);
        let raw=null,warning='';
        try{raw=JSON.parse(localStorage.getItem(prefix+project.id)||'null')}
        catch(_){warning='Saved data could not be read. Work will be kept in this session; export a backup.'}
        const entry={state:normalize(project,raw),warning};
        cache.set(project.id,entry);
        return entry;
    }
    function persist(project,entry){
        entry.state.updated=new Date().toISOString();
        try{localStorage.setItem(prefix+project.id,JSON.stringify(entry.state));entry.warning='';return true}
        catch(_){entry.warning='Browser storage is unavailable or full. Changes are kept in this session only; export your work before leaving.';return false}
    }
    function reset(project){
        const entry=load(project);entry.state=fresh(project);persist(project,entry);return entry;
    }
    function markAssisted(project){
        const entry=load(project);
        if(!entry.state.assisted){entry.state.assisted=true;persist(project,entry)}
    }
    function progress(project,state){
        const completed=state.tasks.filter(t=>t.done).length;
        const checks=state.checks.filter(Boolean).length;
        const marked=state.marks.filter(v=>v!==null).length;
        const score=state.marks.reduce((n,v)=>n+(v??0),0);
        const max=project.rubric.reduce((n,r)=>n+r.marks,0);
        return {completed,checks,marked,score,max,ready:completed===project.tasks.length&&checks===project.checks.length&&marked===project.rubric.length};
    }
    const stale=(task,record,dataVersion)=>task.sql!==record.sql||(dataVersion!==undefined&&record.data_version!==String(dataVersion));
    function report(project,state,dataVersion){
        const p=progress(project,state);
        const lines=[project.id+' — '+project.title,'Local learner submission (not automatically graded)',
            'Exported: '+new Date().toISOString(),'Reference opened: '+(state.assisted?'Yes':'No'),
            'Tasks marked complete: '+p.completed+'/'+project.tasks.length,
            'Checks marked complete: '+p.checks+'/'+project.checks.length,
            'Self-assessed marks: '+p.score+'/'+p.max+' ('+p.marked+'/'+project.rubric.length+' criteria scored)',''];
        state.tasks.forEach((task,i)=>{
            lines.push('TASK '+(i+1)+': '+project.tasks[i], 'Marked complete: '+(task.done?'Yes':'No'),
                'SQL draft:',task.sql||'(Not recorded)','Supporting SQL scripts (not executed as a batch):',task.scripts||'(Not recorded)','Analysis and interpretation:',task.notes||'(Not recorded)');
            for(const name of datasets){
                const record=task.results[name];if(!record)continue;
                lines.push('Recorded '+name+' result: seed '+record.seed+', scale '+record.scale+
                    ', data version '+record.data_version+', '+record.row_count+' rows.',
                    stale(task,record,dataVersion)?'STALE: SQL or training data version has changed since this result was recorded.':'Matches saved SQL draft and training data version.',
                    'Captured preview ('+record.rows.length+' rows; cells may be shortened):',
                    JSON.stringify({columns:record.columns,rows:record.rows},null,2));
            }
            lines.push('');
        });
        lines.push('RECONCILIATION CHECKS',...project.checks.map((c,i)=>(state.checks[i]?'[x] ':'[ ] ')+c),
            '', 'SELF-ASSESSMENT',...project.rubric.map((r,i)=>r.criterion+': '+(state.marks[i]===null?'Not scored':state.marks[i])+'/'+r.marks),
            '', 'FINAL FINDINGS AND LIMITATIONS',state.summary||'(Not recorded)','');
        return lines.join('\n');
    }
    function download(name,text,type){
        const url=URL.createObjectURL(new Blob([text],{type}));
        const link=document.createElement('a');link.href=url;link.download=name;
        document.body.appendChild(link);link.click();link.remove();
        setTimeout(()=>URL.revokeObjectURL(url),1000);
    }
    function markup(project){
        return '<div class="project-submission-head"><div><h3>Your project workspace</h3><p>Write, run and record your own analysis. This is a local portfolio draft, not an automatically graded assignment.</p></div><span id="project-local-state" class="project-local-state"></span></div>'+
            '<div class="project-progress-grid"><div><strong id="project-task-progress"></strong><span>Tasks complete</span></div><div><strong id="project-check-progress"></strong><span>Checks complete</span></div><div><strong id="project-mark-progress"></strong><span>Self-assessed marks</span></div></div>'+
            '<label class="filter-label" for="project-draft-task">Work on task<select id="project-draft-task">'+project.tasks.map((_,i)=>'<option value="'+i+'">Task '+(i+1)+'</option>').join('')+'</select></label>'+
            '<p id="project-draft-prompt" class="project-task-prompt"></p><button type="button" id="project-get-hint">Get a hint for this task</button>'+
            '<label class="project-field-label" for="project-draft-sql">SQL draft</label><textarea id="project-draft-sql" class="editor project-draft-sql" rows="9" maxlength="12000" spellcheck="false" autocapitalize="off" autocomplete="off" placeholder="Write one read-only SQL statement to test"></textarea>'+
            '<details class="project-submission-section" id="project-schema"><summary>Database reference</summary><label class="filter-label" for="project-schema-table">Table or view<select id="project-schema-table"></select></label><div id="project-schema-columns"></div></details><div class="project-run-controls"><label class="filter-label" for="project-dataset">Training dataset<select id="project-dataset"><option value="standard">Standard · seed 42 / scale 1</option><option value="alternate">Alternate · seed 117 / scale 2</option></select></label><button type="button" class="primary" id="project-run">Run SQL</button><button type="button" id="project-record" disabled>Record result</button></div>'+
            '<p id="project-run-status" role="status" aria-live="polite"></p><div id="project-run-output"></div><div id="project-evidence"></div>'+
            '<details class="project-submission-section"><summary>Supporting SQL scripts</summary><p>Save additional queries required for this task. These are included in your submission but not executed as a batch. Copy an individual statement into the SQL draft to run it.</p><label class="project-field-label" for="project-draft-scripts">Additional SQL</label><textarea id="project-draft-scripts" class="project-draft-sql" rows="6" maxlength="24000" spellcheck="false" autocomplete="off" placeholder="Save supporting queries, checks and alternate approaches"></textarea></details>'+
            '<label class="project-field-label" for="project-draft-notes">Analysis, evidence and limitations</label><textarea id="project-draft-notes" rows="4" maxlength="8000" placeholder="Explain your results, grain, assumptions and checks"></textarea>'+
            '<label class="project-check-line"><input type="checkbox" id="project-task-done"> I have completed this task</label>'+
            '<details class="project-submission-section"><summary>Reconciliation checklist</summary><div id="project-checks"></div></details>'+
            '<details class="project-submission-section"><summary>Self-assessment rubric</summary><p>Choose your own mark for each original criterion. Unscored criteria are not zero marks and nothing here counts toward verified course progress.</p><div id="project-rubric"></div></details>'+
            '<label class="project-field-label" for="project-summary">Final findings and recommendations</label><textarea id="project-summary" rows="5" maxlength="12000" placeholder="Summarise the business findings and limitations"></textarea>'+
            '<p id="project-assistance"></p><p id="project-save-status" role="status" aria-live="polite"></p>'+
            '<div class="project-export-controls"><button type="button" id="project-export" class="primary">Export submission</button><button type="button" id="project-backup">Export backup JSON</button><button type="button" id="project-restore">Restore backup</button><input id="project-import" type="file" accept=".json,application/json" hidden><button type="button" id="project-reset">Clear this project</button></div>'+
            '<p class="keynote">Saved in this browser only. Export a backup before clearing site data or moving to another device.</p>';
    }
    function bindSchemaReference(schema){
        const select=document.getElementById('project-schema-table'),target=document.getElementById('project-schema-columns');
        for(const relation of schema){
            const option=document.createElement('option');option.value=relation.name;option.textContent=relation.name;select.appendChild(option);
        }
        function draw(){
            const relation=schema.find(r=>r.name===select.value);target.replaceChildren();
            if(!relation)return;
            const count=document.createElement('p');count.className='keynote';count.textContent=Number(relation.rows).toLocaleString('en-GB')+' rows in the standard dataset';
            const columns=document.createElement('div');columns.className='reference-columns';
            for(const column of relation.columns){
                const row=document.createElement('div'),name=document.createElement('code'),type=document.createElement('span');
                name.textContent=column.name;type.textContent=column.type+(column.pk?' · PK':'');row.append(name,type);columns.appendChild(row);
            }
            target.append(count,columns);
            for(const fk of relation.foreign_keys||[]){
                const p=document.createElement('p');p.className='reference-key';p.textContent=fk.column+' → '+fk.table+'.'+fk.target;target.appendChild(p);
            }
        }
        select.onchange=draw;draw();
    }
    function bind(project,dataVersion,schema){
        const $=id=>document.getElementById(id);
        const root=$('project-draft-sql'),entry=load(project);
        if(!root)return;
        const active=()=>root.isConnected;
        const taskSelect=$('project-draft-task'),dataset=$('project-dataset'),sql=root,notes=$('project-draft-notes');
        const scripts=$('project-draft-scripts'),done=$('project-task-done'),run=$('project-run'),record=$('project-record'),output=$('project-run-output');
        const status=$('project-run-status'),saveStatus=$('project-save-status'),summary=$('project-summary');
        let current=0,last=null,pending=false,revision=0;
        const task=()=>entry.state.tasks[current];
        enhanceSqlEditor(sql,schema);
        sql.addEventListener("keydown",e=>{if(e.key==="Enter"&&(e.ctrlKey||e.metaKey)){e.preventDefault();run.click()}});
        bindSchemaReference(schema);
        function updateSummary(){
            const p=progress(project,entry.state);
            $('project-task-progress').textContent=p.completed+'/'+project.tasks.length;
            $('project-check-progress').textContent=p.checks+'/'+project.checks.length;
            $('project-mark-progress').textContent=p.marked?p.score+'/'+p.max+' ('+p.marked+'/'+project.rubric.length+')':'—/'+p.max;
            $('project-local-state').textContent=p.ready?'Self-review complete':(p.completed||p.checks||p.marked||entry.state.summary||entry.state.assisted||entry.state.tasks.some(t=>t.sql||t.scripts||t.notes||Object.keys(t.results).length))?'In progress':'Not started';
            $('project-assistance').textContent=entry.state.assisted?'Worked reference opened for this project. Self-assessment remains separate.':'Worked reference not opened for this project.';
            const row=document.querySelector('[data-project="'+project.id+'"] .project-catalogue-progress');
            if(row)row.textContent=p.completed+'/'+project.tasks.length+' tasks';
            saveStatus.textContent=entry.warning|| (entry.state.updated?'Saved in this browser.':'No local changes yet.');
        }
        function save(){
            persist(project,entry);updateSummary();
        }
        function renderEvidence(){
            const target=$('project-evidence');target.replaceChildren();
            for(const name of datasets){
                const e=task().results[name];if(!e)continue;
                const details=document.createElement('details'),heading=document.createElement('summary');
                details.className='project-evidence-row'+(stale(task(),e,dataVersion)?' project-stale':'');
                heading.textContent=name[0].toUpperCase()+name.slice(1)+': '+e.row_count.toLocaleString('en-GB')+
                    ' rows recorded; '+e.rows.length+' preview rows saved.'+(stale(task(),e,dataVersion)?' Stale — SQL or training data version changed since recording.':' Matches current SQL and data version.');
                const caption=document.createElement('p');caption.textContent='Seed '+e.seed+' · Scale '+e.scale+' · Recorded '+(e.recorded||'date unavailable')+(e.truncated?' · Bounded preview':'');
                const pre=document.createElement('pre');pre.className='example';pre.textContent=e.sql;pre.tabIndex=0;pre.setAttribute('aria-label','Recorded SQL statement');
                const wrap=document.createElement('div');wrap.className='scroll';wrap.tabIndex=0;wrap.setAttribute('role','region');wrap.setAttribute('aria-label','Recorded '+name+' results');
                const table=document.createElement('table'),head=table.createTHead().insertRow();
                e.columns.forEach(c=>{const th=document.createElement('th');th.scope='col';th.textContent=c;head.appendChild(th)});
                const body=table.createTBody();
                e.rows.forEach(row=>{const tr=body.insertRow();row.forEach(v=>{tr.insertCell().textContent=v===null?'NULL':String(v)})});
                wrap.appendChild(table);
                details.append(heading,caption,pre,wrap);target.appendChild(details);
            }
        }
        function invalidate(){
            revision++;last=null;record.disabled=true;output.replaceChildren();status.textContent='Run the current SQL to inspect results.';
        }
        function drawTask(){
            current=Number(taskSelect.value);invalidate();
            $('project-draft-prompt').textContent=project.tasks[current];sql.value=task().sql;scripts.value=task().scripts;notes.value=task().notes;
            done.checked=task().done;sql.dispatchEvent(new Event("sqlrefresh"));renderEvidence();
        }
        function drawReview(){
            const checks=$('project-checks'),rubric=$('project-rubric');checks.replaceChildren();rubric.replaceChildren();
            project.checks.forEach((c,i)=>{
                const label=document.createElement('label'),input=document.createElement('input');
                label.className='project-check-line';input.type='checkbox';input.checked=entry.state.checks[i];
                input.onchange=()=>{entry.state.checks[i]=input.checked;save()};label.append(input,document.createTextNode(c));checks.appendChild(label);
            });
            project.rubric.forEach((r,i)=>{
                const label=document.createElement('label'),select=document.createElement('select');
                label.className='project-rubric-row';label.append(document.createTextNode(r.criterion+' ('+r.marks+' marks)'));
                for(let n=-1;n<=r.marks;n++){
                    const option=document.createElement('option');option.value=n<0?'':String(n);option.textContent=n<0?'Not scored':n+'/'+r.marks;select.appendChild(option);
                }
                select.value=entry.state.marks[i]===null?'':String(entry.state.marks[i]);
                select.onchange=()=>{entry.state.marks[i]=select.value===''?null:Number(select.value);save()};label.appendChild(select);rubric.appendChild(label);
            });
            summary.value=entry.state.summary;updateSummary();
        }
        sql.oninput=()=>{task().sql=sql.value;invalidate();renderEvidence();save()};
        scripts.oninput=()=>{task().scripts=scripts.value;save()};
        notes.oninput=()=>{task().notes=notes.value;save()};
        done.onchange=()=>{task().done=done.checked;save()};
        summary.oninput=()=>{entry.state.summary=summary.value;save()};
        taskSelect.onchange=drawTask;dataset.onchange=invalidate;
        run.onclick=async()=>{
            if(pending)return;
            if(!sql.value.trim()){status.textContent='Enter a read-only SQL statement first.';return}
            const version=++revision,index=current,query=sql.value,name=dataset.value;
            pending=true;run.setAttribute('aria-disabled','true');record.disabled=true;last=null;
            output.replaceChildren();status.textContent='Running SQL on the '+name+' dataset…';
            try{
                const response=await fetch('/api/practice',{method:'POST',headers:{'Content-Type':'application/json'},
                    body:JSON.stringify({action:'project_run',id:project.id,task:index+1,dataset:name,sql:query})});
                const data=await response.json();
                if(!active()||revision!==version)return;
                if(!response.ok||data.error)throw Error(data.error||'Query failed.');
                if(data.id!==project.id||data.task!==index+1||data.dataset!==name||!Array.isArray(data.rows)||!Array.isArray(data.columns))throw Error('Unexpected query result.');
                last={...data,sql:query,recorded:new Date().toISOString()};
                status.textContent=data.row_count.toLocaleString('en-GB')+' rows returned on the '+name+' dataset. Execution is not a grade.';
                const wrap=document.createElement('div');wrap.className='scroll';wrap.tabIndex=0;wrap.setAttribute('role','region');wrap.setAttribute('aria-label','Project SQL results');
                const table=document.createElement('table'),head=table.createTHead().insertRow();
                data.columns.forEach(c=>{const th=document.createElement('th');th.scope='col';th.textContent=c;head.appendChild(th)});
                const body=table.createTBody();
                data.rows.forEach(row=>{const tr=body.insertRow();row.forEach(v=>{tr.insertCell().textContent=v===null?'NULL':String(v)})});
                wrap.appendChild(table);output.appendChild(wrap);
                if(data.truncated){const p=document.createElement('p');p.textContent='Showing the first 100 rows; export or narrow your SQL for detailed analysis.';output.appendChild(p)}
                record.disabled=false;
            }catch(e){if(active()&&revision===version)status.textContent=e.message||'Unable to execute SQL.'}
            finally{pending=false;if(active())run.removeAttribute('aria-disabled')}
        };
        record.onclick=()=>{
            if(!last||last.sql!==task().sql||last.dataset!==dataset.value)return;
            const captured=evidence(last);
            if(!captured){status.textContent='Could not record this result. Narrow the query and try again.';return}
            task().results[captured.dataset]=captured;renderEvidence();save();status.textContent='Result recorded locally. A bounded preview is included in your submission.';
        };
        $('project-export').onclick=()=>download(project.id+'-submission.txt',report(project,entry.state,dataVersion),'text/plain;charset=utf-8');
        $('project-backup').onclick=()=>download(project.id+'-backup.json',JSON.stringify(entry.state,null,2),'application/json');
        $('project-restore').onclick=()=>$('project-import').click();
        $('project-import').onchange=async e=>{
            const file=e.target.files[0];e.target.value='';if(!file)return;
            try{
                if(file.size>2000000)throw Error('Backup exceeds 2 MB.');
                const raw=JSON.parse(await file.text());
                if(!active())return;
                if(!raw||raw.version!==1||raw.id!==project.id||!Array.isArray(raw.tasks)||raw.tasks.length!==project.tasks.length||
                   !Array.isArray(raw.checks)||raw.checks.length!==project.checks.length||!Array.isArray(raw.marks)||raw.marks.length!==project.rubric.length)
                    throw Error('Choose a backup for this exact project and version.');
                if(!confirm('Replace the saved work for '+project.id+' with this backup?'))return;
                entry.state=normalize(project,raw);drawTask();drawReview();save();
            }catch(error){if(active())saveStatus.textContent=error.message||'Unable to restore this backup.'}
        };
        $('project-reset').onclick=()=>{
            if(!confirm('Clear drafts, recorded results, checks and self-assessment for '+project.id+' only?'))return;
            reset(project);drawTask();drawReview();
        };
        drawTask();drawReview();
        // A reference can be opened after the editor is mounted.
        root.addEventListener('project-assistance-change',updateSummary);
    }
    return {markup,bind,load,markAssisted,progress,normalize,fresh,evidence,report,stale};
})();
