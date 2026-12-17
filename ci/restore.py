"""Reassemble the three large, byte-exact build inputs, with no network dependency."""
from pathlib import Path
import gzip,hashlib,json
root=Path(__file__).resolve().parents[1]/'Source'
folder=root/'packs'
manifest=json.loads((folder/'index.json').read_text())
if set(manifest)!={'SLASHEM-Extended-master.zip','Audit/registry.json.gz','Audit/art.json'}:raise ValueError('Invalid pack list')
for name,entry in manifest.items():
    raw=b''.join((folder/part).read_bytes() for part in entry['parts'])
    if name.endswith('.json'):raw=gzip.decompress(raw)
    if hashlib.sha256(raw).hexdigest()!=entry['sha256']:raise ValueError('Damaged pack '+name)
    dest=root/name
    if not dest.exists():dest.write_bytes(raw)
    if dest.read_bytes()!=raw:raise ValueError('Different local input, back up your changes first: '+name)
    print('Verified',name)
