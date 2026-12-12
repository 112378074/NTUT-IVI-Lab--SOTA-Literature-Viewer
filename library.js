// Journal discoveries stay separate from the workbook-backed benchmark tables.
const library = (() => {
  const topics = {
    AD: ['異常檢測','Anomaly Detection','M3 9V4h5m8 0h5v5M3 15v5h5m8 0h5v-5M7 12h2l2-5 3 10 2-5h2'],
    OD: ['物件偵測','Object Detection','M3 3h12v12H3zM18 9h3v12H9v-3M6 9h6M9 6v6'],
    CLS: ['影像分類','Image Classification','M3 3h7v7H3zM14 4h6v6h-6zM3 14h7v7H3zM17.5 14a3.5 3.5 0 1 0 .01 7 3.5 3.5 0 0 0-.01-7'],
    AS: ['異常合成','Anomaly Synthesis','m10 4 2.3 6.7L19 13l-6.7 2.3L10 22l-2.3-6.7L1 13l6.7-2.3ZM19 1v7m-3.5-3.5h7M19 18v4m-2-2h4']
  };
  const glyphs = {
    arrow:'M4 12h16m-6-6 6 6-6 6', open:'M6 18 18 6M7 6h11v11',
    save:'M5.5 4Q5.5 3 7 3h10q1.5 0 1.5 1v17L12 17l-6.5 4Z',
    copy:'M8 8h12v13H8zM4 16H3V3h12v1',
    search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6',
    chevron:'m9 5 7 7-7 7', calendar:'M3 5h18v16H3ZM7 3v4m10-4v4M3 10h18',
    book:'M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14'
  };
  const icon = (name,n=18) => `<svg width="${n}" height="${n}" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="${glyphs[name] || topics[name][2]}"/></svg>`;
  const storageKey = 'ivi.saved.journals.1';
  const bookmarked = new Set();
  let ready=false, failure=false, data={papers:[],sources:[]}, byId=new Map();
  let filters, records, historyIndex;
  const pageSize = 12;
  const el = id => document.getElementById(id);
  const esc = str => escapeHtml(str);
  const fmt = n => n.toLocaleString('en-US');
  const matches = (p,q) => q.trim().toLocaleLowerCase().split(/\s+/).every(term => p.index.includes(term));
  const search = q => data.papers.filter(p => matches(p,q));
  const safe = s => /^https?:\/\//i.test(s||'') ? esc(s) : '';
  const reset = () => ({topic:'',venue:'',q:'',order:'date',page:1});
  function saveCount() {
    const n = data.papers.filter(p => bookmarked.has(p.doi)).length;
    el('saved-count').textContent = n ? n : '';
  }
  function inform(msg) {
    const tip = el('lab-tip');
    tip.textContent = msg;
    tip.hidden = false;
    clearTimeout(tip.timer);
    tip.timer = setTimeout(()=>tip.hidden=true,2400);
  }
  function init(){
    try {
      const ids = JSON.parse(localStorage.getItem(storageKey) || '[]');
      if (Array.isArray(ids)) ids.forEach(id=>bookmarked.add(id));
    } catch {}
    document.body.insertAdjacentHTML('beforeend','<div id="lab-tip" role="status" hidden></div>');
    document.addEventListener('keydown', e=>{
      if (e.key==='/' && !e.ctrlKey && !e.altKey && !e.metaKey &&
          !e.target.matches('input,select,textarea,[contenteditable]')) {
        e.preventDefault();
        el('global-search').focus();
      }
    });
    el('app').addEventListener('click',handleAction);
    load();
    fetch('archive/index.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(idx=>{
      if(!idx)return;
      historyIndex=idx;
      if(el('lib-summary')&&ready)refreshSummary();
    }).catch(()=>{});
  }
  async function load(){
    try {
      const r = await fetch('journal_data.json', {cache:'no-cache'});
      if (!r.ok) throw new Error(r.status);
      const obj = await r.json();
      const papers = obj.papers.map(p=>({
        ...p, index:[p.title,p.venue,p.doi,...p.authors,...p.domains.flatMap(k=>[k,...topics[k].slice(0,2)])].join(' ').toLowerCase()
      }));
      data={...obj, papers};
      byId=new Map(papers.map(p=>[p.doi,p]));
      failure=false;
    } catch { failure=true; }
    ready=true;
    saveCount();
    if (el('feed-body')) refresh();
    else if (state.view==='search') render();
  }

  // Project a sampled surface, with one highlighted local defect.
  function surface(){
    const lines=[],points=[];
    function project(i,j) {
      const u=i/56, v=j/30;
      const bump = Math.exp(-((u-.60)**2/.008 + (v-.46)**2/.034));
      const wave = Math.sin(u*7+v*3.3)*20 + 11*Math.cos(v*4-u*6);
      return [32+u*405+v*145, 100-u*43+v*98+wave-66*bump, bump];
    }
    const xy = p=>p.slice(0,2).map(Math.round).join(',');
    for (let j=0;j<=30;j++){
      const pts=[];
      for(let i=0;i<=56;i++){
        const p=project(i,j);
        pts.push(xy(p));
        if (p[2]>.17 || (i%3===0 && j%2===0)) points.push(`<circle cx="${Math.round(p[0])}" cy="${Math.round(p[1])}" r="${p[2]>.17?2:1.25}" class="${p[2]>.17?'defect':'vertex'}"/>`);
      }
      lines.push(`<polyline points="${pts.join(' ')}"/>`);
    }
    for(let i=0;i<=56;i++) lines.push(`<polyline points="${Array.from({length:31},(_,j)=>xy(project(i,j))).join(' ')}"/>`);
    const [x,y]=project(34,14);
    return `<svg class="wire" viewBox="0 0 610 240" fill="none" aria-hidden="true">
      <g stroke="currentColor" stroke-width=".85" opacity=".47">${lines.join('')}</g>
      ${points.join('')}
      <g transform="translate(${x-58} ${y-12})" stroke-width="2.5" stroke="var(--hot)">
        <path d="M0 16V0h16m84 0h16v16m0 73v16h-16m-84 0H0V89"/>
      </g></svg>`;
  }
  function archive(){
    if (records) return records;
    records={AD:dedupeByMethodAD(AD_RAW), OD:OD_DATA.all_papers, CLS:CLS_DATA.all_papers, AS:AS_DATA.all_papers};
    return records;
  }
  function refreshSummary(){
    const count=historyIndex?fmt(Object.values(historyIndex.counts).reduce((x,y)=>x+y,0))+' 筆歷年書目':fmt(new Set(data.papers.map(p=>p.venue)).size)+' 本期刊';
    el('lib-summary').innerHTML=!ready?'載入索引中…':failure?'期刊索引暫時無法讀取':
      `<span>${icon('book',17)} ${count}</span><span>${icon('calendar',16)} 更新於 ${esc(historyIndex?.updated||data.updated)}</span>`;
  }
  function cover(){
    const sets=archive();
    return `<section class="lib-cover">
      <div class="intro">
        <p class="kicker">國立臺北科技大學 <span></span> 自動化檢測實驗室</p>
        <h1>電腦視覺文獻庫</h1>
        <p class="lib-desc">追蹤期刊、會議與預印本，依資料集比較模型表現。</p>
        <div id="lib-summary"></div>
        <div class="hero-actions"><a href="#explore">探索 2020–2027 論文 ↗</a><a href="#rank/AD">比較模型 →</a><a href="#events">研討會 →</a></div>
      </div>${surface()}
    </section>
    <section class="domain-links" aria-label="研究領域與資料集排名">
    ${Object.entries(topics).map(([k,[zh,en]]) => `<a class="domain-card topic-${k}" href="#${k.toLowerCase()}">
      <div class="card-top"><span class="area-icon">${icon(k,23)}</span>${icon('arrow',19)}</div>
      <h2>${zh}</h2><span class="english">${en}</span>
      <span class="method-number"><strong>${fmt(new Set(sets[k].map(p=>p.method).filter(Boolean)).size)}</strong> 個方法</span>
    </a>`).join('')}</section>`;
  }
  function show(app,view){
    filters=reset();
    const saved=view==='saved', home=view==='home';
    app.innerHTML=`${home?cover():''}
      <section class="feed">
        <div class="feed-head">
          <div class="feed-name">${home?'<h2>最新文獻</h2>':saved?'<h1>我的收藏</h1>':'<h1>期刊新文</h1>'}
            ${home?'<div class="switch"><button data-mode="journal" aria-pressed="true">期刊論文</button><button data-mode="archive" aria-pressed="false">方法庫動態</button></div>':''}
          </div>
          ${home?`<a href="#journals" id="all-link">查看全部期刊 ${icon('arrow',17)}</a>`:''}
        </div>
        ${saved?'<p class="lib-note">收藏儲存在此瀏覽器，可複製單篇引用或匯出篩選後的 BibTeX。</p>':''}
        <div id="feed-body"></div>
      </section>`;
    refresh();
  }
  function refresh(){
    const home=state.view==='home', saved=state.view==='saved';
    const venues=[...new Set(data.papers.map(p=>p.venue))].sort((a,b)=>a.localeCompare(b,'en'));
    if(home)refreshSummary();
    if (el('all-link')) el('all-link').hidden = !!filters.archive;
    const box=el('feed-body');
    if (filters.archive) { box.innerHTML=archiveList(); return; }
    if(!ready) { box.innerHTML='<p role="status">載入期刊索引中…</p>'; return; }
    if(failure){
      box.innerHTML=`<div class="no-papers">無法載入期刊資料。${location.protocol==='file:'?'請開啟<a href="https://112378074.github.io/NTUT-IVI-Lab--SOTA-Literature-Viewer/">線上版</a>。':'<button data-retry>重新載入</button>'}</div>`;
      return;
    }
    const pool=scope();
    const choices = saved ? venues.filter(v=>pool.some(p=>p.venue===v)) : venues;
    box.innerHTML=`<div class="paper-tools">
      <div class="subjects" aria-label="依研究領域篩選">
        ${['',...Object.keys(topics)].map(k=>`<button data-subject="${k}" aria-pressed="${filters.topic===k}">${k?topics[k][0]:'全部'} <span>${fmt(k?pool.filter(p=>p.domains.includes(k)).length:pool.length)}</span></button>`).join('')}
      </div>
      <div class="refine">
        <label class="field-search">${icon('search',16)}<input id="paper-key" type="search" placeholder="標題、作者、DOI" aria-label="篩選期刊論文" value="${esc(filters.q)}"></label>
        <select aria-label="期刊名稱" id="paper-venue"><option value="">全部期刊</option>
          ${choices.map(v=>`<option ${filters.venue===v?'selected':''} value="${esc(v)}">${esc(v)}</option>`).join('')}</select>
        ${!home?`<select aria-label="排序" id="paper-order"><option value="date">最新發表</option><option value="added">最新收錄</option><option value="old">最早發表</option></select>`:''}
      </div>
    </div>
    <div id="journal-results"></div>
    <div class="source-info">
      <span>${data.sources.map(s=>`${esc(s.name)}${s.status==='ok'?'':s.status==='partial'?'（部分查詢失敗）':'（查詢失敗）'}`).join(' · ')}　${esc(data.updated)}</span>
      <span>依書目與摘要自動分類，可跨領域。評測數據另行查證。 </span>
    </div>`;
    if(el('paper-order')) el('paper-order').value=filters.order;
    for (const [id,key] of [['paper-key','q'],['paper-venue','venue'],['paper-order','order']]){
      const input=el(id);
      if (input) input.addEventListener(key==='q'?'input':'change',()=>{
        filters[key]=input.value; filters.page=1; results();
      });
    }
    results();
  }
  function scope(){
    return state.view==='saved'?data.papers.filter(p=>bookmarked.has(p.doi)):data.papers;
  }
  function filtered(){
    const {q,topic,venue,order}=filters;
    const list=scope().filter(p=>(!topic||p.domains.includes(topic))&&(!venue||p.venue===venue)&&matches(p,q));
    if (order==='added') list.sort((a,b)=>b.added.localeCompare(a.added));
    if (order==='old') list.reverse();
    return list;
  }
  function results(){
    const list=filtered();
    const n=list.length, pages=Math.ceil(n/pageSize);
    const page=filters.page=Math.max(1,Math.min(filters.page,pages));
    const display=list.slice((page-1)*pageSize,page*pageSize);
    const empty=state.view==='saved' && !scope().length;
    el('journal-results').innerHTML=`
      ${state.view!=='home'||filters.q||filters.venue?`<div class="result-meta"><span aria-live="polite">共 ${fmt(n)} 篇</span><button data-export ${n?'':'disabled'}>匯出 BibTeX</button></div>`:''}
      ${n?`<div class="paper-list">${display.map(row).join('')}</div>`:
        `<div class="no-papers">${empty?'尚未收藏論文。<a href="#journals">前往期刊新文</a>，點選書籤即可收藏。':'找不到符合條件的論文。<button data-reset>清除篩選</button>'}</div>`}
      ${pages>1?`<div class="pager"><button data-step="-1" ${page===1?'disabled':''}>上一頁</button><span>${page} / ${pages}</span><button data-step="1" ${page===pages?'disabled':''}>下一頁</button></div>`:''}`;
  }
  function row(p){
    const saved=bookmarked.has(p.doi);
    const authors = p.authors.slice(0,3).join(', ') + (p.authors.length>3?' et al.':'');
    return `<article class="paper" data-doi="${esc(p.doi)}">
      <div class="paper-core">
        <div class="publine">${p.domains.map(k=>`<span class="topic-tag topic-${k}">${topics[k][0]}</span>`).join('')}
        <span class="venue">${esc(p.venue)}</span><time>${esc(p.date)}</time>
        ${p.verified_by&&p.checked_title===p.title&&safe(p.record_url)?`<a class="audit-link" href="${safe(p.record_url)}" target="_blank" rel="noopener" title="2026-12-13 · 已比對 DOI 與題名，不代表已核實同行審查或實驗結果">${esc(p.verified_by)} 書目核對 ↗</a>`:''}</div>
        <a class="paper-title" href="${safe(p.url)}" target="_blank" rel="noopener noreferrer">${esc(p.title)} ${icon('open',16)}</a>
        <div class="byline" title="${esc(p.authors.join(', '))}">${esc(authors)}</div>
      </div>
      <div class="paper-actions">
        <button data-copy aria-label="複製 BibTeX" title="複製 BibTeX">${icon('copy')}</button>
        <button data-save aria-pressed="${saved}" aria-label="${saved?'移除收藏':'收藏論文'}" title="${saved?'移除收藏':'收藏論文'}">${icon('save',20)}</button>
      </div></article>`;
  }
  function archiveList(){
    const seen=new Set();
    const recent=Object.entries(archive()).flatMap(([k,rows])=>rows.map(p=>({...p,k})))
      .filter(p=>p.method&&/^\d{4}/.test(p.date))
      .sort((a,b)=>String(b.date).localeCompare(String(a.date)))
      .filter(p=>{
        const key=p.k+'|'+shortMethod(p.method).toLowerCase();
        if (seen.has(key)) return false;
        seen.add(key); return true;
      }).slice(0,15);
    return `<div class="paper-list">${recent.map(p=>`<article class="paper"><div class="paper-core">
      <div class="publine"><span class="topic-tag topic-${p.k}">${topics[p.k][0]}</span> ${esc(p.venue)} <time>${esc(p.date)}</time> ${/⏳|pending|to verify/i.test([p.status,p.notes].join(' '))?'待驗證':''}</div>
      <a class="paper-title" href="#search/${encodeURIComponent(p.method)}">${esc(p.method)}</a>
      <div class="byline">${esc(p.authors)}</div></div><div class="paper-actions">
      ${safe(p.link)?`<a href="${safe(p.link)}" target="_blank" rel="noopener">論文 ↗</a>`:''}
      ${safe(p.github)?`<a href="${safe(p.github)}" target="_blank" rel="noopener">程式 ↗</a>`:''}
      </div></article>`).join('')}</div>`;
  }
  function bib(p) {
    const clean=s=>s.replace(/[\\{}]/g,'').replace(/([&%_#$])/g,'\\$1');
    const fields={title:'{'+clean(p.title)+'}', author:p.authors.map(clean).join(' and '),journal:clean(p.venue),year:p.date.slice(0,4),doi:clean(p.doi)};
    const key='doi'+p.doi.replace(/\W/g,'');
    return `@article{${key},\n${Object.entries(fields).filter(([,v])=>v).map(([k,v])=>`  ${k} = {${v}}`).join(',\n')}\n}`;
  }
  function download(papers) {
    const file=new Blob([papers.map(bib).join('\n\n')+'\n'],{type:'text/plain;charset=utf-8'});
    const a=document.createElement('a');
    a.href=URL.createObjectURL(file); a.download='NTUT-IVI.bib'; a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),10000);
  }
  async function handleAction(e){
    const btn=e.target.closest('button');
    if(!btn) return;
    const d=btn.dataset;
    if(d.mode) {
      filters.archive=d.mode==='archive';
      document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b===btn));
      refresh();
    } else if ('retry' in d) {
      ready=false; refresh(); load();
    } else if ('subject' in d){
      filters.topic=d.subject; filters.page=1;
      document.querySelectorAll('[data-subject]').forEach(b=>b.setAttribute('aria-pressed',b===btn));
      results();
    } else if ('reset' in d) { filters=reset(); refresh(); }
    else if (d.step){
      filters.page+=Number(d.step); results();
      el('feed-body').scrollIntoView({block:'start'});
    } else if ('export' in d) download(filtered());
    else if ('save' in d || 'copy' in d){
      const article=btn.closest('[data-doi]');
      const p=byId.get(article.dataset.doi);
      if ('copy' in d){
        try {await navigator.clipboard.writeText(bib(p));inform('已複製 BibTeX');}
        catch {download([p]);inform('無法使用剪貼簿，已改為下載引用檔');}
        return;
      }
      const add=!bookmarked.has(p.doi);
      if(add) bookmarked.add(p.doi); else bookmarked.delete(p.doi);
      try {
        localStorage.setItem(storageKey,JSON.stringify([...bookmarked]));
        inform(add?'已加入我的收藏':'已移除收藏');
      } catch { inform('瀏覽器限制儲存，僅在此頁面保留'); }
      saveCount();
      if(state.view==='saved') {
        if (!scope().some(entry=>entry.venue===filters.venue)) filters.venue='';
        refresh();
      } else {
        btn.setAttribute('aria-pressed',add);
        btn.title=add?'移除收藏':'收藏論文';
        btn.setAttribute('aria-label',btn.title);
      }
    }
  }
  return {init,show,search,row};
})();
