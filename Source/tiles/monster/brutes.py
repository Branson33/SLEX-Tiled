"""The armory, the beat and the workshop. Original SLEX 16 px plates.

The blocking order follows the depth of the pose. Each hand's tool pivots
from its grip. Front and back legs load differently, and the shoulder line
also changes with the step. All coordinates are native pixels.
"""
from .paws import Canvas, colors, rng, TONES
import re

# Local palette: body, shade, rim, skin, skin shadow, hair, eye,
# tusk or bone, and metal. Each row is a deliberate 1px stencil.
FACES={
 'giant':[
  '.hhhh./hfffsh/fefesh/ffsssh/.hhhh./..hh..',
  '.hhhh/hfffs/fefsh/ffsah/.shh.',
  '.hhh./hfffh/feefs/ffsfs/.aha./.hhh.',
  '..hh../.hfffh/ffefsh/ffsash/.hhhs./..hh..'],
 'ogre':[
  '..bb../.lbbbd/bbebed/.bbdbd/.tadt./..bdd.',
  '..lll../blbbbd./.bebebd/..bbdb./.tatbd./.bbdd..',
  '.lll../lbbbbd/bebebd/bbddbb/taaatt/.bbbb.'],
 'troll':[
  '...hh.h/..hbbbh/.hbelbd/lbbbd../bbtbtd./..bdd..',
  '...hh../.hlbbbh/.beebd./lbbdb../btabb../..dd...',
  '....hh./..hbbbh/.lbeebd/bbbbd../btatb../.bdd...'],
 'kop':['.ffffh/feffeh/ffsssh/.ahhs.','.fffh/fefsh/ffssh/.ahs.','.fffh/fefeh/ffffs/.sss.'],
 'person':['.hhh./hfffh/hfefs/hffs./.ss..','..hh./.hffh/hefeh/hffsh/.sss.','.hhh./ffffh/fefsh/fffsh/.ass.'],
 'tech':['.hhh./hffsh/wawsh/fefes/.sss.','.hhh./hfffh/waaws/.ffsh/.sss.'],
 'horn':['h....h/thh.ht/.bhhb./.bebd./fbebfs/afaafa/.ssds.'],
 'skull':['.ttt./tttto/aeaea/tatat/.oto.','.ttt./tttoo/aatto/tato./.oto.'],
 'bull':['t.....t/t.hhh.t/.tbbbd./hbeebbh/.bbbds./fsffss./.aasa..'],
 'cyclops':['.hhh./bllbd/btett/bbddb/.aha./.hhh.'],
 'hood':['..b../.lbb./baaad/beaed/.aad.'],
 'helmet':['.www./wooow/wwwww/eaees/.fss.'],
 'beak':['..hh./.hebb/ffbbd/.sbd.'],
}
# A broad chest may taper into a narrow waist, or spread into a round gut.
BLOCK={
 'giant': [(8,8,6,5,5),(7,9,7,6,5),(9,8,7,6,5),(8,7,6,5,6)],
 'troll': [(5,7,6,4,4),(5,6,5,4,4),(6,7,5,4,4),(4,6,5,4,3)],
 'ogre': [(6,7,8,9,8),(5,7,8,8,7),(7,7,9,9,7),(6,6,7,8,6)],
 'kop': [(5,6,5,5,6),(6,5,5,4,6),(6,6,5,5,5),(5,5,5,4,5)],
 'person': [(5,6,5,4,6),(4,5,5,4,5),(5,5,5,4,5),(4,4,4,4,6)],
 'tech': [(5,6,5,5,5),(5,5,4,4,6),(4,5,5,4,5),(5,6,5,5,6)]}
# Bend, front and rear foot offsets and changing load on each boot.
STEPS=[(0,-2,2,0,0),(0,-3,3,0,-1),(-1,-4,2,0,0),(1,-1,3,0,0),
       (0,-2,4,-1,0),(-1,-3,3,0,-2),(1,-3,2,-1,0),(1,-4,2,0,-1),
       (-1,-2,2,-1,0),(0,-1,2,0,-2),(0,-2,3,0,0),(0,-4,4,0,0)]
TOOLS=[
 ('shears','barber|haircutter|shearing'),
 ('flask','chem|scientist|genetic|alchemist|laborat|labcoat|experiment'),
 ('lens','detective|inspector|kriminologist|searcher'),
 ('radio','radio '),('torch','torchbearer|incinerator|burner'),
 ('paddle','racquet|tennis'),('bow','bow|archer'),
 ('rifle','gun|rifle|sniper|laser|antitank|bulletator|metalshooter|shottiant|shotty|shooter|armed kop|antimatter|rocketeer'),
 ('axe','axman|axe|berserk|kleever|axeman|slashing'),
 ('blade','sword|knight|bladewitch|slash |stab|cutter|fighter|warrior|dagger'),
 ('spear','spear|lancer|pointstick|polearm|joust|yardstick|walking giant'),
 ('club','club|bludgeon|smash|pounder|crusher|smash|hammer'),
 ('bolt','taser|rayer|sci giant|quantum|magici|zap|electr'),
 ('wand','spell|shaman|caster|mage|witch|magic|staff|wizard|sage|priest|clair|cleric|psychic|abbot|prior|sachem|hag|lich'),
 ('pick','miner|drill|dig |powerdig|dismantler'),('sling','slinger'),
 ('boulder','thrower|boulder|atlas|stoner giant|baller|wall giant'),
 ('bag','thief|robber|thiev|beggar|bartender|shop|seller|porter|camper'),
 ('book','teacher|professor|mathematician|pupil|scientist|reporter|employee|juror|news|advice'),
 ('claw','grab|triclaw|hug|judoka|fist|punch|boxer|karate|ambush|flayer')]
GEAR=[('rifle','RIFLE|GUN|PISTOL|BLASTER|SHELL|LAUNCHER|BULLET'),('axe','AXE|BARDICHE'),('wand','STAFF|WAN_|ROD'),
 ('bow','BOW|ARROW'),('blade','SWORD|BLADE|DAGGER'),('spear','SPEAR|LANCE|GLAIVE|TRIDENT|RANSEUR'),
 ('club','MALLET|HAMMER|CLUB|CUDGEL'),('boulder','BOULDER'),('sling','SLING')]
ELEMENTS=[
 ('fire|flam|lava|volcan|burn|infer|hot |hell|magma','AD_FIRE AD_BURN','CH','embers'),
 ('ice|frost|cold|cool |snow|hail|blizzard|freez|icy','AD_COLD AD_FRZE','BZ','rime'),
 ('shock|lightning|thunder|storm|electr','AD_ELEC','HN','arcs'),
 ('noxious|acid|poison|toxi|atomic|nuclear|plague|putref|radioactive|sick','AD_ACID AD_DRST','GH','venom'),
 ('aqua|water|sea |bay |river|wave|swim|bubble|splash|drown|flood|spill','AD_WATR AD_RUST','VW','ripples'),
 ('mist|fog|dust|smoke|cloud|air |steam|spirit|spectral|nebulous','AD_FOG','PZ','mist'),
 ('night|shadow|death|dark|nether|oblivion|dread|chaos','AD_DRLI AD_DETH','ST','shadows'),
 ('tree|wood|leaf|forest|swamp|timber|grass','AD_SLIM','FG','leaves'),
 ('stone|petro|rock|granite|flint|earth|iceblock|steel|mountain|metal','AD_STON AD_GOLD','PQ','facets')]

def match(seq,s):
    return next((v for v,rx in seq if re.search(rx,s)),None)
def cap(n,a,b):return max(a,min(n,b))

class Plate:
    def __init__(self,m,attempt):
        self.m=m;self.f=m['family'];self.r=r=rng(m,attempt)
        self.c=Canvas()
        self.shape=m['form']['shape']
        self.flags=u=set(m['flags'])
        self.n=n=m['name'].casefold() if 'M5_JONADAB' not in u else ''
        self.gear=' '.join(m['gear'])
        self.a={a for a,d,_,_ in m['attacks']}
        self.dam={d for a,d,_,_ in m['attacks']}
        self.size=m['size']
        self.dead='M2_UNDEAD' in u or bool(re.search('skeleton|skelett|undead|zomb|lich|spectral',n))
        self.devil='M2_DEMON' in u or 'succubus' in n or 'demon' in n
        self.vamp='vampire' in n or 'M2_VAMPIRE' in u
        self.spirit='spectral' in n or 'M1_UNSOLID' in u
        self.fly='M1_FLY' in u or 'airborne' in n
        self.b,self.s,self.h,self.ac=colors(m)
        # Keep the black coat black, using charcoal folds at the keyline.
        if self.b=='A':self.b,self.s,self.h,self.ac='R','A','Q','P'
        if self.b=='R':self.h='P'
        if self.b=='J':self.h='X'
        if self.b=='F':self.h='G'
        self.notes=[]
        self.role=role={'quantmech':'tech'}.get(self.f,self.f)
        if self.shape in ('human','cleric') or re.search(r'\b(girl|woman|aunt|mom|girlfriend|sister|gentleman|hussy|momma|lady in|barber|haircutter|teacher|nerd|soldier|merc|chemist|advertiser|gentleman|agent|cop|guard|scientist|reporter|witch|adventurer|engineer|alien|professor|mercenary|thief|fighter|knight|warrior|robber|judoka|noble|impostor|femmy|femme|freemason|archer|gang|queen of|ninja|mad |redditor|police officer)\b',n):
            if not re.search('troll|ogre|giant|minotaur|olog|cyclop',n):
                self.role='tech' if re.search('scientist|engineer|chemist|nerd',n) else 'person'
        self.big=self.role in ('giant','ogre','troll')
        self.bull=(self.role!='person' and self.shape in ('bovine','minotaur')) or bool(re.search('taur|bovine|goristro|cow hill|asterios|maulotaur|minotard',n))
        self.titan='titan' in n
        self.royal=bool(re.search(r'\b(?:king|queen|overlord|prince|princess|ruler|deepking|emperor|chief|kchief|chieftain|chieftan|warchief|matron|master of)\b',n)) or ('M2_PRINCE' in u and self.role!='kop' and not self.bull)
        self.multi=3 if re.search('three.head|hydra',n) else 2 if re.search('ettin|two.head|double-minded',n) else 1
        self.many=bool(re.search('four.arm|many arm|hundred hand|hecatonch|gug giant',n))
        self.armored=bool(re.search('ARMOR|MAIL|HELM|SHIELD',self.gear) or re.search('bulletproof|soldier|armor|merc|military|olog|siege|metal|steel|battle|knight|guard|juggernaut',n))
        self.skin,self.dusk=('O','Q') if self.dead or self.vamp else (self.b,self.s) if self.big else r.choice([('L','K'),('L','J'),('O','L'),('K','J')])
        self.hair=r.choice('ARJJK') if self.skin not in 'AJ' else r.choice('ROK')
        if any(z in n for z in ('blond','golden')):self.hair='X'
        self.eye=('D' if self.vamp or self.devil else 'A') if not self.dead else r.choice('HDG')
        if self.skin in 'AREJSY' and self.eye=='A':self.eye='N' if self.b=='J' else 'H'
        self.weapon=self.choose_tool()
        self.accent='X' if self.b!='X' else 'H'
        self.elem=next((e for e in ELEMENTS if re.search(e[0],n)),None)
        if not self.elem:self.elem=next((e for e in ELEMENTS if set(e[1].split())&self.dam),None)
        self.tone=self.elem[2] if self.elem else self.b+self.h
        if 'M1_NOEYES' in self.flags:self.eye=self.dusk
        if self.role=='kop' and self.b=='N':self.s='P'
        self.inks={'b':self.b,'d':self.s,'l':self.h,'f':self.skin,'s':self.dusk,'h':self.hair,'e':self.eye,
                   'o':'Q','t':'O','a':'A','w':'Z','g':self.accent,'p':'P','k':'K','j':'J','n':'N','r':'D','v':'V'}
    def choose_tool(self):
        u,n,r=self.flags,self.n,self.r
        if u&{'M1_NOLIMBS','M1_NOHANDS'}:return None
        if n=='atlas':return 'world'
        if 'M1_NEEDPICK' in u and 'M1_TUNNEL' in u:return 'pick'
        tool=match(TOOLS,n) or match(GEAR,self.gear)
        if tool:return tool
        if self.role=='kop':return r.choice(['baton','baton','book','baton','shield','blade','radio','baton'])
        if self.role=='tech':return r.choice(['wrench','wrench','wrench','wrench','flask','bolt','ring'])
        if 'AT_MAGC' in self.a and 'AT_WEAP' not in self.a:return 'wand'
        if self.bull:return r.choice(['axe','axe','spear','club','claw'])
        if 'AT_WEAP' not in self.a:
            if 'AT_TENT' in self.a:return 'lash'
            if 'AT_KICK' in self.a:return 'fist'
            return 'claw'
        if 'M2_ROCKTHROW' in u and r.random()<.47:return 'boulder'
        if self.role=='troll':return r.choice(['claw','claw','claw','blade','spear','club','axe'])
        if self.role=='ogre':return r.choice(['club','club','axe','club','blade','spear','club'])
        return r.choice(['spear','axe','club','blade','claw','club','blade'])
    def stamp(self,x,y,pattern):
        for v,row in enumerate(pattern.split('/')):
            for w,sym in enumerate(row):
                if sym!='.':self.c.dot(x+w,y+v,self.inks[sym])
    def wing(self,x,y,t):
        c=self.c;r=self.r
        span=r.randint(4,7);height=r.randint(3,6)
        tip=cap(x+t*span,1,14);top=cap(y-height,1,8)
        shade,lit=('Y','D') if self.devil else ('P','Z') if self.titan else (self.s,self.h)
        for i in range(3):
            start=cap(tip-i*t,1,14)
            c.path(shade,x,y+2,start,top+2*i+1,start-t,top+2*i+3)
            c.line(start,top+2*i,x,y+1,lit if i==0 or self.titan else self.b)
        if self.devil:c.path('O',tip,top,tip-t,top-1)
    def ring(self,x,y,span,tone,flip=1):
        c=self.c; a,b=tone
        c.path(a,x-span,y+flip,x-span+2,y+flip*3,x+span-2,y-flip,x+span,y-flip*3)
        c.path(b,x-span,y+flip,x-span+2,y-flip,x+span-2,y-flip*3,x+span,y-flip*3)
    def spirit_tail(self,x,y):
        c,r=self.c,self.r
        drift=r.choice([-1,1]);end=cap(x+drift*r.randint(3,7),1,14)
        for i in range(3):
            c.path((self.s,self.b,self.h)[i],x+i-1,y,x+i-drift*2,12,end,14,end+drift,12)
        if 'M1_AMORPHOUS' in self.flags:
            c.oval(x-4,10,r.randint(6,9),4,self.b)
            c.path(self.h,x-3,12,x-1,11,x+1,11)
    def finish(self):
        self.c.outline()
        return self.c.tile(),'. '.join(self.notes)+'.'
    def tool(self,x,y):
        c,r,w=self.c,self.r,self.weapon
        dx=r.choice([-2,-1,0,0,1,2])
        tx=cap(x+dx,2,3 if self.big else 4);ty=max(2,y-r.randint(4,7))
        if w in ('blade','spear','club','baton','wand','torch','axe','pick','wrench','ring','shears','lens','sling','paddle'):
            shaft='J' if w in ('club','wand','torch','spear','sling') else 'P' if w not in ('baton','blade') else 'R'
            if w=='baton':ty=max(2,ty+r.randrange(3))
            c.line(x,y+1,tx,ty,shaft)
            if w=='blade':
                c.line(x-1,y-1,x+1,y-1,'X')
                c.line(x,y-2,tx,ty,'P')
                c.line(x-1,y-2,tx-1,ty,'Z')
                c.dot(tx,ty-1,'N')
            elif w=='spear':
                c.stamp(tx-1,ty-1,'.Z./ZPP/.P.')
                if r.randrange(2):c.line(tx+1,ty+1,tx+2,ty+2,self.ac)
            elif w=='club':
                c.oval(tx-1,ty-1,r.choice([3,3,4]),4,'K')
                c.path('J',tx+1,ty-1,tx+1,ty+1,tx,ty+2)
                c.line(tx-1,ty,tx,ty-1,'X')
                if self.dead:c.stamp(tx-1,ty-1,'O.O/OOO/.Q.')
            elif w=='baton':
                c.line(tx-1,ty,tx,ty,'A');c.line(tx,ty+1,tx,ty+2,'P')
                if r.randrange(3)==0:c.line(x-1,y-2,x+1,y-2,'Q')
            elif w=='axe':
                c.stamp(tx-2,ty-1,r.choice(['Z..PP/ZPQQP/Z..PP','Z..P./NPPPP/Z..P.','ZZZ./ZPPP/ZPP./Q...']))
            elif w=='pick':c.stamp(tx-2,ty-1,'.ZZP./P.P.P')
            elif w=='wrench':
                c.stamp(tx-1,ty-1,r.choice(['Z.P/ZPP/.P.','ZZ./P../ZPP','P.Z/PZZ/.P.']))
            elif w=='sling':
                c.path('J',tx-1,ty,tx,ty+2,tx+1,ty)
                c.dot(tx,ty,'Q')
            elif w=='shears':c.stamp(tx-1,ty-1,'Z..P/Z.P./.P../P.P.')
            elif w=='torch':
                c.stamp(tx-1,ty-2,'.D./.CD/DHC/CHC/.J.')
            elif w=='paddle':
                c.oval(tx-1,ty-1,4,4,'D','O')
            else:
                c.oval(tx-1,ty-1,4,4,'B' if w!='wand' else self.tone[0],'Q' if w=='lens' else 'X')
                c.dot(tx,ty,'N')
        elif w=='flask':
            c.line(x-1,y,x-1,y-1,'P')
            c.stamp(1,y-5,'.Z./.P./.Z./ZGP/WGP/.P.')
        elif w in ('boulder','world'):
            sz=5 if w=='world' else r.choice([3,4,4,5])
            c.oval(x-sz//2,y-sz,sz,sz,'B' if w=='world' else 'Q','P' if w=='world' else 'R')
            c.path('G' if w=='world' else 'O',x-1,y-2,x-1,y-3,x,y-3)
            if sz>4:c.dot(x+1,y-2,'G' if w=='world' else 'P')
        elif w in ('bag','book','shield','radio'):
            self.stamp(x-1,y-3,{'bag':'.jj./.g../kkkj/kgkj/jjjj',
                'book':'bbbb/bnno/bddd/bnno/bddd','shield':'pwwpp/pbbbp/pbgbp/.pbp./..p..',
                'radio':'a../app/apg/aaa/apa'}[w])
        elif w=='rifle':
            c.path('R',x+2,y+1,x,y-1,1,y-3,1,y-5)
            c.line(x,y-1,2,y-4,'P');c.dot(1,y-5,'O')
            c.line(2,y-3,1,y-2,'R')
        elif w=='bolt':
            c.path(self.tone[1],x,y-1,2,y-3,4,y-3,1,ty);c.dot(1,ty,'N')
        elif w=='lash':c.path(self.b,x,y,1,y+3,2,13,4,12)
        elif w=='bow':
            c.path('J',x+1,y-4,x-1,y-1,x-1,y+1,x+1,y+4)
            c.line(x+1,y-3,x+1,y+3,'O');c.line(x+2,y,0,y,'P')
        if w:self.notes.append({'world':'Globe held aloft','bag':'Drawstring pouch','claw':'Hooked fingertips',
          'wand':'Stone-set staff','ring':'Orbit probe','bolt':'Charged arc','book':'Open folio',
          'lens':'Magnifying glass','radio':'Long-antenna radio'}.get(w,w.capitalize()))
    def legs(self,x,y):
        r,c=self.r,self.c
        if self.spirit or self.flags&{'M1_NOLIMBS','M1_SLITHY'}:
            self.spirit_tail(x,y)
            return
        lean,front,rear,up,back=r.choice(STEPS)
        if 'AT_KICK' in self.a and r.randrange(3)==0:front,up=-5,-3
        if self.fly or self.m['speed']>=18:
            back-=1
            if not up and self.fly:up=-1
        if self.size<=1:
            front=max(front,-3);rear=min(rear,3)
        for sign,delta,rise in [(1,rear,back),(-1,front,up)]:
            bx=x+sign
            ex=cap(x+delta,2,13);ey=max(12,14+rise)
            kx=cap(round((bx+ex)/2)+lean-r.randrange(2),2,13)
            ky=max(y,ey-2)
            clr=('O' if self.dead else self.s if sign==1 else self.b)
            shoe='R' if self.role in ('tech','kop') or self.armored else self.s
            if re.search('BOOT|SNEAKER|PUMP',self.gear):shoe='K'
            c.path(clr,bx,y-1,kx,ky,ex,ey-1)
            if not self.dead:
                c.path(self.s,bx+1,y,kx+1,ky,ex+1,ey)
                if self.big and self.size>1:c.path(self.b,bx-1,y,kx-1,ky,ex-1,ey-1)
            c.line(ex-1,ey,ex+1,ey,shoe)
            c.dot(ex-1,ey-1,'P' if self.armored else self.h)
            if self.size>=4 or self.bull:
                c.dot(ex-2,ey,shoe);c.dot(ex-1,ey-1,self.b)
    def arm(self,x,y,t):
        c,r=self.c,self.r
        slouch=self.role=='troll'
        sx=x+(3 if self.big else 2)*t
        if 'M1_NOLIMBS' in self.flags:return
        if self.many:
            c.path(self.s,sx,y, x+4*t,y-2,x+6*t,y-4)
            c.path(self.b,sx,y+1,x+5*t,y+1,x+6*t,y-1)
        ex,ey=cap(x+t*r.choice((4,5,5,6)),2,13),y+r.choice([1,2,3])
        if t==-1:
            gx=r.choice((2,2,3,3));gy=r.randint(7,11)
            if self.weapon in ('world','boulder'):gy=r.randint(5,9)
            if self.weapon in ('claw',None) and slouch:gy=r.randint(9,13)
        else:
            gx=cap(x+t*r.choice([3,4,5,6,6]),3,14)
            gy=r.randint(8 if slouch else 5,13 if slouch else 12)
        if t==1 and 'AT_HUGS' in self.a:gy-=1
        if 'M1_NOHANDS' in self.flags:
            c.path(self.b,sx,y,ex,ey,gx,gy)
            c.path(self.s,sx,y+1,ex,ey+1,gx-t,gy+1)
            return
        c.path(self.s,sx,y+1,ex,ey+1,gx,gy+1)
        c.path('Q' if self.dead else self.b,sx,y,ex,ey,gx,gy)
        c.path('O' if self.dead else self.h,sx,y-1,ex,ey-1)
        if self.armored:c.stamp(sx-1,y-1,'ZQP/QPR')
        if t==-1:self.tool(gx,gy)
        elif 'SHIELD' in self.gear or 'bulletproof' in self.n:
            self.stamp(gx-2,gy-2,'pwwpp/pbbbp/pbgbp/.pbp./..p..')
            return
        elif self.weapon=='blade' and 'twoweapon' in self.n:c.line(gx,gy,14,gy-4,'Z')
        c.box(gx-1,gy,2,2,self.dusk)
        c.line(gx-1,gy,gx,gy,self.skin if self.skin!=self.s else self.h)
        if (t==-1 and self.weapon=='claw') or (t==1 and ('AT_CLAW' in self.a or slouch)):
            c.dot(gx-1,gy+2,'O');c.dot(gx+1,gy+1,'O')
    def coat(self,x,y):
        c,r,n=self.c,self.r,self.n
        shape=r.choice(BLOCK[self.role])
        left,right=x,x
        for j,width in enumerate(shape):
            if self.size<=1:width=max(4,width-2)
            if self.size>=4 and j<3:width+=1
            center=x+(int(j>1) if self.role=='troll' else 0)
            left=center-width//2;right=left+width-1
            c.line(left,y+j,right,y+j,self.b)
            c.dot(left,y+j,self.h);c.dot(right,y+j,self.s)
            if j>=2 and width>=7:c.dot(right-1,y+j,self.s)
        if self.role=='ogre':
            c.path(self.h,x-2,y+1,x-3,y+2,x-2,y+3);c.dot(x+1,y+3,self.s)
        if self.role=='giant':
            c.line(x-3,y,x+2,y+3,'J' if self.b!='J' else 'Q')
            c.dot(x-1,y+1,'X')
        if self.role=='kop':
            c.line(x,y,x,y+2,'R')
            c.dot(x+1,y+1,'H');c.dot(x+1,y+2,'X');c.dot(x,y+2,'O')
            c.line(left,y+4,right,y+4,self.b)
        if self.role=='tech':
            c.box(x-1,y+1,3,4,self.s)
            c.path(self.h,x-2,y,x,y+2,x+1,y+1)
            c.line(x-1,y+2,x+1,y+2,'K')
        if self.role=='person':
            c.line(x+1,y,x-1,y+3,self.s)
        if self.role=='troll':
            c.line(x+1,y+2,x+2,y+4,self.s)
            c.line(x-1,y+3,x-2,y+5,self.h)
        if self.dead:
            for j in (1,3):
                c.line(x-1,y+j,x+1,y+j,'O')
            c.line(x,y+1,x,y+3,'Q')
        elif self.armored:
            c.path('Q',x-2,y+1,x,y+2,x+2,y+1)
        belt=y+(4 if self.role=='ogre' else 3)
        c.line(left,belt,right,belt,'J' if self.b!='J' else 'R')
        c.dot(x,belt,'X')
        if self.role=='tech':c.dot(x+2,belt,'Z')
        if self.role in ('giant','ogre'):
            c.line(x-1,belt+1,x+1,belt+1,self.s)
            c.dot(x,belt+2,self.b)
        if self.devil:c.dot(x,belt,'D')
    def face(self,x,y):
        c,r,n=self.c,self.r,self.n
        if 'M1_NOHEAD' in self.flags:
            c.line(x-1,y,x+1,y,'A')
            self.notes.append('Open collar')
            return
        if self.multi>1:
            gap=r.choice([4,5]) if self.multi==2 else 4
            for i in range(self.multi):
                xx=x-2+gap*i-(self.multi-1)*gap//2
                yy=y-4+(i%2)*r.choice([0,1])
                self.stamp(xx,yy,'.tt./aeae/otto/.oo.' if self.dead else '.hh./efef/ffss/.aa.')
                if i:
                    c.line(xx-1,yy+1,xx-1,yy+3,'A')
                if 'M1_NOEYES' not in self.flags:
                    c.dot(xx,yy+1,'N' if self.b in 'JASREY' else 'A')
                    c.dot(xx+2,yy+1,'N' if self.b in 'JASREY' else 'A')
                c.line(xx+2,yy+3,x,y,self.s)
            self.notes.append(('Twin','Three')[self.multi-2]+' heads')
            return
        form=self.role
        if self.dead:form='skull'
        elif self.bull:form='bull'
        elif re.search('clops|one.eyed',n):form='cyclops'
        elif self.shape=='parrot':form='beak'
        elif re.search('thief|robber|ninja|thieving|bandit',n):form='hood'
        elif self.armored and self.role!='kop' and not self.royal and r.choice((True,False)):
            form='helmet'
        elif self.devil and self.role!='kop':form='horn'
        style=r.choice(FACES[form])
        w=max(map(len,style.split('/')))
        left=cap(x-w//2-(1 if self.role=='troll' else 0),1,15-w)
        bottom=y+(2 if form in ('ogre','bull','troll') else 1)
        top=max(1,bottom-style.count('/'))
        self.stamp(left,top,style)
        if form=='bull':
            if r.randrange(2):c.line(left+6,top,left+7,top-1,'O')
            self.notes.append('Spreading horns and a broad muzzle')
        if form=='cyclops':self.notes.append('Single central eye')
        if form in ('giant','troll','ogre','bull') and 'M1_NOEYES' not in self.flags:
            # A one-pixel catchlight on the brow keeps dark faces readable.
            if self.b in 'AJYESR':c.dot(left+w-2,top+1,self.h)
            if form=='ogre':
                c.dot(left+1,top+4,'N')
                c.dot(left+w-2,top+4,'O')
        if self.royal and not self.bull:
            c.stamp(x-2,max(0,top-1),'X.H.X/XXHXX')
            self.notes.append('Stepped gold circlet')
        elif self.role=='kop':
            yy=max(1,top-1)
            rank=next((i for i,s in enumerate(('sergeant','lieutenant','kaptain','kommissioner','kchief','katcher','kriminologist','keelhauler','kleever'),1) if s in n),0)
            if re.search('detective|inspector',n):
                c.stamp(x-4,yy-1,'..JJJJ./..KJJK./JJJJJJJ')
                self.notes.append('Low-brimmed hat')
            elif re.search('bobb|bobb|policeman|warder',n):
                self.stamp(x-3,yy-1,'..bgd./.bbbbd/aaaaaa')
                self.notes.append('Domed police helmet')
            else:
                ww=r.choice((5,6,6,7))
                c.line(x-ww//2,yy,x+ww//2,yy,self.b)
                c.line(x-2,yy-1,x+2,yy-1,self.h if rank>2 else self.b)
                c.line(x-4,yy+1,x-1,yy+1,'A')
                c.dot(x,yy,self.accent);c.dot(x-1,yy,self.accent)
                self.notes.append('Gold cap insignia')
                if self.devil:c.stamp(x-3,yy-2,'O....O/.D..D.')
            if rank:
                c.line(x+2,y,x+3,y,'X')
                if rank>=3:c.dot(x-2,y+2,'H')
                if rank>=5:c.dot(x-2,y+3,'O')
            if self.vamp:c.dot(x-1,bottom,'N')
        elif self.role=='tech':
            if self.weapon=='flask' or 'mad' in n:
                c.stamp(left-1,top-1,'O.Q..O./.QQOOO.')
            elif form=='tech':
                self.stamp(x-3,top-1,'..bbb./gbbbbd')
            self.notes.append('Goggles' if form=='tech' else 'Tool belt')
        elif form=='person':
            if 'M2_FEMALE' in self.flags or re.search('girl|lady|woman|queen|female|femmy',n):
                c.path(self.hair,left+w-1,top+1,left+w,top+2,left+w,bottom,left+w+1,bottom+1)
            elif r.randrange(2):self.stamp(x-2,top-1,'.bbb./bbbd.')
        elif form in ('giant','troll','ogre'):
            if self.elem and self.elem[-1] in ('embers','rime','arcs','leaves'):
                a,z=self.tone
                for j in (-1,1,2):
                    c.line(x+j,top,x+j-r.choice([0,1]),max(0,top-r.randint(1,2)),a)
                c.dot(x+1,top,z)
            elif self.role=='troll':
                c.line(left+5,top+2,left+6,top,self.h)
            elif form=='giant' and r.randrange(2):
                c.path(self.hair,x-2,bottom-1,x,bottom+1,x+2,bottom-1)
            elif form=='ogre':
                c.dot(left-1,top+1,self.h);c.dot(left+w,top+1,self.s)
        if self.vamp and form not in ('skull','bull'):
            c.dot(x-1,bottom,'N')
        if self.role=='troll' and form=='troll':
            c.path(self.h,left+3,top+2,left+1,top+3,left,top+3)
        if self.role=='giant' and form=='giant' and self.elem and self.elem[-1]=='embers':
            c.stamp(x-1,top-1,'D.C/CCC')
        if 'M1_NOEYES' in self.flags and form=='tech':
            c.line(left,top+2,left+w-1,top+2,self.b)
    def draw_body(self):
        c,r,n=self.c,self.r,self.n
        f=self.role
        x=r.choice([7,8,8,9,9])
        y=r.choice([5,6,6,7]) if self.big else r.choice([6,6,7])
        if self.size<=1 or re.search('little|child|baby|tiny|small|stunted',n):y=r.choice([7,8,8])
        if self.royal or f=='kop' or self.bull:y=cap(y,6,7)
        lean=r.choice([-1,0,0,1,1])
        if f=='troll':lean=r.choice([-1,0,0,1])
        sx=cap(x+lean,7 if self.weapon and self.weapon!='claw' else 6,9)
        if self.dead:self.notes.append('Bone-white ribs and skull' if 'M1_NOHEAD' not in self.flags else 'Exposed ribs')
        elif self.devil:self.notes.append('Infernal variant')
        if self.fly or self.devil or 'winged' in n:
            for t in [-1,1]:self.wing(sx,y+1,t)
            self.notes.append('Swept wings')
        elif self.vamp or self.royal or self.weapon=='wand':
            dx=r.choice([4,5,6]);end=cap(x+dx,10,14)
            for j in range(3):
                c.line(sx+1+j,y,end-j,r.randint(10,13),'Y' if self.vamp else self.s)
            c.line(sx+3,y,end,10,self.h)
        if f=='troll':c.oval(sx,y-1,5,5,self.b)
        if 'AT_BREA' in self.a and 'M1_NOHEAD' not in self.flags:
            c.path(self.tone[1],sx-2,y-1,sx-4,y-2,sx-6,y-1)
        if 'AT_STNG' in self.a:
            c.path(self.b,x+1,y+3,14,y+2,14,y-1)
            c.line(14,y-1,13,y-2,'O')
        if self.elem and f!='tech':
            a,b=self.tone
            c.stamp(sx+2,y-1,'..X/.XY/XYY',a+b)
            self.notes.append('Shoulder trim suggesting '+self.elem[-1])
        self.legs(x,min(11,y+4))
        self.arm(sx,y,1)
        self.coat(sx,y)
        self.arm(sx,y,-1)
        if self.elem and self.elem[-1]=='embers':
            c.stamp(sx+3,y-3,'..D./.DC./.CHD/CHC.')
        if self.elem and self.elem[-1]=='rime':
            c.stamp(sx+3,y-3,'.Z./.NZ/BBW/PE.')
        if f=='troll':
            self.notes.insert(0,'Hunched back and trailing claws' if not self.flags&{'M1_NOLIMBS','M1_NOHANDS'} else 'Hunched back')
        elif f=='giant':self.notes.insert(0,'Broad shoulders and a crossed baldric')
        elif f=='ogre':self.notes.insert(0,'Round belly and a low belt')
        elif f=='kop':self.notes.insert(0,'Uniform coat and shield badge')
        elif f=='tech':self.notes.insert(0,'Cross-strapped workshop apron')
        else:self.notes.insert(0,'Diagonal sash')
        self.face(cap(sx+(lean if f!='troll' else -1),7 if self.weapon not in (None,'claw') else 5,9),y)
        if self.shape=='soldier' or 'talon' in n:
            c.line(sx+2,y,sx+3,y,'P')
        if 'AT_TENT' in self.a:
            c.path(self.h,sx+2,y+2,13,y+3,14,y+1,13,y)
    def jewel(self):
        # Sephiroth use a faceted open orbit and radiating lobes.
        r,c=self.r,self.c
        x=r.choice([7,8]);y=r.choice([7,8])
        for direction in [-1,1]:
            span=r.choice([5,6,7]);drop=r.choice([2,3,4,5])
            c.path(self.s,x+direction*span,y,x+direction*(span-1),y-drop+1,x+direction*2,y-drop-1)
            c.path(self.h,x+direction*span,y,x+direction*(span-1),y+drop-1,x+direction*r.randint(1,3),y+drop+1)
            w=r.choice((1,2,3))
            c.oval(x+direction*(span-1)-1,y-r.randint(0,2),w,w,self.b)
        tall=r.choice([4,5,6]);wide=r.choice([2,3,4])
        for h in range(-tall,tall+1):
            v=round(wide*(1-abs(h)/tall))
            c.line(x-v,y+h,x+v,y+h,self.b)
            c.line(x-v,y+h,x-v//2,y+h,self.h if h<1 else self.b)
            c.line(x+v//2,y+h,x+v,y+h,self.s)
        c.line(x,y-2,x,y+1,'N');c.dot(x-1,y-1,self.ac)
        c.dot(x,y+tall+1,'X')
        self.notes.append('Faceted pendant with an interrupted orbital ring')
    def machine(self):
        c,r,n=self.c,self.r,self.n
        x=r.choice([7,8]);y=r.randint(6,8)
        if 'generator' in n:
            span=cap(2+self.size,3,6)
            self.stamp(x-span,y-3,'lp/pp/pb/pb/pb/pb/pb/oa')
            self.stamp(x+span-1,y-3,'lp/pp/bp/bp/bp/bp/bp/ao')
            for j in range(-span+2,span-1):
                d=1 if j%2 else 0
                c.line(x+j,y-1-d,x+j,y+2+d,self.b if d else self.s)
                c.dot(x+j,y-1,self.h)
            c.path('P',x-span+1,y-3,x-span+2,r.randint(1,3),x+1,2,x+span,y-3)
            c.path('R',x-span,y+3,x-span-1,13,x+span,13,x+span,y+3)
            self.notes.append('Coiled generator with an arched conduit')
            return
        if 'sentry' in n or 'tank' in n:
            height=r.randint(3,6);mount=r.randint(6,9)
            c.oval(3,10,r.randint(8,12),4,'Q','A')
            c.line(4,11,11,11,self.b)
            c.box(mount-1,11-height,5,height,self.b)
            c.line(mount,11-height,mount+2,11-height,self.h)
            pitch=r.randint(2,10)
            c.line(mount+1,12-height,1,pitch,'Q')
            c.line(mount+1,11-height,1,pitch-1,'Z')
            if 'rocket' in n or 'missile' in n:
                c.box(1,pitch-2,3,3,'R');c.dot(1,pitch-1,'D')
            if 'arrow' in n:
                c.path('K',1,pitch-3,3,pitch,1,pitch+3)
            c.path('R',mount+2,11-height,mount+3,8-height,mount+4,8-height)
            c.box(mount+3,7-height,3,1,'P')
            c.dot(mount+2,12-height,'D')
            self.notes.append('Tracked carriage and a long pivoting muzzle')
            return
        if 'quark' in n or 'M1_UNSOLID' in self.flags or 'particle' in n:
            self.ring(x,y,r.randint(4,7),self.b+self.h)
            self.ring(x,y,r.randint(4,7),self.s+self.ac,-1)
            c.oval(x-2,y-2,5,5,self.b,self.s)
            c.dot(x-1,y-1,'N')
            self.notes.append('Crossed particle paths')
            return
        if 'football bat' in n:
            c.line(2,13,13,2,'J');c.line(6,10,13,3,'K');c.line(8,9,13,4,'X')
            c.oval(2,3,6,5,self.b,self.s)
            c.line(3,5,6,5,'O')
            self.notes.append('Laced ball and a tapered bat')
            return
        if 'orb' in n or 'ball' in n or 'sphere' in n or 'dome' in n:
            span=r.randint(3,6)
            c.oval(8-span,8-span,span*2,span*2,self.b,self.s)
            c.path('Z',5,6,6,5,8,5)
            self.ring(x,y,r.randint(4,7),'QZ',r.choice([-1,1]))
            self.notes.append('Orbit around a polished sphere')
            return
        # One-piece machine hull. Reflect the nature of its attacks at the prow.
        w=r.randint(5,9);h=r.randint(5,9)
        left=x-w//2;top=y-h//2
        c.box(left,top,w,h,self.s);c.box(left,top,w-1,h-1,self.b)
        c.line(left+1,top,x+2,top,self.h)
        c.box(left+1,top+2,w-2,2,'A')
        if 'M1_NOEYES' not in self.flags:c.dot(left+2,top+2,'D')
        for j in range(left+1,left+w-1,2):c.dot(j,top+h-2,'P')
        for t in (-1,1):
            reach=r.randint(4,6)
            c.path('P',x+2*t,y,x+t*reach,y-1,x+t*reach,r.randint(2,6))
            c.box(x+t*reach-1,y+r.choice([0,1,2]),2,3,self.s)
            c.box(x+t*(w//2-1)-1,top+h-1,3,r.randint(1,3),'R')
        c.path(self.h,x,top,x+1,top-2,x+2,top-2)
        if self.dead:c.stamp(x-1,y,'O.O/.Q.')
        if self.devil:c.stamp(x-2,top-2,'D...D/.C.C.')
        self.notes.append('Riveted hull, intake grille and bent conduits')
    def oddity(self):
        c,n,r=self.c,self.n,self.r
        if self.shape=='sephirah':self.jewel();return True
        if 'octothorpe' in n:
            off=2 if 'real' in n else -1
            for x in (5,10):
                for k in [0,1]:c.line(x+k,2,x+k-off,13,self.b if k else self.h)
            for y in (5,10):
                c.box(2,y,12,2,self.b);c.line(2,y,13,y,self.s)
            self.notes.append('Double crossbars')
        elif n in ('ice block','minocube'):
            self.stamp(3,3,'..lllllllp/.lbbbbbbpp/lwwwwwwwpp/lwbbbbbbdp/lwbbbbbbdp/lbbbbbbbdp/lbbbbbbbdp/lbbbbbbbdp/lbbbbbbbpp/ddddddddd.')
            if 'ice' in n:c.path('Z',4,9,8,5,9,5,6,8)
            else:c.stamp(2,1,'O..........O/.O........K./..K......K..')
            self.notes.append('Beveled block')
        elif n in ('blood stone','hell stone'):
            if n=='blood stone':
                c.oval(3,4,10,8,self.b,self.s)
                c.oval(8,2,4,5,self.b,self.s)
                c.stamp(1,7,'..Q/.QQ/QQQ/QQQ')
                c.oval(9,10,4,4,'Y')
                c.line(10,11,10,12,'D')
                c.path('Y',4,6,8,7,10,12)
                c.stamp(5,6,'DDD/..DD/..YD/...D')
            else:
                c.oval(2,6,12,7,self.b,self.s)
                c.stamp(4,1,'...D..../.D.D...D/.DCD..D./.CHDC.D./DCHHCDD./CHHCCHD.')
            self.notes.append('Rounded stone with red veins')
        elif 'helicopter' in n:
            c.line(2,2,12,2,'P');c.line(7,2,7,6,'Q')
            c.oval(1,5,9,7,self.b,self.s)
            c.stamp(2,6,'.ZZP/ZZPP/PPP.')
            c.line(8,7,14,6,self.h);c.line(14,4,14,8,self.b)
            c.line(6,10,6,13,'P');c.line(2,13,10,13,'Q')
            self.notes.append('Rotor, cockpit and skids')
        elif self.shape=='vehicle' or n in ('granit auto','tower car','f-i-a-t','child in a large car','desert car','subaru impreza','rallycar variant dev','nuclear transport','hugging boot girl with a bmw'):
            x=r.randint(3,7)
            top=r.randint(3,6)
            end=r.randint(10,14)
            c.box(1,8,14,r.randint(3,5),self.b)
            c.box(x,top,end+1-x,9-top,self.b)
            c.box(x+1,top+1,end-x-1,7-top,'Z')
            c.line(x+3,top,x+3,8,'R')
            c.line(1,8,6,8,self.h);c.dot(1,9,'H')
            for a in (r.choice([1,2,3]),r.choice([9,10,11])):
                c.oval(a,10,4,r.choice([3,4,5]),'P','A')
            if 'tower' in n or 'transport' in n:c.box(9,r.choice([1,2,3]),5,6,self.s)
            if 'rally' in n or 'impreza' in n:c.stamp(11,5,'PPPP/.P../.P..')
            if 'desert' in n:c.line(13,9,13,1,'Q')
            self.notes.append('Two tires, windshield and a lit headlamp')
        elif 'phone' in n or n=='ancient device':
            self.stamp(5,3,'lbbbbd/lwwwwd/lwpwwd/lwwwwd/lbbbbd/lpapad/lpapad/lpapad/dbbbbd/dddddd')
            if 'feature' in n:c.line(10,1,10,4,'P')
            if 'broken' in n:
                c.path('A',5,3,8,5,7,5,10,7)
                c.box(5,9,6,4,'M')
                self.stamp(7,9,'lbbbd/lpapd/ldpdd/addda')
            if 'ancient' in n:c.box(9,1,2,4,'P');c.box(3,7,3,5,'R')
            self.notes.append('Tiny display and keypad')
        elif 'blasphemous hand' in n or n=='lurking hand':
            c.oval(5,7,8,7,self.b)
            for j in range(4):
                v=r.randint(1,4)+int(j==3)
                c.box(5+2*j,v,2,10-v,self.b)
                c.dot(5+2*j,v,'O')
            c.path(self.h,6,11,2,8,2,6,4,8)
            self.notes.append('Giant crawling palm')
        elif 'tree' in n:
            self.stamp(5,4,'..kk../.kkk../.kjkj./..jkj./..jkj./..jkj./..jkj./.kkjkj/kk.j.k')
            for x in (1,6,9):c.oval(x,r.randint(1,4),6,5,self.b,self.s)
            c.stamp(5,5,'H..H/.AA.')
            self.notes.append('Gnarly trunk beneath a knotted canopy')
        elif n.endswith('pants') or n.endswith('socks') or n.endswith('sneaker'):
            for x,h in ((3,8),(9,7)):
                if 'sneaker' in n:h=3
                c.box(x,12-h,4,h,self.b);c.line(x,12-h,x+3,12-h,self.h)
                c.line(x+3,13-h,x+3,11,self.s)
                if 'pants' not in n:c.box(x-2,10,4,2,self.b)
                else:
                    c.box(3,4,10,3,self.b)
                    c.box(3,3,10,1,self.s)
                    c.dot(7,3,'X')
                    c.line(x,6,x,10,self.h)
                    if 'shooter' in n:
                        c.box(1,7,4,2,'Q');c.box(11,7,4,2,'Q')
                    else:
                        c.box(4,4,2,2,self.s)
                        c.box(1,3,2,4,self.b)
                        c.box(12,3,2,4,self.b)
                        c.box(9,11,4,3,self.s)
                        c.box(3,10,4,3,self.s)
                        c.box(9,1,4,2,self.b)
            self.notes.append('Paired textile shapes with a turned edge')
        elif n=='akrobolan sword':
            c.line(2,13,13,2,'P');c.line(6,10,13,3,'Z');c.line(3,8,7,12,'X')
            self.notes.append('Long blade with a metal crossguard')
        elif self.shape in ('generator','automaton') or (self.f=='quantmech' and ('M1_NOLIMBS' in self.flags or re.search('sentry|automata|automaton|service robot|panther tank|mechanical|production unit|steam drill|graviton sphere',n))):
            self.machine()
        elif self.shape=='bat' or n in ('qubat','qubit','cockentrice'):
            self.wing(7,8,1);self.wing(7,8,-1)
            self.stamp(5,5,'b...b/bbbbd/beded/.bbd./.dd..')
            self.notes.append('Small winged creature')
        else:return False
        return True

def draw(m,attempt):
    p=Plate(m,attempt)
    if not p.oddity():p.draw_body()
    return p.finish()
