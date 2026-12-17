"""Trusted release controller. No checkout of upstream code or execution of its binaries."""
from pathlib import Path
import argparse, base64, copy, hashlib, json, os, re, subprocess, sys
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Source'))
import upstream
from sourcezip import ensure, digest
ID=re.compile('[0-9]{8}-[0-9]{6}-[0-9a-f]{8}-[0-9a-f]{6}')
SHA=re.compile('[a-f0-9]{40}')
ASSETS=['SLEX-Game.zip','SLEX-Tiled-Windows-x64.zip','SLEX-Source.zip']
def blank():
    return dict(schema=1,epoch=0,stable=None,experimental=None,withdrawn=[],builds={},promotions=[])
def validate(s):
    ensure(s['schema']==1 and type(s['epoch']) is int and s['epoch']>=0,'Invalid catalog schema')
    for k,v in s['builds'].items():
        ensure(ID.fullmatch(k) and SHA.fullmatch(v['revision']) and SHA.fullmatch(v['port']) and
               re.fullmatch('[a-f0-9]{64}',v['sha256']) and type(v['bytes']) is int and 1<=v['bytes']<=256*1024**2 and
               type(v['subject']) is str and len(v['subject'])<=200,'Invalid build')
    for k in s['withdrawn']+s['promotions']:ensure(k in s['builds'],'Unknown release in history')
    for channel in ('stable','experimental'):
        k=s[channel]
        ensure(k is None or (k in s['builds'] and k not in s['withdrawn']),'Unsafe channel target')
    ensure(len(encode(s))<990000,'Catalog size limit. Archive older build records before publishing.')
    return s
def encode(s):
    return (json.dumps(s,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode()
def change(old,op,key,entry=None):
    s=copy.deepcopy(validate(old))
    ensure(ID.fullmatch(key or ''),'Enter the exact build ID')
    builds=s['builds']
    if op=='publish':
        ensure(key not in builds,'Cannot overwrite a release')
        builds[key]=entry
        s['experimental']=key
    else:
        ensure(key in builds and key not in s['withdrawn'],'Build missing or already withdrawn')
        if op=='promote':
            s['stable']=key
            s['promotions'].append(key)
        elif op=='withdraw':
            s['withdrawn'].append(key)
            if s['stable']==key:
                s['stable']=next((k for k in reversed(s['promotions']) if k not in s['withdrawn']),None)
            if s['experimental']==key:
                s['experimental']=s['stable'] or next((k for k in sorted(builds,reverse=True) if k not in s['withdrawn']),None)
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
            ensure(re.fullmatch(r'[A-Za-z0-9_-]+',v),'Unsafe runner output')
            print(k+'='+v,file=dst)
def plan(index,force=False):
    ref=upstream._metadata(upstream.HEAD)
    ensure(isinstance(ref,list) and len(ref)==1,'Invalid upstream branch head')
    head=upstream._commit(ref[0]);sha=head['sha']
    port=os.environ['GITHUB_SHA']
    ensure(SHA.fullmatch(port),'Missing port revision')
    latest=max(index['builds'],default=None)
    if latest and not force:
        item=index['builds'][latest]
        if (item['revision'],item['port'])==(sha,port):
            print('Already processed this upstream and port revision.');output(build='no');return
    prev=index['builds'][latest]['revision'] if latest else '13efc660e71721074e77677bb09cd9dacef52611'
    if sha!=prev:
        status,_,_=upstream._compare(prev,head,print)
        ensure(status=='ahead','Upstream history changed. Review before rebasing.')
    # A rerun must not replace the assets of an installed version.
    salt=os.environ['GITHUB_RUN_ID']+'-'+os.environ['GITHUB_RUN_ATTEMPT']
    key=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-')+sha[:8]+'-'+hashlib.sha256((port+salt).encode()).hexdigest()[:6]
    print('Building pinned revision',sha,'as',key)
    output(build='yes',revision=sha,id=key)
def publish(index,previous,key,revision):
    ensure(SHA.fullmatch(revision) and ID.fullmatch(key) and key.split('-')[2]==revision[:8],'Mismatched publication target')
    port=os.environ['GITHUB_SHA']
    ensure(SHA.fullmatch(port),'Bad port revision')
    subject=upstream._commit(upstream._metadata(upstream.PREFIX+'/commits/'+revision))
    ensure(subject['sha']==revision,'Commit identity drift')
    tag='tiled-'+key
    for f in ASSETS:
        p=Path('dist')/f
        ensure(p.is_file() and not p.is_symlink() and 1<=p.stat().st_size<=256*1024**2,'Bad asset')
    game=Path('dist')/ASSETS[0]
    new=change(index,'publish',key,dict(revision=revision,port=port,subject=subject['subject'],sha256=digest(game),bytes=game.stat().st_size))
    # Only trusted code executes in this write job. Payloads are handled as opaque files.
    notes='SLEX Tiled 1.2 build '+key+'\n\nUpstream '+revision+'\nPort '+port+'\n\nSHA-256\n'+'\n'.join(digest(Path('dist')/f)+'  '+f for f in ASSETS)
    subprocess.run(['gh','release','create',tag,'--repo',repo(),'--target',port,'--title','SLEX Tiled 1.2 '+key,'--prerelease','--notes',notes,*['dist/'+f for f in ASSETS]],check=True)
    verify_release(key,new)
    save(new,previous,'publish',key)
def verify_release(key,index):
    release=call('releases/tags/tiled-'+key)
    assets={v['name']:v for v in release['assets']}
    ensure(not release['draft'] and all(k in assets for k in ASSETS),'Release is incomplete')
    a=assets[ASSETS[0]];v=index['builds'][key]
    ensure(a['size']==v['bytes'] and a.get('digest')=='sha256:'+v['sha256'],'GitHub asset verification failed')
    return release['id']
def main():
    a=argparse.ArgumentParser();a.add_argument('op',choices=['plan','publish','promote','withdraw'])
    a.add_argument('--key',default='');a.add_argument('--revision',default='');a.add_argument('--mode',default='check')
    args=a.parse_args()
    index,old=get()
    if args.op=='plan':return plan(index,args.mode=='rebuild')
    if args.op=='publish':return publish(index,old,args.key,args.revision)
    new=change(index,args.op,args.key)
    if args.op=='promote':
        rid=verify_release(args.key,index)
        call('releases/'+str(rid),dict(prerelease=False,make_latest='true'),'PATCH')
    save(new,old,args.op,args.key)
    if args.op=='withdraw':
        # Revoke in the catalog first. An immutable release may not permit deletion.
        subprocess.run(['gh','release','delete','tiled-'+args.key,'--repo',repo(),'--yes'],check=True)
if __name__=='__main__':main()
