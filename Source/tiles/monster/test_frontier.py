"""Full installed roster with statically authored portraits isolated from pose search."""
from frontier import *
from monster import collection
def test(root):
    fixed=json.load(gzip.open(Path(__file__).with_name('portraits.json.gz')))
    art=json.loads((root/'art.json').read_text())
    data=collection.edition()
    for k,v in collection.upgrades().items():
        if v['review68']['decision']=='corrected':data[k]=v
    from monster import folk,brutes
    with gzip.open(root/'monster-plans.jsonl.gz','rt') as stream:
        refs={}
        for r in map(json.loads,stream):
            if r['family'] in ('orc','giant') and r['status']=='People' and 'M2_PRINCE' not in r['flags'] and 'M5_JONADAB' not in r['flags']:
                refs.setdefault(r['family'],r)
                if len(refs)==2:break
    for family,role in [('orc',folk.Person),('giant',brutes.Plate)]:
        for n in ('walking','working','stalking','talking','viking','principal','mischief','chiefbane','crowning','kingdom','outworking'):
            assert not role(dict(refs[family],name=n+' '+family),0).royal
        for n in ('king','queen','princess','emperor'):
            assert role(dict(refs[family],name=family+' '+n),0).royal
    counts=Counter()
    visited=set()
    titles=['walking','talking','stalking','working','shocking','viking','smoking','monkeykingdom','kingfisher','priceless','princely','principal','embossed','mischief','kingly','rulership']
    base=dict(phase=4,flags=[],generation=[],sound='MS_SILENT')
    for name in titles:
        assert not senses.royal(dict(base,name=name+' orc'))
    for title in ['orc king','gnome queen','emperor','princess','lichking','prince of ice']:
        assert senses.royal(dict(base,name=title))
        assert not senses.royal(dict(base,name=title,flags=['M5_JONADAB']))
    for word,decoy in [('ice','apprentice'),('ant','giant'),('bat','combat'),('rat','pirate'),('red','armored'),('elf','shelf'),('bow','rainbow'),('orc','torch'),('ring','spring'),('fire','firefly'),('axe','waxed')]:
        assert word not in senses.words(decoy)
    print('PASS royal titles, incidental substrings, invented names and elemental word boundaries.')
    with gzip.open(root/'monster-plans.jsonl.gz','rt') as f:
        for m in map(json.loads,f):
            if m['phase']==8:
                assert m['tile'] and (m['status']=='Special' or m['name']=='long worm tail')
                counts['display']+=1
                continue
            assert m['tile'],m['name']
            counts['ordinary slots']+=1
            key=m['key']
            need=(m['phase']==7 or 'G_UNIQ'in m['generation'] or 'M2_PNAME'in m['flags']
                  or m['sound'] in ('MS_BOSS','MS_LEADER','MS_RIDER','MS_NEMESIS') or
                  ('M5_JONADAB' not in m['flags'] and re.search('[A-Z]',m['name'])) or
                  re.search(r'(?i)(?<![a-z])(?:mini[ -]?)?boss(?:es)?(?![a-z])|bossatrice|(?:mini|sub)boss|\blegacy\b',m['name']+' '+m['note']))
            if need:assert key in fixed,m['name']
            if key not in data:continue
            assert key not in visited
            visited.add(key)
            t=data[key]
            assert all(m[k]==t[k] for k in ('family','name','phase','signature','traits_hash'))
            assert [m['name'],t['pixels']]==art[m['tile']] and t['note']==m['artist']
            assert not m.get('similar_art') and all(c in t['pixels'] for c in m['design']['inks']+[ANSI[m['color']]])
            counts[m['status']]+=1
            if key in fixed:
                assert 'attempt' not in t and m['status']=='Portrait' and t['reasons']==m['portrait_reasons']
                if not senses.private(m):raise AssertionError('Check protection '+m['name'])
                continue
            assert m['status']==LAYERS[m['phase']]
            assert paint(dict(m,slot=111111-m['slot'],tile=0),t['attempt'])==(t['pixels'],t['note']),m['name']
    assert visited==set(data) and counts=={'ordinary slots':49577,'display':96,'Portrait':8330,'Myth':5376,'Element':8493,'Oddity':4682},counts
    print('PASS 49,577 species and 96 special display records. All 8,330 fixed portraits have a protected key, complete palette, design note and no generator setting.')
    print('PASS all 18,551 ordinary 6.4 to 6.6 sprites replayed exactly after changing slot numbers.')
if __name__=='__main__':test(Path(sys.argv[1]))
