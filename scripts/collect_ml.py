"""Fetch the official proceedings or accepted program; never harvest all submissions.

python -B collect_ml.py --output result.json
An optional --cache directory reuses pages; omit it when refreshing live results.
"""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import unescape
import json
from pathlib import Path
import re
import time
import unicodedata
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

IP = "https://proceedings.iclr.cc/"
NP = "https://proceedings.neurips.cc/"
BM = "https://www.bmva.org/bmvc"
BM_URLS = {
    2020:"https://bmva-archive.org.uk/bmvc/2020/programme/accepted-papers/",
    2021:"https://bmva-archive.org.uk/bmvc/2021/programme/accepted-papers/",
    2022:"https://papers-bmvc2022.cvml.group/",
    2023:"https://bmvc2023.cvml.group/proceedings/",
    2024:"https://bmvc2024.org/proceedings/conference-proceedings/",
    2025:"https://bmvc2025.bmva.org/proceedings/conference-proceedings/",
    2026:"https://bmvc2026.bmva.org/proceedings/",
}
TRACK = {"conference":"Main","none":"Main","datasets_and_benchmarks":"Datasets and Benchmarks",
         "datasets_and_benchmarks_track":"Datasets and Benchmarks","creative_ai_track":"Creative AI",
         "position_paper_track":"Position Papers"}
N_TRACK = {"Conference":"Main","Evaluations_and_Datasets_Track":"Evaluations and Datasets",
           "Position_Paper_Track":"Position Papers"}
def fetch(url, name, cache):
    path = cache / name if cache else None
    if path and path.is_file():
        return path.read_text(encoding="utf-8-sig")
    for attempt in range(3):
        try:
            req=Request(url,headers={"User-Agent":"NTUT-IVI-Library/1.0 (+https://112378074.github.io/NTUT-IVI-Lab--SOTA-Literature-Viewer/)"})
            with urlopen(req,timeout=45) as res:
                data=res.read(64*1024*1024)
            text=data.decode("utf-8-sig")
            if path:
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(data)
            return text
        except OSError as e:
            if attempt==2 or isinstance(e,HTTPError) and e.code<500 and e.code!=429:
                raise
            time.sleep(3*(attempt+1))

def clean(s):
    return " ".join(unescape(re.sub(r"</?(?:a|span|em|strong|b|i|sub|sup|code|br|p|small|u|font)\b[^>]*>", "", s or "", flags=re.I)).split())

def norm(s):
    return re.sub(r"[\W_]+","",unicodedata.normalize("NFKC",clean(s)).casefold())

def entry(c,y,t,a,u,i,track="Main"):
    return dict(c=c,y=y,t=clean(t),a=clean(a),u=urljoin(i,unescape(u)),i=i,w=False,track=track)

def proceedings(c,y,index,page,db=False):
    out=[]
    for match in re.finditer(r'<li\b([^>]*)>(.*?)</li>',page,re.S|re.I):
        attr,s=match.groups()
        track=re.search(r'data-track="([^"]+)"',attr)
        paper=re.search(r'<a\s+title="paper title"\s+href="([^"]+)"[^>]*>(.*?)</a>',s,re.S)
        if not paper:continue
        author=re.search(r'<i>(.*?)</i>' if db else r'<span class="paper-authors">(.*?)</span>',s,re.S)
        if not author:continue
        kind="Datasets and Benchmarks" if db else TRACK.get(track[1] if track else "none")
        if not kind:continue
        out.append(entry(c,y,paper[2],author[1],paper[1],index,kind))
    return out,page.count('title="paper title"')

# The official 2023 links for these papers were 404 at the dotted host.
# The conference mirror returned HTTP 200 and application/pdf on 2026-12-13.
BM23_RELOCATED = set("""0103.pdf 0105.pdf 0111.pdf 0114.pdf 0117.pdf 0119.pdf 0123.pdf 0127.pdf 0135.pdf 0139.pdf 0143.pdf 0144.pdf 0146.pdf 0149.pdf 0152.pdf 0161.pdf 0167.pdf 0172.pdf 0174.pdf 0179.pdf 0182.pdf 0187.pdf 0188.pdf 0190.pdf 0192.pdf 0193.pdf 0194.pdf 0197.pdf""".split())

def bmvc(y,index,page):
    out=[]
    page=re.sub(r'<!--.*?-->','',page,flags=re.S)
    records=re.findall(r'<tr\b[^>]*>(.*?)</tr>',page,re.S)
    for raw in records:
        cells=re.findall(r'<td\b[^>]*>(.*?)</td>',raw,re.S)
        if len(cells)<2:continue
        cell=cells[1]
        fields=re.split(r'<br\s*/?>',cell)
        if len(fields)<2:continue
        title,authors=fields[:2]
        if 2022<=y<=2025:
            # The source embeds institutional affiliations after each name.
            for _ in range(4):
                authors=re.sub(r'\s*\([^()]*\)','',authors)
            authors=re.sub(r'[,;]\s*\*?\s*',', ',authors.replace('*',''))
        anchors=re.findall(r'href="([^"]+)"',cell)
        if y>=2026:
            links=[a for a in anchors if '/proceedings/papers/paper_' in a]
        else:
            links=[a for a in anchors if re.search(r'/(?:paper|\d+)\.pdf$',a,re.I)]
        # BMVC 2021 distributes #330 as ZIP. Link the accepted-paper entry
        # rather than triggering an automatic download of an archive.
        if not links and y==2021 and any(a.endswith("/0330.zip") for a in anchors) and 'id="paper-330"' in page:
            links=[index+"#paper-330"]
        if links and y==2023 and links[0].rsplit("/",1)[-1] in BM23_RELOCATED:
            links[0]=links[0].replace("https://papers.bmvc2023.cvml.group/", "https://papers-bmvc2023.cvml.group/")
        if links:
            out.append(entry("BMVC",y,title,authors,links[0],index))
    n=page.count('<tr id="paper"') if 2022<=y<2026 else page.count('>Paper<') if y<2022 else page.count('>Paper Page<')
    return out,n

def iclr_2020(index,page):
    items=json.loads(page)
    out=[]
    for row in items:
        c=row["content"]
        if not re.fullmatch(r'[\w-]+',row['forum']) or row['forum']!=c['iclr_id']:continue
        out.append(entry("ICLR",2020,c["title"],", ".join(c["authors"]),
                         "https://openreview.net/forum?id="+row["forum"],index))
    return out,len(items)

def accepted(c,y,index,page):
    items=json.loads(page)
    out=[]
    expected=set()
    if len(items["results"])!=items["count"] or items.get("next"):
        raise ValueError("incomplete program")
    for e in items["results"]:
        source=e.get('sourceurl') or ''
        track="Main"
        if c=="NeurIPS":
            prefix=f"https://openreview.net/group?id=NeurIPS.cc/{y}/"
            if not source.startswith(prefix) or source[len(prefix):] not in N_TRACK:continue
            track=N_TRACK[source[len(prefix):]]
        elif source and source!=f"https://openreview.net/group?id=ICLR.cc/{y}/Conference":continue
        decision=(e.get("decision") or "").lower()
        if not (decision.startswith("accept") or y==2021 and decision in ("poster","spotlight","oral")):continue
        # Orals can be duplicate presentations without paper links.
        expected.add((track,norm(e['name'])))
        url=e.get('paper_url') or e.get('paper_pdf_url') or next((m.get('uri') for m in e['eventmedia'] if m['name']=='OpenReview'),None)
        if not url or not re.fullmatch(r'https://openreview.net/forum\?id=[\w-]+',url):continue
        a=", ".join(v["fullname"] for v in e["authors"])
        out.append(entry(c,y,e['name'],a,url,index,track))
    return out,len(expected)

def tasks(c,y):
    if c=="BMVC":
        yield (f"p{y}" if y<2022 else "bb2022" if y==2022 else f"b{y}"),BM_URLS.get(y,f"https://bmvc{y}.bmva.org/proceedings/"),"bmvc"
    elif c=="ICLR" and y==2020:
        yield "oldicjson","https://iclr.cc/virtual_2020/papers.json","iclr_2020"
    elif c=="ICLR" and y<2024:
        yield f"ic{y}json",f"https://iclr.cc/static/virtual/data/iclr-{y}-orals-posters.json","program"
    elif c=="NeurIPS" and y>=2026:
        yield f"n{y}json",f"https://neurips.cc/static/virtual/data/neurips-{y}-orals-posters.json","program"
    else:
        base=IP if c=="ICLR" else NP
        base+=f"paper_files/paper/{y}"
        if c=="NeurIPS" and y==2025:
            yield "n2025main",base+"/vol38-main-conference","proceedings"
        yield f"{c[0].lower()}{y}",base,"proceedings"
        if c=="NeurIPS" and y==2021:
            yield "n2021db","https://datasets-benchmarks-proceedings.neurips.cc/paper/2021","db"

def collect(c,y,cache):
    first=list(tasks(c,y))[0][1]
    overview=IP if c=="ICLR" else NP if c=="NeurIPS" else BM
    if y>datetime.now(timezone(timedelta(hours=8))).year:
        return [],dict(c=c,y=y,url=overview,status="future",note="未來年度，待官方公布。")
    found={}; problems=[]; by_index=[]
    for key,index,mode in tasks(c,y):
        try:
            page=fetch(index,key,cache)
            if mode=="bmvc":data,n=bmvc(y,index,page)
            elif mode=="iclr_2020":data,n=iclr_2020(index,page)
            elif mode=="program":data,n=accepted(c,y,index,page)
            else:data,n=proceedings(c,y,index,page,mode=="db")
        except (OSError,ValueError,KeyError,TypeError,IndexError) as e:
            print(c,y,index,repr(e),flush=True)
            problems.append("部分官方清單無法讀取")
            continue
        valid=set()
        for r in data:
            if not (r["t"] and r["a"] and r["u"].startswith("https://")):continue
            domain=urlsplit(r["u"]).hostname
            if not domain or not any(domain==s or domain.endswith("."+s) for s in ("openreview.net","neurips.cc","iclr.cc","bmva.org","bmva-archive.org.uk","cvml.group","bmvc2024.org")):continue
            if r["u"] in found and norm(found[r["u"]]["t"])!=norm(r["t"]):
                problems.append("來源連結對應多個題名")
                continue
            valid.add(r["u"])
            found[r["u"]]=r
        by_index.append((index,n,len(valid)))
        if n!=len(valid) or not n:
            problems.append(f"列表 {n} 筆，完整書目 {len(valid)} 筆")
    status="unavailable" if not found else "partial" if problems else "ok"
    kind="錄取議程" if c=="ICLR" and y<=2023 or c=="NeurIPS" and y>=2026 else "正式論文集"
    if c=="BMVC" and y in (2020,2021):kind="錄取名單"
    message=f"官方{kind}，核對題名、作者與論文網址。"
    if c=="NeurIPS" and y>=2026:message+="依錄取軌別去重，排除期刊展示及活動。"
    if c=="BMVC" and y==2023:
        message+=f"原網址失效的 {len(BM23_RELOCATED)} 篇改用會議鏡像站的同編號 PDF。"
    if problems:message+="。".join(dict.fromkeys(problems))+"。"
    if not found:message="未取得可核對的官方論文清單。"
    coverage=dict(c=c,y=y,url=first if found else overview,status=status,note=message)
    print(c,y,status,len(found),Counter(r['track']for r in found.values()),by_index,flush=True)
    return list(found.values()),coverage

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--cache",type=Path)
    args=parser.parse_args()
    data={"papers":[],"coverage":[]}
    for c in ("NeurIPS","ICLR","BMVC"):
        for y in range(2020,2028):
            papers,summary=collect(c,y,args.cache)
            data["papers"].extend(papers)
            data["coverage"].append(summary)
    args.output.parent.mkdir(exist_ok=True,parents=True)
    stage=args.output.with_suffix(".tmp")
    stage.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf8")
    stage.replace(args.output)
    print(len(data["papers"]),Counter(r["status"] for r in data["coverage"]))

if __name__=="__main__":
    main()
