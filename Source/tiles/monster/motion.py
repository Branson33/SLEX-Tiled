"""Secondary poses for non-portrait enemies. Resolve crowded silhouettes
with new articulation and activity from the attacks and anatomy."""
from .senses import Detail,clip
from .paws import Canvas,rng

def animate(p,note,m,j):
    d=Detail(m,j)
    r=rng(m,2000+j);n=r.randint
    c=Canvas();c.p=list(p)
    b,s,h=d.pal
    f=d.f;w=d.shape
    # Find a section of real contour which leaves room for the action.
    # The effect originates on the same side as its visible endpoint.
    candidates=[]
    vertical=f in ('trove','light','eye','vortex','golem','wallmonst','turret')
    count=n(1,2)
    for v in (vertical,not vertical):
        for side in (-1,1):
            for pos in range(2,14):
                ink=[u for u in range(16) if (c.get(pos,u) if v else c.get(u,pos))!='M']
                if not ink:continue
                val=ink[0] if side<0 else ink[-1]
                gap=val if side<0 else 15-val
                if gap<3:continue
                if f=='mimic' and v:continue
                if f=='trove' and v and side>0:continue
                candidates.append((v,side,pos,val,gap))
    if not candidates:return p,note
    label=''
    for v,t,z,u,gap in r.sample(candidates,min(count,len(candidates))):
        length=n(3,min(7,gap))
        lean=r.choice((-1,1))
        reach=clip(z+lean*n(2,5));bend=clip(z-lean*n(0,3));end=u+t*length
        def put(color,*pts):
            points=[(i,k) if v else (k,i) for i,k in pts]
            for (x,y),(xx,yy) in zip(points,points[1:]):
                c.line(x,y,xx,yy,color)
        start=(z,u);mid=(bend,u+t*(length//2));tip=(reach,end)
        if f=='mimic':
            put('Y',start,mid,tip,(reach,end-t*2))
            put('D',(z+1,u),(bend+1,mid[1]),(reach,end-t))
            label='a curling tongue'
        elif f=='trove':
            put(s,start,mid,tip)
            put(b,(z+1,u),(bend+1,mid[1]),tip)
            put('X',(reach-1,end-t),(reach+1,end-t))
            put('H',tip,(reach,end-t));label='a spill of coins'
        elif w=='bomb' or d.has('bomb mine grenade'):
            put('J',start,mid,tip)
            put('C',(reach-1,end),(reach+1,end))
            put('H',tip,(reach,end-t));label='a live fuse'
        elif f=='eye' and w not in ('sphere','orb'):
            put(s,start,mid,tip)
            put(b,(z-1,u),(bend-1,mid[1]),tip)
            put(h,(reach-1,end-t),(reach+1,end-t))
            put(d.eye,tip,(reach,end-t));label='a raised eyestalk'
        elif f in ('jelly','pudding','blob','trapper','rubmonst','rustmonst','piercer','fungus') or 'AT_TENT' in d.hits:
            put(s,start,mid,tip,(clip(reach+lean*2),end-t))
            put(h,(z+1,u),(bend+1,mid[1]),(reach,end-t))
            label='a hooked tendril' if f!='fungus' else 'a curling hypha'
        elif f in ('turret','golem','wallmonst'):
            put(s,start,(z,mid[1]),(reach,mid[1]),tip)
            put(h,(z-1,u),(z-1,mid[1]),(reach,mid[1]))
            put(b,(reach-1,end),(reach+1,end))
            label='a jointed firing arm' if f=='turret' else 'an angled brace'
        elif f in ('light','vortex','elemental') or w=='sphere' or d.effects-{'AD_PHYS'}:
            put(d.fx[0],start,mid,(reach,end-t))
            put(d.fx[1],(z+1,u),(bend+1,mid[1]),tip)
            put(d.fx[2],(reach-1,end-t),(reach+1,end-t))
            label='an arc of energy'
        else:
            put(s,start,mid,tip)
            put(b,(z+1,u),(bend+1,mid[1]),(reach,end-t))
            put(h,tip,(reach+lean,end-t));label='a swept tip'
    return c.tile(),note.rstrip(' .')+' and '+label+'.'
