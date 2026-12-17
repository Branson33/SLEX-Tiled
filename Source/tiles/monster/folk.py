"""Folk of the mines. Cut-paper layers on a sixteen-pixel grid.
The face, shoulder, raised wrist, tool, satchel and foreshortened back foot
each have their own anchors. No per-slot addresses are used.
"""
import re
from .paws import Canvas, colors, rng, ANSI, TONES

# x offsets from the belt center, leading and trailing boot, lift at heel,
# shoulder cant, trailing hand, and trailing hand height above the hip.
STANCES={
    'striding':(-3,3,1,-1,5,0),
    'braced':(-3,2,0,0,4,1),
    'advancing':(-2,3,0,-1,5,2),
    'rushing':(-2,4,2,-2,5,0),
    'lunging':(-3,4,0,-1,5,4),
    'looking out':(-1,1,0,0,3,0),
    'pivoting':(0,3,1,0,3,3),
    'swinging':(-3,1,0,1,5,1),
    'bounding':(-4,3,2,-1,4,3),
    'guarded':(-2,1,0,1,4,4),
    'marching':(-3,1,0,0,5,2),
    'weaving':(-1,2,0,-1,4,3),
    'casting':(-2,3,0,0,5,6),
    'rallying':(-2,2,0,1,5,5),
    'crouched':(-3,3,0,-1,4,-1),
    'kneeling':(-2,3,0,0,4,0),
    'kicking':(-4,1,0,1,4,2),
    'bowling':(-3,4,1,-2,4,5),
}
TOOL=(
 ('wrench','engineer|repair|tinker|welder|tech-|nail extractor|mechanic|technician'),
 ('hammer','hammer|whammer|smith|constructer|crafter|pounder|smasher'),
 ('pick','mine|geolog|digger|digorc|dig dwarf|pick |stonebreak|petrograph|deep dig'),
 ('spade','shovel|garden|burrower'),
 ('axe','axe|axold|woodfall|hewer|chopper|berserk|beheader|butcher'),
 ('bow','archer|bowme|bowyer|marksman|bowsnipe|arrowhail'),
 ('sling','slinger|slinging'),
 ('spear','spear|anti-cavalry|halberd|lance|javold|pike|impaler|spearman'),
 ('sabre','saber|sabre|blade|samurai|sword|swordmaster|swordslady'),
 ('dirk','thief|sneek|kniver|mugger|brigand|rogue|bandit|assassin|stab|pirate|dagger|knif|sniporc'),
 ('rifle','artillery|laser|gunner|gunman|bulletator|pew|blaster|flint|sniper|shooter|ballista'),
 ('maul','mace|macer|basher|batter|club|smacker|griefer'),
 ('sceptre','high priest|priestess|priest|cleric|church|paladin|drui|hermit|preacher|pope'),
 ('whip','lasher|lash |whip|snare'),
 ('bomb','grenadier|bomber|bomb |sapper|exploder'),
 ('bell','bell|noise charm|tremolo'),
 ('bottle','boozer|alcohol|win[e]|reveller|doctor|alchemi|sanitizer|drunk|scientist|researcher|polluter|potion'),
 ('lute','bard|rock star|hestra|musician|singer|rocker'),
 ('book','teacher|student|writer|academic|school|scribe|scroll'),
 ('staff','shaman|witch|wizard|sorcer|mage|spell|staff|caster|casty|sage|adept|mystic|warlock|mancer|illusionist|psychic'),
 ('dart','dart|needle|pin[n]|blowold|shurignome'),
 ('fist','fighter|brawler|wrestler|grabber|boxer|kung|martial|kicker|dancer|runner|marathon'),
)
ITEMS=(('pick','PICK'),('spade','SHOVEL'),('spear','SPEAR|JAVELIN|TRIDENT|LANCE'),('axe','AXE|POLLAX'),
       ('whip','WHIP'),('maul','MACE|CLUB'),('sabre','SCIMITAR|SWORD|SABER|BATLETH|BLADE'),('crossbow','CROSSBOW'),
       ('bow','BOW|ARROW'),('sling','SLING'),('dirk','DAGGER|KNIFE'),('bomb','GRENADE'),
       ('rifle','GUN|PISTOL|FLINTLOCK'),('staff','STAFF|WAN_'),('dart','DART|SHURIKEN'))
SIGNS=(('AD_FIRE','flame|fire|hell|lava','CH'),('AD_COLD','ice |frost|snow','BZ'),
       ('AD_ELEC','lightning|electric|shock','HN'),('AD_ACID','acid|poison|slime','GF'),
       ('AD_DRLI','vampir|blood','DY'),('AD_DRIN','mind|brain','TI'),('AD_BLND','light|sun|holy','XN'),
       ('AD_MAGM','magic|arcane','WB'),('AD_WATR','water|aqua|swamp','BW'))
def choose(n,table):
    for key,pat in table:
        if re.search(pat,n):return key

def form(m,n,flags):
    f=m['form']['shape']
    if n:
        special=choose(n,(
            ('flayer','illith|flayer|tentacle pseudo|brain eater|mind sucker|ulitharid'),
            ('kobold','snakeman|snakewoman|lizard man|drakeling|croc-man'),
            ('bull','bull-man|cow man|moose|minotaur|satyr|goat spawn|beastman'),
            ('cat','cat gnome|cat man|lion man|jaguar man|panther|tiger man|cheetah man'),
            ('gnoll','mole man|dog-man|wolf-man|gnoll|anubite|annubite|ratling|pouncer kutar|raider wastehound'),
            ('bugbear','buggerbear|bear-man|bugoff bear|spearbear|bugblin|super ape'),
            ('dwarf','dwar|duergar|dugar|dyrgar'),
            ('halfling','hobbit|obbit|hobbutt|hobbe|halfling'),
            ('alien','alien|reticulan|yeek|morlock'),
            ('machine','android|gynoid|clocked|automaton|juggernaut|scrap titan|war-machine|colossus'),
            ('frog','gappa|bullywug|kuo toa|deep one|cucumgappa'),
            ('goblin','goblin|runt|gobst|gobblin|snotling|snaga'),
            ('orc','uruk|orc-|samurukhai'),
            ('doll','doll|fetish|voodoo'),
            ('pixie','moogle|fairy'),('elf',' elf|gith|gondolin')))
        if special:return special
    if f in ('kappa','sentai','goblin','bugbear','elf','dwarf','halfling','gnoll','doll','kobold','orc','gnome'):return f
    if 'M3_MIND_FLAYER' in flags:return 'flayer'
    if f=='mind flayer':return 'flayer'
    if f=='automaton':return 'machine'
    return 'traveller'

def vocation(p):
    n,gear,r=p.n,p.gear,p.r
    form=p.kind
    if p.armless:return ''
    if p.nohands:return 'claw' if 'AT_CLAW' in p.att else ''
    t=choose(n,TOOL) if n else None
    if t:return t
    if gear:
        t=choose(gear,ITEMS)
        if t:return t
    if form=='sentai':return r.choice(('fist','fist','sabre','dart','rifle'))
    if p.royal:return r.choice(('sceptre','sabre','staff'))
    if form=='flayer':return r.choice(('spark','spark','staff','dirk'))
    if 'AT_MAGC' in p.att:return r.choice(('staff','book','spark','staff'))
    if 'AT_LASH' in p.att:return 'whip'
    if 'AT_WEAP' not in p.att:
        if {'AT_BREA','AT_GAZE','AT_BEAM'} & p.att:return 'spark'
        if 'AT_CLAW' in p.att:return 'claw'
        return 'fist'
    if 'M1_NEEDPICK' in p.flags and r.randrange(3)==0:return 'pick'
    return r.choice({
        'gnome':('dirk','crossbow','hammer','spear','pick','sling','maul','bomb'),
        'dwarf':('pick','axe','sabre','hammer','maul','spear'),
        'halfling':('sling','dirk','dart','spade','sabre','bottle'),
        'goblin':('maul','dirk','spear','bow','sling','axe'),
        'orc':('sabre','axe','spear','sabre','maul','dirk','bow'),
        'kobold':('dart','sling','dirk','spear','maul','axe','bow'),
        'machine':('fist','hammer','rifle','wrench'),
        'doll':('dart','dirk','spark'),
        'frog':('spear','dart','whip'),
    }.get(form,('sabre','spear','maul','dirk','axe','bow','hammer')))
def stance(p):
    if 'AT_KICK' in p.att and p.r.randrange(2) or 'kicker' in p.n:return 'kicking'
    if 'lazy' in p.n or 'sleep' in p.n:return p.r.choice(('kneeling','crouched'))
    if p.tool in ('staff','sceptre','book','spark'):return p.r.choice(('rallying','casting','pivoting','marching','braced','looking out','guarded','weaving'))
    if p.tool in ('bow','crossbow','rifle','sling','dart','bomb'):return p.r.choice(('kneeling','striding','braced','pivoting','crouched','advancing','lunging','bowling'))
    if p.m['speed']>=17 or re.search('flee|rush|runner|racer|quick',p.n):return p.r.choice(('rushing','striding','advancing','bounding','bowling','lunging'))
    if 'M3_NONMOVING' in p.flags:return p.r.choice(('braced','pivoting','rallying','guarded','looking out'))
    return p.r.choice(tuple(STANCES)[:-2])
def headgear(p):
    race,r,n=p.kind,p.r,p.n
    if race in ('machine','sentai','flayer','alien','doll','pixie'):return race
    if p.royal:return 'crown'
    if p.fiend:return 'horns'
    if p.bones:return 'skull'
    if p.tool=='sceptre':return 'mitre'
    if race in ('kappa','frog'):return 'lily'
    if p.tool=='book' and 'teacher' in n:return 'scholar'
    if race=='gnome' and p.tool in ('wrench','hammer'):return 'goggles'
    if not p.j and re.search('pirate|samurai|samurukhai|nautilus|captain|troop|commander|grenadier|soldier',n):return 'crest' if 'nautilus' not in n else 'sailor'
    if race=='gnome':return r.choice(('point','point','curl','curl','high','tassel','tall'))
    if p.tool=='staff':return r.choice(('hood','curl','hermit','tall','horns','point','tassel'))
    if race=='dwarf':return r.choice(('horns','rivet','rivet','lamp','helm','helm','crest'))
    if race in ('gnoll','bull','cat','bugbear'):return 'ears'
    if race=='halfling':return r.choice(('locks','locks','cap','hood','locks'))
    if 'HELM' in p.gear or 'helm' in n or 'armor' in n:return r.choice(('helm','rivet','crest'))
    if race=='orc':return r.choice(('crest','helm','horns','bald','rivet','mohawk','band','hair'))
    if race=='goblin':return r.choice(('band','bald','mohawk','cap','hood','hair','locks'))
    if race=='kobold':return r.choice(('spines','spines','band','bald','horns','crest','hair'))
    if 'thief' in n or 'rogue' in n:return 'hood'
    return r.choice(('hood','hair','locks','cap','band','mohawk','helm','bald','tassel'))
class Person:
    def __init__(self,m,attempt):
        self.m=m
        self.r=r=rng(m,attempt)
        self.c=Canvas()
        self.flags=f=set(m['flags'])
        self.j='M5_JONADAB' in f
        self.n=n='' if self.j else m['name'].casefold()
        self.gear=' '.join(m['gear'])
        self.att={k for k,_,_,_ in m['attacks']}
        hits={k for _,k,_,_ in m['attacks']}
        self.armless='M1_NOLIMBS' in f
        self.nohands='M1_NOHANDS' in f or self.armless
        self.headless='M1_NOHEAD' in f
        self.blind='M1_NOEYES' in f
        self.kind=g=form(m,n,f)
        self.bones='M2_UNDEAD' in f or bool(re.search('skeleton|undead|zomb|deadman|ghostly|mummified',n))
        self.fiend='M2_DEMON' in f or bool(re.search('succub|demon|fiend|devil|diabolic|satanic',n))
        self.royal=bool(re.search(r'\b(?:queen|king|deepking|ruler|duke|regent|emperor|monarch|crown|crowned|princess|pharaoh)\b',n) or 'M2_PRINCE' in f)
        self.tool=vocation(self)
        self.hat=headgear(self)
        self.b,self.s,self.h,self.a=b,s,h,a=colors(m)
        self.fx,self.fy=next((col for d,pat,col in SIGNS if d in hits or re.search(pat,n)),a+h if a!=h else 'WN')
        self.skin=(
            'OQN' if self.bones else 'DYU' if self.fiend else
            b+s+h if g in ('sentai','kobold','flayer','gnoll','bugbear','cat','bull','kappa','frog','alien','machine') and b not in 'AR' else
            r.choice(('GFH','FVG','GVH','KJL')) if g in ('orc','goblin') else
            'TIS' if g=='flayer' else 'PRZ' if g=='machine' else 'QRP' if g in ('kobold','bull','cat','gnoll','bugbear','alien') else
            r.choice(('LKO','KJL','OQL','LJO')))
        if g in ('kobold','flayer','bugbear','gnoll') and not (self.fiend or self.bones):
            f0,shadow,lit=self.skin
            if f0=='J':shadow,lit='A','L'
            if f0=='F':shadow,lit='V','W'
            if f0=='I':shadow,lit='S','U'
            if f0=='H':shadow,lit='K','N'
            self.skin=f0+shadow+lit
        self.braid=r.choice(('KJL','JKX','JKL','OQN','XKH','PRZ','RYQ'))
        self.hair=r.choice(('RXJ','KJC','JKL','KJX','QLN','RAP'))
        self.pose=stance(self)
        small=m['size']<=1 or (g in ('halfling','gnome','goblin','kobold') and m['size']<3)
        self.tiny=m['size']==0 or bool(re.search('tiny|small|child|baby|stunted|diminutive',n))
        self.heavy=m['size']>=3 or bool(re.search('thick|broad|wide|heavy|big |strongman|huge',n))
        self.float='M1_FLY' in f or bool(re.search('fly|winged|floating|fairy',n))
        self.wings=self.float and (g!='flayer' or self.fiend)
        self.coil='M1_SLITHY' in f or self.armless or 'snakeman' in n or 'snakewoman' in n
        l,rgt,k,tilt,dx,dy=STANCES[self.pose]
        self.step=(l,rgt,k)
        self.floor=14-(self.float and r.randrange(2))
        self.hip=10+int(small)+int(self.pose in ('crouched','kneeling'))-int(self.heavy)
        self.hip=min(self.hip,self.floor-2)
        self.x=r.choice((7,8,8,9))
        self.y=max(6,self.hip-(2 if small else 3))+int(self.tiny)
        self.neck=max(6,min(self.x+tilt,10))
        self.head=max(5,min(10,self.neck-r.choice((0,0,1))+(g=='kobold')))
        self.chin=self.y-1
        self.wide=3 if self.heavy or g in ('dwarf','orc','bugbear','machine') else 1 if self.tiny else 2
        self.right=(min(14,self.x+dx+r.choice((-1,0,0,1))),max(3,self.hip-dy+r.choice((-1,0,0,1))))
        self.left=(r.choice((2,3,3,4)),max(5,min(12,self.y+r.choice((-1,0,1,1,2,3)))))
        self.armored=g in ('machine','sentai') or 'ARMOR' in self.gear or 'SUIT' in self.gear or re.search('guard|soldier|arm[oe]|troop|knight|paladin|captain|warrior|battlemaster',n)
        self.robe=(self.royal or self.tool in ('staff','sceptre','book') or g=='flayer') and not self.coil
        self.pack=not self.wings and (re.search('pack|porter|thief|loot|greed',n) or (g=='halfling' or 'M2_COLLECT' in f) and r.random()<.24)
        self.shield=(not self.nohands and not self.pack and ('SHIELD' in self.gear or self.armored and r.random()<.4 or 'guard' in n))

def rear(p):
    c,r,g=p.c,p.r,p.kind
    x,u,y,t=p.x,p.neck,p.y,p.hip
    b,s,h,a=p.b,p.s,p.h,p.a
    if p.wings:
        k=r.randint(1,5)
        wing='Y' if p.fiend else b
        c.path('A',u+1,y,12,k+1,14,k)
        for j in range(3):
            ax,ay=14-j,k+j+2
            c.line(u+1,y+2,ax,ay,wing)
            c.path(h if j==0 else s,u+1,y+1,ax-1,ay-1,ax,ay-2)
        c.line(12,k+1,14,k,a)
    elif g=='kappa':
        c.oval(u,y-1,6,7,'F','J')
        c.stamp(u+1,y,'GGX/GXF/XFF/.F','X')
    elif p.pack:
        c.box(u+1,y-1,4,5,'J')
        c.box(u+2,y,3,3,'K')
        c.line(u+2,y+1,u+4,y+1,'J')
        c.dot(u+3,y+1,'X')
        c.line(u+1,y-1,u+4,y-1,'L')
    elif g=='sentai' or p.royal or 'CLOAK' in p.gear:
        k=r.randint(-3,2) if not p.royal else r.randint(2,5)
        col=r.choice(('D','Y','X','N')) if g=='sentai' else 'Y'
        c.path(col,u,y,11,y+1,14,y+k)
        c.line(u,y,13,y+k+1,col)
        if p.royal:c.line(u,y+1,12,y+k+2,'D')
    if not p.coil and g in ('kobold','cat','gnoll','goblin') and (g!='goblin' or p.fiend):
        k=r.randint(-3,3)
        c.path(s,x,t,12,t+1,14,t+k)
        c.line(x,t-1,12,t,b)
        if g=='kobold':c.line(x,t-2,11,t-1,h)
        c.dot(14,t+k,a)
    if g=='flayer' and p.float:
        c.path(s,x,t,x+4,12,14,r.randint(9,14))
    if p.headless:
        c.path(s,u-2,y,u-1,y-2,u,y-1,u+1,y-3,u+2,y)
        c.line(u-1,y-1,u+1,y-1,p.fx)
        c.dot(u+1,y-3,p.fy)
        if p.fiend or p.bones:
            c.path('O',u-2,y,u-2,y-2,u-3,y-3)
            c.path('Q',u+2,y,u+3,y-1,u+3,y-4)
    if 'M1_UNSOLID' in p.flags or 'M1_AMORPHOUS' in p.flags:
        height=r.randint(2,6)
        c.path(p.fx,x,t,x+3,t-2,x+4,t-3,x+3,t-height)
        c.dot(x+3,t-height,p.fy)

def stride(p):
    c,r,g=p.c,p.r,p.kind
    x,u,y,t=p.x,p.neck,p.y,p.hip
    b,s,h,a=p.b,p.s,p.h,p.a
    l,rgt,k=p.step
    if p.coil:
        ex=r.choice((2,3,4,12,13,14))
        ey=r.randint(8,13)
        d=1 if ex>x else -1
        c.path(s,x,t,x+d*2,12,x-d*2,14,x-d*3,13,ex,ey)
        c.path(b,x,t,x+d,12,x-d*2,13,x-d*3,13)
        c.line(x+d,13,x-d*2,14,b)
        c.line(x-d,14,x+d*3,14,s)
        c.dot(x-d*2,13,h)
        c.dot(ex,ey,a)
        return
    boot='O' if p.bones else 'P' if p.armored else 'J'
    leg='Q' if p.bones else s
    for front in (False,True):
        base=x-1 if front else x+1
        fx=x+l if front else x+rgt
        fy=p.floor if front else p.floor-k
        if front and p.pose=='kicking':fy=t-1
        if front and p.pose=='bounding':fy-=1
        knee=fx+r.choice((-1,0,0,1)) if front else base+r.choice((-1,0,1))
        ky=max(t+1,fy-2)
        if p.pose=='kneeling' and not front:ky=fy
        c.path(leg,base,t,knee,ky,fx,fy)
        c.path(b if front else leg,base+1,t,knee+1,ky,fx+1,fy)
        c.line(fx,fy-1,fx+1,fy-1,boot)
        c.line(fx-1,fy,fx+1,fy,'R')
        if g=='halfling':c.line(fx-1,fy,fx+1,fy,p.skin[0])
        c.dot(fx-1,fy,h if p.armored else boot)
        if p.bones:c.dot(knee,ky,'O')
        if front and p.pose!='kicking':c.dot(knee,ky,h)
    if p.robe:
        n=min(13,t+r.randint(1,3))
        d=r.choice((-1,0,1))
        for yy in range(t,n+1):
            w=1+(yy-t)
            c.line(x-w+d,yy,x+w+d,yy,s)
            c.line(x-w+d+1,yy,x+d,yy,b)
        c.line(x+d-2,n,x+d+1,n,a)
        c.dot(x+d,n-1,h)

def torso(p):
    c,r,g=p.c,p.r,p.kind
    x,u,y,t=p.x,p.neck,p.y,p.hip
    b,s,h,a=p.b,p.s,p.h,p.a
    w=p.wide
    for j in range(y,t+1):
        f=(j-y)/max(t-y,1)
        center=round(u+(x-u)*f)
        wd=max(1,w-round(f))
        c.line(center-wd,j,center+wd,j,s)
        c.line(center-wd,j,center+wd-1,j,b)
        c.dot(center-wd,j,h)
    if g in ('kobold','gnoll','bugbear','flayer'):
        c.path('O' if p.bones else 'X',u-1,y,u,y+1,u+1,y)
        c.dot(u,y+1,p.fx if g=='flayer' else 'O')
    if g=='doll':
        c.path('A',u-1,y,x+1,t-1)
        c.dot(u-1,y+1,'O')
    if p.armored:
        c.line(u-2,y,u+2,y,b)
        c.path('O',u-2,y,u,y+1,u+2,y)
        c.dot(u,y+1,a)
        if g=='machine':c.stamp(u-1,y,'PZZ/ARA/PPQ')
    elif p.pack or p.tool in ('rifle','bow','crossbow'):
        c.line(u+1,y,x-1,t,'J')
        c.dot(u,y+1,'X')
    elif p.tool=='bottle' and 'doctor' in p.n:
        c.stamp(u-1,y,'NDN/DDD/NDN')
    elif p.bones:
        for yy in range(y,t):
            c.line(u-1,yy,u+1,yy,'O' if (yy-y)%2==0 else s)
            c.dot(u,yy,'Q')
    elif t-y>1:
        c.dot(u,y+1,a)
    if g=='sentai':belt='N'
    elif p.royal:belt='X'
    else:belt='A' if b!='A' else 'R'
    c.line(x-1,t,x+1,t,belt)
    c.dot(x-1,t,'X' if b!='X' else 'N')
    if p.fiend:c.dot(x+1,t,'D')
    if g=='machine':c.dot(x,t,p.fx)
def arm(p,fore):
    c,r=p.c,p.r
    if p.armless:return
    x,y=(p.left if fore else p.right)
    side=-1 if fore else 1
    u,v=p.neck+side*p.wide,p.y
    if p.shield and not fore:y=p.y+1
    mx=(u+x)//2+side*r.choice((0,1)) if u!=x else u
    my=max(3,min(13,(v+y)//2+r.choice((-1,0,1,1,2))))
    c.path(p.s,u,v,mx,my+1,x,y)
    c.path(p.b,u,v,mx,my,x,y)
    c.dot(mx,my,p.h if fore else p.a)
    if p.armored:
        c.line(u,v,u+side,v,p.h)
        c.dot(u,v+1,p.s)
    if p.nohands:
        c.line(mx,my,x,y,p.b)
        c.dot(x,y,p.h)
        if 'AT_CLAW' in p.att:
            c.dot(x+side,y-1,'N')
            c.dot(x+side,y+1,'O')
        return
    if not fore and p.shield:
        fill='P' if p.armored else 'K'
        x=min(12,max(11,x))
        c.oval(x-2,y-2,5,6,fill,'R')
        c.line(x-1,y-1,x+1,y-1,'Z')
        c.line(x,y-1,x,y+1,p.b)
        c.dot(x,y,'X')
        return
    c.dot(x,y,'O' if p.armored else p.skin[0])
    c.dot(x,y+1,p.skin[1])
    if not fore and (p.kind=='machine' or 'AT_CLAW' in p.att):
        c.dot(x+1,y+1,'O')
        c.dot(x+1,y-1,'N')
    elif not fore and (p.tool=='spark' or p.pose=='casting'):
        c.line(x-1,y-1,x+1,y-1,p.fx)
        c.line(x,y-2,x,y-1,p.fy)

def weapon(p):
    if p.nohands or not p.tool:return
    x,y=p.left
    c,r,b,h,s,a,t=p.c,p.r,p.b,p.h,p.s,p.a,p.tool
    # The leading wrist is always at x 2..4. Reserve column zero for
    # outlining metal and leave an open line between blade and face.
    top=max(2,y-r.choice((4,5,6,7)))
    dx=max(1,min(4,x+r.choice((-2,-1,-1,0,0,0,1))))
    shaft='K' if t!='sceptre' else 'X'
    metal='P' if b not in ('P','Q') else 'Q'
    if t in ('staff','sceptre','spear','pick','axe','hammer','wrench','maul','spade','sabre','dirk'):
        if t=='dirk':top=max(2,y-r.choice((2,3,4)))
        if t in ('pick','hammer','axe','maul','staff','wrench','spade'):dx=max(2,dx)
        foot=min(14,y+(r.choice((3,4,5)) if t in ('staff','spear','sceptre','spade') else r.choice((1,2))))
        c.line(x,y,max(1,x+((x-dx)//2)),foot,shaft)
        c.line(x,y,dx,top,shaft)
        c.dot(x,y-1,'X')
        if t=='pick':
            c.stamp(dx-2,top-1,'.ZZZ./PRXRP/P...P')
        elif t=='axe':
            c.stamp(dx-2,top-1,'Z..Q/ZPPX/ZRQ./Q...')
        elif t=='hammer':
            c.stamp(dx-2,top-1,'ZPPZ/PRRQ')
        elif t=='maul':
            c.stamp(dx-1,top-1,'.N./QPZ/RQR')
        elif t=='spade':
            c.stamp(dx-1,top-1,'PPP/NPQ/.Z.')
        elif t=='wrench':
            c.stamp(dx-1,top-1,'N.P/Z.Q/.P.')
            c.line(dx,top+1,x,y-1,'P')
        elif t=='spear':
            c.line(dx,top-1,dx,top+1,'Z')
            c.dot(dx+1,top+1,'P')
            if p.heavy or p.armored:c.line(dx+1,top+2,dx+2,top+2,a)
        elif t=='sceptre':
            c.stamp(dx-1,top-1,'.N./XXX/.H.')
        elif t=='staff':
            c.stamp(dx-1,top-1,'.Y./YXY/.K.',p.fy+p.fx)
            c.dot(dx,top,'N')
        elif t in ('sabre','dirk'):
            c.line(dx,top,x,y-2,'N')
            if t=='sabre':c.line(dx+1,top+1,x+1,y-2,metal)
            c.line(x-1,y-1,x+1,y-1,'X')
            c.dot(x,foot,'H')
    elif t in ('bow','crossbow'):
        sy=max(2,y-r.choice((2,3,4)))
        ey=min(14,y+r.choice((2,3,4)))
        c.path('K',x+1,sy,x-1,y-1,x-1,y+1,x+1,ey)
        c.path('O',x+1,sy,x+2,y,x+1,ey)
        c.line(1,y,x+3,y,'L')
        c.dot(1,y,'N')
        if t=='crossbow':
            c.line(x-1,y+1,x+4,y+1,'J')
            c.line(x+1,y-1,x+1,y+1,'P')
    elif t=='sling':
        c.path('L',x,y,x-1,y-2,x+1,y-4,x+1,y-3,x,y)
        c.stamp(x,y-5,'.PZ/.RQ')
    elif t=='whip':
        sy=max(1,y-r.randint(3,6))
        c.path('K',x,y,1,y-2,1,sy+1,3,sy,4,sy+1)
        c.dot(4,sy+2,'L')
    elif t=='dart':
        c.line(1,y-2,x+1,y,'L')
        c.dot(1,y-2,'N')
        c.dot(x+1,y-1,b)
    elif t=='bottle':
        c.stamp(x-1,y-4,'.K./.Z./ZXX/NXY',p.fx+p.fy)
    elif t=='bomb':
        c.stamp(x-1,y-5,'..H/.K./.R./QRA/.A.')
    elif t=='book':
        c.stamp(x-1,y-3,'ON.ON/OQNXQ/ONNOQ/JJXJJ')
    elif t=='lute':
        c.stamp(x-1,y-4,'..L/..K/.X./KXK/KAJ/JKK')
    elif t=='rifle':
        c.line(1,y-2,x+3,y-2,'P')
        c.line(1,y-1,x+3,y-1,'R')
        c.line(x+2,y,x+4,y,'J')
        c.dot(x,y-3,p.fx)
        c.dot(1,y-2,'Z')
    elif t=='bell':
        c.stamp(x-1,y-1,'.J./.X./HXK/.O.')
    elif t=='spark':
        v=r.randint(2,4)
        sy=max(2,y-v)
        c.line(x,sy+1,x,y,p.fx)
        c.line(x-1,sy,x+1,sy,p.fx)
        c.line(x,sy-1,x,sy+1,p.fy)
        c.dot(x,sy,'N')
    elif t=='claw':
        c.dot(x-1,y-1,'N')
        c.dot(x-1,y+1,'O')
    else:
        c.box(x-1,y-1,2,2,p.skin[0])
        c.dot(x-1,y-1,p.skin[2])
    c.dot(x,y,p.skin[0] if not p.armored else 'N')

# Five- and six-pixel facial cutouts. @ is the lit eye, * the pupil,
# % the animated ember in an undead socket. X,Y,Z are skin pigments.
FACES={
 'orc':('.ZXXXY/X*XX*Y/XYXXXY/OAAAOY/.YXXY.','..ZXXY/.XA*XY/XXYXXY/OAAOXY/.YXXY.'),
 'goblin':('.ZXXY./X*XX*Y/ZXXYXY/.AYAY./..YY..','..ZXXY/.X*XXY/ZXXYYY/.XAAY./..YY..'),
 'kobold':('...ZXY/..X*XY/ZXXXXY/AXAYYY/.OOY..','..ZZXY/..X*XY/XZXXYY/.XXAXY/..OYY.'),
 'gnoll':('.Y..YY/.XZXXY/.X*XXY/AZZXYY/OOYY..',),
 'bull':('.ZXXXY/X*XX*Y/.XXXY./LJLLJL/.KKKK.',),
 'bugbear':('YY..YY/ZXZXXY/X@XX@Y/XLAALY/.YKKY.',),
 'cat':('X....X/ZXXXXY/Z*XX*Y/OOLLOO/.JXXJ.',),
 'flayer':('.ZZXX./ZZXXXY/X@XX@Y/YXXYXY/.YXYX.',),
 'machine':('.ZPPQ./QXZZPR/RA@@AR/.PPPQ./.RQRQ.',),
 'sentai':('.ZXXY./ZXXYXY/AAZAAA/.AAAR./.NPPQ.',),
 'kappa':('.ZZXX./X*XX*Y/ZXXYXY/HHXKX./.KXXY.',),
 'frog':('Z@XX@Y/XXZXXY/ZXXXXY/AAAAAY/.YXXY.',),
 'doll':('YJYYJY/X*XX*Y/XXXYXY/YJAJYY/.XYYX.',),
 'alien':('.ZXXY./ZXXXXY/XA*X*A/.ZXXY./..YY..',),
 'dwarf':('.ZXXY./XXXXX./X*XX*Y/LZLLXY/.YYY..',),
 'gnome':('.ZXXY./ZXXXY./X*XX*Y/ZLLXY./.XYY..',),
 'halfling':('.ZXXX./ZXXXXY/X*XX*Y/.ZXXY./.YYXY.',),
 'pixie':('X....X/.ZXXY./X*XX*Y/ZXPXXY/.YYY..',),
 'other':('.XXXY./ZXXXXY/X*XX*Y/.ZXXY./..YY..','.ZXXX./.ZXXXY/.X*XXY/ZXXXY./.XYXY.',),
}
TOP={
 'horns':'O.....O/YP...PY/.RPPPZ./.QPPPR.',
 'rivet':'...Z.../..ZPP../.PQXXX./.RXPXR.',
 'lamp':'..NZ.../.PHXQP./.RXPRR.',
 'helm':'..ZXX../.ZZXXY./.PRRRP.',
 'mitre':'...X.../..OXO../..OXO../.OXXXO.',
 'goggles':'..ZXX../.XXXXY./.KJKJJ./.BZJBZ.',
 'crown':'.H.X.H./.XHXHX./.XDXBX.',
 'crest':'....ZX./..XXX.Y/..PQP../.QPPPR.',
 'sailor':'..NNN../.NQNNN./.REXRE.',
 'scholar':'XXXXXXY/..XXX.Y/.AAAA.X',
 'hood':'..XXY../.XZXXY./.XY.YY.',
 'locks':'..ZXY../.ZXZXYY/.X.X.YX',
 'hair':'..ZZXX./.XZXXYY/.X...XY',
 'bald':'..ZX...',
 'point':'...X.../..ZXX../..ZXXY./.ZXXXXY',
 'high':'..X..../..ZXX../..ZXXX./.ZXXXXY',
 'tall':'....X../...XX../..ZXX../..ZXXY./.ZXXXY.',
 'hermit':'....X../...XY../..ZXXY./XXZXXX.Y',
 'curl':'....XX./...XX.Z/..ZXXX./.ZXXXXY',
 'tassel':'..XXX../..ZXXY./.ZXXXXZ',
 'cap':'..ZXXY./.ZXXXXY/XXXYY..',
 'band':'.ZXXXXY/....Y.X',
 'mohawk':'...X.../..ZXX../..ZXXY.',
 'spines':'.....X./...X.X./..ZXXY.',
}
def face(p):
    if p.headless:return
    c,r,g,n=p.c,p.r,p.kind,p.n
    x,y=p.head,p.chin
    b,s,h,a=p.b,p.s,p.h,p.a
    dark=p.skin[0] in 'AERSJY'
    e='H' if p.fiend else 'D' if p.bones else 'N' if dark else 'A'
    e2='D' if p.bones or p.fiend else 'H' if g in ('flayer','bugbear','machine') else 'N'
    if p.blind:e=e2=p.skin[0]
    if p.bones and g not in ('sentai','flayer','machine','gnoll','kobold','orc','bugbear','goblin'):
        icon='.OONO./OONOOQ/R*OR*Q/.OARO./.OQOQ.'
    else:icon=r.choice(FACES.get(g,FACES['other']))
    if g in ('goblin','elf','orc','kobold','halfling','dwarf'):
        width=r.choice((1,2,3)) if g in ('goblin','elf') else r.choice((1,2))
        k=2 if g=='goblin' else 1
        c.line(x+2,y-2,x+2+width,y-2-k,p.skin[0])
        c.dot(x+3,y-2,p.skin[1])
        if g=='goblin':c.line(x-2,y-2,x-2-width,y-2-k,p.skin[0])
    c.stamp(x-3,y-4,icon.replace('*',e).replace('@',e2),p.skin)
    if g=='flayer':
        for j in range(3):
            u=x+j*2-2
            fy=y+r.randint(1,4)
            dx=r.choice((-1,1))
            c.path(p.skin[1],u,y,u,y+1,u+dx,fy)
            c.dot(u,y+1,p.skin[0])
            c.dot(u+dx,fy,p.skin[2])
            if j<2:c.dot(u+1,y+1,'A')
    elif g in ('gnome','dwarf') and 'M2_FEMALE' not in p.flags and not p.bones and not p.tiny:
        braid='OQN' if g=='gnome' else p.braid
        pat=r.choice(('ZOOZY/.ZXXY/..XY.','ZZXZY/XXXYY/.ZXY./..Y..','ZXXZY/X.Y.Y'))
        c.stamp(x-3,y,pat,braid)
    elif g in ('gnome','dwarf','traveller') and 'M2_FEMALE' in p.flags:
        c.path(p.hair[0],x+2,y-3,x+3,y-1,x+2,y+1,x+4,y+2)
        c.dot(x+3,y,p.hair[2])
    if g=='machine' and 'clocked' in n:
        c.stamp(x-2,y-4,'.OOQ./ONANQ/ONAAR/QNNNR/.QRR.')
        c.dot(x+1 if 'over' in n else x-1,y-2,'A')
    if g=='machine':
        c.line(x+1,y-4,x+2,y-5,'P')
        c.dot(x+2,y-6,a)
    if g=='bull' or p.fiend and p.hat!='horns':
        c.path('O',x-3,y-3,x-4,y-4,x-4,y-5)
        c.path('O',x+2,y-3,x+3,y-4,x+3,y-5)
    if g=='sentai':
        c.stamp(x-2,y-4,r.choice(('ZXXZ','ZXZY','.XZ.','YXXZ')),b+s+h)
        if p.bones:c.line(x-1,y-1,x+1,y-1,'O')
    if p.hat=='lily':
        c.stamp(x-3,y-5,'..BW../FGWBGF')
    if p.hat=='pixie':
        c.dot(x,y-5,'N')
        c.dot(x,y-6,a)
    if p.hat in TOP:
        hat=TOP[p.hat]
        col=p.hair if p.hat in ('hair','locks') else p.skin if p.hat=='bald' else b+s+h
        # Fit high headgear by shortening the crown from below the peak.
        rows=hat.split('/')
        while len(rows)>max(2,y-2):del rows[1]
        start=max(1,y-len(rows)-2)
        c.stamp(x-3,start,rows,col)
        if p.hat=='tassel':
            c.path(b,x+1,start,x+4,start+1,x+4,start+2)
            c.dot(x+4,start+3,'H')
        if p.hat=='goggles' and not p.blind:c.stamp(x-2,y-2,'BZJBZ')
        if p.hat=='hood':
            c.line(x+2,y-3,x+2,y,s)
            c.dot(x-3,y-2,b)
    if p.blind:return
    if g in ('kobold','gnoll','bugbear') and p.hat!='goggles':
        c.dot(x-1,y-2,'N' if dark or p.bones else 'A')
        c.dot(x-2,y-2,'A' if dark or p.bones else 'N')
        if g=='gnoll' and 'mole man' in n:c.dot(x-3,y-1,'U')
        if g=='kobold':
            c.dot(x-3,y-1,'A')
            c.dot(x-2,y,'O')
            c.dot(x+1,y,p.skin[1])
    if g in ('flayer','orc','goblin') and p.hat!='goggles':
        if g=='flayer':
            c.dot(x-2,y-2,'H')
            c.dot(x+1,y-2,'H')
            c.dot(x,y-1,p.skin[1])
            for j in (-1,1):
                c.dot(x+j,y,'A')
        else:
            c.dot(x-2,y-2,'A')
            c.dot(x+1,y-2,'A')
            c.dot(x-1,y-2,p.skin[2])
            if g=='orc':
                c.dot(x-3,y-1,'O')
                c.dot(x+1,y-1,'O')
    if p.bones:c.dot(x-2,y-2,e)

def odd(p):
    n,c,r,g=p.n,p.c,p.r,p.m['form']['shape']
    b,s,h,a=p.b,p.s,p.h,p.a
    if not n:return ''
    if p.m['sound']=='MS_CAR' or g=='vehicle':
        x=r.randint(4,7)
        y=r.randint(4,7)
        w=r.randint(5,min(9,15-x))
        if n=='tv van':x,y,w=4,4,10
        c.box(x,y,w,10-y,b)
        c.line(x,y,x+w-1,y,h)
        c.line(x,y,x-3,9,b)
        c.box(x+1,y+1,w-2,8-y,'P')
        c.line(x+1,y+1,x+1,8,'Z')
        c.line(x+int(w*.55),y+1,x+int(w*.55),8,s)
        c.box(1,9,14,3,b)
        c.line(1,9,14,9,h)
        c.line(1,12,14,12,s)
        c.dot(1,10,'H')
        c.dot(14,10,'D')
        if n=='tv van':c.path('Q',6,2,8,4,10,1)
        if 'plane' in n:c.path('N',9,9,13,5,14,5,12,9)
        if 'shark' in n:c.stamp(9,3,'..X/.XX/XXX',b)
        for j in (r.randint(2,4),r.randint(10,12)):c.stamp(j,11,'RAR/AQA/RAR')
        return 'Two silver hubs under a glazed cab, with a low running board.'
    if 'potato' in n:
        w=r.randint(7,12)
        x=(16-w)//2
        y=r.randint(4,7)
        c.oval(x,y,w,13-y,b)
        c.line(x+2,y+1,x+w-3,y+1,h)
        c.line(x+1,11,x+w-2,11,s)
        c.dot(x+2,y+2,'A' if b!='A' else 'N')
        c.dot(x+4,y+2,'A' if b!='A' else 'N')
        if p.fiend:c.stamp(x+1,y-2,'O...O/KO.OK')
        if 'hidden' in n:c.line(2,y,13,y,'F')
        if p.bones or 'resurrected' in n:c.stamp(x+w-3,y-2,'OQ/.O/O.')
        return 'Lumpy tuber with two dark pits, a lit ridge and a dark underside.'
    if n in ('swiss factory','swiss watch shop','clocksteelworks'):
        if n=='swiss watch shop':
            c.box(3,6,10,8,b)
            c.stamp(2,5,'DNDNDNDNDNDN/DNDNDNDNDNDN')
            c.stamp(5,1,'.QQQ./QNANQ/QNAAR/QNNNR/.QQQ.')
            c.stamp(4,8,'ZBP.RRR/BPP.RPR/PPP.RPR/KKK.RRR')
            return 'Red and white striped awning under a bright shop clock.'
        if n=='swiss factory':
            c.box(2,8,12,6,b)
            c.stamp(2,2,'RR...RR/QQ...QQ/QQ...QQ/QQ...QQ/QQ.QQQQ..QQQ/QQQQQQQQQQQQ')
            c.stamp(2,8,'QPPPQQPPPQQQ/QBNQQQBZQQRR/QBNQQQBZQQRR/QQQQQQQQQQRR')
            c.stamp(10,5,'.DND./.NNN./.DND.')
            return 'Two smokestacks and rows of small windows under a white cross.'
        c.box(2,6,12,8,b);c.box(3,2,2,5,b)
        c.line(2,6,13,6,h)
        c.stamp(4,6,'..QQQ../.QNONQ./QNNANNO/QNNAANO/QNNNNNO/.ONNNO./..OOO..')
        if n=='clocksteelworks':c.stamp(10,2,'....X/...XY/..XXY/.XYXY',h+b)
        return 'Clock tower with a bright dial and two dark hands.'
    if n in ('sock femmy',"elena's sexy pants"):
        if 'pants' in n:
            # A bent knee opens up the negative space between the two cuffs.
            c.stamp(4,2,'ZXXXXXY/YYOXYYY/XXXYXXY/XXY.XXY/XXY..XXY',b+s+h)
            c.path(b,5,5,4,9,2,12)
            c.path(s,6,5,5,10,3,12)
            c.line(2,12,4,13,h)
            knee=r.choice((11,12,13))
            c.path(b,10,6,knee,9,10,12)
            c.path(s,11,6,knee+1,9,11,12)
            c.line(9,12,11,13,h)
        else:c.stamp(4,3,'...XXXXX/...ZZZZZ/...XXXXY/...XXXXY/...XXXXY/...XXXXY/.XXXXXXY/ZXXXXXXY/ZXXXXXYY/.YYYYYY.',b+s+h)
        return 'Living garment with turned-up cuffs.'
    if n in ('earth gas','gas cloud','alien egg','slinging oval','faberge sphere','hellfire orb','golden heart','split heart'):
        if 'gas' in n:
            for i in range(5):
                c.oval(1+i*2,r.randint(4,7),r.randint(4,6),r.randint(4,7),b)
                c.dot(3+i*2,7,h)
            c.oval(6,11,4,3,s)
        elif 'heart' in n:
            c.stamp(2,3,'.XXX...XXX./XZZXX.XXXXX/XZXXXXXXXXX/XXXXXXXXXXY/.XXXXXXXXY./..XXXXXXY../...XXXXY.../....XXY..../.....Y.....',b+s+h)
            if 'split' in n:
                c.path('M',7,5,6,7,8,9,7,10)
                c.path('Y',7,6,6,8,7,10)
            else:
                c.path('O',2,4,2,2,4,1)
                c.path('X',12,4,12,2,10,1)
                c.dot(7,12,'X')
        else:
            w=r.randint(7,11)
            x=(16-w)//2
            c.oval(x,3,w,11,b,s)
            c.oval(x+1,4,3,3,h)
            if n=='faberge sphere':
                c.stamp(x,8,'XDXDXDX/HXHXHXH','X')
                c.stamp(5,1,'.XHX./HXDXH')
                c.line(3,13,4,12,'X')
                c.line(10,12,12,13,'X')
            if n=='slinging oval':
                c.path('O',x,7,1,3,6,1,8,3)
                c.dot(2,4,'Q')
            if 'fire' in n:c.stamp(6,1,'...C./.D.CD/CDHDD')
            if 'alien' in n:
                c.path('G',7,7,8,10,6,12)
                c.path('L',4,7,5,6,6,7,7,6,8,7)
                c.path('O',5,4,6,4,5,5)
        return 'A single rounded mass with a bright upper edge.'
    if n in ('joust ostrich','challenging ostrich','cock bangie') or 'griffin' in n:
        griff='griffin' in n
        hen=n=='cock bangie'
        x=r.randint(6,8)
        y=r.randint(4,6) if griff else r.randint(6,8)
        c.oval(x-2,y,8,5,b,s)
        head=r.randint(2,4)
        top=r.randint(1,3) if not griff else y-r.randint(1,3)
        c.path(b,x+1,y+2,head+2,y+1,head+2,top+1)
        c.path(h,x,y+2,head+1,y,head+1,top+1)
        c.stamp(head-2,top,'..XXX/.XAXXY/HHXXXY/HO.XXY',b+s+h)
        c.path('K',x,y+4,x-1,13,x-3,14)
        c.path('X',x+3,y+4,x+5,r.randint(11,13),x+4,r.randint(12,14))
        c.path(a,x+4,y+2,13,r.randint(4,8),14,r.randint(3,8))
        if griff:
            tip=r.randint(1,3)
            c.path(h,x+1,y+2,13,tip,11,y+1,x,y+2)
            c.path(s,x+1,y+4,x-3,12,x-4,13,x-5,13)
            c.line(x+1,y+1,12,tip+2,b)
            c.line(x+2,y+4,x+3,12,'K')
            if 'rogue' in n:c.line(2,top+1,6,top+1,'A')
            c.dot(head+1,top+1,'N' if p.skin[0] in 'ARSJE' or 'rogue' in n else 'A')
            if 'blood' in n:c.stamp(x+1,y+1,'.X./XDX/.X.')
        if n=='joust ostrich':c.line(1,y+1,10,y+2,'X')
        if hen:c.stamp(head,top-1,'D.D/DDD')
        return 'A hooked beak, an arched neck and two talons in a running stride.'
    return ''

def draw(m,attempt=0):
    p=Person(m,attempt)
    note=odd(p)
    if not note:
        rear(p)
        stride(p)
        arm(p,False)
        torso(p)
        arm(p,True)
        face(p)
        weapon(p)
        parts=[p.pose.capitalize()+' '+p.kind]
        if p.headless:parts.append('open collar with an energy plume')
        elif p.hat not in ('ears','bald','alien','machine','sentai','pixie','doll','flayer'):parts.append({
            'point':'pointed cap','high':'high cap','curl':'crooked cap','band':'headband','tassel':'tasseled cap',
            'lamp':'lamp on helmet','horns':'horned brow','scholar':'mortarboard','rivet':'riveted helm',
            'hermit':'folded brim','hair':'swept hair','locks':'curls','tall':'conical hat','lily':'lily pad',
            'skull':'exposed skull','crest':'crested helm','sailor':'naval cap'}.get(p.hat,p.hat))
        if p.tool:parts.append({'spark':'spell light','fist':'closed fist','claw':'hooked claw'}.get(p.tool,p.tool))
        if p.shield:parts.append('shield')
        elif p.pack:parts.append('pack')
        if p.bones and p.hat!='skull':parts.append('bone highlights')
        if p.fiend and p.hat!='horns':parts.append('infernal hue')
        note=', '.join(parts)+'.'
    inks=list(dict.fromkeys(p.m['design']['inks']+[ANSI[m['color']]]))
    if len(inks)>=5:
        # Keep eye whites, fingers and armatures legible on prismatic
        # monsters by restricting the spectrum to the figure's fabric.
        area=[i for i,v in enumerate(p.c.p) if v in (p.b,p.s,p.h) and v!='A']
        if len(area)>=len(inks):
            for i,q in enumerate(area):p.c.p[q]=inks[i*len(inks)//len(area)]
    p.c.outline()
    return p.c.tile(),note
