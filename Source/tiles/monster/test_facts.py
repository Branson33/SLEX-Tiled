"""Regression checks for compiled MON evidence. Run after a full build.

    python3 test_facts.py /path/to/original/stage [/path/to/shifted/stage]

The optional second stage is built with Source/make_fixture.py. No save
files are opened. These baseline counts intentionally pin the 5.2 source.
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import tempfile

import facts


def records(stage):
    return facts.load(stage/'native',stage/'SLASHEM-Extended-master',
                      stage/'Workshop/catalog.tsv')


def rejected(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('Corrupt data passed verification')


def tamper(stage):
    obj=facts.Coff(stage/'SLASHEM-Extended-master/build/monst.o')
    with tempfile.TemporaryDirectory() as folder:
        it=facts.host_rows(stage/'native',Path(folder))
        name,host=next(it)
        it.close()
    facts.crosscheck(0,name,host,obj)
    rejected(lambda:facts.crosscheck(0,name+b'?',host,obj))
    rejected(lambda:facts.validate_layout(obj,49672))
    obj.data=bytearray(obj.data)
    # All six attack slots, including unused slots and high bits on every
    # flag bank. Padding bytes are irrelevant and omitted intentionally.
    changes = [*range(8,46),*range(48,53),*range(56,105)]
    for pos in changes:
        obj.data[obj.base+pos]^=0x80
        rejected(lambda:facts.crosscheck(0,name,host,obj))
        obj.data[obj.base+pos]^=0x80
    obj.data[-1]^=1
    rejected(lambda:facts.validate_layout(obj,49673))
    print('PASS rejected incorrect name, count, sentinel and',len(changes),'one-byte Windows table corruptions')


def baseline(stage):
    tamper(stage)
    assert facts.notes(b'MON("/*name*/", S_A, /* first */ /* second */\n'
                       b'MON("Y", S_B, /* multi\n * line */\n'
                       b'MON("X", S_C, // hello\n')=={1:'first second',2:'multi line',4:'hello'}
    stats=Counter()
    labels={}
    keys={}
    for i,r in enumerate(records(stage)):
        key=r['key']
        assert i==r['slot'] and key not in keys
        keys[key]=(i,r['pm'],r['traits_hash'],r['runtime_fields'])
        assert len(r['raw_flags'])==10
        assert len(r['attacks'])==len(r['attack_slots'])<=6
        assert sorted(set(r['attack_slots']))==r['attack_slots']
        assert all(1<=p<=6 for p in r['attack_slots'])
        assert all(m.startswith('AT_') and t.startswith('AD_') for m,t,d,n in r['attacks'])
        assert not set(r['generation'])&{'G_EXTINCT','G_GONE','G_KNOWN','G_GENOD','G_FREQ'}
        assert r['frequency']==r['raw_generation']&0x7f
        stats['attacks']+=len(r['attacks'])
        stats['passives']+=any(a[0]=='AT_NONE' for a in r['attacks'])
        stats['holes']+=r['attack_slots']!=list(range(1,len(r['attacks'])+1))
        stats['notes']+=bool(r['note'])
        stats['anomalies']+=bool(r['misplaced_flags'])
        stats['black']+=r['color']==0 and r['host_color']==8
        stats['runtime']+=bool(r['runtime_fields'])
        stats['runtime_attacks']+='mattk' in r['runtime_fields']
        stats['runtime_color']+='mcolor' in r['runtime_fields']
        stats['runtime_name']+='mname' in r['runtime_fields']
        if r['pm'][3:] in {
            'SMALL_ANT','ACID_BLOB','YUKI_STEALESIA','BLOATFLY','RED_DRAGON',
            'GOBLIN_THIEF','MAIL_DAEMON','METAL_FIRE_ANT','TRACKER_JACKER',
            'UNTIED_ROLL_ROTTER','DAMNED_PIRATE','HUMAN','FARMER_MAGGOT','MEDUSA',
            'ASMODEUS','DEATH','NITROHACK_HORROR'}:
            labels[r['pm'][3:]]=r
    assert stats==dict(attacks=140582,passives=9636,holes=2,notes=4408,anomalies=13,black=4674,
                       runtime=358,runtime_attacks=340,runtime_color=24,runtime_name=30),stats
    assert len(keys)==49673 and labels['FARMER_MAGGOT']['slot']==49672
    ant=labels['SMALL_ANT']
    assert ant['symbol']=='a' and ant['attacks']==[['AT_BITE','AD_PHYS',1,1]]
    assert ant['frequency']==12 and ant['generation']==['G_GENO']
    assert 'M1_NOHANDS' in ant['flags'] and 'M1_NOLIMBS' not in ant['flags']
    assert 'M1_OMNIVORE' not in ant['flags'] and 'M1_OMNIVORE' in labels['HUMAN']['flags']
    acid=labels['ACID_BLOB']
    assert 'M1_NOLIMBS' in acid['flags'] and acid['attacks']==[['AT_NONE','AD_ACID',1,8]]
    assert labels['YUKI_STEALESIA']['attack_slots']==[1,2,4]
    assert labels['BLOATFLY']['note']=='spawns with carcosan sting and 20 carcosan bolts'
    assert labels['GOBLIN_THIEF']['source_sound']=='MS_ORC'
    assert labels['GOBLIN_THIEF']['misplaced_flags']==[['M2_ORC',1]]
    assert 'M6_0x00000100' in labels['DAMNED_PIRATE']['flags']
    assert labels['RED_DRAGON']['attacks'][0]==['AT_BREA','AD_FIRE',6,6]
    assert 'MR_FIRE' in labels['RED_DRAGON']['resists']
    assert 'M2_MAGIC' in labels['RED_DRAGON']['flags']
    assert 'M1_METALLIVORE' in labels['METAL_FIRE_ANT']['flags']
    assert 'M3_FREQ_UNCOMMON10' in labels['UNTIED_ROLL_ROTTER']['flags']
    assert 'MR_HITASFOUR' in labels['TRACKER_JACKER']['resists']
    assert labels['MAIL_DAEMON']['slot']==42595 and not labels['MAIL_DAEMON']['attacks']
    assert 'G_UNIQ' in labels['MEDUSA']['generation']
    assert labels['ASMODEUS']['runtime_fields']==['mattk']
    assert labels['DEATH']['runtime_fields']==['mflags2','mflags3']
    assert 'mlevel' not in labels['NITROHACK_HORROR']['runtime_fields'] # commented out
    assert 'msize' in labels['NITROHACK_HORROR']['runtime_fields']
    assert not ant['runtime_fields']
    print('PASS',len(keys),'monster records,',stats['attacks'],'attacks, passives, holes, masks, aliases, colors and notes')
    return keys


def shifted(stage,keys):
    expected=keys.copy()
    added=[]
    for r in records(stage):
        if r['key'] not in expected:
            added.append((r['slot'],r['name']))
            continue
        old,pm,traits,runtime=expected.pop(r['key'])
        assert r['pm']==pm and r['traits_hash']==traits and r['runtime_fields']==runtime
        assert r['slot']==old+(old>=1)
    assert added==[(1,'copper test ant')] and not expected
    print('PASS every original monster rematched after insertion, all compiled trait hashes retained')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without Python optimization for regression assertions.')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('original',type=Path)
    parser.add_argument('fixture',type=Path,nargs='?')
    args=parser.parse_args()
    rows=baseline(args.original)
    if args.fixture:
        shifted(args.fixture,rows)
