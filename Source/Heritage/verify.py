"""Verify all touched artwork and the original drawings on the heritage sheet."""
import csv,json,sys
from pathlib import Path
from plates import here,compile_art
from monster.silhouette import Index
from monster.audit import variants
def verify(folder):
    lookup=compile_art()
    src=json.loads((here/'index.json').read_text())
    refs={m['key']:m for m in src}
    if not (len(refs)==268 and len(lookup)==175):raise ValueError('Incomplete heritage sheet')
    art=json.loads((folder/'art.json').read_text('utf8'))
    with (folder/'catalog.tsv').open(encoding='utf8',newline='') as f:
        rows=[r for r in csv.DictReader(f,delimiter='\t') if r['kind']=='monster' and int(r['tile'])]
    index=Index(len(rows))
    done=set()
    for row in sorted(rows,key=lambda r:r['key'] in refs):
        k=row['key']
        pixels=art[int(row['tile'])][1]
        pair=tuple(a for a,b in variants(pixels))
        if k in refs:
            done.add(k)
            m=refs[k]
            if row['name']!=m['name']:raise ValueError('Changed legacy name '+row['name'])
            if k in lookup:
                p,n=lookup[k]
                if pixels!=p or not n or not set(m['ink'])<=set(p):raise ValueError('Revised artwork mismatch '+m['name'])
            elif pixels!=m['img']:raise ValueError('Unexpected original edit '+m['name'])
            for other,score in index.scores(pair,920):raise ValueError('Outline conflict '+m['name']+' / '+other+' at '+str(score))
        index.add(row['name'],pair)
    if done!=refs.keys():raise ValueError('Heritage record missing')
    print('PASS 175 specific heritage revisions, 93 retained originals and all related outline comparisons.')
if __name__=='__main__':verify(Path(sys.argv[1]) if len(sys.argv)>1 else here.parent/'Audit')
