"""Ordinary constructs, elements and dungeon oddities. All source tests
use vocabulary tokens, compiled family, attack records or sound constants."""
from . import myths,uncanny,brutes,people,folk,wings
from .senses import clip,royal,Detail,words

def machine(d):
    c=d.c;b,s,h=d.pal;n=d.n
    x=n(6,9);y=n(6,9);w=n(2,4);high=clip(y-n(3,5))
    if d.shape=='vehicle' or d.m['sound']=='MS_CAR':
        tall=d.has('truck van lorry bus tank');l=n(1,4);r=n(11,14)
        c.box(l,y,r-l+1,3,b);c.line(l,y+3,r,y+3,s)
        cab=n(l+2,9);top=y-(n(3,5) if tall else n(2,3))
        c.box(cab,top,r-cab, y-top,b)
        c.line(l+1,y,cab,top,h);c.line(cab,top,r-1,top,h)
        c.box(cab,top+1,2,y-top-1,'Z');c.dot(l,y+1,'H')
        for u in [l+2,r-1]:
            c.oval(u-1,y+2,3,3,'A');c.dot(u,y+3,'P')
        if d.has('tank cannon'):c.path(s,cab+2,top,cab+1,top-2,1,top-2)
        elif tall:c.box(r-1,top-n(1,2),2,3,'R')
        return d.finish('A high-sided vehicle with a stepped cab' if tall else 'Low bonnet, angled windscreen and two hubcaps')
    if d.shape in ('blade','umbrella','wheel','mirror','armour'):
        if d.shape=='wheel':
            c.oval(2,2,12,12,s);c.oval(4,4,8,8,b)
            for u in (4,11):c.line(u,4,15-u,11,h)
            c.oval(x-1,y-1,3,3,'X')
        elif d.shape=='umbrella':
            c.oval(x-6,y-4,13,6,b,s);c.box(x-6,y,13,2,'M')
            c.path(h,x,high-2,x,y+5,x+2,y+5,x+3,y+3)
        else:
            c.path(s,2,14,x,y,13,1);c.line(x-1,y,12,1,h)
            c.line(1,9,7,14,'X');c.line(2,13,x,y,b)
            if d.shape!='blade':
                c.oval(x-4,y-5,9,9,'P',b);c.line(x-2,y,x+1,y-3,'Z')
        if d.legs:d.foot(x,y,1)
        return d.finish('Animated '+d.shape+' with a bright polished edge')
    # Articulated plating. Arm and leg joints stay anchored to the core.
    if d.legs:
        for sign in (-1,1):
            hip=clip(x+sign*2);ankle=clip(hip+n(-2,2),2,13);ground=n(12,14)
            c.line(hip,y+2,ankle,ground,s);c.line(hip-1,y+2,ankle-1,ground,b)
            c.box(ankle-1,ground-1,3,2,s);c.line(ankle-1,ground-1,ankle,ground-1,h)
    else:c.path(b,x,y+2,x-1,y+4,x+2,y+5)
    wood=d.has('wood wooden straw rope leather paper clay')
    clock=d.has('bot robot clockwork automaton mech gear machine') or d.shape=='automaton'
    for sign in (-1,1):
        ax=x+w*sign;ex=clip(ax+n(1,3)*sign);ey=clip(y+n(-4,4),2,13)
        c.line(ax,y-1,ex,ey,b);c.line(ax,y,ex,ey+1,s)
        c.oval(ax-1,y-2,3,3,b);c.dot(ax-1,y-2,h)
        if 'M1_NOHANDS' not in d.flags and d.legs:
            c.box(ex-1,ey-1,3,3,s);c.box(ex-1,ey-1,2,2,b);c.dot(ex-1,ey-1,h)
        if sign==1 and ('AT_WEAP'in d.hits or d.has('knife hammer sword axe')):
            c.line(ex,ey,ex,1,'P');c.line(ex-1,ey-1,ex+1,ey-1,'X')
        if sign<0 and d.has('factory boiler steam boilerplate'):
            c.box(ex-1,1,2,ey,'R');c.line(ex-2,1,ex+1,1,'P')
    c.box(x-w,y-2,2*w+1,5,s);c.box(x-w,y-2,2*w,4,b)
    c.line(x-w,y-2,x+w-1,y-2,h)
    if clock:c.stamp(x-1,y-1,'.X./XPX/.X.','X')
    elif wood:
        for xx in range(x-w+1,x+w,2):c.line(xx,y-1,xx,y+1,s)
    else:
        c.line(x-w,y+1,x+w-1,y+1,s);c.dot(x,y,h)
    if 'M1_NOHEAD' not in d.flags:
        c.box(x-2,high,5,y-high,s);c.box(x-2,high,4,y-high-1,b)
        c.line(x-2,high,x+1,high,h)
        if d.eyed:
            c.line(x-2,high+1,x+1,high+1,'A')
            c.dot(x-1,high+1,d.eye);c.dot(x+1,high+1,d.eye)
        if clock:c.path('P',x,high,x+2,high-2,x+2,1)
        elif d.has('crystal glass sapphire diamond'):c.path('Z',x,high,x+1,1,x+2,high)
    return d.finish(('Exposed gear train' if clock else 'Vertical grain' if wood else 'Segmented breastplate')+' and offset shoulder joints')

def element(d):
    c=d.c;n=d.n;b,s,h=d.pal
    x=n(5,10);y=n(6,10)
    if d.has('water rain lake sea ocean wave foam steam') or d.shape=='wave':
        for j in range(n(3,5)):
            xx=x+j-2
            c.path(s if j==0 else b,clip(xx-5),13,xx,10,xx+2,y,xx+1,y-3,xx-2,y-4,xx-4,y-2)
        c.path(h,x-5,13,x,10,x+2,y,x+1,y-3,x-2,y-4,x-4,y-2)
        c.path('Z',x-2,y-4,x-1,y-3,x-3,y-2)
        c.path(b,x,12,x+3,13,clip(x+6),11)
        d.glint(x+1,y);return d.finish('Curling wave with a hooked foamy crest')
    if d.has('air cloud mist smoke fog dust whirlwind') or d.f=='vortex':
        note=uncanny.current(c,d.r,b,s,h,d.a,d.m,'air')
        if d.has('cloud fog smoke mist'):
            for i in range(3):
                xx=n(2,9);yy=n(1,4);c.oval(xx,yy,5,4,b);c.line(xx+1,yy,xx+2,yy,h)
            note='A bank of vapor drawn into a rotating column'
        elif d.has('blade sharp shard razor'):c.line(x,y,1,y-1,'N')
        return d.finish(note)
    if d.has('earth stone rock crystal lead metal steel ore salt sand clay mud'):return machine(d)
    fire=d.has('fire smoke lava flame ash ember plasma fiery') or 'AD_FIRE' in d.effects
    for j in range(n(3,6)):
        u=n(2,13);v=n(1,6)
        c.path(s,x,12,u,y,u-1,v+1,u+1,v)
        c.path(b,x,11,clip(u+1),y,u,v+1,u+1,v)
        c.dot(u,v+1,h)
    c.oval(x-3,y-1,7,5,b,s)
    for sign in (-1,1):
        ex=clip(x+sign*n(4,7));ey=clip(y+n(-3,4))
        c.path(h,x,y,ex,y+1,ex,ey)
        c.oval(ex-1,ey-1,3,3,b);c.dot(ex,ey,h)
    d.glyph(x,y+2);d.glint(x,y)
    return d.finish('Flickering tongues rising from a molten center' if fire else 'A bright core between two arcs of elemental force')

def radiant(d):
    c=d.c;n=d.n;b,s,h=d.pal
    x=n(5,10);y=n(5,9);f=d.shape
    if d.f=='eye' and f not in ('sphere','bomb','drone','monitor'):
        return d.finish(uncanny.eye(c,d.r,b,s,h,d.a,d.m,'gaze'))
    if f=='bulb':
        w=n(3,5)
        c.oval(x-w,y-w,w*2,w*2,b,s);c.oval(x-2,y-2,4,4,h)
        c.path('X',x-1,y+4,x-2,y,x,y+1,x+1,y,x,y+4)
        for j in range(3):c.line(x-2,y+w-1+j,x+1,y+w-1+j,'P' if j%2 else 'R')
        for t in (-1,1):
            xx=clip(x+(w-1)*t);c.line(xx,y-2,clip(xx+t*n(1,3)),clip(y-n(4,7)),h)
        return d.finish('A glowing filament above a threaded socket')
    if f in ('ray','beam','laser'):
        tx=n(9,14);ty=n(1,6);ax=n(1,6);ay=n(10,14)
        for k,col in enumerate((s,b,h) if f!='laser' else (b,h)):c.line(ax,ay-k,tx,ty-k,col)
        if f=='beam':c.line(ax+2,ay+1,tx+1,ty+1,b)
        if f=='ray':c.path(h,tx,ty,tx-n(1,5),1,tx-1,ty)
        c.oval(ax-2,ay-2,n(4,6),4,b,s);d.glyph(ax,ay)
        c.line(tx-2,ty,tx+2,ty,b);c.line(tx,ty-2,tx,ty+2,h);c.dot(tx,ty,'N')
        return d.finish('A focused '+f+' leaving a bright cross-shaped flare')
    if f=='bomb' or d.has('grenade bomb mine'):
        c.oval(x-4,y-2,9,8,b,s)
        c.path('K',x,y-2,x+1,y-5,clip(x+3),y-4,clip(x+5),1)
        d.glyph(clip(x+5),1)
        c.line(x-2,y,x,y-1,h)
        c.line(x-4,y+2,x+3,y+2,'R');d.glint(x,y+1)
        return d.finish('A round bomb with an arched, burning fuse')
    if f=='sphere' or d.f=='eye':
        w=n(3,5)
        c.oval(x-w,y-w,2*w+1,2*w+1,b,s)
        c.line(x-w+2,y-1,x-1,y-w+2,h);c.dot(x-1,y-w+1,'N')
        for t in (-1,1):
            c.path(h,x+t*w,y,clip(x+t*(w+1)),y-t*n(1,4),clip(x+t*(w-1)),clip(y-t*n(4,6)))
        c.line(x-w+1,y+2,x+w-2,y+2,s);d.glyph(x+1,y)
        return d.finish('Curved glints and orbiting hooks around a charged sphere')
    if f in ('star','boomer'):
        for dx,dy in ((-1,1),(-1,-1),(1,-1),(1,1),(0,1),(0,-1),(1,0),(-1,0)):
            v=n(2,5) if dx and dy else n(4,7)
            c.line(x,y,clip(x+dx*v),clip(y+dy*v),h if dx*dy else b)
        c.oval(x-2,y-2,5,5,b);d.glyph(x,y)
        return d.finish('An eight-point burst with an incandescent center')
    return d.finish(uncanny.glow(c,d.r,b,s,h,d.a,d.m,'light'))

def hoard(d):
    c=d.c;n=d.n;b,s,h=d.pal
    if d.f=='trove':
        x=n(2,5);y=n(7,11);w=n(7,11);t=n(1,4)
        c.path(s,x,y,x-1,t,x+w-2,t+1,x+w-1,y)
        c.box(x,t+1,w-2,3,b);c.line(x,t,x+w-3,t,h)
        c.box(x,y,w,4,b);c.box(x+1,y+1,w-2,2,s)
        c.line(x,y,x+w-1,y,h)
        for i in range(x+1,x+w-1,2):
            u=n(4,y-1)
            c.line(i,y-1,i,u,d.fx[0]);c.dot(i,u,d.fx[2])
        c.stamp(x+w//2-1,y,'XXX/XAX/.X.','X')
        return d.finish('An open treasure coffer with a brass lock and exposed contents')
    if d.shape=='figurine':return machine(d)
    count=n(1,3) if d.has('pile stack treasure coins') else 1
    x=n(4,9);y=n(8,11)
    for i in range(count):
        xx=x if i==0 else n(3,12);yy=y if i==0 else n(4,12)
        w=n(2,4);c.oval(xx-w,yy-2,2*w+1,5,s)
        c.oval(xx-w,yy-3,2*w+1,5,b)
        c.line(xx-w+1,yy-2,xx,yy-3,h);c.dot(xx,yy-1,s)
    c.path(s,x,y,x-2,13,n(1,6),14)
    c.path(b,x+1,y,x+3,n(11,14),n(10,14),13)
    if d.eyed:d.glint(x,y-1)
    for t in (-1,1):
        c.line(x,y-2,clip(x+n(2,5)*t),clip(y-n(4,7)),b)
    return d.finish('Overlapping milled coins on short legs' if count>1 else 'A walking coin with a raised rim and two balancing arms')

def garden(d):
    c=d.c;n=d.n;b,s,h=d.pal
    x=n(5,10);y=n(5,9)
    if d.shape.startswith('mushroom') or d.has('mushroom mold spore'):return __import__('monster.senses',fromlist=['fungus']).fungus(d)
    if d.has('tree plant willow oak birch elm fern vine rose flower moss sprout tulip shrub bush grass rootwood poplar cactus') or d.shape in ('plant','flower','tree','vine'):
        for t in (-1,1):
            c.path(s,x,y,clip(x+t*2),12,clip(x+t*n(3,7)),14)
        c.line(x-1,13,x,y,b);c.line(x,13,x+1,y,h)
        for i in range(n(3,6)):
            xx=n(2,13);yy=n(2,9)
            c.line(x,y+2,xx,yy,s)
            c.oval(xx-2,yy-1,5,n(2,4),b);c.line(xx-1,yy-1,xx,yy-1,h)
        if d.has('tulip flower rose'):c.stamp(x-2,1,'X.X.X/XXXXX/.XYX.','U'+'H')
        else:d.glint(x,y)
        return d.finish('Splayed roots, branching stems and a canopy of folded leaves')
    if d.has('glob slime pudding jelly ooze'):return fluid(d)
    if d.has('soup stew bowl cup'):
        c.oval(x-4,y,9,5,b,s);c.line(x-4,y+1,x+4,y+1,h)
        for i in (-2,2):c.path('Q',x+i,y-1,x+i-1,y-3,x+i+1,n(1,3))
        what='a steaming bowl'
    elif d.has('pie cake bread sandwich pizza bar'):
        c.box(x-4,y-2,9,5,b);c.line(x-4,y,x+4,y,s)
        c.line(x-3,y-2,x+3,y-2,h)
        for i in range(-3,4,2):c.dot(x+i,y-1,'K')
        what='a stack of crust and filling'
    else:
        w=n(3,5);c.oval(x-w,y-3,w*2+1,7,b,s)
        c.line(x-w+2,y-2,x-1,y-2,h)
        if d.has('apple tomato potato garlic pear banana fruit cherry orange berry'):c.path('F',x,y-3,x-1,1,x-3,2)
        what='a round morsel'
    for t in (-1,1):
        c.path(b,x+t*2,y+1,clip(x+t*n(4,6)),y,clip(x+t*6),clip(y+n(-5,5)))
        if d.legs:d.foot(x+t*2,y+2,t)
    d.glint(x,y)
    return d.finish('Animated food with '+what+' and grasping tendrils')

def fluid(d):
    f={'bad_food':'pudding','elemental':'elemental'}.get(d.f,d.f)
    if d.shape=='cube':
        c=d.c;n=d.n;x=n(2,5);y=n(3,6);w=n(7,10)
        c.box(x,y,w,w-1,d.b);c.line(x,y,x+w-1,y,d.h)
        c.line(x+w-1,y,x+w-1,y+w-2,d.s)
        c.line(x,y+w-2,x+w-1,y+w-2,d.s)
        c.stamp(x+1,y+1,'ZXX/Z../Z..',d.pal)
        for i in range(n(2,4)):
            xx=n(x,x+w-1);yy=y+w-2
            c.line(xx,yy,clip(xx+n(-3,3)),14,d.b)
        d.glyph(x+3,y+3)
        return d.finish('A translucent cube with a suspended core and dripping corners')
    return d.finish(uncanny.fluid(d.c,d.r,d.b,d.s,d.h,d.a,dict(d.m,family=f),'ooze'))

def footwear(d):
    c=d.c;n=d.n;b,s,h=d.pal
    x=n(6,10);y=n(8,12);tip=n(1,4);end=n(12,14)
    boot=d.shape=='boot' or d.has('boot boots bootie')
    top=n(1,4) if boot else y-n(2,5)
    c.box(x,top,end-x+1,y-top+1,b);c.line(end,top,end,y,s)
    c.line(x,top,end,top,h)
    c.path(s,tip,y+1,x,top+1,x,y,end,y)
    for i in range(tip,x):
        t=round(y-1+(i-tip)/(x-tip)*(top-y+2))
        c.line(i,t,i,y,b);c.dot(i,t,h)
    c.line(tip,y+1,end,y+1,s)
    if d.has('pump heel heeled sandal stiletto'):
        c.line(end,y,clip(end-1),14,b)
        c.line(tip,y+2,x-1,y+2,h)
        if d.has('sandal'):c.box(x+1,top+1,max(1,end-x-2),2,'M')
    else:
        c.box(tip,y+1,end-tip+1,2,'Q')
        c.line(tip,y+1,end,y+1,'O')
    for i in range(top+1,y,2):c.line(x,i,x+2,i,d.a)
    if 'AT_KICK'in d.hits:c.line(tip,y,tip-1,y-2,'P')
    return d.finish('An upright boot with ribbed cuff and lacing' if boot else 'A low shoe with a shaded sole and bright edging')

def card(d):
    c=d.c;n=d.n;x=n(3,6);y=n(2,4)
    suit='hearts' if d.has('heart hearts') else 'diamonds' if d.has('diamonds diamond') else 'spades' if d.has('spades spade') else 'clubs'
    pip={'hearts':'X.X/XXX/.X.','diamonds':'.X./XXX/.X.','spades':'.X./XXX/X.X/.X.','clubs':'.X./X.X/XXX/.X.'}[suit]
    col='D' if suit in ('hearts','diamonds') else 'A'
    c.box(x,y,7,10,'O');c.line(x,y,x+6,y,d.h);c.stamp(x+2,y+3,pip,col)
    numerals='ace two three four five six seven eight nine ten jack queen king'.split()
    rank=next((k for k,z in enumerate(numerals,1) if z in d.w),0)
    if rank:
        for k in range(4):
            if rank&(1<<k):c.dot(x+1+k,y+1,col);c.dot(x+5-k,y+8,col)
    for t in (-1,1):
        u=x+3+t*3
        c.path(d.b,u,y+n(1,7),clip(u+t*n(2,5)),n(2,12),clip(u+t*n(1,3)),n(1,13))
    return d.finish('Walking card with a central '+suit+' emblem and corner marks')

MYTHIC=set(castgroup for castgroup in 'angel centaur cockatrice dragon gremlin jabberwock leprechaun naga nymph umber unicorn xorn yeti zouthern grue rustmonst rubmonst mimic turret wallmonst piercer trapper'.split())
def paint(d,j):
    m=d.m
    if m['sound']=='MS_SHOE' or d.shape in ('sandal','boot','living shoe','pump','sneaker'):return footwear(d)
    if m['sound']=='MS_CAR' or d.shape=='vehicle':return machine(d)
    # Never feed a free-form generated name to a legacy artist.
    mm=dict(m,name=d.shape) if 'M5_JONADAB' in d.flags else m
    # These colors are already in the palette. They must not select
    # a bow, a mage's staff or a rifle in a historical tool matcher.
    if d.f in ('ogre','giant','troll','kop','quantmech') and d.has('rainbow burgundy magenta'):
        import re
        mm=dict(mm,name=re.sub(r'\b(?:rainbow|magenta|burgundy)\b','',mm['name'],flags=re.I).strip())
    if d.f in ('gnome','quantmech') or d.shape=='automaton':return machine(d)
    if d.shape in ('humanoid','soldier','human','teacher','knight','pirate','cleric','constable','archer','caster') and d.f not in ('nymph','angel'):
        return people.draw(dict(mm,family='human'),j)
    if d.f=='wallmonst' and (d.shape=='card' or d.has('hearts diamonds spades clubs')):return card(d)
    if d.f in MYTHIC:return myths.draw(mm,j)
    if d.f=='golem':return machine(d)
    if d.f in ('light','eye'):return radiant(d)
    if d.f in ('vortex','elemental'):return element(d)
    if d.f in ('blob','jelly','pudding'):return fluid(d)
    if d.f in ('trove','bad_coins'):return hoard(d)
    if d.f=='bad_food':return garden(d)
    # Mixed randomized slots, including beasts with changing traits.
    from .cast import artist
    return artist(d.f)(mm,j)
