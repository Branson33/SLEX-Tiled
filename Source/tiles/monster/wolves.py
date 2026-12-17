"""Dogs, felines and the occasional car that barks. Draw at native resolution."""
import re

from .paws import Canvas, colors, rng

# Anatomical anchors. Forehead, shoulder, hip, near front paw and near back paw.
POSES = {
    'bound': (1,3, 6,7, 11,8, 1,10, 14,11),
    'spring': (2,2, 7,6, 11,9, 3,8, 12,14),
    'crouch': (1,7, 6,10, 11,8, 2,13, 10,13),
    'trot': (1,4, 6,8, 11,8, 4,14, 9,13),
    'lunge': (1,5, 6,9, 11,7, 3,14, 14,9),
    'sit': (3,2, 7,8, 10,11, 5,14, 9,14),
    'beg': (4,1, 8,7, 9,11, 3,10, 7,14),
    'prowl': (1,6, 6,9, 11,9, 3,13, 13,13),
    'arch': (1,5, 6,8, 11,7, 6,14, 11,14),
    'point': (1,3, 6,8, 11,8, 3,11, 13,14),
    'rear': (3,2, 7,8, 9,10, 1,7, 10,14),
    'pounce': (1,6, 6,9, 11,6, 3,13, 14,6),
    'watch': (2,2, 7,8, 11,9, 6,14, 12,14),
    'rest': (2,6, 7,10, 11,10, 2,13, 8,13),
}
# Pigment tokens X coat, Y shade, Z highlight. Faces can look out or left.
CAT = (
    'X....X/XZ..ZX/XXXXXX/AXXXAX/ZZAYZZ/.YZZY.',
    '.X..X./.XXZX./.XXXXY/AXXYXY/ZZAXYY/.YYZY.',
    'X....X/XZ..ZX/XXZZXX/XAXXAX/ZZAYZZ/.ZZZZ.',
)
DOG = (
    '....XX/..ZXXY/.ZAXXY/AXZXY./ZZZY../.YY...',
    '..Y.X./..XXZ./.ZAXXY/AZXXXZ/ZZZZY./.YY...',
    '.Y..YY/.XZXXY/.XAXXY/AZZXY./.ZZZY./..YY..',
)
PUP = (
    'YY..YY/YXZZXY/YAXXAY/YZAAZY/.ZZZZ./..YY..',
    '.X..X./.XXZX./.AXXAX/.ZAAZY/..ZZY.',
)
WILD = ('..X..X/..XXZX/..ZXXX/.ZAXXY/AXZZXZ/ZZZYY.', '..X.X./..XXXZ/.ZAXXY/AXXXXX/ZZZYYZ/.YY...')
SMALL = ('..X.X/..XXY/.ZAXY/AZZXY/.ZZY.', 'X...X/XZXZX/XAXAX/ZZAZZ/.YZY.')
FIRE=r'\bfire(?!proof)|flame|inferno|\bhell|lava|magma|brimstone|volcan|blaze'
ICE=r'\bice(?:d|block)?\b|cold|freeze|frozen|winter|polar|frost|snow'
LIGHTNING='electric|shock|lightning|spark'
TOXIC='poison|acid|toxic|venom|stench'
WATER='water|aquatic|splash|eel-'
def element(name, damage, default,modern=False):
    for expr,effect,pair,kind in (
        (FIRE,'AD_FIRE','CH','flame'), (ICE if modern else 'ice |cold|freeze|frozen|winter|polar|frost|snow','AD_COLD','BZ','frost'),
        (LIGHTNING,'AD_ELEC','HN','bolt'), (TOXIC,'AD_DRST','FG','venom'),
        (WATER,'AD_WATR','BW','wave'), ('dark|shadow|nether|death','AD_DARK','ST','shade'),
        ('blood|vampir|menstruation','AD_DRLI','YD','blood'),
        ('acid','AD_ACID','GH','acid'), (r'\bholy\b|\blight\b|sun-|shining','AD_BLND','XN','light'),
        ('mind|dream|memory|thought|sanity|illusion|mirage|disenchant|magic','AD_CONF','TI','spell'),
        ('crystal|diamond|silver|steel|metal','AD_GLSS','PZ','facet'),
        ('energy|plasma|ether|cosmic|mana','AD_MAGM','IW','arc'),
        ('sound|vibration|drum|clapper','AD_SOUN','QZ','echo')):
        if re.search(expr,name) or effect in damage:
            return pair,kind
    return default, 'breath'

def special(n,original,b,d,h,c):
    """Inanimate exceptions to the symbol family. Each car has a different body."""
    if n=='seal':
        c.stamp(1,2,'..ZZZX/.ZXXXXY/.ZAXXXY/AOOZXXY/OOOZXXY/..OZXXXY/..OZZXXXY...XY/..YOZZZZXXXYYY/...YXXXYYXXYY/...YXZYXYYYYY/....YYZYY...XY/......ZXY',b+d+h)
        return 'A whiskered seal resting on a broad flipper with the hind flippers raised'
    if original=='vehicle' or n in ('hot dog van','ohnesubishi'):
        roof, glass, desc = {
            'ohnesubishi': ('....RRRRRRRR/....XXXXXXXY','...XZZZXXXXY/..XZPPPXYYXY/..XPPPPXXXXY','compact delivery truck with a flat roof'),
            'taxi': ('......HXH/....XXXXXXX','...XZZXZZZZX/..XZZPXZZPPPX','taxi with an amber roof light and a checkered belt'),
            'lada': ('....ZZZZZZZZZ','...XZZXZZXZZX/..XZZPXZPXPZX/.XZZPPXPPXPPX','boxy hatchback with upright window posts'),
            'subaru': ('....ZZZZZZ','...XZZXPZZX','low roadster with a tail spoiler'),
            'mitsubishi': ('....XXX','...XZZZX../..XZZPPX/.XZZPPPX..XXX','open pickup with a stepped cab'),
            'arctic car': ('.....QQQQQQQ/...ZZZZZZZZZZ','..XZZZXPZZZZX/.XZZPPXPPPZZX/.XPPPPXPPPPPX','high-clearance car with a snow rack'),
            'hot dog van': ('....LLLLLLLL/...LDDDDDDDDL/....LLLLLLLL','...XXXXXXXXXXX/..XZZXONNNNNOX/.XZZPXOHDHCHOX/.XPPPXOOOOOOOX','food van with a frankfurter sign'),
        }[n]
        y=9-glass.count('/')-1
        c.stamp(1,y-1-roof.count('/'),roof,b+d+h)
        c.stamp(1,y,glass,b+d+h)
        c.stamp(1,9,'ZZXXXXXXXXXXXX/HXXXXXXXXXXXDY/RRYYYXXXXYYYRR',b+d+h)
        if n=='ohnesubishi':
            c.stamp(1,9,'XHHX/PQQP/RRRR',b+d+h)
            c.stamp(11,2,'...R/..R./..R./..R./..R./..R./..R.')
        if n=='taxi': c.stamp(3,10,'ANANANANAN')
        if n=='subaru': c.stamp(12,5,'RRR/.R./.R./.Y.', b+d+h)
        if n=='arctic car': c.box(2,12,12,1,'R')
        for x in (3,11): c.stamp(x,11 if n!='arctic car' else 12,'ARA/RNA/AAA')
        return desc
    if original=='garment':
        if 'blue' in n:
            c.stamp(3,2,'ZZZZZ/XXXXX/YYYYY/XXXXY/XXXXY/XXXYY/XXXYY/XXXY./XXXYY./ZXXXYY/ZZZXXXYY/.ZZXXXXY/..YYYYY',b+d+'B')
            c.stamp(9,2,'ZZZZ/XXXX/YYYY/XXXY/XXXY/XXXY/XXXY/XXYY/XXXY/XXXXYY/.ZXXXY/..YYY',b+d+'B')
        elif 'red' in n:
            c.stamp(2,3,'..ZZZZ..ZZZZ/..XXXX..XXXX/..NNNN..NNNN/..XXXX..XXXX/..ZZXX..ZZXX/..XXXX..XXXX/..XXXY..XXXY/.XXXYY.XXXYY/OXXXYYOXXXYY/OXXYY.OXXYY./.YY....YY...',b+d+h)
        else:
            c.stamp(1,1,'...ZZZZ/...XXXX/...IZZI/...XXXY/...XXXY/..ZXXY/..XXXY/.ZXXYY/XXXYY/XXYY/.YY',b+d+h)
            c.stamp(7,3,'...ZZZZ/...XXXX/...IZZI/...XXXY/...XXXY/..ZXXY/..XXXY/.ZXXYY/XXXYY/XXYY/.YY',b+d+h)
        return 'A pair of knitted socks with deep cuffs and turned heels'
    if 'winter boot' in n:
        c.stamp(2,1,'....OOOOOOO/...ONNNNNNNO/....OZZZZOO/....YXXXXXY/....COOOOXY/....YXXXXXY/....COOOOXY/....YXXXXXY/...ZZXXXXXY/.ZZXXXXXXYY/OXXXXXYYYYY/YYYYYYYYYYY/RRARRRARARR',b+d+h)
        return 'A tall fur-lined boot with twin buckles and a lug sole'
    if n=='impatience pin':
        c.stamp(4,1,'..ZZZ/.ZXZZX/ZXXXXXY/ZXZXXYY/XXAXAXY/.XXYYY/..YYY/...N/...P/...P/...P/...P/...P/...R',b+d+h)
        return 'A large enamel pin with a needle point'

def tail(c,x,y,tip,coat,r,kind):
    b,d,h=coat
    # Draw the far side of curled tails behind the thigh, plumes brushed to a point.
    if kind=='bob':
        c.path(d,x,y,x+2,y-1,x+2,y-2)
        c.line(x,y-1,x+2,y-2,b)
        return
    if kind=='fan':
        for u,v in ((7,2),(10,1),(13,2),(14,5),(14,9),(14,12),(12,14),(8,14),(7,12)):
            c.line(x,y,u,v,d)
            c.line(x-1,y,u-1,v,b)
            c.dot(u,v,tip)
        return
    k=r.randrange(5)
    level=r.randint(2,5)
    bend=r.randint(1,3)
    edge=r.choice((13,14))
    if kind=='down': k=4
    if kind=='brush': k=r.choice([0,2]); edge=14; level=2
    if kind=='whip' and y>=8: k=r.choice([0,1,2,2])
    if kind in ('hook','fork','sting','tentacle'): k=r.randrange(2)
    paths=(
        (edge,y-2,edge,level+1,edge-1,level,edge-bend,level,edge-bend-1,level+1),
        (edge,y-1,edge,y-3,edge-bend,y-5,edge-bend,level-1,edge-bend+1,level-1),
        (edge,y-2,edge,level),
        (edge,y+2,edge,y+3,edge-bend,y+4,edge-bend-2,y+4),
        (edge-1,y+2,edge,y+4,edge-1,y+5,edge-2,y+5),
    )
    pts=[max(1,min(14,v)) for v in paths[k]]
    if kind in ('brush','plume'):
        for dx,dy,t in [(-1,1,d),(-1,0,b),(0,1,b)]:
            c.path(t,x,y,*(max(1,min(14,v+(dx if i%2==0 else dy))) for i,v in enumerate(pts)))
        c.line(*pts[-4:],tip if k==0 else h)
        if k==2: c.line(13,level,13,level+1,tip)
    if kind in ('fork','tentacle'):
        c.path(d,x,y,12,5,12,3,11,2,9,3)
        c.path(h,x,y,11,5,10,4,9,4)
    c.path(b,x,y,*pts)
    u,v=pts[-2:]
    c.dot(u,v,tip)
    if kind in ('sting','tuft','brush'):
        c.oval(max(1,u-1),max(1,v-1),3,3,tip)
        c.dot(u,v,tip if kind=='brush' else h if kind!='sting' else 'A')
    if kind=='sting': c.line(u,v,u-2,v+2,'O')

def wing(c,x,y,b,d,h,r):
    end=r.randint(10,14)
    t=r.randint(1,3)
    c.path(d,x,y,end,t+1,end-1,t+4,x+1,y)
    for k in range(3):
        c.line(x,y,end-k,t+k*2,b)
        c.line(x+1,y,end+1-k,t+k*2,h)
    c.path(d,x,y,x+1,t+2,end,t)
    c.path(h,x,y-1,x+1,t+1,end,t)

def draw(m,attempt):
    c=Canvas()
    r=rng(m,attempt)
    base,d,h,a=colors(m)
    b=base if base!='A' else 'R'
    if b==d: d='A' if b=='R' else 'R'
    if b=='J': h='X'
    if b==h: h='O' if b=='N' else 'N'
    if b=='N': h='O'
    n=m['name'].lower()
    fl=set(m['flags'])
    if 'M5_JONADAB' in fl: n=''
    f=m['form']['shape']
    feline=m['family']=='feline'
    def has(pattern): return re.search(pattern,n) is not None
    def finish(note):
        c.outline()
        return c.tile(),note+'.'
    nonanimal=special(n,f,b,d,h,c)
    if nonanimal: return finish(nonanimal)
    attacks={x[0] for x in m['attacks']}
    damage={x[1] for x in m['attacks']}
    gear=set(m['gear'])
    size=m['size']
    mini=size<=1 or has(r'\b(pup|puppy|cub|kitten|tiny|little|scrawny)\b')
    giant=size>=4 or has('giant|mega |huge|thick |muscle|corpulent|fat cat|dire ')
    eyes='M1_NOEYES' not in fl and n!='blind dog'
    head='M1_NOHEAD' not in fl
    mist='M1_UNSOLID' in fl or 'M1_AMORPHOUS' in fl
    limbs='M1_NOLIMBS' not in fl
    serpent=f=='snake' or 'M1_SLITHY' in fl or has('eel-dog|serpent-necked')
    flight='M1_FLY' in fl or has('flying |manticor|sphinx')
    person=limbs and (f=='humanoid' or 'M1_HUMANOID' in fl or has('cat girl|girl$|cat sister'))
    breath=bool(attacks & {'AT_BREA','AT_BEAM','AT_SPIT'}) and head
    magic,elemental=element(n,damage,h+a,m.get('_wild'))
    ec,glint=magic
    if has('wolf|warg|wolph|husky'): f='wolf'
    if has('fox|fenek|vulpen|kitsune|ninetales|vulpix'): f='fox'
    if has('coyote|jackal|checkal'): f='jackal'
    if has('hyenadon'): f='hyena'
    if has('racoon'): f='raccoon'
    if has('ermine|marten'): f='weasel'
    if has('tiger|tora'): f='tiger'
    if has(r'\b(?:super)?lion\b') and not has('lioness|mountain lion'): f='lion'
    if has('lioness|mountain lion|panther|jaguar|cheetah|cheatah|leopard|serpopard|kamadan'): f='panther'
    if has('serval'): f='lynx'
    brush=f in ('fox','wolf','raccoon','sheep') or has('persian|fluffy')
    slim=f in ('weasel','jackal') or has('cheetah|cheatah|scrawny|dingo|terrier')
    mane=f=='lion' or has('sphinx|manticor')
    armored='M1_THICK_HIDE' in fl or has('robotic|cyber|automatic|techcat|metal|combat|statue')
    horned='AT_BUTT' in attacks or has('demon|fiend|houndoom|ramkitten|hell')
    savage=f in ('wolf','jackal','fox','hyena') or has('wild |rabid|rage|feral|dingo|vicious')
    saber=has('sabre|saber|saebr|sword tooth|jewel tooth|smilodon')
    if f=='cerberus': giant=True
    kind='hook' if feline else 'whip'
    if brush: kind='brush'
    if f in ('lynx','badger','hyena') and not has('serval'): kind='bob'
    if mane: kind='tuft'
    if 'AT_STNG' in attacks or has('manticor|manticat'): kind='sting'
    if 'AT_TENT' in attacks or has('misplacer|replacer'): kind='tentacle'
    if has('twintail|nekomata|splice|trickery fox'): kind='fork'
    if has('nine tails|ninetales|kitsune'): kind='fan'
    if has('pulls in|timid|wussy'): kind='down'
    if f=='cerberus': poses=['watch','sit','trot']
    elif f=='fox' and not person and kind!='fan': poses=['bound','trot','prowl','lunge','arch']
    elif person: poses=['rear','beg','watch']
    elif serpent: poses=['sit','spring','beg','watch']
    elif kind=='fan': poses=['sit','rear','beg']
    elif has('lazy|lame|statue|corpse|dead |handicapped'): poses=['rest','crouch']
    elif has('pup|kitten|cub|loyal|pet |cat sister|little |cute'): poses=['sit','beg','watch','point','spring','rest']
    elif flight or m['speed']>=20: poses=['bound','pounce','spring','lunge','trot']
    elif 'M1_HIDE' in fl or 'M1_CONCEAL' in fl or has('stalk|sneak|prowler'): poses=['crouch','prowl','pounce']
    elif breath: poses=['lunge','crouch','prowl','trot','arch','watch'] if n.startswith('real ') else ['spring','point','watch','trot','bound']
    elif feline: poses=list(POSES)
    else: poses=['bound','spring','crouch','trot','lunge','sit','prowl','point','watch','pounce','rest']
    pose=r.choice(poses)
    x,y,s,t,u,v,p,q,g,j=POSES[pose]
    ink=m.get('_wild')
    if ink and not person and f!='cerberus' and not serpent and not mini:
        # Keep joints constrained while changing the stride, never stretch pixels.
        if pose in ('trot','lunge','bound','spring','pounce','prowl'):
            delta=ink.step
            p,q=max(1,p-delta),q-max(0,delta)
            g,j=min(14,g+delta),j+min(0,delta)
            if pose in ('spring','bound'):v-=delta
        elif pose in ('beg','watch','point'):
            p+=ink.step
            q-=int(ink.step>0)
    if mini and not person:
        u-=2
        g-=2
        x+=1
        y+=1
        p+=1
        q-=1
        j-=1
    if breath and not person: x=max(x,3); s=max(s,7)
    if person: x,y,s,t,u,v=r.randint(2,6),r.choice((1,1,2,3)),7,7,8,10
    if f=='cerberus': x,y,s,t,u,v=4,1,7,8,10,10
    if not person and f!='cerberus':
        y=max(1,y+r.choice([-1,0,0,1]))
        v+=r.choice([-1,0,0,1])
        if pose!='rest': t+=r.choice([-1,0,0,1])
        t=min(t,y+6)
    if n.startswith('real ') and breath: v=max(6,v-1)
    if n=='thylacine': v=t
    if not head: s-=2
    if not person and not serpent:
        # The lower jaw should clear the floor even in a pounce.
        y=min(y,t-3)
        if not mini: y=max(1,y)
        if pose=='sit': x=2
        if mini: y=max(1,y)
    if f in ('wolf','fox','jackal','lynx'): y=max(2,y)

    if not head and not limbs:
        for i in range(5):
            row=r.randint(6,9)
            c.oval(1+i*2,row-2,r.randint(4,6),r.randint(4,6),d)
            c.oval(1+i*2,row-3,r.randint(3,5),r.randint(3,5),b)
            c.path(h,1+i*2,row,2+i*2,row-2,3+i*2,row-2)
        c.path(b,10,9,14,7,13,4,11,4,11,5)
        c.path(d,9,10,6,13,3,13,2,12)
        return finish('A rolling, headless cloud with a curling tail of vapor')
    motif=''
    if not person or f!='humanoid':
        tail(c,u+1,v-1,'N' if f=='fox' else (ec if elemental!='breath' else d),(b,d,h),r,kind)
    if flight:
        wing(c,s+1,t-1,b,d,h,r)
        motif='swept wing'
    if person:
        c.oval(4,6,7,3,b)
        c.oval(5,7,5,5,d)
        c.path(h,5,7,8,10,9,10)
        c.box(5,10,5,1,'X')
        wide=r.randint(2,5)
        crouched=r.choice((False,True))
        if has('bride|dress|doctor|battlemage|conqueror'):
            for z in range(4): c.box(5-z//2,10+z,5+2*(z//2),1,b if z<3 else h)
        for side in (-1,1):
            ankle=7+side*r.choice([2,wide,wide])
            sole=r.randint(11,14) if side==1 and crouched else 14
            knee=ankle+side*r.choice([0,-1,1])
            c.path(d,7+side,11,knee,12,ankle,sole,ankle-1,sole)
            c.line(7+side,11,knee,12,b)
            c.dot(ankle-1,sole,h)
        fore=r.choice([(3,9,2,8),(3,8,1,6),(4,9,2,11),(4,5,2,4),(2,8,1,8),(3,7,2,5),(4,9,4,12),(3,8,1,9)])
        aft=r.choice([(11,9,12,8),(12,8,13,6),(10,6,12,8),(11,8,13,9)])
        if not gear and 'AT_WEAP' not in attacks and 'AT_CLAW' not in attacks:
            aft=r.choice([(11,6,11,3),(11,9,12,11),(11,8,13,9),(10,5,12,4)])
        c.path(b,5,7,*fore)
        c.path(d,9,7,*aft)
        c.dot(*fore[-2:],h)
        c.dot(*aft[-2:],h)
        motif='belted coat'
        if has('gun cat|cat-apult|bulletator|rocket'):
            c.stamp(1,7,'ARRRPPRR/AQQQPPQR/..RR.R..')
            motif='arm cannon'
        elif gear&{'BOW','POWER_CROSSBOW'}:
            c.path('K',1,4,3,5,4,8,3,11,1,12)
            c.line(1,4,1,12,'O')
            motif='curved bow'
        elif gear&{'SLING','BULLWHIP'} or has('slinger|thrower'):
            tip=r.randint(1,5)
            xe=r.randint(11,14)
            c.path('K',12,8,xe,tip+1,xe-1,tip,xe-3,tip+1,xe-2,tip+2)
            c.dot(xe-2,tip+2,'Q')
            motif='a looped lash' if 'BULLWHIP' in gear else 'a loaded sling'
        elif gear&{'SPEAR','RANDOSPEAR','JAVELIN'} or has('spear|javelin'):
            c.line(12,4,12,14,'K')
            c.stamp(11,1,'.N./OZP/.P.')
            motif='upright spear'
        elif 'FRAG_GRENADE' in gear:
            c.stamp(11,4,'..H/..D/.RR./QRRR/.RR.')
            motif='lit bomb'
        elif 'AT_WEAP' in attacks or gear&{'DESERT_SWORD','RAPIER','ORCISH_DAGGER'}:
            c.line(12,7,14,3,'P')
            c.line(11,7,13,3,'N')
            c.line(10,6,14,8,'X')
            motif='a raised blade'
        elif 'AT_CLAW' in attacks:
            c.stamp(11,6,'O.OO/.OO./.X..',b+d+h)
            motif='hooked talons'
    else:
        # Set the stride before shading the ribcage. Leave slate between the paws.
        if limbs and not serpent:
            p=max(1,min(8,p+r.randint(-1,1)))
            q=min(14,max(t+1,q+r.choice([-1,0,0,1])))
            g=max(6,min(14,g+r.randint(-1,1)))
            j=min(14,max(v+1,j+r.choice([-1,0,0,1])))
            if not mist:
                fp=min(9,max(1,p+r.choice([2,3,4])))
                hp=min(14,max(5,g+(-3 if g>10 else 3)))
                fq=min(14,max(t+2,q+r.choice([-2,-1,0,2])))
                hj=min(14,max(v+2,j+r.choice([-2,-1,0,1])))
                if pose in ('point','beg'): fq=14
                if pose in ('prowl','trot','pounce','lunge','watch'): fq=r.choice([13,14])
                c.path(d,s+1,t,fp,fq,fp-1,fq)
                c.path(d,u,v,u-2,v+2,hp,hj,hp-1,hj)
                c.dot(fp-1,fq,b)
                c.dot(hp-1,hj,b)
        # A higher topline makes the classic arched feline pose. Narrow the flank.
        lift=2 if pose=='arch' else r.choice([0,0,1])
        breadth=1 if slim else 2 if not giant else 3
        if mini: breadth=1
        for x0 in range(s,u+1):
            alpha=(x0-s)/max(1,u-s)
            cy=round(t+(v-t)*alpha-4*alpha*(1-alpha)*lift)
            depth=breadth-(1 if x0==u-2 and not feline and breadth>1 else 0)
            c.line(x0,cy-breadth,x0,cy+depth,b)
            c.dot(x0,cy+depth,d)
            if x0<=s+3: c.dot(x0,cy-breadth,h)
            if depth>1 and x0>=s+2: c.dot(x0,cy+depth-1,h)
        rump=breadth if slim or mini else min(3,breadth+(pose in ('sit','beg','rest')))
        c.oval(u-rump,v-rump,rump*2+1,rump*2+2,d)
        c.oval(u-rump,v-rump,rump*2+1,rump*2+1,b)
        c.line(u-rump+1,v-rump,u,v-rump,h)
        shoulder=breadth if mini else max(2,breadth)
        c.oval(s-shoulder,t-shoulder,shoulder*2+1,shoulder*2+2,b)
        c.line(s-shoulder,t,s-1,t+shoulder,h)
        if limbs and not serpent:
            # Wrist and hock bend in opposite directions.
            knee_x=round((p+s)*.5)+(1 if q>t+2 else 0)
            knee_y=round((t+q)*.5)
            heel_x=min(14,round((u+g)*.5)+r.choice([0,1]))
            heel_y=round((v+j)*.5)
            c.path(d,s,t+1,knee_x+1,knee_y,p+1,q,p,q)
            c.path(b,s-1,t+1,knee_x,knee_y,p,q)
            c.path(d,u+1,v,heel_x,heel_y,g,j,g-1,j)
            c.path(b,u,v,u-1,v+1,heel_x-1,heel_y,g-1,j)
            if pose in ('sit','beg','rest'):
                c.oval(u-2,v-1,4,4,b)
                c.path(d,u-2,v+1,u-1,v+2,u+1,v+2)
            c.dot(p-1,q,'O' if b in 'JARE' or saber else h)
            c.dot(g-2,j,'O' if b in 'JARE' else h)
            if 'AT_CLAW' in attacks and not has('clawless') and q<14:
                c.dot(p-1,q+1,'O')
        elif serpent or not limbs:
            bend=r.randint(2,4)
            end=r.randint(10,13)
            c.path(d,u,v,end,12,9,14,bend,14,bend-1,13,bend+1,12)
            c.path(b,u,v,end-1,12,9,13,bend,13,bend+1,12,8,12)
            c.path(h,u-1,v+1,end-2,11,9,12,7,12)
            motif='coiled body'
        if mist:
            c.path(h,s-1,t+1,s+1,t+3,s+4,t+2)
            c.path(d,u-1,v+2,u+2,v+3,u+3,v+1)
            motif='trailing wisps'
        if head:
            neckx=x+(2 if mini else 3)
            necky=y+(3 if mini else 4)
            if serpent:
                c.path(d,s,t,8,necky,neckx,necky)
                c.path(b,s-1,t,7,necky+1,neckx,necky+1)
                c.path(h,s-2,t,6,necky+2,neckx,necky+1)
            else:
                for dx in range(-shoulder+1,shoulder+1):
                    c.line(neckx+dx,necky,s+dx,t,h if dx==1-shoulder else b)
        if savage and not mini:
            c.path(b,s,t-1,s+1,t-4,s+1,t-2,s+3,t-3,s+2,t-1)
            c.path(d,s-2,t,s,t+2,s,t+3)
        if armored:
            c.path('Q',s,t-2,s+2,t-3,u,v-2)
            c.path('O',s,t-2,s+1,t-3,s+3,t-3)
            c.line(s+2,t-2,s+2,t+1,'R')
            c.dot(s+2,t,'N')
            motif='segmented back plate'
        if ink and not armored:ink.fur(c,s,t,u,v,breadth,f)
        if f=='tiger' or has('striped|tabby|thylacine'):
            for x0 in range(s if n!='thylacine' else u-3,u+2,2):
                top=next((i for i in range(max(1,v-4),v+1) if c.get(x0,i)!='M'),None)
                if top is not None:
                    c.line(x0,top,x0-1,top+r.choice([1,2]),'A' if base!='A' else h)
            motif='tapering stripes'
        elif has('leopard|jaguar|cheetah|cheatah|serval|serpopard|kamadan') or f=='hyena':
            for x0 in range(s,u+1,2):
                for yy in (0,2):
                    row=round(t+(v-t)*(x0-s)/max(1,u-s))-1+yy
                    if c.get(x0+yy//2,row)!='M': c.dot(x0+yy//2,row,'A')
            motif='spotted hide'
        elif 'M4_MULTIHUED' in fl or len(m['design']['inks'])>=5:
            for xx,pigment in enumerate(m['design']['inks'],s-1):
                for yy in range(5,12):
                    if c.get(xx,yy) not in ('M','A'): c.dot(xx,yy,pigment)
            motif='a rainbow coat'
        elif elemental!='breath' and not armored:
            if elemental in ('flame','frost','bolt','venom','arc','facet') and not flight:
                for xx,dy in ((u-2,r.randint(3,5)),(u,r.randint(3,4))):
                    c.line(xx,v-1,xx+1,v-dy,ec)
                    c.dot(xx+1,v-dy,glint)
                motif=elemental+' spines'
            else:
                c.path(ec,s,t-1,s+2,t,u-1,v-1,u,v-1)
                c.dot(u,v-1,glint)
                motif=elemental+' mantle'
        elif f=='raccoon':
            c.line(s,t-2,u,v-1,'Q')
            c.line(s,t-1,u,v,'R')
        elif f=='badger':
            c.line(s,t-2,u,v-2,'O')
            c.line(s,t-1,u,v-1,'Q')
        elif has('loyal|police|dog cop|pet |guard|watchdog|bought|housecat|domestic|pack |regular cat') and head:
            c.path('D',s-2,t,s,t-1,s+1,t-3)
            c.dot(s-2,t+1,'X')
            motif='collar with brass tag'
        if n.startswith('real ') and breath and not flight:
            # The alternate hounds brace under a row of swept hackles.
            for ii in (0,2,4):
                c.line(s+ii,v-1,s+ii+1,max(1,v-4+ii//2),d)
                c.dot(s+ii+1,max(1,v-4+ii//2),glint)
        if 'ROCKET_LAUNCHER' in gear or 'RAYGUN' in gear or has('gun cat|bulletator|cat-apult'):
            c.stamp(7,max(1,min(t,v)-5),'ARPPPPQR/AQQQQQRY/.RR..R..')
            motif='shoulder cannon'
        elif 'BOW' in gear:
            c.path('K',7,4,10,3,13,4,14,6)
            c.line(7,4,14,6,'O')
            motif='bow across the back'
        elif 'BOBBLE_HAT' in gear:
            motif='knitted cap'
    if head:
        if mane:
            c.oval(x-1,y-1,8,8,d)
            c.oval(x-1,y,8,7,b)
            c.path(d,x,y+4,x+1,y+6,x+2,y+5,x+3,y+7,x+4,y+5,x+6,y+6)
            c.path(h,x,y+2,x+2,y,x+4,y,x+6,y+2)
        if f=='cerberus':
            for xx,yy in ((1,4),(10,4)):
                c.stamp(xx,yy,'X..X/XXXX/AXAX/ZAAZ/NYNY',b+d+h)
            face=PUP[0]
            motif='three snarling faces'
        elif has('husky'):
            face='X....X/XZZZZX/YXZZXY/YBZZBY/ZZAAZZ/.ZZZZ.'
        elif has('bulldog|tosa-ken|rotwilter'):
            face='Y...YY/YXXXXY/.XAXAX/.ZAAZY/OOYYOO/.NYYN.'
        elif has('terrier|scruffy|sheepdog'):
            face='YXX.ZY/.XZXXY/ZXAXXY/AZZYXZ/ZZXZXY/YZ.Y.Z'
        elif f in ('badger','raccoon'):
            face='Y...Y/YZZZZY/AAZAAA/NAYAAN/.ZZZY./..AA..'
        elif f=='weasel':
            face='..X.X/.ZZXX/.XAXY/AZZXY/.YYY.'
        elif f=='humanoid' and not has('beast|jaguar|scratcher|furry|dog|cat|wylvan'):
            face=r.choice(('..XX../.ZXZXY/XOLOLY/.ALALY/.LLLY./..YY..','..ZZZ./.XXXXY/.ZOZOY/.AOAOY/..LLY./..YY..'))
        elif mini: face=SMALL[1 if feline else 0]
        elif feline: face=r.choice(CAT)
        elif savage: face=r.choice(WILD)
        elif pose in ('sit','watch','beg','rear'): face=r.choice(PUP)
        else: face=r.choice(DOG)
        if not eyes:
            face=face.replace('A','X')
        if has('dogcorpse|catcorpse|dead lion'):
            face=face.replace('A','Y')
        if f in ('jackal','fox','lynx') and y>1:
            c.line(x+2 if not feline else x,y+1,x+1 if not feline else x,y-1,b)
            c.line(x+4,y+1,x+5,y-1,b)
            if f=='lynx':
                c.dot(x-1,y-1,'A')
                c.dot(x+6,y-1,'A')
        if f=='wolf' and not mini:
            c.path(d,x+5,y+2,x+6,y+3,x+5,y+3,x+6,y+5,x+4,y+5)
            c.path(h,x+4,y+3,x+5,y+4,x+3,y+5)
        snout='O' if base in 'JRFVESYA' else h
        if f in ('fox','wolf','jackal','badger','weasel','raccoon'): snout='O'
        if not eyes and ink:
            rows=face.split('/')
            for i0 in (2,3):
                if i0<len(rows):rows[i0]=rows[i0].replace('AXA','YXY').replace('YAAY','YXXY')
            face='/'.join(rows)
        c.stamp(x,y,face,b+d+snout)
        if f=='tiger':
            c.dot(x+2,y+1,'A')
            c.dot(x+4,y+1,'A')
        if eyes and not has('dogcorpse|catcorpse|dead lion'):
            gaze='AT_GAZE' in attacks
            eye_color=glint if gaze else 'H' if b in 'RSYE' else 'A'
            if f in ('badger','raccoon'):
                c.dot(x+1,y+3,'H')
                c.dot(x+4,y+3,'H')
            elif f not in ('humanoid','cerberus') and not has('husky'):
                for yy,row in enumerate(face.split('/')):
                    if yy not in (2,3): continue
                    for xx,ch in enumerate(row):
                        if ch=='A' and not (xx==0 and not feline):
                            if b in 'ASREJYF' or gaze: c.dot(x+xx,y+yy-1,'N')
                            c.dot(x+xx,y+yy,eye_color)
                    if 'A' in row: break
        if not person and not serpent and f not in ('cerberus','tiger') and not mini:
            # Ruff and bib separate the jaw from the foreleg.
            c.path(d,x+min(4,len(face.split('/')[-1])-1),y+5,s-1,t,s,t+1)
            if t>y+4: c.dot(s-1,t+1,snout)
        if not feline and not person and not mini and f in ('hound','wolf','jackal','fox') and not has('husky|bulldog|tosa-ken|rotwilter') and pose not in ('sit','beg','watch','rear'):
            # Distinct bridge, black nose and pale lower jaw.
            nr=next((i for i,row in enumerate(face.split('/')) if row.startswith('A')),3)
            c.dot(x,y+nr,'A')
            c.dot(x+1,y+nr,snout)
            c.dot(x,y+nr+1,snout)
        if saber:
            c.stamp(x,y+5,'NAYN/O..O/O..O')
            motif='two long ivory sabers'
        elif f=='fox' and not mini:
            c.dot(x,y+4,'A')
        elif savage and not mini and 'AT_BITE' in attacks and not breath:
            c.stamp(x,y+5,'AAAY/ON.Y',b+d+h)
        if horned:
            c.path('O',x+4,y+1,x+6,y,x+6,max(0,y-2))
            if y>1:c.path('K',x+3,y+1,x+5,y,x+5,y-1)
            motif='a curved horn'
        if 'BOBBLE_HAT' in gear:
            c.stamp(x,y-2,'..O./.DDDD/NOOOON')
        if has('facemask'): c.stamp(x+1,y+3,'ZBZB/ZZZZ')
        if breath and not person:
            ry=min(12,y+(3 if mini else 4))
            if elemental=='bolt':
                c.path(glint,x,ry,1,ry-1,2,ry-2,0,ry-3)
                c.dot(1,ry,ec)
            elif elemental=='frost':
                c.stamp(0,ry-2,'.X../ZXZ./.ZYZ/ZXZ./.X..',ec+ec+glint)
            elif elemental=='flame':
                c.stamp(0,ry-2,'D.../XD../ZXXZ/.ZX./X...',ec+ec+glint)
            elif elemental in ('echo','spell','shade','wave'):
                c.stamp(0,ry-2,'.XZ./X.../X.ZX/X.../.XZ.',ec+ec+glint)
            elif 'AT_SPIT' in attacks:
                c.path(ec,x,ry,1,ry-1,0,ry)
                c.dot(0,ry+1,glint)
            elif 'AT_BEAM' in attacks:
                c.line(0,ry,x,ry,glint)
                c.dot(1,ry-1,ec)
            else:
                c.path(ec,0,ry-1,2,ry,0,ry+1)
                c.line(1,ry,x,ry,glint)
            motif='a '+elemental+' jet' if elemental!='breath' else 'a flared breath jet'
    species=f if f not in ('snake','humanoid') else ('serpentine feline' if f=='snake' else 'upright figure')
    if not head: species='headless '+species
    stance=('upright' if person else 'small' if mini else 'heavy' if giant else '')
    label=(stance+' '+species).strip().capitalize()
    if not person and not serpent:
        label+=' in '+('an ' if pose=='arch' else 'a ')+pose
    if motif: label+=' with '+('' if motif.endswith(' spines') or motif.startswith(('a ','an ','three ','twin ','split ','spotted ','trailing ','tapering ','two ','hooked ')) else ('an ' if motif[0] in 'aeiou' else 'a '))+motif
    elif not person: label+=' with '+{'hook':'a curled tail','fork':'split tails','sting':'a hooked stinger','tentacle':'twin tendrils','bob':'a bobtail','fan':'a fan of tails','brush':'a full brush','tuft':'a tufted tail','whip':'a slender tail','down':'a tucked tail'}[kind]
    return finish(label.replace('Upright upright','Upright').replace('a arc','an arc').replace('a echo','an echo').replace('a acid','an acid'))
