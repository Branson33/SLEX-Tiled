"""Fixed special-family artwork, stored as literal hand-painted pixel rows.

Run python3 -B Specials/plates.py within Source to compare this sheet with
the original catalog in Audit. Only the immutable catalog keys bind in game.
The short numbers on the page are permanent local plate references.
"""
from pathlib import Path
import csv,json
ROOT=Path(__file__).resolve().parent
def plates():
    keys={}
    for row in (ROOT/'subjects.tsv').read_text(encoding='ascii').splitlines():
        number,key,name=row.split('\t')
        if int(number) in keys or key in keys.values(): raise ValueError('Duplicate entry')
        keys[int(number)]=key
    out={}
    for line in (ROOT/'drawings.txt').read_text(encoding='utf8').splitlines():
        if not line or line.startswith('#'):continue
        num,offset,note,grid=line.split('|')
        key=keys[int(num)]
        if key in out:raise ValueError('Duplicate drawing '+num)
        x,y=map(int,offset.split())
        if x<0 or y<0:raise ValueError('Negative offset '+num)
        pixels=list('M'*256)
        for j,row in enumerate(grid.split('/'),y):
            if len(row)+x>16 or j>15 or not set(row)<=set('.ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
                raise ValueError('Check row '+num+' at '+str(j)+' -> '+row)
            for i,c in enumerate(row,x):
                if c!='.':pixels[16*j+i]=c
        out[key]=[''.join(pixels),note]
    if set(out)!=set(keys.values()) or len(keys)!=95:raise ValueError('Incomplete special sheet')
    return out

if __name__=='__main__':
    p=plates()
    audit=ROOT.parent/'Audit'
    art=json.loads((audit/'art.json').read_text('utf8'))
    with (audit/'catalog.tsv').open(encoding='utf8',newline='') as src:
        rows={r['key']:r for r in csv.DictReader(src,delimiter='\t') if r['kind']=='monster' and r['family']=='worm_tail'}
    if {k for k,r in rows.items() if r['name']!='long worm tail'}!=set(p):raise ValueError('Special identity mismatch')
    for k,(px,_) in p.items():
        if art[int(rows[k]['tile'])][1]!=px:raise ValueError('Image mismatch '+rows[k]['name'])
    print('PASS all 95 fixed special-family drawings match the installed catalog.')
