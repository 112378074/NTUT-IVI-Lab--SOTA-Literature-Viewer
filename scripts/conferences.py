"""Build searchable meeting catalogs and reconcile topic hits with the DOI archive."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import re
from pathlib import Path
import sys
from urllib.parse import unquote

from merge_recent import YEARS, load, write, signature, provider
from journal_scan import classify
from synthesis import flat, routes, OUT, SYN

ROOT = Path(__file__).resolve().parents[1]
VENUES = 'CVPR ICCV ECCV CVGIP CGW ACCV BMVC NeurIPS ICLR'.split()
SOURCES = dict(paper='論文集', accepted='錄取名單', poster='大會海報', award='獲獎名單', program='大會議程', author='研究團隊書目')
TODAY = datetime.now(timezone(timedelta(hours=8))).date()


def normalize(p):
    c,y = p["c"], p["y"]
    if c not in VENUES or str(y) not in YEARS or any(not p[k].startswith("https://") for k in ("i","u")):
        raise ValueError((c,y,p["t"]))
    if not p["a"].strip() or not p["t"].strip():
        raise ValueError(p["u"])
    if "@" in p["a"]:
        if c == 'CVPR':
            p['a'] = ', '.join(p['a'].split(', ')[:16])+' 等'
        else:
            p['a'] = p['a'].split('{')[0].strip()
    if '@' in p['a']:
        raise ValueError('Check author string for '+p['u'])
    if c=='CVGIP' and p.get('kind')=='program':
        p['kind']='award'
    if (c=='NeurIPS' and y>=2026) or (c=='ICLR' and y<=2023) or (c=='BMVC' and y<=2021):
        p['kind']='accepted'
    if c=='ECCV' and y==2026 and not p.get('w'):
        p['kind']='poster'
    if c=='BMVC' and y==2023 and p['u'].endswith(('/0146.pdf','/0161.pdf')):
        p['note']='鏡像 PDF 題名與大會目錄略有不同，作者相符。此處保留大會題名。'
    p.setdefault('kind','paper')
    return p


def label(p, old):
    title=p['t']
    t=flat(title)
    g=set(old.get("g",[])) | set(classify(title))
    r=old.get('r',[]) or routes(title)
    if not OUT.search(t) and not re.search(r'\b(?:graph|network traffic|fraud|log|time series|audio|speech|tabular|textual|language model|multivariate|satellite|sensor streams|intrusion|trajectory)\b',t):
        if re.search(r'\b(?:anomaly (?:detection|localization|segmentation)|anomalous (?:region|pattern) detection|detecting anomalies|defect (?:detection|inspection|segmentation|localization)|industrial anomalies)\b|(?:瑕疵|異常|缺陷)(?:偵測|檢測|辨識)',t):
            g.add('AD')
        if SYN.search(t) and not re.search(r'\b(?:survey|review|taxonomy|trajectory|outlier detection in|point cloud registration)\b',t):
            r=r or ['other']
        for regex, tag in ((r'\bcutpaste\b|\bdraem\b|d r a e m', 'paste'),
                           (r'^simplenet a simple network for image anomaly|unified anomaly synthesis with gradient ascent','feature'),
                           (r'\b(?:defectgan|dfmgan)\b','gan'),
                           (r'\b(?:anomalydiffusion|anostyler)\b','diffusion')):
            if re.search(regex,t):
                r=list(dict.fromkeys([tag]+[v for v in r if v!='other']))
    if re.search(r'\b(?:(?:vehicle|ship|car|pedestrian|face|traffic sign|oriented target|small target|aircraft|tiny object|salient object|camouflaged object|human object interaction) detection|(?:r?yolo(?:v?\d+)?|detr) (?:for|based|detector|with)|ryolov7 cem|yolov4 light)\b|(?:行人|車輛|船舶|物件|目標|反射鏡)(?:之自動)?(?:偵測|檢測)',t):
        g.add('OD')
    if re.search(r'\b(?:(?:image|visual|object|action|scene|video|defect|fine grained|fine grained visual|medical image|facial expression|plant disease|histopathology|skin lesion|remote sensing|few shot image|long tailed visual) (?:classification|recognition)|mango terminator)\b|(?:影像|圖像|瑕疵|疾病|物件|視覺|檢測與)分類',t):
        g.add('CLS')
    if r:
        g.add('AS')
        p['r']=r
    p['g']=[k for k in ('AD','OD','CLS','AS') if k in g]


def build(paths):
    dest=ROOT/'events'
    dest.mkdir(exist_ok=True)
    archive=ROOT/'archive'
    previous=load(dest/'index.json') if (dest/'index.json').exists() else None
    history=load(dest/'recent.json') if (dest/'recent.json').exists() else []
    cutoff=(TODAY-timedelta(days=44)).isoformat()
    recent={p['url']:p for p in history if p['added']>=cutoff}
    groups=defaultdict(list)
    coverage={}
    for path in paths:
        src=load(Path(path))
        for p in src['papers']:
            groups[p['c'],p['y']].append(normalize(p))
        for info in src['coverage']:
            coverage[info['c'],info['y']]=info
    if set(coverage)!={(c,int(y)) for c in VENUES for y in YEARS}:
        raise ValueError('Incomplete venue/year matrix')
    info=load(archive/'index.json')
    by_year={y:load(archive/(y+'.json')) for y in YEARS}
    urls={}
    titles=defaultdict(list)
    for y, rows in by_year.items():
        if len(rows)!=info['counts'][y]:
            raise ValueError(y)
        for p in rows:
            urls[unquote(p['u']).casefold()]=p
            titles[signature(p['t'])].append(p)
    source_totals=Counter()
    counts={}
    topics=Counter()
    domains=Counter()
    meta=[]
    for c in VENUES:
        path=dest/(c+'.json')
        prior=defaultdict(list)
        rows=[]
        for p in load(path) if path.exists() else []:
            prior[p['y']].append(p)
        for y in map(int,YEARS):
            key=c,y
            s=coverage[key]
            before=prior[y]
            selected=groups[key]
            if len(selected)<len(before) or (before and s['status']=='unavailable'):
                selected=before
                s=dict(next(m for m in previous['coverage'] if (m['c'],m['y'])==key))
                s['note']='本次資料不全，保留前次目錄。'+s['note'].removeprefix('本次資料不全，保留前次目錄。')
                s['status']='partial'
            captured={signature(p['t']) for p in before}
            for p in selected:
                u=unquote(p['u']).casefold()
                t=signature(p['t'])
                match=urls.get(u) or (urls.get('https://doi.org/'+p['doi'].casefold()) if p.get('doi') else None)
                if not match and len(t)>34 and len(titles[t])==1:
                    match=titles[t][0]
                label(p, match or {})
                rows.append(p)
                source_totals[p['kind']]+=1
                if not p['g']:
                    continue
                topics[c]+=1
                domains.update(p['g'])
                if p['kind'] in ('program','award','author'):
                    continue
                if match:
                    match['c']=list(dict.fromkeys(match.get('c',[])+[c]))
                    if match['t'] != p['t']:
                        match.setdefault('ct',{})[c]=p['t']
                    match['g']=list(dict.fromkeys(match['g']+p['g']))
                    if p.get('r') and not match.get('r'):
                        match['r']=p['r']
                    continue
                src=SOURCES[p['kind']]
                row=dict(t=p['t'],d=str(y),u=p['u'],v=f'{c} {y}'+(' Workshops' if p.get('w') else ''),p=provider(p.get('doi',''),c),
                         s=src,g=p['g'],k='會議與專書',a=p['a'],b=c+' · '+src,c=[c])
                if p.get('r'):
                    row['r']=p['r']
                by_year[str(y)].append(row)
                urls[u]=row
                titles[t].append(row)
                if previous and t not in captured and TODAY.year-1<=y<=TODAY.year:
                    recent[p['u']]=dict(title=p['t'],venue=row['v']+' · '+src,url=p['u'],date=str(y),domains=p['g'],added=TODAY.isoformat(),type='會議與專書')
            meta.append(dict(s,n=len(selected),topics=sum(bool(p['g']) for p in selected)))
        counts[c]=len(rows)
        write(path,sorted(rows,key=lambda p:(-p['y'],p['t'].casefold())),True)
        print(c,len(rows),topics[c])
    write(dest/'recent.json',list(recent.values()))
    write(dest/'index.json',dict(updated=TODAY.isoformat(),total=sum(counts.values()),topics=sum(topics.values()),counts=counts,
                                  tagged=topics,domains=domains,sources=source_totals,coverage=meta))
    info.update(updated=TODAY.isoformat(),counts={},domains=Counter(),providers=Counter(),sources=Counter())
    for y,rows in by_year.items():
        info['counts'][y]=len(rows)
        for p in rows:
            info['domains'].update(p['g'])
            info['providers'][p['p']]+=1
            info['sources'][p['s']]+=1
        write(archive/(y+'.json'),sorted(rows,key=lambda r:r['d'],reverse=True),True)
    write(archive/'index.json',info)
    print(sum(topics.values()),domains,source_totals,sum(info['counts'].values()),info['domains'])


if __name__=='__main__':
    build(sys.argv[1:])
