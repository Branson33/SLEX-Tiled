"""Compile the desktop launcher and the native updater as one pinned pair."""
import hashlib, os, re, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def compile_pair(out,icon,repo):
    if not re.fullmatch(r'[A-Za-z0-9-]+/SLEX-Tiled',repo):
        raise ValueError('Unexpected release repository')
    out=out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    src=ROOT/'Source'
    go=os.environ.get('GO','go')
    zig=os.environ.get('ZIG','zig')
    helper=out/'Update.exe'
    hub=out/'SLEX Tiled.exe'
    env=dict(os.environ,GOOS='windows',GOARCH='amd64',GOAMD64='v1',CGO_ENABLED='0',
             GOTOOLCHAIN='local',GOPROXY='off',GOWORK='off',GOFLAGS='')
    subprocess.run([go,'build','-trimpath','-buildvcs=false','-ldflags','-s -w -X main.repository='+repo,
                    '-o',helper,'.'],cwd=ROOT/'Client',env=env,check=True)
    if helper.stat().st_size>24*1024**2:raise ValueError('Exceeded launcher hash limit')
    checksum=hashlib.sha256(helper.read_bytes()).hexdigest()
    subprocess.run([zig,'cc','-target','x86_64-windows-gnu','-std=gnu11','-Wl,--subsystem,windows',
                    '-Wall','-Wextra','-Werror','-DCLIENT_SHA256="'+checksum+'"','-Os',
                    src/'launcher.c',icon,'-lcrypt32','-lgdi32','-luser32','-lshell32','-o',hub],check=True)
    subprocess.run([sys.executable,'-B',src/'test_launcher.py',hub,'--client',helper],check=True)
    return hub,helper
