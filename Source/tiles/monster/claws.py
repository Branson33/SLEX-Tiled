"""The hoof, claw and burrow plates. Geometry is in native tile coordinates.

Use side views for the animals so small details (e.g. the turn of a horn,
paddle vs. plume tails, the angle of a nose) can carry a species ID. The
clans, rat people and assorted townsfolk get upright, three-quarter poses.
"""
import re
from .paws import Canvas, colors, rng


def species(m):
    n, k = m['name'].lower(), m['form']['shape']
    if 'swarm' in n:
        return 'swarm'
    if 'metal fence' in n:
        return 'fence'
    if 'mill auto' in n:
        return 'vehicle'
    if 'pit ufo' in n:
        return 'saucer'
    if n == 'doornail':
        return 'nail'
    if n == 'javelin a':
        return 'javelin'
    if k == 'garment' or re.search(r'leggings|knickerbockers|swimming trunks|stiletto boot', n):
        return 'clothes'
    if k in ('vehicle', 'potato'):
        return k
    if re.search(r'ratman|skaven|ratling|plague monk|grey seer|amouratt|herharat|empresschuck|kaiserchuck|ratmonkey|chucktaur', n):
        return 'rat folk'
    if re.search(r'clannfear|dinosaur|atops|\bdino\b', n):
        return 'dinosaur'
    if re.search(r'\bclan\b', n):
        return 'goat folk'
    if k in ('human','humanoid') or re.search(r'mafia|mobster|yakuza|gangster|hood$|jack$|ballas|vago|gang member|triad|yardie|f\.b\.i\.|driver|claus|agent|\bdude\b|doctor|dwarf|worker|\bcop\b|slave|jesse|gang|aztec|bulletator', n):
        return 'human'
    if k == 'snake':
        return 'shark' if 'shark' in n else 'snake'
    if m['family'] == 'rodent':
        if k in ('rat','mouse') and 'M1_HUMANOID' in m['flags']:
            return 'rat folk'
        for stem, kind in (
            ('squirrel','squirrel'), ('skunk','skunk'), ('hare|rabbit|^easter$','rabbit'),
            ('mole rat','mole'), ('mouser','mouse'), ('capybara','marmot'),
            ('ermine','weasel'), ('talpidae','mole'), ('shrew','mole'),
            ('groundhog|chuck|hamster|guinea pig|vole','marmot'),
            ('hedge|edgehog|etchhog|prick|quill|razor|spike|thorn|spine|urchin|blade back','hedgehog'),
            ('eon$','brush mouse')):
            if re.search(stem,n):
                return kind
        return 'rat' if k == 'rodent' else k
    for stem, kind in (
        ('rothe|kine of|g-o-r-g-o-n','bovine'), ('hippo','hippo'),
        (r'umak|phant\b|mammoth|tusker|mastodon|elephpant|ganesa|hellmak','elephant'),
        ('rabbit|quabbit','rabbit'), ('camel|llama','camel'),
        ('grizzly|bear(?!er)|koala|yao gaui','bear'), ('goat','goat'),
        ('porcupo','hedgehog'), (r'pig|pork|porc|\b(?:were|ur)?boar\b|\bsow\b|shoat|javelina','boar'),
        ('gazelle|deer','deer'), ('gryffon|griffon','griffin'),
        ('charger|steed|horse|pony','horse'), ('baluchi|othere|ceros|rhy','rhino'),
        ('chim[a]?era|gorgimaera','chimera'), (r'crotta|\b(?:super)?lion(?:ess|heart)?\b|kalidah','cat'),
        ('kitsune','fox')):
        if re.search(stem,n):
            return kind
    if k == 'quadruped':
        if 'M1_HUMANOID' in m['flags']:
            return 'human'
        return {'MS_COW':'bovine','MS_GROWL':'hound','MS_NEIGH':'horse',
                'MS_SHEEP':'sheep','MS_TRUMPET':'elephant',
                'MS_ROAR':'cat','MS_BARK':'hound'}.get(m['sound'],'beast')
    return k


class Plate:
    def __init__(self,m,attempt):
        self.m, self.n, self.k = m, m['name'].lower(), species(m)
        self.f = set(m['flags'])
        self.att = {a[0][3:] for a in m['attacks']}
        self.dmg = {a[1][3:] for a in m['attacks']}
        self.c, self.r = Canvas(), rng(m,attempt)
        b,s,l,self.trim = colors(m)
        # Black pelts need a visible interior against the ink contour.
        self.b,self.s,self.l = ('R','A','Q') if b == 'A' else (b,s,l)
        self.swap = self.b+self.l+self.s
        self.note = []
        self.size = min(m['size'],4)
        self.gear = ' '.join(m['gear'])
        self.gun = re.search('PISTOL|RIFLE|MACHINE_GUN|RAYGUN|KALASHNIKOV|SHOTGUN|FLINTLOCK',self.gear)
        self.king = bool(self.f & {'M2_PRINCE'}) or re.search(r'\b(?:king|kaiser|empress|kaiserchuck|empresschuck)\b',self.n)
        self.fly = 'M1_FLY' in self.f or self.k in ('griffin','bat')
        self.armored = bool(re.search(r'armor|samurai|knight|iron|steel|metal|robot|robochuck|tank',self.n))

    def wing(self,x,y):
        c,r = self.c,self.r
        tip = r.randint(11,14)
        top = max(1,y-r.randint(5,9))
        elbow = x+r.randint(0,2)
        for d in range(3):
            c.line(x,y-d,elbow,top+1+d,self.b)
            c.line(elbow,top+1+d,tip,top+d,self.b)
        c.path(self.l,x-1,y-1,elbow,top+1,tip,top)
        for d in range(3):
            end = tip-d
            c.path(self.trim if d==0 else self.s,x,y,elbow+1,top+2+d,end,top+1+2*d)
        self.note.append('swept wing')

    def object(self):
        c,r,k,n = self.c,self.r,self.k,self.n
        b,s,l = self.b,self.s,self.l
        if k == 'swarm':
            coords = [(1,7),(6,2),(8,10)]
            if 'giant' in n:
                coords = [(1,1),(9,2),(4,7),(0,11),(9,11)]
            elif 'timid' in n:
                coords = [(3,5),(8,10)]
            elif 'yendorian' in n:
                coords = [(8,1),(1,4),(9,8),(3,11)]
            for x,y in coords:
                c.stamp(x,y,'.Y..../.XXYX./AAXXXZ/XOZXZ./..X.X.',self.swap)
                c.path('L',x+5,y+2,x+6,y+1,x+6,y-1)
            self.note.append('cluster of rats')
        elif k == 'fence':
            for x in range(2,15,3):
                c.stamp(x-1,1,'.Y./YXY/.X.',self.swap)
                c.line(x,4,x,13,b)
                c.line(x+1,4,x+1,13,l)
            for y in (5,11):
                c.line(1,y,15,y,s)
            self.note.append('iron railings')
        elif k in ('nail','javelin'):
            c.line(2,13,12,3,'R' if k=='nail' else 'J')
            c.line(2,12,12,2,l)
            if k=='nail':
                c.line(9,1,14,6,b)
                c.line(10,1,14,5,'N')
                self.note.append('broad head and tapered shaft')
            else:
                c.stamp(10,1,'..PZ/.PZQ/PZQ./RP..')
                c.line(4,11,6,9,b)
                self.note.append('steel tip and grip')
        elif k=='saucer':
            c.oval(4,3,8,8,b,s)
            c.dot(6,4,l)
            c.oval(0,7,16,5,b,s)
            c.stamp(1,9,'Y.Z.Y.Z.Y.Z.Y',self.swap)
            self.note.append('domed cockpit')
        elif k == 'vehicle':
            x = r.randint(3,7)
            y = 2 if 'truck' in n or 'mill' in n else r.randint(4,6)
            c.box(x,y,13-x,9-y,b)
            c.box(x+1,y+1,11-x,7-y,'P')
            c.line(x+1,y+2,x+2,y+1,'Z')
            c.line(9,y,9,8,s)
            c.box(1,8,14,4,b)
            c.line(1,8,14,8,l)
            c.line(1,11,14,11,s)
            c.stamp(1,9,'NN/H')
            for a in [2,10]:
                c.stamp(a,10,'.AA./AQQA/AORA/.AA.')
            if 'mill' in n:
                c.stamp(1,4,'RQQR/QAAQ/ZQQP/RQQR')
            self.note.append('headlight, split windshield and wheels')
        elif k == 'potato':
            x = r.randint(5,8)
            w = r.randint(6,8)
            c.oval(8-w//2,3,w,10,b,s)
            c.oval(x,2,5,6,b)
            c.path(l,x,5,x+1,3,x+2,3)
            c.stamp(6,6,'AN.AN/.X../.AA.',self.swap)
            for d in [-1,1]:
                c.path(b,8+3*d,8,8+5*d,9,8+6*d,r.randint(5,10))
                c.path(s,8+d,11,8+2*d,14,8+3*d,14)
            if 'blessed' in n:
                c.oval(4,0,8,2,'X')
            if self.gun:
                c.stamp(0,6,'QQQQ/RRRR/..J.')
            self.note.append('walking tuber')
        elif 'sock' in n and 'lilac' in n:
            for x,y in ((1,4),(9,2)):
                c.stamp(x,y,'..YYYY/..XZZX/..XYXZ/..XYXZ/..YYXZ/.YXXXZ/YXXXZZ/ZZZZZ.',self.swap)
            self.note.append('pair of ankle socks')
        elif 'sock' in n or 'boot' in n:
            for x,y in ([(7,2)] if 'boot' in n else [(9,2),(4,5)]):
                c.stamp(x-3,y,'...YYYYY/...XZZXZ/...XYXXZ/...XYXXZ/...XYXXZ/...XXXZZ/..YXXXZZ/.YXXXXZZ/YXXXXZZ./ZZZZZZ..',self.swap)
            if 'boot' in n:
                c.line(11,9,11,13,s)
                c.line(3,11,8,11,'R')
            self.note.append('turned cuff and shaped heel')
        else:
            c.box(3,3,10,5,b)
            c.box(3,3,10,1,l)
            c.stamp(6,4,'NO/N.O')
            h = 2 if 'trunks' in n else 4 if 'knicker' in n else 7
            for x in [3,9]:
                c.box(x,8,4,h,b)
                c.line(x,6,x,7+h,l)
                c.line(x+3,6,x+3,7+h,s)
                c.box(x,7+h,4,1,s)
            self.note.append('drawstring waistband and split legs')

    def people(self):
        c,r,k,n = self.c,self.r,self.k,self.n
        b,s,l,t = self.b,self.s,self.l,self.trim
        x = r.randint(6,9)
        y = 5 if k=='goat folk' or self.king else r.randint(3,5)
        tilt = r.choice([-1,0,1])
        h = x+tilt
        mystic = 'MAGC' in self.att or re.search('witch|shaman|seer|monk|preacher',n)
        armed = 'WEAP' in self.att or self.gun or 'gun' in n
        if self.fly:
            self.wing(x+1,8)
        if k=='rat folk':
            c.path(s,x+1,10,12,12,14,10,14,r.randint(5,9))
        for d in [1,-1]:
            ankle = x+d*r.randint(1,3)
            foot = r.choice([13,14]) if d==1 else 14
            c.path(s if d>0 else b,x+d,10,ankle,12,ankle,foot,ankle-1,foot)
            c.line(x+d,10,ankle-1,12,s)
        waist = 12 if mystic or 'sister' in n or 'lady' in n else 10
        c.box(x-2,6,5,waist-5,b)
        c.box(x+2,7,1,waist-6,s)
        c.line(x-1,7,x-1,waist-1,l)
        c.line(x-2,10,x+2,10,'R')
        c.dot(x,10,'X')
        if waist>10:
            c.box(x-3,12,7,1,t)
        else:
            c.path(t,x-2,6,x,8,x+1,6)
        for d in [-1,1]:
            arm = x+4*d
            wrist = r.randint(6,10)
            c.path(b,x+d,6,x+3*d,7,arm,wrist)
            c.line(x+2*d,7,x+3*d,8,s)
            c.dot(arm,wrist,'L' if k=='human' else l)
            if d==1:
                if 'PISTOL_PAIR' in self.gear:
                    c.stamp(arm,wrist-1,'QQQQ/JRRR/J...')
                elif 'SHIELD' in self.gear or 'stone clan' in n:
                    c.stamp(arm-1,wrist-1,'PPP/PZP/PQP/.P.')
                    self.note.append('kite shield')
                elif k=='goat folk' and 'SCR_' in self.gear:
                    c.stamp(arm-1,wrist-2,'NNNN/ORO./ORO./NNNN')
                    self.note.append('scroll')
                continue
            if 'CHAIN' in self.gear and 'MAIL' not in self.gear:
                c.path('Q',arm-1,wrist,arm-2,11,arm-1,13)
                c.oval(arm-2,12,3,3,'Q','R')
                self.note.append('flail')
            elif re.search('AXE|HAMMER|MACE|BASEBALL_BAT|SPEAR',self.gear):
                c.line(arm-1,wrist+2,arm-1,wrist-5,'J')
                if 'AXE' in self.gear:
                    c.stamp(arm-3,wrist-6,'ZR../PQQQ/PR../Z...')
                    self.note.append('moon axe')
                elif 'BAT' in self.gear:
                    c.line(arm-2,wrist-5,arm-2,wrist-2,'K')
                    self.note.append('bat')
                elif 'SPEAR' in self.gear:
                    c.stamp(arm-2,wrist-6,'.Z./PZP/.Q.')
                    self.note.append('spear')
                else:
                    c.stamp(arm-3,wrist-5,'ZPPP/PRRR')
                    self.note.append('heavy hafted weapon')
            elif mystic or 'STAFF' in self.gear:
                c.line(arm-1,4,arm-1,13,'J')
                c.stamp(arm-2,2,'.Y./YNY/.X.',self.swap)
                self.note.append('orb staff')
            elif self.gun or armed and re.search(r'gang|mafia|driver|gun|yakuza|triad|agent|bulletator|hood',n):
                c.box(0,wrist-1,arm+1,1,'Q')
                c.line(0,wrist,arm-1,wrist,'R')
                c.line(arm-1,wrist,arm,wrist+1,'J')
                self.note.append('level firearm')
            elif armed:
                tip = r.randint(0,arm-1)
                c.line(arm,wrist-1,tip,wrist-5,'P')
                c.line(arm-1,wrist-2,tip-1,wrist-5,'Z')
                c.line(arm-2,wrist-1,arm+1,wrist-1,'X')
                self.note.append('drawn blade')
        if 'M1_NOHEAD' in self.f:
            self.note.append('headless')
            return
        if k=='human':
            c.stamp(h-2,y-2,'.YYY./YXXXZ/LALLZ/LLALZ/.KLL.',self.swap)
            if 'sister' in n or 'M2_FEMALE' in self.f:
                c.path(s,h+2,y-1,h+3,y+1,h+3,y+r.randint(2,4))
            if mystic:
                c.stamp(h-3,y-4,'....X../...XX../..YXXZ./YXXXXXX',self.swap)
            elif self.armored or 'mafia' in n:
                c.stamp(h-3,y-3,'..YYY../.XXXZZ./XXXXXXX/.ARAAR.',self.swap)
            elif 'scien' in n or 'physician' in n:
                c.stamp(h-2,y-1,'NNQNN/ABABA')
        else:
            c.stamp(h-4,y-2,'...YXX/X.YXXXZ/.XXANXZ/AXXXXZZ/.OOZZ.',self.swap)
            if k=='rat folk':
                c.stamp(h+1,y-3,'YYX/YUZ/.Z.',self.swap)
            else:
                span = r.randint(2,4)
                tip = r.randint(1,2)
                c.path('O',h-1,y-2,h-span,tip,h-span+1,tip-1)
                c.path('O',h+1,y-2,h+span,tip,h+span-1,tip-1)
                c.line(h-2,y+2,h-2,y+3,s)
        if self.king:
            c.stamp(h-2,y-4,'H.H.H/XXXXX',self.swap.replace(b,'X'))

    def tail(self,x,y):
        c,r,k,n = self.c,self.r,self.k,self.n
        b,s,l = self.b,self.s,self.l
        if k in ('squirrel','skunk','raccoon','anteater','fox','brush mouse'):
            u = max(1,y-r.randint(5,8))
            c.oval(11,u,5,y-u+2,b,s)
            c.path(b,x,y+1,13,y,13,u+2,11,u+1,9,u+2)
            c.path('N' if k=='skunk' else l,x,y,12,y-1,12,u+1,10,u+1,9,u+2)
            if k=='raccoon':
                for j in range(u+2,y,2):
                    c.line(11,j,14,j,'A')
            self.note.append('ringed tail' if k=='raccoon' else 'plume tail')
        elif k=='beaver':
            c.path(s,x,y,13,y+2,14,y+4)
            c.oval(12,y+1,4,5,b,s)
            c.stamp(13,y+2,'ZY/YZ/ZY',self.swap)
            self.note.append('paddle tail')
        elif k=='rabbit':
            c.oval(x+1,y-1,3,3,'N','O')
            c.dot(x+2,y-1,'N')
        elif k in ('mole','hedgehog','bear','hippo','marmot','badger','sheep'):
            c.oval(x+1,y-1,2,2,b,s)
            c.dot(x+1,y-1,l)
        elif k=='boar':
            c.stamp(x+1,y-2,'..YX/.Y.Z/XXZ./X...',self.swap)
        elif k=='dinosaur':
            c.path(s,x,y,13,y+1,15,y-1)
            c.path(b,x,y-2,13,y,15,y-2)
            c.line(x,y-1,13,y,b)
        elif k in ('rat','mouse','weasel','cat','hound','beast','chimera','bat','snake','shark') or self.att & {'STNG','LASH','TENT'}:
            tip = r.randint(8,12)
            end = r.randint(1,6)
            bend = min(13,y+r.randint(1,3))
            fur = 'L' if k in ('mouse','rat') and b!='L' and not self.armored else b
            style = r.randrange(5)
            # In a bound the tail trails below the haunch. A curled or
            # raised tail leaves room for the extended hind foot.
            if style==0 and y<10:
                c.path(fur,x,y,13,y,14,y+1,14,bend,13,bend+1,tip,14)
                end=14
                self.note.append('trailing tail')
            elif style==1 or style==0:
                end=max(1,min(y-4,end))
                c.path(fur,x,y,13,y-1,14,y-3,14,end+1,13,end,tip,end)
                self.note.append('arched tail')
            elif style==2:
                end=max(1,min(y-5,end))
                c.path(fur,x,y,13,y+1,14,y-1,12,end+2,13,end+1,tip,end)
                self.note.append('waving tail')
            elif style==3:
                end=max(1,min(y-5,end))
                c.path(fur,x,y,14,y,14,end+1,12,end,11,end+1,12,end+2)
                tip,end = 12,end+2
                self.note.append('hooked tail')
            else:
                end=max(1,min(y-4,end))
                c.path(fur,x,y,12,y+1,13,y+1,14,y,14,end+1,13,end)
                tip=13
                self.note.append('upturned tail')
            if 'STNG' in self.att:
                c.stamp(tip-1,end-1,'OY/.Z',self.swap)
                self.note.append('stinger')
            elif k=='chimera':
                c.stamp(tip-2,end-1,'YXZ/AXX/.D.',self.swap)
        else:
            tip = r.randint(12,14)
            end = r.randint(9,14)
            c.path(b,x,y-1,tip,y,tip,end)
            if k in ('horse','camel','deer'):
                c.line(tip-1,y,tip-1,end-1,self.trim)
            c.line(tip,end,tip-1,end+1,s)

    def face(self,x,y):
        # x,y is the eye socket. Draw from the far ear to the nose and
        # finish with the near ear, brow ornament, pupil and jaw.
        c,r,k,n = self.c,self.r,self.k,self.n
        b,s,l,t = self.b,self.s,self.l,self.trim
        a = self.att
        if 'M1_NOHEAD' in self.f:
            self.note.append('headless')
            return
        if k=='elephant':
            woolly='mammoth' in n or 'mastodon' in n
            c.oval(x-2,y-3,6,6,b)
            c.path(l,x-2,y,x-1,y-2,x+1,y-2)
            c.oval(x+1,y-2,3 if woolly else r.randint(4,5),r.randint(4,7),b,s)
            c.line(x+2,y-1,x+3,y,l)
            if self.m.get('_wild'):
                c.stamp(x+1,y-1,'.Y./.XY/..Y',self.b+self.l)
            if r.randrange(4)==0 and 'mumak' not in n and not woolly:
                top = max(1,y-r.randint(2,5))
                c.path(b,x-1,y+1,1,y,1,top,2,top)
                c.path(s,x-1,y+1,1,y,0,y-2)
                c.path('O',x,y+1,x-2,y+2,1,y+1)
                self.note.append('raised trunk')
            else:
                h = min(14,y+r.randint(4,7))
                end = r.choice([0,1,4])
                c.path(b,x-2,y,x-2,h-2,x-3,h-1,end,h)
                c.path(s,x-1,y+1,x-1,h-2,x-2,h-1)
                if end<=1:
                    c.dot(end,h-1,l)
                c.path('O',x,y+1,x-2,y+2,0,y+r.randint(0,2))
                if woolly or 'mumak' in n:
                    c.line(0,y+1,0,y-1,'N')
                self.note.append('tusk, fan ear and curled trunk')
            if woolly:
                c.stamp(x-1,y-3,'YYXYX/XZXZ.',self.swap)
                c.path(b,x+1,y+1,x+1,y+4)
                self.note.append('shaggy brow')
        elif k in ('rat','mouse','marmot','rabbit','mole','beaver','squirrel','hedgehog','raccoon','weasel','badger','skunk','brush mouse','fox'):
            if k == 'rabbit':
                v = r.randint(0,3)
                c.path(s,x,y-2,x-v,y-5,x-v,y-6)
                c.path(b,x+1,y-1,x+2,y-5,x+2+v,y-6)
                c.line(x+2,y-2,x+3+v,y-5,l)
                c.line(x+1,y-2,x+2,y-4,'U')
                self.note.append('paired long ears')
            elif k not in ('mole','hedgehog','badger'):
                if k in ('fox','brush mouse'):
                    c.stamp(x,y-5,'...Y/..YX/.YUZ/YXXZ',self.swap)
                else:
                    u = x+r.randint(0,1)
                    v = y-r.randint(4,5)
                    if k=='mouse':
                        c.stamp(u-1,v-1,'.YY./YULX/YUUX/.XZ.',self.swap)
                    else:
                        c.stamp(u,v,'.XY/YLX/XZX/XX.',self.swap)
                    if k=='rat' or k=='mouse':
                        self.note.append('round ear')
            c.stamp(x-3,y-2,'...YX./..YXXX/.XXXXX/AXXXXZ/.OZZZ.',self.swap)
            if r.randrange(2) and k in ('rat','mouse','weasel','fox'):
                c.stamp(x-3,y+1,'YXX/AXZ',self.swap)
            if k in ('raccoon','badger','skunk'):
                c.stamp(x-2,y-1,'.OXX/OARA/XXOO',self.swap)
            if k=='mole':
                c.stamp(x-3,y,'..YX/ULXX/.UZZ',self.swap)
                self.note.append('pink snout')
            if k in ('rat','mouse','beaver','rabbit') and 'BITE' in a:
                c.box(x-2,y+2,2 if k=='beaver' else 1,1,'N')
        elif k=='anteater':
            c.stamp(x-1,y-2,'.YYX/YXXX/XXZZ/XZ..',self.swap)
            c.line(x-1,y+1,1,y+4,b)
            c.line(x,y+1,2,y+4,s)
            c.dot(1,y+4,'A')
            c.line(0,y+5,2,y+5,'U')
            self.note.append('tubular snout')
        elif k in ('boar','hippo','rhino'):
            c.stamp(x-3,y-2,'...YXY/..YXXX/.XXXXZ/YXXXXZ/XAXXZ./ZZZZ..',self.swap)
            c.stamp(x+1,y-4,'..Y/.YX/YXZ',self.swap)
            if k=='boar':
                c.stamp(x-3,y+1,'LUU/URU/UUZ',self.swap)
                if not re.search('pig|baby|child|shoat',n):
                    c.path('O',x,y+3,x-1,y+3,x-2,y+1)
                self.note.append('disk snout')
            elif k=='hippo':
                c.stamp(x-3,y+1,'YYXXX/XAXXX/AAAAZ/ONXNO/.ZZZ.',self.swap)
                self.note.append('broad jaw')
            else:
                tip = r.randint(2,4)
                c.line(x-2,y,x-3,y-tip,'O')
                c.line(x-1,y,x-2,y-tip+1,'N')
                self.note.append('nasal horn')
        elif k in ('bovine','sheep','deer','goat','horse','camel'):
            c.stamp(x-2,y-2,'..YXX./.YXXXX/.XXXZZ/XXXZZ./XAXZ../ZZZ...',self.swap)
            c.path(b,x+1,y-1,x+3,y-2,x+4,y-2)
            c.dot(x+3,y-2,t)
            u = r.randint(2,4)
            if k=='deer' and not re.search('doe|fawn|young',n):
                c.path('O',x,y-2,x+2,y-4,x+u,y-5,x+u+1,y-6)
                c.path('O',x+2,y-4,x+1,y-6)
                c.path('O',x,y-2,x-1,y-4,x-1,y-6)
                if 'gazelle' not in n and 'antelope' not in n:
                    c.line(x-1,y-4,x-3,y-5,'O')
                    c.line(x+u,y-5,x+u,y-6,'N')
                self.note.append('branched rack' if 'gazelle' not in n else 'swept horns')
            if k=='bovine':
                c.stamp(x-2,y+2,'LLU/URZ')
                if 'rothe' in n or 'bison' in n or 'ox' in n:
                    c.stamp(x-1,y-2,'YYXYX/XZXZ.',self.swap)
                    c.line(x+1,y+1,x+1,y+3,s)
                if 'calf' not in n:
                    c.path('O',x,y-2,x-2,y-3,x-u,y-4)
                    c.path('N',x+1,y-2,x+u,y-3,x+u,y-5)
                    self.note.append('paired horns')
            if k=='goat':
                c.line(x-1,y+3,x-1,y+4,l)
                if 'hornless' not in n:
                    c.path('O',x,y-2,x+1,y-4,x+u,y-5)
                self.note.append('chin tuft')
            if k=='sheep':
                c.stamp(x-1,y-2,'YYYX/YX.Z',self.swap)
                if not re.search('lamb|baby',n) and ('BUTT' in a or 'ram' in n):
                    c.stamp(x+1,y-2,'.OO./OJJO/OXJO/.OO.',self.swap)
                    self.note.append('coiled horn')
            if k in ('horse','camel'):
                c.stamp(x+1,y-4,'.Y/YX/XX',self.swap)
                if 'kirin' in n:
                    c.line(x-1,y-1,x-2,y-4,'X')
        elif k=='bear':
            c.stamp(x-3,y-3,'.XX..XX/.ZYYYXZ/..YXXXX/.XXXXXX/AOOXXXZ/.ARXXZ./..ZZZ..',self.swap)
            self.note.append('rounded ears and blunt muzzle')
        elif k in ('snake','shark','dinosaur'):
            c.stamp(x-3,y-2,'..YYXX/.YXXXX/YXXXXX/XAXXXZ/ANAA../.XZZ..',self.swap)
            if 'atops' in n:
                c.stamp(x+1,y-4,'..Y./.YXZ/YXXZ/XXXZ/..XZ',self.swap)
                c.line(x-1,y-1,x-3,y-3,'O')
            if k=='snake':
                c.line(x-3,y+2,x-4,y+3,'D')
            self.note.append('toothed jaw')
        else:
            pointed = k in ('cat','bat','hound','griffin') or r.randrange(2)
            if pointed:
                c.stamp(x-1,y-4,'X...Y/ZX.YX/.XXUZ',self.swap)
            c.stamp(x-3,y-2,'..YYXX/..YXXX/.XXXXX/AXXXXZ/.ZZZZ.',self.swap)
            if k=='griffin':
                c.stamp(x-3,y,'.HX/HHX/X..',self.swap)
                self.note.append('hooked beak')
            elif 'BUTT' in a or 'horn' in n:
                c.path('O',x-1,y-1,x-2,y-2,x-3,y-r.randint(3,5))
                self.note.append('brow horn')
            if a & {'BITE','ENGL','BREA','SPIT'}:
                c.stamp(x-2,y+2,'NAYA/.XZZ',self.swap)
                self.note.append('open jaws')
        if 'M1_NOEYES' not in self.f:
            c.dot(x+1,y,'Z' if 'GAZE' in a else 'N')
            c.dot(x,y,'D' if 'GAZE' in a or 'rabid' in n else 'A')
            if 'visor' in n or 'samurai' in n:
                c.stamp(x-1,y-1,'ZPPQ/ABBA')
        if self.king:
            c.stamp(x-1,y-4,'H.H.H/XXDXX')
        if 'cigarette' in n:
            c.stamp(0,y+3,'DNO')

    def animal(self):
        c,r,k,n = self.c,self.r,self.k,self.n
        b,s,l,t = self.b,self.s,self.l,self.trim
        size, a, f = self.size,self.att,self.f
        rodents = ('rat','mouse','weasel','squirrel','brush mouse','rabbit','beaver','marmot','mole','hedgehog','raccoon','badger','skunk')
        low = k in rodents
        heavy = k in ('elephant','hippo','rhino','bear','bovine') or size>=4
        slim = k in ('goat','deer','horse','camel','weasel','hound','cat','fox')
        hoof = k in ('bovine','sheep','deer','horse','goat','camel','boar')
        longneck = k in ('horse','camel','deer')
        giant = bool(re.search(r'\b(?:giant|enormous|gargantuan|huge|large|unusually big)\b|\b(?:giga|mega)',n))
        juvenile = bool(re.search(r'baby|little|child|calf|tiny|young|^small|fawn',n))
        stride = 'KICK' in a or self.m['speed']>=16
        # Shoulder, haunch and chin have separate heights. Raising the
        # forequarters also pulls the front paws in toward the chest.
        upright = low and k not in ('weasel','hedgehog','mole') and (r.randrange(4)==0 or 'phone' in n)
        rise = self.fly or stride and r.randrange(3)==0
        floor = r.randint(11,13) if rise else 14
        mass = 7 if heavy else 4 if slim else 5 if low else 6
        height = max(4,mass + r.choice([-1,0,1]) - (size==0) + (size>=4))
        if giant:
            height=max(height,6 if low else 7)
        elif juvenile:
            height=max(4,height-2)
        if k in ('mole','hedgehog'):
            height = max(4,height)
        clearance = (r.randint(1,2) if low else r.randint(4,5) if longneck else r.randint(2,4))
        hip = max(6, floor - clearance - height//2)
        if 'M1_NOLIMBS' in f:
            hip = 11-height//2
        shoulder = max(5,min(11,hip+r.randint(-1,1)-(2 if upright else 0)))
        back = r.randint(9,10) if size==0 else r.randint(10,11)
        if k in ('elephant','rhino','bear','camel','bovine','hippo','weasel','horse'):
            back = 11
        if k in ('anteater','skunk','squirrel','raccoon'):
            back = min(10,back)
        if juvenile:
            back=min(back,10)
        if k=='weasel':
            height=4
        front = r.randint(5,6) + (1 if (size==0 or upright or juvenile) and not giant else 0)
        if k in ('anteater','elephant'):
            front=7
        chin = max(4,front-r.randint(1,2))
        if k=='elephant':
            chin=r.choice([4,4,5])
        if k=='anteater':
            chin=6
        if k=='bovine' or k=='deer':
            chin=r.randint(3,4)
        eye = max(4,min(10,shoulder-1+r.randint(-1,2)))
        if k in ('deer','rabbit'):
            eye=max(7,eye)
        if k in ('goat','bovine'):
            eye=max(5,min(9,eye))
        if longneck:
            eye = r.choice([6,7]) if k=='deer' else 5
        if k=='elephant':
            eye = r.randint(6,8)
        if k=='bear':
            eye = max(5,eye)
        if k=='boar' and ('baby' in n or 'pig' in n):
            eye = min(9,eye)
        if k=='rabbit' or upright:
            eye = max(6,min(8,eye-1))
        if self.king:
            eye=max(5,eye)
        if k in ('snake','shark'):
            self.fishtail(chin,eye)
            return

        if self.fly:
            self.wing(front+1,shoulder)
        if k in ('chimera','bovine') and (k=='chimera' or 'brahmin' in n and 'only one' not in n):
            other = min(11,eye+3) if eye<=8 else eye-4
            c.stamp(chin-3,other-2,'.O..O/.YXXX/YANXZ/AXXXZ/.OOZZ',self.swap)
            c.line(chin+1,other,front,shoulder,s)
            self.note.append('second head')
        self.tail(back,hip)
        # Front and rear pairs attach to different limb joints. Feet on
        # the far side stay in shadow even in a running pose.
        def limb(x,y,d,near):
            rear = d==1
            heel = x+d*(r.randrange(2) if near else 2)
            foot = floor if near else floor-r.randint(0,1)
            swing = r.choice([-1,0,0,1])
            if rise:
                swing+=d*r.randint(1,2)
            if 'KICK' in a and rear and not near:
                swing,foot = 2,min(floor-1,y+2)
                self.note.append('kicking')
            if 'TRAM' in a and not rear and near:
                swing,foot = -2,min(floor-1,y+3)
                self.note.append('stamping')
            if upright and not rear:
                heel,foot = x-2,y+3
                swing = -1 if near else -2
            if k=='rabbit' and rear:
                heel-=1
            ankle = max(1,min(14,heel+swing))
            joint = (foot+y+1)//2
            tone = b if near else s
            c.path(tone,x,y,heel,joint,ankle,foot-1,ankle,foot)
            if heavy and not (slim and k!='horse') or k=='rabbit' and rear:
                c.path(s,x+1,y,heel+1,joint,ankle+1,foot)
                c.line(ankle-1,foot,ankle+1,foot,'O' if k=='elephant' else tone)
            elif not hoof:
                c.dot(ankle-1,foot,tone)
            if hoof:
                c.line(ankle-1,foot,ankle,foot,'X' if 'rubber boots' in n else 'A')
            if k=='mole' and not rear:
                c.stamp(ankle-2,foot-1,'LLX/ONO',self.swap)
            if 'CLAW' in a and not rear and near:
                c.dot(ankle-1,foot,'O')

        legs = 'M1_NOLIMBS' not in f
        if legs:
            limb(front,shoulder,-1,False)
            limb(back,hip,1,False)
        else:
            self.note.append('limbless')
        # Offset ellipses connected by a tapered saddle of ribcage.
        top = hip-height//2
        radius = 3 if heavy or height>=6 or k=='rabbit' else 2
        c.oval(back-radius,top,radius*2+1,height,b,s)
        for d in range(-height//2+1,height//2):
            c.line(front,shoulder+d,back,hip+d,s if d==height//2-1 else b)
        w = 5 if heavy else 4
        c.oval(front-w//2,shoulder-height//2,w,height,b)
        if 'M1_NOHEAD' not in f:
            for d in range(3 if longneck else 4):
                c.line(front+d-1,shoulder,chin+d-1,eye,b if d<2 else s)
        c.path(l,front,shoulder-height//2,back-1,top,back+1,top)
        if heavy or k=='rabbit':
            c.oval(back-2,hip-1,4,4,b)
            c.path(l,back-2,hip+1,back-2,hip,back-1,hip-1)
            c.path(s,back+2,hip,back+1,hip+2,back,hip+2)
        if legs:
            limb(back,hip,1,True)
            limb(front,shoulder,-1,True)
        if k=='sheep':
            for x,y in [(front,shoulder),(front+2,shoulder-1),(back,hip)]:
                c.oval(x-1,y-3,4,5,b)
                c.path(l,x-1,y-2,x,y-3,x+1,y-3)
                c.dot(x+1,y,s)
            self.note.append('scalloped fleece')
        elif k=='hedgehog':
            for j in range(5):
                x = front-1+j*2
                tip = max(1,top-r.randint(1,3))
                c.line(x,hip,x+1,tip,b)
                c.line(x+1,hip,x+1,tip+1,s)
                c.dot(x+1,tip,l)
            self.note.append('fan of spines')
        elif k=='camel' and 'llama' not in n:
            c.oval(back-3,top-2,5,5,b)
            c.path(l,back-3,top,back-2,top-2,back,top-2)
            self.note.append('hump')
        elif k in ('anteater','badger','skunk','squirrel'):
            c.path('O',front,shoulder-1,front+2,shoulder,back+1,top+1)
            self.note.append('shoulder stripe')
        elif k=='bovine' and re.search('cow|cattle|calf',n):
            c.oval(back-1,top+1,3,3,t if t!=l else s)
            c.oval(front+1,shoulder,2,2,s)
            self.note.append('pied coat')
        elif k in ('dinosaur','boar','horse','rhino','chimera') or 'spike' in n:
            for j in range(front,back+1,2):
                y = shoulder-height//2 if j<=front+1 else top
                c.path(t if k=='dinosaur' else s,j,y+1,j+1,max(1,y-r.randint(1,2)))
            self.note.append('ridge crest')
        elif k=='cat' or 'strip' in n:
            for j in range(back-2,back+2,2):
                c.line(j,top+1,j-1,hip,s)
            self.note.append('flank stripes')

        ink=self.m.get('_wild')
        if ink and not self.armored:ink.pelt(c,front,shoulder,back,hip,top,k,hoof)
        if 'knapsack' in n or re.search(r'\bpack(er)?\b|packrat|package',n):
            c.stamp(front,top-2,'JJXJJ/KLJKK/KJXJK/KJXJK/JJJJJ')
            self.note.append('buckled pack')
        elif self.armored or 'war ' in n or 'battle' in n:
            c.stamp(front,top-1,'.PZZPP/PQQPQR/PRRPRR/.RR.R.',self.swap)
            self.note.append('plate armor')
        elif 'spotted' in n:
            c.stamp(back-3,hip-2,'YX..Y/X..XY/..X..',s+b+l)
            self.note.append('spotted pelt')
        elif 'FIRE' in self.dmg or 'LAVA' in self.dmg or re.search('fire|lava|pyro|flame',n):
            c.stamp(back-2,top-3,'..D../.DC.D/DCHDC/CHHCC')
            self.note.append('fiery crest')
        elif 'COLD' in self.dmg or re.search(r'\bice(?:d)?\b|frost|chilly' if self.m.get('_wild') else r'ice[d ]|frost|chilly',n):
            c.stamp(back-2,top-2,'..N./NZNP/ZBPZ/.P.B')
            self.note.append('rime on the back')
        elif 'ELEC' in self.dmg or re.search('lightning|electric|volt',n):
            c.stamp(back-1,top-2,'..H/.HX/HXXH/..H./.H..')
            self.note.append('lightning bolt')
        elif len(self.m['design']['inks'])>1:
            c.path(t,front,shoulder-1,back-1,hip,back,hip-1,back+1,hip-1)
        if 'TENT' in a:
            c.path(t,front,shoulder,front-2,12,2,13,1,12)
            c.path(l,front+2,shoulder,front+1,14,4,15)
            self.note.append('tendrils')
        self.face(chin,eye)
        if ('SPIT' in a or 'BITE' in a) and 'M1_NOHEAD' not in f and self.dmg & {'ACID','VENO','POIS','DRST'}:
            c.stamp(chin-3,eye+2,'G/F')
            self.note.append('venom drip')
        if 'phone' in n:
            c.stamp(0,8,'RRR/RZR/RBR/RBR/RNR')
            self.note.append('handset')
        elif self.gun:
            if 'PISTOL' in self.gear or 'FLINTLOCK' in self.gear:
                c.stamp(0,11,'QQQQQ/RRRRR/...JJ')
            else:
                c.stamp(0,10,'..RRR../ZPPPPQQ/RRRRRJJ/..R..J.')
            self.note.append('carried firearm')
        elif 'PICK_AXE' in self.gear:
            c.path('J',1,8,5,14)
            c.stamp(0,7,'..PZ/.PQ./PQ..')
            self.note.append('pickaxe')
        elif 'SLING' in self.gear:
            c.stamp(0,11,'.Q../J.J./.JJJ')
            self.note.append('loaded sling')
        elif 'LANCE' in self.gear or 'HAMMER' in self.gear or 'STAFF' in self.gear:
            c.line(1,11,8,13,'J')
            if 'HAMMER' in self.gear:
                c.stamp(1,10,'ZP/PR/PR')
                self.note.append('hammer')
            elif 'LANCE' in self.gear:
                c.stamp(0,10,'.ZP/ZPQ')
                self.note.append('lance')
            else:
                self.note.append('staff')
        elif 'FRAG_GRENADE' in self.gear:
            c.stamp(1,11,'.Q./FGR/RFR')
            self.note.append('grenade')
        elif 'CHOCOEGG' in self.gear:
            c.oval(1,11,3,4,'K','J')
            self.note.append('chocolate egg')
        elif 'CHERRY' in self.gear:
            c.stamp(1,11,'..F/.F./DD./YD.')
            self.note.append('cherry')
        elif 'WEAP' in a and legs and 'M1_NOHANDS' not in f:
            c.path('P',front,shoulder+2,2,12,0,11)
            c.line(0,10,2,11,'Z')
            c.line(3,11,3,13,'X')
            self.note.append('short blade')
        if upright:
            self.note.append('sitting up')
        elif rise and not self.fly:
            self.note.append('bounding')
        elif eye>shoulder:
            self.note.append('nose lowered')
        elif eye<shoulder-1:
            self.note.append('head high')

    def fishtail(self,x,y):
        c,r = self.c,self.r
        b,s,l = self.b,self.s,self.l
        if self.k=='shark':
            c.oval(3,y-2,11,5,b,s)
            c.stamp(6,y-5,'...Y/..YX/.YXX/YXXX',self.swap)
            c.stamp(11,y-3,'...X/..XZ/.XXZ/XXZ./.XZ./..Z.',self.swap)
            c.stamp(6,y+1,'YXX/.XX/..Z',self.swap)
        else:
            c.path(s,x,y,8,y,8,11,4,12,6,14,13,13,14,9)
            c.path(b,x,y,9,y-1,9,12,5,12,7,13,13,12,14,9)
            c.path(l,x,y-1,8,y-2,9,y-1)
        self.face(x,y)

    def render(self):
        if self.k in ('clothes','vehicle','potato','swarm','fence','nail','javelin','saucer'):
            self.object()
        elif self.k in ('rat folk','goat folk','human') and 'M1_NOLIMBS' not in self.f:
            self.people()
        else:
            self.animal()
        self.c.outline()
        return self.c.tile(), ', '.join([self.k]+self.note)


def draw(m,attempt=0):
    return Plate(m,attempt).render()
