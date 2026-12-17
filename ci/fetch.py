"""Fetch only the SHA selected by the planning job, independently of moving refs."""
import sys,zipfile
from pathlib import Path
from channels import SHA,ensure,upstream
from sourcezip import BUNDLED,LIMIT,scan
from shutil import copyfile

def fetch(revision,target):
    ensure(SHA.fullmatch(revision) and not target.exists(),'Invalid input')
    if scan(BUNDLED)['revision']==revision:
        copyfile(BUNDLED,target)
    else:
        path=f'/{upstream.REPOSITORY}/zip/{revision}'
        with target.open('xb') as f, upstream._response(upstream.DOWNLOAD,path) as r:
            upstream._copy(r,f,LIMIT,480)
    with zipfile.ZipFile(target) as z:
        ensure(z.comment==revision.encode('ascii'),'GitHub sent a different revision')
    ensure(scan(target)['revision']==revision,'Bad source revision')
if __name__=='__main__':fetch(sys.argv[1],Path(sys.argv[2]))
