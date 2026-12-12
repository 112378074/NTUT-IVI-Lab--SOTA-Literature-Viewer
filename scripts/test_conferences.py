"""Guard the reviewed scores, yearly conference coverage and traceable source links."""
import contextlib
import io
import hashlib
import json
from collections import Counter
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch

import conferences as cf
from test_evidence import bundle


class ConferenceTest(unittest.TestCase):
    def test_coverage(self):
        dest=cf.ROOT/'events'
        index=cf.load(dest/'index.json')
        coverage={(p['c'],str(p['y'])):p for p in index['coverage']}
        self.assertEqual(len(coverage),len(cf.YEARS)*len(cf.VENUES))
        self.assertEqual(set(index['counts']),set(cf.VENUES))
        domains, kinds = Counter(), Counter()
        for c, n in index['counts'].items():
            rows=cf.load(dest/(c+'.json'))
            self.assertEqual(len(rows),n)
            self.assertEqual(sum(bool(p['g']) for p in rows),index['tagged'].get(c,0))
            counts=Counter()
            for p in rows:
                self.assertEqual(p['c'],c)
                self.assertTrue(p['t'].strip() and p['a'].strip() and '@' not in p['a'])
                self.assertTrue(p['u'].startswith('https://') and p['i'].startswith('https://'))
                self.assertIn(p['kind'],cf.SOURCES)
                self.assertIn(str(p['y']),cf.YEARS)
                self.assertLessEqual(p['y'],cf.TODAY.year)
                if 'AS' in p['g']:
                    self.assertTrue(p['r'])
                counts[str(p['y'])]+=1
                domains.update(p['g'])
                kinds[p['kind']]+=1
            for y in cf.YEARS:
                self.assertEqual(coverage[c,y]['n'],counts[y])
        self.assertEqual(domains,index['domains'])
        self.assertEqual(kinds,index['sources'])
        self.assertEqual(sum(kinds.values()),index['total'])
        self.assertEqual(sum(index['tagged'].values()),index['topics'])

    def test_snapshot(self):
        boards=bundle('boards')
        expected=cf.load(cf.ROOT/'scripts/board_checksums.json')
        self.assertEqual(len(boards),len(expected))
        for b in boards:
            self.assertTrue(b['paper'] and b['checked'])
            self.assertRegex(b['sha256'],r'^[0-9a-f]{64}$')
            for row in b['entries']:
                self.assertIn(row['check'],('row','col','visual'))
            digest=hashlib.sha256(json.dumps(b,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            self.assertEqual(digest,expected[b['id']],b['id']+' changed. Recheck source, metric and protocol before accepting a new snapshot.')
        for key,vals in [('CIFAR-10-LT IF=100',{'LWS+mixup':76.3,'Remix+DRW':79.8,'LDAM+DRW':77.1}),
                         ('CIFAR-100-LT IF=100',{'LWS+mixup':44.2,'LDAM+DRW':42.1})]:
            rows=next(b['entries'] for b in boards if b['dataset']==key and '2104.00466' in b['url'])
            self.assertEqual({x['method']:x['value'] for x in rows if x.get('change')}, vals)

    def test_downtime_and_new_arrivals(self):
        with TemporaryDirectory() as tmp, patch.object(cf,'ROOT',Path(tmp)):
            archive=Path(tmp)/'archive'
            archive.mkdir()
            cf.write(archive/'index.json',{'counts':{y:0 for y in cf.YEARS}})
            for y in cf.YEARS:
                cf.write(archive/(y+'.json'),[])
            year=2026
            feed=Path(tmp)/'input.json'
            source=dict(c='CVPR',y=year,u='https://example.org/test',i='https://example.org/index',
                        a='Example',t='Object detection in images using a lightweight model')
            matrix=[dict(c=c,y=int(y),status='ok',note='')for c in cf.VENUES for y in cf.YEARS]
            def sync(items):
                cf.write(feed,dict(papers=items,coverage=matrix))
                with contextlib.redirect_stdout(io.StringIO()):
                    cf.build([feed])
            sync([source])
            sync([])
            self.assertEqual(cf.load(Path(tmp)/'events/CVPR.json')[0]['u'],source['u'])
            new=dict(source,u='https://example.org/next',t='Improving visual object detection by adaptive sampling')
            sync([source,new])
            sync([source,new])
            self.assertEqual(len(cf.load(archive/'2026.json')),2)
            self.assertEqual([p['url']for p in cf.load(Path(tmp)/'events/recent.json')], [new['u']])
