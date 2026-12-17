"""Phase 5. Tiny fantasy emblems constructed from visible shape words."""
import re
from math import sin,cos,pi
from terrain import Canvas

def draw(family,label,colors,seed):
    s=label.casefold()
    def has(*words):return any(w in s for w in words)
    def v(i,m):return (seed>>(i*4))%m
    b=colors[0]; h=({'N':'O','Z':'N','X':'H','D':'L','Y':'D','F':'G','E':'B','S':'T','J':'K','A':'P','R':'P','Q':'O','V':'W','K':'X'}.get(b,'N'))
    d={'A':'R','R':'A','J':'A','F':'A','S':'A','Y':'A','K':'J','X':'K','C':'Y','D':'Y','N':'P','U':'I','H':'X','B':'E','W':'V','L':'J','T':'S','O':'Q'}.get(b,'R')
    accent=colors[1] if len(colors)>1 else (('X','K','O','P')[v(0,4)])
    t=Canvas();p=t.path;dot=t.dot;r=t.box
    def stamp(x,y,text):
        t.stamp(x,y,text.translate(str.maketrans({'b':b,'h':h,'d':d,'c':accent})))
    def disk(x,y,z,fill):
        for i in range(-z,z+1):
            for j in range(-z,z+1):
                if i*i+j*j<=z*z+z//2:dot(x+i,y+j,fill)
    def shaft(x,y,xx,yy,width=1):
        p(b,x,y,xx,yy)
        if width>0:p(d,x+1,y,xx+1,yy)
        if width>1:p(h,x-1,y,xx-1,yy)
    huge=has('huge','giant','colossus','colossal','gigantic','titanic','oversized','enormous','jumbo','massive','superheavy','impossib','two-handed','bidenhander','espandon')
    big=huge or has('great ','large ','heavy','massive','bulky','grand ')
    tiny=has('nano','little ','small ','mini-','tiny','miniature')
    edge=has('spiked','jagged','spined','spiky')
    if family=='ball' or has(' ball',' orb','jared stone','marble chunk','lightbulb','dimensional shard'):
        shape='Orb'
        rad=7 if huge else 6 if has('really','quite','extremely','bulky') else 5 if big else 4
        if has('shard','chunk','jared stone'):
            shape='Faceted stone'
            if has('shard'):stamp(3,2,'.......h/......hh/.....hbb/....hbbd/...hbbd/..hbbbd/.hbbbd/hbbbd/bbbd/bbd/bd')
            elif has('chunk'):stamp(3,3,'..hhhhhb/.hbbbbbbd/hbdbbhbbbd/bbbdhbbbbd/bbbhbbbbbd/.hbbbbddd/..dddddd')
            else:stamp(3,2,'....hbb/...hbhbd/..hbhbbbd/.hbbhbbbbd/hhhhbbbbbd/.hbbbbbbd/.hbbbbbbd/..hbdbbd/..hdbbd/...dbd/....d')
        else:
            disk(8,8,rad,d);disk(7,7,rad-1,b)
            if has('stone','granite','gem','mineral','concrete','brick'):stamp(6,4,'...d/.bd/..d/.d.d/h..d./....d')
            if has('liquid','mercurial','bubble','glass'):stamp(4,8,'..bbb.h/bb...h..b/...h...d/.h...dd')
            if has('wood','bamboo','cloth','brick','mesh','steel','leather'):
                for i in range(6,11,2+v(1,2)):
                    p(d,5,i,7,i+1,11,i)
                if has('mesh','brick','cloth'):p(d,7,4,8,11)
            if has('shadow','null','tar','obsidian'):stamp(7,6,'..h/.hbh/..h')
            a=v(2,4)
            p(h,8-rad+1,8-a//2,8-rad+2,6-a//2,8-rad+3,5-a//2)
            stamp(8+v(1,2),9+v(3,2),['..h/.h','h','hh/.h','h./.h'][a])
            if has('lightbulb'):stamp(6,11,'KKKK/AAAA/KKKK/.AA');shape='Light bulb'
            elif family=='ball':
                stamp(5+v(4,4),max(0,6-rad),['.bb/b..d/.dd','bhb/hMb/bbd','..b/.h.b/.db','..bb/.b.b/.db'][v(5,4)])
            if edge:
                for x,y in ((1,8),(8,1),(8,15),(15,8)):p(b,x,y,8,8)
    elif has('nunchiaku','three piece rod','lajatang','flindbar'):
        shape='Jointed rods'
        a=2+v(0,3);c=10+v(4,3)
        p(accent,a,4,a+2,1,9,1,c,5)
        for x in (a,c):
            r(x-1,4,3,10,b);r(x+1,5,1,9,d);r(x-1,5,1,6,h)
            y=5+v(x,4)
            r(x-1,y,3,1,accent);r(x-1,12,3,1,d)
    elif has('chain and sickle','sickle','scythe','hooked','pruning hook'):
        shape='Crescent hook'
        a=1 if big else 3+v(0,2)
        shaft(4,14,6,a,2 if big else 1)
        stamp(2,a,'..hhhbb/.hbbbbbbb/bbddd..bbb/..........bb/...........b/............b')
        if has('sickle'):p(b,13,a+5,13,a+7,11,a+8)
        r(3,12,4,1,accent)
    elif has('whip',' lash','knout','scourge','crop','hose','flogger','tentacle'):
        shape='Coil'
        if has('scourge','flogger'):
            shaft(2,14,7,8,2);shape='Tasselled lash'
            for i in range(3):
                p((b,accent,b)[i],7,8,4+4*i,5,5+i*4,3,v(i+1,3)+i*5,1)
            stamp(6,7,'hc/ch')
        else:
            a=1+v(1,3);c=10+v(2,4)
            p(d,2,14,c,13,14,10,14,5,11,3,6,3,3,6,3,9,6,11)
            p(b,2,13,c,12,13,9,13,5,11,a,6,a,3,5,3,8,6,10,9,9,10,6,7,5,6,7)
            p(h,4,4,7,a,9,a)
            r(1,12,5,2,b);r(1,13,5,1,d);r(5+v(3,2),11,1,3,accent)
    elif family=='chain' or has('spiked chain','shackle'):
        shape='Interlocked links'
        for i in range(3):
            x=1+4*i;y=9-4*i
            if has('hostage') and i==2:stamp(x-1,y,'.hbbbb/hb...bb/b.....d/b.....d/b.....d/bd...dd/.bdddd')
            else:
                stamp(x,y,['..hbb/.h..bd/h..bbd/b..bd./bdd..','..hbb/.h..bb/hb..bd/b..bd./bddb.','..hbb/.h..bd/h....b/b...d./bbdd.','..hbb/.h...b/hb...d/bb..bd/.bdd..'][v(i,4)])
            if i: p(accent if i==1 else b,x+2,y+3,x-1,y+6)
            if edge:dot(x,y-1,b)
    elif has('tooth','fang') and not has('club'):
        shape='Fang'
        if has('sharp'):
            stamp(5,1,'hbh.bbh/hbbhbbd/hbbbbbd/.hbbbd/.hbbbd/..hbbd/..hbd/..hbd/..hbd/..hb/..hb/..b/..b')
        else:stamp(4,2,'..hhhh/.hbbbbd/hbbbbbd/hbbbbbd/.hbbbd/..hbbd/...hbd/...hbd/...bd/..bd/.bd/b')
    elif has('stake'):
        shape='Tapered stake'
        a=2 if has('long') else 3
        shaft(a,15-a,11,4,2);p(b,2+a,15-a,13,4,13,2,10,3,1+a,15-a)
        p(h,a,14-a,10,4,13,2);p(d,a+2,15-a,11,6)
        if has('shick'):p(accent,7,6,10,9)
    elif has('knuckle','cestus','claw','quhab','suwayyah','qatar','lower arm','fascia') and not has('staff'):
        shape='Knuckle guard';a=3+v(1,3)
        stamp(1,a,'.hbbbbbbbbb/hbbbbbbbbbbb/bMbMbMbMbbbb/bbbbbbbbbbbd/bd........bd/.bd......bd/..bbbbbbbd')
        if has('claw','qatar','quhab','suwayyah','lower arm','fascia'):
            shape='Claw set'
            for i in range(3):p(h if i==0 else b,4+4*i,a,4+4*i,2,6+4*i,1+v(i,2))
        else:
            for x in range(3,12,3):r(x,a-v(x,2),2,1,accent)
    elif has('boomera','batarang','batleth'):
        shape='Returning crescent';a=2+v(0,3)
        shaft(2,13,6,a,2);p(b,6,a,14,5,13,6,6,a+2);p(h,5,a,14,5)
        if has('bat'):p(d,3,12,7,9,6,8,11,6)
        r(5,a+1,3,1,accent)
    elif has('swatter','racket','squasher','fan','oar','paintbrush','broom','mop','otama','shovel','spoon'):
        shape='Broad paddle';shaft(3,14,8,8)
        if has('mop','broom','paintbrush'):
            shape='Brush';stamp(6,1,'...b.bbb/..bbhbbb/.bhbbhbb/bhbbhbbd/.bbhbbd/..bbbd/...bd')
            p(accent,6,5,10,9)
        elif has('fan'):
            shape='Pleated fan';stamp(1,2,'...bbbbbbb/.hhbhbhbhhhb/hbbhb b hbbhbb/.bbhb b hbbhb/..bhbbbhbb/...hbbbhb/....hbh/.....h'.replace(' ',''))
        elif has('oar'):
            stamp(7,2,'....hhb/...hhbbd/..hhbbbd/.hhbbbd/hhbbbd/hbbbd/bbbd')
        elif has('shovel'):
            stamp(6,1,'..hhhhhb/.hbbhbbd/hbbhbbbd/.bhbbbd/..hbbd/...bd')
        elif has('swatter','squasher'):
            shape='Mesh paddle';a=6+v(4,3)
            r(a,2,7,7,b);r(a,2,7,1,h);r(a+6,2,1,7,d)
            for j in (4,6):
                for i in range(a+1,a+6,2):dot(i,j,h)
            if has('squasher'):r(a-1,2,1,7,d)
            if has('futon'):r(a+1,7,6,1,accent)
            if has('vermin'):p(accent,4,11,6,13)
        else:
            disk(10,5,4,b);stamp(7,2,'..hhh/.h/h')
            if has('swatter','racket','squasher'):
                shape='Mesh paddle'
                for i in range(8,13,2):
                    for j in range(3,8,2):dot(i,j,'M')
    elif (s=='radio' or has('traffic light','telephone','hydrant','spray box','pail','calculator','process card','massager','lantern')):
        shape='Box';r(4,4,8,9,b);r(4,3,7,1,h);r(11,4,1,9,d)
        if has('traffic'):
            shape='Signal';r(5,1,6,12,b);r(7,13,2,2,d)
            for y,c in [(2,'D'),(6,'H'),(10,'G')]:r(7,y,2,2,c)
        elif has('hydrant'):shape='Hydrant';r(2,6,12,4,b);r(3,13,10,2,d);r(6,2,4,2,b);r(7,7,3,2,h)
        elif has('telephone'):shape='Telephone';stamp(2,1,'.hhhhhhhhhh/bbbbbbbbbbbb/bbd......bbd');disk(8,8,2,d);dot(8,8,h)
        elif has('pail','lantern'):shape='Handled container';p(d,5,4,6,1,9,1,10,4);r(4,5,8,1,h);r(6,7,4,4,accent)
        elif has('spray'):shape='Spray can';r(6,1,4,3,b);r(7,1,6,1,h);r(5,7,6,4,accent)
        else:
            r(5,5,5,2,'A');r(5,5,4,1,'W')
            for y in range(8,13,2):
                for x in (5,7,9):dot(x,y,h)
            if has('radio'):p(d,5,4,2,1);disk(8,10,2,accent)
    elif has('boot','sandal','pump','shoe','geta','sneaker','mary jane') and not has('stickshoe'):
        shape='Footwear';a=2 if has('boot') else 7
        r(3,a,6,12-a,b);r(3,a,1,12-a,d);r(3,a,6,1,h)
        stamp(3,9,'bbbbbb/bbbbbbbbb/bbbbhhhhbbb/bbbbbbbbbbbd/ddd...dddddd')
        if has('sandal','shoe','pump','sneaker','mary jane','geta'):r(6,7,3,3,'M')
        if has('heel','pump','mary jane'):r(3,13,2,2,d)
        else:r(3,13,12,1,d)
        for i in range(v(0,3)+1):dot(7+i*2,11,accent)
    elif has('umbrella','parasol'):
        shape='Canopy';stamp(0,2,'.......b/....hhhhhhh/..hhbbbbbbbbd/.hbbbhhhbbbbbdd/hbbhbbhbbbhbbbbd/bbhbbbhbbbbhbbbd/b..bbbd.bbbd...b')
        p(d,7,7,7,14,5,14,5,12)
    elif has('cigar','red stick','needle'):
        shape='Slender stick';shaft(3,12,12,3,1+v(2,2));r(12,2,2,1,'C' if has('cigar') else h)
    elif has('axe','pollax','mattock','broad pick','hatchet','tomahawk','thresher','cleaver','pliers'):
        pole=has('pole','pollax','lochaber','danish')
        shape='Crescent pole axe' if pole else 'Flared axe'
        x=8+v(0,2);y=2+v(2,2)
        shaft(1 if pole else 3,14 if pole else 13,x+1,y,1+big)
        if has('mattock','broad pick','pliers'):
            shape='Pick';p(b,3,2,7,2,13,8,13,12);p(h,4,1,7,1,14,8,14,11)
        else:
            stamp(x-5,y-1,'b.hhb/bbhbbd/hbbbd/hbbd/hbd/d')
            if has('double','poleaxe','danish','quattuor'):stamp(x,y+1,'.b/.bb/.hbd/hbbd/hbbbd/bbbb/d')
            elif not tiny:
                p(b,x-3,y+4,x+2,y+1,x+4,y+4,x+1,y+4,x,y+2)
                p(h,x+2,y+1,x+4,y+3)
            if big:r(x-5,y+2,4,3,b)
            if has('bearded'):p(b,x-5,y+4,x-5,y+7)
        p(accent,x-1,y+1,x+1,y+3)
    elif has('hammer','mallet','wrench','tonfa'):
        shape='Broad mallet';shaft(2,14,10,5,1+big)
        a=5-v(1,2);stamp(a,1,'..hc/...bc/.hbcbc/hbbbcbb/hbbddbbb/.bdd.bbbb/..d...bbbd/.......bd/........d')
        if big or has('sledge'):p(b,a,4,a+7,10,a+9,7,a+3,1)
        if has('ballpeen'):disk(12,8,2,b)
        if has('wrench'):p(h,2,2,14,14)
    elif has('flail','spikerack'):
        shape='Linked weight';shaft(2,13,7,5);p(accent,7,4,10,1,14,3,13,6)
        disk(12,8,2+int(big),b);stamp(10,6,'.h/h')
        if has('triple'):disk(4,4,2,b);disk(8,12,2,b)
    elif has('grinder','circular','wagon wheel'):
        shape='Wheel';disk(8,8,6,d);disk(8,8,5,b);disk(8,8,4,'M')
        for j in range(4+v(1,5)):
            a=j*2*pi/(4+v(1,5));p(b,8,8,8+round(6*cos(a)),8+round(6*sin(a)))
        disk(8,8,1,h)
    elif s=='obsid' or has('mace','morning star','club','baseball bat','baton','cudgel','log','smash','aklys','macuahuitl','vajra','tinmace'):
        head=has('mace','morning star','vajra','smasher')
        shape='Knobbed mace' if head else 'Tapered club'
        a=10+v(2,2);z=4 if big else 3
        shaft(2,14,a,5,2 if big else 1)
        if head:
            disk(a,5,z,b);p(h,a-z,5,a,5-z,a+z-1,4)
            if has('flanged','vajra'):p(d,a,2,a-1,8);p(d,a+2,3,a+1,7)
        else:
            shaft(6,10,12,4,2);p(b,6,9,10,2,13,2,14,5,7,11)
            p(h,5,10,11,2,13,2)
        if edge or has('morning star','macuahuitl'):
            for x,y in [(5,5),(11,0),(15,4),(11,10)]:p(b,a,5,x,y)
        p(accent,2+v(3,3),12,5,14);dot(a+1,5,d)
        if head:
            stamp(a-1,4,['.h/.b/cc','c.c/.b/c.c','..h/.h/b','c../.h./..c','.c/cbc/.c'][v(7,5)])
    elif has('throwing star','shuriken','ninja star','star','caltrop','asterisk'):
        shape='Star';disk(8,8,2 if tiny else 3,b)
        points=4+v(0,4);rad=7 if huge else 4 if tiny else 5+v(1,2)
        for k in range(points):
            a=2*pi*k/points+v(2,4)*0.25
            dx,dy=round(rad*cos(a)),round(rad*sin(a))
            p(b,8,8,8+dx,8+dy)
            p(h,8+round(dx*.6),8+round(dy*.6),8+round(2*cos(a-.6)),8+round(2*sin(a-.6)))
        stamp(7,7,'.cc/cMd/.dd')
    elif has('bullet','pellet','shell','lead shot','ammo','nuke','grenade','rocket','torpedo','missile') and not has('launcher'):
        if has('grenade','nuke','pellet'):
            shape='Spherical pickup';disk(8,9,4,b);stamp(5,6,'..hh/.h/h')
            if not has('pellet'):r(7,3,3,3,accent);p(d,8,3,11,2,13,4)
        elif has('rocket','torpedo','missile'):
            shape='Rocket emblem'
            if has('brick'):
                stamp(3,3,'....hhhhbb/...hbbbbbd/..hbbdbbbd/.hbbbbbbd/hbbbdbbd/hbdbbbd/.bbbdd/..bdd/...d')
            else:stamp(3,2,'.........h/.......hhb/......hhbb/.....hhbbd/....hhbbd/...hhbbd/..hhbbd/.hhbbbd/bbbbbbd/...dbbd/....ddd');p(h,2,14,5,11)
        else:
            shape='Cartridge emblem'
            for i in range(2 if has('shotgun','ammo','mg') else 1+v(0,2)):
                x=4+5*i if i or v(0,2) or has('shotgun','ammo','mg') else 6;y=2+v(1,4)+i
                r(x,y,4,13-y,b);r(x+3,y+1,1,12-y,d);r(x,y+1,1,10-y,h)
                if not has('shell'):r(x+1,y-1,2,1,b)
                r(x,11-v(2,2),4,1,accent);r(x,13,4,1,d)
    elif has('bolt','arrow','dart','spike','stinger','odor shot','forbidden arrow','kokken'):
        shape='Arrow' if has('arrow') else 'Dart'
        a=4 if has('dart') else 3 if has('bolt') else 1
        shaft(a,15-a,12,3);stamp(10,1,'..hhb/.hbbd/hbbbd/.bbd/..d')
        if not has('spike','needle'):
            for i in range(2+v(1,2)):
                p(accent if i==0 else b,a+i,15-a-i,a+i,12-a-i)
                p(h if i==0 else b,a+i,15-a-i,a+i+2,15-a-i)
        if edge:dot(8,4,b);dot(12,7,b)
        if has('heavy','broad'):p(b,8,6,13,1)
        if has('runed','seeker'):dot(12,3,accent);dot(11,4,h)
        if v(6,2):p(accent,6+v(9,3),7-v(9,3),8+v(9,3),9-v(9,3))
    elif has('bow','ballista','catapult'):
        shape='Bow';a=2+v(0,2);mid=8+v(1,2)
        p('O',a,1,a,14);p(b,a,1,mid,3,12,7,mid,12,a,14)
        p(h,a,0,mid,2,13,7,mid,13,a,14)
        r(11,6,3,4,b);r(12,6,1,4,accent)
        if has('crossbow','ballista','catapult'):
            shape='Crossbow';shaft(1,8,14,8,0);r(1,7,7,3,b);r(2,7,4,1,h)
        if has('hydra','spider','demon'):p(b,7,2,11,1);p(b,8,13,11,14)
    elif has('sling','atlatl'):
        shape='Sling';p(b,3,2,6,9,10,10,13,2);p(h,2,2,5,10,11,11,14,2)
        r(5,10,7,3,b);disk(8,9,2,d);dot(8,8,h)
        if has('baggy'):disk(8,11,3,b);r(6,9,5,1,accent)
        if has('metal','inka'):p(accent,4,6,8,12,12,6)
        if has('inka'):stamp(6,9,'.h.h/h.b.h/.h.h')
        if has('snipesling'):r(3,1,10,2,b)
        if has('atlatl'):p(b,2,3,8,13,14,3)
    elif has('gun','rifle','pistol','launcher','blaster','bfg','laser','fatman','unloader','flintlock','kalash','flamethrower','carcosan sting','jumping flamer','muzzle','bunker'):
        shape='Fantasy sidearm' if has('pistol','flintlock','hand blaster','raygun') else 'Fantasy longarm'
        def emblem(x,y):
            stamp(x,y,'hhhhhhhhh/bbbbbbbbb/dbbdddddc/bb.a/bb/dd'.replace('a','A'))
        if shape=='Fantasy sidearm':
            emblem(3,3 if has('pair') else 5)
            if has('pair'):emblem(6,9)
            elif has('ray','blaster'):r(11,4,2,5,accent)
        else:
            stamp(1,5,'...hhhhhh/bbbbbbbbbbbbb/bbbddddddcccc/bdd.bb/b...bd')
            if has('launcher','bfg','fatman','blaster','thrower'):r(5,4,10,4,b);r(6,4,8,1,h);r(12,4,1,5,accent)
            if has('sniper','beam','laser'):r(5,2,5,2,b)
            if has('sawed'):r(11,5,5,4,'M')
            r(2+v(0,4),6,2,1,accent)
            if has('heavy'):r(3,4,8,2,b);r(3,4,7,1,h)
            if has('submachine'):r(11,5,4,4,'M');r(6,8,2,4,b)
            if has('shotgun'):r(5,8,6,1,b);r(7,7,3,1,h)
            if has('storm'):stamp(5,1,'.c/c/ccc/..c/.c')
    elif s=='cane' or has('staff','stick','pipe',' rod','rod','bar','spear','lance','dent','javelin','pike','pole','thrower','fork','trishula','stake','crowbar','queue','plow','shoe','flind','shakujo','wood','man catcher','mancatcher','atgeir','superweapon','double-bladed weapon','beard','impaler'):
        fork=has('dent','fork','pronged','trishula','trifurcat','claw-ended','mancatcher','plow')
        point=has('spear','lance','javelin','pike','thrower','atgeir','impaler','polearm','superweapon')
        shape='Fork' if fork else 'Lance' if point else 'Staff'
        shaft(1+tiny,14-tiny,12,3,1+big);p(h,4,10,9,5)
        if fork:
            p(b,8,4,11,7,15,3);p(h,8,4,11,1)
            if has('fourdent','trident','trishula','trifurcate'):p(b,9,6,14,1)
            if has('fourdent'):p(b,11,6,15,2)
        elif point or has('double-bladed'):
            stamp(9,1,'...hhb/..hhbd/.hbbbd/hbbbdd/.bdd/.d')
            if has('polearm'):r(8,2,3,2,accent)
            if has('runed','spirit','dragon','elven','silver','ornamental'):stamp(10,2,'.c/cb')
            if has('lance','pike','superheavy'):p(b,6,7,12,1);p(h,7,7,12,2)
            if v(2,3)==0:p(accent,8,5,10,7)
            if v(6,3)==0:p(h,2,11,4,13)
            if has('double-bladed'):stamp(1,10,'..hh/.hbb/bbbd/bbd/bd')
        elif has('crowbar','cane','beaked','walking'):p(b,8,5,11,1,14,3,14,5)
        elif not has('stick','rod','pipe','bar','stake','queue','pole','wood'):
            disk(11,4,2+v(1,2),b);disk(11,4,1,accent);dot(10,3,h)
        x=2+v(0,4)
        p(accent,x,14-x,x+2,16-x);p(d,x+2,12-x,x+3,13-x)
        if not (fork or point):
            if has('wood','bar','pipe','stick','rod','pole','queue'):
                a=8+v(8,4)
                p(accent,a-1,15-a,a+1,17-a)
                if v(9,2):p(d,10,3,13,6)
                if v(10,2):dot(2,13,h)
                if has('pipe','bar'):stamp(10,2,'.hhb/hdbd/.bbd')
                if has('natural','tree'):p(b,6,9,5,6);p(h,9,6,12,7)
                if has('queue'):stamp(11,1,'.hh/hh')
            if has('staff') and not has('claw','staff of'):
                i=9+v(11,3);stamp(i,2,['.h/cb','..h/.bc/b','h./.c/..h','.h/bc/h.'][v(12,4)])
        if has('bamboo'):
            for i in (4,8,11):p(accent,i,14-i,i+2,16-i)
    elif has('three feather'):
        shape='Dagger trio'
        for a in range(3):
            stamp(1+5*a,2+a%2,'..h/.hbb/.hbb/.hbb/.hbd/.hbd/cccc/.bb/.dd/.cc')
    else:
        small=has('dagger','knife','athame','small sword','tecpatl','scalpel','stiletto','basilard','houchou','measurer')
        curved=has('curved','flowing','bent','saber','sable','falcata','katana','cutlass','inkutlass','tulwar','shamshir','khopesh','samurai','yatagan','suguhanoken')
        thin=has('rapier','thin','scalpel','stiletto','fleure')
        shape='Dagger' if small else 'Rapier' if thin else 'Crescent sword' if curved else 'Broadsword' if big or has('broad') else 'Sword'
        start=7 if small and not big else 5 if big else 6
        stop=9 if has('broken') else 11+v(7,2) if small and not big else 12 if has('short') else 15 if huge else 14 if big or has('long') else 13
        w=1 if thin else 4 if huge else 3 if big or has('broad','triangular','gladius') else 2
        for x in range(start,stop+1):
            bend=(x-start)**2//23 if curved else 0
            y=15-x+bend
            # Leave a point even when a wide blade reaches the canvas corner.
            half=min(w, (stop-x)*2//3 if huge else stop-x) if not has('broken') else w
            if has('triangular'):half=max(0,(stop-x)*3//5)
            for j in range(-half,half+1):
                q=h if j==-half and half else d if j==half and half else b
                if len(colors)>1 and 0<j<=max(1,half//2):q=accent
                if has('split') and j==0 and x>start+1:q='M'
                dot(x,y+j,q)
            if has('saw','chainsword') and x%2:dot(x,y-half-1,b)
        if small and not thin:p(b,start,14-start,stop-2,16-stop)
        if has('run','etched','electric','arcane'):p(accent,7,8,9,7,9,5,10,5)
        at=start-1
        shaft(at-3,18-at,at,15-at,1)
        radius=1 if has('knife','scalpel','tecpatl') else 2 if small else 3 if big else 2+v(1,2)
        for j in range(-radius,radius+1):
            dot(at+j,15-at+j,accent)
            dot(at+j,16-at+j,b)
            if abs(j)==radius:dot(at+j+1,15-at+j,h)
        if thin or has('parry'):p(accent,at+2,17-at,at+1,19-at,at-2,19-at)
        x=at-3
        stamp(x-1,17-at,['.c/hbd/.d','bh/bc','hc/cd','.h/cc/d'][v(3,4)])
        if has('radioactive'):stamp(8,5,'.G/GHG/.G')
        if has('serrated','jagged','crude','broken','trash'):dot(8,6,'M');dot(7,7,'M')
        if not small and v(1,3)==1:dot(at+radius,15-at+radius,accent)
        if has('flower'):stamp(0,12,'.I/IHI/.I')
    if shape in ('Sword','Broadsword','Crescent sword','Dagger','Rapier') and not big and not has('long'):
        if small: # place a compact knife in the middle of its square.
            for i in (1,14):
                if t.p[16*i:16*i+16].count('M')>13:t.box(0,i,16,1,'M')
        elif not has('broad','curved','katana'):
            t.box(0,14,16,1,'M');t.box(1,0,1,16,'M')
    # One-pixel exterior contour. Preserve interior cutouts and accent colors.
    orig=t.p[:]
    outline='R' if b=='A' else 'A'
    for i,c in enumerate(orig):
        if c!='M':
            for j in (i-1,i+1,i-16,i+16):
                if 0<=j<256 and abs(j%16-i%16)<=1 and orig[j]=='M':t.p[j]=outline
    return t.tile(),shape
