"""Drawing studies in the ordinary death and demon families, edition 6.8.

The visible key supplies pose variation. Anatomical flags, text, attacks and
equipment supply identity. The scorer also accepts the existing 6.3 artwork.
"""
import re
from functools import lru_cache
from . import cast, spirits, fiends
from .paws import Canvas, colors, rng
from .senses import clip, vocabulary, words

# Protect independently meaningful words before handing names to older idiom
# matchers. Keep the original name, colors and gear elsewhere in the record.
_FALSE = set(('image damage damager handicap capser rainbow elbow bowa flaxen '
    'unbalanced novice apprentice avarice advice justice vice voice choice '
    'device crevice patroller controller controllers motorcycle force '
    'swing swinging glowing drawing borrowing twilight blight blighting '
    'coldhearted shell shells shelled hellishness brother mother other '
    'spaghettiware alphabet soupstone giantess').split())
def sheet(m):
    if 'M5_JONADAB' in m['flags']:
        return dict(m,name='')
    def cue(match):
        word=match.group()
        if word in _FALSE:return '-'
        if word in ('sorcerer','sorceror'):return 'wizard'
        return word
    return dict(m,name=re.sub('[a-z]+',cue,m['name'].casefold()))

# Name evidence must be explicit. A real BOW and ARROW in the spawn gear
# remains useful even for an elbow devil. A rainbow zombie has no such cue.
def cargo(m):
    return words(' '.join(m['gear']).replace('_',' '))
_ORDERS=(
    ('bow archer crossbow longbow shortbow bowman','bow'),
    ('axe hatchet battleaxe executioner','axe'),
    ('wand staff wizard warlock spellcaster mage necromage caster sorcerer','staff'),
    ('sword katana saber longsword broadsword dagger blade swordman','blade'),
    ('spear trident lance lancebearer','spear'),
    ('flail','flail'),('sickle scythe reaper','scythe'),('flintlock pistol','pistol'),
    ('gun rifle blaster bulletator shotgun musket','rifle'),
    ('clubbing club mace','mace'),('hammer maul','hammer'),('chain','chain'),
    ('whip lash flogger','whip'),('pick pickaxe miner','pick'),('shovel spade','spade'),
    ('pirate','hook'),('phone','phone'))
def weapon(m):
    w=vocabulary(m)
    if 'walking' in w and 'stick' in w:return 'staff'
    for bank in (w-{'walking'},cargo(m)-{'walking'}):
        for group,k in _ORDERS:
            if bank.intersection(group.split()):return k
    return ''

# Dark base, middle enamel, individual lit edge. Avoid using fire or ice
# merely because of a letter sequence like "novice lich" or "police ghost".
_SPECTRA=(
    ('flame','lava fire firecast burning fiery blaze heat fireball flame infernal hell volcano','AD_FIRE','DCH'),
    ('frost','cold winter snow ice iceman frozen freezing chill frost icy iceblock','AD_COLD','EBZ'),
    ('venom','plague poisoned toxic venom slime acid poison stinking stench','AD_ACID AD_POIS AD_DRST AD_SLIM','FGH'),
    ('lightning','lightning thunder shocking spark electric static electro shock','AD_ELEC','WHN'),
    ('water','aqua rain water wave ocean icewater','AD_WATR','VBW'),
    ('blood','blood red vampiric vampire bloody drain bloodshot','AD_DRLI AD_VAMP AD_DRCO','YDU'),
    ('arcane','magic spell psi psychic dream mind arcane soul','AD_MAGM AD_SPEL AD_DRIN AD_CONF','STU'),
    ('light','sun light sunlight daylight holy bright radiance glowing','AD_BLND','XHN'),
    ('iron','armor armoured armored iron metal steel metallic robot titanium','AD_RUST','RPZ'),
    ('smoke','doom death dark darkness midnight shadow night','AD_DARK','RTI'))
def spectrum(m):
    w=vocabulary(m)
    damage={a[1]for a in m['attacks']}
    for name,names,_,pal in _SPECTRA:
        if w.intersection(names.split()):return name,pal
    for name,_,codes,pal in _SPECTRA:
        if damage.intersection(codes.split()):return name,pal
    return '',('YCH' if m['family'] in ('demon','imp') else 'VWZ')

class Shade(spirits.Haunt):
    """Hooded figures with shrouds and a readable second line of action."""
    def __init__(self,m,j):
        super().__init__(sheet(m),j)
        self.m=m
        self.tokens=w=vocabulary(m)
        self.royal=bool(w.intersection('king queen empress emperor lord overlord necrolord deathlord shadowlord dreadlord depthlord applord camolord lichruler lichking lichperor covtking pharaoh royal ruler matriarch prince princess'.split()) or self.fl.intersection(('M2_PRINCE','M2_LORD')))
        self.element,self.energy=spectrum(m)
        self.e,self.e2=self.energy[1:]
        if self.f=='lich' and 'death' in w and self.hands:self.weapon='scythe' if 'knight' not in w else 'sword'
        if self.royal:self.y=max(self.y,3)
        if self.float and self.m['speed']>9:
            self.hx=clip(self.x+self.side*self.r.randint(1,2),4,11)
        self.sy=self.y+5
    def held(self):
        # Called inside the base initializer, with the sanitized name.
        if self.n in ('sin -','- liner','- ghost') and not cargo(self.m):return ''
        if self.n=='- vampire' and not cargo(self.m):return 'rapier'
        return super().held()
    def body(self):
        super().body()
        c,x,y=self.c,self.x,self.sy
        if self.f=='vampire':
            c.path('O',x-1,y+1,x,y+3,x+1,y+1)
            c.dot(x,y+2,'Y')
            if self.w>=2:
                c.line(x-2,y+1,x-1,y+2,self.h)
                c.line(x+2,y+1,x+1,y+2,self.d)
            self.notes.append('pointed waistcoat')

        elif self.f=='lich':
            if self.w>=2:
                c.path('X',x-2,y+1,x,y+3,x+2,y+1)
                c.dot(x,y+2,self.e)
                self.notes.append('ritual clasp')
            c.line(x,y+3,x-1,13,self.d)
        elif self.f=='mummy':
            c.line(x-self.w,y+1,x+self.w,y+2,'O' if self.b!='N' else 'Q')
            c.dot(x,y+1,'X' if self.pharaoh else self.h)
            if self.w>1:c.dot(x+1,y+1,self.d)
        elif self.f=='ghost':
            if self.k=='soul' or 'AT_TUCH' in self.a:
                c.path(self.d,x-1,y+1,x,y+3,x+1,y+1)
                c.dot(x,y+2,self.energy[2])
                self.notes.append('inner glimmer')
        elif self.f=='wraith':
            c.path(self.h,x-1,y,x-1,y+2,x,y+3)
            c.line(x+1,y+1,x+1,y+2,self.d)
            c.dot(x,y+1,'R')
    def tail(self):
        # A curved trailing hem with a second fold tied to the same movement.
        if self.r.randrange(3)==0:return super().tail()
        c,x,y,r=self.c,self.x,self.sy+1,self.r
        a=-self.side if self.lean else self.side
        w=clip(self.w+int(self.f=='wraith'),1,4)
        end=clip(x+a*r.randint(3,8))
        ankle=clip(x+a*r.randint(-1,3),3,12)
        upper=r.randint(10,12)
        c.path(self.d,x,y,ankle,upper,end,14)
        for i in range(-w,w+1):
            tip=clip(end+i-a*abs(i))
            u=clip(ankle+i,1,14)
            c.path(self.h if i==-w else self.d if i in (w,0) else self.b,x+i,y,u,upper,tip,14-(abs(i)%2))
        c.line(ankle,upper,clip(end-a),13,self.b)
        if w>=2:c.line(clip(ankle-a),upper+1,clip(end-2*a),14,'M')
        if self.f=='wraith' and w>=2:
            c.path(self.d,x-a*w,y,clip(ankle-a*w),12,clip(ankle-a*(w+1)),14)
        self.notes.append('wind-swept train')
    def object(self,x,y,o,k):
        c=self.c
        if k=='book':
            c.stamp(x-2,y-3,'OO.OO/NONOQ/OQOQQ/XJJJX','X')
            c.dot(x,y-2,self.e)
        elif k in ('staff','scepter'):
            stem=clip(x+self.r.choice((-1,0,1)),2,13)
            c.path('J',clip(x-o),13,x,y,stem,3)
            c.line(x,y,stem,4,'O' if self.f=='lich' else 'X')
            c.stamp(stem-1,1,self.r.choice(('.X./XZX/.Y.','X.X/XZX/.Y.','.Z./YXY/.Z.')),self.energy)
        elif k=='spell' and self.element in ('flame','frost','lightning'):
            c.stamp(clip(x,2,13)-1,y-5,{'flame':'.X./.YX/XZY/.X.','frost':'Z.Z/.Y./ZYZ/.X.','lightning':'..Z/.YX/XY./..X/.Z.'}[self.element],self.energy)
        else:super().object(x,y,o,k)
    def face(self):
        super().face()
        if self.nohead:return
        c,x,y=self.c,self.hx,self.y
        if self.f=='vampire' and not (self.tokens & {'ghost','troll','orc','ogre','villithid'}) and 'AT_TENT' not in self.a:
            c.line(x-1,y+4,x+1,y+4,'Y')
            c.dot(x-1,y+5,'N');c.dot(x+1,y+5,'N')
        if self.f=='mummy' and not self.pharaoh and not self.royal:
            c.line(x-2,y,x+1,y+1,self.h)
        if self.f in ('wraith','ghost') and self.k!='wight' and not self.royal:
            a=-self.side
            if self.r.randrange(2):
                c.path(self.b,x+a,y,x+a*3,clip(y-1),clip(x+a*5),clip(y+self.r.randint(-2,1)))
                c.dot(x+a*2,y,self.h)
                self.notes.append('trailing cowl')

class Infernal(fiends.Plate):
    def __init__(self,m,j):
        super().__init__(sheet(m),j)
        self.m=m
        self.tokens=w=vocabulary(m)
        self.fire,self.fx=spectrum(m)
        self.caster=bool(w.intersection('mage wizard warlock bloodmage necromage archmage sage spellcaster caster sorcerer sorceror magic priest witch occultist'.split()))
        # A single socket requires eyes. A brow opening is a gap in a visor.
        if 'M1_NOHEAD' in self.flags or 'headless' in w:self.head=False
        if 'M1_NOHANDS' in self.flags:self.hands=False
    def armed(self):
        if not self.hands:return ''
        a=weapon(self.m)
        if a:return a
        if 'AT_WEAP' in self.moves:
            if self.skeleton:return self.pick(('blade','spear','scythe','axe'))
            if self.shape=='devil':return self.pick(('fork','fork','blade','chain','spear'))
            return self.pick(('mace','axe','spear','blade','hammer','fork' if self.fiend else 'blade'))
        return 'staff' if self.caster else ''
    def wing(self,x,y,side):
        if not self.r.randrange(3):return super().wing(x,y,side)
        c=self.c
        span=min(x-1 if side<0 else 14-x,self.d(4,7))
        bend=x+side*max(2,span-2);tip=x+side*span
        peak=clip(y-self.d(3,7))
        low=clip(y+self.d(-1,3))
        for i in range(1,span+1):
            u=x+i*side
            top=y+round((peak-y)*min(i,span-2)/max(span-2,1))
            floor=y+round((low-y)*i/span)
            c.line(u,top,u,max(top,floor-(i+span)%3),self.s)
        c.path(self.h,x,y,bend,peak,tip,peak+2,tip,low)
        c.line(bend,peak,tip-side*2,low-1,self.b)
        c.dot(bend,peak,'O')
    def lower(self,hip,py,mode):
        if mode!='legs' or self.fly or not self.r.randrange(3):return super().lower(hip,py,mode)
        # Shift weight toward the front ankle. The far knee bends inward.
        c=self.c
        for o in (-self.aim,self.aim):
            front=o==self.aim
            xx=clip(hip+o*self.d(2,5),2,13)
            knee=clip(xx+o if front else hip-o,2,13)
            lift='AT_KICK' in self.moves and front
            toe=py if lift else self.d(13,14)
            mid=(py+toe)//2-int(lift)
            ink='O' if self.skeleton else self.b if front else self.s
            c.path(ink,hip+o,py,knee,mid,xx,toe,xx+o,toe)
            if not self.skeleton and not self.tiny:c.path(self.s,hip,py,knee-o,mid,xx-o,toe)
            c.dot(knee,mid,self.h if front else 'Q' if self.armor else self.b)
            if self.armor:c.dot(xx,toe,'P')
            if self.fiend:c.dot(xx+o,toe,'O')
        if 'AT_KICK' in self.moves:self.desc.append('raised kick')
    def face(self,kind,x,y):
        if kind=='orb' and not self.eyes:kind='fiend'
        super().face(kind,x,y)
        if not self.head:return
        c=self.c
        if kind=='rot':
            u=x-self.aim
            c.path('R',u,y+3,u,y+4,u-self.aim,y+5)
            c.dot(u,y+4,'O');c.dot(x,y+4,'Q')
            self.desc.append('loose jaw')
        elif kind=='skull' and self.eyes:
            c.dot(x-2,y+2,self.iris);c.dot(x+1,y+2,self.iris)
            c.line(x-1,y+3,x,y+3,'A')
            c.dot(x-1,y+4,'O');c.dot(x+1,y+4,'O')
        elif kind=='brute':
            c.dot(x-2,y+3,'O');c.dot(x+2,y+3,'O')
        elif kind=='imp' and not self.royal:
            for a in (-1,1):c.line(x+a*2,y+1,x+a*3,y,self.h if a<0 else self.b)
            self.desc.append('pointed ears')
        if not self.eyes:
            c.line(x-2,y+2,x+1,y+2,self.s)
            c.dot(x-2,y+2,self.h)
    def weapon(self,kind,x,y,side):
        if kind=='blade' and y>=6:
            tx=clip(x+side*self.d(0,2),2,13)
            self.c.line(x,y-1,tx,2,'N')
            self.c.line(x-side,y-1,tx-side,3,'P')
            self.c.line(x-1,y-1,x+1,y-1,'X')
            self.c.dot(x,y-1,'H')
            self.desc.append('raised blade')
        else:super().weapon(kind,x,y,side)

def apparition(m,j):
    """Shape-only or body-only effects. Avoid giving separated arms to
    limbless elementals or a visible pupil to blind, eye-class entities."""
    f=m['family']
    r=rng(m,j+613);d=r.randint
    c=Canvas()
    b,s,h,a=colors(m)
    if b in 'AR':b,s,h='R','A','P'
    x=d(6,9);y=d(6,9);slope=r.choice((-1,1))
    pal=spectrum(m)[1]
    if f=='elemental':
        for off in (-1,1,0):
            sx=x+off*d(2,4)
            top=d(1,5)
            left=clip(sx+slope*d(1,3))
            c.path(s,sx,top,clip(left-off),y-1,x+off*2,y+2,x-slope,13,x+2*slope,14)
            c.path(b,sx,top+1,left,y,x+off,y+3,x-slope,13)
            c.path(h,sx,top+1,left,y)
        c.oval(x-3,y-2,7,6,b,s)
        c.stamp(x-1,y-2,'.Z./YXZ/ZYX/.X.',pal)
        desc='Three tongues of elemental fire coil around a floating core.'
    elif f=='eye':
        wide=d(4,6)
        for k in [-1,1]:
            c.path(b,x+k*2,y+1,clip(x+k*d(5,7)),y+3,clip(x+k*d(1,5)),d(11,14))
        c.oval(x-wide,y-4,2*wide+1,8,b,s)
        c.path(h,x-wide+1,y-2,x-1,y-4,x+2,y-3)
        c.path(s,x-wide+1,y,x,y+1,x+wide-1,y-1)
        for t in (-2,0,2):c.line(x+t,y,x+t-1,y+2,'O')
        desc='Curved orbital shell with a sewn lid and trailing nerves.'
    else:
        # A pair of flying or extinguished candles, as explicitly named.
        c.line(x-4,13,x+4,13,'X');c.dot(x-4,12,'H')
        for a in [-1,1]:
            px=x+a*2;top=d(5,9)
            c.box(px-1,top,3,13-top,b)
            c.line(px+1,top,px+1,12,s);c.line(px-1,top,px-1,top+d(1,3),h)
            c.line(px,top-1,px,top-2,'R')
            if 'snuffed' in vocabulary(m):
                c.path('P',px,top-2,px+a,top-4,px,top-5)
            else:c.stamp(px-1,top-5,'.H./.C./CHC/.D.')
        desc='Twin tapers on an old brass tray.'
    c.outline()
    return c.tile(),desc

def phantom_blade(m,j):
    r=rng(m,j);d=r.randint
    c=Canvas()
    b,s,h,_=colors(m)
    if b=='A':b,s,h='R','A','P'
    o=r.choice((1,-1))
    x=d(4,6) if o>0 else d(9,11)
    y=d(9,11);end=d(11,14) if o>0 else d(1,4)
    c.line(x-o*2,clip(y+3),x,y,'K')
    c.line(x,y,end,1,b);c.line(x+o,y,end,2,s);c.line(x-o,y-1,end-o,2,h)
    c.path('P',x-2*o,y-2,x,y,x+o*3,y+1)
    c.dot(x,y,'H')
    c.path(b,x-o,y-1,x-4*o,clip(y-3),clip(x-2*o),clip(y-6))
    c.outline()
    return c.tile(),'Floating sword with a shadow trail and bright crossguard.'

_WINGED={'dragon','jabberwock','cockatrice','angel','bat','flyfish','unicorn','imp','demon','gremlin'}
_RELIC={'turret','mimic','trapper','wallmonst','trove','quantmech','bad_coins'}
_LIQUID={'pudding','blob','jelly','elemental','light','vortex','eye','fungus','bad_food'}
_QUAD={'dog','feline','quadruped','rodent','lizard','unicorn','centaur','yeti','zouthern'}
_PLATED={'xan','ant','spider','grue','rubmonst','rustmonst','piercer','umber','xorn'}

def edge(m,p,note,j):
    """A side detail anchored on an actual open edge. The body and tool
    stay intact. Do not outline an already outlined sprite for a second time."""
    f=m['family']
    r=rng(m,j+521);d=r.randint
    c=Canvas();c.p=list(p)
    side=r.choice((-1,1))
    choices=[]
    y0=7 if f in _QUAD|_PLATED else 8
    for y in range(y0,12):
        start=y*16
        line=p[start:start+16]
        if not line.strip('M'):continue
        left=len(line)-len(line.lstrip('M'));right=len(line)-len(line.rstrip('M'))
        if left>=4:choices.append((left,y,-1))
        if right>=4:choices.append((15-right,y,1))
    if not choices:return p,note
    x,y,t=r.choice(choices)
    b,s,h,_=colors(m)
    if b in 'AR':s,h='R','Q'
    c2=Canvas()
    end=clip(x+t*d(3,6))
    rise=clip(y-d(2,6));fall=clip(y+d(1,4))
    flag=set(m['flags'])
    att={a[0] for a in m['attacks']}
    key,pal=spectrum(m)
    if 'AT_BREA' in att or 'AT_SPIT' in att:
        c2.path(pal[0],x,y,x+t,y-1,end,y-2)
        c2.path(pal[1],x,y,end,clip(y-1))
        c2.dot(end,y-2,pal[2])
        label='a short jet of '+(key or 'light')
    elif f in _RELIC:
        # A short, bright length of broken binding chain.
        c2.path('R',x,y,x+t,y+1,end,fall)
        c2.dot(x+t,y+1,'P');c2.dot(end,fall,'O')
        c2.dot(end,clip(fall-1),'Q')
        label='a broken shackle'
    elif f in _PLATED or f in _WINGED or ('M2_DEMON' in flag and 'M2_UNDEAD' not in flag):
        c2.path(s,x,y,x+t*2,y-1,end,rise)
        c2.line(x,y-1,end,clip(rise-1),'O' if 'M2_UNDEAD' in flag else h)
        c2.dot(end,rise,'N' if 'M2_UNDEAD' in flag else pal[1])
        label='a barbed outer spur'
    elif f in _QUAD and 'M1_NOLIMBS' not in flag:
        c2.path(s,x,y,x+t*2,fall,end,clip(fall-2))
        c2.line(x,y-1,x+t*2,fall-1,b)
        c2.dot(end,clip(fall-2),'O')
        label='a bone-tipped tail'
    elif f in _LIQUID:
        c2.path(b,x,y,end-t,y+1,end,fall)
        c2.dot(end-t,y+1,h);c2.dot(end,fall,pal[1])
        label='a glowing drip'
    elif f in ('naga','snake','eel','worm','vampire','ghost','wraith') or 'M1_UNSOLID' in flag:
        c2.path(pal[0],x,y,end,y-1,end,rise,clip(end-t),clip(rise-1))
        c2.line(x+t,y-1,end,y-2,pal[1]);c2.dot(end,rise,pal[2])
        label='a curling wisp'
    elif f=='mummy' or 'M2_UNDEAD' in flag:
        c2.path('Q',x,y,end,y+1,end-t,fall)
        c2.line(x+t,y-1,end,y,'O')
        label='a loose burial strip'
    else:
        c2.path(b,x,y,end-t,fall,end,fall-1)
        c2.line(x,y-1,end,fall-2,h)
        label='a split mantle edge'
    # Grow only from connected contour contacts, avoiding small isolated specks.
    enough=sum(1 for i,v in enumerate(c2.p) if v!='M' and p[i]=='M')
    if enough<3:return p,note
    c2.outline()
    for i,v in enumerate(c2.p):
        if v!='M' and p[i]=='M':c.p[i]=v
    return c.tile(),note.rstrip(' .')+' · '+label+'.'

def highlight(m,p):
    # Split low-contrast shapes into distinct lit planes and trim against the
    # slate field. Do not alter outline geometry or interior highlights.
    b,s,h,a=colors(m)
    if b not in 'AFVJTESRY' or len(m['design']['inks'])>3:return p
    rim={'A':'Q','F':'G','V':'W','J':'X','T':'U','E':'B','S':'T','R':'Q','Y':'D'}[b]
    out=list(p)
    for i in range(17,239):
        if i%16 in (0,15) or p[i] not in (b,s):continue
        if p[i-16]=='A' and p[i+16] in (b,s) and p[i-32 if i>=32 else 0]=='M' and p[i+1] in (b,s,h):
            out[i]=rim
    return ''.join(out)

def unarmed(m,j):
    # A bestial host whose attack list includes a weapon but whose anatomy
    # prevents grasping one. The flag wins. Preserve a visually real animal.
    r=rng(m,j+481);d=r.randint
    b,s,h,a=colors(m)
    if b=='A':b,s,h='R','A','Q'
    c=Canvas()
    x=d(5,8);y=d(6,9);f=m['family']
    fl=m['flags']
    if f=='flyfish':
        x=d(5,8)
        c.oval(x-4,y-3,9,6,b,s)
        for o in (-1,1):
            c.path(b,x+3,y,12,y+o*2,14,clip(y+o*d(3,6)),13,y+o,11,y)
            c.path(h,x+3,y,12,y+o,14,y+o*2)
            c.path(s,x,y,x+1,y+o*3,x+d(1,4),clip(y+o*d(4,6)))
        c.line(x-3,y-2,x+1,y-2,h)
        c.path('O',x-1,y-1,x,y,x-1,y+1)
        desc='Forked tail, ivory gill plate and raised fins.'
    elif f=='bat':
        for o in (-1,1):
            u=clip(x+o*d(4,8))
            top=clip(y-d(3,6))
            for i in range(min(x,u),max(x,u)+1):
                peak=y+round((i-x)*(top-y)/(u-x))
                c.line(i,peak,i,peak+d(2,5),s)
            c.path(h,x,y,u,top,u,top+2)
            c.path(b,x,y+1,u-o,y-1,u,y+1)
        c.oval(x-1,y-1,3,6,b)
        c.dot(x,y+2,'O')
        desc='A hollow keystone between two banks of membrane.'
    else:
        rod=f=='rodent'
        x=d(5,7);y=d(7,9)
        c.oval(x-3,y-2,9,6,b,s)
        c.line(x-1,y-2,x+3,y-2,h)
        c.path(b,x+4,y,12,y+1,14,y-2,12,clip(y-d(3,6)))
        if 'M1_NOLIMBS' not in fl:
            for t in (-1,1):
                c.path(s,x+t*3,y+1,x+t*4,y+3,clip(x+t*d(2,4)),d(12,14))
        if 'M1_NOHEAD' not in fl:
            if rod:c.oval(x-3,y-5,4,4,b,s)
            c.oval(x-4,y-3,5,5,b,s)
            c.line(x-4,y,1,y+1,h)
            c.dot(1,y+1,'A')
        for k in range(3):
            c.path('O',x+k,y-1,x+k+1,y,x+k+1,y+1)
        desc='Curled tail and a pale ribcage.'
    if f!='bat' and not set(fl)&{'M1_NOHEAD','M1_NOEYES'}:
        c.dot(x-3,y-1,'A');c.dot(x-2,y-1,'D')
    c.outline()
    return c.tile(),desc

def draw(m,j):
    if m.get('phase')!=3 or m.get('status')=='Portrait' or 'G_UNIQ' in m['generation'] or 'M2_PNAME' in m['flags']:
        raise ValueError('Only ordinary 6.3 records are accepted')
    family=m['family'];w=vocabulary(m);group=cast.GROUP[family]
    if (family=='bat' and 'M1_NOHEAD' in m['flags']) or (
        family in ('quadruped','rodent','flyfish') and 'M1_NOHANDS' in m['flags']
        and (('M1_HUMANOID' in m['flags']) or any(a[0]=='AT_WEAP' for a in m['attacks']))):
        return unarmed(m,j)
    if (family=='elemental' and ('M1_NOLIMBS'in m['flags'] or 'M1_NOHANDS'in m['flags'])) or (family=='eye' and 'M1_NOEYES' in m['flags']) or 'candle' in w:
        return apparition(m,j)
    if 'sword' in w and 'shadow' in w and family=='ghost':return phantom_blade(m,j)
    if group=='fiends':p,n=Infernal(m,j).draw()
    elif group=='spirits':p,n=Shade(m,j).draw()
    else:
        mm=sheet(m)
        if 'M5_JONADAB' in m['flags']:mm=dict(m,name=m['form']['shape'])
        if family in ('kobold','orc','humanoid','gnome') and 'M1_NOLIMBS' in m['flags']:
            mm=dict(mm,attacks=[a for a in m['attacks'] if a[0]!='AT_KICK'])
        p,n=cast.artist(family)(mm,j)
        if 'M1_NOHEAD' in m['flags']:n=n.replace(', nose lowered','')
    if family in ('quadruped','rodent','flyfish') and 'M1_NOHANDS' in m['flags'] and words(n)&_TOOLS:
        return unarmed(m,j)
    if j%4 in (1,3) and len(n)<120 and 'headless' not in n and 'horseman' not in w:
        p,n=edge(m,p,n,j)
    return highlight(m,p),n.replace("headless, nose lowered","headless")

_TITLES=set('king queen monarch emperor empress royal prince princess archprince ruler duke chief kchief chieftain lord pharaoh sultan lichking lichperor covtking matriarch overlord deathlord shadowlord dreadlord depthlord applord camolord lichruler farao regent warchief'.split())
_TOOLS=set('staff mace axe hammer knife club pike sword blade bow book sceptre lance wand rifle pistol spear dagger goblet shield pick spade trident sickle gun flail whip lash scythe'.split())
def penalty(m,p,note):
    """Both vintages pass through this exact test with no release indicator."""
    tags=words(note.lower().replace('shield badge','badge').replace('staggered masonry','masonry').replace('crown jewel','jewel').replace('jewelled crown','jewelled band').replace('headless, nose lowered','headless'))
    w=vocabulary(m)
    flags=set(m['flags'])
    f=m['family']
    score=0
    if 'M1_NOHANDS' in flags or 'M1_NOLIMBS' in flags:
        if tags & (_TOOLS|{'fists','fist'}) and not tags.intersection({'tank','turret','cannon'}) and not w.intersection({'weapon','morph','floating','blade','sword','scythe','hand'}):
            score+=44
    if 'M1_NOLIMBS' in flags and tags & {'staggered','kick','stamping','running','galloping','kicking','legs','feet','hooves'} and not tags & {'no','omitted','missing'}:
        score+=46
    if 'M1_NOHEAD' in flags and tags & {'brow','nose','crown','ears','beak','fangs','snout'} and not tags.intersection({'maw','mantle','throat'}) and f not in ('mimic','grue','xorn','trapper','wallmonst') and 'missing' not in tags:
        score+=45
    if 'M1_NOEYES' in flags and tags & {'pupil','pupils','iris','eyed','eyes'} and not tags & {'no','missing','sealed','closed','blind'}:
        score+=48
    if tags & {'crown','coronet','tiara'} and not (w&_TITLES or flags & {'M2_PRINCE','M2_LORD'} or 'crown' in w or 'crowned' in w):
        score+=48
    if w & {'elbow','rainbow','bowa'} and 'bow' in tags and not (w|cargo(m)) & {'archer','bow','longbow','shortbow','crossbow'}:
        score+=65
    if w & {'damage','damager','image'} and tags & {'book','spellcaster','staff'} and not (w|cargo(m)) & {'staff','wand','book','spellbook','mage','wizard'}:
        score+=65
    if w & {'unbalanced'} and 'spear' in tags and not (w|cargo(m)) & {'spear','lance'}:score+=52
    if 'handicap' in w and 'cap' in tags:score+=52
    if 'candle' in w and 'tapers' not in tags:score+=46
    if f=='ghost' and {'sword','shadow'}<=w and 'floating' not in tags:score+=46
    if f in ('demon','imp','zombie') and 'bow' in cargo(m) and 'bow' not in tags and 'M1_NOHANDS' not in flags and 'M1_NOLIMBS' not in flags and not w.intersection(_TOOLS):score+=6
    # Flat dark features and obscured silhouettes on the common slate field.
    if 0<p.count('A') and sum(p.count(t)for t in 'BCHLNOTUWXZ')<3:score+=5
    if f=='vampire' and 'AT_BITE' in {a[0]for a in m['attacks']} and 'M1_NOHEAD' not in flags and 'fangs' in tags and p.count('N')<2:score+=5
    if len(set(p)-{'M','A'})<3:score+=5
    return min(score,100)
