"""Search public arXiv metadata for visual AD, OD, classification and anomaly synthesis.

python scripts/arxiv_history.py --days 14 --output recent.json
python scripts/arxiv_history.py --since 2020-01-01 --output history.json
Output is a candidate list only. It cannot validate any reported score.
"""
import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen, Request
from urllib.error import HTTPError
import xml.etree.ElementTree as ET

API = 'https://export.arxiv.org/api/query'
TOPIC = ('anomaly', 'anomalies', 'defect', 'defects', 'object detection', 'object detector',
         'object detectors', 'detecting objects', 'image classification', 'image classifiers',
         'fine grained visual classification', 'fine grained visual recognition', 'classifying images')
TARGETED = ('industrial anomaly detection', 'visual anomaly detection', 'surface defect detection',
            'industrial defect detection', 'anomaly segmentation', 'mvtec', 'real-iad')
SYNTH = ('anomaly synthesis', 'synthetic anomalies', 'defect generation', 'anomaly generation',
         'synthesizing anomalies', 'defect synthesis', 'synthetic defects', 'pseudo anomalies',
         'defect image generation', 'defective image generation', 'lesion synthesis',
         'synthetic lesions', 'tumor synthesis', 'lesion generation', 'synthetic tumors',
         'lesion insertion', 'tumor generation', 'pathology synthesis')
NAMED = ('CutPaste', 'DRAEM', 'Natural Synthetic Anomalies', 'AnomalyDiffusion', 'AnoStyler',
         'DefectGAN', 'DFMGAN', 'SimpleNet', 'GLASS', 'Anomaly Anything', 'pseudo anomaly', 'feature level anomaly synthesis',
         'defect image synthesis', 'anomalous image generation', 'generating defects',
         'simulated anomalies', 'generating anomalies', 'lesion simulation', 'synthetic pathology')
VISUAL = re.compile(r'\b(?:imag\w*|visual|vision|video|camera|segmentation|pixel\w*|rgb|mri|ct scans?|'
                    r'ultrasound|x ray|histopatholog\w*|dermoscop\w*|fundus|scan\w*|radiograph\w*|'
                    r'industrial inspection|surface defect\w*|mvtec\w*|visa dataset|point clouds?|3d anomaly|'
                    r'real iad|btad|detection and localization)\b')
NEGATIVE = re.compile(r'\b(?:network intrusion|anomaly detection in (?:network|logs?)|'
                      r'time series|malware|acoustic anomaly|financial fraud|cybersecurity|'
                      r'log anomaly|graph anomaly|source code|software defect\w*|'
                      r'system logs?|hyperspectral anomaly detection|gravitational wave\w*)\b')
TARGET = re.compile(r'\b(?:industrial|manufacturing|surface|textures?|visual inspection|'
                    r'product\w*|manufactured|inspection|fabric|steel|mvtec\w*|visa dataset|btad|'
                    r'real iad|mpdd|production line|wafer|defects?|medical|clinical|patients?|'
                    r'lesions?|tumou?rs?|brain|patholog\w*|mri|ct scans?|ultrasound|x ray|'
                    r'radiograph\w*|histopatholog\w*|normal images?|anomaly (?:generation|synthesis))\b')
GENERATE = re.compile(
    r'\b(?:synthetic|artificial|synthesized|synthesised|pseudo|simulated|generat(?:e|es|ing)|'
    r'synthesi[sz](?:e|es|ing)|simulat(?:e|es|ing)|inject(?:ing|s)?|inserting|synthesis of|'
    r'generation of|simulation of|augmentation with) (?:\w+ ){0,4}'
    r'(?:anomal(?:y|ies)|anomalous (?:images?|features?|samples?|patterns?|regions?)|'
    r'defects?|defective (?:images?|samples?|objects?)|lesions?|tumou?rs?|pathologies|scratches|dents)\b'
    r'(?! (?:heatmaps?|scores?|maps?|labels?|detectors?|prediction|detection method)\b)|'
    r'\b(?:anomal(?:y|ies|ous)|defects?|defective|lesion|tumou?r|pathology)'
    r'(?: (?:image|region|feature|pattern|mask|sample|data|patch|volume)s?)? '
    r'(?:synthesis|synthesi[sz]er|generation|generator|injection|simulation|insertion|synthesi[sz]ing)\b|'
    r'\b(?:synthetic|simulated|synthesi[sz]ed|pseudo|generating|generated) (?:pseudo )?'
    r'(?:anomalous|abnormal|defective) (?:data|training data|patterns?|regions?|patches?|images?|samples?|features?)\b|'
    r'\b(?:anomaly|defect) (?:image )?augmentation (?:via|with|using|by) (?:a |conditional )?(?:diffusion|gan)\b')
NOT_GENERATION = re.compile(
    r'^ (?:free|knowledge|aware|heat ?maps?|scores?|annotation\w*|label\w*|'
    r'predictions?|localizations?|segmentations?|priors?|prompts?|masks?|maps?|guides?|'
    r'captions?|description\w*|explanations?|reports?|boxes|recognition|relevant|related|'
    r'saliency|reconstructions?|texts?|reason\w*|representation\w*|responses?|categories|'
    r'supervision|regions? priors?|detection results?)\b')


def synthesis_evidence(text):
    for match in GENERATE.finditer(text):
        phrase=match.group()
        before=text[max(0,match.start()-75):match.start()]
        after=text[match.end():match.end()+55]
        if NOT_GENERATION.search(after):
            continue
        if re.search(r'\b(?:mask|maps?|heatmaps?|prompt|audio|label\w*|scores?|prior|knowledge|'
                     r'forecasting|healthy|anomaly free|reconstructions?|normal anomaly)\b',phrase):
            continue
        if re.search(r'\b(?:without|avoiding|unlike|eliminating the need for|no need for|does not|'
                     r'free from|instead of|rather than|avoids?) (?:\w+ ){0,8}$',before):
            continue
        if re.search(r'\binject\w*\b',phrase) and re.search(r'^ (?:features?|information|tokens?) (?:into|to)',after):
            continue
        return True
    return False


KNOWN = {
    'paste':r'\b(?:cut ?paste|draem|dræm|natural synthetic anomalies|perlin noise|poisson blending|'
            r'copy paste|cut and paste|patch pasting|hand crafted anomalies|foreign patch interpolation)\b',
    'feature':r'\b(?:feature (?:level|space) (?:anomaly |defect )?(?:synthesis|generation|perturbation|noise)|'
              r'(?:synthetic|pseudo|anomalous|perturbed) (?:anomaly |abnormal |anomalous )?features?|'
              r'feature perturbation|(?:super)?simplenet|global and local anomaly co synthesis|'
              r'(?:synthetic|artificial) feature level anomalies|anomaly feature generator|'
              r'feature level (?:synthetic|artificial|pseudo) anomaly|feature block paste|'
              r'gradient ascent for industrial anomaly detection)\b',
    'gan':r'\b(?:gan|gans|generative adversarial|sdgan|defectgan|dfmgan|stylegan\w*|cyclegan|algan|sigan)\b',
    'diffusion':r'\b(?:diffusion|ddpm|ddim|anomalydiffusion|anostyler|anomaly anything|latent diffusion|'
                r'stable diffusion|diffusion based)\b'
}
SPECIFIC = re.compile(r'\b(?:cutpaste|draem|dræm|natural synthetic anomalies|anomalydiffusion|'
                      r'anostyler|defectgan|dfmgan|anomaly anything|global and local anomaly co synthesis)\b')
DOMAIN_OD = re.compile(r'\b(?:objects? (?:detection|detectors?)|detecting (?:\w+ ){0,3}objects|'
                       r'detection of (?:\w+ ){0,3}objects)\b')
DOMAIN_CLS = re.compile(r'\b(?:images? (?:classification|classifiers?)|fine grained (?:visual|image) '
                        r'(?:classification|recognition)|classif(?:ication of|ying) (?:\w+ ){0,3}images)\b')
DOMAIN_AD = re.compile(r'\b(?:(?:anomal(?:y|ies)|defect\w*) (?:\w+ ){0,2}(?:detection|locali[sz]ation|'
                       r'segmentation|inspection|recognition)|(?:detecting|detect|locali[sz]ing|segmenting|'
                       r'detection of) (?:\w+ ){0,3}(?:anomalies|defects))\b')


def normalize(text):
    return ' '.join(re.sub(r'[\W_]+', ' ', text.lower()).split())


def classify(title, abstract):
    t, a = normalize(title), normalize(abstract)
    both = t + ' ' + a
    if NEGATIVE.search(t) or re.search(r'\b(?:a survey|a review|a comprehensive review|a systematic review|a taxonomy)\b',t):
        return [], []
    topics = []
    routes = []
    if VISUAL.search(both) and (DOMAIN_AD.search(t) or
        (DOMAIN_AD.search(a[:500]) and TARGET.search(both) and
         re.search(r'\b(?:inspection|anomal\w*|defects?|industrial|mvtec|outlier\w*)\b',t))):
        topics.append('AD')
    if DOMAIN_OD.search(t):
        topics.append('OD')
    if DOMAIN_CLS.search(t):
        topics.append('CLS')
    if VISUAL.search(both) and TARGET.search(both) and (
        synthesis_evidence(t) or synthesis_evidence(a) or SPECIFIC.search(t) or
        re.search(r'\b(?:supersimplenet|feature manipulation for few shot defect|defect augmentation|'
                  r'film defect synthesis|image generation (?:method )?for (?:industrial anomaly|solar cell defect)|'
                  r'enhancing glass defect detection with diffusion|anomaly understanding segmentation and generation)\b', t) or
        ('AD' in topics and re.search(r'\b(?:injecting noise|adding noise|perturb\w* (?:normal )?features|'
                                       r'feature (?:space )?perturbation|perlin noise|cutpaste|'
                                       r'patch blending|poisson blending)\b',both))
    ):
        topics.append('AS')
        routes = [k for k,rx in KNOWN.items() if re.search(rx,both)] or ['other']
    return topics,routes


def combine(field, terms):
    return '(' + ' OR '.join(f'{field}:"{word}"' for word in terms) + ')'


def plans(first, last):
    recent = max(first, last-timedelta(days=13))
    cats = '(cat:cs.CV OR cat:eess.IV OR cat:cs.LG OR cat:q-bio.QM)'
    topics = '(cat:cs.CV OR cat:eess.IV) AND ' + combine('ti', TOPIC)
    yield recent,last,topics
    for terms in [SYNTH,NAMED]:
        yield first,last,cats+' AND '+combine('abs', terms)
    end=last
    while end>=first:
        start=max(first,date(end.year,1,1))
        yield start,end,cats+' AND '+combine('abs', TARGETED)
        if start<recent:
            yield start,min(end,recent-timedelta(days=1)),topics
        end=start-timedelta(days=1)


def parse(feed, start, end):
    rows=[]
    entries=feed.findall('{*}entry')
    for e in entries:
        if (e.findtext('{*}title') or '').lower()=='error':
            raise ValueError('arXiv rejected search parameters')
        ref = re.fullmatch(r'https?://arxiv.org/abs/(\d{4}\.\d{4,5})(?:v\d+)?',e.findtext('{*}id',''))
        if not ref:
            continue
        day = e.findtext('{*}published','')[:10]
        if not start.isoformat()<=day<=end.isoformat():
            continue
        if 'withdrawn' in (e.findtext('{*}comment','')+' '+e.findtext('{*}summary','')).lower():
            continue
        title=' '.join(e.findtext('{*}title','').split())
        authors=[' '.join(a.findtext('{*}name','').split()) for a in e.findall('{*}author')]
        domains,routes=classify(title,e.findtext('{*}summary',''))
        if domains and title and any(authors):
            rows.append(dict(title=title,date=day,url='https://arxiv.org/abs/'+ref[1],
                             authors=authors,venue='arXiv',source='arXiv',domains=domains,routes=routes))
    return rows,len(entries),int(feed.findtext('{*}totalResults',str(len(entries))))


class Client:
    def __init__(self,cache=None):
        self.ready=0
        self.cache=cache

    def get(self, query, offset):
        url = API+'?'+urlencode(dict(search_query=query,sortBy='submittedDate',sortOrder='descending',
                                     max_results=500,start=offset))
        if self.cache:
            f=self.cache/(hashlib.sha256(url.encode()).hexdigest()+'.xml')
            if f.exists():
                return ET.fromstring(f.read_bytes())
        for attempt in range(3):
            time.sleep(max(0,self.ready-time.monotonic()))
            try:
                req=Request(url,headers={'User-Agent':'NTUT-IVI-JournalResearch/1.0'})
                with urlopen(req,timeout=35) as reply:
                    raw=reply.read(16*1024*1024)
                doc=ET.fromstring(raw)
                if self.cache:
                    self.cache.mkdir(parents=True,exist_ok=True)
                    f.write_bytes(raw)
                return doc
            except (OSError,ET.ParseError) as exc:
                if attempt==2 or (isinstance(exc,HTTPError) and exc.code<500 and exc.code!=429):
                    raise
                wait=5*(attempt+1)
                if isinstance(exc,HTTPError):
                    delay=exc.headers.get('Retry-After','')
                    if delay.isdigit():
                        wait=max(wait,int(delay))
                time.sleep(wait)
            finally:
                self.ready=time.monotonic()+3.2


def write(path, rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    stage=path.with_suffix(path.suffix+'.tmp')
    payload=sorted(rows.values(),key=lambda r:(r['date'],r['url']),reverse=True)
    stage.write_text(json.dumps(payload,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    os.replace(stage,path)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--days',type=int,default=14)
    group.add_argument('--since',type=date.fromisoformat)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--cache',type=Path,help='Optional local cache for resuming a historical scrape.')
    parser.add_argument('--checkpoint',action='store_true',help='Write successful partial pages during a long search.')
    args=parser.parse_args()
    if args.days<=0:
        parser.error('--days must be positive')
    end=datetime.now(timezone.utc).date()
    first=args.since or end-timedelta(days=args.days-1)
    if first>end:
        parser.error('future --since')
    client=Client(args.cache)
    rows={}
    failures=0
    for n,(a,b,q) in enumerate(plans(first,end),1):
        q=f'{q} AND submittedDate:[{a:%Y%m%d}0000 TO {b:%Y%m%d}2359]'
        offset=0
        while offset<30000:
            try:
                selected,received,total=parse(client.get(q,offset),a,b)
                if received==0 and offset<total:
                    raise ValueError('prematurely empty page')
            except (OSError,ValueError,ET.ParseError) as exc:
                print(f'arXiv search {n} at {offset} failed: {str(exc)[:135]}',file=sys.stderr,flush=True)
                failures+=1
                break
            rows.update({x['url']:x for x in selected})
            offset+=received
            print(f'{n}: {a}..{b} {offset}/{total} candidates, {len(rows)} retained',flush=True)
            if args.checkpoint:
                write(args.output,rows)
            if offset>=total:
                break
    if failures:
        print(f'{failures} searches incomplete',file=sys.stderr)
        return 1
    write(args.output,rows)
    return 0


if __name__=='__main__':
    sys.exit(main())
