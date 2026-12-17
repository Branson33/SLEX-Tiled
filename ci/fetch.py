"""Use the revision selected by the read-only polling job, even if master moves."""
import sys,zipfile
from pathlib import Path
from channels import SHA,ensure,upstream
from sourcezip import BUNDLED,scan
from shutil import copyfile
revision,target=sys.argv[1],Path(sys.argv[2])
ensure(SHA.fullmatch(revision) and not target.exists(),'Invalid input')
if scan(BUNDLED)['revision']==revision:
    copyfile(BUNDLED,target)
else:
    with target.open('xb') as f:upstream._download(revision,f)
with zipfile.ZipFile(target) as z:ensure(z.comment==revision.encode('ascii'),'GitHub sent a different revision')
ensure(scan(target)['revision']==revision,'Bad source revision')
