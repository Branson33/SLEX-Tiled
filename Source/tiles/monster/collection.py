"""Hand-pixeled plates. Use family and exact visible name, never a slot."""
import json, re
from pathlib import Path
from . import crawlers, beasts, oddities, company

def studies():
    chosen={}
    for artist in (crawlers,beasts,oddities,company):
        for key,(p,note) in artist.drawings().items():
            if key in chosen or not re.fullmatch('[A-Z]{256}',p) or len(set(p))<3 or not note.strip():
                raise ValueError('Bad or duplicate monster plate '+str(key))
            chosen[key]=(p,note)
    return chosen

def apply(rows,art,mapping,signatures,registry,key):
    # Append after all older layers so the original 5.2 numbers remain stable.
    frames=studies()
    new=edition()
    revised=upgrades()
    for key0 in new.keys() & revised.keys():
        if 'reasons' in new[key0] or revised[key0]['review68']['decision']!='corrected':
            raise ValueError('Protected portrait or unexpected reassignment '+key0)
        new[key0]=revised[key0]
    original=json.loads(Path(__file__).parents[1].joinpath('baseline.json').read_text())
    for r in rows:
        if r[0]!='monster':continue
        pair=(r[4],r[2])
        k=key(r)
        tile,state,n=mapping[k]
        if state in ('Reviewed','Blocked','Changed'):continue
        previous=registry.appearance(k,signatures[k]) if registry else None
        if previous and previous[0]=='Study':
            pixels=previous[1]
            if pair in frames and frames[pair][0]!=pixels:
                raise ValueError('A published design was edited in place: '+r[2])
        elif pair in frames and k in original and original[k][0]==signatures[k] and state=='Missing':
            pixels=frames[pair][0]
        else:continue
        if n!=1 or tile:raise ValueError('Review monster binding for '+r[2])
        if k not in new:mapping[k]=(len(art),'Study',n)
        art.append([r[2],pixels])
    # A separate pass preserves all earlier tile IDs on the bundled source.
    for number,layer,plates in ((1,'Fauna',fauna()),(2,'People',expansion(2)),(3,'Undead',expansion(3))):
        for r in rows:
            if r[0]!='monster':continue
            k=key(r)
            row=plates.get(k)
            tile,state,n=mapping[k]
            if not row or state in ('Reviewed','Blocked','Changed'):continue
            if (r[4],r[2],signatures[k])!=(row['family'],row['name'],row['signature']):
                raise ValueError('Review modified monster before binding '+r[2])
            previous=registry.appearance(k,signatures[k]) if registry else None
            if k in new:
                art.append([r[2],row['pixels']])
                continue
            if k in revised:
                update=revised[k]
                if update['status']!=layer or update['review68']['before']!=row['pixels']:
                    raise ValueError('Historical tile mismatch '+r[2])
                row=update
            if previous and previous!=(layer,row['pixels']):
                raise ValueError('Existing monster drawing conflict for '+r[2])
            if n!=1 or tile or state not in ('Missing','Ambiguous'):
                raise ValueError('Non-unique monster assignment for '+r[2])
            mapping[k]=(len(art),layer,n)
            art.append([r[2],row['pixels']])

    # Keep historical sprites addressable at their original indices. Only
    # the new binding is active. Edits and quarantined rows take precedence.
    for r in rows:
        if r[0]!='monster':continue
        k=key(r)
        row=new.get(k)
        tile,state,n=mapping[k]
        if not row or state in ('Reviewed','Blocked','Changed'):continue
        if (r[4],r[2],signatures[k])!=(row['family'],row['name'],row['signature']):
            raise ValueError('Unreviewed monster identity change '+r[2])
        layer='Portrait' if 'reasons' in row else {4:'Myth',5:'Element',6:'Oddity'}[row['phase']]
        prior=registry.appearance(k,signatures[k]) if registry else None
        if prior and prior!=(layer,row['pixels']):
            raise ValueError('Published art mismatch '+r[2])
        if n!=1 or (tile and (state!='Candidate' or row.get('previous')!='Candidate')):
            raise ValueError('Conflicting monster identity '+r[2])
        mapping[k]=(len(art),layer,n)
        art.append([r[2],row['pixels']])

    # The historical NetHack sheet also serves unrelated contexts, including
    # object and player fallback. Never edit it in place for a monster.
    for r in rows:
        if r[0]!='monster':continue
        k=key(r)
        row=revised.get(k)
        if not row or row['status'] not in ('Special','Heritage'):continue
        tile,state,n=mapping[k]
        if state in ('Reviewed','Blocked','Changed'):continue
        if n!=1 or (r[4],r[2],signatures[k])!=(row['family'],row['name'],row['signature']):
            raise ValueError('Review special or legacy monster identity '+r[2])
        previous=registry.appearance(k,signatures[k]) if registry else None
        if previous and previous!=(row['status'],row['pixels']):
            raise ValueError('Special or legacy artwork drift '+r[2])
        if tile and (row['status']=='Special' or state not in ('Candidate','Recipe')):
            raise ValueError('Unexpected existing binding for '+r[2])
        mapping[k]=(len(art),row['status'],n)
        art.append([r[2],row['pixels']])

def upgrades():
    import gzip
    from collections import Counter
    with gzip.open(Path(__file__).with_name('reviews.json.gz'),'rt',encoding='ascii') as f:
        data=json.load(f)
    counts=Counter(r['status'] for r in data.values())
    if counts!={'Fauna':6545,'People':6144,'Undead':9388,'Special':95,'Heritage':175,'Oddity':1}:
        raise ValueError('Incomplete Phase 6.8 drawing archive '+str(counts))
    for k,r in data.items():
        v=r['review68']
        if not (re.fullmatch('[0-9a-f]{24}',k) and re.fullmatch('[A-Z]{256}',r['pixels'])
                and 'M'in r['pixels'] and len(set(r['pixels']))>=3 and r['note'].strip()
                and (v['before']==r['pixels'])==(v['decision']=='retained')):
            raise ValueError('Bad 6.8 decision '+k)
    return data

def edition():
    """The updater reads final pixels. No generation runs during updates."""
    import gzip
    out={}
    for filename,count,fixed in [('portraits',8330,True),('ordinary',18551,False)]:
        with gzip.open(Path(__file__).with_name(filename+'.json.gz'),'rt',encoding='ascii') as src:
            rows=json.load(src)
        if len(rows)!=count:raise ValueError('Incomplete '+filename+' archive')
        for k,v in rows.items():
            if (k in out or not re.fullmatch('[0-9a-f]{24}',k) or
                not re.fullmatch('[A-Z]{256}',v['pixels']) or 'M' not in v['pixels'] or
                len(set(v['pixels']))<3 or not v['note'].strip() or
                fixed!=bool(v.get('reasons')) or fixed==('attempt' in v)):
                raise ValueError('Bad '+filename+' entry '+k)
            out[k]=v
    return out

def expansion(number):
    import gzip
    data=json.loads(gzip.decompress(Path(__file__).with_name('cast.json.gz').read_bytes()))
    if len(data)!=18279:raise ValueError('Incomplete 6.2 and 6.3 archive')
    rows={k:r for k,r in data.items() if r['phase']==number}
    if len(rows)!={2:6920,3:11359}[number]:raise ValueError('Bad expansion count')
    for k,r in rows.items():
        if not (re.fullmatch('[0-9a-f]{24}',k) and re.fullmatch('[A-Z]{256}',r['pixels'])
                and 'M' in r['pixels'] and len(set(r['pixels']))>=3 and r['note'].strip()):
            raise ValueError('Invalid monster drawing '+k)
    return rows

def fauna():
    import gzip
    src=Path(__file__).with_name('fauna.json.gz')
    data=json.loads(gzip.decompress(src.read_bytes()))
    if len(data)!=7090:raise ValueError('Incomplete 6.1 plate archive')
    for k,r in data.items():
        if not (re.fullmatch('[0-9a-f]{24}',k) and re.fullmatch('[A-Z]{256}',r['pixels'])
                and 'M' in r['pixels'] and len(set(r['pixels']))>=3 and r['note'].strip()):
            raise ValueError('Invalid animal plate '+k)
    return data
