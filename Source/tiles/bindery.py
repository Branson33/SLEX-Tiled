"""Classic 16px paper and book glyphs. Only the appearance text is an input."""
from hashlib import blake2s
from terrain import Canvas


def _scroll(label, colors):
    # A single inscription always has the same tiny script. Each pair of bytes
    # lays out one row of grouped ink strokes, preserving a margin on each side.
    h = blake2s(label.encode(), digest_size=16).digest()
    a = Canvas()
    main = colors[0]
    edge = 'R' if main == 'A' else 'A'
    shift = h[9] % 3 - 1
    def left(y):
        return 3 + (shift if y < 6 else -shift if y > 9 else 0)
    for y in range(4,12):
        x = left(y)
        a.box(x,y,11,1,'A')
        a.box(x+1,y,9,1,'O')
        a.dot(x+1,y,'N')
        a.dot(x+9,y,'L')
    for y in (1,11):
        x = left(y)-2
        a.box(x+1,y,12,4,edge)
        a.box(x,y+1,14,2,edge)
        a.box(x+1,y+1,12,2,main)
        a.box(x+3,y+1,7,1,'N')
        a.box(x+3,y+2,7,1,'L' if y == 1 else 'O')
        a.dot(x+12,y+2,edge)
        a.dot(x+2,y+1,'O' if h[11]&1 else 'X')
        if h[12]&1:
            a.dot(x+11,y+1,'N')
        if h[13]&1:
            a.dot(x+3,y+2,'K')
    kind = label.lower()
    if kind == 'unlabeled':
        return a.tile(), 'Blank parchment roll'
    if kind == 'stamped':
        a.stamp(5,5,'..YY./.YDDY/YDNDY/YDDDY/.YYD/Y..Y')
        return a.tile(), 'Stamped scroll with wax seal'
    for row in range(3):
        y = 5 + row*2
        x = left(y)+2
        ink = ['J','A','R'][h[14]%3]
        bits = 1+(h[row]%126)
        for i in range(7):
            if bits & (1<<i):
                a.dot(x+i,y,ink)
            elif h[3+row] & (1<<i):
                a.dot(x+i,y,'K')
        a.dot(x + h[row+6]%7,y+1,'J')
    for i, c in enumerate(colors[1:3]):
        for y in (2,12):
            a.box(left(y)+(2+4*i),y,2,2,c)
    return a.tile(), 'Bound parchment with label microtext'


# Covers use compact heraldic silhouettes. The negative space is cover color.
# '#' is a high-contrast thread, '+' a second metallic inlay.
_BADGES = {
'tree':'..#./.###/#####/.###/#####/..#./.###',
'bow':'#...#/.#.#./.#.#./..+../.#+#./#...#',
'human':'..#../..#../#####/..#../..#../.#.#./#...#',
'leaf':'...##/.####/##.+#/#+##./###../#....',
'hand':'.#.#./.####/.####/#.###/#####/.###.',
'oval':'.###./#...#/#...#/#...#/#...#/#...#/.###.',
'arm':'.##../.##../..#.#/#.#.#/#####/.###.',
'dove':'##.../.##.#/..##./#####/..#.#/.#...',
'eagle':'#.##.#/######/.####./..##../..##../.#..#.',
'wave':'..##./.#..#/#.#../#..##/.###./...../#####',
'octagonal':'..##../.#..#./#....#/#....#/.#..#./..##..',
'flame':'..#../..##./.###./##+##/#+++##/#+++#/.###.',
'dragon':'#..#./.##.#/##.#./.##../..###/#...#/.###.',
'water-drop':'..#../..#../.#.#./#..+#/#..+#/.###.',
'canine':'#...#/##.##/#####/#+#.#/.###./..+..',
'whistle':'..####/.####./#..#../#+.#../.##...',
'stick':'....#/...#./..#../.#.../#....',
'snake':'.###./#...#/##.../.###./...##/#...#/.###.',
'feather':'...##/..###/.###./.##../.#.../#....',
'wing':'...##/..###/.###./###../.#.../.##..',
'horn':'....#/...##/#..##/#####/#.##./.#...',
'eye':'..#../.#.#./#.#+#/.#.#./..#..',
'eye-and-triangle':'...#../..#.#./.#.+.#/.#.#.#/#.....#/#######',
'pyramid':'..#../.#.#./.#+#./#..+#/#####',
'fractal':'...#.../..#.#../..###../.#...#./#.#.#.#/###.###',
'bird':'##...#/.##.##/..###./...#..',
'fist':'..##../.####./.####./##+##./#..##./.###..',
'circle':'.###./#...#/#...#/#...#/.###.',
'square':'#####/#...#/#...#/#...#/#####',
'cross':'..#../..#../#####/..#../..#../..#..',
'octopoid':'.###./#####/#.#.#/.###./#####/#.#.#/.#.#.',
'skull':'.###./#####/#.#.#/##+##/.###./.#.#.',
'bone':'...#./..###/...#./..#../.#.../###../.#...',
'arrow':'..###/...##/..#.#/.#.../#....',
'palm':'##.##/.###./#.#.#/..#../..#../.###.',
'tombstone':'.###./#####/#.+.#/#+++#/#.+.#/#####',
'star':'...#.../...#.../..###../###+###/..###../...#.../...#...',
'moon':'..###/.##../.##../##.../.##../.##../..###',
'heart':'.#.#./#####/#####/.###./..#..',
'lightning':'...##/..##./.##../#####/..##./.##../.#...',
'lock':'.###./#...#/#...#/#####/##+##/##+##/#####',
'clover':'..##../..##../##++##/##++##/..##../..##..',
'snow':'#.#.#/.###./##+##/.###./#.#.#',
'seal':'.###./##+##/#####/.###./.#.#./#...#',
'music':'..###/..#.#/..#.#/..#.#/###.#/##.##',
'flower':'..#../.#.#./#.+.#/.#.#./..#..',
'castle':'#.#.#/#####/.###./.#+#./##+##',
'gear':'.#.#./##.##/#.+.#/##.##/.#.#.',
'bolt':'...../#####/..#.#/..##./..#..',
'swords':'#...#/.#.#./..#../.#.#./#+.+#',
'claws':'#.#.#/#.#.#/#.#.#/.#.#./.#.#.',
'number':'.#.#./#####/.#.#./#####/.#.#.',
'loop':'.##.##./#..#..#/.##.##.',
'spiral':'#####/#...#/#.#.#/#.###/#..../.####',
}
_SYMBOLS = {
 'serpent-entwined':'snake', 'gorgon-emblemed':'snake','scorpion-bladed':'dragon',
 'infinity plus one':'loop','eternal':'loop','everlasting':'loop','perpetual':'loop',
 'chaos-inducing':'spiral','gold-circled':'circle','sword-crossed':'swords','scribbled':'spiral','swirling':'spiral',
 'softly singing':'music','skeletal':'bone','skull-topped':'skull','lupine':'canine',
 'heavenly':'wing','winged':'wing','angelic':'wing','feathery':'feather',
 'lightning-bolt embossed':'lightning','sword-shaped':'swords','wave-etched':'wave',
 'waving':'wave','aquatic':'wave','submarine':'wave','watery':'wave',
 'dripping':'water-drop','moist':'water-drop','wet':'water-drop','rainy':'water-drop',
 'levitating':'wing','ghostly':'skull','morbid':'skull','fatal':'skull',
 'green eyed':'eye','weeping-eyed':'eye','perceptive':'eye','visible':'eye',
 'leafy':'leaf','natural':'tree','blooming':'flower','clover-inscribed':'clover',
 'heartwarming':'heart','charming':'heart','lovely':'heart','loved':'heart','cute':'heart',
 'astral':'star','stellar':'star','starry':'star','lunar':'moon','nightly':'moon',
 'fiery':'flame','flaming':'flame','fire-red':'flame','hellish':'flame','black-flamed':'flame',
 'blue-burning':'flame','red-hot':'flame','torchlit':'flame','ember-runed':'flame',
 'snowy':'snow','ice-runed':'snow','snow-covered':'snow','frosty':'snow','iceblock':'snow',
 'locked':'lock','protected':'lock','sealed':'seal','governmental':'seal','gun-shaped':'bolt',
 'crossed':'cross','religious':'cross','priestly':'cross','biblical':'cross','ecclesiastical':'cross',
 'shrined':'cross','birdy':'bird','bird-like':'bird','poultry':'bird','clawed':'claws',
 'castle':'castle','machinery':'gear','gear':'gear','programmed':'number','sourcecode':'number',
 'monospace':'number','magical':'star','mountainous':'pyramid','velvet':'flower',
}
_GEMS={'ruby':'D','jet':'A','agate':'C','diamond':'Z','sapphire':'E','crystal':'B',
       'obsidian':'S','pearl':'N','topaz':'H','clay':'J','stone':'Q','rock':'R',
       'garnet':'Y','jade':'F','emerald':'G','jewel':'I'}
def _book(label, colors, seed):
    t=label.lower()
    a=Canvas()
    base=colors[0]
    # Outer binding, highlight, recessed shadow, foil and secondary foil.
    edge='R' if base=='A' else 'A'
    hi='N' if base not in 'ZNOH' else 'O' if base!='O' else 'L'
    dark='S' if base in 'ITUE' else 'J' if base in 'DCHXL' else 'R' if base!='R' else 'A'
    ink='A' if base in 'ONLZXGHWPCQUB' else 'N'
    foil='X' if base not in 'CXKH' else 'Y'
    if t in ('large','gigantic','big','magnum','titanic','megalo','complete'):
        x,y,w,h=0,0,15,13
    elif t in ('microfiche','pocket','small round','distant','far away'):
        x,y,w,h=3,3,10,9
    elif t in ('long yellow','long','tall'):
        x,y,w,h=3,0,10,13
    elif t in ('wide','spacious'):
        x,y,w,h=0,3,15,9
    elif 'square' in t or 'spherical' in t:
        x,y,w,h=2,1,12,12
    else:
        w=11+seed%3;h=10+(seed//3)%3
        if t in ('thick','heavy','many-paged','doorstopping','fat'):w=14;h=10
        x=(16-w)//2;y=(14-h)//2
    pages=3 if t in ('fat','thick','many-paged','doorstopping','heavy','armored') else 1 if t in ('thin','flimsy','paperback','featherweight','pageless') else 2
    if y+h+pages>16:y=16-h-pages
    roundness=3 if t in ('spherical','small round') else 2 if 'eight-sided' in t else 1
    # Page edges use a shadow, a ruled fore edge and a strip of binding.
    for i in range(pages,0,-1):
        a.box(x+1,y+h-1+i,w-2,1,edge if i==pages else 'O')
        a.dot(x+2,y+h-1+i,dark)
    if pages==3:a.box(x+4,y+h,w-6,1,'P')
    for j in range(h):
        n=max(0,roundness-min(j,h-1-j))
        a.box(x+n,y+j,w-2*n,1,edge)
        if 0<j<h-1:a.box(x+n+1,y+j,w-2*n-2,1,base)
    a.box(x+roundness+1,y+1,w-2*roundness-2,1,hi)
    a.box(x+1,y+roundness,1,h-2*roundness,dark)
    sx=x+2
    a.box(sx,y+roundness,1,h-2*roundness,edge)
    if t=='middle-handed':a.box(x+w//2,y+2,1,h-3,edge)
    if t=='multi-volume':
        for i in range(x+2,x+w-2,4):
            a.box(i,y+1,1,h-1,dark)
            a.box(i+1,y+1,1,h-1,edge)
            a.box(i+2,y+2,2,1,foil)
            a.box(i+2,y+5,2,1,foil)
        return a.tile(),'Three bound volumes'
    if t=='uninscribed':a.box(x+1,y+4,2,1,foil)
    if t=='transparent':
        for j in range(3,h-2):
            a.dot(x+3+(j-3)%(w-5),y+j,'N')
            a.dot(x+4+(j-3)%(w-5),y+j,'M')
    if t in ('thin','flimsy','paperback','featherweight'):
        a.box(x+2,y+h-1,w-3,1,'O')
        a.box(x+2,y+h,w-3,1,edge)

    for j in (2,h-3):
        a.box(x+1,y+j,2,1,foil)
    if t in ('spiral-bound','stapled','indexed','braille'):
        for j in range(2,h-1,2):
            a.box(x,y+j,3,1,'Q')
            a.dot(x+1,y+j,'N')
    if t in ('armored','iron-reinforced','protected','locked') or 'plated' in t:
        for j in (y+1,y+h-3):
            a.box(x+w-4,j,3,2,'Q')
            a.dot(x+w-2,j,'N')
    # Two-tone covers use broad diagonal fields. Plaids and checks use a weave.
    if len(colors)>1 or t in ('rainbow','chromatic','multi-hued','psychedelic','multicolored','colorful','rainbow-glinting','flamboyantly colorful'):
        palette=colors if len(colors)>1 else [base,'D','C','H','G','B','T']
        if len(palette)>2:
            for j in range(h-3):
                color=palette[j*len(palette)//(h-3)]
                a.box(x+3,y+2+j,w-4,1,color)
            a.box(x+1,y+2,1,h-3,base)
            if t in ('multi-hued','flamboyantly colorful'):
                a.stamp(x+w-4,y+1,'N../.N./..N')
            if t in ('rainbow-glinting','psychedelic'):
                a.stamp(x+w-3,y-1,'.N/NHN/.N')
            return a.tile(),'Prismatic spellbook'

        for i in range(x+3,x+w-1):
            for j in range(y+2,y+h-1):
                if min(i-x,x+w-1-i,j-y,y+h-1-j) < 1: continue
                a.dot(i,j,palette[min(len(palette)-1,(j-y-2+i-x-3)*len(palette)//(w+h-8))])
    badge=_SYMBOLS.get(t)
    if t.endswith('-patterned'):badge=t[:-10]
    if t in ('plaid','tartan','striped','stripy green','linear','ruled','patterned','grating'):
        for j in range(y+3,y+h-1,3):a.box(x+3,j,w-4,1,dark)
        if t in ('plaid','tartan','grating','patterned'):
            for i in range(x+4,x+w-1,3):a.box(i,y+2,1,h-3,foil)
    elif t.endswith('-studded') or t=='jewel-encrusted':
        stone=_GEMS.get(t.split('-')[0],'X')
        for i,j in ((4,3),(w-3,3),(4,h-3),(w-3,h-3),(w//2+1,h//2)):
            a.dot(x+i-1,y+j,edge)
            a.dot(x+i,y+j,stone)
            a.dot(x+i,y+j-1,hi)
    elif t in ('stamped','thrice-sealed'):
        for i,j in [(4,4),(w-3,4),(w//2+1,h-4)]:
            a.box(x+i-1,y+j,2,2,'Y');a.dot(x+i-1,y+j,'D')
    elif t in ('spotted','moldy','mottled','mossy','stained','yellow-stained','bloodstained','rusty','dirty','smeared','sooty','corroded'):
        accent={'mossy':'F','moldy':'G','yellow-stained':'H','bloodstained':'D','sooty':'A','corroded':'J'}.get(t,dark)
        for i,j in [(4,2),(w-4,4),(5,h-4),(w-3,h-3)]:
            a.box(x+i,y+j,2,2,accent)
    elif badge in _BADGES:
        motif=_BADGES[badge].split('/')
        dy=y+max(2,(h-len(motif)+1)//2)
        dx=x+max(3,(w+2-max(map(len,motif)))//2)
        if t=='gold-circled':ink='X'
        if t=='green eyed':foil='G'
        if t=='black-flamed':ink='A'
        if t=='blue-burning':ink='B'
        for j,row in enumerate(motif):
            for i,v in enumerate(row):
                if v!='.' and dx+i<x+w-1 and dy+j<y+h-1:
                    a.dot(dx+i,dy+j,ink if v=='#' else foil)
    elif t not in ('plain','unwritten','uninscribed','pageless','transparent'):
        # An abstract appearance has no literal outline. Give it a repeatable
        # bookplate assembled from two paired strokes and a middle row of type.
        cx=x+(w+2)//2
        yy=y+h//2
        code=int.from_bytes(blake2s(label.encode(),digest_size=4).digest(),'big')
        for j in range(-2,3):
            a.dot(cx,yy+j,ink)
            reach=(code>>(2*j+4))&3
            if reach:
                for side in (-1,1):
                    if x+2<cx+reach*side<x+w-1:
                        a.dot(cx+reach*side,yy+j,foil if j%2 else ink)
        a.box(cx-2,y+h-2,5,1,dark)
        if (code>>10)&1:a.dot(cx,y+h-2,hi)
    if t=='red-hot':a.stamp(x+w-3,y-1,'..C/.HC/CD')
    if t=='mottled':a.stamp(x+5,y+3,'..K/K.J/.JJ')
    if t=='grating':a.box(x+3,y+3,w-4,1,edge)
    if t=='wooden':
        a.path('K',x+3,y+2,x+3,y+h-2)
        a.path('K',x+w-2,y+2,x+w-2,y+h-2)
    if t=='sticky': a.stamp(x+w-4,y+1,'OOO/O.O/..O')
    if t=='translated':a.box(x+3,y+2,4,1,dark)
    if t=='fire-red':a.dot(x+w-2,y+2,'C')
    if t=='plain':a.dot(x+w-2,y+2,'O')
    if t.endswith('-studded'):
        gemcode=list(_GEMS).index(t.split('-')[0]) if t.split('-')[0] in _GEMS else 0
        for pos in range(4):
            if (gemcode>>pos)&1:a.dot(x+4+pos,y+1,edge)
    if t in ('ragged','crumbling','decrepit','tattered','holed','half-chewed','half-melted','damaged','disintegrating','torn','old','battered','worn out'):
        a.stamp(x+w-3,y+2,'JMM/AMM/.JM')
        a.dot(x+3,y+h-2,'J')
        if t=='holed': a.stamp(x+4,y+4,'.AA/AMMA/AMMA/.AA')
    if t in ('dog eared','donkey-eared','wrinkled','crumpled','origami'):
        a.stamp(x+w-4,y,'AMMM/OAMM/OOAM/OOOA')
    if t in ('sparkling','shining','glowing','glowing blue','glowing cobalt eight-sided','radiating','illuminating','glittering','scintillating','lit-up','radiant green'):
        a.stamp(x+w-3,y-1,'.N/NHN/.N')
    if t not in ('plain','uninscribed','unwritten') and (seed&8 or t=='indexed') and pages>=2:
        i=x+3+(seed>>5)%(w-5)
        a.box(i,y+h-1,2,pages,'D' if base!='D' else 'X')
        a.dot(i,y+h+pages-1,'Y')
    if t in ('left-handed','reversed','backward'):
        a.p=[a.p[j*16+15-i] for j in range(16) for i in range(16)]
    return a.tile(), ('Codex with '+badge+' emblem' if badge in _BADGES else 'Bound spellbook')

def draw(family,label,colors,seed):
    return _scroll(label,colors) if family=='scroll' else _book(label,colors,seed)
