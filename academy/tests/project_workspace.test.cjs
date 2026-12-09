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
    s.tasks[0].sql='SELECT 123';
    assert.equal(w.normalize(p,s).tasks[0].sql,'');
    s.id=p.id;s.version=2;
    assert.equal(w.normalize(p,s).tasks[0].sql,'');
});
test('normalization bounds text and rejects invalid marks and completion types',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p);
    s.tasks[0].sql='x'.repeat(13000);s.tasks[0].notes='a'.repeat(9000);s.tasks[0].done='true';
    s.marks[0]=p.rubric[0].marks+1;s.marks[1]='1';s.marks[2]=0;s.checks[0]='true';s.summary='b'.repeat(13000);
    const n=w.normalize(p,s);
    assert.equal(n.tasks[0].sql.length,12000);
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
    s.tasks[0].results.alternate=sample();
    assert.equal(w.normalize(p,s).tasks[0].results.alternate,undefined);
});
test('SQL and data-version changes mark recorded evidence stale',()=>{
    const w=environment(),record=w.evidence(sample()),task={sql:'SELECT 1'};
    assert.equal(w.stale(task,record,'v1'),false);
    assert.equal(w.stale(task,record,'v2'),true);
    task.sql='SELECT 2';assert.equal(w.stale(task,record,'v1'),true);
});
test('report contains assumptions, draft, recorded evidence, stale warning and self-assessment labels',()=>{
    const w=environment(),p=projects[0],s=w.fresh(p);
    s.tasks[0].sql='SELECT 2';s.tasks[0].notes='Check grain';s.tasks[0].results.standard=w.evidence(sample());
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
