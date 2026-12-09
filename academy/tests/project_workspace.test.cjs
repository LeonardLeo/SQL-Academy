'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');

const root=path.join(__dirname,'..');
const projects=JSON.parse(fs.readFileSync(path.join(root,'projects.json'),'utf8'));
const code=fs.readFileSync(path.join(root,'static','project_workspace.js'),'utf8');
const clone=x=>JSON.parse(JSON.stringify(x));
function environment(storage=new Map(),fail=false){
    const context=vm.createContext({
        localStorage:{
            getItem:key=>{if(fail)throw Error('unavailable');return storage.get(key)||null},
            setItem:(key,value)=>{if(fail)throw Error('quota');storage.set(key,value)}
        }
    });
    vm.runInContext(code+'\nthis.workspace=ProjectWorkspace;',context);
    return context.workspace;
}
const sample=(sql='SELECT 1',extra={})=>({
    sql,dataset:'standard',seed:42,scale:1,data_version:'v1',
    columns:['result'],rows:[[1]],row_count:1,truncated:false,recorded:'2026-12-09T00:00:00Z',...extra
});

for(const project of projects){
    test(project.id+' initializes all task and review fields without a grade',()=>{
        const w=environment(),s=w.fresh(project);
        assert.equal(s.tasks.length,project.tasks.length);
        assert.equal(s.checks.length,project.checks.length);
        assert.equal(s.marks.length,project.rubric.length);
        assert.ok(s.marks.every(v=>v===null));
        assert.equal(w.progress(project,s).ready,false);
        assert.equal(w.progress(project,s).marked,0);
    });
}
test('zero awarded marks are different from an unscored criterion',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p);
    s.marks[0]=0;
    assert.equal(w.progress(p,s).marked,1);
    assert.equal(w.progress(p,s).score,0);
    assert.equal(w.progress(p,s).ready,false);
});
test('review completion is a learner assertion, not automated course grading',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p);
    s.tasks.forEach(t=>t.done=true);
    s.checks.fill(true);
    s.marks.fill(0);
    const result=w.progress(p,s);
    assert.equal(result.ready,true);
    assert.equal(result.score,0);
    assert.equal(result.max,p.rubric.reduce((n,r)=>n+r.marks,0));
});
test('wrong-project and wrong-version backups never populate another project',()=>{
    const w=environment(),p=projects[0],other=projects[1],s=w.fresh(other);
    s.tasks[0].queries[0].sql='SELECT 123';
    assert.equal(w.normalize(p,s).tasks[0].queries[0].sql,'');
    s.id=p.id;s.version=3;
    assert.equal(w.normalize(p,s).tasks[0].queries[0].sql,'');
});
test('normalization bounds text and rejects invalid marks and completion types',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p);
    s.tasks[0].queries[0].sql='x'.repeat(13000);s.tasks[0].notes='a'.repeat(9000);s.tasks[0].done='true';
    s.marks[0]=p.rubric[0].marks+1;s.marks[1]='1';s.marks[2]=0;s.checks[0]='true';s.summary='b'.repeat(13000);
    const n=w.normalize(p,s);
    assert.equal(n.tasks[0].queries[0].sql.length,12000);
    assert.equal(n.tasks[0].notes.length,8000);
    assert.equal(n.summary.length,12000);
    assert.equal(n.tasks[0].done,false);
    assert.equal(n.checks[0],false);
    assert.equal(n.marks[0],null);
    assert.equal(n.marks[1],null);
    assert.equal(n.marks[2],0);
});
test('evidence caps rows and cell lengths while retaining original result count',()=>{
    const w=environment(),e=w.evidence(sample('SELECT 1',{
        rows:Array.from({length:100},()=>['a'.repeat(500)]),row_count:6000
    }));
    assert.equal(e.row_count,6000);assert.equal(e.rows.length,10);
    assert.equal(e.rows[0][0].length,200);assert.equal(e.truncated,true);
});
test('evidence rejects wrong dataset metadata, invalid row widths and oversized result claims',()=>{
    const w=environment();
    for(const extra of [{seed:117},{scale:2},{dataset:'other'},{row_count:10001},{rows:[[1,2]]},{rows:[[{}]]},{row_count:0}]){
        assert.equal(w.evidence(sample('SELECT 1',extra)),null);
    }
});
test('empty results retain their columns and zero count',()=>{
    const w=environment(),e=w.evidence(sample('SELECT 1',{rows:[],row_count:0}));
    assert.equal(e.row_count,0);assert.equal(e.rows.length,0);assert.equal(e.truncated,false);
});
test('evidence cannot be restored under a different dataset key',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p);
    s.tasks[0].queries[0].results.alternate=sample();
    assert.equal(w.normalize(p,s).tasks[0].queries[0].results.alternate,undefined);
});
test('SQL and data-version changes mark recorded evidence stale',()=>{
    const w=environment(),record=w.evidence(sample()),task={sql:'SELECT 1'};
    assert.equal(w.stale(task,record,'v1'),false);
    assert.equal(w.stale(task,record,'v2'),true);
    task.sql='SELECT 2';assert.equal(w.stale(task,record,'v1'),true);
});
test('report contains assumptions, draft, recorded evidence, stale warning and self-assessment labels',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p);
    s.tasks[0].queries[0].sql='SELECT 2';s.tasks[0].notes='Check grain';s.tasks[0].queries[0].results.standard=w.evidence(sample());
    s.assisted=true;s.marks[0]=0;s.summary='Synthetic data only';
    const report=w.report(p,s,'v1');
    for(const phrase of ['not automatically graded','Reference opened: Yes','SELECT 2','Check grain','STALE:','Not scored','Synthetic data only'])
        assert.ok(report.includes(phrase),phrase);
});
test('project-specific storage persists assistance separately from other projects',()=>{
    const storage=new Map(),w=environment(storage),p=projects[0],other=projects[1];
    w.markAssisted(p);
    assert.equal(w.load(p).state.assisted,true);
    assert.equal(w.load(other).state.assisted,false);
    const reload=environment(storage);
    assert.equal(reload.load(p).state.assisted,true);
    assert.equal(reload.load(other).state.assisted,false);
});
test('storage errors are visible and current session work is retained',()=>{
    const w=environment(new Map(),true),p=projects[0];
    w.markAssisted(p);
    assert.equal(w.load(p).state.assisted,true);
    assert.match(w.load(p).warning,/session only/);
});

test('v1 backup migration retains task notes, scripts, old SQL and stale evidence',()=>{
    const w=environment(),p=projects[0],legacy={
        version:1,id:p.id,assisted:true,summary:'Final notes',checks:p.checks.map(()=>true),
        marks:p.rubric.map(r=>r.marks),tasks:p.tasks.map(()=>({
            sql:'SELECT 2',scripts:'SELECT 3;',notes:'Reconcile totals',done:true,
            results:{standard:sample('SELECT 1'),alternate:sample('SELECT 2',{dataset:'alternate',seed:117,scale:2})}
        }))
    };
    const next=w.normalize(p,legacy);
    assert.equal(next.version,2);assert.equal(next.activeTask,0);
    assert.equal(next.tasks.length,legacy.tasks.length);
    assert.equal(next.assisted,true);assert.equal(next.summary,legacy.summary);
    assert.equal(next.tasks[0].selected,'q1');
    assert.equal(next.tasks[0].notes,'Reconcile totals');assert.equal(next.tasks[0].scripts,'SELECT 3;');
    assert.equal(next.tasks[0].done,true);
    const query=w.currentQuery(next.tasks[0]);
    assert.equal(query.sql,'SELECT 2');assert.equal(query.results.standard.sql,'SELECT 1');
    assert.equal(query.results.alternate.sql,'SELECT 2');
    assert.equal(w.stale(query,query.results.standard,'v1'),true);
    assert.equal(w.stale(query,query.results.alternate,'v1'),false);
    assert.equal(w.progress(p,next).ready,true);
});
test('v1 local storage is loaded without overwriting its original contents',()=>{
    const p=projects[0],storage=new Map(),key='ocean-blue-project-v1:'+p.id;
    const raw=JSON.stringify({version:1,id:p.id,tasks:[{sql:'SELECT 4'}]});
    storage.set(key,raw);
    const w=environment(storage);
    assert.equal(w.currentQuery(w.load(p).state.tasks[0]).sql,'SELECT 4');
    assert.equal(storage.get(key),raw);
});
test('named query slots isolate drafts and both datasets',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p),t=s.tasks[0];
    const first=w.currentQuery(t);first.sql='SELECT 1';first.results.standard=sample();
    const second=w.addQuery(t);second.name='Reconciliation';second.sql='SELECT 2';
    second.results.standard=sample('SELECT 2');second.results.alternate=sample('SELECT 2',{dataset:'alternate',seed:117,scale:2});
    assert.equal(t.selected,second.id);assert.equal(first.sql,'SELECT 1');
    assert.equal(first.results.standard.sql,'SELECT 1');assert.equal(first.results.alternate,undefined);
    const restored=w.normalize(p,clone(s));assert.equal(restored.tasks[0].queries.length,2);
    assert.equal(w.currentQuery(restored.tasks[0]).name,'Reconciliation');
    assert.equal(w.currentQuery(restored.tasks[0]).results.alternate.sql,'SELECT 2');
});
test('maximum six slots per task, unique IDs and last-slot deletion guard',()=>{
    const w=environment(),p=projects[0],t=w.fresh(p).tasks[0];
    assert.equal(w.removeQuery(t,'q1'),false);
    for(let i=0;i<5;i++)assert.ok(w.addQuery(t));
    assert.equal(w.addQuery(t),null);
    assert.equal(new Set(t.queries.map(q=>q.id)).size,6);
    assert.equal(w.removeQuery(t,'q3'),true);
    assert.equal(w.addQuery(t).id,'q3');
    assert.equal(t.queries.length,6);
    assert.equal(w.removeQuery(t,'unknown'),false);
});
test('malformed slots, invalid selections and names are normalized',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p);
    s.activeTask=500;
    s.tasks[0].selected='q9';
    s.tasks[0].queries=[{id:'q2',name:'x'.repeat(100),sql:'SELECT 2',results:{}},
        {id:'q2',sql:'SELECT 3'},{id:'q9',sql:'SELECT 9'},null];
    const restored=w.normalize(p,s);
    assert.equal(restored.activeTask,0);
    assert.equal(restored.tasks[0].queries.length,1);
    assert.equal(restored.tasks[0].selected,'q2');
    assert.equal(w.currentQuery(restored.tasks[0]).name.length,80);
});
test('submission contains all named statements and exact recorded SQL even after edits',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p),t=s.tasks[0];
    const first=w.currentQuery(t);first.name='Count orders';first.sql='SELECT 7';first.results.standard=sample('SELECT 6');
    const second=w.addQuery(t);second.name='Check stock';second.sql='SELECT 8';second.results.standard=sample('SELECT 8');
    const report=w.report(p,s,'v1');
    for(const term of ['Count orders','Check stock','SELECT 7','Executed SQL:\nSELECT 6','STALE:','SELECT 8','Matches saved SQL draft'])assert.ok(report.includes(term),term);
});
test('data-version staleness is independent for every named query',()=>{
    const w=environment(),p=projects[0],t=w.fresh(p).tasks[0],first=w.currentQuery(t);
    first.sql='SELECT 1';first.results.standard=sample();
    const second=w.addQuery(t);second.sql='SELECT 2';second.results.standard=sample('SELECT 2',{data_version:'v2'});
    assert.equal(w.stale(first,first.results.standard,'v2'),true);
    assert.equal(w.stale(second,second.results.standard,'v2'),false);
});
test('active task and query selection persist without affecting another task',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p);s.activeTask=1;
    w.addQuery(s.tasks[1]).name='Extra evidence';
    const n=w.normalize(p,clone(s));
    assert.equal(n.activeTask,1);assert.equal(n.tasks[1].selected,'q2');
    assert.equal(n.tasks[0].selected,'q1');
});

test('strict restore accepts complete version 1 and version 2 exports',()=>{
    const w=environment(),p=projects[0],old={version:1,id:p.id,updated:null,assisted:false,summary:'',
        tasks:p.tasks.map(()=>({sql:'SELECT 1',notes:'',done:false,results:{standard:sample()}})),
        checks:p.checks.map(()=>false),marks:p.rubric.map(()=>null)};
    const migrated=w.validateBackup(p,old);
    assert.equal(migrated.version,2);
    assert.equal(w.currentQuery(migrated.tasks[0]).results.standard.row_count,1);
    const next=w.addQuery(migrated.tasks[0]);next.name='Stock';next.sql='SELECT 2';
    assert.equal(w.currentQuery(w.validateBackup(p,clone(migrated)).tasks[0]).name,'Stock');
});
test('strict restore rejects malformed data rather than silently dropping evidence',()=>{
    const w=environment(),p=projects[0],base=w.fresh(p);
    base.tasks[0].queries[0].results.standard=sample();
    for(const modify of [
        s=>{s.tasks[0].queries.push(clone(s.tasks[0].queries[0]))},
        s=>{s.tasks[0].selected='q6'},
        s=>{s.tasks[0].queries[0].sql='x'.repeat(12001)},
        s=>{s.tasks[0].queries[0].results.standard.seed=117},
        s=>{s.tasks[0].queries[0].results.standard.rows=[[1,2]]},
        s=>{s.tasks[0].queries[0].results.standard.rows=[[{}]]},
        s=>{s.tasks[0].queries[0].results.standard.rows=[[NaN]];s.tasks[0].queries[0].results.standard.columns=[]},
        s=>{s.marks[0]=p.rubric[0].marks+1},
        s=>{s.checks[0]='true'},
        s=>{s.activeTask=99},
        s=>{s.tasks[0].queries=[]}
    ]){
        const bad=clone(base);modify(bad);
        assert.throws(()=>w.validateBackup(p,bad),/invalid project data/);
    }
    assert.equal(base.tasks[0].queries.length,1);
    assert.equal(base.tasks[0].queries[0].results.standard.row_count,1);
});
test('wrong-project restore has no effect on cached state',()=>{
    const w=environment(),p=projects[0],entry=w.load(p);entry.state.tasks[0].queries[0].sql='SELECT 10';
    assert.throws(()=>w.validateBackup(p,w.fresh(projects[1])),/exact project/);
    assert.equal(w.currentQuery(w.load(p).state.tasks[0]).sql,'SELECT 10');
});

test('intervening tab changes are detected instead of overwriting newer saved work',()=>{
    const storage=new Map(),p=projects[0],first=environment(storage),second=environment(storage);
    const a=first.load(p),b=second.load(p);
    first.currentQuery(a.state.tasks[0]).sql='SELECT 100';
    second.currentQuery(b.state.tasks[0]).sql='SELECT 200';
    first.markAssisted(p);
    const key='ocean-blue-project-v1:'+p.id,original=storage.get(key);
    second.markAssisted(p);
    assert.equal(storage.get(key),original);
    assert.match(b.warning,/another tab/);
    assert.equal(second.currentQuery(b.state.tasks[0]).sql,'SELECT 200');
    const reopened=environment(storage);
    assert.equal(reopened.currentQuery(reopened.load(p).state.tasks[0]).sql,'SELECT 100');
});
test('invalid persisted data is preserved until an explicit restore or reset',()=>{
    const p=projects[0],storage=new Map(),key='ocean-blue-project-v1:'+p.id;
    const invalid='{"version":99,"future_data":"do not overwrite"}';
    storage.set(key,invalid);
    const w=environment(storage),entry=w.load(p);
    assert.equal(entry.blocked,true);
    w.currentQuery(entry.state.tasks[0]).sql='SELECT 1';
    w.markAssisted(p);
    assert.equal(storage.get(key),invalid);
    assert.match(entry.warning,/not been overwritten/);
});
test('a fresh version 2 project can be loaded without a recovery warning',()=>{
    const p=projects[0],storage=new Map(),w=environment(storage);
    w.currentQuery(w.load(p).state.tasks[0]).sql='SELECT 1';
    w.markAssisted(p);
    const reopened=environment(storage).load(p);
    assert.equal(reopened.blocked,false);assert.equal(reopened.warning,'');
});
