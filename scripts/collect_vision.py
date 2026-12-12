"""Official CVF / ECVA conference and workshop bibliography, 2020–2027.

python collect_vision.py --output result.json
An optional --cache directory preserves raw public indexes for offline audits.
No inferred measurements, future editions, abstract-only records or PDF mirrors.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import gzip
import hashlib
import html
import json
from pathlib import Path
import re
import time
import unicodedata
from urllib.parse import urljoin, urlencode, urlsplit, quote
from urllib.request import Request, urlopen

CVF = 'https://openaccess.thecvf.com/'
ECVA = 'https://www.ecva.net/papers.php'
VIRTUAL = 'https://eccv.ecva.net/'
SPRINGER = 'https://link.springer.com/'
YEARS = list(range(2020, 2028))
HOSTS = {'openaccess.thecvf.com','www.ecva.net','eccv.ecva.net','api.crossref.org'}
ANCHOR = re.compile(r'<a\s+[^>]*?\bhref\s*=\s*["\x27]?([^"\'\s>]+)["\x27]?[^>]*>(.*?)</a\s*>', re.I|re.S)
ENTRY = re.compile(r'<dt\s+class=["\']ptitle["\'][^>]*>', re.I)
INDEX = re.compile(r'/(CVPR|ICCV)(202[0-7])(_workshops(?:/menu)?|_findings)?(?:\.py)?$')
DAY = re.compile(r'\?day=(?:all|\d{4}-\d\d-\d\d)$')
DOI = re.compile(r'10\.1007/978-[\d-]+_\d+(?!\d)')
AUTHORS = re.compile(r'</dt>\s*<dd>(.*?)</dd>', re.I|re.S)
TAGS = re.compile(r'</?[a-zA-Z]+(?:\s+[^>]*)?>')
CURRENT = datetime.now(timezone(timedelta(hours=8))).year


def clean(s):
    return ' '.join(html.unescape(TAGS.sub('', s)).split())


def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s).lower() if c.isalnum())


def join(base, target):
    url = urljoin(base,html.unescape(target))
    return quote(url,safe=":/?&=+%@,()_$!'-;~")


def links(u, t):
    return list(dict.fromkeys(join(u,v) for v in re.findall(r'href=["\x27]([^"\x27]+)["\x27]',t,re.I)))


class Client:
    def __init__(self, cache, offline):
        self.cache = cache
        self.offline = offline
        if cache:
            cache.mkdir(exist_ok=True,parents=True)

    def get(self, url):
        assert urlsplit(url).scheme == 'https' and urlsplit(url).hostname in HOSTS
        path = self.cache / (hashlib.sha256(url.encode()).hexdigest()+'.gz') if self.cache else None
        if path and path.exists():
            with gzip.open(path,'rt',encoding='utf8') as f:
                return f.read()
        if self.offline:
            return ''
        for retry in range(3):
            time.sleep(1.2 if retry==0 else 3**retry)
            try:
                request = Request(url,headers={'User-Agent':'CV-Literature-Index/1.0 (+https://112378074.github.io/NTUT-IVI-Lab--SOTA-Literature-Viewer/)'})
                with urlopen(request,timeout=50) as r:
                    raw = r.read(32*1024*1024+1)
                if len(raw)>32*1024*1024:
                    raise ValueError('oversized index')
                text = raw.decode('utf8')
                if path and text:
                    tmp = path.with_suffix('.tmp')
                    with gzip.open(tmp,'wb') as f:
                        f.write(raw)
                    tmp.replace(path)
                return text
            except (OSError,ValueError) as e:
                if retry==2 or getattr(e,'code',0) in (403,404,429):
                    print('Index unavailable',url,str(e)[:120],flush=True)
                    return ''
        return ''


def read_cvf(c,y,index,text,track):
    """Read visible titles, authors and links from the same CVF record."""
    blocks = ENTRY.split(text)[1:]
    result = {}
    for row in blocks:
        ref, names = ANCHOR.search(row), AUTHORS.search(row)
        if not ref or not names:
            continue
        t = clean(ref[2])
        u = join(index,ref[1])
        a = ', '.join(clean(v) for _,v in ANCHOR.findall(names[1]) if clean(v))
        if not a:
            a = clean(names[1]).strip(', ')
        clean_path = re.sub(r'[^a-zA-Z0-9]', '', urlsplit(u).path).upper()
        designation = c+str(y)
        if not (t and a and u.startswith(CVF+'content') and u.endswith('.html')):
            continue
        if designation not in clean_path and (c+'W'+str(y)) not in clean_path:
            continue
        if 'withdrawn' in t.lower() or t.lower().startswith('retracted'):
            continue
        item = dict(c=c,y=y,t=t,u=u,a=a,i=index,w=track=='workshop')
        if track=='findings':
            item['track']='Findings'
        result[u]=item
    return list(result.values()),len(blocks)


def read_ecva(text,year):
    tag = 'ECCV '+str(year)+' Papers'
    segment = text.split(tag,1)[1].split('</dl>',1)[0] if tag in text else ''
    rows = ENTRY.split(segment)[1:]
    out = {}
    for row in rows:
        ref,names = ANCHOR.search(row),AUTHORS.search(row)
        if not ref or not names:
            continue
        t,a = clean(ref[2]), clean(names[1]).replace('*','').strip(' ,')
        u = join(ECVA,ref[1])
        if not t or not a or not u.startswith(f'https://www.ecva.net/papers/eccv_{year}/') or 'withdrawn' in t.lower():
            continue
        rec = dict(c='ECCV',y=year,t=t,u=u,a=a,i=ECVA,w=False)
        matches = DOI.findall(re.sub(r'\s+_(?=\d)', '_', row))
        if len(set(matches))==1:
            rec['doi']=matches[0]
        out[u]=rec
    counts=Counter(r.get('doi') for r in out.values())
    for r in out.values():
        if counts[r.get('doi')]>1:
            r.pop('doi',None)
    return list(out.values()),len(rows)


def q(year, ws=True, offset=0):
    return 'https://api.crossref.org/works?'+urlencode({
        'query.container-title':f'Computer Vision ECCV {year}'+(' Workshops' if ws else ''),
        'rows':1000,'filter':f'type:book-chapter,prefix:10.1007,from-pub-date:{year}-01-01,until-pub-date:{year+2}-12-31',
        'select':'title,container-title,ISBN,DOI,author','offset':offset})


def springer(cl,year):
    records={}
    for workshop in ([True,False] if year==2026 else [True]):
        for page in range(4 if not workshop else 1):
            text=cl.get(q(year,workshop,page*1000))
            if not text:
                continue
            rows=json.loads(text)['message']['items']
            for row in rows:
                container = ' '.join(row.get('container-title',[''])[-1].split())
                is_ws = container.endswith(' Workshops')
                if norm(container)!=norm(f'Computer Vision ECCV {year}'+(' Workshops' if is_ws else '')):
                    continue
                doi=row.get('DOI','')
                if not DOI.fullmatch(doi):
                    continue
                t=clean(row.get('title',[''])[0])
                if len(t)>260 or re.match(r'the image is|correction to|retraction|withdrawn|front matter|preface', t, re.I):
                    continue
                a=', '.join(clean((v.get('given','')+' '+v.get('family','')).strip() or v.get('name','')) for v in row.get('author',[]))
                if t and a and (year==2026 or is_ws):
                    records[doi]=dict(c='ECCV',y=year,t=t,u=SPRINGER+'chapter/'+doi,a=a,
                                      i=SPRINGER+'book/'+doi.split('_')[0],w=is_ws,doi=doi)
    return list(records.values())


def virtual(cl,year):
    index=VIRTUAL+f'virtual/{year}/papers.html'
    url=VIRTUAL+f'static/virtual/data/eccv-{year}-orals-posters.json'
    if urlsplit(url).path not in cl.get(index):
        return []
    text=cl.get(url)
    if not text:
        return []
    out={}
    for row in json.loads(text)['results']:
        if row.get('event_type')!='Poster' or row.get('decision')!='Accept Poster' or not row.get('paper_pdf_url'):
            continue
        t=clean(row['name'])
        a=', '.join(clean(v['fullname']) for v in row.get('authors',[]))
        u=join(VIRTUAL,row['virtualsite_url'])
        if t and a and u.startswith(VIRTUAL+f'virtual/{year}/poster/') and 'withdrawn' not in t.lower():
            out[u]=dict(c='ECCV',y=year,t=t,u=u,a=a,i=index,w=False)
    return list(out.values())
def chapters(isbn_list):
    return 'https://api.crossref.org/works?'+urlencode({'filter':'type:book-chapter,'+','.join('isbn:'+n for n in isbn_list),'rows':1000,'select':'title,container-title,ISBN,DOI,author'})

def confirmed_chapters(cl,year,rows):
    # Use the publisher's deposit for the actual book ISBN. Ambiguous or
    # conflicting identifiers are withheld even if the society page lists one.
    ids=sorted({r['doi'].split('/')[1].split('_')[0].replace('-','') for r in rows if 'doi' in r})
    width=17 if year<=2022 else 26
    verified=defaultdict(dict)
    for start in range(0,len(ids),width):
        raw=cl.get(chapters(ids[start:start+width]))
        if not raw:
            continue
        for r in json.loads(raw)['message']['items']:
            doi=r.get('DOI','')
            if not DOI.fullmatch(doi) or not r.get('author') or not r.get('title'):
                continue
            volume=norm(r.get('container-title',[''])[-1])
            if volume!=norm(f'Computer Vision ECCV {year}'):
                continue
            surname=norm(r['author'][0].get('family',''))
            if surname:
                verified[norm(clean(r['title'][0]))][doi]=surname
    return verified


def eccv(cl,year,text):
    rows,total = read_ecva(text,year)
    official = ECVA
    if year==2026 and not rows:
        rows=virtual(cl,year)
        total=len(rows)
        official=VIRTUAL+f'virtual/{year}/papers.html'
    supplementary=springer(cl,year)
    deposits=confirmed_chapters(cl,year,rows+supplementary)
    for p in rows:
        p.pop('doi',None)
        matches=deposits.get(norm(p['t']),{})
        if len(matches)==1:
            doi,surname=next(iter(matches.items()))
            if surname in norm(p['a'].split(',')[0]):
                p['doi']=doi
    workshops=[p for p in supplementary if p['w']]
    details=f'ECVA 主會目錄 {len(rows):,} 筆'
    if year==2026 and official!=ECVA:
        details=f'ECVA 官方議程有論文檔的海報 {len(rows):,} 筆，排除重複口頭與焦點場次'
    if len(rows)!=total:
        details+=f'，另有 {total-len(rows)} 筆未能核對'
    if workshops:
        details+=f'。Springer 工作坊論文集經 Crossref 核對 {len(workshops):,} 筆，僅列已確認章節'
    else:
        details+='。未取得已登錄的 Springer 工作坊論文集'
    return rows+workshops,dict(c='ECCV',y=year,url=official,status='partial' if rows or workshops else 'unavailable',note=details+'。')


def fetch_cvf(cl,years,skip_workshops=False):
    available = {}
    for url in links(CVF,cl.get(CVF+'menu')):
        m = INDEX.fullmatch(urlsplit(url).path)
        if not m or not url.startswith(CVF):
            continue
        c,y,tag = m[1],int(m[2]),m[3] or ''
        if y not in years or y>CURRENT:
            continue
        track='workshop' if 'workshops' in tag else 'findings' if 'findings' in tag else 'main'
        available[(c,y,track)]=url
    jobs={}
    for (c,y,track),url in available.items():
        if track=='workshop':
            if skip_workshops:
                continue
            prefix=CVF+c+str(y)+'_workshops/'
            pages=[u for u in links(url,cl.get(url)) if u.startswith(prefix) and u!=url]
        elif y==2020:
            pages=[u for u in links(url,cl.get(url)) if u.startswith(url+'?day=') and DAY.search(u)]
        else:
            pages=[url+'?day=all']
        for u in pages:
            jobs[u]=(c,y,track)
    catalog=defaultdict(dict)
    failed=Counter()
    unlisted=Counter()
    w_catalog=Counter()
    def visit(u):
        return read_cvf(*jobs[u][:2],u,cl.get(u),jobs[u][2])
    with ThreadPoolExecutor(max_workers=3) as shared:
        for u,(rows,n) in zip(jobs,shared.map(visit,jobs)):
            c,y,track=jobs[u]
            key=c,y
            if not n:
                failed[key]+=1
            elif track=='workshop':
                w_catalog[key]+=1
            unlisted[key]+=n-len(rows)
            for r in rows:
                catalog[key][r['u']]=r
    for key,bucket in catalog.items():
        c,y=key
        allrows=list(bucket.values())
        counts=Counter('workshop' if r['w'] else r.get('track','main') for r in allrows)
        summary=f"CVF 主會 {counts['main']:,} 筆"
        if counts['Findings']:
            summary+=f"，另列 Findings {counts['Findings']:,} 筆"
        if counts['workshop']:
            summary+=f"，工作坊 {counts['workshop']:,} 筆（{w_catalog[key]} 份目錄）"
        if failed[key]:
            summary+=f"，{failed[key]} 個分頁未取得篇目"
        if unlisted[key]:
            summary+=f"，{unlisted[key]} 筆題名、作者或網址未能核對"
        if skip_workshops:
            summary+='，未查工作坊'
        partial=bool(failed[key] or unlisted[key] or not counts['workshop'] or not counts['main'])
        yield allrows,dict(c=c,y=y,url=available.get((c,y,'main'),CVF+'menu'),status='partial' if partial else 'ok',note=summary+'。')


def collect(cl,years,skip_workshops):
    coverage={}
    papers=[]
    def insert(rows,summary):
        print(summary['c'],summary['y'],len(rows),summary['status'],summary['note'],flush=True)
        papers.extend(rows)
        coverage[summary['c'],summary['y']]=summary
    if any(y<=CURRENT and y%2==0 for y in years):
        ecva_text=cl.get(ECVA)
        for y in years:
            if y%2==0 and y<=CURRENT:
                insert(*eccv(cl,y,ecva_text))
    for rows,summary in fetch_cvf(cl,years,skip_workshops):
        insert(rows,summary)
    for c in ('CVPR','ICCV','ECCV'):
        for y in years:
            if (c,y) in coverage:
                continue
            if (c=='ICCV' and y%2==0) or (c=='ECCV' and y%2==1):
                status,note='not-held','本會雙年舉辦，此年非主會年度。'
            elif y>CURRENT:
                status,note='future','會議年度未到，尚無可核對的正式篇目。'
            else:
                status,note='unavailable','本輪未能取得已公開篇目。'
            coverage[c,y]=dict(c=c,y=y,url=ECVA if c=='ECCV' else CVF+'menu',status=status,note=note)
    return dict(papers=sorted(papers,key=lambda p:(p['c'],p['y'],p['w'],p['u'])),
                coverage=[coverage[k] for k in sorted(coverage)])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--cache',type=Path)
    parser.add_argument('--offline',action='store_true')
    parser.add_argument('--skip-workshops',action='store_true',help='Skip CVF workshop subpages')
    parser.add_argument('--years',nargs='+',type=int,choices=YEARS,default=YEARS)
    args=parser.parse_args()
    result=collect(Client(args.cache,args.offline),args.years,args.skip_workshops)
    if not result['papers']:
        raise SystemExit('No confirmed records; prior output retained')
    args.output.parent.mkdir(exist_ok=True,parents=True)
    tmp=args.output.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
    tmp.replace(args.output)
    print(len(result['papers']),'records',len(result['coverage']),'edition statuses')


if __name__=='__main__':
    main()
