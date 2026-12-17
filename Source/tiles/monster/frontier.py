"""Art studio for ordinary 6.4–6.6 drawings. Never used by updater builds.
Portraits are read-only completed drawings. They can only be references in the
outline index and are never candidates for painting or pose selection."""
from pathlib import Path
import sys,re,json,gzip,csv
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from monster import senses,cast,audit,generate,myths
from monster.silhouette import Index
from pigment import ANSI
from functools import lru_cache

LAYERS={4:'Myth',5:'Element',6:'Oddity'}
def draw(m,j):
    if senses.private(m):raise ValueError('Portrait refused in drawing studio: '+m['name'])
    d=senses.Detail(m,j)
    if d.f=='fungus' and d.shape not in ('humanoid','human','automaton') and m['sound']!='MS_SHOE':return senses.fungus(d)
    if d.f=='dragon' and d.shape in ('dragon','dragom','drake','wyvern','hydra','mantidragon','seadragon','pseudodragon','wyrm') and m['sound'] not in ('MS_CAR','MS_SHOE'):return senses.drake(d)
    from monster import carnival
    return carnival.paint(d,j)

def paint(m,j):
    p,note=draw(m,j)
    if j>=6 and (m['family'] not in ('dragon','fungus') or j>=48):
        from monster.motion import animate
        p,note=animate(p,note,m,j)
    if not (re.fullmatch('[A-Z]{256}',p) and len(set(p))>=3 and 'M'in p and note.strip()):
        raise ValueError((m['name'],p,note))
    p=generate.tint(cast.lighting(p,m),m)
    assert all(c in p for c in m['design']['inks']+[ANSI[m['color']]])
    return p,note

def clarity(p,m):
    # Include contour legibility on slate, small stray components and
    # enclosed negative space in the earlier contrast & occupancy heuristic.
    q=cast.readability(p,m)
    fg=int(''.join('0' if c=='M' else '1' for c in reversed(p)),2)
    r=0
    for i in range(16):r|=((fg>>(16*i))&65535)<<(18*i+1)
    neighbours=(r<<1)|(r>>1)|(r<<17)|(r>>17)|(r<<18)|(r>>18)|(r<<19)|(r>>19)
    isolated=(r&~neighbours).bit_count()
    inside=r&(r>>1)&(r<<1)&(r>>18)&(r<<18)
    core=inside.bit_count()
    edges=(r^inside).bit_count()
    return q-min(16,isolated*5)-max(0,12-core)-max(0,edges-91)//2

def select(m,index):
    best=None;least=1001;seen=set()
    for j in range(192):
        p,note=paint(m,j)
        mask=tuple(a for a,b in audit.variants(p))
        a=min(mask)
        if a not in seen:
            seen.add(a)
            score,peer=max(((s,k) for k,s in index.scores(mask,822)),default=(821,''))
            if score<least:least=score;who=peer
            if score<920:
                quality=clarity(p,m)
                weight=quality-(score-821)//2-max(0,score-860)-j//12
                if best is None or weight>best[0]:best=(weight,j,p,note,mask,score)
        if best and j>=5 and (best[5]<855 or j>=11 and best[5]<880 or j>=23 and best[5]<898 or j>=45):break
    if best is None:
        print('UNRESOLVED',m['slot'],m['family'],m['name'],least,who,flush=True)
        return None
    weight,j,p,note,mask,score=best
    index.add(m['name'],mask)
    return dict(name=m['name'],family=m['family'],phase=m['phase'],signature=m['signature'],traits_hash=m['traits_hash'],
                attempt=j,pixels=p,note=note)
def freeze(target,res):
    target.write_bytes(gzip.compress(json.dumps(res,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode(),compresslevel=5,mtime=0))
def select_set(todo,prior,target,ref=None):
    index=Index(len(prior)+len(todo))
    for label,pair in prior:index.add(label,pair)
    res={};errors=0
    for i,m in enumerate(todo):
        old=ref.get(m['key']) if ref else None
        if old:
            mask=tuple(a for a,b in audit.variants(old['pixels']))
            if next(index.scores(mask,920),None) is None:
                index.add(m['name'],mask);res[m['key']]=old;continue
        row=select(m,index)
        if row:res[m['key']]=row
        else:errors+=1
        if (i+1)%1000==0:print('Reviewed',i+1,flush=True)
    print(len(res),'drawings',errors,'unresolved',flush=True)
    freeze(target,res)
    if errors:raise ValueError('Check unresolved drawings')
def order(m):return ('M5_JONADAB'in m['flags'],m['form']['method']!='name',-m['frequency'],len(m['name']),m['key'])
if __name__=='__main__':
    root=Path(sys.argv[1])
    with gzip.open(root/'monster-plans.jsonl.gz','rt') as f:
        rows=[m for m in map(json.loads,f) if m['tile']]
    todo=sorted((m for m in rows if m['status'] in LAYERS.values()),key=order)
    assert len(todo)==18551
    catalog=json.load(gzip.open(Path(__file__).with_name('ordinary.json.gz')))
    from monster.collection import upgrades
    catalog.update({k:v for k,v in upgrades().items() if v['review68']['decision']=='corrected'})
    result={}
    for m in todo:
        old=catalog[m['key']]
        assert all(m[k]==old[k] for k in ('phase','signature','name','family','traits_hash'))
        p,note=paint(m,old['attempt'])
        result[m['key']]=dict(old,pixels=p,note=note)
    freeze(Path(sys.argv[2]),result)
    if result!=catalog:raise ValueError('Pose replay changed')
    print('PASS Rebuilt all 18,551 ordinary designs from the selected poses.')
