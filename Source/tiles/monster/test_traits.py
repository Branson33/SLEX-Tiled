"""Drawing-cue tests. Optional baseline arguments are FACTS.jsonl NATIVE_DIR.

The baseline test compares design instructions only. The separate pixel
audit checks finished artwork and is the authority on duplicate drawings.
"""
import argparse, gzip
import json
from pathlib import Path
import re
import tempfile
import unittest
if __package__:
    from . import traits
else:
    import traits

def brief(name='goobgorf shlig',family='ant',shape=None,**data):
    m=dict(slot=1234,key='unused',name=name,family=family,flags=[],size=2,color=15,
           ac=5,speed=12,mr=0,weight=2,attacks=[],sound='MS_SILENT',generation=[],
           resists=[],conveys=[],gear=[])
    m.update(data)
    return traits.design(m,{'shape':shape or family})

def details(d):return ' '.join(d['details']).lower()

class Tests(unittest.TestCase):
    def test_ink_mapping(self):
        for i in range(16):
            d=brief(color=i)
            self.assertRegex(''.join(d['inks']),r'^[A-LN-Z]+$')
        self.assertEqual(brief(color=0,host_color=8)['palette'][0],'black')
        self.assertEqual(brief(color=8)['palette'],['gray'])
        self.assertIn('unspecified',brief(color=18)['color_note'])
        self.assertEqual(brief('grey and red grue',color=2)['palette'],['gray','red'])
        self.assertEqual(brief('blue-red mold',color=5)['inks'],['E','D'])
        self.assertEqual(brief('blue-green fungus',color=6)['palette'],['blue','green'])
        self.assertEqual(brief('dark grey spore')['inks'],['R'])
        self.assertIn('spectr',brief(flags=['M4_MULTIHUED'])['color_note'])
        self.assertGreaterEqual(len(brief('rainbowfly')['inks']),5)
    def test_scoped_hues(self):
        d=brief('blue eyes white dragon','dragon')
        self.assertEqual(d['palette'],['white','blue'])
        self.assertIn('Blue on eyes',d['color_note'])
        self.assertIn('Red on eyes',brief('red eyes black dragon','dragon')['color_note'])
        self.assertIn('Purple on hair',brief('purple-haired raider','orc')['color_note'])
        self.assertIn('Gold on armor',brief('gold armor ant')['color_note'])
        self.assertIn('seam',brief('red-eyed creeper',flags=['M1_NOEYES'])['color_note'])
    def test_stability(self):
        base=brief()
        self.assertEqual(base,brief(slot=0,key='other'))
        self.assertEqual(base,brief('a different invented phrase',slot=50001))
        self.assertNotEqual(base['pose'],brief(speed=24)['pose'])
        self.assertNotEqual(base['pose'],brief(size=7)['pose'])
        self.assertEqual(brief(speed=0)['pose'],brief(speed=18,flags=['M3_NONMOVING'])['pose'])
    def test_anatomy(self):
        d=brief('wingless bird','bat','bird',attacks=[['AT_BITE','AD_PHYS',1,2]])
        self.assertIn('wingless',details(d))
        self.assertIn('beak',details(d))
        self.assertNotIn('muzzle',details(d))
        self.assertIn('single wing',details(brief('one-winged bat','bat')))
        self.assertNotIn('wing',details(brief('floating sphere','eye',flags=['M1_FLY'])))
        d=brief('principal bongo','spider',flags=['M1_NOHEAD','M1_NOEYES'],attacks=[['AT_GAZE','AD_COLD',2,5]])
        self.assertIn('slit',details(d));self.assertNotIn('eye',details(d))
        self.assertTrue(d['warnings'])
        d=brief('blind blob','blob',flags=['M1_NOLIMBS'],attacks=[['AT_KICK','AD_FIRE',2,5]])
        self.assertIn('impact',details(d));self.assertNotIn('kick',details(d))
        self.assertIn('flame',details(d))
        self.assertTrue(brief('twenty-headed hydra','dragon','hydra')['warnings'])
    def test_physical_identity(self):
        self.assertIn('mandibles',details(brief('giant fire ant',attacks=[['AT_BITE','AD_FIRE',3,12]])))
        self.assertIn('fangs',details(brief('ice spider','spider',attacks=[['AT_BITE','AD_COLD',3,4]])))
        self.assertNotIn('flame',details(brief(resists=['MR_FIRE'])))
        self.assertIn('acid drip',details(brief(attacks=[['AT_NONE','AD_ACID',0,4]])))
        self.assertIn('staircase',details(brief('trainant',attacks=[['AT_BITE','AD_TRAI',1,3]])))
        self.assertIn('narrow',details(brief('small ant')))
        self.assertNotIn('sword',details(brief(attacks=[['AT_WEAP','AD_PHYS',2,4]])))
        self.assertIn('makemon.c PISTOL',brief('real soldier ant',gear=['PISTOL'])['evidence'])
        self.assertNotIn('fighting side',details(brief('real soldier ant',gear=['PISTOL'])))
        self.assertIn('impact',details(brief('disembodied knife','golem',flags=['M1_NOHANDS'],attacks=[['AT_WEAP','AD_PHYS',2,4]])))
        self.assertNotIn('shield',details(brief('mithril beetle',ac=-10)))
        self.assertTrue(brief(flags=['M5_RANDOMIZED'])['warnings'])
    def test_paired_shape_cues(self):
        for family,colors in [('dragon','gray silver orange white black green red blue yellow'),('unicorn','black gray white')]:
            marks={tuple(brief(hue+' '+family,family)['details']) for hue in colors.split()}
            self.assertEqual(len(marks),len(colors.split()))
        self.assertNotEqual(details(brief('two of diamonds','wallmonst','card')),
                            details(brief('three of diamonds','wallmonst','card')))
    def test_direct_gear(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            (root/'src').mkdir();(root/'include').mkdir()
            (root/'include'/'pm.h').write_text('#define PM_THREE 2\n#define PM_ONE 0\n#define PM_TWO 1\n')
            (root/'include'/'onames.h').write_text('#define PISTOL 3\n#define BULLET 4\n#define AXE 5\n')
            (root/'src'/'makemon.c').write_text("""
m_initweap(mtmp)
{
    // if(mm==PM_TWO) mongets(mtmp, AXE);
    if(mm!=PM_TWO) mongets(mtmp, AXE);
    if(ptr == &mons[PM_ONE] || ptr==&mons[PM_TWO]){
       mongets(mtmp, PISTOL);
       if(rn2(3)) m_initthrow(mtmp, BULLET, 4);
       m_initthrow(mtmp, BULLET, 4);
    }
}
m_initinv(mtmp)
{
    if(mtmp->data==&mons[PM_THREE]) mongets(mtmp, AXE);
    if(mm == PM_ONE) mongets(mtmp, rn2(2) ? AXE : PISTOL);
    /* if(mm==PM_TWO) mongets(mtmp, AXE); */
    if(mm == PM_TWO) mongets(mtmp, NOT_AN_ITEM);
}
""")
            self.assertEqual(traits.gear(root),{0:['PISTOL','BULLET'],1:['PISTOL','BULLET'],2:['AXE']})

def baseline(path,native):
    if __package__:
        from . import form
    else:
        import form
    gear=traits.gear(native)
    total=0; modes=set(); effects=set(); shown=set(); plans=set()
    with (gzip.open(path,'rt',encoding='ascii') if path.suffix=='.gz' else path.open(encoding='ascii')) as src:
        for row in src:
            m=json.loads(row)
            m['gear']=gear.get(m['slot'],[])
            f=form.classify(m)
            d=traits.design(m,f)
            if not (d['pose'] and 1<=len(d['details'])==len(d['evidence'])<=4 and
                    all(e for e in d['details']) and re.fullmatch('[A-LN-Z]+',''.join(d['inks']))):
                raise ValueError('Incomplete or invalid drawing plan at '+m['name'])
            if m['name']=='real soldier ant' and 'PISTOL' not in m['gear']:raise ValueError('Missing pistol')
            if 'M1_NOEYES' in m['flags'] and 'focused eye' in details(d):raise ValueError('Contradictory gaze')
            if 'M1_NOHEAD' in m['flags'] and 'bite notch into the muzzle' in details(d):raise ValueError('Unexpected muzzle')
            if 'M1_NOLIMBS' in m['flags'] and 'high kick' in details(d):raise ValueError('Unexpected leg')
            if 'M1_NOHANDS' in m['flags'] and 'fighting side' in details(d):raise ValueError('Hand requirement')
            modes.update(t for t,g,_,_ in m['attacks'])
            effects.update(g for t,g,_,_ in m['attacks'])
            plans.add((f['shape'],f['outline'],d['pose'],*d['details']))
            if m['gear']:shown.add(m['slot'])
            total+=1
    if not (total==49673 and modes==set(traits._ACTION) and effects==set(traits._EFFECT)|{'AD_PHYS'}):
        raise ValueError('Expected the bundled SLEX table for this check.')
    print('PASS',total,'plans,',len(modes),'attack modes,',len(effects),'damage codes,',len(shown),'gear leads,',len(plans),'distinct outline and cue combinations before color.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('facts',type=Path,nargs='?')
    cli.add_argument('native',type=Path,nargs='?')
    args=cli.parse_args()
    if bool(args.facts)!=bool(args.native):cli.error('Supply both arguments or neither.')
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    if not unittest.TextTestRunner().run(suite).wasSuccessful():raise SystemExit(1)
    if args.facts:baseline(args.facts,args.native)
