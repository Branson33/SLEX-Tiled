"""Conservative differences for 16x16 drawings. M is the dungeon field.

Translation, mirroring and changing the palette cannot earn a new outline.
Historical sprite similarities are measured, never silently replaced.
"""
from collections import defaultdict, Counter
if __package__:from .silhouette import Index
else:from silhouette import Index

def require(test,detail):
    if not test: raise ValueError(detail)

def variants(p):
    pts=[(i%16,i//16,c) for i,c in enumerate(p) if c!='M']
    require(len(p)==256 and pts,'Missing sprite')
    left=min(x for x,y,c in pts)
    right=max(x for x,y,c in pts)
    top=min(y for x,y,c in pts)
    # Use 18x18 padded masks so a one-pixel translation cannot wrap a row.
    for mirror in (False,True):
        seq=sorted(((y-top+1)*18+1+(right-x if mirror else x-left),c) for x,y,c in pts)
        colors={}
        yield sum(1<<i for i,c in seq),bytes(colors.setdefault(c,len(colors)) for i,c in seq)

def nearest(a,b):
    # Exact Jaccard maximum over mirrors and relative placement +/- one pixel.
    k=a.bit_count()+b[0].bit_count()
    hit=max((a&((y<<19)>>d)).bit_count() for d in (0,1,2,18,19,20,36,37,38) for y in b)
    return hit/(k-hit)

def scan(rows,art):
    bymask=defaultdict(list)
    bypattern=defaultdict(list)
    exact=defaultdict(list)
    masks={}
    seen={}
    family=defaultdict(list)
    near=defaultdict(list)
    for m in rows:
        if not m['tile']:continue
        p=art[m['tile']][1]
        variants0=tuple(variants(p))
        i=m['slot']
        seen[i]=m
        masks[i]=tuple(x for x,y in variants0)
        family[m['family']].append(i)
        bymask[min(masks[i])].append(i)
        bypattern[min(variants0)].append(i)
        exact[p].append(i)
    protected={i for i,m in seen.items() if m['status'] in ('Study','Reviewed','Fauna','People','Undead','Myth','Element','Oddity','Portrait','Special','Heritage','Generated')}
    def register(index,label,strict=False):
        groups=[g for g in index.values() if len(g)>1]
        for group in groups:
            if strict and protected.intersection(group):
                raise ValueError('An assigned monster repeats a '+label+' after translation or mirroring. Review '+', '.join(seen[i]['name'] for i in group))
            for i in group:
                if label=='silhouette':near[i].extend([j,1000] for j in group if j!=i)
        return groups
    exact_groups=register(exact,'sprite',True)
    patterns=register(bypattern,'color layout',True)
    shapes=register(bymask,'silhouette',True)
    # Stream ALL illustrated pairs, retaining only the nearest matches.
    index=Index(len(seen),stream=True)
    closest={}; tight=[]
    for j in seen:
        for i,score in index.scores(masks[j],650):
            if 920<=score<1000:
                near[i].append([j,score]);near[j].append([i,score])
                tight.append([i,j,score])
            for l,r in ((i,j),(j,i)):
                if score>closest.get(l,[0,0])[1]:closest[l]=[r,score]
        index.add(j,masks[j])
    for i,m in seen.items():
        if near[i]:m['similar_art']=sorted(near[i],key=lambda r:-r[1])
        if i in protected:
            m['ink_pixels']=masks[i][0].bit_count()
            if i in closest:m['closest']=closest[i]
    return dict(illustrated=len(seen),studies=sum(m['status']=='Study' for m in seen.values()),
                fauna=sum(m["status"]=="Fauna" for m in seen.values()),
                people=sum(m['status']=='People' for m in seen.values()),
                undead=sum(m['status']=='Undead' for m in seen.values()),
                myth=sum(m['status']=='Myth' for m in seen.values()),
                element=sum(m['status']=='Element' for m in seen.values()),
                oddity=sum(m['status']=='Oddity' for m in seen.values()),
                portrait=sum(m['status']=='Portrait' for m in seen.values()),
                special68=sum(m['status']=='Special' for m in seen.values()),
                heritage68=sum(m['status']=='Heritage' for m in seen.values()),
                compared=len(seen)*(len(seen)-1)//2,silhouettes=len(bymask),palette_patterns=len(bypattern),
                exact=exact_groups,pattern_groups=patterns,silhouette_groups=shapes,near=tight,
                near_studies=[a for a in tight if {a[0],a[1]}&protected])

def test():
    a='M'*32+'MMAGDA'+'M'*12+'AAAD'+'M'*202
    # One free mirror, one translation, identical forms with changed internal markings.
    a=a.ljust(256,'M')
    flip=lambda p:''.join(p[i:i+16][::-1] for i in range(0,256,16))
    for b in (a,a.replace('A','V'),flip(a),a[2:]+'MM',a.replace('D','A')):
        r=[dict(slot=i,tile=i+1,status='Study',family='ant',name='test') for i in range(2)]
        try:scan(r,[None,['a',a],['b',b]])
        except ValueError as e:
            require('repeats' in str(e),'Unexpected failing condition')
        else:raise ValueError('Reused monster outline accepted')
    from random import Random
    r=Random(61)
    idx=Index(96)
    masks=[]
    for i in range(96):
        rate=r.uniform(.08,.98)
        masks.append(tuple(x for x,y in variants(''.join('Q' if r.random()<rate else 'M' for _ in range(256)))))
        idx.add(i,masks[i])
    for pair in masks:
        expected=[(j,round(1000*max(nearest(side,pair) for side in o))) for j,o in enumerate(masks)]
        for floor in (0,650,920):
            require(list(idx.scores(pair,floor))==[q for q in expected if q[1]>=floor],'Native mask comparison drift')
    full=Index(len(masks)); fast=Index(len(masks),stream=True)
    def record(data,i,j,score):
        for l,r in ((i,j),(j,i)):
            if score>data.get(l,(0,0))[1]:data[l]=(r,score)
        if score>=920:data[i,j]=score
    a0={};a1={}
    for j,pair in enumerate(masks):
        for table,results in ((full,a0),(fast,a1)):
            for i,score in table.scores(pair,650):record(results,i,j,score)
            table.add(j,pair)
    require(a0==a1,'Streaming close-match audit drift')
    print('PASS native mask comparisons against exact Python reference across 9,216 pairs and three thresholds.')
    print('PASS new art rejects copied, recolored, mirrored, translated and internally repainted duplicate silhouettes.')

if __name__=='__main__':test()
