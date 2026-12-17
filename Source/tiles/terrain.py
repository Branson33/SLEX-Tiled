"""Original 16 by 16 SLEX environment art. Raster commands use the Classic Tiles palette."""
from math import sin,cos,pi
class Canvas:
 def __init__(self,base='M'):self.p=[base]*256
 def dot(self,x,y,c):
  if 0<=x<16 and 0<=y<16:self.p[y*16+x]=c
 def box(self,x,y,w,h,c):
  for j in range(y,y+h):
   for i in range(x,x+w):self.dot(i,j,c)
 def path(self,c,*a):
  for x,y,u,v in zip(a[::2],a[1::2],a[2::2],a[3::2]):
   n=max(1,abs(x-u),abs(y-v))
   for i in range(n+1):self.dot(round(x+(u-x)*i/n),round(y+(v-y)*i/n),c)
 def stamp(self,x,y,s):
  for j,r in enumerate(s.split('/')):
   for i,c in enumerate(r):
    if c!='.':self.dot(x+i,y+j,c)
 def tile(self):return ''.join(self.p)
def terrain():
 out={}
 def begin(name,c='M'):
  nonlocal a
  a=Canvas(c);out['S_'+name]=a;return a
 def ripple(c,off=0):
  for y in range(2,16,5):
   for x in range(-6+(off+y)%6,16,9):a.path(c,x,y,x+2,y-1,x+4,y,x+6,y)
 def fleck(c,k):
  for x,y in [(2,3),(11,7),(6,13),(3,9),(13,1),(8,5),(15,12),(1,14),(7,0),(10,11),(5,6),(12,4)][:k]:a.dot(x,y,c)
 def block(x,y,w,h,c,light):
  a.box(x,y,w,h,c);a.path(light,x,y+h-2,x,y,x+w-1,y)
 def cloud(x,y):a.stamp(x,y,'....NNN/..NNNNNOP/.NOPPPPPPOO/NNPPPPPPPPOP/OPPOOOOOOOP/.PPPPPPPPP')
 a=None
 for name in ['rockwall','dungwall','gravewall','tunnelwall']:
  a=begin(name,'A')
  if name=='dungwall':
   for x,y in [(1,1),(10,0),(5,6),(-3,8),(12,10),(4,14)]:
    a.stamp(x,y,'..PPPP/.PMMMMJ/PMMMMMJJ/MMMMMJJA/.MMJJJA/..JJAA')
  elif name=='rockwall':
   for x,y in [(-2,-1),(7,-2),(12,3),(2,5),(-4,10),(8,11)]:
    a.stamp(x,y,'..OOOO/OKKKKKK/KKKJJJJJ/KJJJJJJA/.JJJJAA')
  else:
   for j in range(4):
    for i in range(-4*(j%2),16,8):block(i,4*j,7,3,'J','K')
   if name=='gravewall':
    a.stamp(3,2,'..AAAAAA/.AHHHHHHA/AHOOOOOOHA/AHOAAOAAHA/AHOAAOAAHA/.AHOAAOHA/..AHHHHA/..AHAHA/..AAAAA')
    a.box(1,13,14,1,'H')
   else:a.stamp(1,3,'....OOOOOO/...OKKKKKKO/..OKAAAAAAKO/.OKAAAAAAAAKO/OKAAAAAAAAAAKO/OKAAAAAAAAAAKO/OKAAAAAAAAAAKO/KKAAAAAAAAAAKK/KKAAAAAAAAAAKK/KKAAAAJJAAAAKK/KKAAJJKKJJAAKK/KKJJKKJJKKJJKK/KKKKJJKKJJKKKK')
 a=begin('farmland','J')
 for x in (0,5,10,15):
  a.box(x,0,1,16,'K')
  for y in (1,8):a.stamp(x,y,'...G/G.GF/.FF/..F')
 a=begin('mountain')
 a.stamp(0,1,'.......A/......ANA/.....ANNPA/....ANNNPPA/...ANNONPNPA/..ANOPNMMPPA/..AOOMMPMMMA/.AOPMMAMMMPMA/.APMMAMPMMPMAA/APMMAMPMMMAMMMA/AMMAMPMMMAAMMMA/AAAAAAAAAAAAAAAA')
 a=begin('watertunnel','A')
 a.stamp(0,1,'.....PPPPPP/...PPOMMMMOOP/..POMAAAAAAMOP/.POMAAAAAAAAMOP/POMAAAAAAAAAAMOP/PMAAAAAAAAAAAAMP/PMAAAAAAAAAAAAMP/PMAAEEEEEEEEAAMP/PMEEEBBBBBBEEEMP')
 a.box(0,10,16,6,'E')
 for y in (10,13):a.path('B',0,y,4,y+1,9,y,15,y+1)
 a.box(6,11,4,1,'N');a.box(1,14,3,1,'P')
 a=begin('crystalwater','B');ripple('P')
 for x,y in [(1,7),(6,1),(10,6)]:a.stamp(x,y,'..N/.NNO/NNOOP/NNOOP/NOOPP/NOPPP/.OPP/..P')
 a=begin('moorland','F');ripple('M',2)
 for x,y in [(0,0),(8,4),(2,9)]:a.stamp(x,y,'..K.H/..K.K/G.J.JG/.GJGJG/..FJF/.MMMAA')
 a=begin('urinelake','K');ripple('H',3)
 for x,y in [(3,2),(11,6),(6,12)]:a.stamp(x,y,'.O/ONH/.H')
 a=begin('styxriver','A')
 for x,y in [(0,0),(6,6),(-3,11)]:a.stamp(x,y,'..FFGGGGFFFF/.FGGFFFFFFGG/GGF..FFFF..F/FF..FGGGF/..FGGFF')
 a.stamp(5,3,'.GGGGG/GNNNNNG/GNAANAG/GNANANG/.GNNNG/..G.G')
 a=begin('sand','L');fleck('K',10);a.stamp(0,7,'...KKK/.OO...KK/ON....../........')
 a.box(10,13,4,1,'O')
 a=begin('shiftingsand','L');a.stamp(0,0,'.......KKKK/....KKK....KKK/..KK..........K/.K....KKKKK/K...KKJJJJJKK/...KJJKKKKKJJK/..KJK..JJJ.KJK/.KJK..JAAAJ.JK/.KJK.JAAAJJ.KJK/..KJJ.JJJ.KKJJ/...KJJKKKKJJK..K/...KKJJJJJJK..K/.K...KKKKKK..K/..KK.......KK/....KKKKKKK')
 for name in ('well','poisonedwell'):
  a=begin(name)
  a.stamp(1,0,'.....KKKK/..KKKLLLLKKK/.KLLLLLLLLLLK/KKKKKKKKKKKKKK/.JAAAAAHAAAAJ/.J....JH....J/.J....J.....J/.JOOOOOOOOOOJ/OPAAAAAAAAAAPP/OPMBBBBBBBBMPP/APPOOOOOOOOPPA/.AMMPMMPMMPMA/.APPPPPPPPPPA/..AMMPMMPMMA/...AAAAAAAA')
  if name=='poisonedwell':a.stamp(4,3,'...G/..G.G/.G..F.G/..F.GG/.GGFFFG/FGGFGFGG/GFFGFFFG/.G...G/...G')
 for name in ('wagon','burningwagon'):
  a=begin(name)
  a.stamp(0,4,'.AAAAAAAAAAAAAA/.KLLLLKLLLLKLLA/.JKKKKJKKKKJKKA/.JLLLLJLLLLJLLA/.JKKKKJKKKKJKKA/AAAAAAAAAAAAAAAA')
  for x in (1,9):a.stamp(x,9,'.AAAA./AOKKOA/AKAAKA/AKAAKA/AOKKOA/.AAAA')
  if name=='burningwagon':a.stamp(2,0,'...D.....C/..DC..D..CC/.DC..DC.CCD/.DCC.DCCCHD/DCCHCCHCHHD/DCHHCHHHHCD/.CHNHHNHCD/.DCHHHHCD/..DCCC.D')
 a=begin('woodentable');a.stamp(0,3,'..AAAAAAAAAAAA/.AKLLLLLLLLLKA/AKKKKKJKKKKKKKA/ALLLLLLLLLLLLLA/AKKKJKKKKKKJKKKA/AJJJJJJJJJJJJJJA/.AAAAAAAAAAAAAA/.KJ.KJ....KJ.KJ/.KJ.AA....AA.KJ/.KJ..........KJ/.AA..........AA')
 a=begin('strawmattress');a.stamp(1,3,'....HHHHHHHHH/...HLLLOOOOOHK/..HLLLOOOOOHKK/..KHHHHHHHHHKA/.HKHKHHKHHHHKA/.HHHHKHHHKHKAA/KHKHHKHHHHHKA/HHHHHHHHHHHKA/KJKKJKKJKKKA/.JAAJAAJAAA')
 a=begin('snow','O');fleck('N',12)
 for x,y in ((1,2),(9,9)):a.stamp(x,y,'..N/B.N.B/.NNN/NNNNN/.NNN/B.N.B/..N')
 a=begin('ash','M');fleck('A',12);a.stamp(2,5,'........D/..P...ACA/.PPP.AAAA/PPPMMPPMMMA/AMAADAMMMAAA/..ACA....D')
 a=begin('pavedfloor','M')
 a.stamp(0,0,'..OOOOOO...G.OOO/.OPPPPPPP...OPPP/OPPPPPPPPP.OPPPP/OPPPPPPPPP..OPPP/.PPPPPPPP.F..PPP/..PPPPPP...G..PP/G.......OOOOO.../..OOOO.OPPPPPP../.OPPP.OPPPPPPPPO/OPPPP.OPPPPPPPPP/OPPPP..OPPPPPPPP/OPPPPF..PPPPPPPP/.PPP..G..PPPPPP./..P.OOOO..PPPP../...OPPPPP...G..O/..OPPPPPPP....OP')
 a=begin('highway','A')
 for x in (1,14):a.box(x,0,1,16,'O')
 for y in (0,8):a.box(7,y,2,5,'H')
 a=begin('grassland','F')
 for x,y in [(1,1),(9,5),(4,10),(12,0),(0,12)]:a.stamp(x,y,'..G/G.G.G/.GFG/..F')
 a=begin('nethermist','A')
 for x,y in [(-2,1),(3,6),(-1,11)]:a.stamp(x,y,'..III......E/.IEEEI..EII/I.E..IEEIE/E..II.II...E/..EE....EEE')
 a=begin('stalactite','A')
 a.stamp(0,0,'KKKKKKKKKKKKKKKK/JOOKJLOKKJJOLKKJ/.LOJ.LOJK..OKKJ./.LOJ.LOKJ..OKJ/..KJ.LOKJ..OKJ/..K..LOKJ..OJ/..J...LKJ..KJ/......LKJ...J/......LKJ/......LK/.......K/.......J/.......B/.......N')
 a=begin('cryptfloor','A')
 for y in (0,8):
  for x in (0,8):block(x,y,7,7,'M','P')
 a.stamp(4,2,'..EEE/..EBE/EEEEEEE/EBBBBEE/EEEEEEE/..EBE/..EBE/..EBE/..EEE')
 a=begin('bubbles')
 for x,y in ((1,6),(8,0),(10,10)):a.stamp(x,y,'..PPN/.N...P/PN....B/P.....B/B.....B/.B...P/..BBB')
 a=begin('raincloud');cloud(1,1)
 for x,y in [(4,8),(10,9),(14,8),(7,12),(2,12),(12,13)]:a.path('B',x,y,x-2,y+2);a.dot(x,y,'N')
 a=begin('pentagram','M')
 for r,c,indices in [(7,'K',[i%24 for i in range(25)]),(6,'C',[0,2,4,1,3,0])]:
  a.path(c,*[round(7.5+r*f(2*pi*i/(24 if r==7 else 5))) for i in indices for f in (sin,lambda t:-cos(t))])
 a=begin('carvedbed')
 a.stamp(1,0,'N...OOO....N/PKKKHHHKKKKP/KJKKKJKKKKJK/KOOOOOOOOOOK/KNNNNNNNNNNK/KOPPPPPPPPOK/KBBBBBBBBBBK/KBNBBBBBBNBK/KBBNBBBBNBBK/KBBBNBBNBBBK/KBBOONNOOBBK/NKKKKHHKKKKN/PJJJJKKJJJJP/KAAAAAAAAAAK/J..........J')
 a=begin('grayglyph','M')
 for y in range(16):
  for x in range(16):
   if (x*13+y*7+x*y)%11<4:a.dot(x,y,'P')
 a.stamp(5,3,'.OOOO/O....O/.....O/....O/...O/..O/..O/....../..O')
 for name in ('corr','litcorr'):
  a=begin(name,'A' if name=='corr' else 'M')
  for j in range(4):
   for i in range(-4*(j%2),16,8):block(i,j*4,7,3,'M' if name=='corr' else 'P','P' if name=='corr' else 'O')
  if name=='litcorr':a.box(7,7,2,2,'N')
 return {k:a.tile() for k,a in out.items()}

# Deliberately replace the historical all-white ice plate in its reserved
# legacy position. Appending it to terrain() would renumber object artwork.
OLD_ICE='d6351eb37181878b678ba4e8824e749e88f12e13593a0792d31bdc6bdc52ce2f'
ICE_KEY='d2717cbc35812c3720799c27'
def ice():
 # Low blue facets, hairline cracks and two narrow diagonal reflections.
 # The short glints leave enough slate visible to read as dungeon terrain.
 tile=Canvas('P')
 # Connect the fracture to the same pixels on each opposite edge.
 tile.path('M',0,11,3,10,7,6,12,9,15,11)
 tile.path('M',9,0,8,3,7,6)
 tile.path('M',12,9,10,11,9,15)
 tile.path('B',0,12,3,11,5,9)
 tile.path('B',8,7,11,9)
 tile.path('B',9,2,8,5)
 tile.path('B',10,13,10,15)
 tile.path('Z',4,10,6,8)
 tile.path('Z',8,8,10,9)
 tile.path('Z',9,4,9,5)
 tile.stamp(1,1,'....Z/...N/..Z.Z/.Z.Z')
 tile.stamp(12,5,'..Z/.Z')
 tile.stamp(4,12,'...N/..Z/.Z')
 return tile.tile()
def update_ice(symbols,art,registry,signatures):
 import hashlib
 digest=lambda p:hashlib.sha256(p.encode('ascii')).hexdigest()
 i=symbols['S_ice']
 if art[i][0]!='ice' or digest(art[i][1])!=OLD_ICE:
  raise ValueError('Unexpected source ice artwork. Check the original tile sheet.')
 pixels=ice()
 art[i][1]=pixels
 if not registry or ICE_KEY not in signatures:return
 # Only migrate the exact untouched legacy illustration. A reviewed override
 # or an explicit ASCII decision remains authoritative on later rebuilds.
 old=registry.data['primary'].get(ICE_KEY)
 if old==[signatures[ICE_KEY],'Legacy',OLD_ICE]:
  tag=digest(pixels)
  registry.data['images'][tag]=pixels
  registry.data['primary'][ICE_KEY]=[old[0],'Terrain',tag]
  registry.events.append(['Updated legacy ice drawing','S_ice'])
