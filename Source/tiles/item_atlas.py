"""Offline object and artifact catalog. Uses the exact artwork in the build."""
import csv,json,re,sys
from pathlib import Path
from items import candidate,size
from pigment import colors,HEX,SWATCH


def controls():
    out=[]
    for f,n in [('potion','grey and red potion'),('weapon','red dagger'),('weapon','red sword'),('weapon','giant red sword')]:
        ink,why=colors(f,n,7,11)
        p,shape=candidate(f,n,ink,why,0)
        out.append([n,p,size(p)])
    return out


def catalog(path):
    def load(name):
        return json.loads((path/(name+'.json')).read_text(encoding='utf8'))
    idx,art,relics=map(load,('items','art','artifacts'))
    sprites={}
    objects={}

    def meta(m,tile=None):
        m=m or {}
        # The compiled mapping takes precedence over cached design metadata.
        t=m.get('tile') if tile is None else tile
        if not t or not 0<t<len(art) or not art[t]:
            return None
        p=art[t][1]
        if not isinstance(p,str) or not re.fullmatch('[A-Z]{256}',p) or len(set(p))<2:
            return None
        if t!=m.get('tile'):
            m={}
        sprites[t]=p
        ink=''.join(c for c in (m.get('inks') or '') if c in p and c!='M')
        return [t,m.get('form') or art[t][0],ink,size(p),m.get('basis','artifact')]

    with (path/'catalog.tsv').open(encoding='utf8',newline='') as f:
        for row in csv.DictReader(f,delimiter='\t'):
            if row['kind']!='object':
                continue
            i=int(row['slot'])
            if i in objects:
                raise ValueError('Duplicate object slot '+str(i))
            m=idx.get(str(i)) or {}
            v=meta(m.get('visible'),int(row['tile'] or 0))
            k=meta(m.get('known')) if v and v[0]==(m.get('visible') or {}).get('tile') else None
            objects[i]=[i,row['family'],row['name'],row['appearance'],v,k,int(row['sharing']),None]
    rows=[objects[i] for i in sorted(objects)]
    for a in relics:
        if not a or not a.get('label'):
            continue
        slot=a.get('slot',0)
        base=objects.get(slot) if slot>0 else None
        picture=meta(a) if base and base[4] else None
        fallback=not picture
        if fallback and base:
            picture=base[5] or base[4]
        rows.append([a['id'],base[1] if base else 'unknown',a['label'],
                     (base[2] or base[3]) if base else 'Unresolved',picture,None,1,slot,fallback])
    return rows,sprites


def write(path):
    rows,sprites=catalog(path)
    data=json.dumps([rows,sprites,controls(),HEX,SWATCH],separators=(',',':')).replace('<','\\u003c')
    template=Path(__file__).with_name('item_atlas.html').read_text(encoding='utf8')
    Path('SLEX-Item-Atlas.html').write_text(template.replace('/*DATA*/',data),encoding='utf8')


if __name__=='__main__':
    write(Path(sys.argv[1]))
