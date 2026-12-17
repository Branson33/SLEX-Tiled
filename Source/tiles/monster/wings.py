"""Arthropods and aerial creatures. Draw at one dungeon cell per plate."""
import re
from .paws import Canvas,colors,rng,ANSI


def arachnid(p):
    c,r,n,b,s,h,a=p.c,p.r,p.n,p.b,p.s,p.h,p.a
    # Measure the paired legs from a common shoulder. Keep the inter-leg gaps
    # open. Putting a uniform outline around the whole creature fills them in.
    tick=p.shape=='tick'
    jumper='jump' in n or 'hopping' in n
    trap='trapdoor' in n or 'hole spider' in n
    fur='tarant' in n or 'wolf' in n
    bomb='bomb' in n
    web='web' in n or 'weave' in n or 'AD_WEBS' in p.damage
    glob=tick or 'globe' in n or bomb or 'clock' in n or 'watch' in n
    small=p.size<=1 and not glob
    tough=p.size>=3 or fur or glob
    long='fisher' in n or 'recluse' in n or 'finger' in n
    w=r.choice((6,7,8) if tough else (4,5) if small else (5,6))
    if long:w=4
    mid=r.choice([7,8]) if w%2 else 8
    left=mid-w//2
    y=r.randint(7,9) if not small else r.randint(7,8)
    if trap:y=7
    H=w if glob else r.randint(4,6) if small or jumper else r.randint(6,8)
    top=max(1 if not bomb else 3,y-H+1)
    H=y-top+1
    mark='armored segments'
    if trap:
        c.oval(1,9,14,6,'A','J')
        c.path('K',1,11,3,9,5,9)
        c.path('X',4,14,10,14,13,12)
    if web:
        c.path('P',mid,top,mid,0)
        if 'funnel' in n:
            c.path('Q',0,0,mid,top+1,15,0)
            c.path('P',2,0,4,2,mid,1,11,2,13,0)
    thick=tough and not long
    angles=r.choice((0,1,2,3))
    for d,start in ((-1,mid-1),(1,mid-1+w%2 if w%2 else mid)):
        reach=min(7,start if d<0 else 15-start)
        if small and not long:reach-=r.choice((1,2))
        if tick:reach-=1
        lift=r.randint(0,2)
        if 'M1_NOLIMBS' in p.flags:continue
        for j in range(4):
            # Outer rear legs arch up, inner legs splay, forelegs grip.
            k=(4,6,6,4)[j]+r.choice((-1,0,0,1))-(1 if small else 0)
            k=min(reach,k)
            ky=y+(-4-lift,-2,1,3+lift//2)[j]+r.choice((-1,0,0,0,1))
            ky=max(0,ky)
            end=(5,7,7,5)[j]+r.choice((-1,0,1))
            if angles==1 and j in (0,3):end-=1
            if angles==2 and j in (0,3):k-=1
            end=min(reach,end)
            if end==k and j in (1,2):k-=1
            ey=ky+(r.choice((-2,2,3)) if not j else r.choice((1,2,3)) if j!=3 else r.choice((1,2,3,4)))
            if j==3 and jumper:ey-=3
            ey=max(0,min(15,ey))
            if ky==ey:ky+=1 if not j else -1
            x1,x2=start+d*k,start+d*end
            z=y+j-2
            c.path('A',start,z,x1,ky,x2,ey)
            if thick or fur:c.path('A',start,z+1,x1,ky+1)
            c.line(start,z,x1,ky,b)
            if fur or thick:c.line(x1,ky,x2,ey-1 if ey>ky else ey+1,s)
            c.dot(x1,ky,h if j%2==0 else a)
            if c.get(x2,ey)=='M':c.dot(x2,ey,s)
    if 'M1_FLY' in p.flags:
        for d in (-1,1):
            c.oval(mid+(1 if d>0 else -6),max(0,top-2),5,4,'P','A')
            c.line(mid+d,max(2,top),mid+d*4,max(1,top-1),'Z')
    c.oval(left,top,w,H,b,'A')
    if w>=6:
        c.line(left+1,top+2,left+2,top+1,h)
        c.line(left+w-2,top+2,left+w-2,y-2,s)
    c.dot(mid,top+1,h)
    if 'widow' in n:
        c.stamp(mid-2,top+1,'DDDD/.DD./DDDD' if H>=5 else 'DDD/.D./DDD')
        mark='a red hourglass'
    elif bomb:
        c.path('K',mid,top,mid+1,top-2,mid+2,top-2)
        c.dot(mid+3,top-2,'H')
        c.dot(mid+3,top-3,'D')
        mark='a lit fuse'
    elif 'watch' in n or 'clock' in n:
        c.oval(left+1,top+1,w-2,H-2,'O')
        c.path('A',mid,top+1,mid,top+H//2,mid+1,top+H//2)
        mark='clock hands on an ivory dial'
    elif 'globe' in n:
        c.oval(mid-2,top,4,H,None,h)
        c.line(left+1,top+H//2,left+w-2,top+H//2,a)
        mark='curved meridians'
    elif re.search(r'\b(?:queen|magus)\b',n) or 'M2_PRINCE' in p.flags:
        c.stamp(mid-2,max(0,top-1),'X.X.X/XXXXX/.XYX.','XD')
        mark='a jewelled crown'
    elif 'rocket' in n or 'armor' in n or 'demon' in n or 'technol' in n or 'ROCKET_LAUNCHER' in p.gear:
        c.stamp(mid-2,max(0,top-1),'AA.AA/QP.QP/RR.RR/AA.AA')
        mark='paired steel tubes'
    elif 'stripe' in n or fur or ('M1_THICK_HIDE' in p.flags and not long):
        for j in range(2,H-1,2):
            c.line(left+1,top+j,left+w-2,top+j,a if j==2 else s)
        mark='transverse bands'
    elif long:
        c.line(mid-1,top+1,mid-1,y-1,a)
        mark='a long dorsal stripe'
    elif tick:
        c.oval(mid-2,y-3,4,3,s)
        mark='a short dark shield'
    elif H>=5:
        c.path(p.effect or a,mid-2+int(w<6),top+2,mid,top+3,mid+1,top+2)
        mark='a dorsal chevron'
    jaw=p.effect or ('G' if p.poison else 'O')
    if p.ink and mark in ('armored segments','a dorsal chevron','transverse bands'):
        p.ink.weave(c,mid,top,w,H,web,fur)
    if 'M1_NOHEAD' not in p.flags:
        fw=4 if tick else 7 if jumper else min(7,w+r.choice((0,1,2)))
        x=mid-fw//2
        c.oval(x,y-1,fw,5 if not tick else 4,b,'A')
        if 'M1_NOEYES' not in p.flags and not tick:
            for xx in (x+1,x+fw-2):
                c.dot(xx,y+1,p.eye)
                c.dot(xx,y+2,'A')
                if jumper or 'AT_GAZE' in p.actions:
                    c.dot(xx,y,'N')
                    c.dot(xx-1 if xx>mid else xx+1,y+1,'A')
        if 'AT_TENT' in p.actions or 'tentacle' in n:
            c.path(a,mid,y+2,mid+2,y+4,mid+1,y+6,mid-2,y+6,mid-2,y+5)
            c.path(h,mid-1,y+2,mid-3,y+4,mid-4,y+4)
        elif 'lick' in n:c.path('U',mid,y+2,mid,y+4,mid+2,y+5)
        elif tick:c.line(mid,y+2,mid,y+3,jaw)
        else:
            for xx in (x+1,x+fw-2):
                c.line(xx,y+3,xx,y+4 if 'fang' in n or p.poison or r.randint(0,1) else y+3,jaw)
    return ('Ambush at a burrow rim' if trap else 'Engorged tick' if tick else 'Wide-eyed jumper' if jumper else 'Silk line above the abdomen' if web else 'Long-legged hunter' if long else 'Heavy hairy legs' if fur else 'Rounded abdomen')+' with '+mark+'.'


def segmented(p):
    c,r,n,b,s,h,a=p.c,p.r,p.n,p.b,p.s,p.h,p.a
    if p.shape=='scorpion' or 'scorpio' in n or n=='megawhippet':
        x=r.randint(6,8)
        y=r.choice([8,9,10])
        arc=r.randint(1,4)
        left=r.randint(1,3)
        sting=r.randint(10,13)
        tail=[(x,y),(x-3,y-1),(left,y-3),(left+1,arc+1),(x-1,arc),(sting-2,arc),(sting,arc+2)]
        tc='X' if 'goldentail' in n else b
        for i,(u,v) in enumerate(tail):
            if i:c.line(*tail[i-1],u,v,s)
            c.oval(u-1,v-1,3,3,tc,'A')
            c.dot(u,v,h if i%2==0 else tc)
        c.path('A',sting,arc+3,sting-1,arc+4,sting-2,arc+4)
        c.dot(sting-1,arc+3,p.effect or ('G' if p.poison else 'O'))
        for d in (-1,1):
            for j in range(3):
                k=x+d*r.randint(4,6)
                c.path(s,x,y-1+j,k,y-2+2*j,k+d,y+2*j)
                c.dot(k,y-2+2*j,h)
            q=x+d*r.randint(3,5)
            z=y+r.randint(1,3)
            c.line(x,y+2,q,z,b)
            c.oval(q-2,z-1,5,4,b,'A')
            c.dot(q-1,z,h)
            c.path(b,q-d,z,q-d,z+3,q,z+3)
            c.path(a,q+d,z,q+d,z+2)
        c.oval(x-2,y-2,5,6,b,'A')
        c.line(x-1,y-1,x+1,y-1,h)
        c.line(x-1,y,x+1,y,s)
        if 'M1_NOEYES' not in p.flags:
            c.dot(x-1,y+2,p.eye);c.dot(x+1,y+2,p.eye)
        return 'Rounded pincers beneath a jointed tail with a hooked barb.'
    # Each ring carries legs. Turn a long animal at the top, then back again.
    y=r.randint(3,6)
    z=r.randint(9,12)
    x=r.randint(2,5)
    end=r.randint(9,13)
    pts=[(i,y+(i%3==0)) for i in range(r.randint(10,14),x,-2)]
    pts+=[(x,j) for j in range(y+1,z,2)]
    pts+=[(i,z+(i%3==1)) for i in range(x+1,end,2)]
    thick=p.size>=2 or p.shape=='larva'
    for i,(u,v) in enumerate(pts):
        if i:c.line(*pts[i-1],u,v,s)
        if p.shape=='larva' or 'M1_NOLIMBS' in p.flags:continue
        for d in (-1,1):
            k=2+(i%2 if 'millipede' not in n else 0)
            if x==u:c.path(b,u,v,u+d*k,v-1,u+d*k,v)
            else:c.path(b,u,v,u-1,v+d*k,u,v+d*k)
    for i,(u,v) in enumerate(pts):
        if thick:c.oval(u-2,v-2,4,4,b,'A')
        else:c.oval(u-1,v-1,3,3,b,'A')
        c.dot(u,v,b)
        c.dot(u,v-1,h if i%2 else a)
        if 'stego' in n:c.line(u,v-1,u,v-3,'X')
    u,v=pts[-1]
    c.oval(u-1,v-2,5,5,'L' if 'man-faced' in n else b,'A')
    c.path(h,u+2,v-1,u+3,v-3,u+4,v-3)
    c.path(h,u+2,v+1,u+3,v+3,u+4,v+3)
    for d in (-1,1):
        c.dot(u+1,v+d,p.eye)
        c.dot(u+3,v+d,p.effect or ('G' if p.poison else 'O'))
    return 'Bending double on rows of small feet, with paired feelers and banded rings.'

# Dorsal and trailing edges, measured outwards along each wing from the wrist.
WINGS=[
 ((-1,-2,-4,-5,-6,-6,-5,-4),(2,3,2,1,2,0,-1,0)),
 ((-1,-2,-3,-5,-5,-4,-3,-2),(2,3,2,3,1,0,1,0)),
 ((-1,-2,-2,-3,-4,-4,-4,-5),(2,2,3,1,2,0,-1,-2)),
 ((-1,-2,-3,-3,-3,-3,-2,-1),(2,3,2,3,1,2,1,2)),
 ((-1,-2,-2,-2,-2,-1,0,1),(2,3,2,4,2,3,4,3)),
 ((-1,-1,-2,-2,-1,0,2,3),(2,2,4,3,2,4,5,4)),
 ((-1,-1,-2,-1,0,1,2,4),(1,2,3,2,4,5,6,5)),
 ((-1,-2,-3,-4,-4,-5,-6,-7),(2,3,1,0,1,-1,-3,-5)),
 ((-1,-2,-3,-4,-4,-3,-1,1),(2,3,1,2,1,3,4,3)),
]


def pinions(p,y,kind,span,feathers=False):
    c,r,b,s,h,a=p.c,p.r,p.b,p.s,p.h,p.a
    for d,x in ((-1,7),(1,8)):
        k=kind if d<0 or r.randrange(3) else max(0,min(8,kind+r.choice([-2,-1,1,2])))
        top,bot=WINGS[k]
        width=min(7,span if d==1 else span-r.choice((0,0,0,1)))
        stretch=r.choice((0,0,1,2)) if p.size>1 else r.choice((-1,0,0))
        wrist=r.choice((2,3,4))
        for i in range(1,width+1):
            u=x+d*i
            j=round(7*i/width)
            v=y+top[j]
            z=max(v+1,y+bot[j]+stretch)
            if i==width and not feathers:z=max(v+1,z-1)
            c.line(u,v,u,z,s if (i+wrist)%3==0 or i<=2 else b)
            c.dot(u,v,h)
            if z-v>=3:c.dot(u,z-1,b if i>2 else s)
            c.dot(u,z,'A' if not p.effect or i%2 else p.effect)
            if feathers:
                c.line(u,v+1,u,z-1,s if j%2 else b)
                if j%2:c.dot(u,z,a)
            elif i==wrist:c.dot(u,v-1,a)
        if not feathers and width>=5:
            origin=x+d*wrist
            c.line(origin,y+top[round(7*wrist/width)]+1,x+d*(width-1),y+bot[round(7*(width-1)/width)]-1,s)
            c.dot(origin,y+top[round(7*wrist/width)],h)


def chiropteran(p):
    c,r,n,b,s,h,a=p.c,p.r,p.n,p.b,p.s,p.h,p.a
    vampire='vamp' in n or 'blood' in n or 'M2_VAMPIRE' in p.flags or 'AD_DRLI' in p.damage
    dragon='dragon' in n or 'drake' in n or 'AT_BREA' in p.actions
    gaunt='gaunt' in n or 'byakhee' in n or 'AT_TENT' in p.actions
    fat='fat' in n or 'blob' in n or 'behemoth' in n
    tiny=p.size==0
    heavy=p.size>=3 or fat
    long='long-ear' in n
    span=7 if heavy else r.choice((5,6)) if tiny else r.choice((6,7,7))
    y=r.randint(6,9) if not long else 9
    if 'closed bat' in n:
        c.oval(5,3,6,10,b)
        for d,x in ((1,8),(-1,7)):
            c.path(h,x,3,x+d*3,4,x+d*3,8,x,13)
            c.path(s,x+d,6,x+d*2,7,x,12)
        c.stamp(5,0,'A....A/AA..AA/.XXXX./XHXXHX/.XYYX.',b+s)
        c.outline()
        return 'A sleeping bat wrapped in folded wings.'
    k=r.randrange(len(WINGS))
    pinions(p,y,k,span)
    w=6 if fat or heavy and r.randrange(2) else 4 if not tiny else 3
    height=7 if heavy else r.choice((4,5)) if tiny else r.randint(5,7)
    low=min(13,y-2+height)
    if dragon or gaunt or 'AT_STNG' in p.actions:
        d=r.choice((-1,1))
        c.path(b,8,low-1,8+d*2,low+2,8+d*5,low+1,8+d*6,low-1)
        c.dot(8+d*6,low-2,p.effect or a)
    if 'M1_NOLIMBS' not in p.flags:
        for x,d in ((7,-1),(8,1)):
            dx=r.choice((1,1,2)) if not gaunt else 2
            c.line(x,low-2,x+d*dx,low+1,s)
            c.dot(x+d*dx,low+1,h if not gaunt else 'O')
            if 'AT_CLAW' in p.actions or gaunt:c.dot(x+d*(dx+1),low,a)
    c.oval(8-w//2,y-2,w,height,b)
    c.line(7,y,7,low-2,h)
    c.line(8,y,8,low-1,s)
    if p.ink:p.ink.keel(c,y,low,gaunt,vampire)
    if 'M1_NOHEAD' not in p.flags:
        z=y-r.choice((0,1,1,2))
        ear=6 if long else r.choice((3,4,4)) if not tiny else 3
        for x,d in ((6,-1),(9,1)):
            tilt=r.choice((0,1)) if not dragon else 1
            top=max(1,z-ear)
            c.line(x+d,z+1,x+d*(tilt+1),top,'A')
            c.line(x,z,x+d*tilt,top,b)
            c.line(x-d,z-1,x,top+1,a if dragon else h)
            c.dot(x+d*tilt,top,'O' if dragon else b)
            if dragon:c.dot(x+d*tilt,top+1,'X')
        c.box(6,z-1,4,3,b)
        if 'M1_NOEYES' not in p.flags:c.box(6,z,4,1,'A')
        c.line(6,z+1,9,z+1,s)
        c.dot(7,z-1,h)
        if 'M1_NOEYES' not in p.flags:
            for x in (6,9):c.dot(x,z,'D' if vampire else ('H' if p.eye=='D' else p.eye))
        c.box(7,z+1,2,1,'A')
        c.dot(7,z,h)
        c.line(7,z+2,8,z+2,'Y' if vampire else s)
        if 'teethless' not in n and ('AT_BITE' in p.actions or vampire):
            for x in (6,9):
                c.dot(x,z+2,'N' if vampire else 'O')
                if vampire:c.dot(x,z+3,'D')
        if 'M2_LORD' in p.flags or re.search(r'\blord\b',n):c.stamp(6,z-3,'X..X/XHHX')
    if 'BELL' in p.gear:c.line(7,low,7,11,'X')
    if p.effect and ('AT_BREA' in p.actions or 'AT_SPIT' in p.actions or 'fire' in n):
        c.path(p.effect,7,y+2,7,y+4,6,y+4,7,14)
        c.dot(8,14,h)
    if 'AT_TENT' in p.actions:
        c.path(a,6,y+1,5,y+4,3,y+4,3,y+3)
        c.path(h,9,y+1,10,y+3,9,y+5)
    c.outline()
    motion=['High arched wings','Bent wrists','Swept tips','Level glide','Banked wings','Downward stroke','Deep downstroke','Vertical wingtips','Cupped wings'][k]
    return motion+(' and a barbed tail.' if dragon else ' and blood-tipped fangs.' if vampire else ' and elongated claws.' if gaunt else ' with tall pointed ears.' if long else ' with ribbed membranes.')


SONGBIRD=re.compile(r'chaffinch|nightingale|thrush|swallow|kirinki|pheasant|grosbeak|budgie|albatross|gull|pidge|peacock|nighthawk|spearow|fearow|huntbird|suzume|enaga|alkonost|fenghuang|suzaku|farfetch|crebain|thunderbird|zapdos|murdatrice|sperrber|gorcrow|crow|raven|shantak|wingless bird|chiokovo')
WADER=re.compile(r'kiwi|ostrich|cassowary|emu\b|doduo|dodrio|dodo|chocobo|heron|shoebill|peacock|boyciana')
WATER=re.compile(r'swan|waterfowl|pelican')
HUNTER=re.compile(r'\broc\b|gnoroc|buzzard|raptor|nighthawk|shantak|pterodactyl')
FIREBIRD=re.compile(r'phoenix|fenghuang|suzaku|fire bird')


def avian(p):
    c,r,n,b,s,h,a=p.c,p.r,p.n,p.b,p.s,p.h,p.a
    owl=p.shape=='owl'
    parrot=p.shape=='parrot' or 'budgie' in n
    penguin=p.shape=='penguin'
    longneck=bool(WADER.search(n) or 'swan' in n)
    duck=p.shape=='duck' or WATER.search(n)
    hunter=p.shape=='raptor' or HUNTER.search(n)
    phoenix=p.shape=='phoenix' or FIREBIRD.search(n)
    crow=p.shape=='raven' or 'crow' in n or 'raven' in n
    widebill='toucan' in n or 'pelican' in n or 'shoebill' in n
    slim='kiwi' in n or 'heron' in n
    small=p.size<=1 and not (duck or widebill or hunter or longneck)
    beak='X' if not crow else 'R'
    flying=not (penguin or duck or longneck or widebill or 'grounded' in n or 'wingless' in n) and ('airborne' in n or hunter or phoenix or r.randrange(3)==0)
    if owl:
        x=r.choice([7,8])
        y=r.choice([4,5,6])
        if flying:pinions(p,y+3,r.randrange(6),7,True)
        else:
            c.oval(x-4,y,9,9,s)
            for d in (-1,1):c.line(x+d*3,y,x+d*r.choice((3,4)),13,b)
        c.oval(x-2,y+2,5,7,a)
        for i in range(2):
            c.path(s,x-1,y+4+2*i,x,y+5+2*i,x+1,y+4+2*i)
        for d in (-1,1):
            c.line(x+d,y+7,x+d*2,14,'X')
            c.line(x+d*2,y,x+d*4,max(y-4,1) if 'horned' in n else y-2,b)
        c.oval(x-4,y-2,9,6,b)
        for d in (-1,1):
            c.oval(x+2*d-1,y-1,3,3,'X')
            c.dot(x+2*d,y,'A')
            c.line(x,y-1,x+d*3,y-2,h)
        c.dot(x,y+2,'X')
        c.outline()
        return 'Frontal owl with paired facial discs, hooked bill and barred breast.'
    if penguin:
        w=5 if 'baby' in n else r.choice([6,7])
        x=r.choice((7,8))
        y=5 if 'baby' in n else r.choice([2,3])
        for d in (-1,1):
            c.line(x+d*2,13,x+d*3,14,'X')
            c.line(x+d*2,y+4,x+d*r.choice([4,5]),r.choice([8,10,11]),s)
        c.oval(x-w//2,y+2,w,12-y,b)
        c.oval(x-1,y+4,4,9-y,'N')
        c.oval(x-2,y,5,5,b)
        c.dot(x+1,y+2,'N')
        c.line(x+2,y+3,x+4,y+3,'X')
        if 'emperor' in n:c.line(x-1,y+3,x,y+4,'X')
        c.outline()
        return 'Upright penguin with splayed flippers, white front and short golden bill.'
    y=r.choice([7,8,9])
    if longneck:y=8
    if duck and not longneck:y=9
    x=7 if not widebill else 5
    length=6 if small else r.choice((7,8,9))
    H=4 if small else 5 if duck else r.choice((5,6))
    if 'peacock' in n:
        c.oval(1,1,8,11,'F')
        for i in (2,4,6):
            c.path('G',i,3,5,10)
            c.dot(i,3,'B')
    if phoenix:
        for i in range(3):
            c.path(('D','C','H')[i],7,y,5-i,y+3,4-i,14,2-i,12+i)
    elif 'swallow' in n:
        c.path(s,1,y-4,6,y,1,y+3)
    else:
        tip=r.randint(max(1,y-4),min(13,y+3))
        c.line(x-2,y,1,tip,s)
        c.line(x-1,y,1,tip+1,'N' if 'magpie' in n else b)
    if 'M1_NOLIMBS' not in p.flags:
        for d in (-1,1):
            lx=x+d*r.choice((1,2))
            z=14 if longneck else min(14,y+r.choice((4,5,6)))
            if flying:z=y+r.choice((3,4,5))
            k=lx-r.choice((0,1)) if not flying else lx+1
            c.path('K',lx,y+1,k,(y+z)//2,lx,z)
            c.line(lx,z,min(14,lx+(2 if duck or hunter else 1)),z,'X')
            if hunter:c.dot(lx+2,z+1,'O')
    if flying:
        pinions(p,y-1,r.choice([0,1,2,3,7,8]),7 if not small else 6,True)
        c.oval(x-length//2-1,y-H//2-1,length+2,H+1,'A')
    c.oval(x-length//2,y-H//2,length,H,b)
    c.line(x-1,y+1,x+2,y+1,'N' if 'magpie' in n else a)
    if not flying and 'wingless' not in n:
        c.oval(x-length//2,y-H//2,length-2,H-1,s)
        c.line(x-2,y-1,x+1,y-1,h)
        c.line(x-3,y,x-1,y,b)
    if p.ink:p.ink.plume(c,x,y,duck,hunter,flying,phoenix)
    hx=x+r.choice((2,3))
    hy=r.randint(2,4) if longneck else y-r.choice((2,3,4))
    if 'kiwi' in n:hy=y-1
    if slim:hx=9
    if widebill:hx=8
    heads=3 if 'dodrio' in n else 2 if 'doduo' in n else 1
    for i in range(heads):
        u=hx-i*4
        v=max(2,hy+i%2)
        c.path(s,x+1,y,u-2,v+2,u,v)
        c.path(b,x+2,y,u-1,v+2,u,v)
        if 'vulture' in n:c.line(u-1,v,u-1,y-1,'L')
        if flying:c.oval(u-3,v-2,6,6,'A')
        c.oval(u-2,v-1,4,4,'L' if 'vulture' in n else b)
        c.dot(u-1,v-1,h)
        if p.effect:c.line(x-2,y,x,y,p.effect)
        if 'M1_NOEYES' not in p.flags:
            c.dot(u,v,'A' if b in 'NOZHCGQWPLU' else 'N')
            c.dot(u+1,v,'A')
        if widebill:
            c.oval(u+1,v,6,3,'X')
            c.line(u+2,v+2,u+5,v+2,'C' if 'toucan' in n else 'L')
            c.dot(u+6,v+1,'A')
        elif slim:c.line(u+2,v+1,14,v+(4 if 'kiwi' in n else 1),'X')
        elif duck:
            c.box(u+1,v+1,4,2,'C')
            c.line(u+1,v+1,u+4,v+1,'X')
        elif hunter or parrot:
            c.path(beak,u+1,v+1,u+3,v+1,u+3,v+2)
            c.dot(u+2,v+1,'H')
        else:
            c.line(u+1,v+1,u+(3 if crow else 2),v+1,beak)
            c.dot(u+1,v+2,h)
        if phoenix or 'spiky' in n or 'cassowary' in n or 'pheasant' in n:
            c.path('D',u,v-1,u-2,v-2,u-3,v-2)
            c.dot(u-2,v-1,'C')
    if re.search(r'\b(?:arrow|bolt|bullet)\b' if p.ink else 'arrow|bolt|bullet',n):
        c.line(3,y,11,y,'K')
        c.stamp(9,y-1,'Q../OOQ/Q..' if 'bullet' not in n else 'XX./OXX/XX.')
    if 'thieving' in n:c.dot(hx+2,hy+2,'X')
    c.outline()
    return ('Flaming tail and raised primary feathers' if phoenix else 'Broad paddle bill and webbed toes' if duck and not widebill else 'Long bill and thin legs' if slim else 'Heavy two-tone bill' if widebill else 'Long legs and a tall neck' if longneck else 'Hooked beak and outstretched talons' if hunter else 'Deep hooked beak' if parrot else 'Forked tail' if 'swallow' in n else 'Pointed beak and dark tail feathers')+(' in flight.' if flying else ' in profile.')


def equipment(p):
    c,g=p.c,' '.join(p.gear)
    if re.search('RIFLE|RAYGUN|KALASH|BLASTER|MACHINE_GUN',g):
        c.stamp(8,8,'.....A../AQPPPNPA/RAAAAAA./.AR.A.../..A.....')
        return 'A gun barrel projects to the right.'
    if 'BOW' in g:
        c.stamp(9,5,'..A.../..KA../..QKA./..QKA./KKKKKO/..QKA./..QKA./..KA../..A...')
        return 'A wooden bow frames the right side.'
    if 'FISHING' in g:
        c.path('K',8,9,12,3,14,4)
        c.path('P',14,4,14,9,13,9,13,8)
        return 'A fishing hook hangs from a rod.'
    if re.search('SCYTHE|HOE_|SPEAR|TORCH|QUARTERSTAFF|PHEONIX|TRIDENT|CLUB|BLADE|SCALPEL|QATAR|KATANA',g):
        c.path('J',10,13,12,3)
        if 'TRIDENT' in g:c.stamp(10,1,'Q.Q.Q/Q.Q.Q/.QQQ.')
        elif 'SCYTHE' in g or 'HOE_' in g:c.stamp(10,2,'QQQP./...OP/....P')
        elif 'CLUB' in g:c.stamp(11,2,'KOK/KKO/.K.')
        elif 'TORCH' in g or 'PHEONIX' in g:c.stamp(11,1,'.C./DHC/.CD')
        else:c.stamp(11,1,'..Z/.PO/.P./.P./XKX')
        return 'The weapon is held upright.'
    if 'SHIELD' in g:
        c.oval(8,5,6,8,'X','A')
        c.oval(10,7,3,3,'Q')
        return 'A broad shield guards the flank.'
    if 'BELL' in g:
        c.stamp(6,10,'.XA./.XX./XHHX/.AA.')
        return 'A brass bell hangs below.'
    return ''


def person(p):
    c,r,n,b,s,h,a=p.c,p.r,p.n,p.b,p.s,p.h,p.a
    x=r.choice((6,7))
    y=r.randint(2,4)
    wings=p.family=='bat' and ('M1_FLY' in p.flags or 'harpy' in n or p.shape=='harpy')
    arach='ettercap' in n or 'womanspider' in n
    kick='AT_KICK' in p.actions
    if wings:pinions(p,7,r.randrange(6),7,p.shape=='harpy' or 'harpy' in n)
    limbless='M1_NOLIMBS' in p.flags
    if arach and not limbless:
        for d in (-1,1):
            for i in (0,1,2):
                c.path(s,x,6+i,x+d*5,3+3*i,x+d*6,6+3*i)
                c.dot(x+d*5,3+3*i,h)
    if limbless:
        c.oval(x-r.randint(2,4),7,r.randint(6,8),r.randint(6,8),s)
        c.oval(x-1,9,4,4,b)
    for d in (() if limbless else (-1,1)):
        z=10 if d>0 and kick else 14
        u=x+d*(r.choice((4,5,6)) if z==10 else r.randint(1,3))
        c.path(s,x+d,9,u-d,11,u,z)
        c.line(x+d,10,u,z,b)
        c.box(u-1,z-1,3,2,a if kick else s)
        if wings and not kick:c.dot(u+d,z,'X')
        shoulder=x+d*2
        hand=x+d*r.randint(3,5)
        v=r.choice((6,8,9,10))
        c.path(b,shoulder,6,shoulder+d,8,hand,v)
        c.dot(hand,v,'L' if not arach else h)
    c.oval(x-2,5,5,6,b)
    c.path(h,x-1,6,x-1,8,x,8)
    c.line(x-2,9,x+2,9,s)
    c.dot(x,9,'X')
    if 'M1_NOHEAD' not in p.flags:
        c.oval(x-2,y-1,5,5,b if arach else 'L')
        c.line(x-2,y,x+2,y,s)
        c.line(x-1,y-1,x+1,y-1,b)
        if 'M1_NOEYES' not in p.flags:
            for d in (-1,1):c.dot(x+d,y+1,p.eye if arach else 'A')
        if p.shape=='harpy' or 'harpy' in n:c.dot(x,y+2,'X')
        if re.search(r'\b(?:lord|thunderlord|princess)\b',n):c.stamp(x-2,y-2,'X.X.X/XXDXX')
    if 'leash' in ' '.join(p.gear).lower():
        c.line(10,8,12,13,'K')
        c.stamp(9,10,'J.J..J/JXJJJJ/.JJJJ./.J..J.','O')
    c.outline()
    if limbless:return 'A limbless figure with a rounded lower body.'
    return ('Winged figure with outstretched arms.' if wings else 'Spider hybrid with jointed arms.' if arach else 'High kick with a raised boot.' if kick else 'Wide stance with a belted tunic.')


def singular(p):
    c,r,n,b,s,h,a=p.c,p.r,p.n,p.b,p.s,p.h,p.a
    if p.shape=='vehicle' or n=='bat car':
        height=r.randint(3,5)
        x=r.randint(3,6)
        span=r.randint(5,8)
        if n=='bat car':pinions(p,7,1,7)
        c.box(x,height,span,9-height,b)
        c.box(x+1,height+1,span-2,7-height,'P')
        c.line(x+span//2,height+1,x+span//2,7,s)
        c.box(1,8,14,4,b)
        c.line(2,8,13,8,h)
        c.box(13,9,2,1,'H')
        c.dot(1,9,'D')
        for u in (r.choice((2,3)),r.choice((9,10,11))):
            c.oval(u,10,4,4,'A')
            c.box(u+1,11,2,2,'Q')
        if 'laser' in n:c.path('D',9,5,9,2,15,2)
        if 'porter' in n:c.box(1,4,4,4,'J')
        if 'upgraded' in n:c.stamp(1,3,'X../X../XXX',a)
        if 'expensive' in n:c.line(1,10,14,10,'X')
        note='Windowed cab, headlight and two wheels with grey hubs.'
    elif 'drone' in n or 'bomber' in n:
        c.oval(6,1,4,13,b)
        c.box(1,6,14,2,b)
        c.line(2,5,13,5,h)
        c.box(4,12,8,2,s)
        c.box(7,3,2,2,'P')
        if 'bomber' in n:
            for x in (2,4,11,13):c.line(x,4,x,8,s)
        else:c.line(7,10,8,10,'D')
        note='Overhead view of a fixed-wing aircraft.'
    elif 'literal letter' in n or n=='bat file':
        if n=='bat file':
            c.box(4,1,8,13,'O')
            c.stamp(4,3,'XXX..XXX/.XXXXXX./..X..X..',b)
            for y in (8,10,12):c.line(5,y,10,y,s)
            note='Folded script page with a miniature bat emblem.'
        else:
            c.stamp(3,3,'..XXXXX../.XYYYYXX./......XX./..XXXXXX./.XX...XX./XX....XX./XX....XX./.XX..XXX./..XXX..XX',b+h)
            note='The literal lowercase letter in a rounded typeface.'
    elif ('boot' in n or 'sandal' in n) and p.shape!='humanoid':
        if 'steel' in n:
            # View the cap head-on, leaving the heel strap open.
            c.oval(4,2,8,12,b)
            c.oval(5,3,6,9,s)
            c.path(a,5,5,10,8)
            c.path(h,10,5,5,8)
            c.oval(3,8,10,6,'P')
            c.line(5,9,9,9,'Z')
            c.line(5,13,10,13,'R')
        elif 'sandal' in n:
            c.path(b,3,10,3,6,5,6,9,10,10,8,12,8,13,11)
            c.box(2,11,12,2,s)
            c.box(2,12,4,2,b)
            if 'wedge' in n:c.line(4,13,10,12,a)
        else:
            c.box(3,2,6,10,b)
            c.box(3,9,10,4,b)
            c.box(3,12,11,2,s)
            for y in range(3,9,2):c.line(6,y,8,y,h)
            c.line(4,2,7,2,a)
        note='Cross straps behind a polished steel toe.' if 'steel' in n else 'Strapped footwear with a broad heel.' if 'sandal' in n else 'A high boot with horizontal lacing.'
    elif 'swarm' in n or 'double bat' in n:
        for x,y in ([(1,3),(8,9)] if 'double' in n else [(8,1),(1,6),(8,11)] if n.startswith('swarm') else [(1,1),(8,5),(2,10)]):
            if p.family=='bat':c.stamp(x,y,'X.Y.Y.X/XXXZXXX/.XXYXX./..X.X..',b+s+h)
            elif 'centipede' in n:c.stamp(x,y,'X.X.X../.XXYXXZ/X.X.X..',b+s+h)
            else:c.stamp(x,y,'X..X..X/.XXYXX./.XZZZX./X..X..X',b+s+h)
        note='A loose cluster of miniature individuals.'
    elif n in ('stalactoid','piercoid'):
        c.stamp(4,1,'XXYXYYX/.XXZYY./.XXZY../.YXZYY./..XZXY./..XZXY./..XZX../..YX.../..YX.../...X.../...X...',b+s+h)
        if 'stalact' in n:c.stamp(1,1,'XXX/XYY/.XY/.X.',b+s+h)
        note='Eyeless tapering cave spike with a vertical cutting edge.'
    elif n=='moa constrictor':
        c.oval(2,9,12,5,b)
        c.oval(4,10,8,2,s)
        c.path(b,4,10,3,6,6,3,10,3)
        c.path(h,5,10,4,6,6,4,10,4)
        c.oval(8,2,5,4,b)
        c.dot(11,3,'H')
        c.path('D',12,4,14,5,14,6)
        note='Coiling snake with lifted neck and extended tongue.'
    elif 'razor' in n:
        c.path('P',2,4,10,4,13,2,13,6,3,6,2,4)
        c.line(3,5,12,5,'N')
        c.line(3,7,11,13,b)
        c.line(4,7,12,13,s)
        note='Open straight razor with a polished edge.'
    elif 'fungus' in n or 'mushroom' in n:
        pinions(p,8,r.randrange(6),6)
        c.oval(6,6,4,7,'O')
        c.oval(3,3,10,5,b)
        c.line(4,7,11,7,s)
        c.box(6,4,2,2,h)
        c.dot(10,5,a)
        note='Cap and pale stalk suspended between wings.'
    else:return None
    c.outline()
    return note


class Pose:
    def __init__(self,m,attempt):
        self.c=Canvas()
        self.r=rng(m,attempt)
        self.n=m['name'].lower()
        self.ink=m.get('_wild')
        self.family=m['family']
        self.shape=m['form']['shape']
        self.size=m['size']
        self.gear=m['gear']
        self.b,self.s,self.h,self.a=colors(m)
        if self.b=='A':self.b,self.s,self.h='R','A','Q'
        self.flags=set(m['flags'])
        self.actions={a[0] for a in m['attacks']}
        self.damage={a[1] for a in m['attacks']}
        self.poison=bool({'AD_DRST','AD_POIS','AD_VENO','AD_DRDX'}&self.damage)
        self.eye='D' if self.b in 'NWZOXH' else 'H' if self.b in 'EAVSYRJ' else 'N'
        self.effect=next((color for damage,term,color in [
          ('AD_FIRE',r'fire|flam|lava','C'),('AD_COLD',r'\bice(?:d)?\b|frost|snow','Z'),
          ('AD_ELEC',r'electr|lightning|thunder','H'),('AD_ACID',r'acid','G'),
          ('AD_DRLI',r'blood','D')] if damage in self.damage or re.search(term,self.n)),None)


def draw(m,attempt=0):
    p=Pose(m,attempt)
    n=p.n
    note=singular(p)
    if not note:
        if p.family=='spider':
            if p.shape in ('millipede','centipede','scorpion','larva') or 'scorpio' in n or 'centipede' in n or n=='megawhippet':
                note=segmented(p)
            elif n in ('arachnotron','kalachnotron','werespider'):
                note=arachnid(p)
            elif p.shape in ('humanoid','elf','soldier') or 'M1_HUMANOID' in p.flags or re.search('femmy|agent|teacher|officer|cop$|girl|mistress|spider boy|president',n):
                note=person(p)
            else:note=arachnid(p)
        elif (p.shape in ('bird','owl','raven','raptor','duck','penguin','phoenix','parrot') or SONGBIRD.search(n) or HUNTER.search(n) or FIREBIRD.search(n) or WATER.search(n) or WADER.search(n) or 'toucan' in n):
            note=avian(p)
        elif p.shape in ('harpy','human','soldier') or 'harpy' in n or 'M1_HUMANOID' in p.flags:
            note=person(p)
        else:note=chiropteran(p)
    gear=equipment(p) if p.gear else ''
    return p.c.tile(),(note+' '+gear).strip()
