"""16x16 glassware, wand and gem drawings based only on displayed descriptors."""
from terrain import Canvas
import re

# Ramps pair a color with a darker edge and an illuminated facet.
RAMPS={'A':'RQ','B':'EZ','C':'JH','D':'YC','E':'SB','F':'VG','G':'FH','H':'XN',
       'I':'SU','J':'AK','K':'JL','L':'KO','N':'QZ','O':'QN','P':'RZ','Q':'RO',
       'R':'AQ','S':'AT','T':'SU','U':'IN','V':'FW','W':'VB','X':'KH','Y':'AD','Z':'PN'}

def ramp(c):return RAMPS.get(c,'RN')

def stamp(a,x,y,pattern,p,t='X'):
    shadow,lit=ramp(p)
    a.stamp(x,y,pattern.translate(str.maketrans('1234',p+shadow+lit+t)))

def marked_stone(name,colors,seed):
    # Only shown when identified. The silhouette is chipped rock with a
    # recessed glyph on its polished face, lit from the upper left.
    a=Canvas()
    c=colors[0];dark,lit=ramp(c)
    profiles=['34556666553','34556665543','45555555554',
              '2345555555432','2344555554432','44556666544',
              '45566666543','35555555553','234566665432']
    profile=profiles[seed%len(profiles)]
    if 'elongated' in name or 'long ' in name:profile='123444444444321'
    if 'giant' in name:profile='456777777777654'
    if 'small' in name:profile='234444432'
    y0=(16-len(profile))//2
    for j,r in enumerate(profile):
        w=int(r)
        offset=((seed>>5)%3)-1 if j<3 or j>=len(profile)-3 else 0
        if 'giant' in name:offset=0
        l=7-w+offset;h=8+w+offset
        y=y0+j
        a.box(l,y,h-l+1,1,'A' if c!='A' else 'R')
        if not j or j==len(profile)-1:continue
        for x in range(l+1,h):
            tone=c
            if x==l+1 or j==1:tone=lit
            if x>=h-2 or j==len(profile)-2:tone=dark
            if len(colors)>1 and l+1<x<h-1:tone=colors[(x-3)*len(colors)//10%len(colors)]
            a.dot(x,y,tone)
    if 'checker' in name:
        for x in range(5,11):
            for y in range(5,11):
                if (x//2+y//2)%2:a.dot(x,y,dark)
        return a.tile(),'checkerboard stone'
    symbols=['..1/.1.1/1...1/.1.1/..1','..1/..1/11111/..1/..1',
             '1...1/.1.1/..1/.1.1/1...1','11111/..1/..1/..1/..1',
             '1...1/1...1/11111/1...1/1...1','..1/.1.1/1...1/1.1.1/11111',
             '11111/1...1/1.111/1..../11111','1...1/.1.1./..1../..1../..1',
             '..111/.1.../11111/...1./111..','.111./1...1/1.1.1/1...1/.111.',
             '.111./....1/.111./1..../.111.','11111/1...1/.1.1./..1../..1',
             '1111./1...1/1111./1..1./1...1','11111/1...1/11111/1...1/11111',
             '11111/...1./..1../.1.../11111','1...1/1..1./1.1../11.../1....',
             '1...1/11.11/1.1.1/1...1/1...1','11111/1...1/11111/1..../1....',
             '1...1/1...1/1...1/.1.1./..1..']
    symbol=symbols[(seed>>9)%len(symbols)]
    if 'health' in name or 'life saving' in name:symbol=symbols[1]
    if 'spell stone' in name:symbol='1.1.1/.111./11111/.111./1.1.1'
    if 'clockwise' in name:symbol=symbols[6]
    if 'weight' in name or 'loadstone' in name:symbol='..1../..1../1.1.1/.111./..1..'
    if 'luckstone' in name:symbol='.1.1./11.11/..1../11.11/.1.1.'
    if 'quasar' in name or 'starlit' in name:symbol='..1../.111./11111/.111./..1..'
    if 'counterclockwise' in name or (seed&256 and 'clockwise' not in name):
        symbol='/'.join(row.ljust(5,'.')[::-1] for row in symbol.split('/'))
    x,y=5+(seed&1),5+((seed>>2)&1)
    if 'small' in name:x=y=5
    shade=[dark,'A','S','R'][seed//65%4]
    if shade==c:shade='O'
    if 'goldspell' in name:shade='X'
    a.stamp(x,y+1,symbol.replace('1',lit))
    a.stamp(x,y,symbol.replace('1',shade))
    return a.tile(),'incised stone'

def gem(name,colors,seed):
    a=Canvas()
    c=colors[0]
    if name!='stone' and ('stone' in name or re.search('nugget|fragment|chunk|clump|slug|mithril|metal',name)):
        return marked_stone(name,colors,seed)
    if name in ('gray','grey','rock','stone'):
        stamp(a,1,2,'....AAAAA/..AA33311A/.A33111112A/A3311111122A/A31111112222A/A11111221222A/.A122222222A/..AAAAAAAAA',c)
        if name=='rock':stamp(a,5,9,'..AAAA/.A3312A/A1122A/.AAAA',c)
        else:stamp(a,3,10,'.AAAA/A3331A/.A112A/..AAA',c)
        return a.tile(),'rough stone'
    cuts=[
        ('brilliant cut','...AAAAAAAA/..A33333311A/.A3311111121A/A321333331122A/A112111112122A/.A1211112122A/..A12111212A/...A111212A/....A1122A/.....A12A/......AA'),
        ('emerald cut','...AAAAAAAA/..A33333331A/.A3322222211A/.A3211111121A/.A3211111121A/.A3211111121A/.A1211111122A/.A1211111122A/.A1211111122A/.A1122222222A/..A11222222A/...AAAAAAAA'),
        ('oval cabochon','.....AAAA/....A3331A/...A3NN311A/..A3NN11112A/..A3N111112A/..A31111112A/..A11111112A/..A11111122A/...A111122A/....A2222A/.....AAAA'),
        ('hexagonal crystal','......AA/....AA31AA/..AA331112AA/.A3333111122A/.A1123333212A/.A1211111122A/.A1211111122A/.A1211111122A/.A1121111212A/..AA122221AA/....AA22AA/......AA'),
        ('pear cut','......AA/.....A31A/....A3311A/....A3111A/...A331112A/..A3NN11112A/.A33N1111112A/.A3311111112A/.A1111111122A/..A11111122A/...A222222A/....AAAAAA'),
    ]
    label,shape=cuts[seed%len(cuts)]
    stamp(a,1,2,shape,c)
    if len(colors)>1:
        for i,v in enumerate(a.p):
            if v==c and i%16>7:a.p[i]=colors[1]
    x,y=(3,3) if seed&8 else (12,3)
    a.stamp(x-1,y-1,'.N/NNN/.N')
    if 'radiant' in name:a.stamp(11,10,'..H/.HNH/HNNNH/.HNH/..H')
    return a.tile(),label

# Row radii of neck and body below a two-pixel lid and collar.
BOTTLES=[
 ('round flask',       '111234555543'),
 ('squat flask',       '111123455554'),
 ('phial',             '112233333333'),
 ('bell flask',        '111122334455'),
 ('square bottle',     '113444444444'),
 ('pear flask',        '111223344554'),
 ('carboy',            '112344555554'),
 ('apothecary bottle', '222344444443'),
 ('decanter',          '113443344443'),
 ('faceted flask',     '111234555432'),
 ('tall ampoule',      '111122333332'),
 ('broad vial',        '112344444444'),
 ('bulb flask',        '111134555543'),
 ('cut glass',         '112334555433'),
 ('wide jar',          '223455555554'),
 ('flared vial',       '111122233444'),
]
def potion(name,colors,seed):
    a=Canvas()
    def has(words):return any(w in name for w in words.split())
    large=has('gigantic giant enormous voluminous huge hefty deadweight')
    small=has('miniature tiny small microscopic')
    brew=has('tea herbal mate thyme basil flower blossom rosemary laurel sage nettle mint asparagus dandelion')
    toxic=has('poison venom caustic vitriol carcinogenic dangerous radioactive')
    froth=has('froth foam bubble bubbly fizzy effervesc soapy simmer sizzl gaseous')
    clear=name in ('clear','glassy','colorless','limpid','distilled','aqueous')
    smoky=has('fuming vapor steamy smoky squirting spurt volatile')
    ice=has('freezing ice-cold cooling icy')
    glow=has('spark luminous lumines radiat illumin glowing blind shining starlight glitter')
    spirals=has('swirl flow turbulent paisley warp')
    opaque=has('muddy slimy syrup mud thick viscous goo clotted ketchup greasy yoghurt manky coffee chocolate creamy')
    bottle=14 if large else 10 if small else 3 if toxic else (2 if has('vaccine serum streamlined') else (seed%len(BOTTLES)))
    if len(colors)>2 and bottle in [2,10,15]:bottle=0
    title,outline=BOTTLES[bottle]
    liquid=colors[0];edge,lit=ramp(liquid)
    if has('rainbow iridescen chromatic'):tones=list(dict.fromkeys(colors+list('DCXGWET')))
    else:tones=colors[:]
    # Neck, bevels and a cork, stopper or a metal capsule.
    x=7;y=1 if seed&256 else 0
    if small:y=3
    stopper=seed//16%6
    if smoky or froth:stopper=5
    if clear:stopper=0
    a.stamp(5,y,['.AKKA/.JLLJ','..AA/.AXXA','..XX/.AXHA','.AAAA/.JKLJ','..NN/.APPA','...../..AA'][stopper])
    collar=seed//96%4
    a.stamp(4,y+2,['.AAAAAA/.ANZZPA','.AAAAAA/.AONOOA','AONZZPPA/.AAAAAA','.AXHHXA/.AJKKJA'][collar])
    top=y+4
    if small:outline='11'+'2333333'
    widths=[int(outline[round((len(outline)-1)*j/(14-top))]) for j in range(15-top)]
    if large:widths=[v+1 for v in widths]
    if small:widths=[min(v,3) for v in widths]
    first=max(1,next((i for i,v in enumerate(widths) if v>=3),3))
    surface=max(first,min(len(widths)-5,first+((seed>>10)%3)))
    if opaque or froth or large:surface=first
    if len(tones)>1:surface=min(surface,len(widths)-6)
    regions=[]
    for i,w in enumerate(widths):
        yy=top+i;left=x-w;right=x+1+w
        a.box(left,yy,2*w+2,1,'A')
        for xx in range(left+1,right):
            if i<surface:
                col='Z' if xx==left+1 else ('R' if xx==right-1 else 'P')
                if clear and xx>left+1:col='M'
            else:
                j=i-surface;h=len(widths)-surface
                if len(tones)>1 and (seed&128 or len(tones)>2 or 'layered' in name):
                    col=tones[j*len(tones)//h]
                elif len(tones)>1:
                    col=tones[min(len(tones)-1,(xx-left-1)*len(tones)//(2*w))]
                else:col=liquid
                if name=='rainbow':col=tones[(xx-left-1)*len(tones)//(2*w)]
                if clear and (xx+yy)%4<2:col='M'
                if spirals and (xx+i)%5==0:col=lit
                if ('mottl' in name or 'camo' in name or 'cloudy' in name) and (xx//3+i//2)%3==0:col=edge if name!='camo' else 'F'
                if ('polka' in name or 'dapple' in name or 'fleck' in name) and xx%3==yy%3==1:col='N'
                if 'plaid' in name and (xx%4==0 or yy%4==0):col=lit
                if xx==right-1 and len(tones)==1:col=edge
                if j==0 and (xx-left)%4!=0 and len(tones)==1:col=lit
                if xx==left+1 and 0<j<3:col='N'
                regions.append((xx,yy))
            a.dot(xx,yy,col)
        if i and w>widths[i-1]:
            a.dot(left+1,yy,'Z')
            a.dot(right-1,yy,'P')
    w=widths[-1]
    a.box(x-w+1,15,2*w,1,'A')
    if froth:
        a.stamp(2,0,'..N/.N.N/.PN/..../.N')
        a.stamp(10,2,'..P/..../.N.N/..N')
        a.stamp(5,top+surface-1,'.N..Z/ZNZNZ')
    elif smoky:
        a.stamp(10,0,'..Q/.Q/..QQ/....P/...P')
        a.stamp(2,1,'PP/..P/.Q')
    elif ice:a.stamp(0,1,'N.N.N/.NNN/NNNNN/.NNN/N.N.N')
    elif glow:
        a.stamp(1,2,'.N/NNN/.N');a.stamp(11,0,'..H/.HNH/..H')
    elif brew:a.stamp(10,3,'...G/..GGF/.FGF/FF')
    elif toxic:a.stamp(6,9,'OOOO/OAAO/.OO/.AA')
    elif 'flamma' in name or 'burning' in name:a.stamp(11,0,'..D/.DC/DCCH/DHHD/.CD')
    elif name.startswith('blood') or 'clotted' in name:a.stamp(12,3,'.Y/.D/DDY/.Y')
    # Stopper cords and identification seals. Keep the glass unobstructed.
    if not (froth or glow or brew or ice or smoky or small) and seed%5==0:
        a.stamp(10,top,'K.J/.KJ/..J/..X')
    if len(tones)==1 and not (froth or toxic or clear) and len(regions)>34 and (seed>>14)%3==0:
        seal=['.XX/XKX/.K','OXO/OKO/OOO','..H/.HX/.X'][seed//81%3]
        a.stamp(6,11,seal)
    return a.tile(),title

# The tip, grip, profile and surface finish are selected separately.
WOOD='oak|timber|wood|elm|pine|willow|walnut|hickory|pine|cedar|spruce|mahogany|teak|acacia|ash|cherry|birch|hawthorn|bamboo|alder|driftwood|balsa|locust|banyan|cypress|poplar|palm|maple|beech|chestnut|rowan|sycamore|laurel|spruce|linden|tamarack|larch|fir|aspen|sequoia|holly|butternut|mistletoe|hemlock|wormwood|lignine|rosewood|ebony|pecan'
# Each setting sits over the end of the rod. Numbers are the gem hue, its
# facets, and the metal rim. White always marks the reflection in the stone.
TIPS={
 'orb':('orb|round|circular|sphere|domed|lens|pebble|knob|bulging|uncovered',
        '..AAA./.AN31A/AN311A/A3112A/.4124A/..44A.'),
 'jewel':('jewel|gem|crystal|faceted|quartz|diamond|wrapped',
          '...AA./..AN3A/.AN31A/A3112A/.412A./..4A..'),
 'star':('star|stellar|celestial|sunny|shining|gleaming|charged|glitter',
         '...H../..4N4./4HN3H4/.H314./.414H./.H..4.'),
 'ring':('vajra ring|holed|toroi|hollow|cyclic|perforat|coiled',
         '..AAA./.AN31A/A3MM1A/A1MM2A/.4124A/..44A.'),
 'fork':('fork|fourk|prong|split|splinter|bristl',
         'A..N../43.NH./43N31./4431.4/.44444/..AA..'),
 'leaf':('leaf|stem|living|ivy|leek|sprout|barked|holly',
         '...GGA/.GGNGF/FGNGGF/FNGGF./.4FF../..4...'),
 'flower':('bloom|flower|blossom',
           '..U.U./.UUNUU/.UNHXU/.UHXIU/.IUUI./..4...'),
 'flame':('flam|burning|blaz|volcanic|lavated|phoenix',
          '....C./..D.C./.DCDC./.CHHCC/.4NHD./..4D..'),
 'chime':('bell|ringing|acoustic',
          '...XA./..XHA./.XHXKA/.XHXKA/XHHXXK/..KA..'),
 'hook':('hook|curled|curling',
         '..AAA./.AN31A/A3..12/A1.A12/.4..A./..4...'),
 'hex':('hexagonal|octagonal|octogonal|dodecagonal|chisel',
        '..AAA./.AN31A/A3311A/A1112A/.4122A/..44A.'),
 'prism':('cubic|cube|quadratic|tetragonal|flathead|electronic|block|square',
          '.AAAAA/.AN33A/.A311A/.A112A/.4222A/..4AAA'),
 'wedge':('wedge|trigonal|pentagonal|taper|angular|pyramid|pointed|arrow|dart|blade|sharp|spik|thorn|barb',
          '....A./...ANA/..A31A/.A311A/.4112A/..4AAA'),
 'skull':('skull|bone-carved',
          '..AAA./.ANOOA/AOAAOA/AOAAOA/.4OOA./..4A..'),
 'cross':('crossed|medical|antiseptic',
          '..43../..4N../441N44/431114/..14../..44..'),
 'wing':('wing|feather|flapping|finned',
         '....NN/..NNNO/.NOO.N/.OONN./.4ON../..4...'),
 'sun':('light|flash|glint|glisten|gleam|radiating',
        '..4.4./.4333./43NN34/.3N13./.4314./..4.4.'),
 'cap':('rimmed|ironshod|tipped|capped|tinned|balanced|strengthened',
        '..AAA./.AN31A/.A311A/.4114A/.444A./..A...'),
 'pearl':('pearl|ball|bubble',
          '...AA./..AN3A/.AN31A/.A112A/.442A./..4A..'),
 'kite':('',
         '...A../..ANA./.AN31A/A33112/.4122A/..4AA.'),
}
def wand(name,colors,seed):
    a=Canvas()
    c=colors[0];edge,lit=ramp(c)
    grain=bool(re.search(WOOD,name))
    wide=bool(re.search('stout|clunky|thick|heavy|broad|tower|doublemetal|giant',name))
    slim=bool(re.search('slim|needle|slender|thin|wiry|wire|lightweight',name))
    short=bool(re.search('short|stubby|microscopic|tiny|nanoscale',name))
    long=bool(re.search('elongated|long|giant',name))
    tip=next((key for key,(rule,_) in TIPS.items() if rule and re.search(rule,name)),None)
    if not tip:
        tip=['orb','pearl','jewel','ring','kite','hex','orb','cap','jewel'][seed%9]
    curve=0;style='straight'
    if re.search('curv|bent|flex|pliable|swinging|oblique|skew',name):curve=1;style='curved'
    elif re.search('gnarl|knot|corner|irregular|distort|weathered|deformed|malformed|shattering|tangle|jagged',name):curve=2;style='crooked'
    elif re.search('spiral|serpent|twist|writh|tentacl|coil|undulat|corkscrew|wiggl|windy',name):curve=3;style='twisted'
    elif grain and seed%4==1:curve=2;style='crooked'
    if slim:style='slender'
    elif short:style='short'
    elif wide:style='stout'
    elif long:style='long'
    if name in ('horizontal','vertical'):style=name
    if 'chromatic' in name and len(colors)==1:colors=list(dict.fromkeys(colors+list('DHGWT')))
    striped=bool(re.search('striped|ribbed|etched|carved|segmented|inscribed|measured|bead|bamboo|patterned|grooved|studded|runed|wrapped|bound',name))
    # Leave negative space on either side of a two-pixel shaft. Its grip and
    # socket are short, flush bands, with no transverse guard or long blade.
    trim='XXOXPX'[(seed>>4)%6]
    if trim==c:trim='X' if c!='X' else 'O'
    if len(colors)==2:trim=colors[1]
    stone=colors[-1] if len(colors)>1 else 'WBIUTGBD'[(seed>>12)%8]
    if name=='wrapped':stone='W';trim='X'
    if name=='uncovered':stone='B';trim='X'
    if name in ('monochrome','desaturated','film noir'):stone='Q';trim='O'
    if name in ('gold','gilded','golden'):stone='D'
    if name in ('icy','translucent','glass'):stone='Z'
    if name=='red-striped':trim='O'
    start=3 if short else 0 if long else 1
    end=10 if short else 12
    tx,ty=end-2,12-end
    shifts=[[0]*16,[0,0,0,0,0,1,2,2,2,1,0,0,0],[0,0,0,0,0,-1,-1,0,1,0,0,0,0],[0,0,0,0,0,1,0,-1,0,1,0,0,0]][curve]
    if style=='horizontal':tx,ty=10,4
    if style=='vertical':tx,ty=5,0
    def coord(i,off):
        if style=='horizontal':return i,7+off
        if style=='vertical':return 7+off,15-i
        return i+shifts[i]+off,15-i
    frame='R' if c=='A' else 'A'
    grip='JROJAS'[(seed>>8)%6]
    if grip==c:grip='K' if grain else 'R'
    if name=='wrapped':grip='O'
    if name=='uncovered':grip='S'
    gripend=start+(2 if short else 3)
    for i in range(start,end+1):
        n=i-start
        color=c
        if len(colors)==2:color=colors[(n//2)%2]
        if len(colors)>2:
            # Give each stripe room before the tip overlays the last rows.
            color=colors[0] if n<=3 else colors[min(len(colors)-1,1+(n-4)//2)]
        if i<=gripend and len(colors)<3:
            row=[frame,grip,c,c,frame]
            if n==0:row=[frame,trim,c,frame]
            elif i==gripend:row=[frame,trim,c,trim,frame]
            elif (n+seed)%2 or striped:row=[frame,c,grip,c,frame]
            if name=='wrapped':row=[[frame,'X',c,'X',frame],[frame,c,'R','O',frame],[frame,'O',c,'R',frame],[frame,'X',c,'X',frame]][n]
            if name=='uncovered':row=[[frame,'X',c,'X',frame],[frame,c,'S',c,frame],[frame,'B',c,'S',frame],[frame,'X',c,'X',frame]][n]
        else:
            if slim:row=[frame,color,frame]
            elif wide or len(colors)>=3:row=[frame,lit if len(colors)<3 else color,color,color,frame]
            else:row=[frame,color,color,frame]
            if striped and i%3==1 and len(colors)==1:row[1]=trim
            if 'red-striped' in name and i%3==1:row[1:-1]=['O']*(len(row)-2)
            if name=='wrapped':row[1]=['O',c,'O',c][i%4]
            if grain and i%4==1 and len(row)>3:row[2]=edge
        for j,p in enumerate(row):a.dot(*coord(i,j-1),p)
    for j in (0,1):a.dot(*coord(start-1,j),frame)
    # The glint is part of the setting, with two independent stars outside.
    stamp(a,tx,ty,TIPS[tip][1],stone,trim)
    if 'double-headed' in name or 'double-ended' in name or 'double wedge' in name:
        stamp(a,0,11,'.AAA/A331A/A312A/.A2A/..A',stone,trim)
    if 'cracked' in name or 'broken' in name or 'shattering' in name:
        a.path(frame,6,7,7,8,8,7)
    if 'smoking' in name or 'steam' in name:a.stamp(1,2,'.QP/..Q/.R/.QPP')
    if 'ooz' in name or 'drip' in name or 'melted' in name:stamp(a,9,7,'1..1/2..1/...2/...1',c)
    left=(tx-4,ty+((seed>>16)%3))
    right=(tx+2+((seed>>20)%2),ty+7+((seed>>25)%2))
    if style=='vertical':left,right=(1,3),(11,5)
    if style=='horizontal':left,right=(6,2),(11,11)
    if short:right=(12,10)
    if name in ('wrapped','uncovered'):left,right=(5,1),(12,7)
    a.stamp(*left,'.H/HNH/.H')
    a.stamp(*right,'.N/NNN/.N' if seed&1 else '.Z/ZNZ/.Z')
    return a.tile(),style+' wand · '+tip

def draw(family,label,colors,seed):
    name=label.casefold()
    return {'potion':potion,'gem':gem,'wand':wand}[family](name,list(colors),seed)
