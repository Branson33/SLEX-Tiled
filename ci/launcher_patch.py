"""Repackage verified 1.3 games. Never update their IDs, bytes or channel pointers."""
import argparse, hashlib, os, subprocess, sys, zipfile
from pathlib import Path
from build_launcher import ROOT, compile_pair
from channels import digest, ensure

REPO='Branson33/SLEX-Tiled'
VERSIONS={
 'Stable':('20261217-183532-38f00bd5-5eb8f0','0c5ab540563ab556aa148f2554631c4fa00d555e91bfd2afec281e2ee1934d2d'),
 'Experimental':('20261217-183536-ac175d59-b4546c','3f7e2f7fb4327b5c8e115b5c50fc467ae768e283330eb1a6cc6fb245257eca96')
}
def main(work,local):
    work=work.resolve()
    work.mkdir(parents=True,exist_ok=True)
    out=work/'release'
    out.mkdir(exist_ok=True)
    subprocess.run([sys.executable,'-B',ROOT/'Source/tiles/icon.py',ROOT/'Source/Audit'],cwd=work,check=True)
    subprocess.run([os.environ.get('ZIG','zig'),'rc','/fo','hero.res','hero.rc'],cwd=work,check=True)
    hub,helper=compile_pair(work,work/'hero.res',REPO)
    pair={'SLEX Tiled.exe':hub,'Client/Update.exe':helper,'Client/GO-LICENSE.txt':ROOT/'Client/GO-LICENSE.txt'}
    patch=out/'SLEX-Tiled-1.3.1-Launcher-Patch.zip'
    with zipfile.ZipFile(patch,'w',zipfile.ZIP_DEFLATED) as z:
        for name,file in pair.items():z.write(file,name)
    products=[patch]
    for track,(key,expected) in VERSIONS.items():
        folder=work/track
        folder.mkdir(exist_ok=True)
        source=folder/'SLEX-Game.zip'
        if local:
            source=local/('hosted-official' if track=='Stable' else 'hosted-experimental')/'SLEX-Game.zip'
        else:
            url='https://github.com/'+REPO+'/releases/download/tiled-'+key+'/SLEX-Game.zip'
            subprocess.run(['curl','--fail','--location','--silent','--show-error','--proto','=https',
                         '--max-time','180','--retry','3',url,'-o',source],check=True)
        ensure(digest(source)==expected,'Published game archive hash failed')
        archive=out/('SLEX-Tiled-1.3.1-'+track+'-Windows-x64.zip')
        prefix='SLEX-Tiled/'
        with zipfile.ZipFile(source) as g,zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
            ensure(g.read('SLEX/BuildId.txt').decode().strip()==key and
                   g.read('SLEX/Channel.txt').decode().strip()==track.lower(),'Game source changed')
            for f in g.namelist():
                ensure(f.startswith('SLEX/') and '..' not in f and '\\' not in f,'Invalid game entry')
                z.writestr(prefix+'Games/original/'+f,g.read(f))
            for name,file in pair.items():z.write(file,prefix+name)
            for name in ('NOTICE.md','LICENSE','START-HERE.txt'):z.write(ROOT/name,prefix+name)
        with zipfile.ZipFile(source) as g,zipfile.ZipFile(archive) as z,zipfile.ZipFile(patch) as p:
            ensure(not z.testzip() and all(z.read(prefix+'Games/original/'+f)==g.read(f) for f in g.namelist()),'Game data changed')
            ensure(all(z.read(prefix+f)==p.read(f) for f in p.namelist()),'Mismatched launcher')
            ensure(not any(f.lower().endswith('.ps1') for f in z.namelist()),'Unexpected player script')
        products.append(archive)
        print('PASS preserved all '+track+' game files and launcher patch parity')
    (out/'SHA256SUMS.txt').write_text(''.join(digest(p)+'  '+p.name+'\n' for p in products),encoding='ascii')

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('work',type=Path)
    a.add_argument('--local',type=Path)
    args=a.parse_args()
    main(args.work,args.local)
