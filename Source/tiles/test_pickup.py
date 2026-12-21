"""Ice migration tests. Run after a successful Classic Tiles rebuild."""
from pathlib import Path
import hashlib,json,csv,sys
from terrain import update_ice,ice,ICE_KEY,OLD_ICE

class Registry:
    def __init__(self,entry):
        self.data={'images':{OLD_ICE:original},'primary':{ICE_KEY:entry}}
        self.events=[]

def check(test,error):
    if not test:raise ValueError(error)

# Original legacy plate consists of an eight-pixel ring on a white field.
original=''.join(('NNNNNNNMMNNNNNNN' if i in (6,9) else 'NNNNNNMNNMNNNNNN' if i in (7,8) else 'N'*16) for i in range(16))
sha=lambda p:hashlib.sha256(p.encode('ascii')).hexdigest()

def test(workshop):
    symbols={'S_ice':35}
    check(sha(original)==OLD_ICE,'Incorrect legacy ice fixture')
    check(len(ice())==256 and ice().count('N')<10 and 'P' in ice() and 'Z' in ice(),'Check ice facets')
    for state,code,sig in [('Legacy',OLD_ICE,'s'),('Reviewed',OLD_ICE,'s'),('Reviewed','custom','s'),('Blocked','','s'),('Legacy',OLD_ICE,'changed'),('Terrain',sha(ice()),'s')]:
        art=[None]*35+[['ice',original]]
        entry=[sig,state,code]
        reg=Registry(entry)
        update_ice(symbols,art,reg,{ICE_KEY:'s'})
        applied=state=='Legacy' and sig=='s'
        expected=['s','Terrain',sha(ice())] if applied else entry
        check(reg.data['primary'][ICE_KEY]==expected and bool(reg.events)==applied,'Incorrect registry migration')
        check(art[35]==['ice',ice()],'Legacy tile position changed')
    for pair in [['room',original],['ice','A'*256]]:
        try:update_ice(symbols,[None]*35+[pair],None,{})
        except ValueError:pass
        else:raise ValueError('Unrecognized original tile accepted')
    art=json.loads((workshop/'art.json').read_text())
    with (workshop/'catalog.tsv').open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    linked=[r['name'] for r in rows if r['tile']=='35']
    expected=ice()
    if (workshop/'mural.json.gz').exists():
        from mural_scene import ground
        expected=ground('ice')
    check(linked==['S_ice'] and art[35]==['ice',expected],'Unexpected default ice assignment')
    check(any(r['name']=='S_room' and r['tile']=='20' for r in rows) and art[20][1].count('M')==252,'Room drawing changed')
    print('PASS distinct ice and room tiles, exact legacy migration, custom overrides, blocked or changed bindings and unknown sheet rejection.')

if __name__=='__main__':test(Path(sys.argv[1]))
