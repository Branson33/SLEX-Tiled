"""Prepare complete and update-only distributions after QA. Never publish from here."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path
from channels import ROOT, SHA, ID, digest, ensure
from sourcezip import scan, BUNDLED, delta
import report


def member(z,file,name):
    ensure(not file.is_symlink() and file.is_file(),'Expected regular file '+name)
    z.write(file,name,compress_type=zipfile.ZIP_STORED if file.suffix in ('.zip','.png','.gz') else zipfile.ZIP_DEFLATED)


def package(stage,source,out,key,revision,port,repo):
    ensure(ID.fullmatch(key) and SHA.fullmatch(revision) and SHA.fullmatch(port),'Invalid build labels')
    ensure(re.fullmatch(r'[A-Za-z0-9-]+/SLEX-Tiled',repo,re.I),'Unexpected repository')
    repo=repo.split('/')[0]+'/SLEX-Tiled'
    src=ROOT/'Source'
    raw=json.loads((stage/'upstream.json').read_text())
    ensure(raw==scan(source) and raw['revision']==revision and key.split('-')[2]==revision[:8],'Source mismatch')
    game=stage/'SLEX'
    ensure((game/'save').is_dir() and not list((game/'save').iterdir()),'Saves present')
    details=dict(id=key,revision=revision,parent='1.1 artwork baseline',tree=raw['tree'],port=port,
                 tag=(stage/'storage-tag').read_text().strip() or '51')
    track=os.environ.get('SLEX_TRACK','experimental')
    tag=os.environ.get('SLEX_TAG','')
    ensure((track=='official' and re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}',tag)) or
           (track=='experimental' and not tag),'Invalid release source')
    channel='stable' if track=='official' else 'experimental'
    (game/'Channel.txt').write_text(channel+'\n',encoding='ascii')
    details.update(track=track,upstream_tag=tag)
    logs=[]
    for filename in ('character.log','actions.log'):
        rows=(stage/filename).read_text().splitlines()
        checks=[s for s in rows if 'PASS' in s]
        ensure(len(checks)>=(7 if filename=='character.log' else 3),'Missing gameplay checks')
        logs.extend(checks)
    details.update(tests=logs,files=delta(scan(BUNDLED),raw))
    meta=stage/'release.json'
    meta.write_text(json.dumps(details))
    counts=report.main(src/'Audit',stage/'Workshop',meta,stage/'comparison')
    issue_count=sum(counts[k] for k in ('missing','missing_artifacts','missing_rooms'))
    review=counts['review']
    plans=json.loads((stage/'Workshop'/'arrival-art.json').read_bytes())
    quality=dict(id=key,revision=revision,port=port,track=track,upstream_tag=tag,missing=issue_count,
                 review=review,generated_monsters=sum('digest' in v for v in plans.values()),
                 sprites=counts['sprites'],artifacts=counts['artifacts'])
    summary=json.loads((stage/'Workshop'/'summary.json').read_bytes())['summary']
    quality.update({k:sum(summary[k].values()) for k in ('monster','object','trap')})
    out.mkdir(parents=True,exist_ok=True)
    (out/'quality.json').write_text(json.dumps(quality,sort_keys=True)+'\n')
    (game/'Artwork.json').write_text(json.dumps(quality,sort_keys=True,indent=2)+'\n')
    (game/'Art-review.json').write_text(json.dumps(plans,sort_keys=True,indent=2)+'\n')
    label='Official release '+tag if tag else 'Experimental master'
    logs.append(f"Source  {label}  /  {revision}")
    logs.append(f"Sprites  {counts['sprites']}   Missing artwork  {issue_count}   Pending reviews  {review}")
    (game/'README.txt').write_text((src/'PLAYER.txt').read_text(encoding='utf8').replace(
        'See Release.txt for the source revision.',label+'  /  '+revision).replace(
        'See Artwork.json for the counts in this release.',
        f"{quality['monster']:,} monster slots, {quality['object']:,} object slots, "
        f"{quality['artifacts']:,} artifact variants and {quality['trap']:,} traps."),encoding='utf8')
    shutil.copyfile(stage/'comparison'/'Report.html',game/'Update-report.html')
    (game/'Checks.txt').write_text('SLEX Tiled 1.3  /  Linux companion with production game hooks\n'+'\n'.join(logs)+'\n')
    (game/'BuildId.txt').write_text(key+'\n')
    (game/'Revision.txt').write_text(revision+'\n')
    (game/'Release.txt').write_text('SLEX Tiled 1.3\n'+'\n'.join(k+'  '+v for k,v in details.items() if k not in ('files','tests'))+'\n')
    out.mkdir(parents=True,exist_ok=True)
    client=ROOT/'Client'/'Update.ps1'
    zig=os.environ.get('ZIG','zig')
    hub=stage/'SLEX Tiled.exe'
    subprocess.run([zig,'cc','-target','x86_64-windows-gnu','-std=gnu11','-Wl,--subsystem,windows',
                    '-Wall','-Wextra','-Werror','-DCLIENT_SHA256="'+digest(client)+'"','-Os',
                    src/'launcher.c',stage/'SLASHEM-Extended-master/build/hero.res',
                    '-lcrypt32','-lgdi32','-luser32','-lshell32','-o',hub],check=True)
    subprocess.run([sys.executable,'-B',src/'test_launcher.py',hub],check=True)
    ensure(digest(client).encode() in hub.read_bytes(),'Client digest missing from hub')
    with zipfile.ZipFile(out/'SLEX-Game.zip','w',zipfile.ZIP_DEFLATED) as g, \
         zipfile.ZipFile(out/'SLEX-Tiled-Windows-x64.zip','w',zipfile.ZIP_DEFLATED) as z:
        z.write(game/'save','SLEX-Tiled/Games/original/SLEX/save/')
        g.write(game/'save','SLEX/save/')
        for p in sorted(game.iterdir()):
            if p.name=='save':continue
            member(g,p,'SLEX/'+p.name)
            member(z,p,'SLEX-Tiled/Games/original/SLEX/'+p.name)
        z.writestr('SLEX-Tiled/Client/repository.txt',repo+'\n')
        for p,name in [(client,'Client/Update.ps1'),(hub,'SLEX Tiled.exe'),(ROOT/'START-HERE.txt','START-HERE.txt'),
                       (ROOT/'LICENSE','LICENSE'),(ROOT/'NOTICE.md','NOTICE.md')]:
            member(z,p,'SLEX-Tiled/'+name)
    with zipfile.ZipFile(out/'SLEX-Source.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name in ('Source','Client','ci','.github'):
            for file in sorted((ROOT/name).rglob('*')):
                if file in (BUNDLED,src/'Audit'/'art.json',src/'Audit'/'registry.json.gz'):continue
                if file.is_file() and '__pycache__' not in file.parts and file.suffix!='.pyc':
                    member(z,file,'SLEX-Tiled/'+file.relative_to(ROOT).as_posix())
        for name in ('README.md','START-HERE.txt','LICENSE','NOTICE.md','.gitattributes','.gitignore'):
            member(z,ROOT/name,'SLEX-Tiled/'+name)
        if digest(source)!=digest(BUNDLED):
            member(z,source,'SLEX-Tiled/upstream.zip')
        member(z,meta,'SLEX-Tiled/release.json')
        member(z,out/'quality.json','SLEX-Tiled/quality.json')
        member(z,game/'Art-review.json','SLEX-Tiled/Art-review.json')
    for file in sorted(out.glob('*.zip')):
        with zipfile.ZipFile(file) as z:
            ensure(z.testzip() is None and len(set(n.casefold() for n in z.namelist()))==len(z.namelist()),'Broken package')
            print(digest(file),file.name)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ('stage','source','out'):a.add_argument('--'+k,required=True,type=Path)
    for k in ('key','revision','port','repo'):a.add_argument('--'+k,required=True)
    package(**vars(a.parse_args()))
