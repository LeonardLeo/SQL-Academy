/* Local SQL token highlighting and schema-aware completion; no remote editor dependency. */
function enhanceSqlEditor(editor,schema){
    const keywords='SELECT FROM WHERE JOIN LEFT RIGHT FULL INNER OUTER CROSS ON USING AS DISTINCT ORDER BY GROUP HAVING LIMIT OFFSET ASC DESC AND OR NOT IN IS NULL CASE WHEN THEN ELSE END WITH RECURSIVE UNION ALL INTERSECT EXCEPT OVER PARTITION ROWS RANGE BETWEEN UNBOUNDED PRECEDING FOLLOWING CURRENT ROW INSERT INTO VALUES UPDATE SET DELETE CREATE TABLE VIEW INDEX TRIGGER ALTER ADD COLUMN DROP BEGIN COMMIT ROLLBACK SAVEPOINT RELEASE CONFLICT DO PRIMARY KEY FOREIGN REFERENCES CHECK DEFAULT UNIQUE NOT EXISTS EXPLAIN QUERY PLAN TEMP RETURNING'.split(' ');
    const functions='COUNT SUM AVG MIN MAX ROUND COALESCE NULLIF CAST ABS LOWER UPPER LENGTH SUBSTR INSTR STRFTIME JULIANDAY DATE ROW_NUMBER RANK DENSE_RANK LAG LEAD NTILE FIRST_VALUE LAST_VALUE PERCENT_RANK'.split(' ');
    const escape=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
    const relations=schema||[{name:'items',columns:['id','name','stock','price_cents'].map(name=>({name}))},{name:'purchases',columns:['id','item_id','qty'].map(name=>({name}))}];
    const wrap=document.createElement('div');wrap.className='sql-editor-wrap';editor.before(wrap);wrap.append(editor);
    const pre=document.createElement('pre');pre.className='sql-highlight';pre.setAttribute('aria-hidden','true');wrap.prepend(pre);
    const suggest=document.createElement('div');suggest.id='sql-completions';suggest.className='sql-completions';suggest.setAttribute('role','listbox');suggest.setAttribute('aria-label','SQL suggestions');suggest.hidden=true;wrap.append(suggest);
    editor.setAttribute('wrap','soft');
    editor.setAttribute('aria-autocomplete','list');editor.setAttribute('aria-controls',suggest.id);editor.setAttribute('aria-expanded','false');
    const help=document.createElement('div');help.className='editor-help';help.textContent='Ctrl+Space for suggestions | Tab to accept | Ctrl+Enter to run';wrap.after(help);
    let options=[],selected=0,wordStart=0;
    const refresh=()=>{const tokens=editor.value.match(/--[^\n]*|\/\*[\s\S]*?\*\/|'(?:''|[^'])*'|"(?:""|[^"])*"|\b\d+(?:\.\d+)?\b|[A-Za-z_][A-Za-z_0-9]*|[\s\S]/g)||[];pre.innerHTML=tokens.map(t=>{const u=t.toUpperCase();const cl=t.startsWith('--')||t.startsWith('/*')?'comment':t.startsWith("'")?'string':/^\d/.test(t)?'number':keywords.includes(u)?'keyword':functions.includes(u)?'function':relations.some(r=>r.name===t.toLowerCase())?'relation':'';return cl?'<span class="tok-'+cl+'">'+escape(t)+'</span>':escape(t)}).join('')+'\n';pre.scrollTop=editor.scrollTop;pre.scrollLeft=editor.scrollLeft};
    const hide=()=>{suggest.hidden=true;editor.setAttribute('aria-expanded','false');editor.removeAttribute('aria-activedescendant')};
    const draw=()=>{suggest.replaceChildren();options.forEach((x,i)=>{const opt=document.createElement('div');opt.id='sql-option-'+i;opt.setAttribute('role','option');opt.setAttribute('aria-selected',String(i===selected));opt.className='sql-option'+(i===selected?' selected':'');opt.textContent=x;opt.onmousedown=e=>{e.preventDefault();selected=i;accept()};suggest.append(opt)});suggest.hidden=!options.length;editor.setAttribute('aria-expanded',String(!!options.length));if(options.length)editor.setAttribute('aria-activedescendant','sql-option-'+selected)};
    function accept(){if(!options.length)return;editor.setRangeText(options[selected],wordStart,editor.selectionStart,'end');editor.dispatchEvent(new Event('input',{bubbles:true}));hide();editor.focus()}
    function complete(force=false){const before=editor.value.slice(0,editor.selectionStart);const match=before.match(/[A-Za-z_][A-Za-z_0-9]*$/);const prefix=match?match[0]:'';wordStart=editor.selectionStart-prefix.length;
        if(!force&&prefix.length<2){hide();return}
        const dot=before.slice(0,before.length-prefix.length).match(/([A-Za-z_][A-Za-z_0-9]*)\.$/);
        let candidates;
        if(dot){const alias=dot[1].toLowerCase();const aliasMatch=[...editor.value.matchAll(/\b(?:FROM|JOIN)\s+([a-z_][a-z_0-9]*)(?:\s+(?:AS\s+)?([a-z_][a-z_0-9]*))?/gi)].find(m=>m[2]?.toLowerCase()===alias);const rel=relations.find(r=>r.name.toLowerCase()===(aliasMatch?aliasMatch[1].toLowerCase():alias));candidates=rel?rel.columns.map(c=>c.name):[]}
        else candidates=[...keywords,...functions,...relations.map(r=>r.name),...relations.flatMap(r=>r.columns.map(c=>c.name))];
        options=[...new Set(candidates)].filter(x=>x.toLowerCase().startsWith(prefix.toLowerCase())&&x.toLowerCase()!==prefix.toLowerCase()).slice(0,9);selected=0;draw();
    }
    editor.addEventListener('input',()=>{refresh();complete()});editor.addEventListener('sqlrefresh',refresh);editor.addEventListener('scroll',refresh);
    editor.addEventListener('keydown',e=>{if(e.ctrlKey&&e.code==='Space'){e.preventDefault();complete(true);return}if(e.key==='Escape'){hide();return}if(!suggest.hidden){if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();selected=(selected+(e.key==='ArrowDown'?1:-1)+options.length)%options.length;draw();return}if(e.key==='Tab'||(e.key==='Enter'&&!e.ctrlKey&&!e.metaKey)){e.preventDefault();accept()}}});
    editor.addEventListener('blur',hide);refresh();
}
