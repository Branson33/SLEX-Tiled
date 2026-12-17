"""SLEX Tiled • transient effects drawn on the classic 16-pixel grid.

Keep order synchronized with rm.h, display.h, mapglyph.c and decl.c.
The glyph, never the actor under an effect, selects its drawing.
"""
from math import atan2, sin, cos, hypot, pi
from terrain import Canvas

DIRECTIONS = ('vertical', 'horizontal', 'descending', 'ascending')
BEAMS = ('missile', 'fire', 'frost', 'sleep', 'death', 'lightning',
         'poison gas', 'acid', 'solar', 'psybeam')
BLASTS = ('dark', 'noxious', 'muddy', 'wet', 'magical', 'fiery', 'frosty')
SWALLOW = ('tl', 'tc', 'tr', 'ml', 'mr', 'bl', 'bc', 'br')
EXPLOSION = tuple('S_explode%d' % i for i in range(1,10))


class Field(Canvas):
    """Draw the adjacent cells as one field so the curves meet at seams."""
    def __init__(self):
        self.p = ['M'] * (48*48)

    def dot(self, x, y, c):
        if 0 <= x < 48 and 0 <= y < 48:
            self.p[y*48+x] = c

    def cells(self):
        return [''.join(self.p[y*48+x] for y in range(top,top+16) for x in range(left,left+16))
                for top in (0,16,32) for left in (0,16,32)]


def blast(kind):
    # Colors progress from outer rim to core. Each profile below models
    # a distinct shock front, including a dark void and a six-spoked ice star.
    colors = ('PSTRA', 'AFGHO', 'AJKLO', 'AEBWZ', 'ASTIN', 'AYDCH', 'AEBZN')[kind]
    a = Field()
    for y in range(48):
        for x in range(48):
            u, v = x - 23.5, y - 23.5
            r, angle = hypot(u,v), atan2(v,u)
            ripple = sin(7*angle + r/6)
            if kind == 0:
                edge = 18 + 4*sin(9*angle + r/3)
            elif kind == 1:
                edge = 18 + 2*cos(6*angle) + 3*abs(sin(5*angle))
            elif kind == 2:
                edge = 17 + 3*sin(5*angle) + 2*cos(14*angle) + v/10
            elif kind == 3:
                edge = 17 + 5*abs(cos(4*angle + r/6)) + ripple
            elif kind == 4:
                edge = 14 + 9*abs(cos(4*angle))**4
            elif kind == 5:
                edge = 16 + 5*sin(11*angle + sin(r/4)) + 2*ripple
            else:
                edge = 13 + 10*abs(sin(3*angle))**3 + cos(12*angle)
            t = edge - r
            if t >= 0:
                k = 0 if t<1 else 1 if t<3 else 2 if t<6 else 3 if t<10 else 4
                if 1 <= k <= 3 and (x+y)%2 and t%3 < 0.65:
                    k += 1
                a.dot(x,y,colors[k])
    if kind == 0:
        a.stamp(19,19,'...T......./..T..PP...T/.S..T....S/..S....A../....AA..P./.P..AA..S/..T.....S/.......T./...S..T../....PP')
    if kind in (1,2,3):
        # Bubbles, earth clods and airborne droplets.
        shape = ('..aaa./.addca/adbbca/acbbba/.acba./..aa',
                 '.aaaa/adcca/accba/abba./.aa',
                 '..a../.ada./.adca/adcca/accba/.aba')[kind-1]
        for x,y in [(5,6),(34,4),(12,17),(27,11),(23,25),(36,25),(8,33),(33,36)]:
            a.stamp(x,y,shape.translate(str.maketrans('abcd',colors[:4])))
    if kind in (4,5):
        a.stamp(18,18,'.....N/..N..N..N/...N.N.N/....NNN/...NNNNN/NNNNNNNNNNN/...NNNNN/....NNN/...N.N.N/..N..N..N/.....N')
    if kind == 6:
        for i in range(6):
            angle = (1+2*i)*pi/6
            for d in range(21):
                x,y = round(23.5+d*cos(angle)),round(23.5+d*sin(angle))
                a.dot(x,y,'N')
                if d in (10,15):
                    for side in (-1,1):
                        b = angle + side*pi/3
                        a.path('N',x,y,x+round(5*cos(b)),y+round(5*sin(b)))
    for x,y in ((2,12),(11,3),(32,1),(43,8),(41,34),(35,42),(8,40),(2,31)):
        a.stamp(x,y,'.b/bdb/.b'.translate(str.maketrans('bd',colors[2:4])))
    return a.cells()


def swallow():
    # A continuous ring of folded lining with inward-facing, shaded teeth.
    # Leave the central cell entirely to the engine.
    a = Field()
    for y in range(48):
        for x in range(48):
            u,v = x-23.5,y-23.5
            r,angle = hypot(u,v),atan2(v,u)
            d = 22 + 1.1*sin(11*angle) - r
            if d >= 0:
                c = 'A' if d<1 or d>9 else 'Y' if d<3 or d>7 else 'U' if d<4 else 'D'
                if 3<=d<=7 and sin(26*angle + r/4) > .8:
                    c = 'Y'
                a.dot(x,y,c)
    fang = ('.OOOOO.','ANNNNOA','ANNNNOA','.ANOQA.','.ANOQA.','..AOA..','..AOA..','...A...')
    for center,offset in ((13,11),(20,8),(27,8),(34,11)):
        for y,row in enumerate(fang,offset):
            for x,c in enumerate(row,center-3):
                if c != '.':
                    for i,j in ((x,y),(47-y,x),(47-x,47-y),(y,47-x)):
                        a.dot(i,j,c)
    cells = a.cells()
    return cells[:4]+cells[5:]


def beam(kind,direction):
    # Profiles are defined in the beam's own coordinates. Positive and
    # negative travel along one axis share a glyph in zapdir_to_glyph.
    a = Canvas()
    def mark(t,n,color):
        x,y = ((7+n,t),(t,7+n),(t,t+n),(t,15-t+n))[direction]
        a.dot(x,y,color)
    edge,hue,core = ('EBN','DCH','BZN','TBZ','TAR','BZN','FXH','AFG','BWN','SIN','RQP')[kind]
    for t in range(16):
        off = 0
        width = 1
        if kind == 1:
            off = (0,-1,0,1)[t%4]
            width = 1+t%3
        elif kind == 3:
            off = round(2*sin(t*pi/8))
        elif kind == 5:
            off = (0,-1,-1,-2,-2,2,1,1,0,-1,-2,1,1,0,0,0)[t]
            if t in (5,11):
                for n in range(-2,3):
                    mark(t,n,'N')
        elif kind in (6,7):
            width = (2,3,3,2,1,2,2,1)[(t+kind)%8]
        elif kind == 8:
            width = 2
        elif kind == 9:
            off = round(2*sin(t*pi/4))
            mark(t,-off,core)
        for n in range(-width,width+1):
            mark(t,n+off,core if n==0 else hue if abs(n)<width or t%3 else edge)
        if kind in (0,2,8) and t in (4,11):
            for n in range(-4,5):
                mark(t,n,core if abs(n)<3 else hue)
                if kind == 2:
                    mark(t+n//2,n,hue)
                    mark(t-n//2,n,hue)
        if kind == 4 and t in (3,4,11,12):
            for n in (-3,-2,2,3):
                mark(t,n,'A')
        if kind in (1,3,6,7,9) and t in (3,7,12):
            n = -5 if t==7 else 4
            mark(t,n,hue)
            mark(t+1,n,core)
    return a.tile()


def small():
    a = Canvas()
    a.stamp(1,1,'..QA.......Q/.ONA...O..ONA/..A....QA..A/....Z..N...N/.....BNN.ZN/JA....NNNN/.KA..ZNNNNNNNZ/....NNNNNZ/..ZN..NNNN..OA/.N....NZ.N..QA/...QA.N...Z/..ONA..N..KA/...A.......JA')
    yield 'digbeam', a.tile(), 'White impact with stone chips'
    a = Canvas()
    for x,y in [(5,0),(2,3),(11,1),(8,6),(14,8),(4,10)]:
        a.path('B',x,y,x-2,y+4)
        a.dot(x-2,y+4,'Z')
    yield 'rain_particle', a.tile(), 'Slanted rain streaks'
    a = Canvas()
    for x,y in [(1,0),(8,5),(1,9)]:
        a.stamp(x,y,'..Z/.ZNZ/ZNNNZ/.ZNZ/..Z')
    yield 'snow_particle', a.tile(), 'White snow crystals'
    a = Canvas()
    for x,y in [(3,0),(10,4),(2,8)]:
        a.stamp(x,y,'...B/..B/.WWB/WNZZB/WZZWB/.BBB')
    yield 'hail_particle', a.tile(), 'Faceted cyan hail'
    a = Canvas()
    for x,y in [(4,2),(10,4),(5,7),(9,11),(14,9),(3,13)]:
        a.path('X',x-3,y,x,y)
        a.dot(x,y,'C')
        a.dot(x+1,y-1,'L')
    yield 'sand_particle', a.tile(), 'Windblown sand grains'
    a = Canvas()
    for x,y in [(2,1),(8,7),(0,9)]:
        a.stamp(x,y,'...T/..TI/..IU/TIUNUIT/...UI/...IT/...T')
    yield 'ether_particle', a.tile(), 'Magenta ether motes'
    a = Canvas()
    for x,y in [(7,0),(14,1),(15,7),(14,14),(7,15),(0,14),(0,7),(1,1)]:
        a.path('N',7,7,x,y)
    a.stamp(3,3,'....H/..H.N.H/.HNNNNNH/..NNNNN/HNNNNNNNH/..NNNNN/.HNNNNNH/..H.N.H/....H')
    yield 'flashbeam', a.tile(), 'White camera starburst'
    a = Canvas()
    a.stamp(2,1,'.AAA/AXLKA/.AHXKA/..AKXKA/...AKXKA/....AKXKA/.....AKHXA/.....AJHXA/....AKXJA/...AKXJA/..AHXJA/.AHLJA/AXJJA/.AAA')
    yield 'boomleft', a.tile(), 'Carved boomerang open left'
    yield 'boomright', ''.join(a.tile()[i:i+16][::-1] for i in range(0,256,16)), 'Carved boomerang open right'
    for phase in range(4):
        a = Canvas()
        a.stamp(1,0,'......AA/....AAZBAA/..AAZZBEBBAA/AZZZZZBEBBBBBA/AZBBBZBEBBBBEA/AZBEBZBEBBEBEA/AZBEBZBEBBEBEA/AZBEBZBEBBEBEA/.ABEBZBEBBEBA/.ABEBZBEBBEBA/..ABEZBEBEBA/..AZBZBEBBEA/...AZZBEBEA/....AZBBEA/.....ABEA/......AA')
        for x,y in ((2+3*phase,4),(8,3+2*phase)):
            a.stamp(x-2,y-2,'..Z/.ZNZ/ZNNNZ/.ZNZ/..Z')
        yield 'ss%d' % (phase+1), a.tile(), 'Shield glint %d of four' % (phase+1)


def catalog():
    for i,symbol in enumerate(('vbeam','hbeam','lslant','rslant')):
        yield 'S_'+symbol, beam(10,i), 'Neutral '+DIRECTIONS[i]+' beam'
    for symbol,pixels,note in small():
        yield 'S_'+symbol, pixels, note
    for edge,pixels in zip(SWALLOW,swallow()):
        yield 'S_sw_'+edge, pixels, 'Engulfment rim '+edge.upper()
    for i,(symbol,pixels) in enumerate(zip(EXPLOSION,blast(0))):
        yield symbol, pixels, 'Dark explosion cell %d of nine' % (i+1)


def drawings():
    return {s:p for s,p,_ in catalog()}


def notes():
    return {s:n for s,_,n in catalog()}


def warning(level):
    # Warning 1 through 6. Count the bright pips even in monochrome.
    color = 'NKDITC'[level-1]
    a = Canvas()
    a.stamp(1,1,'......aa/.....abba/....abbbba/...abaaaaba/..abaNZZZaba/.abaNZAAZZaba/abaNZAAAAZZaba/.abaNZAAZZaba/..abaNZZZaba/...abaaaaba/....abbbba/.....abba/......aa'.translate(str.maketrans('ab','A'+color)))
    for i in range(level):
        x = 8-level + 2*i
        a.box(x,13,2,3,'A')
        a.dot(x,13,'N')
        a.dot(x,14,color)
    return a.tile()


def markers():
    a = Canvas()
    a.stamp(1,1,'....PP..PP/..ZZ......ZZ/.P..........P/.Z..........Z/..Z...P...P../Z..A.A..A.A..Z/P..ZZZ..ZZZ..P/....P....P/.P..........P/.Z..........Z/..P........P/...Z......Z/.....PP.P')
    yield 'Unseen presence', a.tile()
    a = Canvas()
    a.stamp(1,1,'....AAA.AA/..AASSSTSSA/.ASTEESSSSTA/.ASEEESSSSSA/ASEENSSTSSSSAA/ASSSTSSSSWSTSA/ASSSTSSSWNWSSA/ASTSSSSSSWSSSA/.ASSSBSSSSESA/.ATSBNBSSSESA/..ASZBSSSSTA/..AASSSTTAA/....AA.AA')
    yield 'Unknown sky', a.tile()


def runtime(art,mapping_by_name):
    """Keep a user edit to a catalog blast cell in the live dark variant."""
    def append(name,pixels):
        if len(pixels)!=256 or len(set(pixels))<2 or not all('A'<=c<='Z' for c in pixels):
            raise ValueError('Invalid effect artwork for '+name)
        art.append([name,pixels])
        return len(art)-1

    # Zero means explicitly blocked in a custom Workshop.
    dark = [mapping_by_name[s] for s in EXPLOSION]
    if any(i<0 or i>=len(art) for i in dark):
        raise ValueError('Invalid dark explosion tile')
    blasts = dark + [append('%s explosion %d' % (name,i+1),p)
                     for k,name in enumerate(BLASTS) if k
                     for i,p in enumerate(blast(k))]
    zaps = [append('%s ray %s' % (name,d),beam(k,i))
            for k,name in enumerate(BEAMS) for i,d in enumerate(DIRECTIONS)]
    warnings = [append('Warning %d'%i,warning(i)) for i in range(1,7)]
    states = [append(name,p) for name,p in markers()]
    return dict(tileBlast=blasts,tileZap=zaps,tileWarn=warnings,tileMarker=states)
