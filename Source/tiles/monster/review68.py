"""Offline Phase 6.8 comparison of 6.1–6.3 drawings and new candidates.

The game and the update builder read finished drawings. This module is
only used in art production and by the independent replay tests.
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import csv,gzip,importlib,json,multiprocessing as mp,re,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from monster import audit,cast,frontier,generate,motion,senses
from monster.silhouette import Index
from pigment import ANSI

GROUP={'Fauna':'wild68','People':'town68','Undead':'shade68'}
SIZES={'Fauna':6545,'People':6144,'Undead':9388}
TRAITS=('name','family','phase','signature','traits_hash')
@lru_cache(None)
def artist(status):
    return importlib.import_module('monster.'+GROUP[status])

def check_identity(m):
    # Absence of a title in the spelling alone is never sufficient.
    if (m['status'] not in GROUP or m['phase'] not in (1,2,3)
          or 'G_UNIQ' in m['generation'] or 'M2_PNAME' in m['flags']
          or m['sound'] in ('MS_BOSS','MS_NEMESIS','MS_LEADER','MS_RIDER')
          or ('M5_JONADAB' not in m['flags'] and re.search('[A-Z]',m['name']))
          or re.search(r'(?i)(?<![a-z])(?:mini[ -]?)?boss(?:es)?(?![a-z])|bossatrice|(?:mini|sub)boss|\blegacy\b',m['name']+' '+m['note'])):
        raise ValueError('Not a reviewed ordinary monster '+m['name'])

def ink(m,p):
    return (len(p)==256 and re.fullmatch('[A-Z]+',p) and 12<=256-p.count('M')<256
            and len(set(p))>=3 and all(c in p for c in m['design']['inks']+[ANSI[m['color']]]))

def finish(p,m):
    p=cast.lighting(p,m)
    inks=list(dict.fromkeys(m['design']['inks']+[ANSI[m['color']]]))
    if len(inks)<5:return generate.tint(p,m)
    # The old spectrum filled most of the interior, obscuring the face
    # and a carried item. Run a sash through the center of the body.
    # Keep the brightest glints, black contours and open spaces visible.
    solid=[i for i,c in enumerate(p) if c not in 'MA']
    if not solid:return generate.tint(p,m)
    cx=sum(i%16 for i in solid)/len(solid)
    cy=sum(i//16 for i in solid)/len(solid)
    def priority(i):
        x=i%16-cx
        y=i//16-cy
        return (p[i]=='N',abs(x*.46+y)+abs(x)*.18,i)
    # Use bright/light-to-dark neighbors and preserve natural shading
    # outside the band. Saturated hues always get a complete swatch.
    width=min(len(solid),max(len(inks),min(3*len(inks),len(solid)//3)))
    if width<len(inks):return generate.tint(p,m)
    stripe=sorted(sorted(solid,key=priority)[:width],key=lambda i:2*(i%16)-i//16)
    out=list(p)
    for j,i in enumerate(stripe):out[i]=inks[j*len(inks)//width]
    return ''.join(out)

def pose(m,j):
    check_identity(m)
    p,note=artist(m['status']).draw(m,j)
    # Reserve effect silhouettes for a creature actually capable of the
    # corresponding ranged attack. Do not infer limbs from the attack.
    if j%8==7 and any(k in ('AT_BREA','AT_SPIT','AT_MAGC','AT_BEAM') and
                      e in ('AD_FIRE','AD_COLD','AD_ELEC','AD_ACID','AD_MAGM')
                      for k,e,_,_ in m['attacks']) and m['family'] not in ('eye','mimic','trove','turret'):
        p,note=motion.animate(p,note,m,j)
    p=finish(p,m)
    if not ink(m,p) or not note.strip():raise ValueError((m['name'],j,'Bad pose'))
    return p,note

def clean_mask(p):
    return tuple(v for v,_ in audit.variants(p))

def score(m,p,note):
    # Compare the exact same metrics for a published tile and a proposal.
    # The 6.7 score measures figure size, light/dark balance, contour and
    # clipped pixels. Inspect native pixel clusters separately. Disfavor
    # thin dither, lost primary colors and an unbroken slab of black.
    base=frontier.clarity(p,m)
    primary=m['design']['inks'][0]
    area=256-p.count('M')
    color=min(8,p.count(primary)*80//area)
    if len(m['design']['inks'])>1:
        color=(color+min(8,2*min(p.count(c) for c in m['design']['inks'])))//2
    strips=Counter()
    for line in (p[y:y+16] for y in range(0,256,16)):
        for c,n in re.findall(r'([A-Z])(\1+)',line):
            if c!='M':strips[c]+=len(n)
    if primary!='A':
        color-=min(14,max(0,p.count('A')*100//area-54))
    # A small connected region at native size is stronger than many
    # unrelated single-pixel marks. Preserve bright points for the eyes.
    bands=sum(c!='A' and n>=2 for c,n in strips.items())
    visible=sum(n for c,n in strips.items() if c!='A' and cast.FIELD[c]>=52)
    clusters=min(10,bands*3)+min(6,visible//3)
    anatomy=artist(m['status']).penalty(m,p,note)
    if not (0<=anatomy<=100):raise ValueError(('Invalid penalty',anatomy))
    return (base,color,clusters,anatomy)

def distance_cost(overlap):
    return max(0,overlap-810)//8+max(0,overlap-870)//5

def total(t,overlap=0):
    return sum(t[:3])-t[3]-distance_cost(overlap)

def base_record(m):
    return {k:m[k] for k in TRAITS}

def propose(m,index):
    old=m['before'];old_note=m['artist']
    assert ink(m,old)
    old_score=score(m,old,old_note)
    before=m.get('closest',[0,0])[1]
    bar=total(old_score,before)
    # Ties favor the shipped design. For a flagged name or body error
    # require an actual improvement in the anatomy penalty.
    needed=bar+(1 if old_score[3] else 5)
    old_masks=clean_mask(old)
    seen={}; tested=0
    for j in range(48 if old_score[3]>=25 else 16):
        p,note=pose(m,j);tested+=1
        mask=clean_mask(p)
        if min(mask)==min(old_masks):continue
        rank=score(m,p,note)
        value=total(rank)
        if rank[3]>old_score[3] or (old_score[3]>=25 and rank[3]>=old_score[3]):continue
        # Never pay for a small change of color with a badly clipped pose.
        if rank[0]<old_score[0]-max(4,old_score[3]-rank[3]):continue
        key=min(mask)
        row=(value,-j,p,note,rank,mask)
        if key not in seen or row>seen[key]:seen[key]=row
    results=[]
    best=-1000
    for value,neg,p,note,rank,mask in sorted(seen.values(),reverse=True):
        if value<needed or (len(results)>=2 and value<best-7):break
        overlap=max((s for k,s in index.scores(mask,811) if k!=m['key']),default=0)
        if overlap>=920:continue
        net=total(rank,overlap)
        if net<needed:continue
        best=max(best,net)
        results.append((net,neg,p,note,rank,mask,overlap))
        if len(results)>=4:break
    return (m['key'],tested,old_score,before,len(seen),sorted(results,reverse=True))

def choose(m,proposal,changes):
    key,tested,rank,overlap,distinct,options=proposal
    original=m['before'];desc=m['artist']
    winner=(total(rank,overlap),0,original,desc,rank,None,overlap)
    floor=winner[0]+(1 if rank[3] else 5)
    for value,neg,p,note,metrics,mask,peer in options:
        extra=max((s for k,s in changes.scores(mask,811)),default=0)
        if extra>=920:continue
        actual=max(peer,extra)
        actual_score=total(metrics,actual)
        if actual_score>=floor and actual_score>winner[0]:
            winner=(actual_score,neg,p,note,metrics,mask,actual)
    net,neg,p,note,metrics,mask,new_peer=winner
    updated=mask is not None
    if updated:
        changes.add(key,mask)
        reason=max([(rank[3]-metrics[3],'Better fit to the source name, equipment or anatomy.'),
                    (metrics[0]-rank[0],'Clearer pose and silhouette at 16 pixels.'),
                    (metrics[1]-rank[1],'The source colors are easier to distinguish.'),
                    (metrics[2]-rank[2],'Larger connected blocks of light and shadow.'),
                    (distance_cost(overlap)-distance_cost(new_peer),'More distinct from the closest related outlines.')])[1]
    else:reason='Kept the existing drawing. No alternative cleared the quality and outline checks.'
    review=dict(decision='refined' if updated else 'retained',tested=tested,
                before=original,before_note=desc,reason=reason,
                components_before=rank,components_after=metrics,previous_score=total(rank,overlap),
                selected_score=net,qualifying_shapes=distinct,pose=-neg if updated else None)
    return dict(base_record(m),pixels=p,note=note,review68=review,status=m['status'])

def load(path):
    with gzip.open(path,'rt',encoding='ascii') as src:return json.load(src)

def _run(m):return propose(m,existing)

def replay(root,workers):
    """Rebuild every earlier procedural decision using only the 6.8 kit."""
    from monster.collection import upgrades
    global existing
    if not __debug__:raise ValueError('Use normal Python with assertions enabled')
    data=upgrades()
    art=json.loads((root/'art.json').read_text('utf8'))
    existing=Index(49673)
    changes=Index(49673)
    rows=[]
    with gzip.open(root/'monster-plans.jsonl.gz','rt') as f:
        for m in map(json.loads,f):
            k=m['key']
            v=m.pop('review68',None)
            p=art[m['tile']][1]
            if v:
                assert v==data[k]['review68'] and data[k]['pixels']==p
                if m['status'] in GROUP:
                    m['before']=v['before']
                    m['artist']=v['before_note']
                    rows.append(m)
                else:changes.add(k,clean_mask(p))
                p=v['before']
            if p:existing.add(k,clean_mask(p))
    assert len(existing.ids)==49578 and len(changes.ids)==271
    assert Counter(m['status'] for m in rows)==SIZES
    for m in rows:
        masks=clean_mask(m['before'])
        # Only overlaps above 810 can affect the penalty.
        m['closest']=[0,max((s for k,s in existing.scores(masks,811) if k!=m['key']),default=0)]
    results={}
    with mp.get_context('fork').Pool(workers) as pool:
        for row in pool.imap_unordered(_run,rows,chunksize=16):
            results[row[0]]=row
            if len(results)%3000==0:print('Replayed',len(results),flush=True)
    changes_seen=0;tested=0
    for m in sorted(rows,key=lambda r:(-results[r['key']][2][3],-r['frequency'],r['key'])):
        k=m['key']
        winner=choose(m,results[k],changes)
        # Normalize immutable score tuples to their serialized form.
        if json.loads(json.dumps(winner))!=data[k]:
            raise ValueError('Review decision mismatch for '+m['name']+' / '+k)
        tested+=winner['review68']['tested']
        changes_seen+=winner['review68']['decision']=='refined'
    print('PASS',tested,'candidate renders replayed,',changes_seen,'replacements and',len(rows)-changes_seen,'retained. All pixels, notes and scores matched.')

if __name__=='__main__':
    replay(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
