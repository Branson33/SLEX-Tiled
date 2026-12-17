"""Side views, swimming poses and reef life for S_EEL and S_FLYFISH."""
from .paws import Canvas, colors, rng, ANSI
import re


def limit(x, lo=1, hi=14):
    return max(lo, min(x, hi))


class Marine(Canvas):
    def __init__(self, m, attempt):
        super().__init__()
        self.m = m
        self.r = rng(m, attempt)
        self.choice = self.r.choice
        self.roll = self.r.randint
        self.flags = set(m['flags'])
        self.shape = m['form']['shape']
        # Jonadab's word strings need anatomical inference, not animal name matching.
        self.name = '' if 'M5_JONADAB' in self.flags else m['name'].lower()
        self.lex=frozenset(re.findall(r'[a-z]+',self.name))
        self.size = min(4, m['size'])
        self.base, self.sh, self.hi, self.ac = colors(m)
        self.inks = m['design']['inks']
        self.attack = {word for a in m['attacks'] for word in a[:2]}
        self.fly = 'M1_FLY' in self.flags or self.named('flying', 'winged', 'jumping')
        self.blind = 'M1_NOEYES' in self.flags or 'M1_NOHEAD' in self.flags
        self.crown = bool(re.search(r'\b(king|queen|princess|lord of)\b', self.name))
        for ability, ink in [('AD_ELEC', 'H'), ('AD_FIRE', 'C'), ('AD_LAVA', 'D'),
                             ('AD_COLD', 'Z'), ('AD_ACID', 'G'), ('AD_DRST', 'F'),
                             ('AD_POIS', 'T'), ('AD_DRLI', 'Y')]:
            if ability in self.attack:
                self.ac = ink
                break

    def named(self, *parts):
        if not self.m.get('_wild'):return any(s in self.name for s in parts)
        short={'gar','jack','lord','eye','eel','fin','rat','king','queen'}
        if 'lord' in parts and 'deathlord' in self.lex:return True
        if 'eye' in parts and 'eyer' in self.lex:return True
        return any((s in self.lex or (s=='eel' and any(t in self.lex for t in ('slateel','wereeel')))) if s in short else s in self.name for s in parts)

    def has(self, *parts):
        return any(s in self.attack for s in parts)

    def eye(self, x, y, big=False):
        if self.blind:
            return
        if self.named('dead fish'):
            self.stamp(x-1, y-1, 'A.A/.A./A.A')
        elif big:
            self.stamp(x-1, y-1, '.NN./NAXN/.NN.', self.ac)
        else:
            self.dot(x, y, 'A')
            self.dot(x+1, y, 'N')

    def fin(self, x, y, u, v, tx, ty, ink=None, rim=None):
        """Taper from a continuous root to the tip, then light one edge."""
        tx, ty = limit(tx), limit(ty)
        n = max(abs(u-x), abs(v-y), 1)
        for i in range(n+1):
            self.line(round(x+(u-x)*i/n), round(y+(v-y)*i/n), tx, ty, ink or self.base)
        self.line(x, y, tx, ty, rim or self.hi)

    def sail(self, x, y, side=1):
        # Enlarged flying-fish pectoral fin with individually projecting rays.
        high = self.roll(1, 3)
        reach = self.roll(4, 7)
        tip = limit(x + side*reach)
        span = self.roll(2, 5)
        self.fin(x, y, tip, high+span, tip-side*self.roll(0, 2), high, self.sh, self.base)
        self.fin(tip, high, tip, high+span-1, x, y, self.base, self.hi)
        self.line(x, y, tip, high+span, self.sh)
        self.line(x, y, tip, high+span//2, self.hi)

    def fish(self):
        b, d, h, a = self.base, self.sh, self.hi, self.ac
        n, hit, pick, roll = self.named, self.has, self.choice, self.roll
        shark = self.shape in ('shark', 'hammerhead') or n('shark', 'barracuda', 'harracuda')
        whale = self.shape == 'whale' or n('narwhal', 'orca', 'swallowhale')
        dolphin = self.shape == 'dolphin' or n('ichthyosaur')
        bill = n('sword', 'scimitar', 'marlin', 'saber', 'garfish', 'narwhal', 'spear', 'big bill')
        spiny = n('puffer', 'buffer', 'fugu', 'globefish', 'ballfish', 'thornfish', 'sculpin', 'rockfish')
        roundfish = spiny or n('piranha', 'pirahna', 'moonfish', 'sunfish', 'bream', 'goldfish', 'porgy')
        sliver = n('pike', 'sardine', 'flat fish', 'flatfish', 'flounder', 'remora', 'dartfish', 'wasagi')
        long = shark or dolphin or sliver or n('tuna', 'bonito', 'mackerel', 'salmon', 'trout')
        fang = shark or n('piranh', 'pirahn', 'bite', 'tooth', 'vampir', 'slaughter', 'biting', 'teeth')
        wing = self.fly
        size = self.size
        # Choose length, lateral compression and angle of the caudal peduncle.
        left = (5 if bill else 3 if dolphin else 1 if long or whale or size>=3 else roll(1, 3-size//2))
        right = 14 if size>=2 or bill or long or whale else roll(12, 14)
        root = max(left+5, right - (2 if long else roll(2, 4)))
        root = min(root, right-2)
        w = root-left
        r = (2 if sliver else 4 if whale else 2+roll(0, 1) if long
             else 3+roll(0, 1) if roundfish and size>0 else 2+roll(0, 1)+(size>=3))
        y = roll(8, 9) if wing else roll(6, 9)
        ty = limit(y+roll(-3, 3), 4, 11)
        peak = left + (w//2 if roundfish else roll(max(2, w//4), max(2, w//2)))
        top = y-r
        bottom = y+r
        fin = next((col for word, col in [('blackfin', 'A'), ('yellowfin', 'H'), ('bluefin', 'E')]
                    if n(word)), b)
        fan = n('goldfish', 'carp', 'koi', 'goby') or (not long and not whale and pick([False, False, True]))
        upper = limit(ty-roll(2, 5) - int(shark))
        lower = limit(ty+roll(2, 5))
        if whale or dolphin:
            ty = min(ty, 7)
            self.fin(root-1, y+1, root+1, ty+1, root, ty-3, d, b)
            self.fin(root, y, root, ty+1, right, ty-2, b, h)
            self.line(root, ty, right, ty-1, d)
            tail = 'Raised flukes'
        elif fan:
            self.fin(right, upper, right, lower, root, ty, b, h)
            self.path(d, right, lower, root, ty, right, ty)
            tail = 'Flared fan tail'
        else:
            self.fin(root-1, ty-1, root+1, ty, right, upper, fin, h)
            self.fin(root, ty, root+1, ty+1, right, lower, d, fin)
            tail = 'Forked tail'
        if wing:
            self.sail(peak, y)
        elif spiny:
            for pos in range(peak-2, root, 2):
                self.line(pos, y, pos+1, limit(top-roll(1, 3)), a)
                self.line(pos, y, pos+1, limit(bottom+roll(0, 2)), h)
        elif not whale or n('killer', 'fin whale', 'orca'):
            length = roll(2, 4)
            dx = roll(1, 3)
            if shark or dolphin or n('orca', 'killer'):
                self.fin(peak, top+1, peak+3, y-1, peak+2, top-3, d, fin)
            elif n('bass', 'rock fish', 'prehistoric', 'mackerel') or hit('AT_STNG'):
                for i in range(3):
                    self.fin(peak+i, y-1, peak+i+2, y-1, peak+i+dx, top-3+i, d, fin)
            else:
                self.fin(peak-1, y, min(peak+length, root), y, peak+dx, top-roll(1, 3), fin, h)
        if hit('AT_BOOM', 'AT_EXPL') or n('bomb fish'):
            self.path('J', peak, y, peak, top-1, peak-2, limit(top-2))
            self.dot(peak-2, limit(top-2), 'H')
        if n('legged'):
            for x, step in [(peak-1, -1), (peak+2, 1)]:
                self.path(b, x, y, x+step, 13, x+step-1, 14)
        else:
            self.fin(peak, y, peak+3, y, peak+roll(1, 5), bottom+roll(1, 3), d, b)
        # Continuous body sections taper asymmetrically into the moving tail.
        broad = whale or roundfish
        for x in range(left, root+1):
            if x<=peak:
                t = (peak-x)/max(1, peak-left)
                height = round(r*(1-t*t)**.5) if broad else round(r*(1-t*.8))
                cy = y
            else:
                t = (x-peak)/max(1, root-peak)
                height = round(r*(1-t**(2 if broad else 1.35)))
                cy = y + round((ty-y)*t*t)
            height = max(1, height)
            low, high = cy+height, cy-height
            self.line(x, high, x, low, b)
            self.dot(x, low, 'N' if shark or whale or dolphin else d)
            if height>1:
                self.dot(x, high, h)
                if height>=3:
                    self.dot(x, low-1, 'O' if shark or dolphin else d)
            if x>peak and height>1:
                if n('lined', 'rainbow', 'yruas', 'bonito', 'striped') or len(self.inks)>2:
                    self.dot(x, cy, self.inks[(x-peak)%len(self.inks)] if len(self.inks)>2 else h)
                elif n('spotted', 'koi', 'camo', 'tiger', 'mackerel', 'salmon', 'trout') and x%2:
                    self.line(x, high, x, high+1, a if n('koi') else d)
        if self.m.get('_wild'):self.m['_wild'].shoal(self,peak,root,y,ty,r,whale,shark or dolphin,wing)
        self.path(d, peak, y-1, peak, y+1, peak+1, bottom-1)
        self.line(peak+1, y, min(peak+3, root), y+1, h)
        if fin!=b:
            self.line(peak+1, top, peak+2, top-1, fin)
        if bill:
            self.line(1, y, left, y, 'O')
            self.line(2, y+1, left, y+1, 'Q')
            if n('narwhal'):
                self.dot(3, y, 'J')
            if n('shield'):
                self.stamp(peak, y, 'XXX/XYX/.X.', 'XH')
            feature = 'long projecting bill' if not n('narwhal') else 'spiral ivory tusk'
        elif dolphin:
            self.line(1, y, left+1, y, b)
            self.line(2, y+1, left+1, y+1, h)
            feature = 'slender beak'
        elif fang or hit('AT_ENGL') or (hit('AT_BITE') and size>1 and r>2):
            self.box(left, y+1, 4, 2, 'A')
            self.line(left, y+3, left+3, y+3, b)
            self.dot(left, y+1, 'N')
            self.dot(left+2, y+1, 'N')
            self.dot(left+1, y+2, 'N')
            feature = 'open toothed jaw'
        else:
            self.line(left, y+1, left+1+int(whale), y+1, 'A')
            feature = 'rounded body' if broad else 'tapered body'
        if n('catfish', 'carp', 'koi'):
            self.path(h, left+1, y+2, left, y+3, 1, y+4)
            self.line(left+2, y+2, left+2, y+4, d)
            feature = 'trailing barbels'
        if n('hammerhead'):
            self.box(left, y-4, 2, 8, b)
            self.eye(left, y-4)
            self.eye(left, y+3)
            feature = 'wide hammer snout'
        elif n('sunglasses', 'visor'):
            self.stamp(left, y-2, 'AAAA/AZAA/.AAA')
            feature = 'dark visor'
        else:
            self.eye(left+1, y-1, hit('AT_GAZE') or n('eye', 'stargazer'))
        if wing:
            feature += ' and raised flight fin'
        elif spiny:
            feature += ' and radiating spines'
        return tail+' with '+feature+'.'

    def eel(self):
        b, d, h, a = self.base, self.sh, self.hi, self.ac
        n, hit, roll = self.named, self.has, self.roll
        tiny = self.size<=1
        larva = n('larva', 'tadpole', 'polimag', 'poliwag', 'leech', 'borer')
        seal = self.shape in ('hound', 'rat') or n('seel', 'dewgong', 'merlion')
        horse = self.shape in ('horse', 'seahorse') or n('horsea', 'seadra', 'kingdra')
        tentacle = n('tentacle')
        dragon = n('dragon', 'lizard', 'gyarados', 'raptor', 'hydra')
        electric = n('shock', 'electr', 'jolt') or hit('AD_ELEC')
        head = 2 if tiny else 1
        w = 4 if tiny else roll(5, 6)
        height = 4 if tiny else roll(4, 6)
        y = roll(5, 7) if not self.fly else roll(7, 9)
        if horse:
            head, y, w, height = roll(3,5), roll(4,5), roll(4,5), roll(4,5)
        if tentacle:
            head = roll(1, 4)
        x = head+w-2
        # Spine passes down to the tail. Each bend tapers toward the next.
        end = roll(12, 13) if tiny else roll(13, 14)
        up = roll(2, 5)
        down = roll(10, 12) if tiny else roll(11, 13)
        mid = roll(8, 10)
        pose = -1 if horse else self.choice([0, 1, 2, 3, 4, 5] if not seal else [0, 1, 4])
        if larva:
            pose = self.choice([0, 1, 3, 4])
        if pose==-1:
            hip = roll(4,7)
            spine = [(x,y),(x+2,y+2),(hip,y+4),(hip,11),(hip+2,13),(end,13),
                     (end,10),(end-2,9),(end-3,11)]
            desc = 'Spiral tail'
        elif pose==0:
            spine = [(x,y),(x+2,y+2),(mid,down),(end-2,down),(end,down-3),(end,up)]
            desc = 'Upswept tail'
        elif pose==1:
            spine = [(x,y),(mid-1,down-2),(mid+1,down-2),(end-1,y),(end,up),(14,up+2)]
            desc = 'Hooked tail'
        elif pose==2:
            spine = [(x,y),(mid,y),(end,down-3),(end-1,down),(mid-1,down),(head+1,down-1),(head,down-3)]
            desc = 'Reverse coil'
        elif pose==3:
            spine = [(x,y),(x+2,y),(mid,up),(end-2,up),(end,down-2),(end-2,down)]
            desc = 'Arched back'
        elif pose==4:
            spine = [(x,y),(x+1,y+2),(mid,down),(end-2,down),(end,down-2),(14,down-3)]
            desc = 'Low sloping tail'
        else:
            spine = [(x,y),(mid-1,y+1),(x,down-2),(x+2,down),(end-1,down),(end,down-3),(end-2,down-4)]
            desc = 'S-shaped coil'
        if self.fly:
            self.sail(x+1,y+1)
        elif dragon or hit('AT_STNG') or electric:
            for i in range(2):
                u, v = spine[i+1]
                self.fin(u-1, v, u+1, v, u+1, v-3, b, 'H' if electric else a)
        if seal or horse or hit('AT_LASH') or n('tadpole'):
            u, v = spine[-1]
            if not horse:
                self.fin(u, v, u-2, v+1, u-3, v-2, b, h)
                self.fin(u, v, u-1, v, 14, v-3, d, b)
            else:
                self.fin(x, y+4, x+1, y+6, roll(11,14), roll(4,7), b, h)
        thick = 1 if larva else 2 if tiny else 3 if self.size<4 else 4
        if horse:
            thick = 3
        if seal:
            thick = 5
        for i, ((u,v), (j,k)) in enumerate(zip(spine, spine[1:])):
            radius = max(1, thick - round(i*thick/(len(spine)-1)))
            steps = max(1, abs(j-u), abs(k-v))
            for t in range(steps+1):
                px, py = round(u+(j-u)*t/steps), round(v+(k-v)*t/steps)
                for dx in range(-((radius-1)//2), radius//2+1):
                    self.line(limit(px+dx), limit(py-radius//2), limit(px+dx),
                              limit(py+radius//2), d if radius>1 else b)
        for i, ((u,v), (j,k)) in enumerate(zip(spine, spine[1:])):
            self.line(u,v,j,k, b if i+2<len(spine) else h)
            if i+2<len(spine) and not larva:
                self.line(u,v-1,j,k-1,h if i%2==0 or not electric else 'H')
        if self.m.get('_wild'):self.m['_wild'].ribbon(self,spine,thick,horse,electric)
        if tentacle:
            for u,v in spine[:3]:
                self.dot(u,v+1,'O')
            self.fin(head,y,x,y+1,head,y-3,b,h)
            return desc+' with a tapered tip and suckers.'
        if seal or horse or dragon or n('large eel', 'greater eel'):
            self.fin(x, y+2, x+3, y+3, x-1, y+6, b, h)
            self.line(x+1, y+3, x+2, y+5, d)
        if n('hydra'):
            for j,k in [(4,2), (2,12)]:
                self.line(x+2, y, j,k,b)
                self.oval(j-1,k-1,4,3,b,d)
                self.eye(j,k)
        if n('leech swarm', 'school eel'):
            y2 = 2 if y>6 else 14
            self.path(b, 1,y2,3,y2,5,y2-1,7,y2)
            self.dot(1,y2-1,h)
        if n('multitentacled') or hit('AT_TENT'):
            for i in range(3):
                self.path(b,head+i,y,head+i,y+3+i,head+i+1,y+4+i)
        if dragon or horse or hit('AT_BUTT'):
            self.fin(head+1,y-1,x,y,head+w,y-height//2-2,b,a)
        if self.m.get('_wild') and 'M1_NOHEAD' in self.flags:
            self.line(x-1,y,x+1,y,b)
            return 'Tapered headless swimmer.'
        if self.crown:
            self.stamp(head,y-height//2-2,'H.H.H/XHHHX')
        if seal:
            self.oval(x-1,y-3,2,3,d)
        self.oval(head,y-height//2,w,height,b,d)
        self.line(head+1,y-height//2,x,y-height//2,h)
        if horse:
            self.box(1,y,head,2,b)
            self.line(1,y,head,y,h)
            self.dot(1,y+1,d)
            desc += ' and tubular snout'
        elif seal:
            self.stamp(head,y+1,'AOOL/.OO.')
            self.line(head+1, y+2, head+3, y+3, 'N')
            desc += ' and whiskered muzzle'
        elif (hit('AT_BITE','AT_ENGL','AT_BREA') or n('snappa')) and not larva:
            self.line(head,y+1,x-1,y+1,'A')
            self.line(head,y+2,x,y+2,b)
            self.dot(head,y+1,'N')
            if w>=5:
                self.dot(x-2,y+1,'O')
            desc += ' and toothed jaw'
        elif larva:
            desc += ' and bulbous forebody'
        if not self.blind:
            self.eye(head+1,y-1,hit('AT_GAZE') and w>=5)
        if self.fly:
            desc += ' with a high sail'
        if n('upside-down'):
            self.p = [self.p[i^240] for i in range(256)]
        return desc+'.'

    def medusa(self):
        b, d, h, a = self.base, self.sh, self.hi, self.ac
        n, pick, roll = self.named, self.choice, self.roll
        jelly = self.shape=='jellyfish' or n('polyp', 'man-o-war', 'tentacool', 'tentacruel')
        squid = n('squid', 'aboleth', 'stictopus', 'flayer')
        tuft = n('darktentacles','magentatentacles','blacktentacles','rainbowtentacles','snaking tentacles')
        w = roll(6,8) if self.size<=1 or squid else roll(7,11)
        x = (16-w)//2+roll(-1,1)
        y = roll(1,3)
        height = roll(4,6) if not squid else 7
        skirt = y+height-1
        count = roll(3,5) if jelly else roll(4,7)
        for number,word in enumerate('zero one two three four five six seven eight nine ten eleven'.split()):
            if n(word+'-tentacle'):
                count = number
        if tuft:
            count, skirt = roll(4,6), 12
        if self.fly:
            self.sail(x+w-2,skirt)
            self.sail(x+1,skirt,-1)
        reach = roll(9,13)
        for i in range(count):
            t = i/max(1,count-1)
            root = x+round((w-1)*t)
            dx = round((t-.5)*reach)
            tx = limit(7+dx+roll(-1,1))
            ty = roll(11,14) if jelly or i not in (0,count-1) else roll(5,13)
            if count>6 and i%2:
                ty = roll(7,10)
            if tuft:
                ty = roll(1,6)
            bend = roll(1,2) * (-1 if i%2 else 1)
            mid = limit(tx+bend)
            midy = (ty+skirt)//2 if tuft else max(skirt+1,(ty+skirt)//2)
            ink = self.inks[i%len(self.inks)] if len(self.inks)>2 else b
            if not jelly and not tuft and i in (0,count-1):
                edge = 1 if i==0 else 14
                self.path(ink, root,skirt,edge,skirt+2,edge,ty,edge+(1 if i==0 else -1),ty-1)
                self.dot(edge,ty,h)
            else:
                self.path(ink,root,skirt,mid,midy,tx,ty)
                self.dot(mid,midy,h if i%2 else a)
                if not jelly and ty>11:
                    self.dot(limit(tx+bend),ty,ink)
        if tuft:
            self.oval(x,11,w,4,b,d)
            self.line(x+1,12,x+w-2,12,h)
            return 'Separate gripping tendrils rise from a shared root.'
        if squid:
            self.fin(x,skirt-1,x+w-1,skirt-1,x+w//2,1,b,h)
            self.oval(x,skirt-3,w,5,b,d)
        elif n('box jellyfish'):
            self.box(x,y,w,height,d)
            self.box(x+1,y,w-2,height-1,b)
        else:
            self.oval(x,y,w,height+(2 if jelly else 0),b,d)
        self.line(x+2,y+1,x+w//2,y+1,h)
        self.dot(x+1,y+2,h)
        if jelly:
            self.box(x,skirt-1,w,2,b)
            self.line(x,skirt,x+w-1,skirt,d)
            for i in range(x+1,x+w,2):
                self.dot(i,skirt,h)
            if n('spotted','corona', 'demonic', 'hellish'):
                for i in range(x+2,x+w-1,3):
                    self.dot(i,skirt-2,a)
            return 'Scalloped bell with streaming stingers.'
        self.eye(x+1,skirt-2)
        self.eye(x+w-3,skirt-2)
        if n('aboleth'):
            self.eye(x+w//2-1,skirt-4)
        if n('ringed'):
            self.stamp(x+w//2-1,y+1,'.B./B.B/.B.')
        return ('Tapered mantle' if squid else 'Rounded mantle')+' with curling arms.'

    def shell(self):
        b, d, h, a = self.base, self.sh, self.hi, self.ac
        n, roll = self.named, self.roll
        x = roll(2,4)
        w = 16-2*x
        y = roll(4,6)
        if self.fly:
            self.sail(9,9)
            self.sail(6,9,-1)
        if n('clam','oyster','mussle','mollush','shellder','cloyster') or self.name=='shell':
            lip = roll(9,11)
            self.oval(x,y,w,lip-y+3,b,d)
            for i in range(x+2,x+w-1,3):
                self.line(i,y+1,7,lip-1,h)
            self.box(x,lip-1,w,3,'A')
            self.oval(6,lip-2,4,4,'O',a)
            self.dot(7,lip-1,'N')
            self.line(x,lip+1,x+2,lip+3,b)
            self.line(x+w-1,lip+1,x+w-3,lip+3,b)
            self.line(x+2,lip+3,x+w-3,lip+3,d)
            self.line(x+1,lip+2,x+w-2,lip+2,h)
            return 'Ray-ribbed valves around a single pearl.'
        if self.shape=='urchin' or n('abysstar','staryu','starmie'):
            if self.shape=='urchin':
                for u,v in [(0,7),(3,6),(5,5),(6,3),(7,0)]:
                    for j,k in [(-1,-1),(-1,1),(1,-1),(1,1)]:
                        extent = self.choice([.55,.75,1,1,1])
                        col = 'N' if n('zebra','striped') and u%2 else h if j<0 or b=='A' else b
                        self.line(7,7,limit(7+round(u*j*extent)),limit(7+round(v*k*extent)),col)
                self.oval(x+1,y,w-1,7,b,d)
                self.path(h,6,y+1,5,y+2,5,y+3)
                return 'Spines radiate from a round central test.'
            for u,v in [(roll(5,10),1),(1,roll(3,8)),(roll(2,6),roll(12,14)),
                        (roll(10,14),roll(12,14)),(14,roll(3,8))]:
                self.fin(6,9,10,7,u,v,b,h)
                self.fin(6,7,10,9,u,v,b,d)
            self.oval(6,6,5,5,b,d)
            self.dot(8,8,a)
            return 'Five tapering arms and a central disc.'
        if self.shape=='turtle' or n('turtle','tortoise','squirtle','wartortle','blastoise'):
            y = roll(3,6)
            x = roll(4,6)
            w = roll(8,9)
            bottom = roll(9,11)
            if n('saddleback'):
                self.oval(7,y-2,4,4,'J')
            for u,v in [(x+2,roll(1,5)),(x+w-3,roll(10,14))]:
                self.fin(u-1,bottom-1,u+1,bottom-1,v,roll(12,14),b,h)
                self.line(u,bottom,v,12,d)
            self.line(x+w-2,bottom,14,bottom-1,b)
            self.oval(x,y,w,bottom-y+2,b,d)
            self.line(x+2,y+1,x+w-3,y+1,h)
            self.line(x,y+3,x+w-1,y+3,d)
            self.path(d,x+3,y,x+3,y+2,x+5,y+4,x+5,bottom)
            self.line(x,bottom,x+w-1,bottom,'O')
            self.oval(1,bottom-4,x+1,4,b,d)
            self.eye(2,bottom-3)
            if n('snapping'):
                self.dot(1,bottom,'N')
            return 'Low plated dome, outstretched neck and paddles.'
        lobster = self.shape=='lobster' or n('chuul','crayfish','lobster')
        hermit = n('hermit')
        w = roll(4,6) if lobster else roll(6,10)
        x = (16-w)//2
        y = roll(4,7)
        if lobster:
            self.line(6,7,roll(2,4),1,h)
            self.line(9,7,roll(10,13),1,h)
            for i in range(3):
                self.box(6,10+i,4,2,b if i%2==0 else d)
            self.fin(5,14,10,14,8,11,b,d)
        if hermit:
            self.oval(6,1,8,8,b,d)
            self.path(h,7,6,7,3,9,2,11,2,12,4,12,5,10,6,9,5,10,4)
        for i in range(3):
            for sign in [-1,1]:
                u = limit(7+sign*(roll(4,7)-i))
                v = y+roll(2,5)+i
                self.path(b,7,y+2+i,u,v,limit(u+sign),v+1)
                self.dot(u,v,h if i==0 else d)
        for sign in [-1,1]:
            u = roll(2,4) if sign<0 else roll(11,13)
            v = roll(2,7)
            self.path(d,7,y+3,u,y+1,u,v+1)
            self.line(7,y+2,u,y,b)
            self.oval(u-1,v,3,3,b,d)
            self.line(u-1,v,u-1,v-1,h)
            self.line(u+1,v,u+1,v-1,b)
        self.oval(x,y,w,roll(4,7),b,d)
        self.line(x+1,y+1,x+w-2,y+1,h)
        for u in [5,9]:
            self.line(u,y-1,u,y+1,b)
            self.eye(u,y-1)
        self.line(6,y+3,9,y+3,'A')
        if self.crown:
            self.stamp(5,y-4,'H.H.H/XHHHX')
        return 'Paired pincers and '+('a segmented tail fan.' if lobster else 'splayed walking legs.')

    def ray(self):
        b, d, h, a = self.base, self.sh, self.hi, self.ac
        y = self.roll(4,7)
        x = self.roll(4,11)
        self.path(d,8,y,8,10,x,13,limit(x+self.choice([2,-2])),14)
        self.line(8,y,8,10,b)
        for side in [-1,1]:
            self.fin(8,y-2,8,y+4,limit(8+side*7),self.roll(2,10),b,h)
            self.line(7+side,y+3,7+side*4,y+1,d)
            self.line(8+side,y,8+side*3,y-3,b)
        self.oval(5,y-2,6,7,b,d)
        self.eye(5,y-1)
        self.eye(9,y-1)
        self.line(6,y+1,9,y+1,'A')
        if self.has('AT_ENGL'):
            self.line(6,y+2,9,y+2,'A')
            self.dot(7,y+2,'O')
        return 'Broad diamond-shaped fins with a thin whip tail.'

    def folk(self):
        b, d, h, a = self.base, self.sh, self.hi, self.ac
        n, roll, hit, pick = self.named, self.roll, self.has, self.choice
        gear = ' '.join(self.m['gear'])
        mer = self.shape=='swimmer' or n('mermai','rusalka','fishtaur','freshwater') or 'M1_NOLIMBS' in self.flags
        king = self.crown or n('lord','wealthy','poseidonic')
        wing = self.fly
        mage = hit('AT_MAGC','AT_GAZE','AT_BEAM') or n('magic','psychic','stylus')
        armed = hit('AT_WEAP') or 'SPEAR' in gear or 'DENT' in gear
        skin = pick(['L','O','Q']) if not mer else h
        hair = 'F' if n('algae') else pick(['J','X','R','K',d])
        u = roll(6,9)
        y = roll(1,2)
        if king:
            y = 3
        if wing:
            self.sail(u,8)
            if not armed:
                self.sail(u-1,8,-1)
        if mer:
            end = roll(12,14)
            self.path(d,u,8,u-1,11,u+1,13,end,13)
            self.path(b,u+1,8,u,11,u+2,12,end,12)
            self.path(h,u+2,8,u+1,10,u+2,11,end-1,11)
            self.fin(end-2,11,end-1,13,end,9,b,h)
            self.fin(end-2,12,end-1,13,end,14,d,b)
            if n('tentacled'):
                self.path(b,u,9,2,12,3,14,4,14)
                self.path(h,u,10,6,13,7,14)
        else:
            for sign in [-1,1]:
                v = u+sign*roll(1,4)
                foot = roll(11,14) if wing or (sign<0 and hit('AT_KICK')) else roll(13,14)
                self.path(d,u,9,u+sign,11,v,foot)
                self.path(b,u+sign,9,u+2*sign,11,v+sign,foot)
                self.line(v-1,foot,v+1,foot,'O' if gear else h)
                if 'BOOT' in gear:
                    self.line(v,foot-1,v+1,foot-1,'K')
        right = roll(11,14)
        hand = roll(5,10)
        self.path(d,u,7,right-1,8,right,hand)
        self.path(b,u,6,right-1,7,right,hand)
        self.dot(right,hand,skin)
        if hit('AT_CLAW'):
            self.line(right,hand,right+1,hand-1,'O')
        if 'GRINDER' in gear:
            self.oval(right-1,hand-2,3,3,'Q','N')
        if 'POT_' in gear:
            self.stamp(right-1,hand-3,'.J./.Z./ZIZ/.I.')
        self.oval(u-2,5,5,6,b,d)
        self.line(u-1,6,u-1,9,h)
        if n('skirt','kimono','scoot','maiden','lady','girl'):
            self.fin(u-3,10,u+3,10,u,7,b,h)
            self.line(u-3,10,u+3,10,d)
        self.line(u-2,9,u+2,9,'X' if king else d)
        self.dot(u,9,a)
        self.path(b,u-1,6,u-3,7,3,8)
        self.path(d,u-1,7,u-3,8,3,9)
        desc = 'Forked swimming tail' if mer else 'Raised fins' if wing else 'Wide swimming stance'
        if armed or mage:
            x = roll(2,4)
            y2 = roll(2,5)
            weapon = 0 if 'DENT' in gear or mer and not gear else 1 if 'SPEAR' in gear else 2 if mage else pick([1,3,4])
            self.line(3,8,roll(2,4),roll(10,13),'J')
            self.line(3,8,x,y2,'X' if king else 'K')
            if weapon==0:
                self.stamp(x-1,1,'O.O.O/O.O.O/.OXO./..X.')
                self.line(x+1,3,3,8,'X')
                desc += ' and trident'
            elif weapon==1:
                self.stamp(x-1,y2-1,'.N./ZNP/.P.')
                desc += ' and spear'
            elif weapon==2:
                self.stamp(x-1,y2-1,'.Z./NXY/.Y.', a+b)
                desc += ' and focus staff'
            elif weapon==3:
                self.line(3,7,1,y2,'P')
                self.line(4,7,2,y2,'Z')
                self.line(2,7,5,6,'X')
                desc += ' and sword'
            else:
                self.oval(1,6,5,6,b,'O')
                self.dot(3,8,'X')
                desc += ' and shield'
            self.dot(3,8,skin)
        else:
            self.dot(3,8,skin)
        if 'M1_NOHEAD' not in self.flags:
            self.oval(u-2,y,5,5,skin,hair)
            self.line(u-2,y+1,u+1,y+1,hair)
            if n('maiden','hair','lass','girl','nerd') or pick([0,1]):
                self.path(hair,u+2,y+1,u+3,y+2,u+3,y+4,u+4,y+5)
            if not self.blind:
                self.dot(u-1,y+2,'A')
                self.dot(u+1,y+2,'A')
                self.dot(u,y+3,skin)
            if king:
                self.stamp(u-2,1,'H.H.H/XHHHX')
            elif n('nerd'):
                self.stamp(u-2,y+2,'ANANA')
            elif n('sailor','first mate','tourist'):
                self.stamp(u-3,y,'..NNNN/NNNNNN')
            elif mer:
                self.line(u+2,y+3,u+4,y+1,b)
                self.dot(u+3,y+3,h)
        return desc+'.'

    def unusual(self):
        n, b, h, d, a = self.named, self.base, self.hi, self.sh, self.ac
        if n('trunks'):
            x = self.roll(2,4)
            y = self.roll(2,5)
            self.box(x,y,16-2*x,8-y,b)
            self.line(x,y,15-x,y,h)
            self.line(x,y+1,15-x,y+1,d)
            self.stamp(6,y+1,'NNN/N.N')
            for side, inside in [(-1,6),(1,9)]:
                hem = self.roll(10,14)
                outer = self.roll(1,3) if side<0 else self.roll(12,14)
                self.box(min(inside,outer),7,abs(inside-outer)+1,hem-6,b)
                self.line(outer,hem,inside,hem,d)
            self.stamp(3,7,'X.X/.X./X.X' if n('bloomy') else 'XX.X/.XX./.X../.X..',a)
            self.stamp(10,7,'.X./XXX/.X.',a)
            return 'Printed swim trunks with a pale drawstring.'
        if n('battle tank','cannon'):
            axle = self.roll(8,10)
            self.oval(2,axle,13,5,d,b)
            for i in range(4):
                self.oval(3+3*i,axle+1,3,3,'Q','R')
            cap = self.roll(3,6)
            self.oval(6,cap,self.roll(6,9),axle-cap+2,b,d)
            self.line(8,cap,11,cap,h)
            j = self.roll(2,7)
            self.line(1,j,8,7,b)
            self.line(1,j+1,8,8,d)
            self.line(1,j-1,1,j+1,h)
            return 'Long barrel and turret above tracked wheels.'
        if n('junk boat'):
            mast = self.roll(5,9)
            self.line(mast,1,mast,11,'J')
            self.fin(mast-1,self.roll(2,5),mast-1,8,1,8,b,h)
            self.fin(mast+1,self.roll(3,6),mast+1,8,14,8,b,h)
            self.stamp(1,10,'XXXXXXXXXXXXXX/.YYYYYYYYYYYY./..XXXXXXXXXX../...YYYYYYYY...',b+d)
            return 'Two triangular sails on a shallow hull.'
        if n('flower coral','bay coral'):
            for i,col in enumerate(self.inks):
                x = 1+2*i
                y = self.roll(2,8)
                self.path(col,7,13,x,10,x,y)
                self.path(col,x,y+4,x+1,y+3,x+1,y+2)
                self.dot(x,y,h)
            self.oval(3,11,10,4,b,d)
            self.line(5,12,10,12,h)
            return 'Branching polychrome reef colony.'
        if n('water slide','super shallow water','super deep water','super water'):
            v = 10 if n('shallow') else self.roll(3,7)
            self.fin(1,13,14,13,6,v,b,h)
            self.path('N',1,12,5,v,9,v-1,11,v+1,10,v+2)
            self.path(h,4,13,7,v+2,9,v+1)
            self.path(d,5,13,8,v+4,12,13)
            return 'Curling breaker with a white crest.'
        if n('fish stick'):
            x = self.roll(7,12)
            for i in range(self.roll(3,5)):
                self.line(x+i,3,2+i,12,h if i==0 else b)
                self.line(2+i,12,2+i,13,d)
            return 'Battered stick with a crisp rim.'
        if n('fish swarm','leech swarm'):
            for x,y in [(2,3),(7,7),(1,11)]:
                self.stamp(x,y,'.ZZX..X/XANXXX./.YYX..Y' if n('fish') else '..ZZZ../.X...XX/XX....Z',b+d+h)
            return 'Three small swimmers in formation.'
        if self.shape=='crocodile' or (n('alligator') and not n('turtle')):
            v = self.roll(6,9)
            tip = self.roll(1,6)
            curl = self.roll(9,14)
            self.path(d,8,v+1,12,v+1,14,v-2,curl,tip)
            self.path(b,8,v,12,v,13,v-2,curl,tip+1)
            for i in [6,8,10]:
                self.line(i,v,i+1,v-3,h)
            for i in [6,10]:
                self.path(b,i,v,i+1,v+4,i+self.roll(-2,2),self.roll(v+3,14))
            self.oval(4,v-2,9,6,b,d)
            self.line(1,v,6,v,b)
            self.line(1,v+1,6,v+1,'A')
            self.line(1,v+2,6,v+2,d)
            self.line(1,v+3,6,v+3,h)
            self.dot(1,v+1,'N')
            self.dot(3,v+1,'N')
            self.eye(5,v-1)
            if self.crown:
                self.stamp(4,v-4,'H.H.H/XHHHX')
            return 'Long jagged jaws and a ridged tail.'
        if n('sea hare'):
            self.oval(2,7,self.roll(9,13),self.roll(4,8),b,d)
            self.oval(2,5,5,6,b,d)
            self.fin(3,6,4,6,self.roll(1,3),self.roll(1,3),b,h)
            self.fin(5,6,6,6,self.roll(5,9),self.roll(1,3),b,h)
            self.fin(6,10,11,11,self.roll(9,14),self.roll(3,7),b,h)
            self.eye(3,7)
            return 'Tall rhinophores over folded swimming lobes.'
        if n('ibex'):
            self.oval(4,6,9,5,b,d)
            self.oval(2,4,5,5,b,d)
            self.path(h,3,5,2,2,5,1,7,2)
            self.path(h,5,5,8,2,10,2,11,self.roll(2,5))
            if n('spike'):
                self.line(3,5,1,3,h)
                self.line(8,6,9,3,h)
                self.line(11,7,13,4,h)
            for i in [5,11]:
                self.path(b,i,9,i-1,self.roll(10,13),i-self.roll(1,3),self.roll(11,14))
                self.path(d,i,9,i+1,11,i+self.roll(0,3),self.roll(12,14))
            self.eye(3,6)
            return 'Swept horns and folded legs.'
        return None

    def paint(self):
        n = self.named
        shape = self.shape
        note = self.unusual()
        if note:
            return note
        if shape in ('kraken','jellyfish','mind flayer') or n(
                'kraken','stictopus','octop','octo ','polyp','tentacool','tentacruel',
                'man-o-war','tentacles','tentaclish','charybdis'):
            return self.medusa()
        if shape in ('manta',) or n('manta','mantine','ixitxachitl','rayfish','floor fiend','cover fiend','deep fiend','nasty tarp'):
            return self.ray()
        if shape in ('turtle','crab','lobster','urchin') or n(
                'clam','oyster','mussle','mollush','shellder','cloyster','abysstar','staryu','starmie',
                'turtle','tortoise','squirtle','wartortle','blastoise','hermit','krabby','kingler','chuul',
                'nukalurk','crab','sand mite','basatan','tosatan') or self.name=='shell' or (
                n('mirelurk') and not self.crown):
            return self.shell()
        if shape in ('humanoid','swimmer') or 'M1_HUMANOID' in self.flags or n('princess','fallen angel','pompeji ','vortex warrior','battlemaster'):
            return self.folk()
        if shape in ('horse','seahorse','hound','rat','airborne eel') or n(
                'eel','tentacle','leech','tadpole','larva','borer','polimag','poliwag',
                'horsea','seadra','kingdra','dewgong','merlion','hydra','gyarados','raptor'):
            return self.eel()
        if shape!='eel' or n(
                'fish','trout','gar','pike','barbus','salmon','sardine','bream','koi','karp','pirahn','piran',
                'harracuda','gill','shark','bitterling','marlin','jack','trevally','narwhal','bonito',
                'flounder','porgy','stargazer','wasagi','wakasagi','wasakagi','colanth','big bill',
                'whale','ichthyosaur','yruas','remora','shishamo','arowana','centrarchidae','rhombeus',
                'manboo','razorgill','saratoga','oraclen','sakana','suketoudara','predator','longipinnis'):
            return self.fish()
        if self.has('AT_TENT') and not n('hata'):
            return self.medusa()
        return self.eel()


def draw(m, attempt):
    art = Marine(m, attempt)
    desc = art.paint()
    art.outline()
    return art.tile(), desc
