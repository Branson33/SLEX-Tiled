"""Synthetic source updates. Run directly with Python from any directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
from items import build_items
from relics import build_relics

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
    for m in (i[1]['visible'],i[5]['visible'],r[3],r[4]):
        assert m['review'] and not m['tile']
    _,i,r=build([sword],[(1,name)],cache,changed=[1])
    assert not i[1]['visible']['tile'] and not i[1]['known'] and not r[1]['tile']
    _,i,r=build([sword],[(1,name)],cache,edits=[key(sword)])
    assert not i[1]['known']
    _,i,r=build([row(1,'weapon',sword[2],'yellow sword')],[(1,name)],cache)
    assert r[1]['tile'] and 'appearance changed' in r[1]['review']
    print('PASS item and artifact slot shifts, concealed appearances, stale definitions, new colors, shapes and ASCII fallbacks.')

if __name__=='__main__':main()
