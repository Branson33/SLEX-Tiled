"""Infernal and reanimated figures. Draw back to front in the 16px grid.
A pose fixes the shoulder, pelvis and leading foot. Limb rays carry attacks,
and wing bones change the silhouette without sacrificing the head or eyes.
A second set of plans handles living money, food, cadavers and oddities.
"""
import re
from .paws import Canvas,colors,rng,ANSI

# Three value groups per face. X body, Y lower value, Z lit edge, ! iris.
FACE={
 'fiend':(
  '.ZZXX./ZXXXXY/XA!A!Y/.XYAX./.OAYO.',
  '..ZXX./.ZXXXY/AXXAXY/!XX!YY/.AOAO.',
  '.XXXX./ZXZXXY/YA!A!Y/.XOAY./..YY..'),
 'brute':(
  '.ZZXX../ZXXXXXY/XA!XA!Y/OXXYXYO/.OAAOY.',
  '..ZZXX./.ZXXXXY/XAXXAXY/!XYX!XY/OXYYYXO/.YAAAY.'),
 'imp':(
  '.ZXX./ZXXXY/X!A!Y/.AOA.',
  '..ZX./.ZXXY/!X!XY/AAOYY',
  '.ZXX./ZXZXY/XA!AY/.YAY.'),
 'raven':(
  '...XX./..ZXXY/.A!XXY/HHKXY./J..Y..',
  '...XX./..ZXXY/.!AXXY/KKHXY./.K.Y..'),
 'rot':(
  '..OXX./.OZXXY/A!AAXY/XAXYY./.OAO..',
  '.ZZXX./ZXXXRY/AAXA!Y/XYAAY./.OAOY.',
  '.ZOX../.OXXXY/!AYAXY/XXHYY./.AAA..',
  '.ZXXY./ZXOXXY/AA!XAY/.XAYA./.OAO..'),
 'skull':(
  '.OONN./ONNNNO/AAOAAO/NNAONY/.OAOY.',
  '..NOO./.NNNNO/AANAAO/NOAOOY/.OAOY.',
  '.ONNO./NNNNNO/!AN!AO/ONANOO/.OAOA.'),
 'toad':(
  '.!X.X!./ZXXXXXY/XXZZXYY/OAAAAAO/.XYYYX.',
  '.Z!X!X./ZXXXXXY/XZXXYYY/.AAAAA./..XXY..'),
 'visor':(
  '..ZXX./.ZXXXY/ZXPXXY/A!AA!A/.YPYY.',
  '.ZPXX./ZOPXXY/AA!A!A/.XPPY./.YAYY.'),
 'ghoul':(
  '.ZZXX./.XA!XY/A!XAXY/OAOAO./.YAY..',
  '..ZZX./.ZXXXY/A!XX!Y/XYAAY./OAOAO.'),
 'veil':(
  '.ZZXX./ZXAAXY/X!AA!Y/XYOOYY/X.AY.Y',
  '.XZXX./ZXAXXY/XAA!AY/XXZOXY/X.OY.Y'),
 'tentacle':(
  '.ZXXX./ZXXXXY/A!XA!Y/XXYXY./Y.X.Y.',
  '.ZZXX./ZXXXYY/XA!AXY/XXYXXX/Y.X.Y.'),
 'orb':(
  '.ZXX./ZXXXY/XA!AY/XA!AY/.YXY.',
  '.ZZX./ZXXXY/AA!AA/XAYAY/.YYY.'),
 'mage':(
  '.ZXX./ZXAXY/XA!AY/XOAOY/X.Y.Y',
  '.ZZX./ZXXXY/A!A!Y/XOAOY/.OYO.')
}
ANIMAL=r'\b(ant|bee|blob|spider|bat|fox|dog|cat|monkey|gecko|lizard|mole|chicken|raven|bird|horse|cockatrice|centaur|ubercentaur|quadruped|unicorn|chiropteran|rodent|drakeling|dragon|jackal|lion|turtle|tasmanian|mouse|hound)\b'
VEHICLE=r'\b(car|spaceship|sat[e]?lite|airplane|auto|bus|ship|vanship|tricycle)\b'
EMBLEMS=[
 ('flame','fire|ember|burn|lava|scorch|infernal|flam|efreet|ifrit|heat','AD_FIRE','DCH'),
 ('frost',r'\bice|cold|snow|freez|frost|glac|frozen|cryo|icy','AD_COLD','EBZ'),
 ('venom','acid|sick|plague|poison|toxic|venom|gas |stench','AD_DRST AD_ACID AD_POIS','FGH'),
 ('lightning','electric|electro|shock|lightning|static','AD_ELEC','WHN'),
 ('blood','blood|drain|vampir','AD_DRLI','YDU'),
 ('smoke','dark|shadow|death|mist|smoke','AD_DARK','RST'),
 ('arcane','magic|arcane|teleport|spell|psy','AD_MAGM AD_SPEL','STI'),
 ('water','surf|water|wave|fluidator|swim','AD_WATR','VBW'),
 ('iron','steel|metal|iron|adamant|robot|armor|titanium','AD_RUST','RPZ'),
]

class Plate:
    def __init__(self,m,attempt):
        self.c=c=Canvas()
        self.m=m
        self.r=rng(m,attempt)
        self.d=self.r.randint
        self.pick=self.r.choice
        self.f=m['family']
        self.flags=set(m['flags'])
        self.generated='M5_JONADAB' in self.flags
        self.n=n=m['name'].lower() if not self.generated else ''
        self.gear=' '.join(m['gear']).lower().replace('_',' ')
        self.shape=m['form']['shape']
        self.moves=[a for a,t,_,_ in m['attacks']]
        damage={t for a,t,_,_ in m['attacks']}
        self.sz=4 if m['size']>=4 else m['size']
        self.tiny=self.sz<2
        self.fly='M1_FLY' in self.flags or self.has(r'flying|flight|hover|wings|winged|flapping')
        self.limbs='M1_NOLIMBS' not in self.flags
        self.hands=self.limbs and 'M1_NOHANDS' not in self.flags
        self.eyes='M1_NOEYES' not in self.flags
        self.head='M1_NOHEAD' not in self.flags
        self.undead=self.f=='zombie' or 'M2_UNDEAD' in self.flags
        self.fiend=self.f in ('demon','imp') or 'M2_DEMON' in self.flags or self.has('devil|demon')
        self.strong=self.sz>=3 or 'M2_STRONG' in self.flags
        self.royal='M2_PRINCE' in self.flags or self.has(r'\b(queen|king|ruler|prince|princess|sultan|monarch|archprince)\b')
        self.armor=self.has('knight|sentinel|armored|officer|captain|legion|templar|dremora|soldier|commander|guard|paladin|berserk|lan[c]er|armor|barrowgrim|brigad') or 'helm' in self.gear
        self.skeleton=self.has('skelet|skell|ossium|bone|necro|draugr|archer|witherling') or m['sound']=='MS_BONES'
        self.beast=self.has('ghoul|ghast|feral|goul|reaper|wight')
        self.caster=self.has('mage|wizard|witch|warlock|magic|caster|archmage|occultist|sage|priest')
        self.fire=None
        for tag,rx,ad,pair in EMBLEMS:
            if self.has(rx):
                self.fire=tag;self.fx=pair;break
        if not self.fire:
            for tag,rx,ad,pair in EMBLEMS:
                if damage.intersection(ad.split()):
                    self.fire=tag;self.fx=pair;break
        if not self.fire:self.fx='VWG' if self.undead else 'YDH'
        self.base,self.sh,self.hi,self.accent=colors(m)
        # Dark figures use their game ink in the contours, with a bright rim
        # along the top surface. Reserve a distinct deep ink for the sockets.
        if self.base=='A':self.base,self.sh,self.hi='R','A','Q'
        if self.base=='R':self.hi='P'
        if self.base=='J':self.hi='X';self.sh='K'
        if self.base=='S':self.hi='T'
        self.b,self.s,self.h,self.a=self.base,self.sh,self.hi,self.accent
        self.iris='H' if self.b in 'DYAFSRTI' else 'D' if self.b in 'GHNOZWCQUP' else 'N'
        if self.b=='J':self.iris='N'
        if self.has('amber eyes'):self.iris='X'
        if not self.eyes:self.iris=self.s
        self.desc=[]
        self.cx=self.d(6,9)
        self.cy=self.d(6,8)
        self.aim=self.pick((-1,1))
    def has(self,rx):
        return bool(re.search(rx,self.n))
    def motif(self,x,y,shape,b=None,s=None,h=None):
        t={'X':b or self.b,'Y':s or self.s,'Z':h or self.h,'!':self.iris}
        for j,row in enumerate(shape.split('/')):
            for i,p in enumerate(row):
                if p!='.':self.c.dot(x+i,y+j,t.get(p,p))
    def finish(self):
        self.c.outline('A')
        if self.fire and self.fire not in ' '.join(self.desc) and len(set(self.fx).intersection(self.c.p))>=2:
            self.desc.append(self.fire+' accents')
        note=' · '.join(self.desc)
        return self.c.tile(),note[0].upper()+note[1:]+'.'
    def wing(self,x,y,side):
        c,d=self.c,self.d
        reach=min((14-x if side>0 else x-1),d(3,5) if self.tiny else d(4,7))
        reach=max(2,reach)
        tip=x+side*reach
        top=max(1,y-d(1,5))
        bend=tip-side*d(0,reach//2)
        end=min(13,top+d(4,7))
        mid=(x+bend)//2
        membrane=self.s
        if self.fire in ('flame','frost','venom'):membrane=self.fx[0]
        if self.has('angel|seraph|tengu|vrock|bird'):membrane='P'
        for i in range(1,reach+1):
            px=x+i*side
            high=round(y+(top-y)*min(1,i/max(1,abs(bend-x))))
            low=round(y+1+(end-y-1)*i/reach)
            c.line(px,high,px,max(high,low-(i%3==1)),membrane)
        c.path(self.h,x,y,bend,top,tip,top+1)
        c.line(bend,top,tip,end,self.b)
        if reach>=4:c.line(bend,top+1,mid+side,max(y,end-1),self.b)
    def curl(self,x,y,side,stinger=False):
        c,d=self.c,self.d
        end=14 if side>0 else 1
        high=d(3,10)
        low=min(14,y+d(1,4))
        mid=end-side*d(0,2)
        c.path(self.s,x,y,(x+end)//2,low,end,low-1,end,high+1,mid,high)
        c.line(x,y-1,(x+end)//2,low-1,self.b)
        c.dot(end,low-1,self.b)
        if stinger:
            c.path(self.h,mid,high+1,mid,high-1,mid-side,high)
        else:
            c.dot(mid,high,self.h)
    def aura(self,x,y,side,tall=False):
        c,d=self.c,self.d
        shade,mid,tip=self.fx
        end=max(1,min(14,x+side*d(2,5)))
        z=max(1,y-d(3,7 if tall else 4))
        via=(x+end)//2
        c.path(shade,x,y,via,y-1,via-side,z+1,end,z)
        c.path(mid,x,y-1,via,y-2,end,z)
        c.dot(end,z,tip)
        if self.fire in ('flame','venom','frost'):
            c.line(x,y-1,x,max(1,z+1),mid)
            c.dot(x,y-1,tip)
    def tent(self,x,y,side,length):
        c,d=self.c,self.d
        end=max(1,min(14,x+side*length))
        high=max(1,min(13,y+d(-4,4)))
        bend=max(1,min(14,high+d(-3,3)))
        c.path(self.s,x,y,(x+end)//2,bend,end,high,end,high+1,end-side,high+2)
        c.path(self.b,x,y-1,(x+end)//2,bend-1,end,high)
        c.dot(end,high+1,self.h)
    def horns(self,x,y,wide=True):
        c,d=self.c,self.d
        for side in (-1,1):
            start=x+side
            end=x+side*d(3,4) if wide else start+side
            end=max(1,min(14,end))
            peak=max(1,y-d(1,3))
            kind=d(0,3)
            if kind==0:
                c.path(self.s,start,y,end,y,end,peak,end-side,peak)
                c.line(start,y-1,end,y-1,self.h)
            else:
                c.path(self.b,start,y,end,y-1,end,peak)
                c.dot(end,peak,'O' if kind==2 else self.h)
                if kind==3:c.dot(end-side,y-1,self.h)
    def skull(self):
        c,d=self.c,self.d
        x,y=self.cx,self.cy
        w=d(3,4)
        for side in (-1,1):
            if self.has('flying|beast'):self.wing(x+side*2,y,side)
            else:self.aura(x+side*2,y,side,True)
        c.oval(x-w,y-3,2*w+1,7,self.b,self.s)
        c.line(x-w+2,y-3,x+1,y-3,self.h)
        c.dot(x-w+1,y-2,self.h)
        for side in (-1,1):
            ox=x+side*(w-2)
            c.box(ox-1,y-1,3,2,'A')
            c.dot(ox,y,self.iris)
        c.dot(x,y+1,'A')
        jaw=d(2,4)
        c.box(x-2,y+2,5,jaw+1,'A')
        for dx in (-2,0,2):
            c.dot(x+dx,y+2,'O')
            c.dot(x+dx,y+2+jaw,self.h)
        c.line(x-2,y+3+jaw,x+2,y+3+jaw,self.s)
        if self.has('casting|mage'):self.aura(x,y-2,self.aim)
        self.desc=['floating skull','glowing sockets','hinged jaw']
    def saucer(self):
        c,d=self.c,self.d
        x=7;y=self.cy
        rx=d(4,6)
        radius=d(2,4)
        tilt=self.pick((-1,1)) if self.has('crash|sway|broken|split|lower|upper|forgotten|detached') else d(-1,1)
        c.oval(x-radius,y-radius,2*radius+1,radius+2,self.b,'P')
        c.line(x-radius+1,y-1,x,y-radius+1,'Z')
        c.path(self.s,x+1,y-radius,x+2,y-radius-1,x+d(2,5),max(1,y-radius-2))
        for i in range(-rx,rx+1):
            py=y+round(i/rx*tilt)
            c.line(x+i,py,x+i,py+(2 if abs(i)<rx else 1),self.s)
            c.dot(x+i,py,self.h)
            if i%3==0:c.dot(x+i,py+1,self.iris)
            if abs(i)<rx-2:c.dot(x+i,py+2,self.b)
        if self.has('beam|warp|portal|hover'):
            c.path(self.fx[1],x-3,14,x,y+2,x+3,14)
            self.desc=['flying saucer','beam emitter']
        else:
            for side in (-1,1):
                z=x+side*d(1,3)
                c.line(z,y+2,z+side*d(0,2),d(11,14),self.b)
            self.desc=['tilted alien saucer','dome and landing struts']
    def object(self):
        c,d=self.c,self.d
        x,y=self.cx,self.cy
        if self.has('coffin'):
            c.oval(x-4,1,9,14,self.b,self.s)
            c.box(x-2,2,4,11,self.s)
            c.line(x,3,x,10,'O')
            c.line(x-2,5,x+2,5,'O')
            for side in (-1,1):self.tent(x+side*3,d(7,11),side,d(3,5))
            self.desc=['walking coffin','cross inlay and grasping limbs']
        elif self.has('socks'):
            for k in (0,1):
                xx=x-4+5*k; yy=d(2,5)
                c.box(xx,yy,4,8,self.b); c.box(xx,yy+6,6,3,self.b)
                c.line(xx,yy,xx+3,yy,self.h)
                c.line(xx,yy+1,xx+3,yy+1,self.s)
                c.line(xx,yy+8,xx+5,yy+8,self.s)
                c.dot(xx+5,yy+6,self.a)
            self.desc=['a pair of cuffed socks','shaded heels']
        elif self.has('tricycle'):
            c.oval(1,7,7,7,'R','P'); c.oval(2,8,5,5,'M','Q')
            c.oval(10,9,5,5,'R','P'); c.oval(11,10,3,3,'M','Q')
            c.path(self.b,4,10,4,4,8,10,12,11,9,6,8,10)
            c.line(4,4,7,3,self.h)
            c.line(8,6,12,6,self.s)
            c.dot(4,10,'X')
            self.desc=['haunted tricycle','high front wheel and pedals']
        elif self.has('satelite'):
            c.oval(5,4,6,7,self.b,self.s);c.oval(6,5,3,5,'Z','P')
            c.line(6,8,1,4,self.h);c.line(10,8,14,12,self.h)
            c.line(6,7,8,2,'P');c.dot(8,2,self.iris)
            c.box(1,3,4,4,'E');c.box(11,10,4,4,'E')
            for i in (1,3):
                c.line(i,3,i,6,'B');c.line(i+10,10,i+10,13,'B')
            self.desc=['swept orbital panels','demonic satellite']
        elif self.has('quark'):
            for side in (-1,1):
                c.path(self.b,x-4,y-2*side,x-1,y-4*side,x+4,y+2*side,x+1,y+4*side,x-4,y-2*side)
                c.oval(x+side*d(2,4)-1,y-d(1,4),3,3,self.h,self.s)
            self.motif(x-2,y-2,'.ZZX./ZXXXY/X!A!Y/.YAY.')
            self.desc=['particle imp','slanted orbital paths']
        elif self.has('iced? cube|iceblock|ice ball|charged ice|in the ice'):
            if self.has('ice ball'):
                c.oval(x-5,y-5,11,11,self.b,self.s)
                c.path('Z',x-4,y,x-3,y-3,x,y-4)
                c.path('B',x-4,y+3,x-2,y+6,x-1,y+3,x+1,y+4,x+2,y+3)
                self.desc=['animated ice','spherical crystal and icicles']
            elif self.has('ice cube'):
                for k,l in ((2,d(2,4)),(d(7,9),d(7,9))):
                    c.box(k,l,6,6,self.b);c.line(k,l,k+5,l,'Z')
                    c.line(k,l,k,l+4,'Z');c.line(k,l+5,k+5,l+5,'P')
                    c.line(k+5,l+1,k+5,l+5,'P');c.dot(k+2,l+2,'N')
                self.desc=['animated ice','twin cubes with glints']
            elif self.has('charged'):
                c.oval(3,2,9,12,self.b,self.s)
                c.path('N',8,2,5,8,9,7,6,13)
                c.path('H',8,3,6,7,9,6,7,11)
                for side in (-1,1):
                    c.path('Z',7+4*side,y-1,7+6*side,y-2,7+5*side,y+1,7+7*side,y+3)
                self.desc=['electrified shard','lightning bolt and arcing current']
            elif self.has('devil'):
                c.box(4,5,8,8,self.b)
                c.line(4,5,11,5,'N'); c.line(4,5,4,11,'Z')
                c.line(4,12,11,12,self.s)
                self.horns(8,5)
                self.curl(11,11,1,True)
                self.motif(5,7,'A!AA!A/.XYYX./.OAAO.')
                self.desc=['horned ice cube','barbed tail']
            else:
                c.oval(4,2,8,12,self.b,self.s)
                c.path('Z',2,13,3,6,6,1,11,2,13,7,13,13,2,13)
                self.motif(5,5,'.ZZXX./ZA!A!Y/.OAAO./..YY../.XXXX./Y.XX.Y/..XY..')
                c.path('Z',2,13,7,9,13,7)
                self.desc=['frozen figure','faceted prison']
        elif self.has('42'):
            self.motif(x-6,4,'..XY...ZZXX./.ZXY..ZXXXYX/ZX.Y.....XXY/XX.Y....XXY./ZZZZZ..XXY../..XY..XXY.../..XY..ZZZZZY')
            if self.has('creep'):
                for k in (x-5,x-1,x+2,x+4):
                    c.path(self.b,k,10,k-1,12,k,14)
            self.desc=['a literal 42']
        elif self.has('lucky colorator'):
            c.path('G',7,12,7,14,11,13,13,10,14,8,14,6)
            c.oval(2,2,12,12,'X','K')
            c.oval(3,3,10,10,'X','H')
            self.motif(4,4,'.DD..CC./DND.CHC./.DD.CC../...FG.../.FF.GG../FHF.GNG./.FF..GG./...FG...')
            self.desc=['lucky token','four-leaf enamel emblem']
        elif self.has('printer|daemon.*news|news daemon|bulletin|bsod|diskwipe|formatting|bricking|ftp |virus |crypto |ping |nntp |del |fetch |cron |signal |bind |daemon.*mail|maildemon|switchsquad'):
            x=7
            w=d(3,5)
            self.horns(x,y-2)
            for side in (-1,1):
                self.tent(x+side*2,y+2,side,d(3,5))
            c.box(x-w,y-3,2*w+1,7,self.b)
            c.box(x-w+1,y-2,2*w-1,5,'A')
            c.line(x-w,y-3,x+w,y-3,self.h)
            c.line(x-w,y+3,x+w,y+3,self.s)
            if self.has('printer|bulletin|news'):
                c.box(x-2,y,5,6,'O'); c.line(x-1,y+2,x+1,y+2,'R');c.line(x-1,y+4,x+1,y+4,'R')
            else:
                motif='W...W/.W.W./W...W'
                for key,shape in (('bsod','W...W/...../.WWW./W...W'),('crypto','..X../.X.X./XXXXX/X.A.X/XXXXX'),
                         ('signal','....W/..W.W/W.W.W'),('ftp','...W./WWWWW/...W.'),('fetch','.W.../WWWWW/.W...'),
                         ('ping','..W../.W.W./..W..'),('diskwipe','W...W/.WWW./..W../.WWW./W...W'),
                         ('cron','.WWW./W.W.W/W.WWW/W...W/.WWW.'),('virus','W.W.W/.WWW./.W.W./W.W.W')):
                    if key in self.n:motif=shape;break
                self.motif(x-2,y-(motif.count('/')//2),motif,b='X')
                c.box(x-1,y+4,3,2,self.b);c.line(x-3,y+5,x+3,y+5,self.s)
            self.desc=['possessed machine','panel and cable tails']
        elif self.has('hand druj|crawling claw'):
            c.oval(x-3,y-1,7,6,self.b,self.s)
            for i in range(5):
                px=x-2+i
                c.line(px,y,px+i-2,d(1,5),self.h)
                c.line(px,y+3,px-i,d(11,14),self.b)
            self.desc=['disembodied hand','claw-like fingers and trailing sinews']
        elif self.has('ampersand'):
            self.motif(x-5,2,'...ZXXX.../..ZXXXYY../..XX..XY../..XX..XY../...XYYX.../..XZX...XX/.XX.XX..XY/ZXX..XXXXY/ZXX...XXY./.XXX.XXXX./..XXXXY.XX/..YYYY...Y')
            self.desc=['a literal ampersand','split lower flourish']
            if self.has('bulletator'):
                side=-1 if self.has('lower') else 1
                yy=d(10,13) if side==-1 else d(2,6)
                c.line(x+side*2,yy,x+side*6,yy,'P')
                c.line(x+side*2,yy+1,x+side*6,yy+1,'R')
                c.line(x+side*4,yy+1,x+side*4,yy+2,self.h)
                self.desc.append('side barrel')
        else:
            if self.has('car|auto|bus'):
                h=d(2,4);w=5 if not self.has('bus') else 6
                x=7
                c.box(x-w+2,y-h,2*w-3,h,self.b)
                c.box(x-w+3,y-h+1,2*w-5,h-1,'P')
                c.line(x,y-h,x,y,self.s)
                c.box(x-w-1,y,2*w+3,4,self.b)
                c.line(x-w,y,x+w,y,self.h)
                c.line(x-w,y+3,x+w,y+3,self.s)
                c.dot(x-w-1,y+1,'H')
                for k in (-1,1):
                    xx=x+k*d(3,4)
                    c.box(xx-1,y+3,3,3,'A')
                    c.dot(xx,y+4,'Q')
                if self.fiend:self.horns(x,y-h)
                if self.has('treasure'):c.box(x-2,y+1,5,2,'K');c.dot(x,y+1,'X')
                if self.has('zombie'):
                    c.dot(x-2,y-1,'D');c.dot(x+1,y-1,'D')
                    c.path('R',x+2,y+1,x+1,y+2,x+3,y+3)
                self.desc=['a possessed vehicle','bright headlight and recessed hubs']
            else:
                x=7; y=d(6,9)
                c.line(1,y,14,y,self.b)
                c.line(3,y-1,12,y-1,self.h)
                c.line(4,y+1,12,y+1,self.s)
                c.line(3,y-1,5,y-1,'Z')
                for side in (-1,1):
                    xx=d(8,11)
                    yy=y+side*d(3,6)
                    c.path(self.b,5,y,xx,yy,xx-1,y)
                    c.line(7,y,xx,yy,self.s)
                    c.line(6,y,xx-1,yy,self.h)
                    c.line(11,y,13,y+side*d(1,3),self.b)
                if self.has('ship'):
                    c.line(12,y,14,y,'C');c.dot(12,y,'H')
                if self.has('guild'):
                    c.line(7,y-2,10,y-2,'X')
                    c.line(7,y+2,10,y+2,'X')
                self.desc=['swept-wing craft','twin stabilizers']
    def lower(self,hip,py,mode):
        c,d=self.c,self.d
        if mode=='coil':
            left=d(1,5)
            end=d(11,14)
            c.path(self.s,hip,py,left,py+1,left,13,end-2,13,end,11)
            c.path(self.b,hip,py-1,left+1,py,left+1,12,end-2,12,end,10,end-1,9)
            c.line(left+2,py+1,end-3,py+1,self.h)
            c.line(hip,py,hip+2,11,self.s)
            c.dot(end-1,9,self.h)
            self.desc.append('coiled tail')
        elif mode=='swirl':
            side=self.aim
            end=hip+side*d(2,5)
            c.path(self.b,hip,py,end-side,py+1,hip-side,13,end,14)
            c.path(self.h,hip-1,py,end-side*2,py+1,hip-side*2,12)
            c.path(self.s,hip+1,py,hip+side*2,12,hip+side,13)
            self.desc.append('tapered smoke vortex')
        elif mode=='rag':
            wide=d(2,4)
            for i in range(-wide,wide+1):
                end=hip+i
                l=max(py+1,d(11,14))
                c.line(hip+round(i/2),py,end,l,self.b if i%2 else self.s)
                c.dot(end,l,self.h if i<0 else self.b)
            self.desc.append('torn trailing hem')
        elif mode=='tendrils':
            for i in (-1,1):
                self.tent(hip,py,i,d(3,6))
            c.oval(hip-2,py-1,5,4,self.b,self.s)
            self.desc.append('curling roots')
        elif mode=='melt':
            end=d(11,14)
            w=d(3,5)
            c.oval(hip-w,py-1,w*2+1,end-py+2,self.b,self.s)
            for direction in (-1,1):
                xx=hip+direction*d(3,5)
                c.path(self.b,hip,py,xx,min(end+1,14),xx+direction,end)
                c.dot(xx,end,self.h)
            self.desc.append('oozing lower half')
        elif mode=='hooves':
            c.oval(hip-3,py-1,8,4,self.s)
            for k in (-2,0,2,4):
                col=self.s if k in (0,4) else self.b
                xx=hip+k
                c.path(col,xx,py+1,xx-1,py+2,xx+d(-1,1),d(13,14))
            c.path(self.h,hip+2,py,hip+4,py-1,14,d(8,12))
            self.desc.append('four stamping hooves')
        else:
            stride=d(1,4)
            for side in (1,-1):
                start=hip+side
                ankle=max(1,min(14,hip+side*(stride if side<0 else d(1,4))))
                level=d(12,14) if self.fly else 14
                if self.tiny:level-=1
                if ('AT_KICK' in self.moves or self.has('runner')) and side==self.aim:
                    level=d(9,12);ankle=1 if side<0 else 14
                knee=min(14,max(1,(start+ankle)//2+self.pick((-1,-1,-2,1))))
                mid=(py+level)//2
                ink=self.b if side<0 else self.s
                c.path(ink,start,py,knee,mid,ankle,level)
                if not self.skeleton and not self.tiny:
                    c.path(self.s,start+1,py,knee+1,mid,ankle+1,level)
                c.dot(knee,mid,'O' if self.skeleton else self.h if side<0 else self.b)
                if self.armor or 'boot' in self.gear:
                    c.line(ankle,level-1,ankle,level,'P')
                c.dot(ankle-1,level,'O' if self.skeleton else ink)
                if self.skeleton:c.dot(ankle,level,'O')
    def weapon(self,kind,x,y,side):
        c,d=self.c,self.d
        y=max(5,min(y,10))
        x=max(2,min(13,x))
        q=max(1,y-d(4,7))
        if kind=='bow':
            x=max(4,min(11,x))
            xx=x+side*3
            c.path('Q',x,y-4,x-side,y,x,y+4)
            c.path('K',x,y-4,xx,y-1,xx,y+1,x,y+4)
            c.dot(x+side*2,y-2,'X')
            c.line(x-side*2,y,xx+side,y,'O')
            c.dot(xx+side,y,self.iris)
            c.dot(xx,y-1,'P');c.dot(xx,y+1,'P')
        elif kind in ('flail','whip','chain'):
            end=1 if side<0 else 14
            c.path('J',x,y+1,x,y-2,end,q+1,end-side*2,q,end-side*3,q+1)
            c.line(x,y-1,end,q+1,'Q' if kind!='whip' else self.h)
            if kind=='flail':c.oval(end-side*3-1,q,3,3,'P','Q')
            if kind=='chain':c.dot(end,q,'P')
        elif kind in ('mace','hammer','axe','pick','scythe','spade','wand','fork','spear','staff','hook'):
            xx=max(2,min(13,x+side*d(0,2)))
            c.line(x,y+2,xx,q,'K' if kind not in ('staff','fork') else 'X')
            if kind=='axe':
                c.line(xx-1,q+1,xx+1,q+1,'P')
                c.line(xx+side,q,xx+side,q+2,'O')
                c.dot(xx+2*side,q+1,'Z')
            elif kind in ('mace','hammer'):
                c.box(xx-1,q,3,2,'P');c.line(xx-1,q,xx+1,q,'Z')
                if kind=='mace':c.dot(xx,q-1,'P');c.dot(xx,q+2,'Q')
            elif kind in ('scythe','pick','hook'):
                c.path('P',xx+side,q+1,xx,q,xx-2*side,q,xx-3*side,q+1)
                c.dot(xx-side,q,'Z')
                if kind=='scythe':c.dot(xx-4*side,q+2,'O')
            elif kind=='spade':
                c.box(xx-1,q+1,3,2,'P'); c.dot(xx,q,'O')
            elif kind=='fork':
                c.line(xx-1,q+2,xx+1,q+2,'X')
                for i in (-1,0,1):c.dot(xx+i,q,'H');c.dot(xx+i,q+1,'X' if not i else 'Y')
            elif kind=='spear':
                c.line(xx,q,xx,q+2,'P');c.dot(xx,q-1,'N');c.dot(xx+side,q+1,'O')
            else:
                c.oval(xx-1,q-1,3,3,self.fx[1],self.fx[0])
                c.dot(xx,q,self.fx[2])
                c.dot(xx+side,q+1,self.h)
        elif kind in ('pistol','rifle'):
            end=x+side*(4 if kind=='rifle' else 2)
            c.line(x,y-1,end,y-1,'Q')
            c.line(x-side,y,end-side,y,'R')
            c.dot(end,y-1,self.fx[2])
        elif kind=='phone':
            c.box(x-1,y-3,3,4,'R');c.box(x,y-2,2,2,'W')
        elif kind=='blade':
            end=max(1,min(14,x+side*d(0,3)))
            c.line(x,y-1,end,q,'P');c.line(x-side,y-1,end,q,'Z')
            c.line(x-1,y-1,x+1,y-1,'X')
            c.dot(x,y+1,'J')
        self.desc.append({'fork':'barbed trident','pick':'miner’s pick','blade':'raised blade'}.get(kind,kind))
    def armed(self):
        if not self.hands:return ''
        for rx,kind in ((r'phone','phone'),('archer|bow','bow'),('flail','flail'),('whip|lash','whip'),
            ('chain(?!gun)','chain'),('axe|hatchet','axe'),('mine[r]|pick|digg','pick'),('scythe|sickle|reaper','scythe'),
            ('hammer|maul','hammer'),('mace|club','mace'),('shovel|spade','spade'),('spear|lancer|staff of war|fauchard','spear'),
            ('gun|blaster|rifle|launcher|commando|bulletator|militia','rifle'),('pistol|flintlock','pistol'),
            ('pirate','hook'),('saber|blade|sword|katana|knife','blade'),('staff|wizard|mage|caster|warlock','staff')):
            if re.search(rx,self.n+' '+self.gear):return kind
        if self.armor and 'AT_WEAP' in self.moves:return self.pick(('spear','blade','mace','axe'))
        if 'AT_WEAP' in self.moves:
            if self.shape=='devil':return self.pick(('fork','fork','blade','chain','spear'))
            return self.pick(('mace','axe','spear','blade','hammer','fork' if self.fiend else 'blade'))
        if self.caster:return 'staff'
        return ''
    def arm(self,x,y,side,kind,slump):
        c,d=self.c,self.d
        reach=d(2,4) if self.tiny else d(3,6)
        hand=max(1,min(14,x+side*reach))
        level=y+d(-3,3)
        if self.has('grab|crawling|reach') or 'AT_HUGS' in self.moves:level=y-d(0,2)
        if slump and not kind:
            level=y+d(-2,0) if side<0 else y+d(1,4)
            if side<0:hand=d(1,3)
        if kind:level=d(6,10);hand=max(2,min(13,hand))
        if kind=='bow':hand=4 if side<0 else 11
        level=max(2,min(13,level))
        joint=max(1,min(14,(x+hand)//2+d(-1,1)))
        mid=max(2,min(13,(y+level)//2+d(-2,2)))
        if slump and side<0:mid=y+d(0,1)
        ink='O' if self.skeleton else self.b if side<0 else self.s
        c.path(ink,x,y,joint,mid,hand,level)
        if self.strong and not self.skeleton:
            c.path(self.s,x,y+1,joint,mid+1,hand,level+1)
        c.dot(joint,mid,self.h)
        if kind:self.weapon(kind,hand,level,side)
        elif 'AT_MAGC' in self.moves and self.hands and side==self.aim:
            self.aura(hand,level,side,True)
            self.desc.append('spell gesture')
        elif self.has('shield|phalanx') or (self.armor and self.hands and self.r.randrange(3)==0):
            c.oval(hand-1,level-2,3,5,self.b,'P');c.dot(hand,level,'X')
            self.desc.append('buckler')
        elif 'AT_CLAW' in self.moves or self.beast or not self.hands:
            c.dot(hand,level-1,'O')
            c.dot(hand+side,level+1,'O')
            c.dot(hand,level+1,self.b)
        elif self.undead and self.hands:
            c.dot(hand+side,level,'O')
            c.dot(hand,level+1,'Q')
        c.dot(hand,level,self.h if not self.skeleton else 'N')
    def face(self,kind,x,y):
        c,d=self.c,self.d
        if not self.head:
            c.dot(x,y+3,self.h)
            c.line(x-1,y+4,x+1,y+4,self.s)
            self.desc.append('headless')
            return
        face=self.pick(FACE[kind])
        w=len(face.split('/')[0])
        self.motif(x-w//2,y,face)
        if not self.eyes:
            c.line(x-w//2,y+2,x+1,y+2,self.s)
            c.line(x-1,y+2,x,y+2,self.h)
            self.desc.append('sealed face')
        if self.royal:
            c.line(x-2,y,x+2,y,'X')
            for i in (-2,0,2):c.dot(x+i,y-1,'H')
            c.dot(x,y,'D');self.desc.append('gold crown')
        elif self.has('pirate|cap|miner|police|officer|commander'):
            c.line(x-2,y,x+2,y,'R');c.line(x-3,y+1,x+2,y+1,'Q')
            c.dot(x-1,y,'H')
            if self.has('red cap|redcap'):c.line(x-2,y,x+1,y,'D')
            if self.has('pirate'):
                c.path('A',x-3,y,x-1,y+1,x,y+2)
                c.dot(x-3,y+2,'Y')
            self.desc.append('peaked cap')
        elif self.caster and not self.fiend:
            c.path(self.b,x-2,y,x+1,y-2,x+2,y)
            c.line(x-3,y,x+3,y,self.h)
            c.dot(x,y-1,'X')
        elif self.has('pointed ear|goblin|drow|elf|elven|orc|kobold|foocubus|succubus|incubus'):
            for side in (-1,1):
                c.line(x+side*2,y+2,x+side*4,y,self.b)
                c.dot(x+side*3,y+1,self.h)
        if self.has('dwarf|bearded|gnome'):
            c.path('K',x-1,y+4,x,y+6,x+1,y+4)
            c.dot(x-1,y+5,'X')
        if kind=='tentacle':
            for i in (-1,0,1):
                c.path(self.b,x+i*2,y+3,x+i,y+4,x+i*2,y+d(5,7))
                c.dot(x+i*2,y+5,self.h)
            self.desc.append('face tentacles')
    def person(self):
        c,d=self.c,self.d
        imp=self.f=='imp'
        petite=self.tiny or self.has('hobbit|gnome|kobold|small|little|child|bitty|tiny|mini[- ]')
        giant=self.sz>=3 or self.has('brute|ogre|giant|ettin|huge|great |balrog|nalfeshnee')
        serp=self.has(r'marilith|janelith|clawolith|marylith|merry lith|lamia|snake|serpent') or 'M1_SLITHY' in self.flags
        djinn=self.has('djinn|jinn|ginni|efreet|ifrit|iphrait|genie|jann') or self.shape=='djinni'
        tendril=self.has('tentacle|spaghetti|abomination|cthul|mind flayer|tann[i]n|elder thing|shub-|yith|spawn of')
        slump=self.undead and not self.skeleton and not self.armor
        short=petite or (self.beast and not giant)
        hx=self.cx
        sx=max(5,min(10,hx+d(0,2) if slump else hx+d(-1,1)))
        px=max(5,min(10,sx+d(-1,2) if slump else sx+d(-1,1)))
        py=(d(9,10) if not short else d(10,11))
        if self.fly:py-=1
        hy=max(1,d(2,4)+(2 if short else 0)-int(self.fly))
        if self.fiend and not self.armor:hy=max(3,hy)
        sy=max(hy+3,min(py-1,hy+4))
        width=1 if short else 3 if giant else d(1,2)
        if self.armor:width=max(width,2)
        if self.skeleton:width=d(1,2)
        if self.has('tengu|vrock|vulture|bird') or self.shape=='vulture demon':kind='raven'
        elif self.has('toad|hezrou|hellrou|dretch|fro[g]|nupperibo|lemure'):kind='toad'
        elif self.has('molydeus|balrog|lord|behemoth|bloodthirster') and not self.skeleton:kind='brute'
        elif tendril:kind='tentacle'
        elif self.armor:kind='visor'
        elif self.has('witch|ninja|bride|lady|succubus|incubus|seduc|cubus|erinys|temptr|fury|performaid'):kind='veil'
        elif self.caster:kind='mage'
        elif self.skeleton:kind='skull'
        elif self.beast:kind='ghoul'
        elif self.undead and not self.fiend:kind='rot'
        elif self.has('gazer|nupperibo|meduquasit|one-eyed|gaze') or ('AT_GAZE' in self.moves and self.eyes and not self.undead):kind='orb'
        elif self.has('redcap|red cap|ninja|jounin|performaid|chuunin|genin'):kind='veil'
        elif imp and self.generated and (self.strong or 'AT_HUGS' in self.moves):kind='brute'
        elif imp and self.generated and 'AT_TENT' in self.moves:kind='tentacle'
        elif imp and self.generated and 'AT_MAGC' in self.moves:kind='mage'
        elif imp or petite:kind='imp'
        elif giant:kind='brute'
        elif self.has('eye |gazer|orb|moon-'):kind='orb'
        else:kind='fiend'
        self.desc.append({'raven':'hooked beak','toad':'broad-jawed fiend','brute':'tusked brute','tentacle':'aberrant form','visor':'visored warrior',
            'veil':'hooded figure','mage':'spellcaster','skull':'reanimated bones','ghoul':'hunched ghoul','rot':'shambling dead','imp':'compact imp',
            'orb':'single-eyed fiend','fiend':'infernal figure'}[kind])
        horns=self.fiend and kind not in ('raven','visor','toad','tentacle') and not djinn
        if self.fly and not djinn and kind!='tentacle':
            for side in (-1,1):self.wing(sx+side,sy,side)
            self.desc.append('arched wings')
        elif self.royal or self.caster or self.has(r'council|lord|\bking\b|knight|queen|pirate|cloak|seduc|cubus|ninja') or 'cloak' in self.gear:
            edge=px+self.aim*d(3,5)
            for i in range(3):c.line(sx,sy+i,edge-i*self.aim,min(14,py+d(1,4)),self.s if i!=1 else self.b)
            self.desc.append('swept cloak')
        if serp:mode='coil'
        elif djinn or 'M1_UNSOLID' in self.flags or self.has('spirit|apparition|soul|whirl|ghost|spectr'):mode='swirl'
        elif tendril or ('AT_TENT' in self.moves and not self.limbs):mode='tendrils'
        elif not self.limbs or 'M1_AMORPHOUS' in self.flags or self.has('lemure|larva|ooze|blob|melt'):mode='melt'
        elif self.has('horseman|centaur|nuckelavee'):mode='hooves'
        elif self.caster or self.has('witch|maiden|monk|gown|veil|bride|priest') or 'robe' in self.gear:mode='rag'
        else:mode='legs'
        if mode=='legs' and (self.fiend and not self.fly or 'AT_STNG' in self.moves or 'AT_LASH' in self.moves):
            self.curl(px,py,-self.aim,'AT_STNG' in self.moves or self.fiend)
            self.desc.append('hooked tail')
        self.lower(px,py,mode)
        if self.fire and self.fire!='iron' and not self.fly and (self.has('burn|fir[e]|flame|cryo|frost|scorch|electr|cold|ice |drain|glow') or not self.limbs):
            self.aura(sx-self.aim*2,sy+1,-self.aim,True)
        if self.has('spined|spike|barb|needle|thorn|razor|spiny'):
            for side in (-1,1):
                for k in (0,2):
                    c.line(sx+side*width,sy+k,sx+side*(width+2),sy+k-2,'O')
            self.desc.append('shoulder spines')
        # Arms behind the chest, with bent elbows for readable weight.
        grip=self.armed()
        many=self.has('marilith|six-armed|janelith|clawolith|marylith|merry lith') or self.moves.count('AT_LASH')>=4
        if self.limbs:
            for side in (-1,1):
                xx=sx+side*width
                if many:
                    for amount in (-1,1):
                        tx=1 if side<0 else 14
                        y2=sy+amount*d(3,5)
                        c.path(self.b,xx,sy,xx+side,sy+amount*2,tx,y2)
                        c.line(tx,y2,tx-side,y2-amount,'O')
                if tendril or ('AT_TENT' in self.moves and not self.hands):self.tent(xx,sy,side,d(3,6))
                else:self.arm(xx,sy+d(0,1),side,grip if side==self.aim else '',slump)
            if many:self.desc.append('six arms')
        # The lower ribs, torn cloth and armor plates are distinct layers.
        c.line(sx,sy,px,py,self.s)
        for j in range(max(1,py-sy+1)):
            yy=sy+j
            mid=round(sx+(px-sx)*j/max(1,py-sy))
            w=max(1,width-(j>1))
            if self.skeleton and not self.armor:
                if j%2==0:
                    c.line(mid-w,yy,mid+w,yy,self.b)
                    c.dot(mid-w,yy,'N')
                c.dot(mid,yy,'O' if j%2 else self.h)
            else:
                c.line(mid-w,yy,mid+w,yy,self.s)
                c.line(mid-w,yy,mid+w-1,yy,self.b)
                c.dot(mid-w,yy,self.h if not j else self.b)
                if j==1:c.dot(mid,yy,self.fx[1] if self.fire else self.h)
                if j==2:c.dot(mid,yy,self.s)
        if self.armor:
            c.line(sx-width,sy,sx+width,sy,'P')
            c.dot(sx-width,sy,'Z')
            c.line(px-1,py,px+1,py,'R')
            c.dot(px,py,'X')
        elif self.undead and not self.skeleton:
            c.dot(px-1,py+1,self.b)
            c.dot(px,py,'R')
            c.dot(px+1,py+1,self.s)
            c.dot(sx-1,sy+1,'O')
        if horns and self.head:self.horns(hx,hy,not imp)
        if self.has('ettin|molydeus'):
            self.face('imp',hx-2,hy)
            self.face('imp',hx+2,hy+1)
            self.desc.append('two heads')
        else:self.face(kind,hx,hy)
        if self.has('genie-in-a-bottle'):
            self.motif(px-2,10,'.OOO./..P../.PPP./ZBBBP/.PPP.')
            self.desc.append('bottle')
        if self.has('fire imp|cold imp|ice imp|breathing') and self.head:
            # Leave a dark profile between breath and eyes.
            tx=hx-3
            c.line(tx,hy+3,1,hy+2,self.fx[1]);c.dot(tx,hy+3,self.fx[2])
            c.path(self.fx[0],tx,hy+4,2,hy+4,1,hy+3)
            c.dot(1,hy+1,self.fx[2])
            self.desc.append(self.fire+' breath' if self.fire else 'breath')
        if self.has('gas|vomit|plague|spew') and self.head:
            c.line(hx-2,hy+4,hx-3,hy+5,'G')

    def edible(self):
        c,d=self.c,self.d
        x,y=self.cx,self.cy
        w=d(2,4)
        if self.fly:
            for side in (-1,1):self.wing(x+side,y,side)
        if ('M1_AMORPHOUS' in self.flags and self.f!='bad_coins') or self.has('mewlip|heap'):
            self.lower(x,y+2,'melt')
            for side in (-1,1):self.tent(x,y,side,d(3,6))
            c.oval(x-w,y-2,2*w+1,7,self.b,self.s)
            c.line(x-w+1,y-1,x,y-2,self.h)
            self.desc=['marsh ooze','tendrils and draped folds']
            if self.has('mewlip'):
                c.path(self.h,x-2,y-1,x-2,y-d(2,5),x-1,y-2)
                c.dot(x-2,y-2,self.iris)
        elif self.has('tree|moss|willow|oak|lichen|vine|ivy|snare|root|bark'):
            self.lower(x,y+2,'tendrils')
            c.box(x-1,y-1,3,7,self.s)
            c.line(x-1,y-1,x-1,y+4,self.b)
            for side in (-1,1):
                for i in range(2):
                    tx=x+side*d(2,6)
                    ty=d(2,7)
                    c.path(self.b,x,y+i,tx,ty+2,tx+side,ty)
                    c.oval(tx-1,ty-1,d(2,4),3,self.b,self.h)
            self.desc=['animated thornwood','forked branches']
        else:
            if self.limbs:self.lower(x,y+2,'legs')
            else:self.lower(x,y+2,self.pick(('tendrils','melt','swirl')))
            for side in (-1,1):
                self.tent(x+side,y,side,d(2,6))
            if self.f=='bad_coins':
                w=d(3,5)
                c.oval(x-w,y-4,2*w+1,9,self.b,self.s)
                c.oval(x-w+1,y-3,2*w-1,7,self.b,self.h)
                c.line(x,y-2,x,y+2,'X')
                c.dot(x-1,y-1,'H')
                c.dot(x+1,y+1,'X')
                self.desc=['possessed coin','raised rim and stamped bar']
                if self.fiend:self.horns(x,y-3)
            elif self.has('fries'):
                for i in range(-2,3):c.line(x+i,y,x+i*2,d(1,5),'X' if i%2 else 'H')
                c.box(x-3,y,7,5,self.b)
                c.line(x-3,y,x+3,y,self.h)
                self.desc=['haunted carton of fries']
            else:
                c.oval(x-w,y-3,2*w+1,d(6,8),self.b,self.s)
                c.path(self.h,x-w+1,y,x-w+1,y-1,x,y-2)
                if self.has('vampkin|pumpkin'):
                    c.line(x,y-3,x+2,y-5,'F')
                if self.has('steak|bone|kebab'):
                    c.oval(x,y-3,3,3,'O','N')
                    c.line(x+1,y-2,x+3,y-4,'O')
                self.desc=['cursed morsel','crooked appendages']
        if self.head:
            if self.eyes:
                for side in (-1,1):
                    c.dot(x+side,y,self.iris)
                    c.dot(x+side*2,y-1,'A')
            c.line(x-1,y+2,x+1,y+2,'A')
            c.dot(x-1,y+2,'O')
    def animal(self):
        c,d=self.c,self.d
        x=8;y=d(7,10)
        dragon=self.has('dragon|drakeling')
        bird=self.has('raven|chicken|bird|cockatrice')
        bug=self.has('spider|ant |bee|beetle|scorpion|ankheg|improach|chasme')
        bat=self.has(r'\bbat |chiropteran')
        length=3 if bug else d(3,4)
        if dragon or bird or self.fly or bat:
            for side in (-1,1):self.wing(x+side,y-1,side)
        if not bat and not bird and (not bug or self.has('scorpion|bee')):
            self.curl(x+2,y,1,bug or dragon)
        if not self.has('blob') and self.limbs:
            for side in (-1,1):
                for k in range(3 if bug else 2):
                    xx=x+side*(1+k)
                    end=xx+d(-2,2)
                    if bug:
                        c.path(self.b,xx,y,xx+side*3,y+d(-2,1),end+side*2,d(11,14))
                    else:
                        c.path(self.s if k else self.b,xx,y,xx-1,y+2,end,d(12,14))
                        c.dot(xx-1,y+2,'O')
        c.oval(x-length,y-2,2*length+1,5,self.b,self.s)
        c.line(x-1,y-2,x+2,y-2,self.h)
        for dx in (0,2):
            c.line(x+dx,y-1,x+dx+1,y+1,'O' if self.undead else self.h)
        self.desc=['skeletal beast' if self.undead else 'infernal beast']
        if self.head:
            hx,hy=(7,y-2) if bat or bug else (4,y-d(0,2))
            if dragon or self.has('horse|unicorn|centaur'):hy=y-d(2,4)
            c.line(x-2,y,hx,hy,self.b)
            if dragon or self.has('unicorn'):self.horns(hx,hy-1)
            if bug:
                c.path(self.h,hx-1,hy,hx-3,hy-2,hx-3,hy-3)
                c.path(self.h,hx+1,hy,hx+2,hy-2,hx+2,hy-3)
                self.desc.append('arthropod legs')
            if bat or self.has('cat|fox|dog|monkey|hound|lion|jackal|horse|unicorn'):
                c.line(hx-2,hy,hx-2,hy-3,self.b)
                c.line(hx+1,hy,hx+1,hy-3,self.b)
            if bird:
                self.motif(hx-3,hy-1,'..ZXY/.!AXY/HHXYY')
                self.desc.append('hooked beak')
            elif dragon or self.has('dog|horse|fox|unicorn|lizard|jackal|hound'):
                self.motif(hx-3,hy-1,'..ZZXY/.!AXXY/XXXYYY/OAO...')
                self.desc.append('fanged muzzle')
            else:self.motif(hx-2,hy-1,'.ZXX./X!A!Y/.OAO.')
            if self.has('centaur'):
                c.oval(3,y-5,4,5,self.b,self.s)
                self.motif(2,y-7,'.ZZX./A!X!Y/.OAO.')
        if self.has('blob'):self.desc=['gelatinous corpse']
        if self.has('gecko|lizard|rodent|mole|spider|ant |bee|beetle|turtle'):
            if self.has('turtle'):
                c.oval(5,y-4,8,6,self.b,self.s)
                c.path(self.h,6,y,7,y-3,10,y-3,11,y)
            if self.has('bee'):
                c.line(x+1,y-1,x+2,y+1,'H');c.line(x+3,y-1,x+3,y+1,'H')
                c.oval(7,y-5,3,4,'P','Z')
                c.oval(10,y-5,3,4,'P','Z')
            if self.has('gecko|lizard'):
                c.path(self.h,x+2,y,x+5,y+1,14,13)
            if self.has('spider|ant |beetle'):
                for side in (-1,1):c.path(self.b,x+side,y,x+side*5,y-4,x+side*6,y-3)
    def swarm(self):
        c,d=self.c,self.d
        # Offset a lead creature from two slower, smaller pursuers.
        group='shambling mob' if self.undead else 'flock of sprites'
        if self.has('lemure'):group='huddle of crawling imps'
        positions=[(d(3,5),d(3,5)),(d(10,12),d(4,6)),(d(6,9),d(10,12))]
        for i,(x,y) in enumerate(positions):
            if self.undead or self.has('lemure'):
                self.motif(x-2,y-1,'.ZX../.A!Y./ZXYYY/.Y.X.')
                c.line(x-2,y+2,x-d(2,4),y,self.h)
            else:
                c.path(self.h,x-2,y+1,x-3,y-1,x,y+1,x+3,y-2,x+2,y)
                self.motif(x-1,y-1,'X.X/X!X/.Y.')
            c.dot(x,y+2,self.s)
        self.desc=[group,'three silhouettes in staggered formation']
    def emblem(self):
        c,d=self.c,self.d
        x,y=self.cx,self.cy
        if self.has('organ|maw'):
            c.oval(x-5,y-4,11,9,self.b,self.s)
            c.oval(x-4,y-3,9,7,'A',self.h)
            for dx in (-2,0,2):
                c.line(x+dx,y-2,x+dx,y-1,'O')
                c.dot(x+dx,y+2,'N')
            c.path('D',x,y+1,x+1,y+2,x+3,y+4,x+4,y+3)
            self.desc=['floating maw','encircling fangs and forked tongue']
        elif self.has('scythe|morph weapon'):
            side=self.aim
            c.line(x-3*side,14,x+2*side,2,'K')
            c.line(x-2*side,13,x+3*side,2,self.b)
            c.path('P',x+4*side,3,x+side,2,x-3*side,3,x-5*side,6)
            c.path('Z',x+3*side,2,x+side,1,x-3*side,2,x-5*side,5)
            c.line(x-4*side,4,x-3*side,4,self.b)
            c.dot(x+side,4,self.iris)
            if self.has('blood-smeared'):
                c.path('D',x-3*side,3,x-4*side,4,x-4*side,8)
                c.line(x-2*side,3,x-2*side,6,'Y')
                c.dot(x-1*side,4,'D')
            if self.has('morph'):
                c.path(self.b,x,8,x-3*side,8,x-5*side,10,x-4*side,11)
                c.path(self.h,x,8,x+4*side,7,x+5*side,6)
            self.desc=['animated weapon','curved blade on a tilted haft']
        elif self.has('boulder'):
            w=d(4,5);x=7
            c.oval(x-w,3,w*2+1,10,self.b,self.s)
            c.path(self.h,x-w+1,7,x-w+2,5,x,4,x+2,4)
            c.path('R',x+2,4,x,6,x+2,7,x+1,10)
            self.motif(x-3,7,'A!XA!A/.YAXY./.OAOY.')
            self.desc=['animated boulder','fractured stone brow']
        elif self.has('portal|cube|block'):
            c.box(x-4,y-4,9,9,self.b)
            c.line(x-4,y-4,x+4,y-4,self.h)
            c.line(x-4,y-4,x-4,y+4,self.h)
            c.line(x+4,y-4,x+4,y+4,self.s)
            c.line(x-4,y+4,x+4,y+4,self.s)
            self.motif(x-3,y-1,'AX!A!XA/.YYYXY./.OOAOO.')
            self.desc=['a watchful cube','lit corner']
        else:
            c.oval(x-4,y-4,9,9,self.b,self.s)
            c.oval(x-3,y-2,7,5,'N',self.h)
            c.oval(x-1,y-2,3,5,self.iris)
            c.line(x,y-1,x,y+1,'A')
            c.dot(x-1,y-1,'Z')
            self.desc=['floating eye','constricted pupil']
        if not self.has('scythe|morph weapon'):
            for side in (-1,1):
                if self.has('boulder'):
                    foot=x+side*d(2,4)
                    c.line(foot,10,foot+side,d(12,14),self.s)
                else:
                    self.tent(x+side*3,y+1,side,d(2,4))
    def draw(self):
        if self.has('ufo'):self.saucer()
        elif self.has('swarm|plague horde|reanimated horde'):self.swarm()
        elif self.has('eye druj|silver iris|floating pit organ|gehennan maw|rage scythe|blood-smeared scythe|morph weapon|boulder|borrowing cube|block demon'):self.emblem()
        elif self.has(VEHICLE+'|quark|42|iced? cube|iceblock|ice ball|charged ice|in the ice|lucky colorator|coffin|socks|printer|news daemon|bulletin|bsod|diskwipe|formatting|bricking|ftp |virus |crypto |ping |nntp |del |fetch |cron |signal |bind |maildemon|switchsquad|ampersand|hand druj|crawling claw'):self.object()
        elif self.has('skull') and not self.has('beast'):self.skull()
        elif (self.f in ('bad_food','bad_coins') and not self.has('cadaver|red devil fan|flamer')) or self.has('potato|kebab|ice ball|larva|floating pit organ|maw'):self.edible()
        elif self.has(ANIMAL+'|radspider|beetle|scorpion|ankheg|improach|chasme') and not self.has('half-dragon|dragon awgwa|horsem[a]n'):self.animal()
        else:self.person()
        return self.finish()

def draw(m,attempt=0):
    return Plate(m,attempt).draw()
