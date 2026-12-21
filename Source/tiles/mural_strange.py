"""Minuscule field studies for SLEX's strange and inanimate monsters.

Each plate is composed on the native grid. The centres of mushrooms, machine
bearings, hinges and pupils are explicit anchors. Organ placement is allowed
to vary, never tile IDs. A second pose can be requested when the *whole*
atlas finds a very similar contour. A and M are ink and field respectively.
"""
from collections import Counter
from hashlib import blake2s
from random import Random
import re

from monster.traits import _palette
from pigment import ANSI

FAMILIES = frozenset('fungus light bad_food elemental eye wallmonst vortex mimic '
                     'turret pudding bad_coins rubmonst jelly blob trove'.split())

# Core / shadow / catchlight / reflected light. Avoid disappearing black
# creatures against unlit dungeon floors. Black still forms the deep planes.
_RAMPS = {
    'A':'RAPQ', 'B':'BEZW', 'C':'CYHX', 'D':'DYCL', 'E':'ESBZ',
    'F':'FVGW', 'G':'GFHW', 'H':'HXNO', 'I':'ISUT', 'J':'JYKX',
    'K':'KJXL', 'L':'LKNO', 'N':'NPZO', 'O':'OQNZ', 'P':'PRZW',
    'Q':'QRON', 'R':'RAPQ', 'S':'SRTU', 'T':'TSUZ', 'U':'UYNZ',
    'V':'VRWZ', 'W':'WVZN', 'X':'XKHN', 'Y':'YADC', 'Z':'ZPNW',
}
_DARK = {h:s for h,(_,s,_,_) in _RAMPS.items()}
_LIGHT = {h:t for h,(_,_,t,_) in _RAMPS.items()}


class Plate:
    def __init__(self, family, name, original, stats, attempt):
        self.p = ['M'] * 256
        self.n = name.casefold()
        self.f = family
        self.words = re.findall(r'[a-z0-9]+', self.n)
        self.size = int(stats[0])
        self.swift = int(stats[3]) > 14
        self.r = Random(blake2s((family+'\0'+name+'\0'+str(attempt)).encode()).digest())
        c = int(stats[1])
        src = ANSI[c] if 0 <= c < len(ANSI) else 'Q'
        # Keep the spellings used by the field guide and preserve variable
        # spectra also when they are implied only by the compiled flags.
        spectrum = ('M4_MULTIHUED',) if set('DCHEFT') <= set(original) else ()
        self.inks = _palette({'color':c}, self.words, spectrum, False)['inks']
        base = self.inks[0]
        if src not in self.inks:
            self.inks.append(src)
        b,s,h,l = _RAMPS[base]
        x = next((v for v in self.inks[1:] if v not in (b,s,'A','R','Q')), l)
        self.pal = dict(b=b,s=s,h=h,l=l,x=x,d=_DARK[s],z=_LIGHT[x])
        self.flip = self.r.choice([True, False])
        self.pick = self.r.choice
        self.int = self.r.randint
        self.spread = self.int(-1,1)
        self.original = original

    def at(self, x, y):
        return self.p[x+16*y] if 0 <= x < 16 and 0 <= y < 16 else 'M'

    def dot(self, x, y, ink):
        if 0 <= x < 16 and 0 <= y < 16:
            self.p[x+16*y] = self.pal.get(ink,ink)

    def mark(self, x, y, rows, flip=False, edge=False, up=False):
        """Draw an anchored stamp. Dots skip the underlying layer."""
        lines = rows.split('/')
        w = max(map(len,lines))
        if up:
            lines.reverse()
        cells = [(x+(w-u-1 if flip else u), y+v, c)
                 for v,row in enumerate(lines) for u,c in enumerate(row) if c!='.']
        if edge:
            for u,v,_ in cells:
                for i,j in ((u-1,v),(u+1,v),(u,v-1),(u,v+1)):
                    self.dot(i,j,'A')
        for u,v,c in cells:
            self.dot(u,v,c)

    def seal(self):
        """Fit any omitted game hues to surface veins, never off the body."""
        freq = Counter(self.p)
        missing = [t for t in self.inks if not freq[t]]
        if missing:
            vein = sorted((i for i,c in enumerate(self.p) if c not in 'MA'),
                          key=lambda i:(abs(i%16 + i//16-13), i//16))
            for i in vein:
                t = self.p[i]
                if freq[t] > (2 if t in self.inks else 1):
                    self.p[i] = missing.pop(0)
                    freq[t] -= 1
                    if not missing:
                        break
        return ''.join(self.p)

    def contrast(self):
        """Light the generated forms without changing the silhouette."""
        b = self.pal['b']
        if b == 'R':
            # Preserve dark masses and black contours. Lift exposed ridges
            # and give gaps between black stalks a cold reflected edge.
            for i, c in enumerate(self.p):
                x,y = i%16,i//16
                if c == 'P' and self.at(x,y-1) in 'MA':
                    self.p[i] = 'Z'
                elif c == 'R' and self.at(x-1,y) in 'MA' and self.at(x,y-1) != 'R':
                    self.p[i] = 'P'
                elif c == 'R' and self.at(x-1,y) in 'MA' and y%3 == x%3:
                    self.p[i] = 'Q'
        if set('DCHEFT') <= set(self.inks):
            # Spectrum sprites need visible bands, not just individual
            # palette pixels clustered together at the very end of seal().
            surface = [i for i,c in enumerate(self.p)
                       if c in {b,self.pal['h'],self.pal['l'],self.pal['x']} and c not in 'AMN']
            if len(surface) >= 6:
                surface.sort(key=lambda i: i//16 + (-1 if self.flip else 1)*(i%16))
                for j,i in enumerate(surface):
                    self.p[i] = 'DCHEFT'[6*j//len(surface)]


# Mycology. Each stem is inked separately: a bracket fungus has a sloped
# shelf, a puffball has a pore, and the three funnel shapes expose the gills.
_CAPS = (
    '..hhh../.hNbbb./hblbbbs/bbbblbs/ssbbsss/.OJOKJ./..LLK',
    '...h../..hNb./..hbb./.hlbbs/.bbbls/hbbssbs/ssbsssd/.LOLJK',
    '...hh/.hhNbb./hbblbbs/bblbbbs/bsbbbss/.sssss/..OJK',
    '...hh./..hNbb/...bbs./..hbbs/.hbbbs./hblbbsb/bsbbbss/.OKOKK',
    '...h./..hhb./.hNbs./.hbbsb/hbsbbbs/bbbssss/.OKLJK',
)
_SHELF = (
    '..hhhhh/.hNbbbbbs/hblbbblbs/bbbbbbsss/ssbssssd/.LOKOLK',
    '..hh./.hNbhhh./hbbNbbbs/bbbblbbs/bsbbbsss/.OLOKKJ',
    'hh.....hh/bbh...hbs/.bsbbbsb/.hbbblbs/..OLOKK',
    '....hhN/.hhhbbbs/hNblbbs/bbbbbss/ssbssd/.OKKJ',
)
_PUFF = (
    '.hxh./hNbbx/hbbbs/bblbs/.bss./..s',
    '.hhh./hNbbb/hblbs/bbbss/.bss',
    '..l./.hbh./hNbbx/bbbss/.bss',
    '.hl./hNbb/bbbs/.bss',
    '.hxh/hbbb/bbbs/.ss',
)
_MOREL = (
    '..h./.hNh/hbshb/hshbs/hbbbs/bshss/bbbss/.bsd',
    '.hhh/hNbsb/hshbs/bbbss/bshbs/bbbss/.bsd',
    '..h/.hNb/.hbs/hshbs/hbbss/bssbs/.bss',
)
_BUDS = ('hN/hb/.s', '.l/hb/bs', 'hhb/.bs/.s', '.hh/hbs/ss', 'h/hb/bs',
         '.h/hb/s', 'hh/hbs/.s', 'hh/bb/bs/.s', 'hbh/bs/.s')
_LEAVES = ('h../bh./bbs/.ss', 'h./hb/bbs/.s', '.h/hb/bs/s',
           'hh./bbh/.bs/..s', 'h/.b/bs/.sb', '..h/.hb/hbs/ss',
           'h./hb/hb/.s')
_WORT = ('.bb./hbsh/hxhb/.bs', 'h..h/bhhb/.xb/.s', '.h./hbh/bxs/.s',
         'h.h/bhb/bxb/.s', '..h/hbb/bxb/.s')
_SPORES = ('h.b/.x./s', 'h/.b./..x', '.h./hNb/.b', '..x/h../b.b',
           '.b./..h/s', 'x..s/.b./.h', 'x./..b')
_ROOTS = ('..OJ/.OLK/JJKJ', '.OJ/OLK/K.J', '.LJ./OKLK/K..J',
          '.QK/LOJ/JKJJ', 'OJ./KKJ/J.J', '.OJ./OLKL/J.JJ')


def _stem(d, x, y, ground, hue='O'):
    dx = d.pick((-1, -1, 0, 1, 1))
    knee = (ground+y)//2 + d.int(-1,1)
    for j in range(ground,y-1,-1):
        u = x + (dx if knee <= j < ground else 0)
        d.mark(u-1, j, 'A'+hue+('J' if hue=='O' else 's')+'A')
    return x+dx


def _frog(d):
    """Crouch on paired haunches with separate, raised eyes."""
    r,pick = d.int,d.pick
    y = r(3,5)
    x = r(2,4)
    for side in (False,True):
        u = 10 if side else 1
        d.mark(u,y+r(3,5),pick(('.hhh/hbbbs/bsbbs/sbbs/.ss',
                                  '..hh/.hbbs/hbbs/bsbs/.sss')),side,True)
        d.mark(u-1,r(12,13),pick(('..b/hhbbs','..hb/.hbs/h.b.s','..b/hbbb/h.h.b')),side)
    d.mark(x,y+3,'.hbbbbbs./hblbbbbbs/hbOOOOObs/.bLNNOLs/.sbbbbb',d.flip,True)
    d.mark(x,y,pick(('.hhh..hhh/hbbbbbbbbs/hbbhbbbbbs/bbAbbAbbbs/.sAAAAAAs',
                     '..hh...hh/.hbbbbbbbs/hbbbbbbbbs/bbbAAbbbbs/.AAAAAAAs')),d.flip,True)
    for u in (x+1,x+6):
        d.mark(u,y-1,'hNh/NAN/.bs',edge=True)
    d.mark(x+1,y+6,'hb....hb/bs....bs/hh....hh',d.flip)
    d.mark(r(1,11),1,pick(_SPORES),d.flip)
    return 'Frog · folded legs and raised eyes'


def _griffin(d):
    y = d.int(6,8)
    d.mark(3,y,'..hhhhh/.hbbbbbs/hbblbbsbs/bbbbbbbbs/..ssb.ss',d.flip,True)
    d.mark(10,y-2,d.pick(('...h/..bh/..s/.s/b','..hh/..sb/.s./b')),edge=True)
    for x in (3,9):
        d.mark(x,y+4,d.pick(('.b/.s/XX','.bb/bs/XX','.s/.b/.XX')),d.flip)
    d.mark(5,y-6,d.pick(('......h/....hbh/..hhhbb/.hbbbs/hbbsbs/hbbss/bbs',
                         '...h/.hbhh/.hbbb/hbbsb/hbss.b/hbs.s/bb')),edge=True)
    d.mark(1,y-3,'..O.O/.NNOOO/.NAObs/XHXbbs/X..bbs/...ss',edge=True)
    return 'Griffin · hooked bill and swept wing'


def _myconid(d):
    x,y = d.int(4,6),d.int(1,2)
    for side in (False,True):
        d.mark(x+(4 if side else 0),11,d.pick(('bO/bs/sbb','..b/.bs/bbs','bb/.b/.bs')),
               side,True)
    d.mark(x,y+4,'.OOOO/.OAAO/.JOOK/.hbbs/hbbhbs/sbbbbs/.ssss',d.flip,True)
    d.mark(x-1,y+7,'bb....bb/s......s',d.flip)
    d.mark(x-2,y,d.pick(_CAPS),d.flip,True)
    if 'elder' in d.words:
        d.mark(12,3,'.X./XNX/.J/.K/.K/.J/.K/.J/.K/.J/.K',edge=True)
    else:
        d.mark(11,d.int(3,6),d.pick(('..N/.NP/.PQ/.PQ/XXX/.K/.J',
                                    '..P/.NP/.P/.Q/XXX/.K/.J','NPP/NQR/.J/.J/.J/.J/.K')),edge=True)
    d.mark(0,d.int(3,6),d.pick(_SPORES),d.flip)
    return 'Fungal sentry · walking cap'


def _flora(d):
    n, r, pick = d.n, d.int, d.pick
    if 'frog' in d.words or n=='grenouille':
        return _frog(d)
    if n=='giant slug':
        return _snail(d)
    if n in ('griffon','hippogriff'):
        return _griffin(d)
    if 'myconid' in d.words or 'mold warrior' in n or n=='mush man':
        return _myconid(d)
    if 'amoeba' in n or 'staphylococcus' in n:
        return _fluid(d)
    if n in ('venus flytrap','meshera plant','creeping vine','fungal vine','strungler vine'):
        return _garden(d)
    kind = next((k for k in ('shrieker','mushroom','lichen','spore','mold','growth',
                              'stalk','colony','wort','patch','fungus') if k in n), None)
    if n.endswith(('toadstool','rushroom','splashroom')):
        kind = 'mushroom'
    if not kind:
        kind = 'mushroom' if 'cap' in n else 'mold' if 'mould' in n else pick(
            ('lichen','growth','patch','spore','fungus','stalk','wort','colony'))
    ground = r(12,14)
    pivot = r(5,10)
    tinted = 'force ' in n or 'warp ' in n
    if kind in ('mushroom','fungus','shrieker','stalk','growth','spore','wort'):
        y = r(1,3) if kind in ('mushroom','stalk','shrieker','growth') else r(2,5)
        cap = pick({'mushroom':_CAPS,'fungus':_SHELF,'stalk':_MOREL,
                    'growth':_MOREL+_PUFF,'spore':_PUFF,'wort':_WORT,
                    'shrieker':('hhh....h/hbbh.hbs/.hbbbbbs/..bsbs/..bsbs/..ssb',)}[kind])
        w = max(map(len,cap.split('/')))
        foot = pivot+r(-1,1)
        base = y+cap.count('/')
        _stem(d, pivot, base-1, ground, 'O' if kind in ('mushroom','stalk','fungus') else 'b')
        d.mark(foot-1, ground-2, pick(_ROOTS), d.flip, True)
        leaning = pivot>7
        for side in (1,-1):
            if (side==1)==leaning and kind not in ('wort','growth') and r(0,2):
                continue
            x = max(2,min(13,pivot+side*r(3,6)))
            y2 = r(ground-6,ground-2)
            _stem(d,x,y2+1,ground,'s')
            bud = pick(_WORT if kind=='wort' else _BUDS+_LEAVES)
            d.mark(x-1,y2-1,bud,side>0,True)
        d.mark(pivot-w//2,y,cap,d.flip,True)
        if kind=='shrieker':
            d.mark(1,1,'..h/.b/h./b',False)
            d.mark(12,2,'h./.b/.s',True)
        if kind in ('spore','growth','wort') or not r(0,3):
            d.mark(r(1,3) if pivot>7 else r(10,12), r(1,4), pick(_SPORES),d.flip)
    else:
        # Clusters have differing internodes and individual stalk heights.
        fronds = {'patch':_BUDS, 'mold':_PUFF, 'lichen':_LEAVES,
                  'colony':_PUFF+_BUDS}[kind]
        d.mark(pivot-3,ground-2,pick(('..bb./.bssbb/bssssd',
                 '..hb/hbbsbb/sssdss','..bbs/bbssbb/ss..ss')),d.flip,True)
        nbuds = r(3,5)
        if kind=='lichen' and 'spore' in d.words:
            for u in (1,6,11):
                d.mark(u,r(0,2),pick(('N/hb','hN/.b','.h/bb','hN/.bs')),d.flip,True)
        for i in range(nbuds):
            x = 2+round(11*i/(nbuds-1)) + r(-1,1)
            x = max(2,min(13,x))
            h = r(4,10 if kind in ('colony','patch') else 8)
            if kind=='lichen':
                if 'spore' in d.words:
                    h = r(3,6)
                elif 'stalking' in d.words:
                    h = r(7,10)
            y = ground-h + (1 if i==0 else 0)
            _stem(d,x,y+2,ground-r(0,1),pick('bbs'))
            bud = pick(fronds)
            d.mark(min(15-max(map(len,bud.split('/'))),x-1),y,bud,pick((True,False)),True)
        if kind in ('mold','lichen') or not tinted:
            d.mark(r(2,11),r(0,3),pick(_SPORES),d.flip)
    if 'warp ' in n:
        d.mark(r(0,1) if pivot>7 else r(10,11),r(0,3),
               pick(('.lxx/l..x/x.l./.s','..hl/.x../x.h./.ss',
                     '.hx./l..s/l.s./.s','..l/h..b/b.xs/.ss')),d.flip)
    elif 'force ' in n:
        d.mark(r(0,2) if pivot>7 else r(11,12),r(0,3),
               pick(('.x/hNx/.x','..l/.x./hxh/s.b','h.b/.x./b.s','..h/.xl/x..s/b..')),
               d.flip)
    if 'ceiling ' in n:
        d.p = [c for y in range(15,-1,-1) for c in d.p[16*y:16*y+16]]
    return 'Mycelium · '+kind


# Fluid bodies are intentionally translucent: trails hold refracted glints
# instead of a strip of anonymous black outline. The bell and its tendrils
# stay separate so we can vary their length without scaling the drawing.
_BELLS = (
    '...hhhhh/..hNNhlbb/.hNbbbbbbs/.hbbllbbbs/hbbbbsbbbbs/bbbbsbssbbs/bbsbbhbbsss/ss.bbs.ss.d',
    '..hhhhh/.hNNhbbb/hNbbbblbs/hbbbbbbbs/bbbbsbbbs/.bsbsbbsb/.s..sd.s',
    '....lh/..hhNbb/.hNbbbbs/hbbbbbbbs/hblbbbbbs/bbbsbssbbs/bssbbbsbbs/ss.bss.ss',
    '..lhhhhh/.hNNbbbbbs/hNbbbbblbbs/bbbbsbbbsbs/bbssbbbbbss/.s..sd.bs.s',
)
_BLOBS = (
    '....hh/..hNNhb/.hNbbbbs/.hbbblbbs/bbbbsbbbs/bsbbbblbsh/ssbsssbbbs',
    '...hhhhh/..hNhbbsb/.hNbbbbsbb/hbbblbbsbs/hbbbbbsbbs/bbbssbbsss/sbbbbssss',
    '...hhhh./.hhNhbbb/hNbbbblbs/hbbbbbbbs/bsbbsbblbs/ssbsbbbsss/..ssbbss',
    '.hhh/.hNhhhb/hNbbhbbbb/hbblbbbbbs/bbsbbbblbs/bsbbbsbbbsb/ssbssssbbs',
    '...hNhh/..hhbbbs/..hbbbbbs/.hNbbblbs/.hbbbsbsss/hbbsbbbslbs/bsbbbbbbbbss/.ssbbbssssd',
)
_PUDDINGS = (
    '...hhhh/..hNllhb/.hNbbbbbs/.hbbsblbs/hbssbsbbs/hbssbbbsbb/bbsbbbssbbs/bsbbslbbssb/.ssbbsssbs',
    '...ll/.hhNhbb./hNbbbbbs/hbslbbbbs/bbsbbbbsbb/bsbsbblsbs/bsbbslbbbs/.ssbbsss',
    '..hhhhh/.hNhhlbs/hNbbsbbbs/hbsbsbsbs/bbsbsbsbsb/bbbbsbbbsb/bbsbbsbbsbs/.ssbbssbss',
)
_FEELERS = ('.s/.b/bs/s', 'b/bs/.b/.s/s', '..b/.h/b/s/b',
             'b./.s/.b/.s', '.b/b/.s/.b/.hb','b/b/s/bs/.x',
             '..s/.b/.h/b/.s', 's./b/.s/b/bs', '.b/.h/.b/sb')
_SHELLS = ('..hhhb/.hNbbbs/hbbsbbs/hbsxhbs/bbsbbss/bbssssb/.bhbbs/..sss',
           '..hhh/.hNbbb/hbbsbbs/hbsxbs/bbssbs/.bbbss/..sss',
           '..hhhh/.hNbbbbs/hbbssbbs/hbsllsbs/bbsbssbs/sbssbbss/.bbblss/..sss')
_GLEAMS = ('hN/hb', 'hN./h.b/.s', '.h/hb/.s', '.x/bh', '.h/h.b/.s',
           '.h./hN./.b', 'hN/hs', '.hl/h.b/bs')
_SLICK = ('..hhh/bbsbss', '..lhhh/bbhbbbss', 'h..hh/bbbbbs/.sss',
          '.hhh..h/bbbhbbbs/..ssssl', '.hh..hh./hbbbsbbbs/sssss',
          'hhh.h./bbhbbs/.sss', '.hlh.h/bbbbbbs/ss.ss')
_ARMS = ('..hhh./.hbbs/bh..s/b...h/sb/.sb',
         '..hbb/.hb.b/hb..s/b/bs/.b',
         '.hbb/hb..b/bh..s/.bbs/..bb/..s',
         '...hb/.hbbs/hb..h/b./bbl/.s',
         '...h/.hhb/hb.s/bs.b/.bxb/..s')


def _snail(d):
    slug = 'slug' in d.n
    y = d.int(10,12)
    for i in (1,4):
        x = d.int(0,1) + i
        k = d.int(3,6)
        d.mark(x-1,y-k-1,'hN/bA' + '/s'*(k-1),i==4)
    d.mark(1,y-1,'.hh/hNbb/bbbshhhhbbhh./sbbsbbbbbbbsbs/.ssslssbbssss',edge=True)
    if not slug:
        d.mark(d.int(5,7),y-6,d.pick(_SHELLS),d.flip,True)
    else:
        d.mark(6,y-2,d.pick(('..hh/hhbbs/bbbsbbs','hNhh/hbbbs/bbsbbb','..hhh/.hbbbs/hbbbss')),d.flip)
    if 'wing' in d.n:
        d.mark(10,y-9,'...Z/.ZZN/ZZP/ZP/P',edge=True)
    return 'Creeping foot · '+('slug' if slug else 'spiral shell')


def _cube(d):
    # A readable upper plane, narrow side facet and floating inclusion.
    x, y = d.int(1,4), d.int(3,6)
    side = d.int(1,3)
    w = d.int(7,min(11,15-x-side))
    h = d.int(7,min(10,15-y))
    for z in range(min(y-1,side),-1,-1):
        d.mark(x+z,y-z,'/'.join(['l'+'h'*(w-1)]+['b'+'s'*(w-1)]*(h-1)),edge=True)
    d.mark(x,y,'N'+'h'*(w-1))
    for j in range(1,h):
        d.mark(x,y+j,('h' if j<h-1 else 'b')+
               ('b' if j<h-2 else 's')*(w-2)+'l')
    d.mark(x+1,y+1,'NN/N')
    if 'weapon' in d.n:
        inclusion = '...N/..P/QP/.Q'
    elif 'dice' in d.n:
        inclusion = 'N../.N./..N'
    else:
        inclusion = d.pick(('h.b/.s./s.s','.b./hxh/.s','...h/.hb./h.s',
                            'xhh/hbs/.s','OOO/ARA/.Q','..xh/.xlb/xh'))
    d.mark(x+d.int(1,w-4),y+d.int(2,h-4),inclusion,d.flip)
    d.mark(d.int(0,2) if d.flip else 12,d.int(1,8),d.pick(_GLEAMS))
    if 'flying' in d.n:
        d.mark(0,4,'Nh../ZZb./.PZP/..bP')
        d.mark(12,4,'Nh../ZZb./.PZP/..bP',True)
    else:
        d.mark(d.int(1,8),min(13,y+h-1),d.pick(_SLICK),d.flip)
    return 'Refraction · gelatinous cube'


def _bus(d):
    y = d.int(3,5)
    d.mark(1,y,'..hhhhhhhhh/.hbbbbbbbbbb/hbZZbZZbZZbWP/hbWPbWPbWPbPP/'
                 'bbbbbbbbbbbbb/bbbbsbbbbssXH/sbbbsbbbsbbbs/sssssssssssss',edge=True)
    for u in (3,10):
        d.mark(u,y+6,'RRR/RPR/RAR',edge=True)
    d.mark(1,d.int(1,2),d.pick(_GLEAMS))
    d.mark(12,d.int(12,13),d.pick(_SPORES))
    if d.flip:
        d.p = [c for i in range(0,256,16) for c in d.p[i:i+16][::-1]]
    return 'Bus · glazed cabin'


def _fluid(d):
    n, r, pick = d.n, d.int, d.pick
    if n in ('bus','tour bus'):
        return _bus(d)
    if 'virus' in d.words or 'staphylococcus' in n:
        x,y = r(3,5),r(4,5)
        for i,j in ((1,1),(6,0),(11,1),(0,6),(12,6),(2,11),(6,12),(11,11)):
            d.mark(i,j,pick(('hh/.b/..s','h./bs/..s','.h/bb/.s','hbh/.s/.s')),
                   i>7,True,j>7)
        d.mark(x,y,pick(_ORB),d.flip,True)
        d.mark(x+1,y+2,pick(('s.h/.x.s/bs','xl.h/.sb/.h.b','h.A/.xz/s.ls')))
        return 'Spiked sphere · facets'
    if 'bubble' in d.words:
        x,y = r(2,5),r(3,6)
        d.mark(x,y,pick(_ORB),d.flip,True)
        d.mark(x+2,y+2,'NMM/MMM/MMs')
        d.mark(10,1,pick(('.hh/h..b/bs/.ss','.hh/h.b/.s','hl/bbs/.s')))
        d.mark(1,r(10,12),pick(_GLEAMS))
        return 'Bubble · transparent center'
    if 'snail' in n or 'slug' in n or 'argot' in n:
        return _snail(d)
    if 'cube' in n or 'qube' in n or 'gelatinous dice' in n:
        return _cube(d)
    writhing = any(k in n for k in ('shoggoth','quylthulg','gothoth','alien mother'))
    bell = d.f=='jelly' and 'ooze' not in n and 'puddle' not in n
    bodies = _BELLS if bell else _PUDDINGS if d.f=='pudding' else _BLOBS
    body = pick(bodies)
    w = max(map(len,body.split('/')))
    h = 1 + body.count('/')
    x = r(1,15-w)
    y = r(1,3) if bell else r(4,14-h)
    if bell:
        for i in range(x+1,x+w,3):
            d.mark(i-1,y+h-1,pick(_FEELERS),r(0,1),False)
        if r(0,1):
            d.mark(0 if d.flip else 11,r(3,9),pick(_TAILS),d.flip)
        d.mark(x,y,body,d.flip,True)
    else:
        if writhing:
            for u in (1,6,10):
                d.mark(u,r(1,4),pick(_ARMS),u!=10,True)
        elif 'ooze' in n or 'slim' in n:
            d.mark(r(1,3),r(2,6),pick(_ARMS),False,True)
        d.mark(x,y,body,d.flip,True)
        d.mark(r(0,2),min(13,y+h-1),pick(_SLICK),d.flip)
        d.mark(r(7,8),min(13,y+h-1),pick(_SLICK),not d.flip)
    if set(d.words) & {'rifle','pistol','weapon','shotgun'}:
        d.mark(2,r(1,3),pick(_GUNS),edge=True)
        d.mark(7,3,'hPQP/PQRQ/.RR/.RP/.RR',edge=True)
    if writhing:
        d.mark(x+1,y+1,'OO/OA',edge=True)
        d.mark(x+w-4,y+3,'ON/AR',edge=True)
        d.mark(x+3,y+5,'AYAA/N.AN')
    elif 'puyo' in n:
        d.mark(x+2,y+2,'A..A/A..A')
    elif 'striped' in n:
        d.mark(x+2,y+2,'s..s./.s..s/..s..s')
    elif 'spotted' in n:
        d.mark(x+1,y+1,'..h.h/.l..h/..lx./x..ll')
    elif 'dividing' in n or 'split' in n:
        d.mark(0,y-2,'.hh/hNbb/bbbs/.ss',edge=True)
    if not writhing:
        for side in (0,1):
            if side and not r(0,2):
                continue
            k = r(1,4) if not bell else r(2,11)
            d.mark(r(0,2) if side else r(11,13),k,pick(_GLEAMS),side)
    return 'Viscous · '+('pseudopods' if writhing else 'jelly bell' if bell else
                          'fluted pudding' if d.f=='pudding' else 'spreading pool')


# Loose-energy figures. The arc motifs are deliberately open, letting the
# floor show between the wisps. A star, a bulb and a beam differ at 1:1.
_FLARES = (
    '...l/...h/...h/.lhNh/hhNNNhhl/..hNh/...h/...b',
    '..h./..hb/.hNhh/hNNNhl/.hNh/..h/..b',
    '.b...h/..h.h/...N/..NNh/.h.h.b/b..l',
    '...h/...h/..hNh/hhNNNhhh/..hNh/...h/...h/...l',
)
_BULBS = (
    '..hhh/.hNhlb/hNbbbbh/hbbblbb/bbXbXbb/.bshsb/..bsb/..OQP/..QRQ/...R',
    '..hhh/.hNlhb/hNbbbbh/hbllhlb/bbbhbbb/.bbhbb/..bhb/..PNQ/..RPR/...Q',
    '..hh/.hNhb/hNbbhb/bblhlb/bbbhbs/.bbhs/.OPPQ/..RP/..QR',
)
_ORB = (
    '..hhh/.hNhbb/hNbbbbh/hbbhhbs/bblbbbs/.bbbss/..ssx',
    '..hhhh/.hNNhlb/hNbbbbbh/hbbblbbs/bbbbbhbs/bbslbbss/.bbbbss/..sssb',
    '.hhh/.hNbb/hNbbbs/hblbbs/bbbbss/.bbss',
    '..lhh/.hNhlb/hNbbbbs/hbblbbs/bbblbss/.sbbss/..sss',
)
_FIRES = (
    '...x/...b/..bh../..bhs.b/.hbhs.b/.bhhhbb/bhlhlbs/bhNNhbs/.hNhbs/..hss',
    '...b/..hb/..bb./.bhb./.hhb.sb/hhlbsb/bhNNhb/bbhNhbs/.bbhbs/..ss',
    '..b/..hb..b/.bhs.b/bhhbsb/.bhbhbs/.bhNhbb/bhNNNhbs/bbbNhbs/.bbhss/..ss',
)
_RAYS = ('..h/.h/N', 'hhl', '..b/.h/b', 'b/h/l','h/b','b./.x','h/.h/..b',
         'hx./..l','x../.h','x./x./.h','..x/.b/s', 'b.b/.h','h/.h/', 'h..b')
_HALO = ('..h./.b../s...', '..bbl/.b../s.../s', '..hbb/.h../b.../s',
         '.bh./b..h/s./s', '...b/.lh./h.../b', '.hh/h/../b',
         '...x./..h../.h/b/.../s', '.hlb/b.../s/s')
_SWIRLS = ('..hhhhh/.hN...bs/hb..h..s/h..bb..s/b..shhs/.s....s/..hhhb',
           '...hhh/.hh...s/hb..x..s/h..hl..s/b..b..s/.b..ss/..ss',
           '..hhl/.h...b/hb.h.bb/h..ls.s/b...bb/.s..s/..ss')
_CLOUD = ('..hh/.hNhb/hbbhbs/bbbsbss/ssbbss',
          '.hhh/hNhbs/hbbbb/bbsbs/.sss',
          '.hlbh/hNblbs/hbbbss/.bss',
          '..hh/.hNbb/hbbbls/bbssbb/.s.bs')
_BEAMS = ('.......x/......h/.....h/....N/...N/..h/.h/b',
          '......hb/.....hN/....hN/...hN/..hN/.bN/sh',
          '.......h/......lh/.....bN/....bN/...hN/..hN/.hh/bh',
          '.......h/......h/.....N/....h/...N/..h/.h/h')


def _rays(d, count, halos=False):
    for q in d.r.sample(range(4),count):
        x = d.int(0,2) if q%2==0 else d.int(10,12)
        y = d.int(0,3) if q<2 else d.int(10,12)
        d.mark(x,y,d.pick(_HALO if halos else _RAYS),q%2,False,q>=2)


def _glow(d):
    x, y, pick, n = 4+d.spread,d.int(3,5),d.pick,d.n
    _rays(d,d.int(2,4))
    if 'traffic light' in n:
        d.mark(x,1,'QQQQQ/QhbbR/RbDsR/RbbbR/RRRRR/RXXXR/RXKXR/RXXXR/RRRRR/RFFFR/RFVFR/RFFFR/RRRRR',edge=True)
        d.mark(x-2,1,'bh/b/s')
        d.mark(x+5,1,'hb/.b/.s')
        d.mark(x+2,14,'P/Q')
        role = 'traffic signal'
    elif 'nail cutter' in n or 'scissor' in n:
        d.mark(2,y-2,pick(('N........N/.P......P/.QP....PQ/..QP..PQ/...QPPQ/....XH/...QPPQ/'
                        '.hhh..hhh/h..b..b..h/b..b..b..b/.sss..sss',
                        '..N....N/..QN..NQ/...P..P/...QP.P/....XH/...h..h/..h....h/.hhh..hhh/'
                        'h..b..b..h/b..b..b..b/.sss..sss')),edge=True)
        role = 'cutting shears'
    elif 'ghost' in d.words:
        d.mark(x-1,y-1,pick(('...hhh/..hNbbb/.hbbblbs/.bbAbAbs/hbbAbAbbs/bbbbbbbbs/bhbhbbbbs/'
                               '.bhbbbbs/.bbbbsbs/.bs.bs.s/b...s',
                             '..hhhh/.hNbbbs/hbbbbbbbs/bAAAbbAbs/bAAAbbAbs/bbbAbbbbs/hbbbbbbbbs/'
                             '.bbbbbsbs/.bb.sbs/.s..s.s')),d.flip,True)
        d.mark(0,d.int(6,9),pick(_ARMS),edge=True)
        role = 'wraith'
    elif 'desk lamp' in n:
        d.mark(3,1,'..hbbhhh/..bblbbbs/.hbbb..bs/hHHHbb.b/..N...bs/.N...bb/....bb/.....b/......b/.......b/.......b/....hhhbbs/...hbbbbbbb/...sssssssss',edge=True)
        role = 'jointed desk lamp'
    elif 'bulb' in n or 'lamp' in n:
        d.mark(x,y-1,pick(_BULBS),d.flip,True)
        role = 'filament bulb'
    elif 'beam' in n or 'ray' in n or 'laser' in n or 'waser' in n:
        flip = 'ray' in n
        heavy = flip or d.pal['b'] in 'RQ'
        d.mark(x,y,pick(_BEAMS[1:3] if heavy else _BEAMS),flip,True)
        if 'laser' in n:
            d.mark(x-1,y+5,pick(('.hb./hNhb/bhbs/.ss', '.h./hNh/.b','hl./bhs/.sb')),edge=True)
        if 'beam' in n:
            d.mark(x+3,y-2,'.h./hNh/.h')
            d.mark(x+5,y,'..N/.hh/.h')
            d.mark(x-2,y+1,pick(_RAYS))
        if 'waser' in n:
            d.mark(x+5,y+3,'..h/.b/b./.s')
        if flip:
            d.mark(x-1,y-1,pick(('.h/hNh/.b','hb/bN','Nbb/bh/b')))
            d.mark(x+6,y+6,pick(('h/.N/..b','h/.hN/.b','hh/.h/.b')))
        role = 'concentrated ray'
    elif 'wisp' in n or 'fire' in n:
        d.mark(x,y-1,pick(_FIRES),d.flip,True)
        role = 'will-o-wisp'
    elif 'star' in n or 'boom' in n or 'explode' in n:
        d.mark(x,y,pick(_FLARES),d.flip,True)
        if 'boom' in n:
            for u,v in ((x-2,y-2),(x+6,y-2),(x-2,y+6),(x+6,y+6)):
                d.mark(u,v,pick(('.h/bh/.sb','..h/.h/bb','hbb/.s/.b','h/.h/..h')),
                       u>x,False,v>y)
            d.mark(x+2,y+2,'.h/hNh/.h')
        role = 'starburst'
    else:
        _rays(d,d.int(1,3),True)
        d.mark(x,y,pick(_ORB),d.flip,True)
        d.mark(x+2,y+2,pick(('.l/hNh/.h','hN/Nh','hl./.N./..h')))
        role = 'halo'
    return 'Radiance · '+role


def _vortex(d):
    n, r, pick = d.n, d.int, d.pick
    if 'ball' in d.words:
        return _ocular(d)
    if 'cloud' in n or 'mist' in n or 'steam' in n or 'fog' in n or 'gas' in d.words or 'miasma' in d.words:
        for x,y in ((8,r(3,6)),(2,r(4,7)),(r(4,6),r(1,4)),(r(5,7),r(6,8))):
            d.mark(x,y,pick(_CLOUD),False,True)
        for x in (1,8):
            d.mark(x,r(11,13),pick(('hhll','.x.hhh.','lll..h','hs..b','b..x')),d.flip)
        return 'Suspended vapour · cloud bank'
    if 'portal' in n or 'maelstrom' in n or 'dimensional' in n or 'spiral' in d.words or 'black hole' in n:
        _rays(d,4,True)
        d.mark(4+d.spread,r(3,5),pick(_SWIRLS),d.flip,True)
        return 'Portal · broken outer rings'
    x = r(6,9)
    w = min(x,15-x,r(4,6))
    y = r(1,4)
    d.mark(x-w,y,'..'+'h'*(2*w-3)+'/.'+'N'+'b'*(2*w-3)+'x/'+'b'+'s'*(2*w-1)+'b',edge=True)
    delta = 1 if d.flip else -1
    for j in range(1,5):
        y += r(2,3) if j<3 else 2
        x = max(5,min(10,x+delta*r(1,3)))
        w = max(1, w - r(1,2))
        d.mark(x-w,y,'h'+'b'*(2*w-1)+'s/.'+'s'*(2*w-1),j%2,True)
        delta = -delta
    d.mark(max(1,x-2),y+1,pick(('..h/.s/b','b/ss','..h/.b/..s')),d.flip)
    d.mark(r(0,2),r(6,12),pick(_RAYS))
    d.mark(r(11,13),r(6,12),pick(_RAYS),True)
    return 'Air current · staggered funnel'


# Ocular monsters. White cornea and the reflected glint lie on two
# different planes. The bombs get metal ferrules, never pupils.
_SCLERA = (
    '..hhhhhh/.hNNNNNNb/hNNNOOONNb/bNNOOOOOOb/bNOOOOOOQs/sNOOOOOQQs/.sOQQQQQs/..ssssss',
    '...hhhhh/..hNNNNbb/.hNNNNNOOb/hNNNOOOOOOb/bNOOOOOOQQs/.sOOOOOQQs/..sssssss',
    '..hhhhh/.hNNNNNb/hNNNOOONb/bNOOOOOOs/bNOOOOOQs/sNOOOOQQs/.sOQQQQs/..sssss',
    '....hhhh/..hhNNNNb/.hNNNOOOOb/hNNNOOOOOQb/bOOOOOOOQQs/.sOQQQQQQs/..sssssss',
)
_PUPILS = ('.bbb/hNAbs/bAAbs/bAAbs/.sss', '.hhh/bNNbb/bAAAb/sAAAs/.sss',
           '.hhb/hNAbs/bAAAs/sAAss/.bss', '.b./hNb/bAb/bAs/.s',
           '..h/.hNb/bNAAb/bAAAs/.bss')
_TAILS = ('..s/.b/b./s./.b/.x', 's/.s/.b/.b/b/.x', 'b./.b/.s/..b/.l',
          's.../.b../..hb/...l','...s/..b/.bb/b/.x', 's/b/h/.b/.s/.x')
_FUSES = ('hhh/..b/..Q/..R', '.hN/.b./Q../R', 'h./hb/.O/.R/.R',
          'Nhh/..Q/..R/..R','..x/.hl/Q/R')
_LENSES = ('..hhhhh/.hNbbbbs/hNbAAAbs/bbANANAs/bbAAAAbs/sbbbbbss/.ssssss',
           '.hhhhh/hNsbbsb/bbANANs/bsAAAbs/sbblbss/.sssss',
           'hhhhh/hNbbb/bANAb/bAAAb/sbbbs/sssss')


def _ocular(d):
    n, pick, r = d.n, d.pick, d.int
    if any(k in n for k in ('bomb','grenade','explosive','landmine','rollmine')):
        x, y = 4+d.spread, r(5,7)
        d.mark(x+2,y-4,pick(_FUSES),d.flip)
        d.mark(x+1,y-2,'QNPQ/PRRR',edge=True)
        d.mark(x,y,pick(_ORB),False,True)
        d.mark(x+1,y+3,pick(('QxxxQ','shhhh','bsss','xllsx')))
        for u in (r(0,3),r(10,13)):
            d.mark(u,r(0,5),pick(('..H/.C','C/.H','.H/X/.C','C./.H','..H/CC')),u>7)
        if 'grenade' in n:
            d.mark(x+4,y-2,'QRR/.QR/..P/..R')
        return 'Blackpowder · smoking fuse'
    if any(k in n for k in ('camera','eyebot','terminal','visor')):
        x, y = 4+d.spread, r(4,6)
        d.mark(x+4,y-4,pick(('...L/..Q/.Q/R','X../.P./..R/..R','.N/.P/.R/R')),d.flip)
        d.mark(x-2,y+1,pick(('bN/Qs/Rs','OP/PQ/RR/Rs','P/QQ/RR/sb')),edge=True)
        d.mark(x,y,pick(_LENSES),False,True)
        d.mark(x+2,y+6,pick(('VWW','.W/V./W','VV/W','WBW')))
        return 'Optics · brass-rimmed lens'
    if 'spore' in n:
        x, y = r(4,5),r(4,5)
        for k in range(5):
            d.mark(r(1,3) if k%2 else r(9,12),2+k*2,pick(_BUDS),d.flip,True)
        d.mark(x,y,pick(_ORB),False,True)
        d.mark(x+r(1,3),y+2,pick(('.bs/xh./.b','..x/.s/xs','hxh/.b/.s')))
        d.mark(r(3,10),r(0,2),pick(_SPORES))
        return 'Bladder · gas spore'
    if any(k in n for k in ('sphere','orb','ball','sunlight')):
        _rays(d,r(2,4),True)
        x,y = r(3,5),r(3,5)
        d.mark(x,y,pick(_ORB),False,True)
        d.mark(x+1,y+2,pick(('.hlb/h..s/.ss','x../.lx/..zz','h.x/.l./b.h')))
        return 'Suspended sphere · crescents'
    gazer = any(k in n for k in ('gazer','beholder','mindwitness','spectator','gauth'))
    x, y = r(2,4),r(5,6) if gazer else r(3,5)
    shell = pick(_SCLERA)
    w = max(map(len,shell.split('/')))
    if gazer:
        for u in (r(1,3),r(5,7),r(10,12)):
            j = r(0,2)
            d.mark(u,j,pick(('NO/Ab/.s/.b/.s/.b','hN/bA/s/s/.b/.s','ON/Ax/s/.b/.s/.b')),
                   u<6,True)
        d.mark(x+2,y+7,'sAAAs/NANAN/.YsY')
    else:
        if 'wing' in n or 'fly' in n:
            d.mark(0,y-2,'Nh/ZZP/ZPP/.Pbb/..bs')
            d.mark(12,y-2,'Nh/ZZP/ZPP/.Pbb/..bs',True)
        for j in range(r(1,3)):
            d.mark(r(2,11),y+5+r(0,1),pick(_TAILS),j%2)
        if 'weep' in n:
            d.mark(x+2,y+6,'B/B/BW/.Z')
        d.mark(r(0,3) if d.flip else r(10,12), r(0,2),pick(_HALO),d.flip)
        if r(0,1):
            d.mark(r(0,1) if not d.flip else r(11,12),r(7,11),pick(_SPARKS),not d.flip)
    d.mark(x,y,shell,False,True)
    d.mark(x+r(1,w-6),y+1,pick(_PUPILS))
    return 'Iris · '+('compound eyestalks' if gazer else 'floating eye')


# Elemental bodies: separated rock fists, whip-like foam, hollow wind coils,
# translucent facets, spinning astral cores. No generic humanoid template.
_ROCKS = ('..hh/.hNhb/hbbbs/bbsss/.sssd','..hh/.hNb/hbbls/bbsss/.ss',
          '.hhh/hbbs/bbss/.sd','.hhl/hNbsb/hbbss/bsssd/.dd',
          '.hhh/hNbb/hbsb/bbss/.ss')
_ROCKHEAD = ('..hhh/.hNbbb/hblbbs/bAAsAs/sHAsHs/.bssb/.sssd',
             '.hhh/hNhbb/hbbsb/bHsHs/bAsAs/.sss',
             '.hhhhh/.hNbbbs/hbbslbs/bAAAAAs/sHAAsHs/.bsbbs/..ssd')
_WAVES = ('....hhhl/...hNZZbb/..hhb..ss/.hNbb../.hbbbs/bbbbbs/bbblbbs/.bbsbbbs/..bsssbb/..ssbbbs',
          '...hhh/..hNNhb/.hNbbbs/hhbbss/hbbs/bbblb/bbbbbb/sbbbbbs/.bssbbl/..ssbbs',
          '....hh/...hNhhb/..hNbbbs/.hbbbs.s/hbbbs/hblbbs/bbblbbs/ssbbssb/.ssbss')
_SHARDS = ('..N/.Zh/.hb/.bb/.bs/bbs/ss', '.N/.h/hb/bs/bs/.s', '.N./hZb/hbb/hbs/bbs/ss',
           'N/hb/hb/bs/.s/.s', '..N/.hZ/.hb/.bs/.ss/s')
_WIND = ('..hhhl/.hN...s/bh/b..hh/.hbbbs/...bbbs/.hb..bs/s...bs/..ss',
         '..hhhh/.h...h/b..lb/.hbbs/..bbbs/.b..bs/...bs/..ss',
         '....hh/.hhNbb/h...sb/.hbbs/...bbs/.hx.bs/b..bs/..ss')
_SPARKS = ('..h/.h/lb/.s', 'h..b/.h./x./', 'h./.b/b/.s', '..x/.h/h/.s',
           '..h/.h/b/b/.x', '.l/hb/.s/b')
_CROWNS = ('h.h.h/bbbbb/sssss', 'H.H.H/XHHHX/KKKKK',
           '..N/.XHX/HXHXH/JKKKJ')


def _element(d):
    n, pick, r = d.n, d.pick, d.int
    x = 4+d.spread
    y = r(2,4)
    if 'eye' in d.words or 'orb' in d.words:
        return _ocular(d)
    if any(k in n for k in ('lightning','electric','voltaic','thunder','spark','static charge','static energar')):
        kind = 'lightning'
    elif any(k in n for k in ('air','wind','cyclone','storm','mist','sylph','breath','hurrican','twister','tornado','squall','vapour','fume')):
        kind = 'air'
    elif any(k in n for k in ('earth','rock','mud','stone','matter','clay','dust','litho','metal')):
        kind = 'stone'
    elif any(k in n for k in ('flam','fire','burn','lava','inferno','torch','heat','blaze','magma')) or 'ash' in d.words:
        kind = 'fire'
    elif any(k in n for k in ('water','flood','fluid','moat','tidal','steam','wave','bloody','ooze','splash','ocean','slime','sea spirit')):
        kind = 'wave'
    elif any(k in n for k in ('ice','frost','cold','freeze','crystal','shard')):
        kind = 'ice'
    elif 'stalker' in n:
        kind = 'stalker'
    elif any(k in n for k in ('astral','cosm','celestial','solar','star','force','space','void')):
        kind = 'astral'
    else:
        kind = pick(('air','wave','fire','stone','ice','astral'))
    if kind=='lightning':
        _rays(d,r(2,4))
        d.mark(x-1,y-1,pick(('.....hhbb/....hNbb/...hNbs/..hNbs/.hNbbbbbb/hNhhhhhbs/....hNbs/...hNbs/..hNs/.hNs/.hs/s',
                             '....hhhh/...hNbb/..hNbb/.hNbs/hNbbbbbb/hhhhNNbs/..hNbs/..hbs/.hbs/.hs/h/b')),d.flip,True)
        d.mark(0,r(2,7),pick(_SPARKS))
        d.mark(12,r(3,7),pick(_SPARKS),True)
    elif kind=='stone':
        d.mark(x,y+4,pick(('hhhhh/hbbbbbs/bhbbsbs/.bbbs/.sssd',
                           '.hhhh/hbbhbb/bssbbs/.bssb/..ss')),d.flip,True)
        for u in (1,10):
            d.mark(u,r(5,9),pick(_ROCKS),u==10,True)
        for u in (r(2,5),r(8,11)):
            d.mark(u,r(12,13),pick(('hb/sb','hhb/.ss','b/.ss','..h/.b/s')),d.flip)
        d.mark(x,y-1,pick(_ROCKHEAD),False,True)
    elif kind=='ice':
        for u in (1,4,8,11):
            d.mark(u,r(1,8),pick(_SHARDS),u>6,True)
        d.mark(x,y,pick(('...N/..hZb/.hZhbs/hZhbbs/hhssbs/bhbbss/.bbbs/..ss',
                         '..N/.ZZh/hNhbb/hhbbbs/bbbsbs/sbshbs/.bbss/..ss')),d.flip,True)
        d.mark(x+1,y+4,'AWAbA')
        d.mark(r(4,8),12,pick(_GLEAMS))
    elif kind=='astral':
        _rays(d,r(2,4),True)
        d.mark(x,y+1,pick(_SWIRLS),d.flip,True)
        d.mark(x+2,y+2,'.x/hNh/.h')
        d.mark(r(4,9),r(11,12),pick(_SPARKS))
    elif kind=='wave':
        d.mark(r(1,2),r(5,8),pick(_ARMS),False)
        d.mark(r(9,10),r(4,7),pick(_ARMS),True)
        d.mark(x,y-1,pick(_WAVES),d.flip,True)
        d.mark(r(0,2),r(11,13),pick(_SLICK))
        d.mark(r(7,8),r(11,13),pick(_SLICK))
        d.mark(x+2,y+4,'AZbAZ')
    elif kind=='fire':
        for u in (r(0,2),r(10,12)):
            d.mark(u,r(4,8),pick(_SPARKS),u>6,True)
        d.mark(x,y-1,pick(_FIRES),d.flip,True)
        d.mark(x+2,y+4,'AsAs')
        d.mark(x+r(-1,3),r(12,13),pick(('hhbb/.s.','s.h/b..x','..x/ss.s')))
    else:
        _rays(d,r(2,4))
        d.mark(x,y-1,pick(_WIND),d.flip,True)
        if kind=='stalker':
            d.mark(x+1,y+2,'.bbs/HA.AH/.s.b')
        d.mark(r(3,7),r(11,12),pick(_TAILS),d.flip)
    if set(d.words) & {'king','prince','queen','lord','elder','royal'}:
        d.mark(x+1,0,pick(_CROWNS))
    return 'Element · '+kind


# Each trove opens to reveal an icon of its own cargo or magic. Shapes use
# no more than five columns so the negative space around a lid stays open.
_CACHE_SIGNS = {
    'item':'.H./HNH/.X','food':'.G./DCD/DDY/.Y','gem':'.ZZ./ZWWB/.WV/..V',
    'potion':'.K./.Z./Z.W/BUW/.V','scroll':'NOO/O.Q/O.Q/NOO',
    'tool':'N.P/.Q/.P/.J', 'armor':'Q.Q/PNP/PPQ/.R',
    'weapon':'...N/..P/QP/J.Q','ring':'.ZN./H..X/X..K/.XK',
    'spellbook':'VOOV/WZZW/VQQV', 'wand':'..H./.HNH/.XH/K',
    'amulet':'O..O/.ZX./.WB/..V', 'implant':'..Q/NRQ/NRQ/..Q',
    'unihorn':'...O/..ZN/.NO/QL','fire':'..C/C.D/DHD/YCY',
    'cold':'Z.Z/.B./Z.Z','disintegration':'PO.Z/..X/.V.Q/S..N',
    'hallu':'.IT/BGT/HCD/.U','confusion':'TUT/..I/.T./..U',
    'energy':'..H/.WX/XH/.W','health':'N.N/DDD/.D',
    'stun':'..Z/.XB/XHW/.V','poison':'GGG/AFA/.G/F.F',
    'numb':'.P./ZVZ/.P./.Q','shock':'.H/XH/.XH/.H',
    '42':'N..HH/N.N.H/NNH../.N.HH','attractive':'U..U/YUUY/.DD',
    'smart':'..N/ZZP/VPV/.Q','teleport':'..W/.B.W/W.B/V',
    'lucky':'.G./GHG/.F/.F','acid':'..G/.G./.HG/GF.G',
    'sleep':'OOO/..O/.O./OOO','burning':'.C./H.C/CDH/.Y',
    'dimming':'..P/.QR/RR/.R','fear':'NNN/AOA/OQO/Q.Q',
    'glib':'..Z/.NW/.WV/V.V','inviso':'P..P/.../.Q./P..P',
    'scratch':'..Q./.P.P/Q.P/P',
    'stone':'.OQ/NQP/PRP','freeze':'.Z./ZBZ/.W/.B',
    'speed':'XX./.XH/XX./H','telepathic':'P..P/.WW/B..B',
    'clairvoyant':'.Z./WBW/.Z','ethereal':'.Q./Z.W/.P./.W',
    'intelligent':'WXW/BHB/.X','skillor':'.H/HXH/.N./.Q',
    'techer':'O.O/PPP/P.P/QRQ','stoning':'..P/.NQ/QRP/PRQR',
    'sickness':'GGF/.F/G.F/.G','controlled':'OBN/.W./NBO',
    'healing':'.N./NDN/.N','lava':'C.H/DHD/YYY',
    'ice':'..Z/.ZB/ZWB/PVQ','drill':'PQP/.PN/.Q./.P',
    'power':'..X/HX/XHH/.X','vitality':'DD.D/DHDD/.UD/..D',
    'lsd':'BWG/GTU/HCY','boxer':'DD./YDD/YDY/.Y',
    'unsteady':'..H/.X./.K./X','venom':'G.H/FOG/.F/F',
    'clamping':'P.P/.Q./P.P','electro':'X..H/.HH/H..X',
    'sliming':'.G./GFG/FGF/F.F','warp':'.TW/T.S/TU./.I',
    'happy':'N.N/.../H.H/.X','charisma':'X.X/HHH/.X',
    'corrosion':'G.G/.F./QGQ/R.R','yawning':'..Q/.OP/P.Q/.P',
    'flaming':'.H./C.D/DHC/CY','dim':'.P./Q.R/.R',
    'fearful':'OOO/AOA/QQQ/.Q','fliction':'.Y./DHD/Y.Y',
    'wonderful':'.N./HXH/.X','petro':'.QQ/OQQ/QRQ/RRR',
    'tough':'NNP/PNP/.R','leveling':'.N./WHW/.X/.K',
    'blizzard':'Z.W/.Z./B.W/W.B','bear':'K.K/XKX/JQJ/.J',
    'blind':'P.P/.P./R.R','mana':'.Z./.W./BBB/.V',
    'hitpoint':'.D./DDD/.Y./.D','hidden':'.R./P..P/.R',
    'expert':'H.H/XHX/XKX','techup':'NQZ/.N./WPW/.R',
    'chiller':'Z.Z/BWB/.W./.B','pestilent':'GF./.FG/G.F',
    'porting':'..W/W.W/W.W/.B','glibbery':'..W/.ZV/.WV/W',
    'huro':'.X./W.H/.W./.V',
}
_CACHE_LIDS = (
    '.hhhhh/hNhhbbs/bbbsbbs/bs..sss',
    '...hhh/.hhNbbs/hbbbbbbs/ss...sss',
    '..hh/.hNbbs/hbbbbs/ss..ss',
    '....hhh/..hhbhs/.hbbbs/hbsss/ss',
    '.hhlh/hNbhbbs/bsssbbbs/....ss',
)
_CACHE_BASE = (
    '.hhhhhXhh/hXbbbNKbXs/bXbbXAxbXs/bKbbbKbbKs/sKssssssKd',
    'hhhhhXhhh/hXbbXAxbX/bXbbXKbbK/sKssssssK',
    'hXhhhOhhXhb/bXbbXAXbXbs/bKbbbKbbKbs/sKssssssKsd',
    'hXhhOOhXh/bXbXAXbXs/bXbbKbbKs/sKsssssKd',
)
_TONGUES = ('..YY/.DY/.U/D./Y','..YY/.DY/D./.U/.DD', '...Y/.DDY/D/.DU',
            'Y./DY/.U/.D/.YD/..Y', '.DDY/DU/Y/.DD/.YY','Y../.DY/..D/.UD/.Y',
            '.DY./.UDY/..D/.DY/Y', '...Y/..DY/.D./D./Y.Y')
_LIDS = ('..hhhhhh/.hXbbbbXb/hbXbsbsXbs/sNNsNsNsNs',
         '..hhhh../.hbbXbbh/hbsXNXbbs/sNsNNNsNs',
         '....hhh/..hhNbbh/.hbXbbsbs/hXssbsNsN/sNNsN',
         '.hhh/.Xbbsb/hXbbbsbb/sNsNsNsN',
         '...hhhhhh/.hhbbbbbs/hbsNsNsNN/NsN',
         '.hhhh/hbXbsbs/bXbbsbsbb/NsNsNsNsN')


def _trove(d):
    r, pick = d.int, d.pick
    cargo = next((k for k in d.words if k in _CACHE_SIGNS), 'item')
    x = r(2,4)
    y = r(8,10)
    large = bool({'giant','enormous','big','large'} & set(d.words))
    lid = pick(_CACHE_LIDS)
    d.mark(x+r(-1,1),y-r(5,7),lid,d.flip,True)
    body = pick(_CACHE_BASE) if not large else pick((_CACHE_BASE[0],_CACHE_BASE[2]))
    d.mark(x,y,body,False,True)
    d.mark(x+3,y-4,_CACHE_SIGNS[cargo],False,True)
    if large:
        d.mark(1 if d.flip else 11,r(11,13),pick(('NHX/XKK','.NHX/XXKK','NH/KKX/JK')),d.flip)
    d.mark(r(0,1),r(1,6),pick(_SPORES),True)
    d.mark(r(11,12),r(0,6),pick(('.H./HNH/.X','..H/.X./H','.Z./ZNZ/.W','X..H/.N')),False)
    return 'Opened trove · '+cargo


def _mimic(d):
    n, r, pick = d.n, d.int, d.pick
    role = 'coffer'
    x, y = r(2,4),r(7,10)
    if 'door' in d.words:
        # The jamb is the jaw. Knob and hinges remain on the outside edge.
        d.mark(x,2,'..hhhhh/.hhbhbbs/hbbsbbsb/XbAANbbK/bbNANbbs/bbAAYhNs/bbNAAbXs/bbAANbbs/XbNANbbK/bbAAYbbs/bsbbbsss/sssbsssd',d.flip,True)
        role = 'door'
        y = 8
    elif 'book' in n or set(d.words) & {'scroll','map','tome'}:
        d.mark(2,y-4,'.hhh....hhh/hNNOh..hOONh/bNNNObbONNNs/bOAOObbOOAOs/sNOANssNAONs',d.flip,True)
        d.mark(2,y+2,'NsNsNssNsNsN/hbbbbssbbbbs/.ssssddssss',edge=True)
        role = 'folio'
    elif set(d.words) & {'potion','ring','wand','implant','rod','staff','hat','cloak','foodstuffs','cake','boulderer'}:
        signs = {
            'hat':'...hh/..hbb/..hbbs/.hbbbs/.XXXXb/hbbbbbbbs',
            'cloak':'..hhhb/.hbsbbs/.hbXXbs/hbsbsbbs/hbsbsbbs/bsbsbsbs',
            'potion':'..KK/..NZ/..ZP/.ZZWP/hNbbbs/.bbbb',
            'ring':'.NXXX/NK..HX/X....X/X....K/KX..X/.KKKK',
            'staff':'...HX/..XWX/..XK/.XK/.J/J',
            'rod':'....h/...hb/..hb/.bs/bs/s',
            'cake':'...X/...N/.NNONN/OLLLLLO/KLJJJLK/OOOOOOO',
            'foodstuffs':_CACHE_SIGNS['food'],
            'boulderer':'..hhh/.hbbbs/hbblbbs/hbbbbss/bbbssss/.sssss',
        }
        cargo = next(k for k in d.words if k in signs or k in _CACHE_SIGNS)
        sign = signs.get(cargo) or _CACHE_SIGNS[cargo]
        width = max(map(len,sign.split('/')))
        y = max(y,8)
        d.mark(x,y-2,'.hhNhhh/hbblbbbs/sNsNsNsN',d.flip,True)
        d.mark(x,y+2,'NsNsNsNs/bblbbbbs/.ssssss',edge=True)
        d.mark(x+(8-width)//2,y-3-sign.count('/'),sign,d.flip,True)
        role = 'false '+cargo
    else:
        up = pick(_LIDS)
        small = bool(set(d.words)&{'baby','small','mini','lil','petit','minuscule'})
        if small:
            up = _LIDS[3]
        if 'perma' in n:
            d.mark(x+r(1,4),max(y-up.count('/')-4,0),pick(('.X./XNX/.K','X.X/XXX/.K','..N/.XX/K.K')))
        if 'flying' in n:
            d.mark(0,y-4,'Z./ZZ/ZPV/.PB')
            d.mark(12,y-4,'Z./ZZ/ZPV/.PB',True)
        d.mark(x+r(-1,1),y-up.count('/')-1,up,d.flip,True)
        body = pick(_CACHE_BASE) if not small else 'hXbXXbXs/bXbAAbXs/bKssssKs'
        d.mark(x,y+1,body,False,True)
        d.mark(x,y+1,pick(('NsNNsNsN','sNsNNsNs','NsNsNsNs','NNssNNsN')))
    side = r(0,1)
    d.mark(x+3 if side else x,y,pick(_TONGUES),side)
    d.mark(11 if side else 0,r(7,10),pick(_TONGUES),side)
    if role=='folio':
        d.mark(r(1,10),r(0,3),pick(('h.h/.b/s/.x','l../.x./..s','..N/.b/b/bs','s.b/h./x')),d.flip)
    if 'mindflayer' in n:
        d.mark(x+2,y,pick(_TONGUES),d.flip)
    elif 'vamp' in n or 'tuski' in n:
        d.mark(x+1,y-1,'N....N/O....O')
    # One free tongue coils up from the hinge, so species are readable
    # even when both bottom corners are occupied by treasure fittings.
    bend = pick(('..Y/.DY/DU./.D./.DY/..Y', '...U/..D/.D./.DY/..D/...Y',
                 'D..Y/DUY./.D./..D/..YY', '.YY/.U/D/Y./.DY/..D',
                 'DU/..Y/.D/..DY/...Y','..U/.D/D/.DY/..Y'))
    left = r(0,1)
    u = 0 if left else 12
    top = max(0,y-r(4,8))
    d.mark(u,top,bend,not left,False)
    if r(0,1):
        d.mark(r(1,4) if not left else r(10,12),r(1,4),pick(('..l/.x/.b','D./.U/.Y','l./.x','h.b/.x/.s')),not left)
    return 'Mimic · '+role


# Siege engines have a three-quarter chassis. Elevation, muzzle shape, grip,
# power source and undercarriage vary independently. The barrel meets the
# central bearing, even when the foot switches to a tripod.
_BASES = ('.Qhhhhh/hPssssbP/ssRAARss', '..OPPP/.hQRRQs/hbssbbsb/ss....ss',
          '..hhhl./.PsbbsQ/QQbssbQ/Ps....sP',
          '..PPP./.hsssb/hb.P.bs/R..R..R','..QOP/.hPPRb/bbbsssb/ssssssd')
_HUBS = ('.hhhb/hNbbbs/bbAXbs/bbRXbs/.ssbs',
         '.hhhhh/hNbbbsb/PsbXAbs/PsbRAss/.sssssd',
         '.hhbb/hNbbbs/bWPQRs/bbsbss/.sss',
         'hhhb/hNbbs/bQXXs/bRsbs/ssssd',
         '..hhh/.hNbsb/hbRXbs/bbRAss/ssbbss')
_GUNS = (
    'PNhhhhb/QRbbsbs/RRsss',
    'QNhhb/QRAss/PNhhh/RRsss',
    'PNQ/PQhhb/RRQbsbs/..sssss',
    'PN/PQhb/.Rbbbs/...Rsbs/.....ss',
    '......h/....hhb/PNhhbbs/PQbbs/RRss',
    '.Phhhh/PQbsbs/RRssss',
)
_AERIALS = ('X../.P/.P/.R','.W/PR/.P/.R','..H/.P/R/R','H./.P/.R',
            'P..P/Q.P/.R/.R', '..X/.Q/.P/R')
_ARROW = ('..P/NQPPP/.QP','N..Q/QPPQ/..RQ','..Q/NQPOP/.QP')
_EMITTER = ('..h/hb./.b/.s', '.l./hBh/.b','..h/.h./h.b/..s',
            'h../.l/hh./..b')
_TOWERS = ('hh.hh.hh/bbbbbbbs/ssbbssss/.hbbbbs/.bAAAAs/.bXAXbs/.ssbbss/hbshbbbs/ssbbssss',
           '.hhhhh/hbbhbbs/sbbbbbss/.bAAAbs/.bXAHbs/.bbbsbs/hbbsbbbs/sssbsssd')


def _turret(d):
    n,r,pick = d.n,d.int,d.pick
    if any(k in n for k in ('tower','spire','pillar','column','monolith')):
        d.mark(r(3,5),r(1,4),pick(_TOWERS),False,True)
        d.mark(r(2,7),r(12,13),pick(_BASES[:1]),d.flip)
        _rays(d,r(1,3))
        return 'Watchtower · battlement'
    y = r(4,7)
    x = r(7,9)
    base = pick(_BASES)
    j = r(11,12)
    d.mark(x-2,j-3,'...OP/...QR/..PPRQ',d.flip,True)
    d.mark(x-2,j,base,d.flip,True)
    d.mark(x+r(0,2),y-4,pick(_AERIALS),d.flip)
    d.mark(x,y,pick(_HUBS),False,True)
    role = 'breech'
    if any(k in n for k in ('arrow','dart','dagger','spear','shank','sniper')):
        d.mark(x-5,y-1,'P/.Q/.P/PQ/Q/.Q/P',edge=True)
        d.mark(x-7,y+1,pick(_ARROW)+'PQ',False)
        d.mark(x-3,y+2,'PPQ')
        role = 'bolt'
    elif any(k in n for k in ('speaker','broadcast','sound','scent','dispenser','fragrance','odor','gas')):
        d.mark(x-6,y-1,'P/PQ/PRPPbb/QRRsss/PQ/R',edge=True)
        d.mark(0,r(1,4),pick(_EMITTER))
        role = 'flared horn'
    elif any(k in n for k in ('magic','spell','electric','ice','fire','flam','laser','shock','energy','lightning','electro')):
        d.mark(x-5,y,pick(('..hhh/.Phhb/RPRss/.Rbss/..sss',
                           '.hhb/PPbbs/bRsbs/.sss','..hhb/.Qbbs/Psbs/.Qbbs/..sss')),False,True)
        d.mark(0,y-1,pick(_EMITTER))
        role = 'projector'
    else:
        gun = pick(_GUNS)
        d.mark(x-6,y+r(-1,1),gun,False,True)
        if 'machine' in n or 'smg' in n:
            d.mark(x-5,y+3,'XKXK/KJKJ')
    if role=='breech' and (r(0,1) or d.swift):
        # Ejected casing or muzzle flash in front of the open chamber.
        d.mark(0,r(1,5),pick(('Xh/K','x./.l./h','l/.x/..b','W./.h/.x','h../.b./..s')))
    if 'left' not in n and ('right' in n or d.flip):
        d.p = [c for i in range(0,256,16) for c in d.p[i:i+16][::-1]]
    if 'upside-down' in n or 'upside down' in n:
        d.p = [c for y in range(15,-1,-1) for c in d.p[16*y:16*y+16]]
    return 'Artillery · '+role


# Animated architecture and the four suits. Cards have both the rank and
# the suit drawn in pixels. The top corner can lift but the rank is upright.
_RANKS = {
    'ace':'.x./x.x/xxx/x.x/x.x','two':'xxx/..x/xxx/x../xxx',
    'three':'xxx/..x/.xx/..x/xxx','four':'x.x/x.x/xxx/..x/..x',
    'five':'xxx/x../xxx/..x/xxx','six':'.xx/x../xxx/x.x/xxx',
    'seven':'xxx/..x/.x./.x./.x.','eight':'xxx/x.x/xxx/x.x/xxx',
    'nine':'xxx/x.x/xxx/..x/xx.','ten':'x.xxx/x.x.x/x.x.x/x.x.x/x.xxx',
}
_SUITS = {'spades':'..A/.AAA/AAAAA/A.A.A/..A',
          'diamonds':'..D/.DDD/DDCDD/.DDD/..D',
          'hearts':'.D.D./DDDDD/DDYDD/.DDD/..Y',
          'clubs':'..A/.AAA/..R/AA.AA/.AAA./..A'}
_BRICKS = ('hhb/bbs','hhlb/bbbs','hhbb/blbs','hlbbb/bbbss',
           'hhh/hbs','hhlbb/hbbsb','hhhb/hbbs','hhb/bss')
_MOAI = ('..hhhhh/.hNbbbbs/hbsbbbbs/sbbsbbbs/hsAAAsss/bbHRHAbs/bb.bbAbs/.xhbbbs/.sbbsss/.lAAAA/.bbbbs/.ssss',
         '.hhhhhh/hNbbbbbs/bbbbsbls/bAsssAbs/bHAAsHbs/ssblbbbs/.shhbbs/.bbssbs/.bAAAbs/.bbbbb/.ssss')
_BELLS_METAL = ('...X/..hbb/.hNbbb/.hbbbs/hbbbbsb/hbbbsbs/bbbbbss/hhhbbbbb/..sxs',
                '...X./.hhbh/hNbbbs/hbbbbs/bblbbs/bbbbss/hhbbbbs/..xs')


def _wall(d):
    n,r,pick = d.n,d.int,d.pick
    if 'generator' in d.words or 'transmitter' in d.words:
        # Two copper windings on a common base, joined by an arc.
        d.mark(1,11,'NNPPhhhhhbbbQ/PRRQbbbbbbssQ/RRRRRRRRRRRRR',edge=True)
        for u in (2,10):
            d.mark(u,r(3,5),pick(('.NP/PRRQ/.QQ/XXXX/.JJ/XXXX/.JJ/XXXX/.KK',
                                  '.NO/PPPP/.QQ/XXKX/.JJ/XXKX/.JJ/XXKX/.KK')),edge=True)
        d.mark(4,r(1,3),pick(('...h/..h../.Nhhh/....N/...h',
                               '.h...h/h.Nhh/..h./...h')),d.flip)
        _rays(d,2)
        return 'Dynamo · twin coils'
    if set(d.words) & {'cannon','mortar','monolith','speaker','shooter'}:
        return _turret(d)
    if 'hole' in d.words:
        _rays(d,4,True)
        x,y = r(2,4),r(2,4)
        d.mark(x,y,pick(('...hhhhh/.hNNbbbbb/.hbbsAAAhb/hbsAAAbbbbs/bsAAbhsAAbs/bsAbbhsAAbs/'
                         'bsAsssAAAbs/.bAAAAAbb/.bbbbbbbs/...sssss',
                         '..hhhhhh/.hNbbbbbs/hbsAAAbbbs/bsAAbbsAbs/bAAhbsAAbs/bsAhsAAAbs/'
                         'sbAAAAAbbs/.sbbbbbbs/..sssss')), d.flip,True)
        return 'Aperture · spiraling rim'
    if n in ('octothorpe','real octothorpe'):
        _rays(d,3)
        d.mark(r(2,4),r(2,4),'...hb..hb/...bb..bb/hhhhhhhlhh/bbbbbbbbbs/..bs..bs/'
                              '..hb..hb/hhhhlhhhhh/bbbbbbbbbs/.bs..bs/.ss..ss',edge=True)
        return 'Glyph · octothorpe'
    if n=='female symbol':
        _rays(d,3)
        d.mark(4,1,'..hhh/.hhbhb/hb...bs/bb...bs/bs...bs/.bbbbb/..sss/...b/'
                   '...b/.hbbbb/...b/...s',edge=True)
        return 'Glyph · ring and cross'
    if n=='cube':
        return _cube(d)
    if 'bomb rock' in n:
        return _ocular(d)
    if n=='back mirror':
        return _mirror(d)
    if 'blade' in d.words:
        _rays(d,r(2,4))
        d.mark(r(2,4),r(1,2),'........N/.......Nh/......Nhb/.....Nhb/....Nhb/...Nhb/..Nhb/XNhb/'
                              '.XX/.K.X/K...X/X',d.flip,True)
        if 'king' in n:
            d.mark(2,2,pick(_CROWNS))
        return 'Blade · swept guard'
    if 'door' in d.words or n=='iron maiden':
        x = r(3,4)
        d.mark(x,2,'..hhhhl/.hNNbbbb/hbsbsbsbs/hbsbsbsbs/bPKPQPKQb/bbsbsbsbs/bbsbsbsbs/'
                   'bbsbsbsXH/bbsbsbsbs/bPKPQPKQb/bbsbsbsbs/bbsbsbsbs/sssssssss',d.flip,True)
        if n=='iron maiden':
            d.mark(x-2,5,'.P/PQ/PQ/QR/QR/QR/QR/.Q',edge=True)
            d.mark(x+9,6,'P/QP/QP/QR/QR/QR/Q',edge=True)
            d.mark(x+2,3,'PPPPP/PAAAP/QPAPQ/QQRQQ')
            d.mark(x+1,7,'N..A..N/.P.A.P/N..A..N/.P.A.P/N..A..N')
        else:
            if 'siege' in n:
                d.mark(x-2,1,'P..P..P..P..P/QQQQQQQQQQQQQ/RRRRRRRRRRRRR',edge=True)
                d.mark(x+9,4,'P/QP/QR/QR/QR/QR/QR/Q',edge=True)
            d.mark(x-1,r(4,7),pick(('.......LK/....LKKJJ/.LKKKJJ/KKJJ',
                                     'LKK/KJJLK/...KKKL/.....JKKK')),d.flip,True)
        d.mark(1 if d.flip else 12,2,pick(_SPARKS))
        return 'Gates · iron-bound door'
    if 'joker' in d.words or n in ('wild card','ceos card'):
        x,y = r(3,5),r(1,2)
        for u in (0,11):
            d.mark(u,r(3,8),pick(_ARMS),u>5)
        d.mark(x,y,'NNNNNNNO/NOOOOOOQ/NOOOOOOQ/NOOOOOOQ/NOOOOOOQ/NOOOOOOQ/'
                   'NOOOOOOQ/NOOOOOOQ/NOOOOOOQ/NOOOOOOQ/NOOOOOOQ/OPPPPPPQ',edge=True)
        d.mark(x-1,y+1,pick(('..Dh..hD/.DhbhhbDD/XXbbhbbsXX/..KXXXXK',
                            '.hh...DD./hhbbhDDDD/X.bbhbbD.X/..KXXXXK')),d.flip)
        d.mark(x+1,y+5,'A.A..A/..DD../D....D/.DDDD/..bb')
        return 'Deck · jester’s cap'
    if len(d.words)==3 and d.words[0] in _RANKS and d.words[2] in _SUITS:
        rank,_,suit = d.words
        x,y = r(3,5),r(1,3)
        w = 8 if rank=='ten' else r(6,8)
        height = 12 if suit=='clubs' else 11
        effects = pick((_ARMS,_SPARKS,_TAILS,_FEELERS))
        for u in (0,11):
            d.mark(u,r(2,9),pick(effects),u==11)
        # Curl the page around a diagonal axis; the pips and value
        # follow, keeping the rank upright even in the steepest pose.
        skew = pick((-2,-1,0,1,2))
        taper = r(5,6)
        for j in range(height):
            incline = skew if j>=taper else 0
            a = x+incline
            d.mark(a,y+j,'N'+'O'*(w-2)+'Q')
            d.dot(a-1,y+j,'A')
            d.dot(a+w,y+j,'A')
        d.mark(x,y-1,'A'*w)
        d.mark(x+skew,y+height,'A'*w)
        dye = 'D' if suit in ('hearts','diamonds') else 'A'
        d.mark(x+1,y,_RANKS[rank].replace('x',dye))
        d.mark(x+skew+w-6,y+6,_SUITS[suit])
        d.mark(x+w-1,y,'h/s')
        if r(0,1):
            d.mark(x+skew+r(0,3),min(14,y+height),pick(('b.h./.b..b','x./bb','x..x/h..s')))
        return 'Deck · '+rank+' of '+suit
    if 'moai' in n:
        d.mark(r(3,5),r(1,3),pick(_MOAI),d.flip,True)
        d.mark(r(1,4),r(12,13),pick(_SLICK))
        return 'Monolith · long brow'
    if 'starlit' in n or 'starlight' in n:
        d.mark(r(3,6),r(2,6),pick(_FLARES),d.flip,True)
        _rays(d,4,True)
        return 'Sky · starlight'
    if 'bell' in d.words:
        d.mark(r(3,5),r(2,5),pick(_BELLS_METAL),d.flip,True)
        _rays(d,r(2,4))
        return 'Bell · suspended clapper'
    u = r(1,3)
    base = r(12,14)
    tier = int(n[1]) if n.startswith('+') and len(n)>1 and n[1] in '1234' else r(1,4)
    for row in range(3):
        y = base-3*row-1
        a = r(1,4) if row else u
        k = pick(_BRICKS)
        w = k.index('/')
        d.mark(a,y,k,d.flip,True)
        d.mark(min(10,a+w+1),y,pick(_BRICKS),d.flip,True)
    for j in range(tier):
        d.mark(min(12,u+j*3),base-10-r(0,2),pick(('hb/bs','h/b/s','hb/bs/s','hhb/bss')),d.flip,True)
    # A bright eye-slit breaks up the course, so the living wall does
    # not read like static brick terrain.
    d.mark(r(4,7),base-5,pick(('AAAAA/HA.AH','xAAAx/NHAHN','A.A.A/HXAXH',
                              'sAAAs/H..H','AHA.H','AA.AA/HHXHH')),d.flip)
    if 'barrier' in n:
        # Tall iron uprights frame a living barrier.
        for side in (1,12):
            d.mark(side,base-9,pick(('.P/NQP/.P/.Q/.R/.Q/.R/.Q/.R/.P',
                                    '.X/OXO/.Q/.R/.P/.Q/.Q/.R/.Q/.R')),d.flip,True)
    elif 'barricade' in n:
        d.mark(r(1,4),base-3,pick(('.......XK/....XKKKJ/.XKKKJJ/XKJJ',
                                    'XKKK/JJKXKK/....JXKK/......JKX')),d.flip,True)
    elif 'cutoff' in n:
        d.mark(r(0,1),r(5,8),pick(_SHARDS),edge=True)
        d.mark(12,r(5,8),pick(_SHARDS),True,True)
    return 'Masonry · tier '+str(tier)


# The "bad coins" family also contains hostile game pieces. A turned
# pedestal distinguishes a figurine from a pile of loose currency.
_PIECES = {
    'pawn':'..hh/.hNbb/.hbbs/..ss',
    'rook':'h.h.h/bbbbb/bbsbs/.sss',
    'king':'..X/.HXH/..X/hbbbh/.sss',
    'queen':'h.H.h/bbhbb/sbbbs/.sss',
    'bishop':'..h/.hNb/hhAsb/hAsbs/.sss',
    'knight':'...hh/..hbbs/.bAbbs/hbbhbs/ss.bbs/..bss',
    'figure':'..hh/.hNbb/.bAbs/.sbs',
}
_ROUNDS = ('..hl/.hNbh/hbbxbs/bbbbbb/bbxsbs/.hbbs/..ss',
           '.hhh/hNbbb/bbxhb/bshbs/bbbbs/.sss',
           '..hh/.hNhb/hbxbbs/bsbxbs/bbbbb/.sss')
_GOLD = ('hhhb/bbss','hNhhb/bbbbs','hlhh/bbbss','.hhhb/hbbbb/sssss',
         '.hlhh/hbbbs/ssss','hNhh/bhbs')
_GEMS = ('.hNh/hblbs/.hbs/..s','..N/.hlb/hbbs/.ss',
         '.hhl/hbbbs/.bss/..s','hNh/bbs/.s')


def _piece(d):
    shape = next((w for w in d.words if w in _PIECES),'figure')
    x,y = d.int(4,6), d.int(1,3)
    d.mark(x, y+4, d.pick(('.hhh/..b/..s/.bbs/hbbbs/sssss',
                     'hhhhh/.bbs/..s/.hbb/hbbbs/sssss',
                     '.hbb/.bbs/.bbs/hbbbs/sssss')), d.flip, True)
    d.mark(x-1,y+9,d.pick(('hhhhhbb/bbbbbss/ssssssd','hhhhhb/bbssss','.hhbb/hbbbsbs/ssssssd')),d.flip,True)
    d.mark(x,y,_PIECES[shape],d.flip,True)
    if shape=='figure':
        # Painted pawns carry a staff or a flag in the free hand.
        side = d.flip
        d.mark(x-3,y+3,d.pick(('..hl/.bb/ss','h/b/.s/..bs','h..b/bbb/.s')),edge=True)
        d.mark(x+4,y+3,d.pick(('.h/bh/s','..h/.b/b/.s','b/.b/.s/s/ss')),edge=True)
        u = d.int(1,2) if side else d.int(11,12)
        top = d.int(1,4)
        d.mark(u,top,d.pick(('.H/XHX/.K','.h./hsb/.s','hbb/bxs/b','x./xh/.x','.W/hNh/.s')),side)
        d.mark(u+1,top+3,'/'.join('K' if k%2 else 'X' for k in range(d.int(4,9))))
        d.mark(11 if side else 0,d.int(2,10),d.pick(_SPORES))
    else:
        _rays(d,2)
    return 'Game piece · '+shape


def _money(d):
    n,r,pick = d.n,d.int,d.pick
    if set(d.words) & _PIECES.keys():
        return _piece(d)
    if 'dice' in d.words:
        _rays(d,3)
        x,y = r(1,3),r(4,6)
        d.mark(x,y-3,'...hhhhhhhh/..hNNhbhhbs/.hbbbbhbbss/hhhhhhhhbss/'
                     'hbbbbbbbsbs/hbAbbbAbsss/hbbbbbbbsbs/hbbbAbbbsss/'
                     'hbbbbbbbss/hbAbbbAbs/hbbbbbbs/ssssssss',d.flip,True)
        d.mark(11 if d.flip else 0,11,pick(_GOLD),d.flip,True)
        return 'Game piece · die with five pips'
    if n=='bag money':
        d.mark(2,1,'...XRXKX/....KXJ/....XXX/...hhbbs/..hNbbbbss/.hbbbXbbbs/hbbXXXXbbbs/'
                   'hbbXbXbbbbs/bbbXXXXbbbs/bbbbbXKbbbs/bbbXXXXbbbs/.bbbXbbbss/..sssssss',edge=True)
        d.mark(10,12,pick(_GOLD),d.flip,True)
        return 'Hoard · drawstring purse'
    if 'gem' in n or 'crystal' in n or 'diamond' in n:
        for x in (1,10):
            d.mark(x,r(6,10),pick(_GEMS),d.flip,True)
        d.mark(r(3,5),r(2,5),pick(('.hhNhh/hNhlbbs/bhhlbbs/.hbbsb/..bbs/...s',
                                     '..hNhh/.hhblbs/hllbbbb/.hbbbs/..bbs/...s')),d.flip,True)
        _rays(d,2)
        return 'Hoard · faceted gems'
    for i,x in enumerate((1,5,10)):
        y = r(11,13)
        for j in range(1 if 'creeping' in n else r(1,3)):
            d.mark(x,y-3*j,pick(_GOLD),d.flip,True)
    d.mark(r(2,8),r(4,8),pick(_ROUNDS),d.flip,True)
    if 'flying' in n:
        d.mark(1,4,'NZ/ZP/.ZP/..P')
        d.mark(11,4,'NZ/ZP/.ZP/..P',True)
    elif 'spike' in n:
        d.mark(8,1,pick(_SHARDS))
    else:
        d.mark(r(1,11),r(1,3),pick(('.H/HNH/.H','..O/.N..X/K','N./.H/X.K','.l/hNh/.b')))
    return 'Hoard · milled edges'


_PALM = ('..h.h./h.b.b.h/b.h.b.b/b.b.b.b/.bbbbbs..b/.bhbbbs.bs/.bblbbbbb/.bbbbbbs/..bbbbs/...sss',
         '.h.h/.b.b.h./bb.b.b/bb.b.bs/.bbbbbs/.hbbsbs..h/.bbbbbbsb/.bbbbbs/..bbbs/..sss',
         '...h/.h.b.h./.b.b.h.b/.b.b.b.b/.bbbbbb/.bhbbbb.b/.bbbbsbb/.bbblbs/..bbbs/..sss')
_RUB = ('...hhh/..hNbb/.hbbbs/.bbbs/.bbbs/.bhbbs/..bhbb/..bbbs/.hbbs/hbbs/bss',
        '.hhh/hNbbbs/bbsbss/..bbs/..bbs/.hbbs/hbbs/bbs/bbs/.bss',
        '...hh/..hNbb/..hbbs/.hbbs/.bbbs/.bbs/.hbb/.hbbs/..bbs/.bbs')
_ERASERS = ('....hhh/...hNbbb/..hbblbb/.hbbbbbbs/hbssbbbs/hNNQsss/OPPNPs/SPPss/.ss',
            '...hhhh/..hNbbbs/.hbbbbss/hbbblss/hOOsss/OPPQs/QRQs/sss')


def _mirror(d):
    x = d.int(4,6)
    d.mark(x,2,'.hhhhh/hNZZZs/hZVPZs/hVPZPs/hPZVPs/hZVPZs/.ssss/..KX/..XK/..JK',d.flip,True)
    _rays(d,3)
    return 'Silvered mirror · reflective glass'


def _rubber(d):
    n,r,pick = d.n,d.int,d.pick
    if set(d.words) & _PIECES.keys():
        return _piece(d)
    if 'hand' in d.words:
        d.mark(r(2,4),r(1,3),pick(_PALM),d.flip,True)
        d.mark(r(4,7),11,pick(_TAILS),d.flip)
        return 'Palm · splayed fingers'
    if 'eraser' in n or 'cleaner' in n:
        d.mark(r(3,5),r(2,5),pick(_ERASERS),d.flip,True)
        d.mark(r(0,2),r(11,13),pick(_SLICK),d.flip)
        d.mark(11,r(11,12),pick(_SPORES))
        return 'Bevelled eraser · scuff trail'
    if 'icky' in n or 'gurgler' in n:
        return _fluid(d)
    if 'kamerel' in n:
        return _mirror(d)
    x,y = r(4,6),r(1,3)
    d.mark(r(1,3),r(5,8),pick(_ARMS),False,True)
    d.mark(r(9,10),r(3,7),pick(_ARMS),True,True)
    d.mark(x,y,pick(_RUB),d.flip,True)
    d.mark(x+2,y+2,pick(('AW/HA','NO/AR','sN/Ns')))
    d.mark(r(2,8),r(12,13),pick(_SLICK))
    return 'Elastic · rolled tendrils'


# Plants and animated groceries. Even at 16px a fern uncurls, a tree
# needs a fork in its trunk, and the pies deserve a woven lattice.
_FLOWERS = {
    'rose':('.hhlbb/hNbsbbs/hbshsbs/bhbsbbs/.bbssb/..ss',
            '..hh/.hNbbb/hbsbbs/bbsssbs/.bbsbs/..sss'),
    'tulip':('h..h..h/hbhbbhb/bbhlbbs/bbbsbbs/.bbsbs/..sss',
             'h..h.h/hbhbhb/hbbhbs/bbbbbs/.sbss'),
    'flower':('..hhh/.bhhb/hbbXXbh/lbXHXlb/bbbXXbs/.bbblb/..sbs',
              '.hh..h/hbbhhbb/.bXXlb/hbHXbbs/.bbbbb/..b.bs',
              '...h/.hhbhh/hhbXbbb/bbXHXbb/.bbXbs/..sbs'),
    'flytrap':('..hhhhhh/.hNbbbbb/hbbsNsN./s.N.N/..Y./..Y.N.N/.hbbsbbs/..bssss',
               '...hh/.hhbbbs/hbNsNsN/sN..Y../...N../.hbsbss/..bsss'),
}
_FRUIT = {
    'potato':('..hhhhh/.hNbbbbb/hblbbbsbs/hbbbbbbbs/bbbsbbbbb/bbbbbbbss/.sbbbsbs/..sssss',
              '...hhhh/..hNblbs/.hbbbbbbs/hbbbbbsbs/hbsbbbbs/bbbbbbss/.ssssss'),
    'citrus':('...hhh/..hNbbb/.hNbbbbs/hbbbbbbbs/hbbblbbbs/bbbbbbbbs/.bbbbbss/..sssss',),
    'onion':('....G/..G.FG/...FF/...hb/..hNbb/.hNblbs/hblbbbls/hblbbblss/bbbblbbss/.bbbbsss/..sssss',
             '...F.G/..G.F/...FG/..hbb/.hNbbb/hNblbbs/hblbblbs/bblbblbs/.bbblbs/..sssss'),
    'pumpkin':('....F.GG/....GFG/.hhbhbhhh/hNbhbhbbbs/hbbshbsbbs/bHAsbbHAsb/'
               'bbsbbbbbsb/sXbXXbXXbs/.bssbsbss/..ssssss',),
    'burger':('...hlhhh/..hNbhbbbs/.hbhbbbhbbs/hbbbbbbbbbbs/FGFFGGFFGGGF/JJJJJJJJJJJJ/KHXXKHHXXXKK/'
              '.hbbbbbbbbs/..bsssssss',
              '..hhhhlhh/.hNNbhbbbs/hbhbbblbbbs/hbbbbbbbbbs/DFGDFGGDFGD/JJJJJJJJJJJ/XKHHKXKHHXK/.hbbbbbbbs/..sssssss'),
    'banana':('......KK/......hb/.....hbb/.....hbs/h...hNbs/hhbhhbs/bhbbbs/.bbbss/..sss',
              '.......J/......hb/.....hhb/.....hbs/b..hhNbs/hhbNbbss/.bbbbs/..sss'),
    'brain':('..hhb.hhb/.hNlsbhblb/hhbsbhhbssb/hbsbbsbbsbb/bhbsbhsbbbs/bbsbbsbbsbs/.sbbbssbbs/'
             '..sss.sss/......b/......bs/.......s',),
    'soup':('..O..O/..Q...P/.P...Q/..hhhlhh/.hbbhbhbbs/NNNNNNNNNNO/QOOOOOOPPPQ/.QPPPPPPPQ/..QQQQQQQ/...RRRRR',),
    'fish':('....hhhh..h/..hNbbbbb.hb/.hbNAbblbhs/hbbbbsbbbsb/.bbbbbbss.hs/..sssss...s',
            '....b...h/..hhbb..hb/.hNAbbbsbh/hbbbbbsbs/.bbbbss.bs/..ss....s'),
    'ice cream':('..hhhh/.hNblbs/hbbbbbb/hbbbbbs/bbbblbs/bbbbbbs/bbbsbbs/.sssss/...K/...J/...K',),
    'meatball':('..hhh/.hNhbb/hbbbbbs/hbblbbs/bbbbsbs/.bbsss/..sss',),
    'ration':('..hbbhhh/.hbbbbblb/hbbsbbbbb/hbbKXKbbs/bbbXHXbbs/bbbKXKbbs/.bbbbsss/..sssss',
              '...hlhbhb/..hNbbbbs/.hbbhbbs/hbbhhbbs/hbbbbbs/bbsbbs/.sss'),
    'dumpling':('....h/...hlb/..hNblb/.hbbbbbs/hbbbbbbbs/bbbbbbbss/.sssssss',
                '..hblh/.hNblbs/hbbblbbs/hbbblbbs/bbbbbsss/.ssssss'),
    'apple':('..hh.hhh/.hNbbblbs/hNbbbbbbs/hbblbbbbbs/bbbbbbbbbs/bbbbbbbbs/.bbbssbs/..ss.ss',
             '.hhh.hhh/hNhbbblbs/hbbbbbbbs/bblbbbbss/.bbbbbbss/.bsssss'),
    'pear':('...hh/..hNb/..hbbs/.hbbbs/hNbbbbs/hbbbbbs/bbbbbls/.bbsss/..sss',),
    'egg':('..hhh/.hNhbb/.hbbbs/hNbbbbs/hblbbbs/bbbbbbs/.sbbss/..sss',),
    'bread':('.hhhhhhh/hNbbhbbsb/hbsbsbbsb/bbsbbbbsb/bbbblbbsb/.sssssss',
             '..hhhhh/.hNhbhbb/hbbsbssbs/hbbsbbbbs/bbbbbbbbb/.sssbsss'),
    'pie':('...hhhhhh/..hLhbhhbb/.hbXKbXKhbs/hbXbXbXbXbb/.OOPPPPQQQ/..QPPPPQR/..RRRRRR',
           '..hhhhhh/.hXbXbXbXb/hXbXbXbXbXb/.OZOPQPQQQ/..PRRRRRR'),
    'chicken':('....hh/..hhNbbbs/.hbbbhbbbs/hbbbsbbbbs/bbbssbbbbb/.bsbbsbsb/.KOJ..JO',
               '....hhh/...hNbbb/..hbbblbs/.hblbbbbs/.bbbbbbs/..ssbbss/.OQ/O.Q'),
    'sausage':('....hhhN/..hhblbb/.hbbbbbs/hbbbbbs/bbblbs/sss',
               '....hh/..hhNbb/.hbbbbbs/hbbbbbs/bbbsss/.ss'),
}


def _cactus(d):
    x = d.int(5,7)
    d.mark(x,d.int(1,3),'..h/.hbb/hbbb/hbhs/hbbs/hbbs/hbhs/hbbs/hbbs/hbbs/hbbs/hbbs/.ss',edge=True)
    for side in (False,True):
        u = x+3 if side else x-5
        d.mark(u,d.int(3,6),d.pick(('.h/hbb/hbs/hbs/hbbhh/.bbbb/.ssss',
                                  '.h/hbb/hbb/hbbhh/.hbbs/..ss')),side,True)
    d.mark(x,5,'A..A/H..H/.s')
    d.mark(x-1,13,d.pick(_ROOTS),d.flip)
    d.mark(1 if d.flip else 12,1,d.pick(_SPORES))
    return 'Cactus · raised arms'


def _mandrake(d):
    x = d.int(4,6)
    d.mark(x,5,'.hhhl/hlbbbs/hbbbbbs/hAbAbbs/bhbblbs/.sAAAs/.bbbb/.bbbs/hb..ss/b....s',d.flip,True)
    for side in (False,True):
        d.mark(x+2 if side else x-3,d.int(1,2),
               d.pick(('GGG/.GGFF/..FFG/....FF','..G/.GG/..GFG/...GFF/.....F')),side,True)
        d.mark(x+6 if side else x-3,d.int(7,8),d.pick(('h/.hb/.bb/..s','hh/bbh/..b/..s')),side,True)
    return 'Mandrake · forked root'


def _scythe(d):
    x = d.int(2,4)
    d.mark(x,d.int(1,2),'..O/..PPNNNN/..KQQPPPPN/..K....QQPN/..J.......P/..K/..K/..KKKK/..J/..K/..K/..J/..J',d.flip,True)
    _rays(d,3)
    return 'Scythe · curved blade'


_GROCERIES = (
    ('pie',('pie',)), ('burger',('burger','happy meal')), ('pumpkin',('pumpkin','halloween nightmare')),
    ('banana',('banana',)), ('brain',('brain',)), ('onion',('garlic','onion','scallion')),
    ('potato',('potato','tuber')), ('citrus',('orange','lemon','kumquat')),
    ('sausage',('sausage','hot dog','knockwurst')),
    ('soup',('soup','noodle','chowder','miso','yogurt','curry','currie','fried rice')),
    ('fish',('shark','sashimi','sushi','devilfish','eel wrap')),
    ('ice cream',('ice cream','pistacchio cream')),
    ('meatball',('meatball','pea','lentil','raisin')),
    ('chicken',('chicken','turkey','roast','steak')), ('apple',('apple','cherry','tomato','melon','berry','plum')),
    ('pear',('pear',)), ('egg',('egg','mochi')), ('ration',('ration',)), ('bread',('bread','kogepan')),
)


def _garden(d):
    n,r,pick = d.n,d.int,d.pick
    x,y = r(4,6),r(1,4)
    if any(k in n for k in ('mushroom','spore','moss','mold','lichen','toadstool')):
        return _flora(d)
    if 'cactus' in d.words:
        return _cactus(d)
    if 'mandrake' in d.words:
        return _mandrake(d)
    if 'scythe' in d.words:
        return _scythe(d)
    if 'glob' in n or 'pudding' in n:
        return _fluid(d)
    if ('ent' in d.words or any(k in n for k in ('tree','willow','pine','oak','bush','shrub',
           'treant','huorn','harrowbark','birch','banyan','date palm','wormwood','poplar'))):
        d.mark(x,6,pick(('O...K/KL.KK/.KJK/..KJ/.KKJ/.KJK/KJJ.J',
                         'L...K/.L.KJ/.KJJ/..KJ/..KJ/.LKJ/K..JJ')),d.flip,True)
        for u,v in ((1,r(3,6)),(r(4,7),r(1,3)),(r(9,10),r(3,5))):
            d.mark(u,v,pick(_CLOUD),d.flip,True)
        d.mark(x,12,pick(_ROOTS),d.flip)
        if 'ent' in d.words or 'treant' in n or 'huorn' in n or 'walking' in n:
            d.mark(x-1,7,'KJKKJK/HAJJAH/KJKKJK/.JAAJ')
            d.mark(1,9,pick(('K.K/JKKK/.JK','K./.K/.JKK')),False)
            d.mark(10,9,pick(('K.K/JKKK/.JK','K./.K/.JKK')),True)
        return 'Branching canopy · tree'
    if any(k in n for k in ('fern','sprout','weed','vine','ivy','kelp','kudzu','briar','nettle',
                           'grass','spinach','creeper','clover','thorned','cucumber')):
        _stem(d,x+2,y+2,13,'G')
        for u in range(3):
            j = 4+3*u
            d.mark(x-2+r(0,1),j,pick(_LEAVES),False,True)
            d.mark(x+3+r(0,1),j-1,pick(_LEAVES),True,True)
        d.mark(x,y,pick(('.hhb/hbbbs/b..s/b','..hh/.hbb/h..s/b','.hh/hbb/bbs/b..')))
        d.mark(x,12,pick(_ROOTS),d.flip)
        return 'Fern · curling fiddlehead'
    if any(k in n for k in ('flower','poppy','tulip','dandelion','rose','plant','trap',
                            'daisy','marigold','lily','chrysanthemum','daffodil','snapper',
                            'hydrangea','blossom','floral','sundew','primula','snare')):
        kind = ('tulip' if 'tulip' in n else 'rose' if 'rose' in n else 'flytrap'
                if any(k in n for k in ('plant','trap','eater','snapper','snare','sundew')) else 'flower')
        _stem(d,x+2,y+3,13,'G')
        for u in (x-2,x+3):
            d.mark(u,r(8,11),pick(('G./FG./.FF/.JF','GG/GFG/.FF',
                                    'G../FG/FGF/.FF','GF/GF/F/.F')),u>x,True)
        d.mark(x-1,y,pick(_FLOWERS[kind]),d.flip,True)
        d.mark(x,12,pick(_ROOTS),d.flip)
        return 'Flower · '+kind
    kind = next((k for k,terms in _GROCERIES
                 if any((t in d.words if t in ('pea','pie','plum') else t in n) for t in terms)),None)
    if kind is None:
        kind = pick(('bread','ration','dumpling','meatball','egg','potato'))
    fruit = pick(_FRUIT[kind])
    w = max(map(len,fruit.split('/')))
    x = max(1,(16-w)//2 + d.spread)
    y = r(2 if fruit.count('/')>=9 else 3,min(6,13-fruit.count('/')))
    if kind in ('apple','pear'):
        d.mark(x+2,y-3,pick(('..K.GG/.K.FG/..K','FG..K/.FFK/..K')),d.flip)
    elif kind in ('pie','chicken','burger'):
        d.mark(x+1,y-3,pick(('Q..P/.Z..Q/O.P','..Q./.Z.Q/.P')) ,d.flip)
    for u in (r(0,2),r(9,11)):
        d.mark(u,r(1,7),pick(_ARMS if r(0,1) else _FEELERS),u>5,False)
    d.mark(x,y,fruit,False,True)
    if kind not in ('pie','sausage','pumpkin','banana','fish','brain','soup'):
        eyes = 2 if kind=='burger' else 6 if kind=='onion' else 3
        d.mark(x+w//2-2,y+eyes,pick(('A...A/.sAs','A..A/N..N','AA.AA/..s','A..A/.AA')))
    if 'floating' not in d.words and kind not in ('banana','soup','fish','brain','ice cream'):
        for u in (x+r(-1,1),x+r(3,5)):
            d.mark(u,min(y+fruit.count('/')+1,13),pick(('..s/.s/bs','s/.b/bb','..b/.s/.bb',
                                                   'b./bs/.sb','s.b/.s','.s/b..b')),u>5)
    return 'Animated food · '+kind


# A dungeon category can contain unrelated people. Keep individually
# dressed figures from the source plates. Where the source itself depicts
# e.g. a rubber stalk, give the named profession its own equipment.
_DRESSED = frozenset(('former bank clerk','sales person','bounty hunter','french gangman',
    'hardfought vendetta leader','jennifer berserker','jennifer staff','jennifer swordman',
    'juere berserker','juere swordman','lend the taker','lesser thief guild member',
    'thief guild member','overfaller politician','wouwou beggar','staff','pompeji cleric'))
_PEOPLE = {
    'bad_food': ('draedoth druid','draedoth guard','draedoth wizard'),
    'elemental': ('cobalt warrior','damsel','fire warrior','high-magician','icy warrior',
                  'mage guild member','magic archer','palace magician','roman warlord',
                  'thief elemental','math teacher asshole'),
    'fungus': ('caravan master','gomi philosopher','gomi queen','gomi worker','gwen actor',
               'master liche','sober the drunk','wouwou aggressor','swamp dweller',
               'swamp inhabitant','swamp thing','swamp creature','bog creature',
               'teenage mutant commie traitor','bravity-modded person'),
    'light': ('myrkalfar granny','myrkalfar matron','myrkalfar warrior','myrkalfar wommy',
              'myrkalfr','pilot','player myrkalfr','unec myrkalfr'),
    'mimic': ('bulletator mafia goon','maile marionette shaman'),
    'pudding': ('pseudo professor',),
    'rubmonst': ('big sister','little sister','dead murderer','dacha ninja','mania court healer',
                 'police modulator','pompeji engineer','seminar lecturer','fazor lancer','rub lancer'),
    'wallmonst': ('construction worker','humanlike construct'),
}


def _person(d):
    x,y = d.int(4,6),d.int(1,2)
    pick,r,words = d.pick,d.int,set(d.words)
    guard = bool(words & {'marine','regulator','police','guard','pilot','mafia'})
    staff = bool(words & {'wizard','druid','magician','mage','healer','shaman','liche','granny','philosopher'})
    swamp = bool(words & {'swamp','bog'})
    weapon = bool(words & {'warrior','lancer','warlord','ninja','murderer','thief','aggressor'})
    for side in (False,True):
        d.mark(x+(4 if side else 0),y+9,pick(('bs/bR/bR/RRQ','sb/.b/.Q/QQ','sb/.s./.P./.RR')),
               side,True)
    if staff or words & {'matron','queen','damsel','sister'}:
        d.mark(x-1,y+7,pick(('..hbbbs/.hbblbs/.hblbbs/hbbsbbbs/bbssbbss',
                             '.hhbbbs/.hbbbbs/hblbbbbs/bblbbbss/sssbssss')),d.flip,True)
    for side in (False,True):
        d.mark(x+(5 if side else -2),y+5,pick(('..h/.hb/bb/LL','.hb/hbs/bs/LL',
                                               '.hbb/hbbs/LL','..hb/.bb/.s/LL')),side,True)
    d.mark(x,y+4,'.hhh/hblbbs/bblbbs/bbbbsb/KXXKKK/.sbbs',d.flip,True)
    if guard:
        head = pick(('.hNbb/.bbbb/XhhXbb/OPPQR/.LLL/.KJ',
                     '.hhhh/hbbbbbs/bbXbbbs/AWAWAA/.PQQ/.RR'))
    elif swamp:
        head = '..bb/hbbbbs/bHbsHbs/bbbbbbs/.sAAs/.sbs'
    elif 'ninja' in words or 'thief' in words:
        head = '.hhbb/hbbbbs/bbbbbb/ALALAA/.bbs/.ss'
    elif 'liche' in words:
        head = '.hhh/hOOOb/bAOAb/bOOOss/.AA/.OQO'
    elif 'myrkalfar' in words or 'myrkalfr' in words:
        head = '.ZZZ/.PPPP/bQRRQb/.XRXQ/.RQR/.Qs'
    else:
        head = pick(('.hhb/hbbbbs/bLLLbs/bALAbs/.LLKs/.KO',
                     '.KLLK/KKLKKK/.LLKKK/.ALAKK/.LLL/.OK',
                     '.hhhh/hbbbbs/bbLLLs/.ALAbs/.KLL/.JK'))
    d.mark(x,y,head,d.flip,True)
    u = 11 if x<=5 else 0
    if staff:
        d.mark(u,2,pick(('.X./XNX/.J/.K/.K/.J/.K/.J/.K/.J/.K/.J',
                         '.hh./hNhb/.bs/.K/.J/.K/.J/.K/.J/.K/.J/.K')),edge=True)
        d.mark(0 if u else 12,r(1,5),pick(_SPARKS))
    elif guard:
        d.mark(0,r(6,8),pick(('NPQQQQQ/PRRRPRQ/....RQ/.....R',
                           'NPNPPPPP/RQRQRQRR/....Q/....R')),edge=True)
    elif weapon:
        d.mark(u,r(1,4),pick(('..N/.NP/.PQ/.PQ/.PQ/XXX/.K/.J',
                               '.P/NPQ/.Q/.K/.J/.K/.J/.K/.J/.K')),edge=True)
    elif 'archer' in words:
        d.mark(u,3,'J/.X/..K/..K/PPPN/..K/..K/.X/J',edge=True)
    elif swamp:
        for side in (0,1):
            d.mark(11 if side else 0,r(4,8),pick(_LEAVES),side,True)
        d.mark(2,13,pick(_SLICK))
    else:
        d.mark(u,r(4,8),pick(('hNNb/hOOb/bPPb','XKKX/XXKX/.KK/.J',
                              '...N/..P/.P/XK/K')),edge=True)
    if words & {'queen','warlord'}:
        d.mark(x,0,pick(_CROWNS))
    if d.flip:
        d.p = [c for i in range(0,256,16) for c in d.p[i:i+16][::-1]]
    return 'Figure · '+('staff' if staff else 'sentry' if guard else 'blade' if weapon else 'traveler')


def _restore(d):
    """Retain the anatomy of a named portrait, alternate role or bespoke study.

    Model the planes without changing its mask or replacing hand-drawn
    insignia, face, anatomy, detached effects or rare source pigments.
    """
    ref = d.original
    d.p = list(ref)
    freq = Counter(ref)
    for i,v in enumerate(ref):
        if v=='M' or freq[v] <= (2 if v in d.inks else 1):
            continue
        x = i%16
        nw = ref[i-17] if i>=17 and x else 'M'
        up = ref[i-16] if i>=16 else 'M'
        left = ref[i-1] if x else 'M'
        right = ref[i+1] if x<15 else 'M'
        down = ref[i+16] if i<240 else 'M'
        if v == 'A':
            # A slim reflected edge on continuous black contours.
            if up=='M' and down not in 'MA' and (left=='A' or right=='A'):
                d.p[i] = 'R'
            elif left=='M' and right not in 'MA' and up=='A':
                d.p[i] = 'R'
        elif left in 'MA' and up in 'MA' and (right==v or down==v):
            d.p[i] = _LIGHT[v]
        elif nw in 'MA' and up==left==v and (right==v or down==v):
            d.p[i] = _LIGHT[v]
        elif right in 'MA' and down in 'MA' and (left==v or up==v):
            d.p[i] = _DARK[v]
        elif v==left==up==right==down and nw==v:
            # Soften especially large flat expanses on fluid plates.
            if d.f in ('light','eye','jelly','pudding','blob') and x+i//16<13:
                d.p[i] = _LIGHT[v]
        if d.p[i] != v:
            freq[v] -= 1
    if d.p == list(ref):
        # A single catchlight completes very small silhouettes.
        for i,v in enumerate(ref):
            if v not in 'MA' and freq[v]>1 and _LIGHT[v]!=v:
                d.p[i] = _LIGHT[v]
                break
    return 'Existing anatomy · reflected edges'


_ARTISTS = {'fungus':_flora, 'jelly':_fluid, 'blob':_fluid, 'pudding':_fluid,
            'eye':_ocular, 'elemental':_element, 'vortex':_vortex, 'light':_glow,
            'turret':_turret, 'trove':_trove, 'mimic':_mimic, 'rubmonst':_rubber,
            'bad_coins':_money, 'bad_food':_garden, 'wallmonst':_wall}
# Cross-family exceptions keep the prior body plan rather than forcing a
# fungus, wall, dollar or gel onto an explicitly different species.
_EXCEPTION = re.compile(r'\b(?:shoes?|boots?|sneakers?|sandals?|heels?|underwear|'
    r'slippers?|wedge|geta|dog|car|soldier|elf|priest|human|schoolgirl|dancer|'
    r'girl|woman|boy|man|infantry|scholar|human|servant|barrel|roadster|'
    r'bird|dragon|unicorn|tiger|elephant|mouse|wolf|cat|fairy|demon|gargoyle|'
    r'gnome|toe|foot|nose|ear|head|goblin|hero|femmy|baby girl|lord of)\b')


def paint(family,name,p,stats,status=None,attempt=0):
    """Return the pixels and field-guide caption for one identified monster."""
    if family not in FAMILIES:
        return None
    d = Plate(family,name,p,stats,attempt)
    if (status in ('Portrait','Undead','Study','Special','Recipe') or
            ('man eater' not in d.n and _EXCEPTION.search(d.n)) or
            (family=='elemental' and status=='Oddity') or d.n in _DRESSED):
        note = _restore(d)
    else:
        person = (d.n in _PEOPLE.get(family,()) or
                  family=='rubmonst' and bool(set(d.words) & {'regulator','marine'}))
        note = _person(d) if person else _ARTISTS[family](d)
        d.contrast()
    return d.seal(), note
