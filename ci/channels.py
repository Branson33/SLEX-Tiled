"""Read pinned SLEX sources and publish independent, tested Windows tracks."""
from pathlib import Path
import argparse, base64, copy, hashlib, json, os, re, subprocess, sys
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Source'))
import upstream
from sourcezip import ensure, digest

ID=re.compile('[0-9]{8}-[0-9]{6}-[0-9a-f]{8}-[0-9a-f]{6}')
SHA=re.compile('[a-f0-9]{40}')
TAG=re.compile('[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}')
ASSETS=['SLEX-Game.zip','SLEX-Tiled-Windows-x64.zip','SLEX-Source.zip']
TRACKS=('official','experimental')
BASE='13efc660e71721074e77677bb09cd9dacef52611'

def blank():
    return dict(schema=1,epoch=0,stable=None,candidate=None,experimental=None,withdrawn=[],builds={},promotions=[])

def track_of(build):
    # The 1.2 catalog predates separate sources. It only built master.
    return build.get('track','experimental')

def eligible(build):
    return (track_of(build)=='official' and build.get('missing')==0 and build.get('review')==0)

def validate(s):
    ensure(s['schema']==1 and type(s['epoch']) is int and s['epoch']>=0,'Invalid catalog schema')
    for k,v in s['builds'].items():
        ensure(ID.fullmatch(k) and SHA.fullmatch(v['revision']) and SHA.fullmatch(v['port']) and
               k.split('-')[2]==v['revision'][:8] and
               re.fullmatch('[a-f0-9]{64}',v['sha256']) and type(v['bytes']) is int and 1<=v['bytes']<=256*1024**2 and
               type(v['subject']) is str and len(v['subject'])<=200,'Invalid build')
        if 'track' in v:
            ensure(v['track'] in TRACKS and
                   (TAG.fullmatch(v['upstream_tag']) if v['track']=='official' else v['upstream_tag']=='') and
                   all(type(v[a]) is int and v[a]>=0 for a in ('missing','review')),'Invalid track or quality report')
    for k in s['withdrawn']+s['promotions']:
        ensure(k in s['builds'],'Unknown release in history')
    for channel in ('stable','candidate','experimental'):
        k=s.get(channel)
        if k is None:continue
        ensure(k in s['builds'] and k not in s['withdrawn'],'Unsafe channel target')
        v=s['builds'][k]
        ensure(track_of(v)==('experimental' if channel=='experimental' else 'official'),'Wrong source for channel')
        if channel=='stable':
            ensure(eligible(v) and k in s['promotions'],'Unapproved Stable selection')
        if channel=='candidate':
            ensure(k not in s['promotions'],'Candidate already approved')
    ensure(len(encode(s))<990000,'Catalog size limit. Archive older build records before publishing.')
    return s

def encode(s):
    return (json.dumps(s,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode()

def latest(s,track,exclude=()):
    return max((k for k,v in s['builds'].items() if track_of(v)==track and k not in exclude),default=None)

def check_tag(index,tag,revision):
    for v in index['builds'].values():
        if v.get('upstream_tag')==tag:
            ensure(v['revision']==revision,'A previously published upstream tag moved. Review the source before proceeding.')

def change(old,op,key,entry=None):
    s=copy.deepcopy(validate(old))
    s.setdefault('candidate',None)
    ensure(ID.fullmatch(key or ''),'Enter the exact build ID')
    builds=s['builds']
    if op=='publish':
        ensure(key not in builds,'Cannot overwrite a release')
        if entry['track']=='official':
            check_tag(s,entry['upstream_tag'],entry['revision'])
            s['candidate']=key
        else:
            s['experimental']=key
        builds[key]=entry
    else:
        ensure(key in builds and key not in s['withdrawn'],'Build missing or already withdrawn')
        if op=='promote':
            ensure(eligible(builds[key]),'Stable requires a tested official release with complete artwork and no pending reviews.')
            ensure(s['stable']!=key,'Already Stable')
            s['stable']=key
            s['promotions'].append(key)
            if s['candidate']==key:s['candidate']=None
        elif op=='withdraw':
            s['withdrawn'].append(key)
            if s['stable']==key:
                s['stable']=next((k for k in reversed(s['promotions']) if k not in s['withdrawn'] and eligible(builds[k])),None)
            if s['experimental']==key:
                s['experimental']=latest(s,'experimental',s['withdrawn'])
            if s['candidate']==key:
                s['candidate']=None
        else:raise ValueError('Unknown action')
    s['epoch']+=1
    return validate(s)

def repo():
    r=os.environ['GITHUB_REPOSITORY']
    ensure(re.fullmatch(r'[A-Za-z0-9-]+/SLEX-Tiled',r,re.I),'Use an independent SLEX-Tiled repository')
    return r
def call(path,body=None,method=None,missing=False):
    cmd=['gh','api','repos/'+repo()+'/'+path]
    if body is not None:cmd+=['--method',method or 'POST','--input','-']
    proc=subprocess.run(cmd,input=json.dumps(body).encode() if body is not None else None,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if proc.returncode:
        if missing and b'HTTP 404' in proc.stderr:return None
        raise ValueError('GitHub API failed for '+path+' '+proc.stderr.decode(errors='replace')[:300])
    return json.loads(proc.stdout)
def get():
    # Never silently discard a valid channel history on a transient Contents API error.
    ref=call('git/ref/heads/channels',missing=True)
    if ref is None:return blank(),None
    head=ref['object']['sha']
    blob=call('contents/channels.json?ref='+head)
    ensure(blob['encoding']=='base64','Channel metadata is too large')
    return validate(json.loads(base64.b64decode(blob['content']))),head
def save(index,previous,op,key):
    # The channels branch contains one file and no source or active workflows.
    tree=call('git/trees',{'tree':[dict(path='channels.json',mode='100644',type='blob',content=encode(index).decode())]})
    commit=call('git/commits',dict(tree=tree['sha'],parents=[previous] if previous else [],message=op+' '+key))
    if previous:call('git/refs/heads/channels',dict(sha=commit['sha'],force=False),'PATCH')
    else:call('git/refs',dict(ref='refs/heads/channels',sha=commit['sha']))
    print('Published channel metadata at',commit['sha'])
def output(**kw):
    with open(os.environ['GITHUB_OUTPUT'],'a') as dst:
        for k,v in kw.items():
            ensure(re.fullmatch(r'[A-Za-z0-9._-]+',v),'Unsafe runner output')
            print(k+'='+v,file=dst)

def official(tag=''):
    """Resolve an actual published upstream release and peel annotated tags."""
    ensure(not tag or TAG.fullmatch(tag),'Invalid official release tag')
    endpoint='/releases/tags/'+tag if tag else '/releases/latest'
    release=upstream._metadata(upstream.PREFIX+endpoint)
    actual=release.get('tag_name','')
    ensure(TAG.fullmatch(actual) and (not tag or tag==actual) and release.get('draft') is False and
           release.get('prerelease') is False and release.get('published_at'),'Expected an official published upstream release')
    obj=upstream._metadata(upstream.PREFIX+'/git/ref/tags/'+actual)['object']
    for _ in range(5):
        ensure(SHA.fullmatch(obj['sha']),'Invalid tag object')
        if obj['type']=='commit':return actual,obj['sha']
        ensure(obj['type']=='tag','Unexpected release target')
        obj=upstream._metadata(upstream.PREFIX+'/git/tags/'+obj['sha'])['object']
    raise ValueError('Too many nested tags')

def same_game(old,port):
    # A launcher-only correction must not move players into a new save folder.
    # Compare the committed game inputs against the last build on THIS track.
    if old==port:return True
    if not old or not SHA.fullmatch(old) or not SHA.fullmatch(port):return False
    diff=subprocess.run(['git','diff','--quiet','--no-ext-diff',old,port,'--',
                         'Source','ci/compile.sh','ci/fetch.py',
                         ':(exclude)Source/launcher.c',':(exclude)Source/test_launcher.py',
                         ':(exclude)Source/tiles/qa/test_actions.py',
                         ':(exclude)Source/tiles/qa/extrasheet.inc',
                         ':(exclude)Source/tiles/qa/raster.py'],
                         cwd=ROOT)
    ensure(diff.returncode in (0,1),'Cannot compare game sources. Check out full history before planning.')
    return diff.returncode==0

def plan(index,force=False,track='experimental',tag=''):
    ensure(track in TRACKS,'Unknown track')
    port=os.environ['GITHUB_SHA']
    ensure(SHA.fullmatch(port),'Missing port revision')
    key=latest(index,track)
    last=index['builds'].get(key,{})
    if track=='official':
        tag,sha=official(tag)
        check_tag(index,tag,sha)
        # A one-off build of an older release must not cause a subsequent
        # automatic poll to rebuild the current official release.
        previous=max((k for k,v in index['builds'].items()
                      if (v.get('upstream_tag'),v['revision'])==(tag,sha)),default=None)
        prior=bool(previous and not force and same_game(index['builds'][previous]['port'],port))
    else:
        ensure(not tag,'A release tag is only valid for the official source')
        ref=upstream._metadata(upstream.HEAD)
        ensure(isinstance(ref,list) and len(ref)==1,'Invalid upstream branch head')
        head=upstream._commit(ref[0])
        sha=head['sha']
        prev=last.get('revision',BASE)
        if sha!=prev:
            status,_,_=upstream._compare(prev,head,print)
            ensure(status=='ahead','Master history changed. Check the upstream commits before rebasing.')
        prior=sha==prev and not force and same_game(last.get('port'),port)
    if prior and not force:
        print('Already processed',track,tag,sha)
        if track=='official' and previous==index.get('candidate') and eligible(index['builds'][previous]):
            output(build='no',id=previous)
        else:
            output(build='no')
        return
    salt=':'.join((port,track,tag,os.environ['GITHUB_RUN_ID'],os.environ['GITHUB_RUN_ATTEMPT']))
    key=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-')+sha[:8]+'-'+hashlib.sha256(salt.encode()).hexdigest()[:6]
    print('Building',track,tag,'pinned revision',sha,'as',key)
    output(build='yes',revision=sha,id=key,tag=tag or 'master')

def quality(key,revision,port,track,tag):
    p=Path('dist/quality.json')
    ensure(p.is_file() and not p.is_symlink() and p.stat().st_size<=65536,'Missing or oversized quality report')
    report=json.loads(p.read_bytes())
    for name,value in dict(id=key,revision=revision,port=port,track=track,upstream_tag=tag).items():
        ensure(report.get(name)==value,'Unexpected quality report '+name)
    ensure(all(type(report.get(k)) is int and report[k]>=0 for k in ('missing','review')),'Missing artwork checks')
    return dict(missing=report['missing'],review=report['review'])

def publish(index,previous,key,revision,track,tag):
    ensure(SHA.fullmatch(revision) and ID.fullmatch(key) and key.split('-')[2]==revision[:8],'Mismatched publication target')
    port=os.environ['GITHUB_SHA']
    ensure(SHA.fullmatch(port),'Bad port revision')
    if track=='official':
        ensure(tag and official(tag)==(tag,revision),'Release tag changed during build')
    else:ensure(track=='experimental' and not tag,'Invalid experimental source')
    counts=quality(key,revision,port,track,tag)
    subject=upstream._commit(upstream._metadata(upstream.PREFIX+'/commits/'+revision))
    ensure(subject['sha']==revision,'Commit identity drift')
    for f in ASSETS:
        p=Path('dist')/f
        ensure(p.is_file() and not p.is_symlink() and 1<=p.stat().st_size<=256*1024**2,'Bad asset')
    hashes={name:digest(Path('dist')/name) for name in ASSETS}
    game=Path('dist')/ASSETS[0]
    new=change(index,'publish',key,dict(revision=revision,port=port,subject=subject['subject'],
        sha256=hashes[ASSETS[0]],bytes=game.stat().st_size,track=track,upstream_tag=tag,
        windows_sha256=hashes[ASSETS[1]],source_sha256=hashes[ASSETS[2]],**counts))
    label='Official candidate '+tag if track=='official' else 'Experimental'
    title='SLEX Tiled 1.3 '+label+' '+key
    notes=(title+'\n\nUpstream '+revision+'\nPort '+port+
           '\n\nMissing artwork '+str(counts['missing'])+'\nPending reviews '+str(counts['review'])+
           '\n\nFor a fresh install, download SLEX-Tiled-Windows-x64.zip and extract to a new folder.'+
           '\n\nSHA-256\n'+'\n'.join(hashes[f]+'  '+f for f in ASSETS))
    subprocess.run(['gh','release','create','tiled-'+key,'--repo',repo(),'--target',port,'--title',title,
                    '--prerelease','--notes',notes,*['dist/'+f for f in ASSETS]],check=True)
    verify_release(key,new)
    save(new,previous,'publish',key)
    print('Published',label,key,counts)

def verify_release(key,index):
    release=call('releases/tags/tiled-'+key)
    assets={v['name']:v for v in release['assets']}
    ensure(not release['draft'] and all(k in assets for k in ASSETS),'Release is incomplete')
    v=index['builds'][key]
    ensure(assets[ASSETS[0]]['size']==v['bytes'],'GitHub asset size mismatch')
    for name,field in zip(ASSETS,('sha256','windows_sha256','source_sha256')):
        ensure(field in v and assets[name].get('digest')=='sha256:'+v[field],'GitHub asset verification failed')
    return release['id']

def automatic(index,key):
    ensure(key and index.get('candidate')==key and key not in index['withdrawn'],
           'Expected the current tested official candidate')
    v=index['builds'][key]
    ensure(eligible(v),'Automatic Stable publication needs complete, reviewed artwork')
    ensure(official('')==(v['upstream_tag'],v['revision']),'Only the latest official release can advance automatically')

def main():
    a=argparse.ArgumentParser()
    a.add_argument('op',choices=['plan','publish','promote','withdraw'])
    a.add_argument('--key',default='')
    a.add_argument('--revision',default='')
    a.add_argument('--mode',default='check')
    a.add_argument('--automatic',action='store_true')
    args=a.parse_args()
    if os.environ.get('GITHUB_ACTIONS')=='true':
        upstream.CI_API_TOKEN=os.environ.get('GH_TOKEN')
    index,old=get()
    track=os.environ.get('SLEX_TRACK','experimental')
    tag=os.environ.get('SLEX_TAG','')
    if args.op=='plan':return plan(index,args.mode=='rebuild',track,tag)
    if args.op=='publish':return publish(index,old,args.key,args.revision,track,tag)
    if args.automatic:
        ensure(args.op=='promote','Automatic mode requires promotion')
        automatic(index,args.key)
    new=change(index,args.op,args.key)
    if args.op=='promote':
        v=index['builds'][args.key]
        tag=v['upstream_tag']
        ensure(official(tag)==(tag,v['revision']),'Upstream release changed. Recheck this build.')
        rid=verify_release(args.key,index)
        title='SLEX Tiled 1.3 Stable '+tag+' '+args.key
        call('releases/'+str(rid),dict(name=title,prerelease=False,make_latest='true'),'PATCH')
    save(new,old,args.op,args.key)
    if args.op=='withdraw':
        # Revoke in the catalog first. A release may be immutable.
        subprocess.run(['gh','release','delete','tiled-'+args.key,'--repo',repo(),'--yes'],check=True)
if __name__=='__main__':main()
