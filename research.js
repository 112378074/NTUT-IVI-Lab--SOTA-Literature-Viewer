// Evidence stays separate from the workbook imports. Unknown or changed records
// start without scores, even when an upstream cell still contains a check mark.
const research = (() => {
  const names={AD:'異常檢測',OD:'物件偵測',CLS:'影像分類',AS:'異常合成'};
  const tech={paste:'手工規則與剪貼',feature:'特徵空間擾動',gan:'生成對抗網路',diffusion:'擴散模型',other:'其他與待細分'};
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const url=x=>/^https?:\/\//.test(x||'')?esc(x):'';
  const fmt=n=>n.toLocaleString('en-US');
  const $=id=>document.getElementById(id);
  const opt=(v,t)=>`<option value="${esc(v)}">${esc(t)}</option>`;
  const link=(u,t)=>url(u)?`<a target="_blank" rel="noopener noreferrer" href="${url(u)}">${esc(t)} ↗</a>`:esc(t);
  const tab=(k,t)=>`<a class="topic-tag topic-${k}" href="#rank/${k}">${t||names[k]}</a>`;
  const asIntro=`<section class="as-guide"><h2>異常合成</h2>
   <p>在良品影像或正常特徵中製造刮痕、凹陷、髒污、缺件或模擬病灶，為工業品檢與醫療影像補充稀少的異常樣本。單純偵測、重建正常影像或產生熱圖不列為合成方法。</p>
   <div class="route-grid">${[
     ['paste','裁切貼回或用 Perlin 遮罩融合紋理。速度快，邊緣與光影可能不自然。','CutPaste · DRAEM · NSA · PRN'],
     ['feature','對特徵加噪聲或用梯度推離正常分布。可控制擾動強度，未必能直接看見瑕疵。','SimpleNet · GLASS'],
     ['gan','透過對抗訓練學習缺陷紋理。可合成影像與遮罩，需留意模式崩潰。','SDGAN · DefectGAN · DFMGAN'],
     ['diffusion','以文字、參考影像或遮罩引導重繪。可控制局部外觀，需檢查缺陷與遮罩是否對齊。','AnomalyDiffusion · FAST · Anomaly Anything']
   ].map(([k,desc,eg])=>`<a href="#explore/AS/${k}"><strong>${tech[k]} ↗</strong><span>${desc}</span><small>${eg}</small></a>`).join('')}</div>
   <p>部分方法跨路線，例如 GLASS 同時使用特徵擾動和影像合成。另見 ${link('https://arxiv.org/abs/2511.06687','AnoStyler 的文字引導風格轉換')}。</p></section>`;
  function apply(groups){
    const signature=(area,kind,method,ds,orig)=>JSON.stringify([area,kind,method||'',ds||'',orig||'']);
    const index=new Map();
    for(const e of EVIDENCE.records){
      const k=signature(e.domain,e.kind,e.method,e.ds,e.orig);
      if(!index.has(k))index.set(k,[]);
      index.get(k).push(e);
    }
    for(const [area,group] of Object.entries(groups)) for(const [kind,list] of Object.entries(group)){
      for(const r of list){
        const k=signature(area,kind,r.method,r.dataset,r.link);
        const candidates=index.get(k)||[];
        const e=candidates.shift();
        r.github=null; // Several imported links point to a different method.
        if(!e||e.repair||!['matched','reference'].includes(e.status)){
          r.venue=e?.status==='matched'?'詳見原始來源':'來源待查';
          r.date='';r.authors='';
        }
        if(area==='AD')r._origProtocol=adProtocolOf(r);
        if(area==='OD'){
          r.metrics={};r.AP=null;r.status_label='';
        }
        for(const field of ['i_auroc','p_auroc','p_ap','p_pro','fps','primary_value','mAP','FPS','params','top1','top5','acc','f1','flops']){
          if(field in r)r[field]=null;
        }
        r.status='待核對';r.notes='尚無本次核對紀錄。';
        if(!e){r.link=null;continue;}
        r._audit=e.id;
        if(['matched','reference','software','manuscript'].includes(e.status)){
          if(e.authors)r.authors=e.authors;
          r.link=e.url;
          r.status=label[e.status];if(e.status==='software'||e.status==='manuscript')r.venue=r.status;
        }else{r.link=null;r.status='來源待查';}
        if(e.scope==='no')r._excluded=true;
        if(e.routes?.length)r.synth_type=e.routes.map(k=>tech[k]).join('、');
        if(e.verified){
          Object.assign(r,e.fields);
          r.status='原表已核對';
          if(area==='OD'&&r.primary_value!=null&&!Object.keys(r.metrics||{}).length){
            let field=r.primary_label||'AP';
            if(/^COCO AP$|^box AP$/.test(field))field='AP';
            r.metrics={[field]:r.primary_value};
          }
        }
        if(area==='OD')r.status_label=r.status;
        if(e.id==='AD.rows.265'||e.id==='AD.rows.272')r._origProtocol={key:'few-shot',shot:4};
        if(e.method==='WinCLIP')r._origProtocol={key:'zero-shot'};
        r.notes=[e.verified?'✅':e.scored?'⚠️':'',e.title,e.note,e.why,e.change].filter(Boolean).join(' · ');
      }
      for (let i=list.length-1;i>=0;i--)if(list[i]._excluded)list.splice(i,1);
    }
  }
  function toolbar(area,dataset=''){
    const suffix=BOARDS.some(b=>b.area===area&&b.dataset===dataset)?'/'+encodeURIComponent(dataset):'';
    return `<div class="research-bar">${tab(area)}<a href="#rank/${area}${suffix}">資料集排名 →</a><a href="#explore/${area}">歷年論文 →</a><a href="#audit/${area}">核對紀錄 →</a></div>`;
  }
  function ranking(area,ds='',choice=0){
    const data=BOARDS.filter(x=>x.area===area);
    const existing={AD:AD_DATASETS.map(x=>x.key),OD:OD_DATA.datasets,CLS:CLS_DATA.datasets,AS:AS_DATA.datasets}[area];
    const available=[...new Set(data.map(x=>x.dataset))];
    const all=[...new Set([...available,...existing])];
    if(!all.includes(ds))ds=available[0]||all[0];
    const set=data.filter(b=>b.dataset===ds);
    const b=(Number.isInteger(choice)&&set[choice])||set[0];
    const missing=all.filter(x=>!available.includes(x));
    const controls=`<div class="rank-options">
      <label>資料集<select id="rank-ds">${all.map(x=>opt(x,x+(available.includes(x)?'':' · 待核對'))).join('')}</select></label>
      ${b?`<label>實驗設定與評測指標<select id="rank-proto">${set.map((q,i)=>opt(i,q.metric+' · '+q.protocol)).join('')}</select></label>`:''}
    </div>`;
    const notice=`<p class="vnote">${available.length} 個資料集或任務有可比較分數，共 ${data.length} 組評測。每組只依所列來源、切分與指標排名。點選資料集切換。${area==='AS'?'「Synthesis Quality」比較生成品質，其他分組比較下游效果。':''}</p>`;
    const heading=`<div class="v-head"><h2>${names[area]} · 資料集排名</h2><a href="#explore/${area}">搜尋歷年論文 ↗</a></div>`;
    const list=`<details class="v-switch"><summary>全部資料集與核對進度（${all.length}）</summary><div>${all.map(x=>`<a href="#rank/${area}/${encodeURIComponent(x)}">${esc(x)} <small>${data.filter(c=>c.dataset===x).length||'待查'}</small></a>`).join('')}</div></details>`;
    let table=`<p class="no-papers">這個資料集還沒有經原表核實且設定一致的比較組。${ds==='MVTec AD 2 TESTpub'?'公開測試集和私有測試集分開比較。<a href="#rank/AS/MVTec%20AD%202">另見未註明切分的 FLASH 實驗 →</a> ':''}<a href="#audit/${area}/${encodeURIComponent(ds)}">查看原始記錄</a></p>`;
    if (b){
      const entries=b.entries.slice().sort((a,c)=>(a.value-c.value)*(b.direction==='lower'?1:-1));
      let last=null,rank=0;
      table=`<div class="rank-body"><div class="rank-source">
        <div><h3>${esc(ds)} · ${esc(b.metric)} ${b.direction==='lower'?'↓':'↑'}</h3>
          <p>${esc(b.protocol)} · ${b.direction==='lower'?'越低越好':'越高越好'} · ${entries.length} 個結果</p></div>
        ${link(b.url,'開啟原表')}</div>
        <div class="rank-lines">${entries.map((x,i)=>{
          if(last!==x.value)rank=i+1;
          last=x.value;
          return `<div class="place ${rank===1?'leading':''}"><b>${rank}</b><span>${esc(x.method)}<small class="checked-label">${({row:'原表列比對',col:'原表欄比對',visual:'原表圖像核對'})[x.check]||'核對中'}${x.change?' · '+esc(x.change):''}</small></span><strong>${x.value}</strong></div>`;
        }).join('')}</div>
        <div class="rank-note">${esc(b.evidence)}
         <details class="proof"><summary>核對來源與版本 · ${esc(b.checked)}</summary>
         ${link(b.url,b.paper)}<br>本表依列出的模型與設定排序，並列分數採相同名次。數值與來源比對，未重新訓練模型。<br>
         <code>${esc(b.id)} · SHA-256 ${esc(b.sha256)}</code></details></div></div>`;
    }
    return `<section class="rank-view">${heading}${notice}${controls}${table}${list}${missing.length?`<p class="vnote">另有 ${missing.length} 個舊資料集或任務待補齊可比證據，暫不排序。</p>`:''}</section>`;
  }
  function rankInit(area,ds,n=0){
    const selector=$('rank-ds'),proto=$('rank-proto');
    if(!selector)return;
    if([...selector.options].some(x=>x.value===ds))selector.value=ds;
    if(proto)proto.selectedIndex=Number.isInteger(n)&&n>=0&&n<proto.options.length?n:0;
    const route=i=>'#rank/'+area+'/'+encodeURIComponent(selector.value)+'/'+i;
    selector.onchange=()=>{location.hash=route(0)};
    if(proto)proto.onchange=()=>{location.hash=route(proto.selectedIndex)};
  }
  const nav=area=>`<div class="research-bar">${Object.keys(names).map(k=>tab(k)).join('')} <a href="#audit/${area}">舊站核對紀錄</a></div>`;
  const label={software:'官方軟體',manuscript:'審查中手稿',matched:'書目已核對',reference:'比較文獻',pending:'來源待查',conflict:'資料衝突'};
  function audit(app,area,q){
    const all=EVIDENCE.records;
    app.innerHTML=`<div class="v-head"><h1>原站核對紀錄</h1><a href="#rank/${area||'AD'}">看模型排名 ↗</a></div>
     <p class="vnote">${EVIDENCE.date}　共 ${fmt(all.length)} 筆目錄與評測紀錄。同篇論文可能有多個資料集。書目核對確認文獻身分，評測核對另列通過的欄位。比較文獻可以是引用模型的評測報告。</p>
     <div class="audit-summary">${[['matched','已核對書目'],['reference','比較文獻'],['other','軟體與手稿'],['check','待查'],['verified','有原表分數']].map(([key,title])=>`<span><b>${fmt(all.filter(e=>key==='other'?['software','manuscript'].includes(e.status):key==='check'?['pending','conflict'].includes(e.status):key==='verified'?e.verified:e.status===key).length)}</b>${title}</span>`).join('')}</div>
     <div class="research-filters"><select id="audit-dom"  aria-label="研究領域">${opt('','全部領域')+Object.entries(names).map(([v,t])=>opt(v,t)).join('')}</select>
      <select id="audit-status" aria-label="狀態">${[['','全部狀態'],['verified','有核實分數'],['old','原有數值待核'],['revised','數值或設定已更正'],['relinked','已修正連結'],['pending','來源待查或衝突'],['reference','比較文獻'],['matched','書目已核對'],['software','官方軟體'],['manuscript','審查中手稿']].map(([v,t])=>opt(v,t)).join('')}</select>
      <input id="audit-q" type="search" value="${esc(q)}" placeholder="方法、題名、資料集、編號" aria-label="搜尋舊站資料"></div>
      <div id="find-output"></div>`;
    $('audit-dom').value=area;
    function redraw(){
      const a=$('audit-dom').value,s=$('audit-status').value,keys=$('audit-q').value.toLowerCase().trim().split(/\s+/);
      const exact=/^(?:AD|OD|CLS|AS)\.(?:all_papers|rows)\.\d+$/i.test(keys.join(' '));
      const list=all.filter(e=>(!exact||e.id.toLowerCase()===keys[0])&&(!a||a===e.domain)&&(!s||({
        verified:e.verified,old:e.scored&&!e.verified,revised:!!e.change,relinked:e.repair,pending:['conflict','pending'].includes(e.status)
      }[s]??s===e.status))&&keys.every(k=>[e.id,e.title,e.authors,e.method,e.ds,e.url].join(' ').toLowerCase().includes(k)));
      paged(list,e=>{
        const fields=Object.entries(e.fields||{}).filter(([k,v])=>typeof v==='number'&&k!=='mAP').map(([k,v])=>`${esc(e.ds==='MVTec AD 2'?({p_ap:'SegF1',i_auroc:'ClassF1',p_pro:'AU-PRO@0.05'}[k]||k):k)} ${v}`);
        return `<article class="paper"><div class="paper-core">
         <div class="publine">${tab(e.domain)} ${esc(e.ds||'方法目錄')} · ${esc(label[e.status])} · ${esc(e.id)}</div>
         <h3>${esc(e.method)}</h3>${link(e.url,e.title)}
         <div class="vnote">${esc(e.note)} ${esc(e.why)}</div>
         ${e.verified?`<div class="score-line">${fields.join(' · ')}　${link(e.ref,'原表')}</div>`:e.scored?'<strong class="pending-note">舊分數未通過本輪核對，暫不排名。</strong>':''}
         ${e.change?`<p class="pending-note">${esc(e.change)}</p>`:''}
        </div></article>`;
      });
    }
    bind(redraw);redraw();
  }
  function bind(redraw){
    document.querySelectorAll('.research-filters select,.research-filters input').forEach(c=>c.addEventListener(c.tagName==='INPUT'?'input':'change',redraw));
  }
  function paged(list,renderer){
    const box=$('find-output'),size=20,n=list.length,pages=Math.ceil(n/size);
    function draw(i){
      box.innerHTML=`<div class="result-meta" role="status">共 ${fmt(n)} 筆${n?' · 第 '+(i+1)+' / '+pages+' 頁':''}</div>
       <div class="paper-list">${n?list.slice(i*size,i*size+size).map(renderer).join(''):'<p class="no-papers">沒有符合條件的紀錄，請放寬篩選。</p>'}</div>
       ${pages>1?`<div class="pager"><button id="go-prev" ${i?'':'disabled'}>上一頁</button> ${i+1} / ${pages} <button id="go-next" ${i+1===pages?'disabled':''}>下一頁</button></div>`:''}`;
      for(const [id,step] of [['go-prev',-1],['go-next',1]])if($(id))$(id).onclick=()=>{draw(i+step);box.scrollIntoView()};
    }
    draw(0);
  }
const cached={};
  async function book(year){
    if(!cached[year]){
      const r=await fetch('archive/'+year+'.json',{cache:'no-cache'});
      if(!r.ok)throw Error(year);
      cached[year]=await r.json();
    }
    return cached[year];
  }
  function explore(app,area,route='',query=''){
    app.innerHTML=`<div class="v-head"><h1>歷年論文</h1><a href="#events">按研討會瀏覽 ↗</a></div>
      <p class="vnote">2020–2027 · 跨期刊、會議與預印本。資料由 Crossref、OpenAlex、arXiv、大會目錄及原始文獻彙整，按 DOI、網址或長標題合併。跨領域可重複標記。自動分類有誤收、漏收的可能，未直接查詢 Scopus。</p>
      <div class="research-filters">
       <select id="exp-dom" aria-label="研究領域">${opt('','全部領域')+Object.entries(names).map(([k,t])=>opt(k,t)).join('')}</select>
       <select id="exp-rt" aria-label="合成技術">${opt('','全部合成技術')+Object.entries(tech).map(([k,t])=>opt(k,t)).join('')}</select>
       <select id="exp-year" aria-label="年份">${opt('','全部年份')+[2027,2026,2025,2024,2023,2022,2021,2020].map(y=>opt(y,y)).join('')}</select>
       <select id="exp-pub" aria-label="出版社或平台">${opt('','全部出版社或平台')+['IEEE','Elsevier','Springer','Nature Portfolio','arXiv','ACM','MDPI','Wiley','Frontiers','Taylor & Francis','其他'].map(t=>opt(t,t==='Elsevier'?'Elsevier / ScienceDirect':t)).join('')}</select>
       <select id="exp-type" aria-label="出版類型">${opt('','所有類型')+['期刊','會議與專書','預印本','其他'].map(t=>opt(t,t)).join('')}</select>
       <input type="search" aria-label="搜尋論文" placeholder="標題、方法、刊名、DOI" id="exp-q" value="${esc(query)}">
      </div>
      <div class="vnote" id="exp-note"></div>
      <div id="find-output"></div><div id="as-explain"></div>`;
    $('exp-dom').value=area||'';
    $('exp-rt').value=route in tech?route:'';
    let ticket=0;
    async function redraw(){
      const id=++ticket;
      const box=$('find-output');
      const a=$('exp-dom').value,yr=$('exp-year').value,kind=$('exp-type').value,pub=$('exp-pub').value;
      $('exp-rt').hidden=a!=='AS';
      const rt=a==='AS'?$('exp-rt').value:'';
      $('as-explain').innerHTML=a==='AS'?asIntro:'';
      const q=$('exp-q').value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      const years=yr?[yr]:['2027','2026','2025','2024','2023','2022','2021','2020'];
      box.innerHTML='<p role="status">讀取歷年書目…</p>';
      const sources=await Promise.allSettled(years.map(book));
      if(id!==ticket||box!==$('find-output'))return;
      const failed=years.filter((y,i)=>sources[i].status!=='fulfilled');
      const list=sources.flatMap(x=>x.value||[]);
      const today=new Date(Date.now()+8*36e5).toISOString().slice(0,10);
      const matches=list.filter(p=>(!a||p.g.includes(a))&&(!rt||p.r?.includes(rt))&&(!kind||p.k===kind||kind==='預印本'&&p.alt)&&(!pub||p.p===pub||pub==='arXiv'&&p.alt)&&
        (!q.length||q.every(t=>[p.t,p.v,p.a,p.m,p.u,p.alt].join(' ').toLowerCase().includes(t))));
      const future=p=>p.d>today;
      matches.sort((p,b)=>future(p)-future(b)||(future(p)?p.d.localeCompare(b.d):b.d.localeCompare(p.d)));
      const planned=matches.filter(future).length;
      $('exp-note').textContent=(failed.length?'部分年度載入失敗，請重試 '+failed.join('、')+'。':'')+
        (planned?`含 ${fmt(planned)} 筆未來卷期的登錄資料，排在已到期書目之後。卷期日不代表已可取得原文。`:'')+
        (a==='AS'?' 可跨技術路線。原文確認的代表方法另列方法名稱，其他為自動分類候選。':'');
      paged(matches,p=>`<article class="paper"><div class="paper-core">
        <div class="publine">${p.g.map(k=>tab(k)).join('')}<span>${esc(p.v)}</span><time>${esc(p.d)}</time>
         ${future(p)?'<b class="pending-note">未來卷期</b>':''}${p.m?`<b>${esc(p.m)}</b>`:''}</div>
        <h3>${link(p.u,p.t)}</h3>
        <div class="vnote">${p.p==='其他'?'':esc(p.p)+' · '}${esc(p.k)} · ${p.b?'題名與識別碼比對 · '+esc(p.b):'來源匯入 · '+esc(p.s)} ${(p.c||[]).map(k=>`<a href="#events/${esc(k)}/all/${encodeURIComponent(p.ct?.[k]||p.t)}">${esc(k)} ↗</a>`).join(' ')} ${(p.r||[]).map(t=>esc(tech[t])).join(' / ')} ${p.alt?link(p.alt,'arXiv'):''}</div>
        ${p.a?`<small>${esc(p.a)}</small>`:''}</div></article>`);
    }
    bind(redraw);redraw();
  }
async function events(app,key,domain,query){
    const labels={paper:'論文集',accepted:'錄取名單',poster:'大會海報',program:'大會議程',award:'獲獎名單',author:'研究團隊書目'};
    const status={ok:'已收錄',partial:'部分收錄','not-held':'非舉辦年',future:'尚未公布',unavailable:'尚未取得'};
    const loadJSON=async path=>{
      const response=await fetch('events/'+path+'.json',{cache:'no-cache'});
      if(!response.ok)throw Error(path);
      return response.json();
    };
    app.innerHTML='<div id="event-catalog"><p class="vnote" role="status">讀取會議目錄…</p></div>';
    const container=$('event-catalog');
    try{
      const data=await loadJSON('index');
      if(container!==$('event-catalog'))return;
      const venues=Object.keys(data.counts);
      const c=venues.includes(key)?key:'CVPR';
      const years=data.coverage.filter(m=>m.c===c).reverse();
      const row=m=>`<div class="source-year"><strong>${m.y}</strong><span>${link(m.url,status[m.status])} · ${fmt(m.n)} 筆</span><span>${esc(m.note)}</span></div>`;
      const filter=Object.hasOwn(names,domain)||domain==='all'?domain:'topics';
      container.innerHTML=`<div class="v-head"><h1>研討會論文</h1><a href="#explore">跨來源搜尋 ↗</a></div>
        <p class="vnote">2020–2027　收錄 ${fmt(data.total)} 筆，四領域候選 ${fmt(data.topics)} 筆。下方數字為各會議收錄總數。更新於 ${esc(data.updated)}。</p>
        <nav class="venue-list" aria-label="選擇研討會">${venues.map(k=>`<a data-venue="${k}" href="#events/${k}/${filter}" ${k===c?'aria-current="page"':''}>${esc(k)}<small>${fmt(data.counts[k])}</small></a>`).join('')}</nav>
        <div class="event-top"><h2>${esc(c)}</h2><span>四領域 ${fmt(data.tagged[c]||0)} 筆</span></div>
        <details class="event-log"><summary>逐年收錄範圍與來源</summary>${years.map(row).join('')}</details>
        <div class="research-filters">
         <select id="ev-topic" aria-label="研究領域">${opt('topics','四領域候選')+opt('all','全會議')+Object.entries(names).map(([k,t])=>opt(k,t)).join('')}</select>
         <select id="ev-year" aria-label="會議年份">${opt('','全部年份')+years.map(m=>opt(m.y,m.y+' · '+fmt(m.n))).join('')}</select>
         <select id="ev-type" aria-label="分軌或來源">${opt('','全部分軌與來源')+opt('main','主會')+opt('workshop','工作坊')+opt('track','其他分軌')+Object.entries(labels).map(([k,t])=>opt(k,t)).join('')}</select>
         <input id="ev-q" value="${esc(query)}" type="search" placeholder="搜尋本會題名、作者、DOI" aria-label="會議論文搜尋">
        </div>
        <div class="vnote" id="ev-note"></div>
        <div id="find-output"><p role="status">載入 ${esc(c)} 篇目…</p></div>`;
      $('ev-topic').value=filter;
      const papers=await loadJSON(c);
      if(container!==$('event-catalog'))return;
      function redraw(){
        const topic=$('ev-topic').value,year=$('ev-year').value,kind=$('ev-type').value;
        const q=$('ev-q').value.trim().toLowerCase().split(/\s+/).filter(Boolean);
        const current=years.find(m=>String(m.y)===year);
        const track=p=>p.w?'workshop':['program','author','award'].includes(p.kind)?'':p.track&&p.track!=='Main'?'track':'main';
        $('ev-note').innerHTML=(current?row(current):'')+(c==='CGW'||c==='CVGIP'?'目前僅收錄部分年份的議程、得獎紀錄或研究團隊書目。這些資料不能單獨證明正式發表或模型成績。':'領域標籤依題名與歷年書目比對，可能有遺漏。切換「全會議」可查其他篇目。');
        for(const a of container.querySelectorAll('.venue-list a'))a.hash='events/'+a.dataset.venue+'/'+topic;
        const results=papers.filter(p=>(!year||String(p.y)===year)&&(!kind||kind===p.kind||kind===track(p))&&
          (topic==='all'||(topic==='topics'?p.g.length:p.g.includes(topic)))&&
          (!q.length||q.every(k=>[p.t,p.a,p.u,p.doi,p.track].join(' ').toLowerCase().includes(k))));
        paged(results,p=>`<article class="paper"><div class="paper-core">
          <div class="publine">${p.g.map(k=>tab(k)).join('')}<span>${esc(c)} ${p.y}${track(p)?' · '+esc(p.w?'工作坊':track(p)==='main'?'主會':p.track):''}</span><span class="${p.kind==='author'?'pending-note':''}">${labels[p.kind]}${p.kind==='author'?' · 待大會確認':''}</span></div>
          <h3>${link(p.u,p.t)}</h3><small>${esc(p.a)}</small>
          <div class="source-trace">${link(p.i,p.kind==='author'?'團隊出處':'核對目錄')} ${p.doi?link('https://doi.org/'+p.doi,p.doi):''} ${(p.r||[]).map(k=>tech[k]).join(' / ')} ${esc(p.note)}</div>
        </div></article>`);
      }
      bind(redraw);redraw();
    }catch{
      if(container===$('event-catalog'))container.innerHTML='<p role="alert">目錄暫時無法讀取，請重新整理頁面。</p>';
    }
  }

  function show(app,parts){
    const [view,key='',ds='',idx='']=parts.map(p=>{try{return decodeURIComponent(p)}catch{return ''}});
    const area=Object.hasOwn(names,key)?key:'';
    if(view==='events')events(app,key,ds,idx);
    else if(view==='audit')audit(app,area,ds);
    else if(view==='explore')explore(app,area,ds,idx);
    else {
      const k=area||'AD';
      app.innerHTML=nav(k)+ranking(k,ds,Number(idx)||0)+(k==='AS'?asIntro:'')+`<a href="#${k.toLowerCase()}">瀏覽${names[k]}方法庫 →</a>`;
      app.querySelector(`.research-bar .topic-${k}`)?.setAttribute('aria-current','page');
      rankInit(k,ds,Number(idx)||0);
    }
  }
  function attach(app,area){
    const previous=app.innerHTML;
    app.innerHTML=toolbar(area)+ranking(area)+(area==='AS'?asIntro:'')+
       `<details class="v-switch old-catalog"><summary>查看原有方法、資料集與逐筆核對結果</summary><p class="vnote">本區保留原有資料表供查閱，只顯示已核對的分數。比較與名次請以上方同一實驗設定的原表為準。</p>${previous}</details>`;
    rankInit(area);
  }
  return {apply,show,attach,toolbar};
})();
