"""A jeweller's bench. Work only from the visible appearance of the item."""
from terrain import Canvas
import re

# Solid contour masks for different gem cuts and pendant stampings.
_CUTS={
 'round':     "..#####../.#######./#########/#########/#########/#########/#########/.#######./..#####..",
 'oval':      "...###.../..#####../.#######./.#######./.#######./.#######./.#######./..#####../...###...",
 'teardrop':  "....#..../...###.../..#####../..#####../.#######./#########/#########/.#######./..#####..",
 'heart':     ".###.###./#########/#########/#########/#########/.#######./..#####../...###.../....#....",
 'crescent':  "...#####./.####..../####...../###....../###....../###....../####...../.####..../...#####.",
 'hexagon':   "..#####../..#####../.#######./.#######./#########/.#######./.#######./..#####../..#####..",
 'octagon':   "...###.../..#####../.#######./#########/#########/#########/.#######./..#####../...###...",
 'decagon':   "...###.../.#######./.#######./#########/#########/#########/.#######./.#######./...###...",
 'triangle':  "....#..../...###.../...###.../..#####../..#####../.#######./.#######./#########/#########",
 'pentagon':  "....#..../...###.../.#######./#########/#########/.#######./.#######./.#######./..#####..",
 'square':    '/'.join(['#########']*9),
 'cube':      "....#..../..#####../#########/#########/#########/#########/#########/..#####../....#....",
 'rectangle': '/'.join(['.#######.']*9),
 'semicircle':("#########/#########/#########/.#######./..#####.."),
 'trapezoid': "..#####../..#####../..#####../.#######./.#######./.#######./#########/#########/#########",
 'rhomboid':  "...######/...######/..######./..######./.######../.######../######.../######...",
 'diamond':   "....#..../...###.../..#####../.#######./#########/.#######./..#####../...###.../....#....",
 'star':      "....#..../...###.../...###.../#########/..#####../..#####../.###.###./.##...##./.#.....#.",
 'cross':     "...###.../...###.../#########/#########/...###.../...###.../...###.../...###.../...###...",
 'scarab':    "...###.../..#####../#.#####.#/.#######./.#######./#########/.#######./#.#####.#/#..###..#",
 'skull':     "..#####../.#######./#########/#########/#########/.#######./..#####../..#####../..#####..",
 'clover':    "...###.../..#####../...###.../##.###.##/#########/##.###.##/...###.../..#####../...###...",
 'infinity':  ".##...##./####.####/#..###..#/#...#...#/#..###..#/####.####/.##...##.",
 'leaf':      "....#####/...######/..#######/.########/.#######./########./#######../#####..../###......",
 'tooth':     ".#######./#########/#########/.#######./..######./...####../...###.../...##..../..#......",
 'torus':     "..#####../.#######./###...###/##.....##/##.....##/##.....##/###...###/.#######./..#####..",
 'rod':       '/'.join(['...###...']*9),
 'key':       "...###.../..##.##../..##.##../...###.../....#..../....##.../....####./....##.../....####.",
 'hammer':    ".#######./#########/#########/.#######./...##..../...##..../...##..../...###.../...###...",
 'tubular':   "..#####../.#######./.#######./.#######./.#######./.#######./.#######./.#######./..#####..",
 'splash':    "....#.#../.#..###../.######.#/#########/..######./.######../#######../..##.###./..#....#.",
 'shield':    "#########/#########/#########/#########/#########/.#######./.#######./..#####../....#....",
 'feline':    "#.......#/##.....##/#########/#########/#########/#########/.#######./..#####..",
 'wings':     "#.......#/###...###/####.####/#########/.#######./..##.##..",
 'ribbon':    ".#.....#./###...###/#########/#########/.##.#.##./...###.../..##.##../.##...##./.#.....#.",
 'question':  "..#####../.#######./.##...##./.....###./...####../...##..../........./...##..../...##....",
 'spoon':     "...###.../..#####../..#####../..#####../...###.../....#..../....#..../....#..../...###...",
 'boot':      "....####./....####./....####./....####./...#####./.#######./########./########./....####.",
 'mitten':    "....###../...#####./...#####./##.#####./########./.#######./..######./...#####./...#####.",
}
_CUTS.update({
 'cat-eye':'....#..../...###.../..#####../.#######./#########/.#######./..#####../...###.../....#....',
 'bird':'....###../...#####./...######/...####../..#####../.######../######.../##..#..../...##....',
 'dog':'..#####../#########/#########/#.#####.#/#.#####.#/..#####../...###.../....#....',
 'turtle':'....##.../#..###..#/.#######./..######./..######./.#######./##..#..##/....#....',
 'racecar':'...###.../..#####../.#######./#########/#########/.##...##.',
 'piston':'#########/#########/.#######./...###.../...###.../...###.../...###.../..#####../..#####..',
 'lipstick':'....##.../...###.../...###.../...###.../..#####../..#####../..#####../..#####../..#####..',
 'cloud':'...###.../..#####../#########/#########/.#######.',
 'castle':'#...#...#/#..###..#/#########/...###.../...###.../...###.../..#####../..#####../.#######.',
 'pan':'..####.../.######../#########/#########/.######../..####...',
 'antique':'..#####../.#######./#########/##..#..##/##.....##/##..#..##/#########/.#######./..#####..',
 'gear':'...###.../.#.###.#./#########/###...###/###...###/###...###/#########/.#.###.#./...###...',
 'drumstick':'.....###./....#####/...######/...######/...#####./..###..../#.##...../###....../.#.......',
 'bull':'#.......#/#..###..#/#########/..#####../..#####../...###.../..#####../...###...',
 'pencil':'....#..../...###.../...###.../...###.../...###.../...###.../...###.../...###.../...###...',
 'mushroom':'...###.../..#####../.#######./#########/#########/...###.../...###.../..#####..',
 'rune':'...###.../..#####../..##..##./..##.##../..####.../..##.##../..##..##./..##...##',
 'rooftop':'....#..../...###.../..#####../.#######./#########/.#######./.##...##./.##...##.',
 'lock':'...###.../..##.##../..##.##../.#######./.#######./.#######./.#######./.#######.',
 'trident':'#..###..#/#..###..#/#..###..#/#########/.#######./...###.../...###.../...###.../...###...',
})
_CODES=[
 ('dog','dog'),('bird','crow bird'),('turtle','turtle'),('racecar','racecar'),('piston','piston'),('lipstick','lipstick'),
 ('cloud','cloud'),('castle','prince'),('pan','pan'),('gear','clockwork mech-tech'),('drumstick','drumstick'),
 ('bull','cow'),('pencil','pencil'),('mushroom','fungoid'),('rune','cabbalist sigil-engraved occult'),
 ('rooftop','rooftop'),('lock','hidden super-secret'),('cat-eye','vesica'),('trident','thorny'),

 ('crescent','lunate crescent red-moon moony'),('star','star star-shaped starstone pentacle pentagrammatic'),
 ('square','square boxy tetragonal plaque dice'),('triangle','triangular three-corner deltoid pyramidal tetrahedral tetraedrical conical'),
 ('cube','cube cubic cubical cuboid'),('octagon','octagonal octahedral'),('hexagon','hexagonal'),('decagon','decagonal icosahedral dodecahedral icosaedrical'),
 ('torus','toroidal torus wheel looped'),('infinity','mobius'),('trapezoid','trapezoid'),('diamond','diamond rhombic rhomboedric'),
 ('rhomboid','parallelogrammatical'),('round','convex concave spherical circular disc ball disk rounded medal clockwork'),
 ('rectangle','rectangular oblong straightangular cartouche'),('heart','heart'),('leaf','leaf vine grass'),
 ('teardrop','teardrop drop tree-tear'),('cross','christian cross'),('oval','oval elliptic'),('scarab','scarab egyptian'),
 ('semicircle','semicircular hemispherical'),('clover','cloverleaf'),('skull','cranium skull-shaped'),
 ('tubular','tube cylindrical cylinder vialism'),('splash','splatted splashed'),('rod','linear stick line pencil lipstick spindly'),
 ('spoon','spoony'),('hammer','hammer'),('feline','cat'),('ribbon','ribbon'),('mitten','mitten'),('boot','bootstrapped')
]
_GLYPHS=[
 '.#./###/.#.','###/#.#/###','.#./#.#/.#.','#.#/.#./#.#','..#/##./#..',
 '#.#/#.#/.#.','###/.#./###','##./.##/##.','###/#../###','#../##./###',
 '##./#.#/.##','###/..#/.#.','..#/.#./###','#.#/###/#.#','#.#/###/.#.',
 '.../###/...','..#/###/#..','##./..#/##.','###/.#./.#.','.../.#./...'
]

def _icon(a,x,y,pattern,ink):
 for j,line in enumerate(pattern.split('/')):
  for i,c in enumerate(line):
   if c=='#':a.dot(x+i,y+j,ink)

def _scheme(colors):
 main=colors[0]
 shadow='R' if main in 'QPOWZNXLHUC' else 'A'
 gleam='N' if main not in 'NOZ' else 'O' if main!='O' else 'Z'
 edge='A' if main not in 'ARSY' else 'Q'
 return main,shadow,gleam,edge

def _plate(a,shape,x,y,colors,seed,size):
 # Integer nearest-neighbour reduction preserves corners of the stone.
 arr=_CUTS[shape].split('/')
 rows=max(1,round(len(arr)*size/9))
 mask={(x+i,y+j) for j in range(rows) for i in range(size)
       if arr[min(len(arr)-1,int((j+.5)*len(arr)/rows))][min(8,int((i+.5)*9/size))]=='#'}
 main,shadow,gleam,edge=_scheme(colors)
 for i,j in mask:
  for p,q in ((-1,0),(1,0),(0,1),(0,-1)):
   if (i+p,j+q) not in mask:a.dot(i+p,j+q,edge)
 for i,j in mask:
  px,py=i-x,j-y
  paint=colors[min(len(colors)-1,px*len(colors)//size)]
  if (i,j-1) not in mask and (px+py)%4!=1:paint=gleam
  elif ((i+1,j) not in mask or (i,j+1) not in mask) and px>0:paint=shadow
  elif (i-1,j) not in mask and py<size//2:paint=gleam
  a.dot(i,j,paint)
 if shape in ('key','infinity','question','pencil','rune') or size<6:
  for i,j in mask:
   if (i+j)%7 or size<6:a.dot(i,j,main)
 if size>=8:
  if shape=='skull':a.stamp(x+1,y+3,'AA...AA/AA...AA/...A.../......./..A.A')
  elif shape in ('dog','bull'):
   a.stamp(x+3,y+3,'A.A/.../.A.')
  elif shape=='bird':a.dot(x+5,y+1,'A')
  elif shape=='pencil':a.box(x+3,y+7,3,2,'U');a.dot(x+4,y,'A')
  elif shape=='turtle':a.stamp(x+3,y+2,'.Q./Q.Q/.Q.')
  elif shape=='racecar':a.stamp(x+1,y+4,'AA...AA/AA...AA')
  elif shape=='mushroom':a.stamp(x+1,y+2,'N..N..N/...O.../...O.../...O...')
  elif shape=='lock':a.stamp(x+3,y+4,'.A./AAA/.A.')
  elif shape=='cube':a.path(shadow,x,y+2,x+4,y+4,x+8,y+2);a.box(x+4,y+4,1,5,shadow)
  elif shape=='scarab':a.path(shadow,x+4,y+3,x+4,y+7);a.box(x+1,y+3,7,1,shadow)
  elif shape=='feline':a.stamp(x+2,y+4,'A...A/..U../.A.A.')
  elif shape=='leaf':a.path(gleam,x+1,y+7,x+6,y+2)
  elif shape=='tubular':a.box(x+2,y+1,5,1,shadow);a.box(x+2,y+2,1,5,gleam)
  elif shape=='tooth':a.box(x+2,y+1,5,1,gleam)
  elif shape in ('shield','oval','round','rectangle','square','decagon','octagon','hexagon','pentagon'):
   ink='X' if main in 'ARSY' else shadow if seed&1 else gleam
   _icon(a,x+3,y+3,_GLYPHS[(seed>>15)%len(_GLYPHS)],ink)
 return mask

def _pendant(label,colors,s):
 a=Canvas()
 medium=('R','A','J','K','P')[(s>>5)%5]
 shine=('X','N','O','Q','Z')[(s>>5)%5]
 for x in range(6):
  y=(x*int(3+(s>>14)%3))//5
  for i in (1+x,14-x):
   a.dot(i,y+1,medium);a.dot(i,y,shine if x%2==0 else medium)
   if 'chain' in label:a.dot(i,y+2,'X')
   elif x and (s>>(x+25))&1:a.dot(i,y+2,medium if s&2 else shine)
 a.box(6,3,4,2,'R');a.box(7,3,2,2,'X')
 shape=next((key for key,names in _CODES if label in names.split()),'')
 for word,form in [('tooth','tooth'),('tusk','tooth'),('crescent','crescent'),('moon','crescent'),('key of','key'),('white wings','wings'),('teardrop','teardrop'),('infinite loop','infinity'),('pentagon','pentagon'),('conical','triangle'),('pointed','diamond'),('shell','shield'),('teeth','tooth'),('dragon scale','shield'),('test tube','tubular'),('amulet of yendor','octagon'),('sunburst','star'),('spiked','star'),('star-shaped','star'),('question mark','question')]:
  if word in label:shape=form;break
 if label=='chicken drumstick':shape='drumstick'
 if label=='cloud seven':shape='cloud'
 if label=='cuddly':shape='heart'
 if label=='nuclear':shape='round'
 if label=='vesica piscis':shape='cat-eye'
 if not shape:shape=('oval','shield','hexagon','round','square','diamond','pentagon','teardrop','octagon','decagon')[s%10]
 size=5 if label in ('miniature','tiny','baby ring','nano') else 11 if label in ('extra heavy','huge gold chain','titanic','wide conical') else 9
 x=(16-size)//2+int(size==9 and s&1);y=5 if size<=9 else 4
 if size==5:a.box(x+2,4,1,3,shine);y=6
 _plate(a,shape,x,y,colors,s,size)
 if label=='pyramidal' or 'tetra' in label:a.path(_scheme(colors)[1],x+4,y+1,x+6,y+8)
 if label in ('positively charged','negatively charged','neutrally charged','dice'):
  pat={'positively charged':'.#./###/.#.','negatively charged':'.../###/...','neutrally charged':'###/#.#/###','dice':'#../.#./..#'}[label]
  a.box(x+2,y+2,5,5,colors[0]);_icon(a,x+3,y+3,pat,'A' if colors[0]!='A' else 'N')
 if label in ('nuclear','contamination','irradiated'):
  a.box(x+2,y+2,5,5,colors[0])
  _icon(a,x+2,y+2,'##.##/.#.#./..#../.###./.###.','A' if colors[0]!='A' else 'H')
 if label=='convex':a.stamp(x+1,y+1,'.NNN/N/N')
 if label=='concave':a.stamp(x+1,y+1,'.AAA/A/A')
 if label in ('spiked','thorny','spined','radiant','radiating','sunburst','glaring','sparkling','prismatic','serrated','splintering'):
  _icon(a,0,5,'.#./###/.#.','H');_icon(a,13,9,'.#./###/.#.','N')
 if 'crack' in label or 'shattering' in label:a.path('A',x+5,y+1,x+3,y+4,x+5,y+4,x+3,y+7)
 return a,'Chain with '+shape+' pendant'

def _ring(label,colors,s):
 a=Canvas()
 main,shadow,gleam,edge=_scheme(colors)
 simple=label in ('plain','marriage','wedding','promise','wire','thin','fragile','very light','one','everyday','common','rubber','wire','nano','cheap','shiny','weightless')
 double=label in ('double','dual','connected','intertwined')
 bulky=label in ('bulbous','rock solid','heavy','weighty','stout','indestructible','thick','grindstone')
 r=6 if bulky or double else 4 if label=='nano' else 5+(s%2)
 v=min(5,r) if not simple else r
 thick=1 if label in ('thin','wire','weightless','fragile','very light') else 3 if bulky else 2
 cx=7+(s>>6&1);cy=8 if simple else 9
 def band(x,y,hue):
  mask={}
  for i in range(16):
   for j in range(16):
    dx,dy=i-x,j-y
    if (dx/(r+.3))**2+(dy/(v+.3))**2>1 or (dx/(r+.3-thick))**2+(dy/(v+.3-thick))**2<=1:continue
    mask[i,j]=colors[min(len(colors)-1,(dy+v)*len(colors)//(2*v+1))] if hue==main else hue
  for i,j in mask:
   for u,t in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
    if (u,t) not in mask:a.dot(u,t,edge)
  for (i,j),h in mask.items():
   if i<x and j<y and ((i-1,j) not in mask or (i,j-1) not in mask):h=gleam
   if i>x and j>y and (i,j+1) not in mask:h=shadow
   if label in ('twisted','braided','ridged','anfractuous','mesh','weaved','milled','tinsel','runed','golden runed','woven') and (i+j*2)%5==0:h=gleam
   a.dot(i,j,h)
 if double:band(cx-1,cy-3,colors[-1])
 band(cx,cy,main)
 if simple or double:
  if label=='intertwined':
   a.path(gleam,cx-r,cy-4,cx-r+1,cy-1,cx-r,cy+2)
   a.path(gleam,cx+r-1,cy-5,cx+r,cy-2,cx+r-1,cy+2)
  if label=='shiny':
   _icon(a,12,0,'.#./###/.#.','N')
  if label in ('marriage','one','common','dual','promise','very light','fragile','connected'):a.stamp(cx+1,cy+v-2,'N..N/.XX.')
  if label in ('cheap','wire','weightless','everyday','dual'):a.stamp(cx-3,cy-v,'.Q/QA')
  return a,('Double' if double else 'Thin' if thick==1 else 'Plain')+' band'
 gems=('diamond','round','octagon','square','oval','teardrop','hexagon','shield')
 shape=gems[(s>>10)%len(gems)]
 if 'pearl' in label:shape='round'
 elif 'signet' in label or label in ('cameo','intaglio','embossed'):shape='square'
 elif 'scarab' in label:shape='scarab'
 elif 'serpent' in label:shape='shield'
 elif label in ('romantic','feminine'):shape='heart'
 elif 'star' in label:shape='star'
 elif 'eye' in label:shape='oval'
 elif label=='engagement' or label=='diamond':shape='diamond'
 elif 'moon' in label:shape='crescent'
 elif label in ('spiky','spikard','shard','sharp-edged','cut'):shape='triangle'
 radius=3 if s&8 or 'signet' in label else 2
 dx=0 if radius==3 else (s>>22)%3-1
 x=cx-radius+dx;y=1+((s>>4)&1) if radius==2 else (s>>4)&1
 if main in 'CQXPHU' or label in ('silver','gold','bronze','brass','mithril','platinum','steel','copper','titanium','iron'):
  a.box(x-1,4,2*radius+3,2,shadow)
 _plate(a,shape,x,y,colors,s,2*radius+1)
 if shape in ('round','octagon','hexagon','oval','square','shield'):
  _icon(a,x+radius-1,y+radius-1,_GLYPHS[(s>>18)%len(_GLYPHS)],'R' if main not in 'ARSY' else 'N')
 if not simple:
  # Grooved or plain shoulders on either side of the setting.
  for j in (-1,1):
   for k in range(2):
    if s>>(31+k+j*2)&1:
     a.dot(cx+j*(r-1),cy+k-1,gleam)
     a.dot(cx+j*r,cy+k,shadow if (s&2) else edge)
 if 'eye' in label:a.box(x+radius,y+1,1,2*radius-1,'A')
 if 'serpent' in label:a.stamp(x+radius-1,y+2,'D.D/.../.J./.D./D.D')
 if 'signet' in label:a.stamp(x+2,y+2,'AAA/A.A/AAA' if main!='A' else 'XXX/X.X/XXX')
 if label in ('sparkling','dazzling','shining','glittery','gleamy','light-catching','shiny','celestial'):
  _icon(a,13,1,'.#./###/.#.','N')
 if 'thorn' in label or 'branch' in label or 'fork' in label:
  a.stamp(1,1,'F.F/.F./.F./..F/..F')
 return a,'Band with '+shape+' setting'

_CHIPS=[
 ('storm lightning thunder electro electrical shock power spark crackling volt energy arcing urgent','.##../.##../#####/..##./..#..','bolt'),
 ('snow glacial ice cold frost hibernal cooled frigid','#.#.#/.###./#####/.###./#.#.#','snowflake'),
 ('clock time delayed waiting','.###./#.#.#/#.###/#...#/.###.','clock'),
 ('atomic radiation nuclear toxic illness infectious decay fallout','##.##/.#.#./..#../.###./.###.','trefoil'),
 ('weather cloud fog stormy overcast rainy atmosphere mist','.###./#####/...../.#.#./#.#..','cloud'),
 ('star astro sky sacred saintly holy prayer luck celestial stellar','..#../..#../#####/.###./#...#','star'),
 ('moon dark gloam night','..##./.##../##.../.##../..##.','moon'),
 ('death cemetery dead skull ghost pestilent','.###./#####/#.#.#/.###./.#.#.','skull'),
 ('audio tone silent voice sound shouting screaming calling singing','..#../.##.#/###.#/.##.#/..#..','voice'),
 ('heat heated fire flame torch burning ember volcanic hot infernal','..#../.#.#./.###./#####/.###.','flame'),
 ('field jungle tree gardening grass green life garden','...##/..###/.###./.##../#....','leaf'),
 ('mountain cave terrain hill rocky cliff','..#../.###./.###./##.##/#...#','peak'),
 ('cross health healing saintly','..#../..#../#####/..#../..#..','cross'),
 ('infinite unlimited perpetual','...../.#.#./#.#.#/.#.#./.....','loop'),
 ('vision look eye seen','...../.###./#.#.#/.###./.....','eye'),
 ('bug crash error lost warning lag out','..#../..#../..#../...../..#..','alert')
]

def _chip(label,colors,s):
 a=Canvas()
 main,shade,lit,edge=_scheme(colors)
 size=7 if label in ('compact','thin','diminutive','pygmoid') else 11 if label in ('dense','thick','fortified','elephantine','burly','giant','bloated') else 9
 x=(16-size)//2+(s&1);y=(16-size)//2+((s>>1)&1)
 k=size//2
 shape=('square','octagon','round','hexagon','cube','decagon','shield')[(s>>3)%7]
 if 'eight-sided' in label:shape='octagon'
 if label in ('hex','hexing'):shape='hexagon'
 if label in ('thin','folded','towering'):shape='rectangle'
 # Chip package with pins and solder traces.
 for side in range(4):
  pins=2+((s>>(7+side*2))&3)
  for i in range(pins):
   t=round(i*(size-3)/(pins-1))+1
   l=2+((s>>(18+side*5+i))&1)
   for n in range(l+4):
    u,v=[(x+t,y-l+n),(x+size-1+l-n,y+t),(x+t,y+size-1+l-n),(x-l+n,y+t)][side]
    a.dot(u,v,'X' if n==0 else 'O' if n==1 else 'R')
 _plate(a,shape,x,y,colors,s,size)
 ink=colors[1] if len(colors)>1 else ('N' if main in 'ARSVDJEYKF' else 'A')
 icon=next(((gly,motif) for terms,gly,motif in _CHIPS if any(w in label.split() for w in terms.split())),None)
 if icon is None:
  n=(s>>32)%len(_GLYPHS)
  core=_GLYPHS[n].split('/')
  row=('..##.','.###.','...#.','.#..#')[(s>>24)&3]
  gly='/'.join([row]+['.'+r+'.' for r in core]+[row[::-1]])
  motif='circuit'
 else:gly,motif=icon
 a.box(x+k-2,y+k-2,5,5,main)
 _icon(a,x+k-2,y+k-2,gly,ink)
 return a,shape.capitalize()+' implant with '+motif

def draw(family,label,colors,seed):
 label=label.lower().strip()
 a,shape={'implant':_chip,'ring':_ring,'amulet':_pendant}[family](label,colors,seed)
 # Lay a striped enamel inlay across multicolor charms.
 if len(colors)>2:
  pts=sorted((i for i,c in enumerate(a.p) if c!='M' and (c in colors or c not in 'ARNQ')),key=lambda i:(i%16+i//16,i%16))
  if len(pts)<len(colors)*5+5:pts=sorted((i for i,c in enumerate(a.p) if c!='M'),key=lambda i:(i%16+i//16,i%16))
  for k,i in enumerate(pts):
   a.p[i]=colors[max(0,(k-6)*len(colors)//(len(pts)-6))]
 return a.tile(),shape
