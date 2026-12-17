"""Reference checks for the original 6.8 edition. Argument is the Workshop or Audit directory."""
from review68 import *
from monster import collection
def main(path):
    data=collection.upgrades()
    protected=collection.edition()
    counts=Counter()
    art=json.loads((path/'art.json').read_text('utf8'))
    seen=set()
    flagged=0
    choices=0
    lookup={}
    with gzip.open(path/'monster-plans.jsonl.gz','rt') as f:
        for m in map(json.loads,f):
            k=m['key']
            assert k not in seen and m['tile'] and not m.get('similar_art')
            seen.add(k)
            p=art[m['tile']][1]
            if m['status']=='Portrait':
                assert k not in data and p==protected[k]['pixels'] and 'review68' not in m
                try:check_identity(m)
                except ValueError:pass
                else:raise ValueError('Portrait admitted to selector')
                counts['portrait']+=1
            lookup[m['name']]=m.get('artist','').casefold()
            if k not in data:
                assert 'review68' not in m and m['status'] not in GROUP
                continue
            r=data[k];v=r['review68']
            assert v==m['review68'] and p==r['pixels'] and m['artist']==r['note']
            assert ink(m,p)
            counts[v['decision']]+=1
            if m['status'] in GROUP:
                check_identity(m)
                old=v['before']
                former=score(m,old,v['before_note'])
                now=score(m,p,m['artist'])
                assert list(former)==v['components_before'] and list(now)==v['components_after'],m['name']
                assert v['tested']==(16 if former[-1]<25 else 48)
                choices+=v['tested']
                assert now[-1]<25 and now[-1]<=former[-1],m['name']
                if former[-1]>=25:flagged+=1
                if v['decision']=='retained':
                    assert v['pose'] is None and former==now and p==old
                else:
                    assert v['selected_score']-v['previous_score']>=(1 if former[-1] else 5)
                    assert clean_mask(old)[0] not in clean_mask(p) and 0<=v['pose']<v['tested']
            elif m['status']=='Special':
                assert not v['before'] and not v['tested'] and m['family']=='worm_tail'
            elif m['status']=='Heritage':assert v['before'] and v['before']!=p
            else:assert m['name']=='rainbow ogre' and v['decision']=='corrected'
    assert counts==dict(refined=10754,retained=11323,portrait=8330,special=95,heritage=175,corrected=1)
    assert choices==357424 and flagged==131 and len(seen)==49673
    for name,wrong in [('police dog','frost'),('kaleidoscope ant','terminal'),('terror fly','terminal'),('walking orc','crown'),
        ('gnome researcher','bow'),('searcher','archer'),('magenta ogre','staff'),('burgundy giant','rifle'),
        ('double image','wizard'),('secretary','agent'),('magenta draconian','orb staff'),
        ('sin image','book'),('damager ghost','book'),('damage liner','book'),('rainbow ogre','bow'),
        ('rainbow zombie','bow'),('rainbow to','bow'),('unbalanced vampire','spear')]:
        assert lookup[name] and not re.search(r"\b"+re.escape(wrong)+r"\b",lookup[name]),(name,lookup[name])
    for name,right in [('orc king','crown'),('walking orc','sling'),('gnome researcher','sabre'),('elbow troll','bow'),
        ('elbow devil','bow'),('corpse-candle','taper'),('backwheel sculpin','radiating spines')]:
        assert right in lookup[name],(name,lookup[name])
    print('PASS 22,077 drawing decisions, 357,424 candidate renders logged, 131 high-penalty cases improved, 8,330 fixed portraits excluded from pose selection.')
    print('PASS 18 name decoys and seven positive checks on assigned sprites, including source-backed weapons and royal titles.')
if __name__=='__main__':main(Path(sys.argv[1]))
