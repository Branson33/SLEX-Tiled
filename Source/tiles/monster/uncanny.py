"""Unliving animals and the stranger incorporeal, fungal and fluid families.
All positions are measured in native map pixels. Preserve body plans when
adding protruding bone, diabolical crests and the hanging ends of shrouds.
"""
import re,importlib
from functools import lru_cache
from .paws import Canvas,colors,rng,ANSI
from .generate import MODULES

@lru_cache(None)
def animal(family):
    return importlib.import_module('monster.'+MODULES[family]).draw

def interior(c,x,y):
    return all(c.get(x+dx,y+dy)!='M' for dx,dy in ((0,0),(0,-1),(0,1),(-1,0),(1,0)))

def aspect(m):
    n=m['name'].lower()
    if 'M5_JONADAB' not in m['flags']:
        if any(k in n for k in ('spectr','ghost','haunt','soul')):return 'shade'
        if any(k in n for k in ('mummy','mummif')):return 'shroud'
        if any(k in n for k in ('bone','skelet','fishbone','osteo','skelett')):return 'bone'
        if 'vamp' in n:return 'blood'
        if 'zomb' in n or 'rotting' in n:return 'decay'
    if 'M2_DEMON' in m['flags'] and 'M2_UNDEAD' not in m['flags']:return 'devil'
    if 'M1_UNSOLID' in m['flags'] or 'M1_WALLWALK' in m['flags']:return 'shade'
    if 'M2_DEMON' in m['flags']:return 'infernal'
    if any(a[1] in ('AD_DRLI','AD_DRCO','AD_VAMP') for a in m['attacks']):return 'blood'
    if 'MR_COLD' in m['resists']:return 'bone'
    return 'decay'

def decay(c,r,kind,b,s,h,a,m):
    # Follow a contiguous section of the torso, leaving the face and feet.
    cols=[(x,[y for y in range(1,15) if interior(c,x,y)]) for x in range(4,14)]
    x0,ys=max(cols,key=lambda kv:len(kv[1])*4-abs(kv[0]-9))
    y0=ys[len(ys)//2] if ys else 8
    if kind=='shroud':
        for x in range(2,15):
            for y in range(1,15):
                if interior(c,x,y) and (x+y*2)%6 in (0,1) and c.get(x,y)!='A':
                    c.dot(x,y,'O' if x+y<17 else 'Q')
        c.path('O',x0,y0,x0+2,y0+3,x0+4,y0+3,x0+5,y0+5)
        return 'diagonal linen wraps and a trailing knot'
    if kind=='shade':
        for i,v in enumerate(c.p[:]):
            if v=='A' and (i%16+i//16)%3==0:c.p[i]='P'
            if v==h:c.p[i]='Z'
        # Wisp trails start from a rear edge of the body.
        y=next((y for y in range(y0,1,-1) if c.get(x0,y-1)=='M'),y0)
        x=min(12,x0+r.randint(-1,2))
        c.path('V',x0,y,x+2,y-2,x+1,y-4,x+3,y-6)
        c.path('W',x0,y,x+1,y-2,x,y-3)
        c.dot(x+1,y-4,'Z')
        return 'a curling trail of cold light'
    if kind in ('bone','infernal','decay'):
        lone=kind=='decay'
        span=r.choice([2,3]) if lone else r.randint(4,7)
        start=max(3,x0-span//2)
        yy=y0-r.randint(0,1)
        for i,x in enumerate(range(start,start+span)):
            y=yy-int(i==0 or i==span-1)
            if interior(c,x,y) and c.get(x,y) not in 'AN':
                c.dot(x,y,'Y' if lone else 'O')
                if i%2==0:
                    for k in range(1,r.randint(2,4)):
                        if interior(c,x,y+k):c.dot(x,y+k,'O' if k==1 else 'Q')
                elif interior(c,x,y+1):c.dot(x,y+1,'R' if not lone else 'K')
        if kind!='infernal':
            if lone:return 'a torn patch over pale ribs'
            return 'a notched ivory spine and exposed ribs'
    if kind in ('devil','infernal'):
        # Forked crown grows out of the back rather than the eye.
        x=min(12,max(3,x0+r.randint(-2,1)))
        y=next((k for k in range(2,13) if c.get(x,k)!='M' and c.get(x,k+1)!='M'),y0)
        if y<3 and x>6:
            x+=1
            y=next((k for k in range(1,13) if c.get(x,k)!='M'),y)
        for sign in [-1,1]:
            t=r.randint(2,4)
            tip=max(0,y-t)
            v=x+sign*r.randint(2,3)
            c.path('A',x,y,v,y-1,v,tip)
            c.path('Y',x,y+1,v-sign,y-1,v,tip)
            c.dot(v,tip,'H' if b=='D' else 'C')
        return ('a raised rib cage and ' if kind=='infernal' else '')+'a forked ember crest'
    if kind=='blood':
        for x in range(4,14,2):
            if interior(c,x,y0):
                c.dot(x,y0,'Y')
                if interior(c,x+1,y0-1):c.dot(x+1,y0-1,'D')
        return 'a broken crimson band across the body'
    return 'pale edges'

def dead_animal(m,r,j,b,s,h,a):
    if m['name']=='undead swarm bat':
        c=Canvas()
        for x,y in [(r.randint(1,3),1),(r.randint(8,9),r.randint(5,7)),(r.randint(1,3),r.randint(10,12))]:
            c.stamp(x,y,'X.....X/XX.X.XX/.XYOYX./..X.X..',b+'D')
        c.outline('A')
        return c.tile(),'Three staggered bats with skull-white faces and upturned wings.'
    # A random name like "starboard bootlegging" is incidental. Preserve
    # the indicated family anatomy and let the actual flags drive additions.
    mm=dict(m,name=m['form']['shape']) if 'M5_JONADAB' in m['flags'] else m
    p,note=animal(m['family'])(mm,j)
    c=Canvas();c.p=list(p)
    detail=decay(c,r,aspect(m),b,s,h,a,m)
    return c.tile(),note.strip(' .')+'. '+detail[0].upper()+detail[1:]+'.'

def eye(c,r,b,s,h,a,m,k):
    w=r.randint(7,11);ht=r.randint(6,10)
    x=r.randint(6,9);y=r.randint(5,9)
    rays=r.randint(3,7)
    for i in range(rays):
        dx=r.choice((-1,1));dy=r.choice((-1,1))
        ex=max(1,min(14,x+dx*r.randint(1,8)))
        ey=max(1,min(14,y+dy*r.randint(2,8)))
        c.path(s,x,y,ex-dx,ey+dy,ex,ey)
        if i%2==0:
            c.oval(ex-1,ey-1,3,3,b)
            c.dot(ex,ey,a if a!=b else 'N')
        else:c.dot(ex,ey,h)
    l=x-w//2;t=y-ht//2
    c.oval(l,t,w,ht,b)
    c.oval(l+1,t+1,w-2,ht-2,'O')
    c.line(l+2,t+1,l+w-3,t+1,h)
    ex=x+r.randint(-1,1)
    c.oval(ex-2,y-2,5,5,b)
    c.line(ex,y-1,ex,y+1,'A')
    c.dot(ex-1,y-1,'N')
    if k in ('infernal','devil'):c.line(l,t+1,x,t+2,'Y')
    if 'M1_NOEYES' in m['flags']:
        c.line(l+1,y,l+w-2,y,'A')
        c.line(l+1,y-1,l+w-2,y-1,b)
        return 'Blind orb, sealed lid and jointed stalks'
    return 'Floating eye with a slit pupil and branching stalks'

def fungi(c,r,b,s,h,a,m,k):
    n=m['name'].lower()
    mat=any(t in n for t in ('mold','growth','colony','patch','spore')) and 'M5_JONADAB' not in m['flags']
    y0=r.randint(11,14)
    c.path(s,2,y0+1,5,y0,10,y0,13,y0+1)
    for i in range(4 if mat else r.randint(1,3)):
        x=r.randint(5,10) if not i else (r.randint(2,6) if i%2 else r.randint(9,13))
        y=y0-(r.randint(2,6) if i or mat else r.randint(6,9))
        left=x+r.choice([-2,-1,1,2])
        c.path('Q',left,y0,x,y+2,x,y)
        c.line(left-1,y0,x-1,y+1,'O')
        span=r.randint(3,5) if not i and not mat else r.randint(1,3)
        c.oval(x-span,y-r.randint(1,3),2*span+1,r.randint(3,5),b)
        if not mat:
            c.line(x-span,y+1,x+span,y+1,s)
            c.line(x-span+1,y,x+span-1,y,b)
            for j in range(x-span+1,x+span,2):c.dot(j,y+1,'Q')
        c.dot(x-1,y-1,h);c.dot(x+1,y,a)
        if not i:
            c.dot(x,y,'A');c.dot(x+1,y-1,'O')
    return 'Clump of bulging spore heads on forked stems' if mat else 'Overhanging cap, pale gills and a crooked fruiting stem'

def current(c,r,b,s,h,a,m,k):
    n=m['name'].lower()
    if 'portal' in n and 'M5_JONADAB' not in m['flags']:
        x=r.randint(1,4)
        c.oval(x,1,15-x,14,b)
        c.oval(x+2,3,11-x,10,'A')
        c.line(x+1,5,x+2,3,h)
        c.line(12,12,13,9,a)
        return 'Ragged portal and a black opening'
    sign=r.choice([-1,1])
    for j in range(r.randint(4,6)):
        y=2+j*2
        x=7+sign*(j//2)+r.randint(-2,2)
        w=max(2,r.randint(4,6)-j)
        c.path(s,x-w,y,x-w+1,y+1,x+w-1,y+1,x+w,y)
        c.line(x-w,y,x+w-1,y,b)
        c.line(x-w+1,y-1,x+w//2,y-1,h if j%2==0 else a)
        if j<2:c.dot(x+w-1,y-1,'Y' if k=='blood' else 'A')
    c.path(b,x,y,x-sign,y+2,x+2*sign,y+3)
    return 'Slanting bands coiled into a narrow funnel'

def glow(c,r,b,s,h,a,m,k):
    x,y=r.randint(5,10),r.randint(6,9)
    for i in range(r.randint(3,7)):
        dx,dy=r.choice([(-1,-1),(-1,1),(1,1),(1,-1)])
        u,v=x+dx*r.randint(1,6),y+dy*r.randint(2,7)
        c.path(s,x,y,u-dx,v-dy,u,v)
        c.path(b,x,y,u-dx,v-2*dy,u,v)
        c.dot(u,v,a)
    w=r.randint(2,4)
    c.oval(x-w,y-w,w*2+1,w*2+1,b)
    c.oval(x-w+1,y-w+1,w*2-1,w*2-1,h)
    if 'candle' in m['name']:
        c.box(x-1,y,3,6,'O');c.dot(x,y,'A')
    elif k in ('bone','infernal','decay'):
        c.stamp(x-2,y-1,'AOAOA/.OOO./.AQA.')
    else:c.stamp(x-1,y-1,'.N./NNN/.N.')
    return 'Cold light radiating from a ragged core'

def fluid(c,r,b,s,h,a,m,k):
    f=m['family']
    x=r.randint(6,9);y=r.randint(6,10)
    w=r.randint(3,5)
    if f=='elemental':
        if m['name']=='autocube':
            z=r.randint(2,5);c.box(z,3,12-z,10,b);c.line(z,3,11,3,h)
            c.box(z+1,6,10-z,2,'A');c.dot(z+2,7,'D')
            return 'Box-like shell around a glowing slit'
        for i in (-1,1):
            v=x+i*r.randint(4,7);u=y+r.randint(-5,3)
            c.path(s,x,y,v-i,y+1,v,u)
            c.oval(v-1,u-1,3,3,b);c.dot(v,u,h)
        c.oval(x-3,y-4,7,8,b)
        c.path(b,x-1,y+1,x+1,y+3,x-1,y+5)
        c.line(x-2,y-3,x-1,y-6,h)
        c.line(x+1,y-2,x+2,y-r.randint(4,7),a)
        c.line(x-2,y-1,x+2,y-1,'A');c.dot(x-1,y-1,h)
        return 'A crest of elemental energy, detached fists and a tapering waist'
    if f=='jelly':
        for i in range(-w+1,w,2):
            c.path(a if i%3 else s,x+i,y,x+i+r.choice([-1,1]),y+3,x+i,y+r.randint(3,7))
    else:
        for i in range(r.randint(2,5)):
            xx=x+r.randint(-5,5);yy=y+r.randint(0,3)
            c.oval(xx-2,yy,5,r.randint(2,5),s if i%2 else b)
            if i%2:c.dot(xx-1,yy+1,h)
    if f=='pudding' or m['form']['shape']=='shoggoth':
        for i in (-1,1):
            xx=x+i*r.randint(3,6)
            yy=y-r.randint(2,6)
            c.path(s,x,y,xx-i,y-1,xx,yy,xx-i,yy)
            c.dot(xx,yy,h)
    c.oval(x-w,y-w,2*w+1,w+3,b)
    c.line(x-w+2,y-w+1,x,y-w+1,h)
    c.dot(x-w+1,y-w+2,h)
    if 'M1_NOEYES' not in m['flags']:
        c.dot(x-1,y,'A');c.dot(x+1,y,'A')
    c.line(x-2,y+1,x+2,y+1,'R');c.dot(x-1,y+1,'O');c.dot(x+1,y+1,a)
    return {'blob':'Pale inclusions in a lobed mass','jelly':'A domed bell with trailing ribbons','pudding':'Raised pseudopods above a spreading pool'}[f]

def draw(m,attempt):
    r=rng(m,attempt);b,s,h,a=colors(m);f=m['family'];k=aspect(m)
    if f in MODULES:return dead_animal(m,r,attempt,b,s,h,a)
    c=Canvas()
    func={'fungus':fungi,'eye':eye,'vortex':current,'light':glow}.get(f,fluid)
    note=func(c,r,b,s,h,a,m,k)
    c.outline('A')
    if k in ('devil','infernal') and f!='eye':
        note+=', '+decay(c,r,k,b,s,h,a,m)
    elif k in ('bone','blood','shade') and f in ('blob','pudding','elemental'):
        note+=', '+decay(c,r,k,b,s,h,a,m)
    return c.tile(),note+'.'
