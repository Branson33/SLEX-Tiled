"""Bundled 6.8 release. Replay selected poses after slot changes."""
import csv,gzip,json,sys
from pathlib import Path
from collections import Counter
from cast import paint,ANSI,NAMES,readability
from monster import collection,review68

def test(root):
    art=json.loads((root/'art.json').read_text('utf8'))
    plates={**collection.expansion(2),**collection.expansion(3)}
    changes=collection.upgrades()
    for k,r in collection.edition().items():
        if 'reasons' in r:plates.pop(k,None)
    new=set()
    phases=Counter()
    poses=Counter()
    families=set()
    alt={}
    quality=[]
    closest=[]
    with gzip.open(root/'monster-plans.jsonl.gz','rt',encoding='ascii') as src:
        for m in map(json.loads,src):
            if 'alternate' in m:alt[m['slot']]=m
            if m['phase'] not in NAMES:
                assert m['status'] not in NAMES.values()
                continue
            phases[m['phase']]+=1
            assert m['tile']>0
            if m['status'] not in NAMES.values():continue
            assert m['status']==NAMES[m['phase']]
            k=m['key']
            r=plates[k]
            assert k not in new and all(r[q]==m[q] for q in ('phase','family','name','traits_hash','signature'))
            new.add(k);poses[r['attempt']]+=1;families.add(m['family'])
            assert 0<=r['attempt']<160
            p,desc=paint(dict(m,slot=100000-m['slot'],status='Missing',tile=0),r['attempt'])
            assert p==r['pixels']==m['review68']['before'] and desc==r['note']==m['review68']['before_note']
            r=changes[k]
            if r['review68']['decision']=='refined':
                p,desc=review68.pose(dict(m,slot=100000-m['slot'],tile=0),r['review68']['pose'])
            assert [m['name'],p]==art[m['tile']] and p==r['pixels'] and r['note']==desc==m['artist'],m['name']
            assert all(c in p for c in m['design']['inks']+[ANSI[m['color']]])
            assert not m.get('similar_art') and m['ink_pixels']==256-p.count('M')
            quality.append(readability(p,m))
            closest.append(m.get('closest',[None,0])[1])
    assert len(alt)==14
    for i,a in alt.items():
        b=alt[a['alternate']]
        assert b['alternate']==i and a['name']==b['name'] and a['key']!=b['key'] and a['tile']!=b['tile']
        assert {a['phase'],b['phase']}=={1,2}
    assert phases=={2:7064,3:11444} and new==set(plates) and len(families)>=58
    assert max(closest)<920
    print('PASS all 7,064 people and 11,444 undead or demon assignments, 15,532 exact redraws after slot changes, palettes, notes and seven paired form identities.')
    print(f'PASS {len(families)} source families, highest overlap involving new art {max(closest)/10:.1f} percent.')
if __name__=='__main__':test(Path(sys.argv[1]))
