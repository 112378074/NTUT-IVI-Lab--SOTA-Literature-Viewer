"""Collect the official ACCV index and verifiable Taiwanese CVGIP / CGW records.
Usage: python collect_region.py --output result.json [--cache path]
Requires requests, beautifulsoup4 and pdfplumber. No paper score is inferred.
"""
import argparse
from io import BytesIO
import json
from pathlib import Path
import re
from urllib.parse import quote, urljoin

from bs4 import BeautifulSoup
import pdfplumber
import requests

IPPR = 'https://ippr.org.tw/cvgip/cvgip_previousinformation/'
CVF = 'https://openaccess.thecvf.com/'
EASYCHAIR = 'https://easychair.org/smart-program/CGW2023/'
CGW = {2022:'https://sites.google.com/gapps.ntnu.edu.tw/cgw2022/',
       2023:EASYCHAIR, 2024:'https://sites.google.com/csie.ntu.edu.tw/cgw2024/',
       2025:'https://sites.google.com/view/cgw2025/',
       2026:'https://sites.google.com/gm.ncue.edu.tw/cgw2026/'}
AWARDS = {2021:'https://ippr.org.tw/wp-content/uploads/2022/04/CVGIP2021-獲獎名單.pdf',
          2022:'https://ippr.org.tw/wp-content/uploads/2022/09/CVGIP2022-獲獎名單.pdf'}
def tidy(s):
    return ' '.join(s.replace('\u200b','').split())

def clean_url(url):
    return quote(url,safe=':/*?=&%#.,!+-_~')

class Collector:
    def __init__(self, cache=None):
        self.cache=cache
        self.papers={}
        self.coverage=[]
        self.errors=[]
        if cache:
            cache.mkdir(parents=True, exist_ok=True)

    def get(self, name, url, pdf=False):
        fp = self.cache / name if self.cache else None
        if fp and fp.exists():
            data=fp.read_bytes()
        else:
            response=requests.get(url,timeout=22,headers={'User-Agent':'NTUT-IVI-Lab-Index/1.0 (+https://112378074.github.io/NTUT-IVI-Lab--SOTA-Literature-Viewer/)'})
            response.raise_for_status()
            data=response.content
            if fp:fp.write_bytes(data)
        if pdf:
            if not data.startswith(b'%PDF'):raise ValueError('PDF missing')
            return data
        return BeautifulSoup(data,'html.parser',from_encoding='utf-8')

    def add(self,c,y,title,authors,page,index,workshop=False,kind=None):
        t,a=tidy(title),tidy(authors)
        if len(t)<3 or not a or not page.startswith('https://'):
            raise ValueError('title or authors or source missing')
        key=(c,y,re.sub(r'[\W_]+','',t.casefold()))
        row=dict(c=c,y=y,t=t,u=clean_url(page),i=clean_url(index),a=a,w=workshop)
        if kind:row['kind']=kind
        if key not in self.papers:self.papers[key]=row

    def cover(self,c,y,url,status,note):
        count=sum(k[:2]==(c,y)for k in self.papers)
        self.coverage.append(dict(c=c,y=y,url=clean_url(url),status=status,note=note))
        print(c,y,count,status,flush=True)

    def safe(self, fn,*args):
        try:
            return fn(*args)
        except (OSError,ValueError,TypeError,IndexError,KeyError,AttributeError,requests.RequestException) as err:
            self.errors.append(f'{fn.__name__} {args[0]} {type(err).__name__}')
            return 0

    def cvf(self,y,url,name,workshop=False):
        soup=self.get(name,url)
        entries=soup.select('dt.ptitle')
        for title in entries:
            href=title.a['href']
            expected='ACCV'+str(y)+('W' if workshop else '')
            if not href.startswith('/content/'+expected+'/') or not href.endswith('_paper.html'): continue
            dd=title.find_next_sibling('dd')
            a=', '.join(t.get_text(strip=True)for t in dd.select('form a'))
            pdf=dd.find_next_sibling('dd').select_one('a[href$="_paper.pdf"]')
            if pdf is None or href.split('/')[-1][:-5]!=pdf['href'].split('/')[-1][:-4]:continue
            self.add('ACCV',y,title.a.get_text(),a,urljoin(CVF,href),url,workshop)
        return len(entries)

    def awards(self,y):
        url=AWARDS[y]
        data=self.get('v%da.pdf'%(y%100),url,pdf=True)
        n=0
        with pdfplumber.open(BytesIO(data)) as doc:
            for p in doc.pages:
                if str(y) not in (p.extract_text() or '') and p.page_number==1:raise ValueError('wrong year')
                for row in p.extract_tables()[0][1:]:
                    if y==2021:
                        body=row[3].splitlines()
                        split=1 if body[0].startswith('Confidence-Aware Anomaly') else len(body)-1
                        title,authors='\n'.join(body[:split]),' '.join(body[split:])
                    else:
                        title,authors=row[3],row[6].replace('\n','、')
                    self.add('CVGIP',y,title.replace('-\n','-'),authors,url+'#page='+str(p.page_number),url,kind='program')
                    n+=1
        return n

    def easychair(self,y):
        soup=self.get('g23',EASYCHAIR)
        count=0
        for row in soup.select('tr.talk'):
            a=row.select_one('a[name^="talk:"]')
            if not a or a['name'] in ('talk:225574','talk:225575','talk:225576'):continue
            people=', '.join(n.get_text(strip=True)for n in row.select('div.authors a.person'))
            t=row.select_one('div.title')
            for extra in t.select('span'):extra.decompose()
            self.add('CGW',y,t.get_text(),people,EASYCHAIR+'#'+a['name'],EASYCHAIR,kind='program')
            count+=1
        return count

    def googlesession(self,y,session):
        url=CGW[y]+'會議議程/session-'+session
        soup=self.get(f'g{y%100}{session}',url)
        if session.upper() not in soup.select_one('h1').get_text().upper().replace(' ',''):raise ValueError('wrong session')
        ps=soup.select('p')[2:]
        n=0
        if y==2026:
            for p in ps:
                if not p.find('br'):continue
                for b in p.select('br'):b.replace_with('\n')
                lines=[tidy(t)for t in p.get_text().splitlines() if tidy(t)]
                if len(lines)!=4 or not re.fullmatch(r'\d{1,2}:\d{2}',lines[0]):continue
                self.add('CGW',y,lines[1],lines[2],url,url,kind='program')
                n+=1
        else:
            if y==2025:ps=ps[:-2]
            if len(ps)%3:raise ValueError('agenda format changed')
            for j in range(0,len(ps),3):
                title=re.sub(r'^\d+\s*[.．]\s*','',tidy(ps[j].get_text()))
                title=re.sub(r'\s*\(published in .*$','',title,flags=re.I)
                self.add('CGW',y,title,ps[j+1].get_text(),url,url,kind='program')
                n+=1
        return n

    def faculty(self,name,url,references):
        text=tidy(' '.join(self.get(name,url).stripped_strings))
        normal=lambda s:re.sub(r'[\W_]+','',s.casefold())
        doc=normal(text)
        for y,title,authors in references:
            p=doc.find(normal(title))
            if p<0:continue
            paragraph=doc[max(0,p-125):p+len(normal(title))+122]
            if not re.search('cvgip.{0,32}'+str(y),paragraph):continue
            people=authors.split(', ')
            if any(normal(a) not in paragraph for a in people):
                if name!='ncku' or 'shaomanlee' not in doc or 'chiaenyang' not in paragraph:continue
            self.add('CVGIP',y,title,authors,url+'#:~:text='+quote(title,safe=''),url,kind='author')

    def cgm(self, url):
        # Only explicit title-author-year triplets are usable. This is a
        # laboratory publication list, not an official proceedings record.
        soup=self.get('cgm',url)
        for item in soup.select('li'):
            m=re.fullmatch(r'\(\d+\)"([^"]+)", (.*?) Computer Graphics Workshop (202[012]) \(CGW \3\), July \3\.?',tidy(item.get_text(' ',strip=True)))
            if not m:continue
            title,authors,y=m.groups()
            self.add('CGW',int(y),title,authors.replace(' and ',', '),url+'#:~:text='+quote(title,safe=''),url,kind='author')

    def mango_paper(self, url):
        with pdfplumber.open(BytesIO(self.get('mango.pdf',url,pdf=True))) as pdf:
            first=re.sub(r'\W','',pdf.pages[0].extract_text() or '').lower()
        title='MANGO-TERMINATOR: DEEP NETWORK FOR MANGO CLASSIFICATION'
        authors='Sheng-Yu Huang, Chiao-An Yang, Chiou-Shann Fuh'
        if all(re.sub(r'\W','',x).lower() in first for x in [title,'CVGIP2020',*authors.split(', ')]):
            self.add('CVGIP',2020,title,authors,url+'#page=1',url,kind='author')

    def run(self):
        for y in range(2020,2028):
            url=CVF+f'ACCV{y}?day=all'
            if y%2:
                self.cover('ACCV',y,CVF+'menu','not-held','ACCV 主會為雙年會，僅收錄偶數年份。')
                continue
            n=self.safe(self.cvf,y,url,f'a{y%100}')
            expected=n
            try:
                home=CVF+f'ACCV{y}_workshops'
                index=self.get(f'a{y%100}wk',home)
                workshops=[urljoin(CVF,a['href']) for a in index.select('a[href]') if 'workshops/'in a['href']]
            except (requests.RequestException,OSError):workshops=[]
            partial=not workshops
            for j,w in enumerate(workshops):
                if not w.startswith(home+'/'):continue
                size=self.safe(self.cvf,y,w,f'aw{y%100}_{j}',True)
                expected+=size
                if not size:partial=True
            total=sum(k[:2]==('ACCV',y)for k in self.papers)
            wc=sum(r['w']for r in self.papers.values()if r['c']=='ACCV'and r['y']==y)
            status='unavailable'if not total else 'partial' if partial or not n or total!=expected else 'ok'
            self.cover('ACCV',y,url,status,f'CVF 主會 {total-wc} 篇、工作坊 {wc} 篇，逐筆比對題名、作者及 PDF 和論文頁識別碼。')
        for y in AWARDS:self.safe(self.awards,y)
        self.safe(self.mango_paper,'https://www.csie.ntu.edu.tw/~fuh/personal/Mango-TerminatorDeepNetworkforMangoClassification.pdf')
        for name,(url,refs)in FACULTY.items():self.safe(self.faculty,name,url,refs)
        for y in range(2020,2027):
            n=sum(k[:2]==('CVGIP',y)for k in self.papers)
            note='IPPR 獲獎名單與研究團隊公開書目'if y in AWARDS else '研究團隊公開書目，未取得完整官方論文集'
            if y==2026:note+='。北科大作者頁另有屆次與地點不一致，僅按作者列出的年份標示。'
            self.cover('CVGIP',y,AWARDS.get(y,IPPR),'partial'if n else 'unavailable',note if n else 'IPPR 列有歷屆會議網址，尚缺可核對的論文名單。')
        self.cover('CVGIP',2027,IPPR,'future','尚未取得 2027 年正式書目。')
        cgm='https://cgm.cs.ntust.edu.tw/Activity/lab/pub.html'
        self.safe(self.cgm,cgm)
        for y in range(2020,2023):
            n=sum(k[:2]==('CGW',y)for k in self.papers)
            self.cover('CGW',y,cgm,'partial'if n else'unavailable','台科大 CGM Lab 實驗室書目。尚未取得完整會議論文集。')
        self.safe(self.easychair,2023)
        for y in range(2023,2027):
            if y>2023:
                for letter in ('abc'if y==2024 else'abcd'):
                    for n in '12':self.safe(self.googlesession,y,letter+n)
            count=sum(k[:2]==('CGW',y)for k in self.papers)
            self.cover('CGW',y,CGW[y],'partial'if count else 'unavailable','取自官方分場議程。部分是已發表作品的報告，不據此主張首發或同儕審查。')
        self.cover('CGW',2027,'','future','尚未取得 2027 年正式書目。')
        return {'papers':list(self.papers.values()),'coverage':self.coverage}

# Records from author-maintained university or laboratory pages. Each is
# accepted only if title, authors, meeting name and year are still present.
FACULTY={
'ncyu':('https://sites.google.com/site/rsfbiolncyu/home/periodical',[
(2020,'Automatic detection and counting of small yellow thrips on lotus leaf back based on deep learning','Cheng-Hsuan Lin, Pin-Hsiu Chen, Hsuan-Yu Shih, Chinsu Lin, Ying-Cheng Chen, Mei-Jing Huang, Wei-Min Liu')]),
'ntpu':('https://www.csie.ntpu.edu.tw/~dalton/',[
(2020,'Facilitating Multiple Vehicle Counting on Embedded System Using Convolutional Neural Network','Chia-Ling Fan, Daw-Tung Lin'),
(2022,'Monocular 3D Vehicle Pose Detection on Traffic Cameras Using Road Plane Homography and Oriented Object Detection','Dmitrii Matveichev, D.-T. Lin'),
(2025,'Attention-Guided Latent Representation Learning for Automated Three-Class Classification in Clock Drawing Test','Yu-Sheng Xu, Daw-Tung Lin, Yu Sun')]),
'ncku':('https://computing.ncku.edu.tw/p/412-1138-26845.php?Lang=zh-tw',[
(2024,'Stable Diffusion Zero-Shot Anomaly Detection with Segment Anything','Shao-Man Lee, Chia-En Yang')]),
'ntut':('https://sites.google.com/mail.ntut.edu.tw/ylchang',[
(2021,'YOLOv4-Light Real Time Pothole Detection on Embedded GPU','Yueh-Hsun Tsai, Mohammad Alkhaleefah, Yuh-Shyan Hwang, Yang-Lang Chang'),
(2023,'rYOLOv7-CEM: A Novel Approach for Ship Detection at Arbitrary Angles in Sea Traffic','Yang-Lang Chang, Tan-Hsu Tan, Cheng-Pin Tsai, Mohammad Alkhaleefah'),
(2025,'Defect Classification Using ResNet with Attention Mechanisms: A Study on Generalization under Various Noise and Distortion Conditions','Yang Lang Chang, Yun Ting Huang, Chiung Shen Ku'),
(2026,'Effectiveness of Attention Mechanisms for Industrial Defect Detection - A Comparative Study of YOLOv8 and YOLOv12','Chiung-Shen Ku, Hsu-Tzu Chiao, Meng-Che Wu, Yang-Lang Chang')]),
'ccuvis':('https://ccuvislab.github.io/achievements.html',[
(2025,'Enhancing Long-Tail Classes in Domain Adaptive Object Detection via Diffusion-Based Stylized Image Augmentation','Hsiang-Shu Chang, Yao-Tsung Huang, Peggy Joy Lu'),
(2025,'FG-OVVD: A Benchmark for Fine-Grained Open-Vocabulary Vehicle Detection','Yi-Sian Li, Yang-Syu Li, Peggy Joy Lu, Chien-Hao Tseng, Chia-Yung Jui'),
(2026,'Category-Aware Semantic Calibration for Robust Open-Vocabulary Object Detection','Yu-Wei Ni, Hsuan-Yu Lin, Peggy Joy Lu'),
(2026,'Detection-Oriented Weighted Filtering for Layout Diffusion-Generated Images in Domain Adaptive Object Detection','Tzu-Liang Chao, Bo-Yuan Wang, Ying-Chi Tsou, Peggy Joy Lu'),
(2026,'Fine-Grained Open-Vocabulary Object Detection Based on Multi-Dimensional Attribute Enhancement and Semantic Filtering','Yu-Lun Lin, Cheng-Huan Yang, Xin-Yu Cai, Chia-Yung Jui, Peggy Joy Lu')]),
'mlwu':('https://mlwu.taipei/',[
(2026,'Drug Image Recognition Based on DenseNet201 Transfer Learning with Grad-CAM Explainability Evaluation','Y. X. Chang, M. L. Wu')])
}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--cache',type=Path)
    args=parser.parse_args()
    collector=Collector(args.cache)
    result=collector.run()
    if collector.errors:print('Incomplete sources:',collector.errors)
    if not result['papers']:raise SystemExit('No usable papers')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    temp=args.output.with_suffix('.json.tmp')
    temp.write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    temp.replace(args.output)
