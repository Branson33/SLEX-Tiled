"""Compare all seven original stencil sheets to the final portrait pixels.
Only writes to a temporary directory. Requires Python 3.10+."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys,subprocess,gzip,json,os,shutil
root=Path(__file__).resolve().parent
tiles=root.parent/'tiles'
with gzip.open(tiles/'monster/portraits.json.gz','rt',encoding='ascii') as f:final=json.load(f)
seen=set()
if not __debug__:raise ValueError('Run without -O.')
with TemporaryDirectory() as td:
    for name in 'court swords legion myth relic beasts shoes'.split():
        d=Path(td)/name
        shutil.copytree(root/name,d)
        env=dict(os.environ,PYTHONPATH=os.pathsep.join(map(str,(tiles,tiles/'monster'))))
        env.pop('PYTHONOPTIMIZE',None)
        subprocess.run([sys.executable,'-X','utf8','-B','layout.py'],cwd=d,env=env,check=True,stdout=subprocess.PIPE)
        art=json.loads((d/'art.json').read_text('utf8'))
        rows=list(map(json.loads,(d/'list.jsonl').read_text('ascii').splitlines()))
        assert len(art)==len(rows)
        for i,m in enumerate(rows):
            k=m['key']
            assert k not in seen and m['sheet_index']==i and m['name']==final[k]['name'] and m['family']==final[k]['family']
            assert art[k]==[final[k]['pixels'],final[k]['note']],(name,i,m['name'])
            seen.add(k)
        print(name,len(rows))
assert seen==set(final) and len(seen)==8330
print('PASS all 8,330 portrait layouts match the finished pixels, identities and notes.')
