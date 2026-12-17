"""Small arthropods. Build the contour from overlapping pieces of chitin.

Every pose is drawn in the native 16-pixel grid. Light comes from the upper
left. Distal segments (feet, stings and feelers) get one-pixel line work.
"""
import re
from .paws import Canvas, colors, rng


def kind(m):
    n = m['name'].lower()
    f = m['form']['shape']
    if 'M5_JONADAB' in m['flags']:
        return 'odd'
    if n in ('old pants', 'giant car', 'big bug', 'locomotive', 'super bottle',
             'dark dome', 'unexpected banner', 'microscopic space fleet',
             'red condor', 'automated red condor') or 'sneaker' in n:
        return 'oddity'
    if n in ('ratbot', 'dogbot', 'catbot', 'hell cattle'):
        return 'quadruped'
    if 'swarm' in n or 'insect cloud' in n or 'ants of timothy' in n:
        return 'swarm'
    if re.search(r'disk|hammer drive', n):
        return 'disk'
    if not m.get('_wild') and 'dos' in n:return 'terminal'
    if re.search(r'^windows|^pdp-|vax|^cray|dows|linux|mac os|\bdos\b|monitor bug|laptop|video card|memory corruption|security loophole|generator|software bug', n):
        return 'terminal'
    if re.search(r'\b(?:error|termination)\b' if m.get('_wild') else 'error|termination',n):
        return 'error'
    if re.search(r'\bgrid(?:bug)?\b|gridbug', n) or 'M4_GRIDBUG' in m['flags'] or re.search('microcode|program|diagonalator|techno|cyborg|bot|droid', n):
        return 'logic'
    if 'migo' in n or 'mi-go' in n or re.search(r'\bshan$', n):
        return 'migo'
    if 'butterfl' in n or n in ('lepidopteran', 'butterspy', 'moonlit papillon'):
        return 'butterfly'
    if re.search(r'\b(?:veno)?moth\b',n) or n == 'luminous wing' or f=='moth':
        return 'moth'
    if 'femmy' in n or f in ('humanoid', 'soldier') or n in ('lise', 'insect hunter', 'educator', 'ss trooper', 'crazy ivan', 'pompeji mage', 'pompeji magister') or ' player' in n:
        return 'upright'
    if re.search(r'grub|slug|\beel\b|parasite|putty', n) or f in ('larva', 'snake'):
        return 'larva'
    if n=='giant god-praying woman':
        return 'mantis'
    if n=='woodeater':
        return 'termite'
    if re.search('locust|hopper|neekerbreeker', n):
        return 'grasshopper'
    if 'roach' in n or n in ('gokiburi', 'shounan funamushi'):
        return 'roach'
    if re.search('beetle|scarab|ladybug|kabuto|stag god|filth beatle|trilobite|bed bug', n) or f == 'scarab shell':
        return 'beetle'
    if n.endswith('woodlouse'):
        return 'louse'
    if re.search(r'\b(?:weep)?tick$', n):
        return 'tick'
    if 'wasp' in n or n in ('giant ichneumon', 'cazador', 'tracker jacker', 'handstinger', 'hummerhorn'):
        return 'wasp'
    if n.endswith('bee'):
        return 'bee'
    if n.endswith('fly') and n != 'anopheles fly' and f not in ('dragonfly', 'firefly'):
        return 'fly'
    if n in ('malaria transmitter', 'blood hook', 'sucker', 'anopheles fly'):
        return 'mosquito'
    if f == 'xan' and m['attacks'] and m['attacks'][0][1]=='AD_LEGS':
        return 'xan'
    if f == 'xan' and not re.search(r'xan|eks|gsan', n):
        return 'burrower'
    return f


class Insect:
    def __init__(self, m, attempt):
        self.m = m
        self.n = m['name'].lower()
        self.f = kind(m)
        self.c = Canvas()
        self.r = rng(m, attempt)
        self.b, self.d, self.h, self.a = colors(m)
        self.stats = set(m['flags']) | {v for attack in m['attacks'] for v in attack[:2]}
        self.eyes = not self.has('M1_NOEYES', 'M1_NOHEAD')
        self.legs = not self.has('M1_NOLIMBS')
        self.head = not self.has('M1_NOHEAD')
        self.wing = self.has('M1_FLY') or self.f in ('bee', 'wasp', 'mosquito', 'fly', 'firefly', 'xan')
        self.big = int(m['size'] >= 2 or bool(re.search('giant|huge|fat |queen|large', self.n)))
        self.royal = bool(re.search(r'\b(queen|king|empress|baroness)\b', self.n))
        self.heavy = self.has('M1_THICK_HIDE') or re.search('warrior|soldier|guard|armor|captain|sergeant|general|samurai|lieutenant|marksman|army', self.n)
        self.sting = self.has('AT_STNG') or self.f in ('bee', 'wasp')
        self.effects = {
            'fire':'C','heat':'H','burn':'C','lava':'C','frost':'Z','snow':'Z','freeze':'Z',
            'ice':'Z','acid':'G','venom':'G','poison':'G','toxic':'G','shock':'H','blood':'D',
            'chaos':'T','water':'B','glow':'H','rainbow':'H','healing':'N'}
        self.jaw = self.has('AT_BITE') or 'mandible' in self.n
        self.needle = self.f in ('mosquito', 'xan', 'needle insect') or self.has('AD_LEGS')
        self.magic = self.has('AT_MAGC', 'AT_BEAM', 'AT_GAZE')
        self.effect = next((ink for code, ink in (
            ('AD_FIRE', 'C'), ('AD_COLD', 'Z'), ('AD_ELEC', 'H'), ('AD_ACID', 'G'),
            ('AD_DRST', 'G'), ('AD_POIS', 'G'), ('AD_LEGS', 'N'), ('AD_DISE', 'V'),
            ('AD_DRLI', 'I'), ('AD_DRIN', 'U'), ('AD_BLEE', 'D'), ('AD_SPEL', 'T'),
            ('AD_DARK', 'S'), ('AD_SLEE', 'B')) if self.has(code)), self.a)
        if self.f!='odd':
            terms=set(re.findall('[a-z]+',self.n)) if m.get('_wild') else self.n
            if isinstance(terms,set):
                if 'rainbowfly' in terms:terms.add('rainbow')
                if 'turbopoison' in terms:terms.add('poison')
            self.effect = next((ink for word, ink in self.effects.items() if word in terms), self.effect)
        self.iris = 'D' if self.f == 'fly' else 'H' if self.magic else 'N'

    def has(self, *codes):
        return not self.stats.isdisjoint(codes)

    def plate(self, x, y, w, h, ink=None, shade=None, shine=True):
        """A domed segment, with a continuous dark lower bevel."""
        c = self.c
        ink = ink or self.b
        shade = shade or self.d
        if ink == 'A':
            ink,shade = 'R','A'
        c.oval(x, y, w, h, ink, 'A')
        for i in range(x+1, x+w-1):
            for j in range(y+h-2, y, -1):
                if c.get(i, j) == ink:
                    if j > y+1:
                        c.dot(i, j, shade)
                    break
        if shine and min(w, h) >= 4:
            c.line(x+w//3, y+1, x+w//2, y+1, self.h)
            if w>=6 and h>=5:
                c.dot(x+1,y+2,self.h)

    def leg(self, x, y, k, j, p, q, back=False):
        c = self.c
        c.path('A', x,y, k,j, p,q)
        if not back:
            c.line(x,y-1, k,j-1,self.b if self.b!='A' else 'R')
            if abs(q-j)>1:
                c.dot(k,j,self.d)
            if self.has('AT_KICK') or self.heavy:
                c.dot(p+(1 if p>k else -1),q,'A')

    def eye(self, x, y):
        if self.eyes:
            c = self.c
            c.dot(x,y,self.iris)
            c.dot(x+1,y,'A')
            if self.f in ('fly', 'dragonfly') or self.has('AT_GAZE'):
                c.dot(x,y+1,self.effect if self.magic else 'Y' if self.f=='fly' else self.a)
                c.dot(x+1,y+1,'A')

    def crown(self, x, y):
        self.c.stamp(x,y, 'X.X.X/YXYXY/.XXX.', 'XH')

    def wingpair(self, x, y, broad):
        """Side view. Both costal margins join the same thoracic hinge."""
        c,r = self.c,self.r
        for i in (0,1):
            tip = r.randint(3,7) if not i else r.randint(11,14)
            top = max(0, y-r.randint(5,9)+i)
            span = 1 + int(broad) + r.randrange(2)
            tint = 'P' if not i else 'Z'
            if self.f == 'migo':
                tint = self.d if not i else self.a
            for dy in range(0,y-top):
                u = tip + round((x-tip)*dy/(y-top))
                w = min(span, dy+1, y-top-dy)
                c.line(u-w,top+dy,u+w,top+dy,'A')
                c.line(u-w+1,top+dy,u+w-1,top+dy,tint)
                if dy and w>1:
                    c.dot(u,top+dy,'P' if i else self.h)
            c.dot(tip,top, 'N')
            c.dot(x,y,self.b)

    def profile(self):
        c,r,f = self.c,self.r,self.f
        bee = f in ('bee','wasp')
        hopper = f in ('grasshopper','flea')
        floating = self.wing and not hopper
        y = r.randint(7,9) if floating else r.randint(6,10)
        x = r.randint(7,8)
        hx = 4 if self.needle else r.randint(2,3)
        hy = y + (r.randint(0,2) if self.needle else r.randint(-2,1))
        ay = y + (r.randint(-3,0) if self.needle else r.randint(-2,2))
        w = 5+self.big+r.randint(0,1)
        h = 4+self.big+r.randint(0,2)
        if f in ('bee','fly','firefly','flea') or self.has('AT_EXPL','AT_BOOM'):
            w,h = 7,r.randint(6,8)
        if f in ('mosquito','grasshopper','wasp'):
            w,h = 7,r.randint(3,5)
        if self.sting:
            w = min(w,6)
        ay = max(h//2+1,ay)
        right = 13 if self.sting else r.randint(14,15)
        ax = right-w+1
        top = ay-h//2
        if self.legs:
            stride = int(self.m['speed'] >= 15)
            foot = min(15,y+r.randint(4,7))
            for i in (-1,0,1):
                k = x+i*r.randint(2,4)+1
                self.leg(x,y+1,k,y+2,k+stride,foot-1,True)
        if self.wing:
            self.wingpair(x,y,f in ('bee','fly','firefly'))
        c.path('A',hx,hy,x,y,ax+2,ay)
        c.path(self.d,hx,hy+1,x,y+1,ax+2,ay+1)
        if self.sting:
            c.path('A',right-2,ay,right+1,ay+1,15,ay+r.randint(1,4))
            c.dot(right+1,ay,self.effect)
        self.plate(ax,top,w,h)
        if self.m.get('_wild'):self.m['_wild'].shell(c,ax,top,w,h,f,False)
        if bee or f == 'termite' or (self.has('M1_POIS') and f not in ('ant','xan')):
            for i in range(ax+2,right,2 if bee else 3):
                for j in range(top+1,top+h-1):
                    if c.get(i,j) not in ('A','M'):
                        c.dot(i,j,'A' if bee else self.d)
        if 'healing' in self.n:
            c.stamp(ax+2,ay-1,'.N./NNN/.N.')
        elif self.has('M3_MULTIHUED','M4_MULTIHUED','M5_MULTIHUED') or 'rainbow' in self.n:
            for i,col in enumerate('DCHGBT'[:w-2]):
                c.dot(ax+1+i,ay,col)
        elif f in ('ant','xan') and self.has('M1_POIS'):
            c.line(right-2,top+h-2,right-1,ay,self.d)
        elif self.has('M1_SWIM'):
            c.path('Z',ax+1,ay,ax+2,ay-1,ax+3,ay)
        if f == 'firefly' or self.has('AT_EXPL','AT_BOOM'):
            c.stamp(right-3,ay-1,'.X./XYX/.X.', 'HN' if f=='firefly' else 'CH')
        self.plate(x-2,y-2,5,5)
        if self.has('AT_TENT') and self.head:
            for j in (1,2):
                c.path(self.a,hx,hy+j,1,hy+2*j,0,hy+2*j-1)
        if self.legs:
            if hopper:
                knee = r.randint(10,13)
                self.leg(x,y+1,knee,y-4,15,foot)
                c.line(x+1,y+1,knee+1,y-4,self.d)
                c.line(15,foot,12,foot,'A')
            else:
                self.leg(x,y+1,x+r.randint(2,4),y+r.randint(0,3),r.randint(12,15),foot)
            self.leg(x,y+1,x+r.randint(-1,1),y+2,x+r.randint(-2,2),foot-r.randrange(2))
            self.leg(x,y+1,x-r.randint(2,4),y+2,r.randint(0,4),foot-r.randrange(2))
        if self.head:
            if not self.royal:
                for dx in (-1,1):
                    tip = r.randint(0,2) if dx<0 else r.randint(4,7)
                    high = max(0,hy-r.randint(4,7))
                    c.path('A',hx,hy-1,hx+dx,high+1,tip,high)
                    c.dot(tip,high,self.h if self.magic else self.d)
            if self.needle:
                c.line(hx,hy,0,min(15,hy+5),'A')
                c.line(hx-2,hy+1,0,hy+3,self.effect)
            elif self.jaw:
                c.path('A',hx-1,hy,0,hy+1,0,hy+2)
                if self.heavy or 'mandible' in self.n or self.has('AT_CLAW'):
                    c.path('A',hx,hy+1,hx-1,hy+3,0,hy+3)
                c.dot(1,hy+1,self.effect)
            hw = 5+int(bool(self.heavy) or f=='fly')
            self.plate(hx-2,hy-2,hw,5+self.big)
            self.eye(hx-1,hy)
            if self.royal:
                self.crown(hx-2,hy-4)
            elif self.heavy:
                c.stamp(hx-2,hy-3,'.XXX./YZZZY/AAAAA',self.h+self.b+self.d)
                if 'samurai' in self.n:
                    c.stamp(hx-2,hy-5,'H...H/.HXH./..X..')
            if self.jaw and not self.needle:
                c.dot(0,hy+1,self.effect)
                if self.has('M1_TUNNEL','AT_CLAW') or 'mandible' in self.n:
                    c.path('N',0,hy+2,1,hy+3,2,hy+2)
        if self.f=='xan' and 'priest' in self.n:
            c.stamp(hx-2,hy-5,'..X../.XNX./.NXN./.XXX.')
        if self.has('AT_BREA','AT_SPIT') and self.head and not self.needle:
            c.path(self.effect,hx-1,hy+1,0,hy+2,0,hy+3)
        name = 'insect' if f in ('odd','burrower') else f
        return name + ' in profile with ' + ('a piercing mouthpart' if self.needle and self.head else 'a banded abdomen' if bee else 'a high folded jumping leg' if hopper else 'a narrow waist') + (' and a pointed sting' if self.sting else '')


    def dorsal(self):
        """Dorsal aspect. Hip pairs emerge on either side of the thorax."""
        c,r,f = self.c,self.r,self.f
        x = r.choice((7,8))
        y = r.randint(6,8)
        hard = f in ('beetle','roach','tick','louse','termite')
        chip = f == 'logic'
        ant = f == 'ant'
        tall = self.sting and not hard
        horn = 'stag' in self.n or 'rhino' in self.n or 'weevil' in self.n
        cap = 3 if horn or self.royal else r.randint(1,3)
        if self.legs:
            knees = [r.randint(4,6),r.randint(5,7),r.randint(5,7)]
            angles = [r.randint(1,5),r.randint(0,3),r.randint(1,4)]
            for d in (-1,1):
                for i in range(4 if f=='tick' else 3):
                    off = i-1
                    hip = y+off*2
                    k = knees[i%3]
                    j = max(1,min(14,hip+off*r.randint(0,2)))
                    reach = min(7,k+r.choice((-1,0,1,2)))
                    toe = min(15,max(0,j+angles[i%3]*(off or d)))
                    if chip:
                        c.path('A',x,hip,x+d*k,hip,x+d*k,toe,x+d*reach,toe)
                        c.dot(x+d*k,hip,self.a)
                    else:
                        self.leg(x,hip,x+d*k,j,x+d*reach,toe)
                        if self.has('AT_CLAW','AT_HUGS','AT_SCRA') and not i:
                            c.line(x+d*reach,toe,x+d*(reach-2),toe,self.d)
        if self.wing and not hard:
            for d in (-1,1):
                high = r.randint(0,3)
                c.path('A',x,y,x+d*5,high,x+d*7,high+2,x,y+1)
                c.line(x+d*5,high+1,x,y,'P')
                c.line(x+d*6,high+2,x,y+1,'Z')
        if tall:
            c.line(x,11,x,15,'A')
            c.dot(x,14,self.effect)
        if self.head:
            if horn:
                if 'stag' in self.n:
                    c.stamp(x-4,0,'A.A...A.A/AXA...AXA/.AXA.AXA./..AAXAA..',self.b)
                else:
                    c.stamp(x-1,0,'.A./.XA/AXA/AXA',self.h)
            elif not self.royal:
                for d in (-1,1):
                    j = r.randint(0,cap)
                    far = r.randint(3,7 if f=='roach' else 5)
                    c.path('A',x,cap+2,x+d*2,j,x+d*far,max(j-1,0))
                    c.dot(x+d*far,max(j-1,0),self.d)
                    if self.jaw:
                        c.line(x+d,cap+1,x+d,cap-1,'A')
        if chip:
            w = r.randint(5,9)
            h = r.randint(5,8)
            left = x-w//2
            c.box(left,y-1,w,h,'A')
            c.box(left+1,y,w-2,h-2,self.b)
            c.path(self.h,left+1,y+h-3,left+1,y,x,y)
            if 'diagonal' in self.n:
                c.line(left+1,y,left+w-2,y+h-3,self.effect)
            else:
                c.path('A',x-1,y+1,x+1,y+1,x+1,y+2,x,y+2,x,y+h-2)
                c.dot(x,y+1,self.effect)
        elif hard:
            w = r.randint(7,10)+self.big
            if f in ('roach','louse','termite'):
                w = r.randint(5,7)
            if f == 'tick':
                w = r.randint(9,11)
            top = y-r.randint(1,3)
            h = r.randint(13,15)-top+1
            left = x-w//2
            self.plate(left,top,w,h)
            if f in ('louse','termite') or self.n=='trilobite':
                for j in range(top+3,top+h-1,2):
                    for i in range(left+1,left+w-1):
                        if c.get(i,j) not in ('A','M'):
                            c.dot(i,j,self.d)
            elif f!='tick':
                c.line(x,top+1,x,top+h-2,'A')
                c.line(x+1,top+2,x+1,top+h-3,self.a)
                if 'ladybug' in self.n:
                    for d in (-1,1):
                        c.dot(x+d*2,top+2,'A')
                        c.dot(x+d*2,top+5,'A')
            if self.m.get('_wild'):self.m['_wild'].shell(c,left,top,w,h,f,True)
            if f in ('beetle','roach') and self.head:
                self.plate(x-w//2+1,top-1,w-1,4)
        else:
            w = (r.randint(4,6) if ant else r.randint(5,8)) + self.big
            top = y+r.choice((0,1,2))
            h = max(4, (14 if tall else 16)-top-r.randrange(2))
            if ant:
                c.line(x,y-1,x,top+1,self.d)
                self.plate(x-2,y-2,5,5)
            elif self.has('M1_AMORPHOUS') or not self.legs:
                for d in (-1,1):
                    c.path(self.d,x,y+3,x+4*d,y+2,x+6*d,y+5,x+7*d,y+4)
            self.plate(x-w//2,top,w,h)
            if 'healing' in self.n:
                c.stamp(x-1,top+1,'.N./NNN/.N.')
            elif self.has('AT_BOOM','AT_EXPL','AT_MAGC','AT_BEAM'):
                c.stamp(x-1,top+1,'.X./XYX/.X.', self.effect+'N')
            elif not ant and h>=5:
                c.path(self.d,x-2,top+2,x,top+3,x+2,top+2)
        if self.m.get('_wild') and not chip and not hard:
            self.m['_wild'].shell(c,x-w//2,top,w,h,f,True)
        if self.head:
            w = r.randint(5,7) + self.big
            h = 5 if cap==1 or ant else 4
            c.line(x,cap+2,x,y+1,'A')
            self.plate(x-w//2,cap,w,h)
            if self.eyes:
                for d in (-1,1):
                    c.dot(x+d*(w//2-1),cap+1,self.iris)
                    c.dot(x+d*(w//2-1),cap+2,'A')
            if self.royal:
                self.crown(x-2,cap-2)
            elif self.heavy and cap>=2:
                c.stamp(x-2,cap-2,'.YYY./XZZZX',self.b+self.h+self.d)
        if self.n=='trilobite':
            return 'Ribbed trilobite carapace with a row of paired feet'
        if chip:
            return 'Grid crawler with a rectangular circuit case and right-angle traces'
        if hard:
            return f+' with '+('a projecting horn' if horn else 'a broad domed shield' if f=='tick' else 'a segmented back' if f in ('termite','louse') else 'a central seam between the wing covers')
        return ('Ant' if ant else 'Bug')+' from above with '+('an exposed sting' if tall else 'splayed jointed legs' if self.legs else 'a lobed body')

    def spread(self):
        c,r,f = self.c,self.r,self.f
        x = r.choice((7,8))
        dragon = f=='dragonfly'
        front = r.randint(0,2)
        y = front+4
        reach = 7
        tips = [r.randint(0,4 if dragon else 2),r.randint(y+1,11 if dragon else 14)]
        if self.legs:
            for d in (-1,1):
                c.path('A',x,y,x+d*3,y+1,x+d*4,y+4)
                c.path('A',x,y+1,x+d*2,y+3,x+d*2,y+r.randint(5,7))
        for i in (1,0):
            span = reach - (r.randrange(2) if dragon else i)
            thickness = r.choice((1,1,2)) if dragon else r.randint(3,4)
            for d in (-1,1):
                for j in range(span,0,-1):
                    mid = y+i+round((tips[i]-y)*j/span)
                    w = min(thickness,j,span-j+1)
                    edge = x+j*d
                    c.line(edge,mid-w,edge,mid+w,'A')
                    tint = 'Z' if dragon else self.a if i else self.b
                    c.line(edge,mid-w+1,edge,mid+w-1,tint)
                    c.dot(edge,mid,'P' if dragon else self.d)
                    if dragon and j==span-1:
                        c.dot(edge,mid,self.b)
                    elif not dragon and j==span-2:
                        c.stamp(edge-1,mid-1,'.A./AXA/.A.',self.effect if i else self.h)
        if dragon:
            sway = r.randint(-2,2)
            for i in range(y,16):
                dx=x+round(sway*(i-y)/(15-y))
                c.line(dx-1,i,dx+int(i<14),i,'A')
                c.dot(dx,i,self.b if i%3 else self.h)
            self.plate(x-2,y-2,5,5)
            self.plate(x-3,front,7,4)
            for d in (-1,1):
                c.dot(x+2*d,front+1,'N')
                c.dot(x+2*d,front+2,self.effect)
            return 'Dragonfly with four veined wings and a long jointed tail'
        for d in (-1,1):
            c.line(x,y,x+d*3,0,'A')
            if f=='moth':
                c.line(x+d,2,x+d*4,1,self.h)
        self.plate(x-1,y-1,3,8)
        self.plate(x-2,y-3,5,4)
        return f+' with '+('feathered feelers' if f=='moth' else 'clubbed feelers')+' and eyespots on spread wings'

    def coil(self):
        c,r = self.c,self.r
        y = r.randint(5,10)
        dy = r.choice((-1,1))
        bend = r.randint(2,5)
        size0 = r.randint(4,6)
        slope = r.randint(-3,3)
        for i in range(5,-1,-1):
            size = min(size0+1,16-1-2*i) + (i==0) - int(i in (3,4))
            x = 1+2*i
            j = y - size//2 + round(dy*bend*(1-abs(i-2.5)/2.5)+slope*i/5)
            j = min(16-size,max(0,j))
            self.plate(x,j,size,size)
            if i==0:
                self.eye(x+1,j+2)
                c.line(0,j+2,x,j+3,'A')
            if self.legs and i<5:
                c.line(x+2,j+size-1,x+1,j+size,'A')
        return 'Curled profile with overlapping rings and a broad feeding end'

    def upright(self):
        c,r,f = self.c,self.r,self.f
        x = r.choice((6,7,8))
        y = r.randint(6,8)
        if self.wing or f=='migo':
            self.wingpair(x,y,True)
        if not self.legs:
            for d in (-1,1):
                c.path(self.d,x,y+1,x+d*r.randint(3,5),y+r.randint(2,4),x+d*r.randint(2,6),r.randint(12,15))
        if self.legs:
            for d in (-1,1):
                k = x+d*r.randint(1,3)
                toe = x+d*r.randint(2,5)
                self.leg(x,y+2,k,12,toe,14)
                c.line(toe,14,toe-1,15,'A')
                if f=='mantis':
                    j = r.randint(1,4)
                    c.path('A',x,y,x+6*d,y+1,x+5*d,j,x+3*d,j+3)
                    c.line(x+5*d,j,x+4*d,j+2,self.h)
                else:
                    j = r.randint(4,11)
                    self.leg(x,y,x+4*d,y+2,x+5*d,j)
                    if f=='migo' or self.has('AT_CLAW'):
                        c.stamp(x+5*d-1,j-2,'X.X/XAX/.X.',self.b)
        self.plate(x-2,y-1,5,6)
        if f=='migo':
            for dx,dy in ((-2,0),(2,0),(0,-1)):
                self.plate(x+dx-1,y-5+dy,4,4,self.a)
                c.line(x+dx,y-2+dy,x+dx+1,y+1,self.h)
            if self.royal:
                self.crown(x-2,0)
            return 'Fungal flier with a three-lobed head, tendrils and pincers'
        if f=='mantis':
            c.stamp(x-3,y-6,'A.....A/.AXXXA./AXXXXXA/ANXXXNA/..AXA../...A...',self.b)
            return 'Mantis poised upright with hooked grasping forelegs'
        if self.head:
            self.plate(x-2,y-5,5,5)
            self.eye(x-1,y-3)
            if self.royal:
                self.crown(x-2,y-7)
            if self.heavy or 'player' in self.n:
                c.stamp(x-2,y-5,'.XXX./XYYXX/ABBAA',self.b+self.h)
        return 'Upright figure in a short carapace coat'

    def terminal(self):
        c,r = self.c,self.r
        if self.f=='disk':
            w = r.randint(10,14)
            h = r.randint(10,14)
            self.plate((16-w)//2,(16-h)//2,w,h)
            if 'hammer' in self.n:
                c.stamp(0,1,'AAAAAAA/APPPPPA/AQAAPQA/...J.../...J.../...J.../...J...')
            elif 'impact' in self.n:
                c.stamp(11,0,'..H.H/C.HH./.HHCC/H.HH./..C.H')
            self.plate(4,3,9,9,'P','Q')
            c.oval(7,6,3,3,self.b,'A')
            c.line(4,12,r.randint(5,8),7,'N')
            c.line(3,12,6,12,self.a)
            return 'Disk drive with a silver platter and swinging read arm'
        phone = 'phone' in self.n
        w,h = (7,12) if phone else (r.randint(9,12),r.randint(7,10))
        x,y = (16-w)//2, r.randint(1,3)
        if self.legs and not phone:
            for d in (-1,1):
                for j in range(2):
                    self.leg(7,y+h-2,7+d*(4+j*2),y+h-1,7+d*r.randint(3,7),r.randint(12,15))
        elif not phone:
            c.box(6,y+h,4,2,'A')
            c.box(4,y+h+2,8,1,self.d)
        c.box(x,y,w,h,'A')
        c.box(x+1,y+1,w-2,h-2,self.b)
        c.box(x+2,y+2,w-4,h-4,'A')
        c.line(x+1,y+1,x+w-2,y+1,self.h)
        c.line(x+1,y+h-2,x+w-2,y+h-2,self.d)
        if self.f=='error':
            c.stamp(7,y+2,'X/X/./X',self.effect if self.effect!='A' else 'D')
            for d in (-1,1):
                k=r.randint(2,6)
                c.path(self.d,7+d*2,y,7+d*k,0,7+d*7,r.randint(1,6))
            return 'Antennaed error terminal flashing a warning'
        if phone:
            c.stamp(6,y+3,'Z.Z/.Z./Z.Z/.../XX./.../.Q.',self.h+'NZ')
        else:
            c.stamp(x+2,y+2,'X../.X./X..',self.h)
            c.line(x+5,y+4,x+w-3,y+4,'N')
        return 'Mobile terminal with a lit command prompt' if not phone else 'Tall handset with a failed display'

    def cloud(self):
        c,r = self.c,self.r
        for x,y in ((1,1),(9,1),(5,6),(1,10),(9,10)):
            x+=r.randint(-1,1)
            y+=r.choice((-1,0,1))
            c.stamp(x,y,r.choice(('Z...Z/.Y.Y./.AXA./A.X.A/.A.A.', 'Y...Y/.YXY./.AXA./A.X.A/..A..')), self.b+self.h+'Z')
        return 'A swarm of five separately winged insects'

    def quadruped(self):
        c,r = self.c,self.r
        cattle = 'cattle' in self.n
        for x in (4,6,10,12):
            c.line(x,9,x+r.randint(-1,1),13,'A')
        c.path('A',11,8,14,6,15,3 if 'cat' in self.n else 9)
        self.plate(3,5,11,6)
        self.plate(0,4,7,6)
        self.eye(2,6)
        c.stamp(1,2, 'X...X/.XYX.' if cattle else 'A...A/XA.AX',self.b+self.h)
        if not cattle:
            c.stamp(7,6,'AAA/AXA/AAA',self.effect)
        return 'Horned bovine' if cattle else 'Mechanical '+self.n[:-3]+' with a recessed power cell'

    def oddity(self):
        c,r,n = self.c,self.r,self.n
        pal = self.b+self.h+self.d
        if n=='old pants':
            c.stamp(2,2,'AAAAAAAAAAA/AXXXYZYXXXA/AXAXXAXXAXA/AXXXZAZXXXA/AXXZAAAZXXA/AXXZAXAZXXA/AXXZAAAZXXA/AXXZA.AZXXA/AXXZA.AZXXA/AYYYA.AYYYA/AAAAA.AAAAA',pal)
            return 'Frayed trousers with two cuffs and a belt buckle'
        if n=='unexpected banner':
            c.line(3,1,3,15,'J')
            c.stamp(2,1,'.H./.XXXAXXXXXA/.XHXXXXXAA/.XXHXHXA/.XXXXXAXA/.XXXXXXXXA/.XXXXAXXXXA',pal)
            return 'Forked banner flying from a pole'
        if 'condor' in n:
            for d in (-1,1):
                for k in range(6):
                    height = (1 if 'automated' in n else 4)+k//2
                    c.line(7+d*(7-k),height,7+d*(6-k),9,'A')
                    c.line(7+d*(7-k),height,7+d*(6-k),7+r.randint(0,1),self.b)
            self.plate(5,5,5,8)
            c.stamp(4,4,'.XXX/XAXX/HXXX',pal)
            return 'Condor with a hooked bill and raised flight feathers'
        if n=='microscopic space fleet':
            for x,y in ((0,2),(10,2),(5,6),(0,10),(10,10)):
                c.stamp(x,y,'..Y../.AXA./AXXXA/XAZAX/..C..',pal)
            return 'Five tiny craft flying in formation'
        if 'sneaker' in n:
            c.stamp(1,5,'.......AAAAA/......AXRRXA/.....AXYYXXA/....AXAYXXXA/.AAAXAXXZZXA/AXXXXXZZZZZA/AYYYYYYYYYYA/.AAAAAAAAAA.',pal)
            return 'Worn high-top sneaker with a thick sole and laces'
        if n=='super bottle':
            c.stamp(4,1,'..AAA../..XZX../..ANA../..AXA../.AXXXA./AXYXXXA/AXYXXXA/AXYXXXA/AXXXXZA/AXXXZZA/.AAAAA.',pal)
            return 'Sealed red bottle with a glass highlight'
        if n=='dark dome':
            self.plate(1,3,14,14)
            c.box(0,11,16,5,'M')
            c.box(1,11,14,2,'A')
            c.box(3,11,10,1,self.a)
            return 'Heavy low dome on a raised lip'
        engine = n=='locomotive'
        x = 8 if engine else r.randint(3,5)
        c.box(x,3,6,6,'A')
        c.box(x+1,4,4,3,'P')
        c.box(1,7,14,5,'A')
        c.box(2,8,12,3,self.b)
        c.box(1,8,2,1,'H')
        if engine:
            c.stamp(2,3,'AAA/.X./.X./.X.',pal)
        for k in (2,10):
            self.plate(k,10,4,4,'Q','R')
        return 'Locomotive with a smokestack' if engine else 'Low motorcar with a raised cab'

    def gear(self):
        """Show guaranteed carried implements where their outline fits."""
        c = self.c
        g = set(self.m['gear'])
        if not g:
            return ''
        if any(re.search('RIFLE|GUN|BLASTER|KALASHNIKOV|PISTOL', v) for v in g):
            pos = max(j for j in range(14) if any(c.get(i,j)!='M' for i in range(8)))
            c.stamp(0,min(10,pos),'...AA...../APPPPPAAA./AAAAARJJJ/....AR..A')
            return 'carrying a firearm'
        if g & {'QATAR','SPIKE','LOWER_ARM_BLADE','LASER_POLE'}:
            c.stamp(0,10,'....NA/...NA/..PA/.RA/.X')
            return 'with a long point'
        if 'CARCOSAN_STING' in g:
            c.stamp(1,10,'..A...A/..X..A./APPPPP./..X..A./..A...A')
            return 'with a compact bolt launcher'
        if 'LASER_SWATTER' in g:
            c.stamp(0,1,'AAAA/APPA/APPA/AAAA/..P/..P/..P/..P/..P')
            return 'with a swatter'
        if 'SLING' in g or 'CHITIN_WHIP' in g:
            c.path('J',1,5,0,7,2,10,4,10)
            c.dot(1,5,'P')
            return 'with a coiled lash' if 'CHITIN_WHIP' in g else 'with a loaded sling'
        if 'LEATHER_SADDLE' in g:
            c.stamp(8,5,'K..K/JKKJ/.JJ.')
            return 'with a brown saddle'
        if g & {'AKLYS','BLOW_AKLYS','WAN_PARALYSIS'}:
            c.path('J',1,5,3,9,5,10)
            c.oval(0,3,4,4,'P','A')
            return 'with a tipped wand' if 'WAN_PARALYSIS' in g else 'with a throwing club'
        if any(v.startswith('SCR_') for v in g):
            c.stamp(1,9,'AAAA/ANNA/ANNA/AOAA')
            return 'with a scroll'
        return ''

    def build(self):
        f = self.f
        if f in ('terminal','disk','error'):
            return self.terminal()
        if f == 'oddity':
            return self.oddity()
        if f == 'quadruped':
            return self.quadruped()
        if f == 'swarm':
            return self.cloud()
        if f in ('migo','mantis','upright') or (f=='odd' and self.head and self.has('M1_HUMANOID')):
            return self.upright()
        if f in ('dragonfly','butterfly','moth'):
            return self.spread()
        if f=='larva':
            return self.coil()
        if f in ('termite','logic','beetle','roach','louse','tick') or not self.head:
            return self.dorsal()
        if f in ('ant','odd','burrower') and not self.wing and not self.m['gear'] and self.r.random() < (0.23 if f=='ant' else 0.57):
            return self.dorsal()
        return self.profile()


def draw(m, attempt):
    insect = Insect(m, attempt)
    note = insect.build()
    gear = insect.gear()
    if gear:
        note += ' ' + gear
    return insect.c.tile(), note[0].upper()+note[1:] + '.'

