"""Synthetic source updates. Run directly with Python from any directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
from items import build_items
from relics import build_relics,emblem
from item_fallback import signature

def row(i,f,name,desc='',color=7):
    return ('object',i,name,desc,f,'11',str(color),'0','0')

def key(r):
    return r[4],r[3] or r[2]

def build(rows,names,cache,changed=(),edits=()):
    def frozen(kind,f,label,other=''):
        return cache.get((kind,f,label,other))
    mapping={key(r):(0,'Changed' if r[1] in changed else 'Missing',1) for r in rows}
    art=[['ASCII','']]
    items,_=build_items(rows,art,mapping,key,edits,frozen)
    with TemporaryDirectory() as td:
        table=Path(td)/'artifacts.tsv'
        table.write_text('0\t0\t\n'+''.join(f'{i}\t{s}\t{n}\n' for i,(s,n) in enumerate(names,1)))
        relics=build_relics(rows,art,items,table,frozen)
    return art,items,relics

def main():
    sword=row(1,'weapon','giant red sword','runed sword')
    name='The Blue Blade'
    art,items,relics=build([sword],[(1,name)],{})
    def save(m):
        return dict(m,pixels=art[m['tile']][1],tile=99999)
    cache={
        ('visible','weapon','runed sword',''):save(items[1]['visible']),
        ('known','weapon',sword[2],sword[3]):save(items[1]['known']),
        ('artifact','weapon',name,sword[2]):dict(save(relics[1]),appearance=sword[3])
    }
    rows=[row(1,'library','runed sword'),row(2,'tool','navy bag'),
          row(3,'weapon','unrelated sword',sword[3]),row(4,'potion','heal','grey and red',75),
          row(5,'tool','interdimensional whatsit'),row(6,'weapon',*sword[2:4]),
          row(7,'armor','future cloak','',-1)]
    a,i,r=build(rows,[(2,'The Pouch'),(6,name),(5,name),(19000,'Missing')],cache)
    for layer in ('visible','known'):
        assert a[i[6][layer]['tile']][1]==art[items[1][layer]['tile']][1]
    assert i[3]['visible']==i[6]['visible'] and i[3]['known'] is None
    assert r[2]['id']==2 and r[2]['slot']==6 and a[r[2]['tile']][1]==art[relics[1]['tile']][1]
    assert i[2]['visible']['review'] and i[2]['visible']['tile'] and r[1]['tile']
    assert i[7]['visible']['review']
    assert all(c in a[i[4]['visible']['tile']][1] for c in 'QD')
    for m in (i[1]['visible'],i[5]['visible'],r[3]):
        assert m['review'] and m['tile']
    assert i[1]['visible']['form']=='sealed parcel'
    assert i[5]['visible']['form']=='jointed device'
    assert r[4]['review'] and not r[4]['tile']
    _,i,r=build([sword],[(1,name)],cache,changed=[1])
    assert not i[1]['visible']['tile'] and not i[1]['known'] and not r[1]['tile']
    _,i,r=build([sword],[(1,name)],cache,edits=[key(sword)])
    assert not i[1]['known']
    _,i,_=build([row(1,'tool','wax candle','candle'),row(2,'tool','magic candle','candle')],[],{})
    assert i[1]['visible']==i[2]['visible'] and i[1]['known'] is i[2]['known'] is None
    _,i,r=build([row(1,'weapon',sword[2],'yellow sword')],[(1,name)],cache)
    assert r[1]['tile'] and 'appearance changed' in r[1]['review']
    # Official 2.99 and master differ in this object's true name. Its
    # appearance and registered artifacts must be identical after a reorder.
    gloves=row(2,'armor','robust gauntlets','odd pair of gloves',3)
    alias=row(17,'armor','gauntlets',gloves[3],3)
    title='Gauntlets of Slaying'
    art,items,relics=build([gloves],[(2,title)],{})
    old={('visible','armor',gloves[3],''):save(items[2]['visible']),
         ('artifact','armor',title,gloves[2]):dict(save(relics[1]),appearance=gloves[3])}
    a,i,r=build([alias],[(17,title)],old,changed=[17])
    assert a[i[17]['visible']['tile']][1]==art[items[2]['visible']['tile']][1]
    assert a[r[1]['tile']][1]==art[relics[1]['tile']][1]
    _,i,r=build([row(17,'armor','gauntlets',gloves[3],4)],[(17,title)],old,changed=[17])
    assert not i[17]['visible']['tile'] and not r[1]['tile']
    # Wizard hats must follow the base type, even when a new artifact
    # has no hat in its name or the upstream object number changes.
    hats=['Time for the tinfoil hat...', 'Everyone can be a wizard!', 'The Large Azure Comet']
    def headdress(slot,names):
        rows=[row(slot,'armor','cornuthaum','conical hat',12),
              row(slot+1,'armor','dunce cap','conical hat',12)]
        art,index,relics=build(rows,[(slot,n) for n in names],{})
        assert index[slot]['visible']==index[slot+1]['visible']
        assert not index[slot]['known'] and not index[slot+1]['known']
        designs={}
        for rec in relics[1:]:
            assert rec['tile'] and 'review' not in rec and rec['form'].startswith('Conical hat / '),rec
            designs[rec['label']]=art[rec['tile']][1]
        assert len({signature(p) for p in designs.values()})==len(names)
        return designs
    pix=headdress(1252,hats)
    assert pix==headdress(73,hats[::-1])
    assert min(pix[hats[0]].count(c) for c in 'QN')>=2 and pix[hats[1]].count('B')>=10
    _,_,unknown=build([row(1,'armor','unrecognized contraption')],[(1,'Other')],{})
    assert unknown[1]['review']=='Estimated shape from item family'
    # A future item class and exotic supplies are visibly distinct even
    # after normalizing the palette. No use of hidden identity or slot ID.
    group=[row(n+1,'tool','secret '+str(n),'grey and red whatsit '+str(n)) for n in range(48)]
    a,i,r=build(group,[(n+1,'Mystery '+str(n)) for n in range(48)],{})
    b,j,_=build([row(500-x[1],x[4],'second identity',x[3]) for x in reversed(group)],[],{})
    assert len(a)==97 and len(set(signature(p) for _,p in a[1:]))==len(a)-1
    for n,m in i.items():
        p=a[m['visible']['tile']][1]
        assert m['known'] is None and m['visible']['review']
        assert min(p.count(c) for c in 'QD')>=2
        assert p==b[j[500-n]['visible']['tile']][1]
    assert all(x['review'] for x in r[1:])
    for name,sign in (('Walking',''),('Kingfisher',''),('King of Time','spiral'),
                      ('Royal Jewel','crown'),('AntiShockRock','thunder'),
                      ('Watchdog',''),('Temporal Shard','hourglass'),('Mirrorshard','mirror')):
        assert (emblem(name) or '')==sign,(name,emblem(name))
    print('PASS item and artifact slot shifts, concealed appearances, stale definitions, 2.99 rename, cornuthaums, color and motif rules, and 96 distinct provisional objects and artifacts.')

if __name__=='__main__':main()
