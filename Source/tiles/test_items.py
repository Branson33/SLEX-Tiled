"""Regression checks on the released, unedited object atlas and artifact index."""
import csv,json,sys,re
from collections import Counter
from pathlib import Path
from pigment import HEX,color_words
from items import size
from item_atlas import controls
from atlas import pattern
root=Path(sys.argv[1]);here=Path(__file__).resolve().parent
with (root/'catalog.tsv').open(encoding='utf8',newline='') as f:
 obj=[r for r in csv.DictReader(f,delimiter='\t') if r['kind']=='object']
art,index,relics=[json.loads((root/(n+'.json')).read_text()) for n in ('art','items','artifacts')]
assert len(obj)==len(index)==9167 and len(relics)==7340
assert len({s['family'] for s in obj})==18
assert len(HEX)==26 and ','.join('0x'+v for v in HEX) in (here/'view.c').read_text()
assert ' '.join(HEX) in (here/'workshop.html').read_text()
keys={};shapes=set();pixelsets=set();known=0;explicit=0;multi=0
def check(m):
 p=art[m['tile']][1];assert m['tile'] and re.fullmatch(r'[A-Z]{256}',p)
 assert m['form'] and m['inks'] and all(c in p for c in m['inks'])
 assert list(size(p))==m['extent'] and len(set(p))>1 and m['extent'][2]>=10
 return p
def check_colors(p,inks):
 global explicit,multi
 if not inks:return
 assert min(p.count(c) for c in inks)>=2
 explicit+=1
 if len(inks)>1:multi+=1
for i,r in enumerate(obj):
 a=index[str(i)];m=a['visible'];f=r['family'];k=f,r['appearance'] or r['name']
 assert i==int(r['slot']) and m['tile']==int(r['tile']) and m['label']==k[1]
 p=check(m)
 if k in keys:assert keys[k]==m['tile']
 else:
  assert p not in pixelsets,k
  keys[k]=m['tile'];pixelsets.add(p);shapes.add(pattern(p))
  check_colors(p,color_words(f,k[1]))
 if a['known']:
  known+=1;z=a['known'];q=check(z)
  assert z['tile']!=m['tile']
  if z['basis']=='label':check_colors(q,z['inks'])
assert len(keys)==8584
assert not relics[0]['tile']
figures=set()
for i,a in enumerate(relics[1:],1):
 assert a['id']==i and 0<a['slot']<len(obj)
 p=check(a);check_colors(p,color_words('artifact',a['label']))
 assert p not in pixelsets and pattern(p) not in figures
 figures.add(pattern(p))
def physical(n):return index[str(n)]['visible']
def pix(n):return check(physical(n))
assert {physical(i)['tile'] for i,r in enumerate(obj) if r['family']=='gem' and r['appearance']=='gray'}=={physical(8693)['tile']}
assert index['8693']['known']['tile']!=index['8700']['known']['tile']
assert 'shield' in physical(1604)['form'].lower() and min(pix(1604).count(c) for c in 'EF')>=20
assert physical(4160)['label']=='purple-red' and min(pix(4160).count(c) for c in 'SD')>=12
assert physical(128)['label']=='huge sword' and physical(128)['extent'][:2]==[16,16]
assert physical(128)['extent'][2]>physical(14)['extent'][2]
assert 'D' in pix(903) and 'F' in pix(919) and 'D' in pix(791)
assert pix(2049)!=pix(4223)
assert relics[7141]['label']=='The Red Sword' and 'sword' in relics[7141]['form'].lower()
assert check(relics[7141]).count('D')>=16
assert relics[1664]['label']=='Blue Shirt of Death' and check(relics[1664]).count('E')>=20
potion,dagger,sword,giant=controls()
assert min(potion[1].count(c) for c in 'QD')>=15
assert dagger[2][2]<sword[2][2]<giant[2][2] and sword[2][0]<giant[2][0]==16
assert giant[1].count('D')>sword[1].count('D')>=20
print(f'PASS {len(obj)} slots across 18 families, {len(keys)} distinct visible sprites, {len(shapes)} patterns after palette normalization, {known} slot-specific alternates, {len(figures)} artifact designs.')
print(f'PASS {explicit} labeled palette checks including {multi} with multiple pigments. Every listed swatch is present in its sprite.')
print('PASS gray and red test vial, gray/red pixels',potion[1].count('Q'),potion[1].count('D'),'. Red sword vs giant test widths and red pixels',[(v[2][0],v[1].count('D'))for v in (sword,giant)])
print('PASS blue and green shield, purple-red potion, colored dragon mail, gray stone identity, huge sword, ruby ring and potion, The Red Sword and Blue Shirt of Death.')
