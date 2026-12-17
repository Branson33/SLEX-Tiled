"""Exercise silhouette recognition and source invariants.

Run 'python3 test_form.py' for isolated fixtures. Pass the optional
Workshop/monster-plans.jsonl.gz to replay the compiled data as well.
"""
from collections import Counter
import argparse
import gzip
import json
from pathlib import Path
import re

if __package__:
    from . import form
else:
    import form


def check(ok, msg):
    if not ok:
        raise AssertionError(msg)


def sample(family,name,*flags,sound='MS_SILENT',attacks=()):
    return form.classify(dict(family=family,name=name,flags=flags,sound=sound,attacks=attacks))


def scenarios():
    for f,shape in form._DEFAULT.items():
        item=sample(f,'goobgorf shlig')
        check(item['shape']==shape and item['method']=='family' and item['outline'], f)
    for f,name,target in [
        ('ant','giant dragonfly','dragonfly'),
        ('ant','giant grasshopper','grasshopper'),
        ('ant','giant mantis','mantis'),
        ('ant','worker ant','ant'),
        ('ant','red firefly','firefly'),
        ('ant','vigilant','ant'),
        ('dog','fox','fox'),
        ('dog','foxglove','hound'),
        ('eye','camera eye','camera'),
        ('dragon','two-headed dragon','dragon'),
        ('dragon','three-headed hydra','hydra'),
        ('lizard','salamander','newt'),
        ('eel','hammerhead shark','hammerhead'),
        ('eel','jellyfish','jellyfish'),
        ('flyfish','jumping kraken','kraken'),
        ('spider','metallic yellow centipede','centipede'),
        ('wallmonst','two of clubs','card'),
        ('fungus','warp patch','warp patch'),
        ('fungus','checkered force patch','force patch'),
        ('fungus','lich lichen','lichen'),
        ('bad_food','mushroom patch','mushroom patch'),
        ('zombie','dragon zombie','dragon'),
        ('zombie','rat zombie','rat'),
        ('zombie','bat zombie','bat'),
        ('mummy','ant mummy','ant'),
        ('mummy','definitely not orc mummy','mummy'),
        ('mummy','modron monodrone','monodrone'),
        ('vortex','vipertex','viper'),
        ('vortex','viportex','serpent whirl'),
        ('worm_tail','long worm tail','worm tail'),
        ('worm_tail','The dragon breath hits percenti!','special slot'),
    ]:
        got=sample(f,name)
        check(got['shape']==target,(f,name,target,got))
    check(sample('dog','foxglove')['method']=='family','substring fox')
    check(sample('ant','vigilant')['method']=='family','substring ant')
    check(sample('spider','acrobat','M5_JONADAB','M4_BAT')['shape']=='spider','mixed generator signals')
    check(sample('spider','plof anje','M4_SANDALS')['shape']=='shoe spider','wearer')
    check(sample('spider','tiny sandal',sound='MS_SHOE')['shape']=='sandal','shoe')
    check(sample('jelly','Pondrewanon','M1_HUMANOID')['shape']=='humanoid','humanoid class exception')
    check(sample('mimic','round tuit','M4_BAT')['shape']=='bat','bat class exception')
    check(sample('lizard','sqaaker','M1_AMPHIBIOUS')['shape']=='frog','amphibian reading')
    for f,a,b in [('dragon','baby dragon','adult dragon'), ('dragon','young dragon','ancient dragon'),
                  ('ant','worker ant','soldier ant'), ('naga','red naga hatchling','red naga'),
                  ('snake','two-headed snake','three-headed snake'),
                  ('spider','zebra spider','frostbite spider')]:
        check(sample(f,a)['outline']!=sample(f,b)['outline'],(a,b))
    check('20 heads' in sample('dragon','twenty-headed hydra')['outline'],'large head counts')
    check('1 wing' in sample('bat','one-winged bat')['outline'],'one wing')
    check('2 heads' in sample('dragon','two-headed dragon')['outline'],'two heads')
    check('2 heads' not in sample('dragon','double acid dragon',attacks=[['AT_BITE','AD_ACID',1,1]]*2)['outline'],'bites are not heads')
    check(sample('dog','red wolf')['outline']==sample('dog','blue wolf')['outline'],'recolour credited as a new geometry')
    check(sample('ant','strange phrase','M5_JONADAB')['outline']!=
          sample('ant','strange phrase','M5_JONADAB','M1_SLITHY')['outline'],'generated phrase ignored anatomy')
    print(f'PASS {len(form._DEFAULT)} family fallbacks, whole words, unusual families, hybrids, stages, counts and palette-only ties.')


def replay(path):
    shapes=Counter()
    methods=Counter()
    families=set()
    outlines=set()
    openfile=gzip.open if path.suffix=='.gz' else open
    forbidden={
        'M1_NOHEAD':re.compile(r'\b(head|face|neck|chin|jaw|beard|skull|muzzle)\b',re.I),
        'M1_NOEYES':re.compile(r'\b(eyes?|iris|pupil)\b',re.I),
        'M1_NOLIMBS':re.compile(r'\b(arms?|legs?|forelegs?|forearms?)\b',re.I),
    }
    with openfile(path,'rt',encoding='utf8') as src:
        for line in src:
            m=json.loads(line)
            d=form.classify(m)
            if 'form' in m:
                check(m['form']==d,('stale plan',m['slot'],m['name']))
            check(d==form.classify(dict(m,slot=m['slot']+7,color=(m['color']+1)%16)),('slot or colour bias',m['name']))
            check(d['method'] in ('name','traits','family') and d['outline'] and d['basis'],m['slot'])
            check(d['shape'] in form._SHAPES,('new class needs a plan',m['family'],m['name']))
            for flag,rx in forbidden.items():
                if flag in m['flags']:
                    check(not rx.search(d['outline']),(flag,m['name'],d))
            families.add(m['family'])
            shapes[d['shape']]+=1
            methods[d['method']]+=1
            outlines.add(d['outline'])
    check(shapes and families,'empty roster')
    print(f'PASS {sum(shapes.values())} records, {len(families)} families, {len(shapes)} active plans, {len(outlines)} distinct outline texts. {dict(methods)}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plans',nargs='?',type=Path)
    args=parser.parse_args()
    scenarios()
    if args.plans:
        replay(args.plans)
