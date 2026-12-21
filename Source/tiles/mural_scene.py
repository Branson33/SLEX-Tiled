"""Original 16-square scene tiles. A is ink, M is the dungeon ground.
Symbols, not atlas positions, select the artwork. Keep all four edges of a
field or path compatible with its neighbors, including at a map boundary.
"""
from functools import lru_cache
from terrain import Canvas
import trapart

def plate(rows,ground='M'):
    lines=rows.strip().split()
    if len(lines)>16 or any(len(line)>16 for line in lines):
        raise ValueError(rows)
    return ''.join(line.ljust(16,'.') for line in lines).ljust(256,'.').replace('.',ground)

# The hood, left gauntlet and shield hand share anchors with held.h.
HERO=plate("""
......AAAA......
.....AWZZVA.....
....AZWVVVRA....
...AWVVWXVRAA...
...AVVAXHXAARA..
...AVAALLLLAJA..
...ARAOLALALA...
..AXVAKLLLLKA...
..AZPXAYXXYAPXA.
..AQLAVWZVVALLA.
..ALLARVWWRAJAA.
...AAKJXHXJKA...
...AYVVRAVVRA...
..AYDAJJAARJA...
..AAAKKJAAKKJA..
....AAAA..AAAA..
""")

# Full-cell stone. M is the room-floor color, and the renderer also maps
# O to the floor color on black walls. P is the room-tinted highlight.
WALLS={'vwall':'ns','hwall':'ew','tlcorn':'es','trcorn':'ws',
       'blcorn':'ne','brcorn':'nw','crwall':'nesw',
       'tuwall':'new','tdwall':'sew','tlwall':'nsw','trwall':'nse'}

COURSES=plate("""
AAAAAAAAAAAAAAAA
RRRRRRRRRRRRRRRR
PPPPPPPPPPPPPPPP
RRAAAARRRRAAAARR
QQQRAQQQQQQRAQQQ
RRRRAQRRRRRRAQRR
RRRRAQRRRRRRAQRR
AAAAAAAAAAAAAAAA
QRAQQQQQQRAQQQQQ
RRAQRRRRRRAQRRRR
RRARRRRRRRARRRRR
AAAAAAAAAAAAAAAA
PPPPPPPPPPPPPPPP
RRRRRRRRRRRRRRRR
RRRRRRRRRRRRRRRR
AAAAAAAAAAAAAAAA
""")
PILLAR=plate("""
AAAAAAAAAAAAAAAA
ARRRRRRRRRRRRRRA
ARQQQQQQQQQQQQRA
ARQAAAAAAAAAARRA
ARQARPPPPPPRARRA
ARQAPQRRRRPRARRA
ARQAPRRAARPRARRA
ARQAPRAZWAPRARRA
ARQAPRAWVAPRARRA
ARQAPRRAARPRARRA
ARQARPPPPPRAARRA
ARQAAAAAAAAAARRA
ARRRRRRRRRRRRRRA
ARRAAAAAAAAAARRA
ARRRRRRRRRRRRRRA
AAAAAAAAAAAAAAAA
""")

def transpose(p):
    return ''.join(p[16*x+y] for y in range(16) for x in range(16))

def wall(exits):
    if exits=='ew':return COURSES
    if exits=='ns':return transpose(COURSES)
    # Continue the masonry into the post only on connected sides.
    # At a corner choose the nearer face along the diagonal.
    pixels=list(PILLAR)
    for y in range(16):
        for x in range(16):
            dx,dy=min(x,15-x),min(y,15-y)
            if dx<=dy and dx<3 and ('w' if x<8 else 'e') in exits:
                pixels[y*16+x]=COURSES[y*16+x]
            elif dy<=dx and dy<3 and ('n' if y<8 else 's') in exits:
                pixels[y*16+x]=COURSES[x*16+y]
    return ''.join(pixels)

def door(s):
    # Two bare jambs, a folded oak leaf or a closed arch with an off-center
    # latch. Keep an open walking lane on both open orientations.
    if s=='ndoor':
        return plate("""
AAAA........AAAA
APQA........AQPA
AQRA........ARQA
ARRA........ARRA
AAAA........AAAA
................
................
................
................
................
................
AAAA........AAAA
APQA........AQPA
AQRA........ARQA
ARRA........ARRA
AAAA........AAAA
""")
    if s[1]=='o':
        p=plate("""
AAAA........AAAA
RRQA........AQRR
PPQA........AQPP
RAAA........ARRR
QXKAA.......ARQQ
RKKXKA......AQRR
RKAKJA......ARRR
AKJAHA......AAAA
QKJAJA......ARQQ
RKAAXA......AQRR
RKJKA.......ARRR
AXKA........AAAA
PPQA........AQPP
RRQA........AQRR
RRRA........ARRR
AAAA........AAAA
""")
        return p if s[0]=='h' else transpose(p)
    p=plate("""
AAAAAAAAAAAAAAAA
AQQAAPQPQQPAAQQA
ARAQPRAAAARPQARA
AAPRAAXKXKAARPAA
ARPAXKJKXJKKAPRA
AQRAKKJKKJKKARQA
APAAXKJKKJKJAAPA
APAAPPPAKJKJAAPA
AQAAXKJKKJXKAAPA
ARAAXKJKJAHXAARA
APAAXJJKJAAXAAPA
AQAAPPPAKJKJAAQA
AQAAXKJKKJKJAAQA
ARAAXJJKJJJJAARA
AAARJJJJJJJJRAAA
AAAAAAAAAAAAAAAA
""")
    if s[0]=='v':p=''.join(p[i^15] for i in range(256))
    return p

def passage(lit):
    # Broken grout and scattered grit distinguish paving from the
    # continuous black silhouette of blocking masonry, even when tinted.
    a=Canvas('P' if lit else 'M')
    edge,chip,light=('M','Q','O') if lit else ('R','Q','P')
    for x,y in ((0,4),(5,2),(12,7),(2,12),(10,13)):
        a.dot(x,y,edge);a.dot((x+1)%16,y,edge);a.dot(x,y-1,light)
    a.stamp(4,6,'..e/.ee/e...c/..cl'.translate(str.maketrans('ecl',edge+chip+light)))
    a.stamp(13,1,'l./ec'.translate(str.maketrans('ecl',edge+chip+light)))
    return a.tile()

FURNITURE={
 'tree':"""
......AAA
....AAGGFAA
...AGGNFGGFA
..AFGFGGFFVAA
.AFGGFFFFVFGFA
AAGFFFGVGFGFFA
AGFGVVFFFFVVVA
AFVVVFKJVVVAA
.AAAAJKJKJA
....AJXKJA
.....AXKJA
.....AKJJA
....AKJKJAA
..AAKJAKKJJAA
.AAJAAAJAAJJJA
""",
 'altar':"""
.......A
......AWA
.....AWNWA
......AWA
..AA...A...AA
..AHAAAAAAAHA
..ALAPQPQPRLA
.ANNNOOOOOPPPA
APQPQRVXVQPPQRA
ARRRRVXHXVRRRRA
.APMRAVXVARPRA
.AQRRAVVVARRRA
.APRRAAVAAQMRA
AQPPPPPRPPPPQRA
ARRRRRRRRRRRRRA
""",
 'grave':"""
....AAAAAA
...AOQQQPRA
..AONQPPPPRRA
..AOPPAAPPQRA
..AQAAOOAAQRA
..APPAOOAPPRA
..APPPOOPPMRA
..APPPPPMPMRA
..ARPAAAMMMRA
..ARRPMMARRRA
..AMRRAAARRRA
.AFRRMRRRARFA
AGFAVFRAAAFVGFA
AFVVVAAAAAVVFRA
.AAAA.....AAA
""",
 'throne':"""
.......X
..X..AXHXA..X
.AHXAXHXHXAXHA
.AXKXXXXXXXKXA
.AKXYYYYYYXXKA
.AXAYUDDDYAYXA
.AXAYUDDDYAYXA
.AXAYDDDDYAYXA
AHXXYYYYYYYYXHA
AXKXLLLLLLLXKXA
AKAYDDDDDDDYAKA
AJAAYYYYYYAAAJRA
.XKXXXXXXXXXKXRA
.XKA.......AKXA
AHXKA.....AKXHA
AAAAA.....AAAAA
""",
 'fountain':"""
.......Z
....WWZNZZB
...WZBBWZBZB
..WB.BPZPB.BB
..Z..APZRA..W
..B.AOZZPRA.B
...AQZWWZPRA
...ARRBBRRRA
....ABQQBA
...AWBPQBWAA
.AZWWBPPBWZZBA
AZZWBWZZWBBBBEA
APOOQQPPPPPQPRA
.ARPPMMMMMMRRA
..ARRRRRRRRRA
...AAAAAAAAA
""",
 'sink':"""
....AAAA..AA
...AQZZPAANA
...APAAPPPPA
...APA.AAAA
.AAAZAAAAAAAA
APZZWWZOOOQQPA
AQPBWPPPPRRPQA
AOPPBBVRRMRPPA
AQPPPWWBBBPPPA
APOQOOOOQQPQPA
ARRRPPPPPMRRRA
.AAARRRRRRAAA
...APQARRPA
...APQPPMRA
....ARRRRA
""",
 'toilet':"""
..AAAAAAAAAA
.AZNNOOOOQQRA
.AOOOOPQQQPRA
.AOXKAQQQPPRA
.AOQPPPPPPMRA
.AOOOOOQQQQRA
.AAAAAAAAAAAA
..ANNNNOOOOQAA
..AOQRRVVBBPQA
..APQPWZZWPQOA
..AZNOOOOQQPRA
...ARPPPPPRRA
....AQPPMRA
...AQOQQPQRA
...ARRRRRRRA
""",
 'upstair':"""
........AAAAAAA
.......AOZNNQQA
......AOPPPPRRA
.....AORRRRRAAA
....AOZNNNQQAA
...AOPPPPPMRA
..AORRRRRRRA
.AOZNNNNNQQA
AOPPPPPPMMRA
ARRRRRRRRAA..W
...........AWWW
..........AWWWWW
............AW
............AW
""",
 'dnstair':"""
..AAAAAAAAAAAA
.APPRRRRRRRRRA
APQQAAAAAAAAARA
ARPPQQAAAAAAARA
ARARPPQQAAAAARA
ARAARPPPQQAAARA
ARAAARPPPQQAARA
ARAAAARRRPPQQRA
ARRRRAAAAAARRRA
AAAAAAAXAAAAAAA
......AXA
......AXA
....AKXXXKA
.....AKXKA
......AKA
.......A
""",
 'cloud':"""
.......ZZZZ
......ZNNOOP
...ZZZNNOOOPP
..ZNNOOOOOQPPPP
.ZNOOOOOOOQQPPR
ZNOOOOOOOQQPPMR
NOOOOOOOQQPPMRR
OOOQQQQQQPPRRR
.PPPPPPPPRRRR
..RRRRRRRRR
""",
 'bars':"""
AAAAAAAAAAAAAAAA
PQQPQPPQPQPQPPPQ
RRRRRRRRRRRRRRRR
.AZRA.AZRA.AZRA
.APRA.APRA.APRA
.APRA.APRA.APRA
.APRA.APRA.APRA
.AQRA.AQRA.AQRA
.APRA.APRA.APRA
.APRA.APRA.APRA
.APRA.APRA.APRA
.APRA.APRA.APRA
.APRA.APRA.APRA
QQPPQPQPQQPPPPQQ
RRRRRRRRRRRRRRRR
AAAAAAAAAAAAAAAA
"""
}

def ground(s):
    if s=='stone':return 'A'*256
    if s in WALLS:return wall(WALLS[s])
    if s in ('corr','litcorr'):return passage(s=='litcorr')
    if s=='pentagram':
        a=Canvas('R')
        a.path('Y',1,5,5,1,10,1,14,5,14,10,10,14,5,14,1,10,1,5)
        a.path('C',8,1,12,13,1,5,14,5,3,13,8,1)
        for x,y in ((8,1),(12,13),(1,5),(14,5),(3,13)):
            a.dot(x,y,'H')
        return a.tile()
    if s.endswith('door'):return door(s)
    if s in FURNITURE:return plate(FURNITURE[s])
    if s in ('room','darkroom'):
        a=Canvas('M' if s=='room' else 'R')
        a.stamp(5,7,'..P/.PPM/...R' if s=='room' else '..M/.MMR/...A')
        return a.tile()
    if s in ('upladder','dnladder'):
        a=Canvas()
        for x in (2,11):a.stamp(x,0,'AXJA/AXJA/AKJA/AKJA/AXJA/AKJA/AKJA/AKJA/AXJA/AKJA/AKJA/AKJA/AXJA/AKJA/AKJA/AAAA')
        for y in range(2,16,4):a.stamp(3,y,'XLLLLLLLXK/KJJJJJJJKJ/AAAAAAAAAA')
        if s=='upladder':a.stamp(5,0,'..AW/.AWZW/AWZNZW/.AAWA/..AWA/..AAA')
        else:a.stamp(5,10,'..AA/..AXA/.AAXA/AKXHXK/.AKXK/..AK')
        return a.tile()
    if s in ('water','pool','ice','lava','air'):
        base,ripple,shine={'water':'EPB','pool':'VBW','ice':'PBZ','lava':'YCH','air':'BPZ'}[s]
        a=Canvas(base)
        for x,y in ((-2,2),(10,3),(5,8),(0,13),(14,12)):
            a.stamp(x,y,'..xx/.xZZxx/xx....x'.replace('x',ripple).replace('Z',shine))
        if s=='air':
            a=Canvas('B');a.stamp(1,5,'....Z/...ZZZZZZZ/ZZZZZZZZZZZZZ/.....PPPPP')
            a.stamp(9,10,'..Z/ZZZZZZ')
        if s=='ice':
            a.path('Z',0,12,5,7,8,7,13,0);a.path('N',6,7,7,10,12,15)
            a.stamp(2,1,'..N/.NNN/..N')
        if s=='lava':
            for x,y in [(0,4),(7,1),(10,9),(3,11)]:a.stamp(x,y,'.CC./CHHX/CXXY/.YY')
        return a.tile()
    if s.endswith('bridge'):
        a=Canvas('E')
        for i in range(4):
            a.stamp(0,4*i,'AAXXLLLXXLLLXXAA/APKXKKKKJKKKXPA/AQKJJJKKKKKKJQA/AAAAAAAAAAAAAAAA')
        if s[1]=='c':
            for y in (2,11):a.stamp(0,y,'PRPRPRPRPRPRPRPR/PPPPPPPPPPPPPPPP/ARRRRRRRRRRRRRRA')
        if s.startswith('h'):return ''.join(a.p[x*16+y] for y in range(16) for x in range(16))
        return a.tile()

# Tiny engravings are paired with a physical trigger under each hazard.
# Reuse the same bases for equipment traps, hand-draw the missing emblems.
CLASSIC={
'arrow_trap':('arrow.bow','X'), 'dart_trap':('bolt.spring','P'),
'falling_rock_trap':('rock.crack','Q'),'squeaky_board':('sound.trap','J'),
'bear_trap':('fang.spike','P'),'land_mine':('mine.spring','D'),
'rolling_boulder_trap':('boulder.stone','Q'),'sleeping_gas_trap':('sleep.vent','T'),
'rust_trap':('drop.grid','C'),'fire_trap':('flame.vent','C'),
'pit':('chasm.pit','Q'),'spiked_pit':('spikes.pit','P'),
'hole':('fall.pit','Q'),'trap_door':('door.hatch','J'),
'teleportation_trap':('portal.rune','W'),'level_teleporter':('stairs.portal','B'),
'magic_portal':('gate.portal','T'),'web':('web.wire','O'),
'statue_trap':('statue.stone','Q'),'magic_trap':('star.sigil','T'),
'anti_magic_trap':('wand.sigil.cut','X'),'polymorph_trap':('twins.rune','G')}
ENGRAVED={
 'rust_trap':"""..B....W
.BZW..WB
.BWB..BW
.....V
..C..Q..C
.NXPPQKKP
.PKCJRQJR
..R.JKR""",
}
@lru_cache(None)
def traps():
    out={}
    for name,(code,ink) in CLASSIC.items():
        p,caption=trapart._paint(code+'!'+ink,'CLR_GRAY')
        if name in ENGRAVED:
            a=Canvas()
            a.p[176:]=p[176:]
            rows=ENGRAVED[name].split()
            w=max(map(len,rows))
            body=[((16-w)//2+x,10-len(rows)+y,c) for y,r in enumerate(rows) for x,c in enumerate(r) if c!='.']
            for x,y,c in body:
                for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)):a.dot(x+dx,y+dy,'A')
            for x,y,c in body:a.dot(x,y,c)
            p=a.tile()
        out[name]=p
    return out

# Carve a single bevel where a light-facing edge was flat. The foreground
# stays in the trap's registered tones. Outlines get a cooler, recessed side.
GLINT=dict(B='Z',C='H',E='B',F='G',I='U',J='K',K='X',P='Z',R='Q',S='T',T='U',V='W',Y='D',Q='O',D='C',X='H',U='L')
def shade(p):
    b=list(p)
    for i,c in enumerate(p):
        x,y=i%16,i//16
        if y and x and x<15 and y<15:
            if c=='A' and p[i+16]=='M' and p[i-16] not in 'AM' and p[i-1]=='A':
                b[i]='R'
            elif c in GLINT and p[i+16]==c and p[i+1]==c and p[i-16]!=c and p[i-1]!=c:
                b[i]=GLINT[c]
            elif c=='R' and p[i+16]=='A' and p[i+1]=='R' and p[i-16]=='R':
                b[i]='A'
    return ''.join(b)

# Full-size drawings for traps whose shape needs space beyond a small
# engraving. The empty center of the web, the fuse and the falling
# pebbles have to be obvious even when a map cell is only 16 pixels.
TRAP_PLATES={
# A raised lip, sunken interior and staggered points separate walkable
# paving from pits. Trap silhouettes must read without their colored rune.
'punishment_trap':plate("""
..........AAAA..
.........AZZZPA.
........APAAAPA.
........AZA..ARA
........APPAAPRA
.......AAAPPPRA.
......AZPRAAAA..
....AAAAPAA.....
..AAPZPAAA......
.AZPPPPQRA......
.AZPQPPQRA......
APPPQQRRRRA.....
AQQQRRRRRRA.....
.ARRRRRRRA......
..AARRRAA.......
....AAA.........
"""),
'negative_trap':plate("""
................
................
......AAAA......
....AADDYYAA....
...ACDDDDDYRA...
..ACDAAAAAAYRA..
.ACDANNNNNNAYRA.
.ACDANOOOOOAYRA.
.ADDAPPPPPPAYRA.
..ADYAAAAAAYRA..
...AYYDDDYYRA...
....AAYYYRAA....
...APRAAAARPA...
..APZPPPPPPQRA..
.APRRRRRRRRRRRA.
..AAAAAAAAAAAA..
"""),
'pit':plate("""
................
................
......APPA......
...APPZZPPPAA...
..APPPQRRQQPQA..
.APQRAAAAAARQPA.
.AQRAAAAAAAARQA.
AQRAAAAAAAAAARQA
APRAAAAAAAAAARPA
.AQRAAAAAAAARQA.
.APRRAAAAAARQPA.
..AQPRRRRRRPRA..
...AAQPPPPQAA...
.....AAAAAA.....
................
................
"""),
'spiked_pit':plate("""
................
.......AA.......
......ANA.......
...APPANPAQAA...
..APAANZQAQRQA..
.APANAPZQAAANPA.
.AANZAPRQAANZQA.
AQANZQPRQAPNZQRA
APAPZQARQAPPQQPA
.AQPPQARQARPRQA.
.APRQQARRARPQPA.
..AQPRRRRRRPRA..
...AAQPPPPQAA...
.....AAAAAA.....
................
................
"""),
'hole':plate("""
................
.......QQ.......
......QRRA......
.......AA.......
...RA......Q....
..R..AAAA...R...
...AARRRRAA.....
..AARAAAARAA....
...AAAAAAAA.....
....AAAAAA...A..
.....A..A..RR...
...AR....A......
...R......R.....
................
................
................
"""),
'trap_door':plate("""
................
.....AAAAAAAA...
....AXKKXKKXJA..
...AXKKXKKXKJA..
..AXKKXKKXKKJA..
.AXXKKXKXKKXJA..
.AZPPZPPZPPZPA..
.AJAAAAAAAAAJA..
.AJAAAOOAAAAJA..
.AJAAROOQAAAJA..
.AJAARQQRAAAJA..
.AJAAAQRAAAAJA..
.AKAAAAAAAAAKA..
.AXXJPPJJPPJXA..
..AAAAAAAAAAA...
................
"""),
'arrow_trap':plate("""
................
......AAAA..AAA.
....AAKLLA.ANZA.
...AXKA..AANOPA.
..AXA..AANOPQQA.
.AKA..AXKAAA.A..
.AK..AXKA..A....
.AX.AXKA..A.....
.AKAXKA..A......
.AAXKA..A.......
AOCXAAA.........
AOCHHA.A........
AOCXA...AA......
AACOA.....A.....
.AAA............
................
"""),
'dart_trap':plate("""
................
..........AAAAA.
.........ANZOPA.
.........AZPQA..
........AKXPA...
.......AKKA.A...
......AKKA......
..ADAAXKA.......
..ADDCKA........
..AYCDDAAA......
.AACYYDDDA......
.AYDAAAAA.......
.AAA............
..APRAAPRAAPRA..
.APPRAPPRAPPRRA.
..AAAAAAAAAAAA..
"""),
'bear_trap':plate("""
................
..A..........A..
.ANA..A..A..ANA.
.AZPAANAANAAQZA.
.APQAPZAPPQPQRA.
..APQPRQQRQPRA..
...ARRRRRRRRA...
....AAAKKAAA....
...ARRRRRRRRA...
..APQPPRPQRPRA..
.AZPAPZAPZAPPQA.
.ANAAPNAANAAAPA.
..A....AQAA..A..
.......ARPA.....
........AAQQA...
...........AA...
"""),
'squeaky_board':plate("""
.....X....X.....
..X..X.X.X...X..
...X....X...X...
.X..X.....X.....
................
..AAAAAAAAAAAA..
.AXKKKXAXKXKXKA.
.AXJJKJKAXJJJKA.
.AOXXXKKKAXXXOA.
.AKJKJJJAXKKKKA.
.AXXXXKAKKXXXKA.
.AKJKKJJAJAKJJA.
.AXKKKKKKKXXKXA.
.AJRJJJRJJJJJRA.
..AAAAAAAAAAAA..
................
"""),
'rolling_boulder_trap':plate("""
................
........AAAA....
......AAPZZPAA..
.....APZNOOQQPA.
....APNZQQQPPQA.
.P..AZPOQQRQPRRA
..Q.APOQQRRQQPRA
QQP.AQPQRRQQRPRA
....APPQQRQRRRA.
..PP.ARQPRRRQRA.
.....ARRQRRRQA..
...P..AARRRAA...
..AA....AAA..A..
.AQPA..PP..APQA.
AARRAAAAARRRAAAA
................
"""),
'spined_ball_trap':plate("""
.......AA.......
.......AZA......
..AA...AZA..AA..
..AZAAPWWPAAZA..
...AZWZZWQWWA...
...AWZNWVWVQA...
AAAWZWWVVAVWWAAA
AZZPWWVAAAVVPPZA
.AAAVVWVAVVVRAA.
...AQVVVVVQRA...
...AWQVVVRQWA...
..AZAARQQRAAZA..
..AA..AWVA..AA..
......AQA.......
..ARPAAPRAPRP...
..AAARRAARRAA...
"""),
'guillotine_trap':plate("""
.AAA........AAA.
.AXAAAAAAAAAAXA.
.AKXKKKKXKKKXJA.
.AKAAAAAAAAAAJA.
.AXANZZPPQQAAKA.
.AJANZPPQRAAAJA.
.AKAZPOQANA.AJA.
.AKAPQANA...AKA.
.AKARNA.....AJA.
.AKAA....D..AKA.
.AJA....DY..AJA.
.AXKXA...YAXXKA.
.AKJJA....AJJKA.
.AXXXXAAAAKXXKA.
.AJJJJJJJJJJJJA.
.AAAAAAAAAAAAAA.
"""),
'alarm':plate("""
.......AA.......
......AXHA......
..D..AAXXAA..D..
.D..ADLCCDDY..D.
D..ADLCCDDDYA..D
Y..ALCCDDDDYA..Y
.Y.ACDDDDDDYA.Y.
...ACDDDDDDYA...
..ACCCDDDDDDYA..
.ACCCCCCDDDDYYA.
.AXHHXXXXXXXXKA.
..AAAAAAAAAAAA..
......AXKA......
....AAAAAAAA....
...APQPRRPPQA...
....AAAAAAAA....
"""),
'blade_wire':plate("""
................
................
..............A.
..AA........ANA.
..APPA.....AZA..
...AQQA...AZA...
....AQQA.ANA....
....AARQANA.....
...ANZAQAA......
..ANAAAPQRA.....
.AZA..AAQQRRA...
.AA..AJXAARQA...
....AJKA..AA....
...AXKA.........
...AAA..........
................
"""),
'iron_shield_trap':plate("""
.......AA.......
.....AAPQAA.....
..AAANZPPPPAAA..
.AZNNNQOQPPPQPA.
.AZQPPQQQRRQQPA.
.ANPPQOZPQRPQPA.
.AZPQONAQPPRQPA.
..AZPQOPQRQQPA..
..APPQQRQRRQPA..
...ARPRRRRQRA...
....ARQQPQRA....
.....AARRAA.....
..AAAAAAAAAAAA..
.AZPPPPRRPPPQRA.
.APRARARARARARA.
..AAAAAAAAAAAA..
"""),
'potion_dispenser':plate("""
...AAAAAAAAA....
...AZPPZPPPA....
...APRRAPRQA....
...AAAAAPPA.A...
.....AKAAPZPQA..
.....AXA.ARARA..
....ANPRA.AAA...
....ANPRA.......
...AZZZPQA...W..
..ANZZPPQRA.WZW.
..AZWWWWVVA.WWV.
..AZBWBBEVA..V..
..APWWBBEVA.....
...ARRRRRA......
..AZPZPQQQPA....
..AAAAAAAAAA....
"""),
'exploding_dice_trap':plate("""
....C...C....H..
.X..DC.CH...C...
..CC.C.H.XCC..D.
.D..CHHHHH..CD..
..CCAAAAAAAC....
.D.ANNOOOOOA.C..
.C.ANOAOOAOA.HCD
.H.ANOOOOOOA..C.
CH.ANOOAOOOA.CCD
.C.ANOOOOOOA.D..
.D.ANOAOOAOA.C..
..CAOOOOOOOA..D.
..DCAAAAAAAC....
.X.CXCCCDDDCC.X.
...AAAAAAAAAA...
................
"""),
'gravity_trap':plate("""
.....AAAAAA.....
....ANPPPPRA....
....APA..ARA....
....AQAAAAQA....
...ANPPPQQPRA...
..ANPPQQQQQRRA..
..APQQQQQQRRRA..
.APQQQQQQRRRRRA.
.AAAAAAAAAAAAAA.
.......QQ.......
.......QQ.......
...P...QQ...P...
....PP.QQ.PP....
......PPPP......
.......PP.......
................
"""),
'spike_trap':plate("""
........A.......
.......ANA......
.......ANA......
......ANZA......
......AZPA......
......AZPQA.....
.....ANZPQA.....
.....AZPPQA.....
.....AZPPQRA....
....ANZPPQRA....
....AZPQPQRA....
...APZQQPQRRA...
..AAAAAAAAAAAA..
.AZPPPPQQPPPPRA.
.APRARARARARARA.
..AAAAAAAAAAAA..
"""),

'web':plate("""
N......Z.......N
.N.....O......Z.
..N....O.....Z..
..ONNN.NONNOO...
..O.Z.OZ..ZO.O..
..P..NZONN...P..
..O.O.NOZ.O..O..
ZNNNOZ..ZONNNOZZ
..P.O.ZNO.P..P..
..O..ONOZN...O..
..P.Z..O..Z..P..
..ONOO.P.OONO...
..Z...NNO....Z..
.Z.....O......O.
N......O.......O
.......O........
"""),
'land_mine':plate("""
..........X..D..
.......C..H.C...
........XNHX..H.
......C.HXHXC...
.........C..D...
......AAA.A.....
.....APZRAA.....
....AARRAA......
...AZNPPQRA.....
..ANPQQQRDRA....
.AQPQRARYYYRA...
.AQPRRRYAARRA...
..ARRRRRRRRA....
...AAAAAAAA.....
..RRAARRRAARR...
................
"""),
'sleeping_gas_trap':plate("""
...........ZZZZ.
.............Z..
............Z...
....NNN....ZZZZ.
......N.........
.....N...TTU....
....NNN.TUUNT...
.......STTUTS...
..TTT...TTTS.T..
.TUUTT.STST.TUT.
.STTTSTSSS.TTSS.
..ASSSASSSAASA..
.AZPZPZPZPZPZPA.
.APARAPARAPARPA.
.AQRRAQRRAQRRQA.
..AAAAAAAAAAAA..
"""),
'falling_rock_trap':plate("""
..Q......Z..Q...
..P..Z...P..Z...
.....P...Q..P...
...AAAAAA.......
..ANZZPPQA...P..
.ANZPPQPQRA..Q..
.AZPQQPQRRA.....
.APQQQQRRRA..AA.
..AQQRRRRA..APQA
...AAAAAA...AQR.
............AA..
...P...A..Z.....
.A..Z.AQA..Q..A.
..AQPRAAARPPQA..
.AARRRAAARRRAAA.
................
"""),
'fire_trap':plate("""
.........C......
........CD......
.......CXD..D...
...C..CXHD..CD..
...DC.CXHC.DXD..
..DCCDCHXXCCCD..
..DCXCHNHHXCCD..
..CCXXHNNHXCDC..
..DCXHHNNHXCYD..
...DCHHHHXYCD...
....DYCCCDDD....
..AAAAAAAAAAAA..
.AZPXKXCXXPPQRA.
.AQARAJARAKARQA.
.ARRRARRRARRRRA.
..AAAAAAAAAAAA..
"""),
'teleportation_trap':plate("""
......WWW.......
...WWZNNZZW..Z..
..WZBB..BBZW....
.WZB...WW.BZW...
.ZB..WZZZB.BW...
.WB.WZB.BWB.E...
..B.ZE.W..Z.B...
...BWE.B.BZ.BE.
....BE..BZW.WE..
.....BBBZW.BW...
..B..BWW..WW....
...EBBBBBEW.....
....AAWWAA......
..APWZZZZWPA....
.AVVVVWWWVVVRA..
..AAAAAAAAAA....
"""),
}

def hazard(name,source):
    if name in TRAP_PLATES:return TRAP_PLATES[name]
    p=traps().get(name,source)
    b=list(shade(p))
    # Illuminate the left tooth of each pressure plate and bevel the
    # lower edge, following its real width, never clipping the sign.
    for y in (12,13,14,15):
        span=[y*16+x for x in range(16) if p[y*16+x] not in 'AM']
        if len(span)<3:continue
        left,right=span[0],span[-1]
        c=p[left]
        if y<14:b[left]={'Q':'N','P':'Z','K':'X','J':'K','C':'H','B':'W','R':'P','O':'N'}.get(c,c)
        if p[right] in 'POQ':b[right]='R' if y>13 else 'P'
        if y==15:
            for i in span:
                if p[i] in 'RPQ':b[i]='A' if p[i]=='R' else 'R'
    finishes={
        'divine_anger_trap':(6,3,'..Z/.WNW/.BB'),
        'magic_device_trap':(9,2,'.W/ZNW/.W'),
        'volt_trap':(6,4,'..N/.NH/HHX'),
        'bright_cyan_spell_trap':(7,4,'.Z./ZNZ/.Z.')}
    if name in finishes:
        a=Canvas()
        a.p=b
        a.stamp(*finishes[name])
    return ''.join(b)

def floor(p,accent):
    # Stagger and recess joints. Keep the floor low-contrast behind loot.
    a=Canvas()
    a.p=list(p)
    trim,base=p[0],p[18]
    dark={'M':'R','P':'M','J':'A','F':'V','K':'J','A':'R'}.get(base,'R')
    for y,x in ((0,0),(8,8)):
        for i in range(16):
            if p[y*16+i]==trim:a.dot(i,y, dark if i%8 not in (1,2) else trim)
        for i in range(1,8):
            if p[(y+i)*16+x]==trim:a.dot(x,y+i,dark if i!=1 else trim)
        a.dot(x+1,y+1,'P' if base in 'MP' else trim)
        a.dot(x+2,y+1,trim)
    if not accent:
        a.dot(7,6,base);a.dot(8,6,base);a.dot(8,7,dark);a.dot(7,7,base)
    else:
        for y in range(4,10):
            for x in range(5,11):
                i=y*16+x
                if p[i] not in (trim,base) and p[i+16]==base:a.dot(x,y+1,dark)
    return a.tile()

def effect(name,p):
    a=Canvas()
    a.p=list(p)
    if name.startswith('Warning '):
        a.stamp(5,4,'..ZZ/ZWWWWZ/ZBAABW/WAAANW/.BAAB/.WWWW')
        a.stamp(4,1,'...ZZ')
    elif name.startswith('ss') and len(name)==3:
        a.stamp(6,6,'.XA/XWX/.XA')
    elif name.startswith('sw_'):
        for i,c in enumerate(p):
            if 16<=i<240 and c=='D' and p[i-16]=='U' and p[i+16]=='D':a.p[i]='L'
            if c=='O' and i%16 and p[i-1]=='N':a.p[i]='Z'
    elif ' explosion ' in name or name.startswith('explode'):
        # Never touch the outermost row/column of a burst fragment.
        for y in range(1,15):
            for x in range(1,15):
                i=y*16+x
                if p[i] in 'ZOWHCX' and p[i-16]!=p[i] and p[i+1]==p[i] and p[i+16]==p[i]:
                    a.p[i]='N' if p[i] in 'ZOWH' else 'H'
                elif p[i] in 'GRVTY' and p[i-16]==p[i-1]=='A':a.p[i]='P' if p[i]=='R' else GLINT.get(p[i],p[i])
    elif ' ray ' in name or name in ('vbeam','hbeam','lslant','rslant'):
        # Keep both endpoints in place. Use a compact filigree around the core.
        direction=name.rsplit(' ',1)[-1]
        for x,y in ((-2,-1),(-1,-2),(1,2),(2,1)):
            if direction in ('horizontal','hbeam'):x,y=y,x
            if direction in ('ascending','rslant'):y=-y
            x+=7;y+=7
            i=y*16+x
            if p[i]!='M':a.dot(x,y,'Z' if p[i] in 'BEW' else 'N' if p[i] in 'OPQ' else 'L')
            elif p[i+1]!='M' or p[i-1]!='M' or p[i-16]!='M' or p[i+16]!='M':a.dot(x,y,'P')
    elif name=='Unseen presence':a.stamp(5,5,'W....W/.ZZ.ZZ/.PP.PP')
    elif name=='Unknown sky':a.stamp(6,3,'..Z/.ZWZ/ZZNZZ/.ZWZ/..Z')
    elif name in ('boomleft','boomright'):
        a.stamp(8 if name=='boomleft' else 5,6,'.X./XNX/.X.')
    elif name in ('rain_particle','sand_particle'):a.stamp(4,11,'..Z/.Z/.' if name.startswith('rain') else '...X/.LL')
    elif name.endswith('_particle') or name in ('flashbeam','digbeam'):
        a.stamp(11,10,'.Z/ZNZ/.Z' if name!='ether_particle' else '.T/TUT/.T')
    if ' explosion ' in name or name.startswith('explode'):
        return fragment(name,a.tile())
    if name.startswith('sw_') and a.tile()==p:
        for i,v in enumerate(p):
            if v=='N' and i%16 not in (0,15) and 16<i<240 and p[i+1]=='N':
                a.p[i]='Z'
    return a.tile()

# Specific touch-ups for the SLEX-only environment, always on its own
# source design. Avoid adding loose glimmers that can be mistaken for loot.
DETAILS={
    'dungwall':(3,4,'..K/KJJ/ARJ..XK'),
    'rockwall':(7,7,'...QQQ/.QPPPRR/PRRRRA'),
    'gravewall':(5,3,'.OZZO/OQQQQO/QAAQAAQ/QAAQAAQ/.QPAQP/..QQQ/..PAQ'),
    'tunnelwall':(6,1,'AXXA/AHXA/.KK'),
    'farmland':(5,5,'G.G/.GF/..V'),
    'mountain':(6,3,'..Z/.NZP/NZPP/ZPPMR/.P.R'),
    'watertunnel':(1,11,'..ZWZ....WB/WBBBWBBBBBWZ'),
    'crystalwater':(4,8,'..Z/.ZNZ/..Z'),
    'moorland':(8,7,'..J./..K.G/G.KG/.FV/..V'),
    'urinelake':(4,4,'..OXX/XXXKKHJ/JK...K'),
    'styxriver':(5,4,'OOOQQ/AYAYQ/QAAQP/.QQQ/.O.Q'),
    'sand':(8,2,'....O/..OO/KKK'),
    'shiftingsand':(7,5,'JJJJ/.RAAR/.AAA/KKJJ'),
    'well':(5,7,'..J/.AQPA/.ARRA/.AKKA/.AAA'),
    'poisonedwell':(6,6,'..G/.HGF/..F/FG.G/..V'),
    'wagon':(1,10,'.XKKX/KJAPJ/KAAPK/XJKKX/.JJA'),
    'burningwagon':(5,3,'...C/..CHC/CHHNH/HHNOH/.HLC'),
    'woodentable':(5,5,'LKKJKX/JKKKLLL/KKJKXK'),
    'strawmattress':(3,5,'..XLOOOL/.XKXLLLL/KXXKL'),
    'snow':(6,10,'...Z/..ZZZ/..NZZZ/...ZZ'),
    'ash':(3,8,'..RD/RRRCHRA/.RAYRA'),
    'pavedfloor':(2,3,'..PPQ/QQP/RRRR'),
    'highway':(3,4,'R......R/R......R/.......R/R'),
    'grassland':(1,6,'...G/.G.FG/..GVG/...V'),
    'nethermist':(4,5,'....STT/..STUIIS/.TSS..ST/S'),
    'stalactite':(6,6,'XKJ/OKJ/LJ/XJ/K/J/B/Z'),
    'cryptfloor':(4,2,'..PPP/..PWP/PPPWPPP/PWWZWWP/MMBWBMM/..BWB/..BWB/..BWB/..MMM'),
    'bubbles':(8,1,'..NN/..Z..Z/.Z...W/.....V/....V'),
    'raincloud':(4,4,'ZONOOQPP/OOQQMMPP/QPPMMMMM/PMRRRR'),
    'carvedbed':(3,6,'VWWWWWWV/VBWWWWBV/VVBWWBVV/VVVBZVVV/VVVZZVVV'),
    'grayglyph':(4,2,'..AAAA/.ANNNNA/AOPAANNA/AAA.AOPA/...AOQA/..AOQA/..ANA/..AAA/...A/..ANA/..AAA')
}
def terrain(s,p):
    new=ground(s)
    if new:return new
    a=Canvas();a.p=list(shade(p))
    if s in DETAILS:a.stamp(*DETAILS[s])
    return a.tile()

def fragment(name,p):
    # Stage an elemental flash as nine coordinated fragments. Sparks on
    # diagonals move inward relative to the blast, never onto the seams.
    if name.startswith('explode'):
        element,part='dark',int(name[-1])-1
    else:
        element,j=name.split(' explosion ')
        part=int(j)-1
    rim,tip,core={'dark':'STZ','fiery':'DCN','frosty':'BWN','noxious':'FGH',
                  'magical':'SIN','wet':'EBZ','muddy':'JKL'}[element]
    gallery={
        'dark':'..b../.bab./ba.ab/.bab./..b..',
        'fiery':'...b./.bcba/bcccb/.bcb./.a.b.',
        'frosty':'b.c.b/.bcb./ccccc/.bcb./b.c.b',
        'magical':'..c../.cbc./cbabc/.cbc./..c..',
        'wet':'..b../.bcb./bcccb/bccbb/.bab.',
        'noxious':'.bbb./bcabb/ba.ab/bbaab/.bba.',
        'muddy':'..bc./.bcba/bcbaa/bbaaa/.aaa.'}
    a=Canvas();a.p=list(p)
    x,y=(part%3)-1,(part//3)-1
    mask=gallery[element] if not (x or y) else '..b./.bca/..a.'
    if not x and not y:
        # Preserve the eye of the void and the other blast centers.
        a.stamp(1,2,mask.translate(str.maketrans('abc',rim+tip+core)))
    else:
        a.stamp(6-x,6-y,mask.translate(str.maketrans('abc',rim+tip+core)))
    return a.tile()
