import unittest,json
from pathlib import Path
from router import clean,split,choose,wilson

class Checks(unittest.TestCase):
    def test_masks(self):
        self.assertEqual(clean('XXXX XX/03/2020 xXxxbank 453 foo@example.org https://site.test late fee'),'late fee')
    def test_time(self):
        t='the bank has charged me the very same fee twice today'
        rows=[('2023-06-01','b',t+' XXXX'),('2023-04-30','a',t),('2023-05-01','b',t+' again'),('2023-06-01','a',t+' help'),('2023-06-01','b','XX')]
        self.assertEqual(split(rows),[[(t,'a')],[(t+' again','b')],[(t+' help','a')]])
    def test_guard(self):
        self.assertGreater(choose([]),1)
        self.assertEqual(choose([dict(t=t,n=n,precision=p) for t,n,p in [(.3,250,.89),(.5,200,.90),(.6,150,.98)]]),.5)
        self.assertIsNone(wilson(0,0))
        self.assertLess(wilson(3,3)[0],.5)
    def test_report(self):
        r=json.loads(Path('metrics.json').read_text())
        self.assertEqual(r['threshold'],choose(r['validation']))
        self.assertEqual(sum(v['auto']['n'] for v in r['groups'].values()),r['selected']['n'])
        self.assertEqual(sum(e[2] for e in r['errors']),r['test'][0]['wrong'])
        self.assertEqual(sum(g['total'] for g in r['groups'].values()),r['sizes'][2])
    def test_comparison(self):
        c=json.loads(Path('comparison.json').read_text())
        m=json.loads(Path('mirror.json').read_text())
        o=json.loads(Path('metrics.json').read_text())
        self.assertEqual(m['labels'],o['labels'])
        self.assertEqual(len(o['labels']),9)
        for source,data in [('official',o),('mirror',m)]:
            self.assertEqual(c[source+'_digest'],data['digest'])
            for name,n in zip(['eligible','train','validation','test'],[data['raw'],*data['sizes']]):
                row=c['counts'][name]
                self.assertEqual(row[source],n)
                self.assertEqual(row['common']+row[source+'_only'],n)
    def test_policy_and_accuracy(self):
        r=json.loads(Path('metrics.json').read_text())
        t=r['threshold']
        self.assertEqual(t,choose(r['validation']))
        chosen=next(x.copy() for x in r['test'] if x['t']==t)
        del chosen['t']
        self.assertEqual(chosen,r['selected'])
        self.assertAlmostEqual(sum(g['hits'] for g in r['groups'].values())/r['sizes'][2],r['model']['accuracy'])
