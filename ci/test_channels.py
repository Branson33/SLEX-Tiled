import os, unittest
from unittest.mock import patch
import channels as c
A='20261217-010000-11111111-111111'
B='20261217-010001-22222222-222222'
def record(d):
    return dict(sha256=d*64,bytes=10,port='a'*40,revision=d*40,subject='Example')
class Policy(unittest.TestCase):
    def setUp(self):
        self.first=c.change(c.blank(),'publish',A,record('1'))
        self.stable=c.change(self.first,'promote',A)
        self.second=c.change(self.stable,'publish',B,record('2'))
    def test_isolated(self):
        self.assertIsNone(self.first['stable'])
        self.assertEqual(self.second['stable'],A)
        self.assertEqual(self.second['experimental'],B)
        self.assertEqual(self.second['epoch'],3)
    def test_recall(self):
        s=c.change(c.change(self.second,'promote',B),'withdraw',B)
        self.assertEqual((s['stable'],s['experimental']),(A,A))
        self.assertRaises(ValueError,c.change,s,'promote',B)
        s=c.change(s,'withdraw',A)
        self.assertIsNone(s['stable']);self.assertIsNone(s['experimental'])
    def test_duplicate(self):
        with self.assertRaises(ValueError):c.change(self.second,'publish',A,record('3'))
        for bad in ('','../escape','--force',A+'\n'):
            self.assertRaises(ValueError,c.change,self.first,'promote',bad)
    def test_schedule(self):
        with patch.object(c.upstream,'_metadata',return_value=[{'sha':'2'*40,'commit':{'message':'ok'}}]),patch.dict(os.environ,GITHUB_SHA='a'*40),patch.object(c,'output') as emit:
            c.plan(self.second);emit.assert_called_once_with(build='no')
            c.plan(c.change(self.second,'withdraw',B));self.assertEqual(emit.call_count,2)
    def test_modified_asset(self):
        r=dict(assets=[dict(name=n,size=10,digest='sha256:'+'d'*64) for n in c.ASSETS],draft=False)
        with patch.object(c,'call',return_value=r):
            self.assertRaises(ValueError,c.verify_release,A,self.first)
    def test_bad_pointer(self):
        self.first['withdrawn']=[A]
        self.assertRaises(ValueError,c.validate,self.first)
    def test_no_state_loss(self):
        with patch.object(c,'call',side_effect=[dict(object={'sha':'4'*40}),ValueError('down')]):
            self.assertRaises(ValueError,c.get)
if __name__=='__main__':unittest.main()
