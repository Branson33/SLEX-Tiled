"""Historical drawing utilities. Check active 6.7 designs with
python3 -B tiles/monster/test_cast.py Audit from the Source folder.
"""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import csv,gzip,sys,json,importlib,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from monster import audit,generate
from monster.silhouette import Index
from pigment import ANSI,HEX
ARTISTS=dict(people='human',folk='humanoid gnome orc kobold',
    brutes='giant ogre troll kop quantmech',spirits='ghost wraith lich mummy vampire',
    fiends='demon imp zombie bad_food bad_coins',
    myths='angel centaur cockatrice dragon gremlin jabberwock leprechaun naga nymph umber unicorn xorn yeti zouthern grue rustmonst rubmonst mimic turret wallmonst piercer trapper',
    uncanny=' '.join(generate.MODULES)+' blob elemental eye fungus jelly light pudding vortex')
GROUP={f:artist for artist,v in ARTISTS.items() for f in v.split()}
NAMES={2:'People',3:'Undead'}
RGB={chr(65+i):tuple(bytes.fromhex(c)) for i,c in enumerate(HEX)}
LUMA={c:(r*3+6*g+b)//10 for c,(r,g,b) in RGB.items()}
BORDER=set(i for i in range(256) if i%16 in (0,15) or i//16 in (0,15))
FIELD={c:abs(LUMA[c]-LUMA['M'])+max(abs(x-y) for x,y in zip(rgb,RGB['M']))//3 for c,rgb in RGB.items()}

def readability(p,m):
    # Measure the actual native pixels. Prefer highlights against shadow,
    # clear separation on slate, readable facial or prop details, and
    # contours with open space. Do not add pixels to inflate uniqueness.
    colors=Counter(p)
    area=256-colors.pop('M',0)
    if area<12 or not colors:raise ValueError(('Empty drawing',m['name']))
    separation=sum(n for c,n in colors.items() if FIELD[c]>=63)
    bright=sum(n for c,n in colors.items() if LUMA[c]>=150)
    shadow=sum(n for c,n in colors.items() if LUMA[c]<=65)
    clipped=sum(p[i]!='M' for i in BORDER)
    pixels=[i for i,c in enumerate(p) if c!='M']
    density=area*100//((max(i%16 for i in pixels)-min(i%16 for i in pixels)+1)*(pixels[-1]//16-pixels[0]//16+1))
    target=(55,75,94,109,125,138,144,150)[min(7,max(0,m['size']))]
    return (min(25,35*separation//area)+min(16,bright*3)+min(14,shadow)
            +min(14,2*len(colors))-max(0,clipped-6)*2-max(0,density-72)
            -abs(area-target)//4-max(0,colors.most_common(1)[0][1]*100//area-52))

@lru_cache(None)
def artist(f):return importlib.import_module('monster.'+GROUP[f]).draw

def lighting(p,m):
    # Break broad, flat regions into an upper-left lit edge and a shadow
    # only when a continuous patch of body color allows it. Keep ink
    # outlines, eyes, narrow weapons and small facial features intact.
    base=m['design']['inks'][0]
    if p.count(base)<13 or len(m['design']['inks'])>4:return p
    from monster.paws import TONES
    dark,lit=TONES[base]
    if base=='A':dark,lit='A','R'
    if base in 'EVJYSR':lit={'E':'B','V':'W','J':'K','Y':'D','S':'T','R':'Q'}[base]
    out=list(p)
    for i in range(17,239):
        if p[i]!=base or i%16 in (0,15):continue
        if p[i+1]==p[i+16]==base and p[i-16]!=base and p[i-1] in ('A',base) and p[i+17]==base:
            out[i]=lit
        elif p[i-1]==p[i-16]==p[i-17]==base and p[i+16]!=base and p[i+1] in ('A',base):
            out[i]=dark
    return ''.join(out)

def paint(m,attempt):
    p,note=artist(m['family'])(m,attempt)
    if not (re.fullmatch('[A-Z]{256}',p) and len(set(p))>=3 and 'M' in p and note.strip()):
        raise ValueError((m['name'],p,note))
    p=generate.tint(lighting(p,m),m)
    if not all(c in p for c in m['design']['inks']+[ANSI[m['color']]]):raise ValueError(m['name'])
    return p,note

def select(m,index):
    best=None
    lowest=1001
    masks=set()
    peer=''
    # Four alternatives even for an easy match. Allow further variations
    # when the first group reads poorly or resembles a published outline.
    for j in range(160):
        p,note=paint(m,j)
        pair=tuple(a for a,b in audit.variants(p))
        a=min(pair)
        if a not in masks:
            masks.add(a)
            score,other=max(((s,k) for k,s in index.scores(pair,815)),default=(814,''))
            if score<lowest:lowest,peer=score,other
            if score<920:
                quality=readability(p,m)
                weight=quality-(score-814)//2-max(0,score-870)-j//8
                if best is None or weight>best[0]:best=(weight,j,p,note,pair,score)
        if best and j>=3 and (best[5]<855 or j>=9 and best[5]<880 or j>=21 and best[5]<899 or j>=39):break
    if best is None:
        print('UNRESOLVED',GROUP[m['family']],m['family'],m['name'],lowest,peer,flush=True)
        return None
    weight,j,p,note,pair,score=best
    index.add(m['name'],pair)
    return dict(name=m['name'],family=m['family'],phase=m['phase'],signature=m['signature'],
                traits_hash=m['traits_hash'],attempt=j,pixels=p,note=note)

def build(root,target,only=()):
    if (Path(__file__).with_name('portraits.json.gz')).exists():
        raise ValueError('Historical selector retired. Use the 6.7 test suite to reproduce active poses only.')
    art=json.loads((root/'art.json').read_text('utf8'))
    with (root/'catalog.tsv').open(encoding='utf8',newline='') as f:
        old=[r for r in csv.DictReader(f,delimiter='\t') if r['kind']=='monster' and int(r['tile']) and r['status'] not in NAMES.values()]
    with gzip.open(root/'monster-plans.jsonl.gz','rt') as src:
        todo=[m for m in map(json.loads,src) if m['phase'] in NAMES and m['status'] in ('Missing','Ambiguous','People','Undead')
              and (not only or GROUP[m['family']] in only)]
    if not only:assert len(todo)==18279 and len(old)==7817
    assert todo
    index=Index(len(old)+len(todo))
    for r in old:index.add(r['name'],tuple(a for a,b in audit.variants(art[int(r['tile'])][1])))
    results={};failed=[]
    for m in sorted(todo,key=lambda m:('M5_JONADAB' in m['flags'],m['form']['method']!='name',-m['frequency'],len(m['name']),m['key'])):
        assert m['key'] not in results
        row=select(m,index)
        if row:results[m['key']]=row
        else:failed.append(m['key'])
        if len(results)%1000==0:print('Selected',len(results),'drawings.',flush=True)
    print(len(results),'drawings;',len(failed),'unresolved. Highest chosen attempt',max(x['attempt'] for x in results.values()))
    if failed and not only:raise ValueError('Unresolved drawings')
    raw=json.dumps(results,separators=(',',':'),sort_keys=True,ensure_ascii=True).encode('ascii')
    target.write_bytes(gzip.compress(raw,mtime=0))
    if failed:raise ValueError('Unresolved drawings')
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
