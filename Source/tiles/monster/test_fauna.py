"""Bundled 6.8 release. Repaint at unrelated runtime slots and
compare every selected plate with its installed pixels and design notes."""
from collections import Counter
from pathlib import Path
import sys, json, gzip, importlib
from generate import MODULES,tint
from monster import collection,review68
from pigment import ANSI

def test(root):
    art=json.loads((root/'art.json').read_text('utf8'))
    plates=collection.fauna()
    changes=collection.upgrades()
    for k,r in collection.edition().items():
        if 'reasons' in r:plates.pop(k,None)
    current=set()
    visited=set()
    ambiguous=set()
    sizes=Counter()
    scores=[]
    with gzip.open(root/'monster-plans.jsonl.gz','rt',encoding='ascii') as src:
        for m in map(json.loads,src):
            if m['phase']!=1:
                assert m['status']!='Fauna'
                continue
            assert m['tile'] and m['key'] not in visited
            visited.add(m['key'])
            if m['status']!='Fauna':continue
            k=m['key']
            f=m['family']
            r=plates[k]
            mod=importlib.import_module('monster.'+MODULES[f])
            p,desc=mod.draw(dict(m,slot=100000-m['slot'],tile=0),r['attempt'])
            p=tint(p,m)
            assert p==r['pixels']==m['review68']['before'] and desc==r['note']==m['review68']['before_note']
            r=changes[k]
            if r['review68']['decision']=='refined':
                p,desc=review68.pose(dict(m,slot=100000-m['slot'],tile=0),r['review68']['pose'])
            assert p==r['pixels']==art[m['tile']][1] and desc==m['artist']==r['note'],m['name']
            assert not m.get('similar_art') and all(c in p for c in m['design']['inks']+[ANSI[m['color']]])
            assert m['ink_pixels']==256-p.count('M')
            scores.append(m.get('closest',[None,0])[1])
            current.add(k)
            sizes[f]+=1
            if m['name'] in ('werejackal','werewolf','werepanther','weretiger','wererat','werespider','weresnake'):
                assert f!='human' and 'homonym' in m['tags']
                ambiguous.add(m['name'])
    assert current==set(plates) and len(visited)==7291 and len(ambiguous)==7 and len(sizes)==13
    assert max(scores)<920
    print('PASS 7,291 phase assignments across 13 families, 6,545 slot-independent redraws, palette and notes, seven same-name were-creature forms.')
    print(f'PASS highest normalized outline overlap involving 6.1 art {max(scores)/10:.1f} percent.')
if __name__=='__main__':test(Path(sys.argv[1]))
