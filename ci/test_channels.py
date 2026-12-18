"""Offline release policy tests. No upstream credentials, publish calls or network."""
import json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import channels as c

A='20261217-010000-11111111-111111'
B='20261217-010001-22222222-222222'
C='20261217-010002-33333333-333333'
D='20261217-010003-44444444-444444'
TAG='slex-2.9.9'
ENV=dict(GITHUB_SHA='a'*40,GITHUB_RUN_ID='100',GITHUB_RUN_ATTEMPT='1',
         GITHUB_REPOSITORY='example/SLEX-Tiled')

def record(d,tag='',**overrides):
    v=dict(sha256=d*64,bytes=10,port='a'*40,revision=d*40,subject='Example',
           track='official' if tag else 'experimental',upstream_tag=tag,missing=0,review=0,
           source_sha256='b'*64,windows_sha256='c'*64)
    return dict(v,**overrides)

def release(tag=TAG):
    return dict(draft=False,prerelease=False,tag_name=tag,published_at='2026-01-01T00:00:00Z')

def master(d='2'):
    return [{'sha':d*40,'commit':{'message':'master snapshot'}}]

class Policy(unittest.TestCase):
    def setUp(self):
        self.first=c.change(c.blank(),'publish',A,record('1',TAG))
        self.stable=c.change(self.first,'promote',A)
        self.second=c.change(self.stable,'publish',B,record('2'))
        self.third=c.change(self.second,'publish',C,record('3','slex-3'))
        self.fourth=c.change(self.third,'publish',D,record('4'))

    def test_automatic_promotion(self):
        with patch.object(c,'official',return_value=('slex-3','3'*40)),patch.dict(os.environ,ENV),patch.object(c,'output') as emit:
            c.automatic(self.fourth,C)
            c.plan(self.fourth,track='official')
            emit.assert_called_once_with(build='no',id=C)
            for key in (A,B,D):
                self.assertRaises(ValueError,c.automatic,self.fourth,key)
            for op in ('promote','withdraw'):
                done=c.change(self.fourth,op,C)
                self.assertRaises(ValueError,c.automatic,done,C)
                emit.reset_mock()
                c.plan(done,track='official')
                emit.assert_called_once_with(build='no')
            for field in ('missing','review'):
                bad=c.copy.deepcopy(self.fourth)
                bad['builds'][C][field]=1
                self.assertRaises(ValueError,c.automatic,bad,C)
                emit.reset_mock()
                c.plan(bad,track='official')
                emit.assert_called_once_with(build='no')
        with patch.object(c,'official',return_value=('slex-4','4'*40)):
            self.assertRaises(ValueError,c.automatic,self.fourth,C)

    def test_isolated(self):
        self.assertEqual((self.first['candidate'],self.first['stable'],self.first['experimental']),(A,None,None))
        self.assertEqual((self.third['candidate'],self.third['stable'],self.third['experimental']),(C,A,B))
        self.assertEqual((self.second['stable'],self.second['experimental']),(A,B))
        self.assertEqual(self.second['epoch'],3)
        self.assertIsNone(self.second['candidate'])
        self.assertRaises(ValueError,c.change,self.second,'promote',B)
        self.assertRaises(ValueError,c.change,self.second,'promote',A)

    def test_recall(self):
        s=c.change(c.change(self.fourth,'promote',C),'withdraw',C)
        self.assertEqual((s['stable'],s['experimental']),(A,D))
        self.assertRaises(ValueError,c.change,s,'promote',C)
        s=c.change(s,'withdraw',D)
        self.assertEqual((s['stable'],s['experimental']),(A,B))
        s=c.change(s,'withdraw',B)
        self.assertEqual((s['stable'],s['experimental']),(A,None))
        s=c.change(s,'withdraw',A)
        self.assertIsNone(s['stable'])
        self.assertIsNone(c.change(self.third,'withdraw',C)['candidate'])

    def test_legacy_catalog(self):
        old=c.blank()
        del old['candidate']
        old['experimental']=B
        old['builds'][B]={k:v for k,v in record('2').items() if k in ('sha256','bytes','subject','revision','port')}
        out=c.change(old,'publish',A,record('1',TAG))
        self.assertEqual((out['experimental'],out['candidate']),(B,A))
        self.assertRaises(ValueError,c.change,out,'promote',B)
        self.assertEqual(out['builds'][B],old['builds'][B])

    def test_duplicate(self):
        with self.assertRaises(ValueError):c.change(self.second,'publish',A,record('1',TAG))
        for bad in ('','../escape','--force',A+'\n'):
            self.assertRaises(ValueError,c.change,self.first,'promote',bad)

    def test_review_only(self):
        for override in (dict(review=1),dict(missing=1)):
            s=c.change(self.second,'publish',C,record('3','slex-3',**override))
            self.assertRaises(ValueError,c.change,s,'promote',C)
            self.assertEqual(s['stable'],A)
        for v in (-1,1.2,True,'0'):
            self.assertRaises(ValueError,c.change,self.second,'publish',C,record('3','slex-3',review=v))

    def test_schedule(self):
        # The most recent build was official. Master still compares against B.
        with patch.object(c.upstream,'_metadata',return_value=master()),patch.dict(os.environ,ENV),patch.object(c,'output') as emit:
            c.plan(self.third)
            emit.assert_called_once_with(build='no')
            c.plan(c.change(self.third,'withdraw',B))
            self.assertEqual(emit.call_count,2)
            c.plan(self.third,force=True)
            self.assertEqual(emit.call_args.kwargs['build'],'yes')

    def test_launcher_does_not_rotate_saves(self):
        with patch.dict(os.environ,dict(ENV,GITHUB_SHA='b'*40)),patch.object(c,'official',return_value=(TAG,'1'*40)),patch.object(c.upstream,'_metadata',return_value=master()),patch.object(c,'output') as emit,patch.object(c.subprocess,'run') as git:
            for track in ('official','experimental'):
                git.return_value.returncode=0
                c.plan(self.second,track=track)
                self.assertEqual(emit.call_args.kwargs,dict(build='no'))
                git.return_value.returncode=1
                c.plan(self.second,track=track)
                self.assertEqual(emit.call_args.kwargs['build'],'yes')
                git.return_value.returncode=128
                self.assertRaises(ValueError,c.plan,self.second,track=track)
                c.plan(self.second,force=True,track=track)
                self.assertEqual(emit.call_args.kwargs['build'],'yes')

    def test_master_lineage(self):
        with patch.object(c.upstream,'_metadata',return_value=master('4')),patch.object(c.upstream,'_compare',return_value=('behind',[],0)) as compare,patch.dict(os.environ,ENV):
            self.assertRaises(ValueError,c.plan,self.third)
            self.assertEqual(compare.call_args.args[0],'2'*40)
            compare.return_value=('ahead',[],1)
            with patch.object(c,'output') as emit:
                c.plan(self.third)
                self.assertEqual(emit.call_args.kwargs['revision'],'4'*40)

    def test_official_lineage_and_unchanged(self):
        with patch.object(c,'official',return_value=(TAG,'1'*40)),patch.object(c.upstream,'_compare',side_effect=AssertionError),patch.dict(os.environ,ENV),patch.object(c,'output') as emit:
            c.plan(self.fourth,track='official')
            emit.assert_called_once_with(build='no')
            c.plan(c.blank(),track='official')
            self.assertEqual(emit.call_args.kwargs['tag'],TAG)

    def test_moved_release(self):
        with patch.object(c,'official',return_value=(TAG,'3'*40)),patch.dict(os.environ,ENV):
            self.assertRaises(ValueError,c.plan,self.first,True,'official')
            self.assertRaises(ValueError,c.change,self.first,'publish',C,record('3',TAG))

    def test_found_release(self):
        commit={'object':dict(type='commit',sha='1'*40)}
        annotated={'object':dict(type='tag',sha='2'*40)}
        for tag,source in [('',[release(),commit]),(TAG,[release(),annotated,commit])]:
            with patch.object(c.upstream,'_metadata',side_effect=source) as api:
                self.assertEqual(c.official(tag),(TAG,'1'*40))
                expected='/releases/tags/'+tag if tag else '/releases/latest'
                self.assertTrue(api.call_args_list[0].args[0].endswith(expected))

    def test_bad_tags(self):
        for tag in ('../escape','-bad','tag?','a\nb','../../',''):
            if tag:self.assertRaises(ValueError,c.official,tag)
        for value in (dict(draft=True),dict(prerelease=True),dict(tag_name='other'),dict(published_at=None)):
            with patch.object(c.upstream,'_metadata',return_value=dict(release(),**value)):
                self.assertRaises(ValueError,c.official,TAG)

    def test_modified_asset(self):
        for bad in c.ASSETS:
            hashes=('1'*64,'c'*64,'b'*64)
            r=dict(id=1,assets=[dict(name=n,size=10,digest='sha256:'+h) for n,h in zip(c.ASSETS,hashes)],draft=False)
            with patch.object(c,'call',return_value=r):
                self.assertEqual(c.verify_release(A,self.first),1)
                next(row for row in r['assets'] if row['name']==bad)['digest']='sha256:'+'d'*64
                self.assertRaises(ValueError,c.verify_release,A,self.first)

    def test_bad_pointer(self):
        for key in ('candidate','stable'):
            self.assertRaises(ValueError,c.validate,dict(self.second,**{key:B}))
        self.assertRaises(ValueError,c.validate,dict(self.second,experimental=A))
        self.assertRaises(ValueError,c.validate,dict(self.first,stable=A))
        self.assertRaises(ValueError,c.validate,dict(self.first,withdrawn=[A]))

    def test_no_state_loss(self):
        with patch.object(c,'call',side_effect=[dict(object={'sha':'4'*40}),ValueError('down')]):
            self.assertRaises(ValueError,c.get)

    def test_publish_checks_metadata_first(self):
        with tempfile.TemporaryDirectory() as temp,patch.dict(os.environ,ENV),patch.object(c,'official',return_value=(TAG,'1'*40)),patch.object(c.upstream,'_metadata',return_value=master('1')[0]),patch.object(c.subprocess,'run') as gh,patch.object(c,'save') as save,patch.object(c,'verify_release') as verify:
            old=os.getcwd()
            try:
                os.chdir(temp)
                Path('dist').mkdir()
                for name in c.ASSETS:(Path('dist')/name).write_bytes(b'archive')
                q=dict(id=A,revision='1'*40,port='a'*40,track='official',upstream_tag=TAG,missing=0,review=0)
                def publish():
                    c.publish(c.blank(),None,A,'1'*40,'official',TAG)
                report=Path('dist/quality.json')
                for k in q:
                    report.write_text(json.dumps(dict(q,**{k:None})))
                    self.assertRaises(ValueError,publish)
                gh.assert_not_called()
                report.write_text(json.dumps(q))
                verify.side_effect=ValueError
                self.assertRaises(ValueError,publish)
                save.assert_not_called()
                verify.side_effect=None
                publish()
                index=save.call_args.args[0]
                self.assertEqual(index['candidate'],A)
                self.assertIsNone(index['stable'])
                self.assertIsNone(index['experimental'])
                self.assertIn('--prerelease',gh.call_args.args[0])
            finally:os.chdir(old)

if __name__=='__main__':unittest.main()
