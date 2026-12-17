import sys,json,os
from pathlib import Path
root=Path(__file__).resolve().parent
from monster.paws import Canvas,TONES
from pigment import HEX
data=list(map(json.loads,open(root/'list.jsonl')))
cards={}
gems={int(s):tuple([int(x,16)for x in xy]+[a])for s,xy,a in map(str.split,(root/'gems').read_text().splitlines())}
rev=dict((int(l.split()[0]),l.split()[1])for l in (root/'revisions').read_text().splitlines())
picks={}
def panel(s):
 d={'-':[]}
 for l in s.strip().splitlines():
  key,xy,art,name=l.split(maxsplit=3)
  x,y=[int(c,16)for c in xy]
  d.setdefault(key,[]).append((x,y,art,name))
 return d
def mirror(p):
 return {k:[(16-x-max(map(len,a.split('/'))),y,'/'.join(row.ljust(max(map(len,a.split('/'))),'.')[::-1] for row in a.split('/')),n)for x,y,a,n in rows]for k,rows in p.items()}
def draw(start,finish,parts,codes):
 codes=codes.split()
 assert start+len(codes)==finish,(start,finish,start+len(codes))
 for i,code in enumerate(codes,start):
  assert i not in cards
  code=rev.get(i,code)
  m=data[i]
  b=m['design']['inks'][0]
  s,h=TONES[b]
  if b=='A':b,s,h='R','A','Q'
  tr=str.maketrans('xyz',b+s+h)
  n=[]; c=Canvas()
  panels=parts+[props]*(len(code)-len(parts))
  assert len(code)==len(panels),(i,code)
  for p,k in zip(panels,code):
   assert k in p,(i,code,k)
   for x,y,a,note in p[k]:
    c.stamp(x,y,a.translate(tr))
    if note!='~':n.append(note)
  if i in gems:c.stamp(*gems[i])
  cards[i]=c.tile(),', '.join(n).capitalize()+'.'
  picks[i]=code
def save():
 out={} 
 for i,(p,n)in cards.items():
  assert len(p)==256 and set(p)<=set('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
  out[data[i]['key']]=p,n
 (root/'art.json').write_text(json.dumps(out))
 if len(sys.argv)>1:
  from PIL import Image
  lo,hi=map(int,sys.argv[1:])
  w=16;im=Image.new('RGB',(18*w,18*((hi-lo+w-1)//w)),(32,36,42))
  for j,i in enumerate(range(lo,hi)):
   if i not in cards:continue
   for k,ch in enumerate(cards[i][0]):
    im.putpixel((j%w*18+k%16,j//w*18+k//16),tuple(bytes.fromhex(HEX[ord(ch)-65])))
  im.resize((im.width*5,im.height*5),0).save(root/'preview.png')
props=panel("""
s 14 ..N/.NZ/.ZP/.ZP/.ZP/XHX/.K/.X Sword
a 13 O..N/NPOZ/QPOO/.K/.K/.K/.K/.J/.J Axe
l 10 .N/OZO/.P/.K/.K/.K/.X/.K/.K/.L/.K/.J/.J/.R Lance
f 05 .C/..H/.CHD/.DY/XHX/.J/.K/.J Firebrand
r 16 ..D/.UY/DYD/J/.J/.K/.J/.J Rose lash
o 1a .NW/NWVB/WBV/.BE Orb
u c7 .HX/XPBP/XBNP/XBPK/.PK/.K Kite shield
b 18 XHHHX/XNOOX/XNONX/.KJK/.X Tome
q d2 .N/NZ/NZ/Z/P/P/X/X/J/J Plume
t b6 ...X/..XX/HHXH/..XK/...X Horn
w 03 .XHK/X...K/J/K/.J/.J/K/J Whip
k 17 .KX/.KX/.K/.J/.K/.J/.J Club
e c2 ..C/.HD/.XY/..K/..K/..J/..K/..J Scepter
m c5 .Q/POP/QPQ/.X/.K/.J/.K/.J/.J Mace
z 13 .Z/.W/.Z/.W/.Z/.W/HPH/.R/.Q Beam blade
d 1a ...Z/..NP/.NP/PX/.K Scalpel
g c6 .P/PQQP/RAAP/.X/.J Hand cannon
h 01 ..H/.H/H/.H/..H Solar arc
i d0 .W/NZN/.W///..N Ice star
j 03 .FG/FY./.F/..G Mite
j a9 GF/FG/.F ~
v 0a .G/GF/.G/..F/..G Venom
c 21 .H/HNH/.H///N Spark
p b0 ..N/.POP/..N/..P/..Q/...P Pole star
n 05 ..Z/.XN/..Z///W Gleam
y 0c ...Z/..Z/.WB/ZBWZ Spray
x c9 .X/HX/.H/.KX/..H Cinder
+ 12 .N/NNN/.N/.N Cross
1 00 .H/HHH/.H///.H Ray
2 0d HX/.XH/..K Broken gold
3 d9 ..I/.U/.IN/..I/.T Dust
4 07 .N/HC/C/CH/.C Breath
5 cf QPAQ Grit
6 1b .Q/QOQ/.Q/..Q Starstone
7 d3 ..N/.W/..Z/.WB/..W Lightning
8 09 .K/X/KJ/.J/..K Thorn
9 d9 .R/QPP/.Q/.K/.J/.R Flail
""")
wings=panel("""
a 11 Z...........Z/NZ.........ZN/.ZP.......PZ/.NZO.....OZN/..ZPP...PPZ/.NZOO...OOZN/..OQP...PQO/.NPQ.....QPN/..O.......O Arching swan wings
b 14 .NZP......PZN/NZPOP....POPZN/.NZOQ....QOZN/NZOQP....PQOZN/.NPQ......QPN/ZO..........OZ Folded plumes
c 10 ...N.......N/..NZ......NZ/.NZO.....NZO/NZZP....NZZP/.NZO...NZO/NZOQP..PZO/.NPP..POP/NPQ..PPP/Q...QP....P Windward feathers
d 03 .Nzxx......xxzN/N..zxx....xxz..N/...Nzxy..yxzN/....Pzz..zzP/...Pzyy..yyzP/..Nz........zN/.P............P Narrow scythes
e 12 .zz........zz/zxzx......xzxz/xyyx......xyyx/xxzx......xzxx/.yyy......yyy/..zz......zz/.xzxy....yxzx/.xy........yx Butterfly sails
f 10 N............N/PZ..........ZP/PZP........PZP/.ZZ........ZZ/.PZP......PZP/..ZZP....PZZ/..POP....POP/..PZP....PZP/.PZP......PZP/.PP........PP/.P..........P Vertical pinions
g 25 ..P.....P/.NZP...PZN/NZOQ...QOZN/ZPP.....PPZ/ZP.......PZ/O.........O Low arc
h 30 .N.....N/NZP...PZN/ZO.....OZ/NZO...OZN/.ZP...PZ/NZO...OZN/.QP...PQ/.ZP...PZ/NZO...OZN/ZO.....OZ/P.......P Seraph fans
i 15 N............N/.ZZ........ZZ/..NPZ....ZPN/NZOQ......QOZN/..NZO....OZN/.ZOQ......QOZ/..P........P Level plumes
j 02 N..............N/.Z............Z/.NZ..........ZN/..ZPP......PPZ/..OZP......PZO/.NZO........OZN/...OP......PO/..NPQ......QPN/..P..........P/...Z........Z Broken feathers
k 23 .P........P/..N......N/N.ZP....PZ.N/.ZZP....PZZ/..OP....PO.N/.ZP......PZ/NZ........ZN/.Z........Z/..Z......Z Tufted mantle
l 21 ..X......X/.H.......H./HX...H....XH/.XH......HX/HXX......XXH/.K........K/.H........H/X..........X Solar wreath
m 02 ..xy........yx/.xx.........yxx/xyyxx......xxyyx/y..yxx....xxy..y/..yxxy....yxxy/..y.y......y.y Spined membranes
n 24 ..P....P/.ZZP..PZZ/NZZZ..ZZZN/.NZO..OZN/..P....P/.NZ....ZN Small wings
o 11 .PQP.....PQP/PZ..P...P..ZP/Z...P...P...Z/....P...P/...NZ...ZN/.NZP.....PZN/.....P.P/NZP.......PZN/.P.........P/..NZ.....ZN Interlocking arcs
p 22 .PZ......ZP/ZOPQ....QPOZ/.ZP......PZ/.OP......PO/ZOP......POZ/QZP......PZQ/.P........P/..P......P/.NZ......ZN/N..........N Stepped wings
q 44 .P....P/ZOP..POZ/.ZP..PZ/.PO..OP/..Z..Z Tiny wings
r 04 ..x..........x/.zx...........xz/zxzy........yzxz/.yyx........xyy/..zx........xz/.zxy........yxz/..x..........x/..z..........z Serrated sails
s 11 ....P......P/...ZN.....ZN/..NZ.....NZ/.NZO....NZO/NZPPZ..ZPPZO/..ZP...PPZ/..P....QPZ/...P...PP/...P...Q Slanted pinions
t 01 ..X..........X/.X.X........X.X/X...X......X...X/X.X..........X.X/.X............X/..X..........X/.H.X........X.H/H..............H Radial chains
""")
robes=panel("""
a 47 .XzzXxx/zxNXxxyy/L.zXxy.L/..zXxy/..xxxy/.zxXzxy/.zxXxxyy/zxxXxxxyy Golden tabard
b 47 .PzxXzP/PxPXPxxP/L.zXXy.L/..xXXy/..QAAQ/.zx..xy/.xy..xy/.OQ..OQ Plate boots
c 37 .L.xzXxzz/.zzzxXxxxy/..yxHXy.yL/..zxXxy/.zxXxy/.xxXxy/zxXxy.x/.xyy..xy Windblown tunic
d 46 ..xxzxx/.XxxXxxX/zxxHXxxy/xL.zxy.L/..zXxxy/..xXxxy/.zxXXxxy/xXxXxxxxy/.KXKXKX Jewelled gown
e 47 ..zxQxxL/.PxPXPxP/.L.xxy..z/..HXxX..L/..zxxyy/..xy.xxy/.PP...Q/.P...P Side step
f 47 ..xxXx/.zxHXxx/..yxXy/..zxXxy/..xxXxxy/...yyXy/...xy../..P...Q Floating mantle
g 57 ..zxz/.zzHxy/..yxxy/.zxXxyy/..xy.y/..O Compact surcoat
h 46 ..xzxx/.xzxXzy/xzxXPxxz/yx.zXx.y/..xXxy/..zxXxy/.zx.xxy/.x..Qy/.Q Split cloak
i 37 ....zxXz/.L.xxzXxxy/..zxxyXxxyL/....xXy/.XHxxxXy/HX..zxxxy/....xy.xy/...OQ..OQ Sash and mail
j 37 ..xxHXxx/.zxOHXxxy/LxxxXxxyyL/...xXxy/..zxHXxy/.zxHxXxxy/xxxXxxXxxy/.xyy..xy Bell robe
k 47 .zxHXxx/.xxXxyy/..yxxy/..xXxy/.zxXxxy/zxXxxyx/xxxy.xy/..xy..y Tattered skirt
l 37 .zzxXXxzx/zzxHXHXzxy/L..zXxy..L/...xQxy/..zx.xx/..xy..xy/.PP...PQ Braced cuirass
m 37 ..zzzHxx/.xXxHXxxxy/LyxXxxXxyL/...XXxy/..xXxxy/...xXxxy/....Xxxy/.....Xxy/...yyxy Coil of silk
n 46 .PzxXzxP/PzxHHxxyP/PxzxXxxyy/L.zzXxy.L/..xxxxy/..XHKXX/.xP..Pxy/.OP...Q/.R....P Heavy armor
o 47 .zzxXxx/.xxXxxy/.yxxXxy/..zxxy/..xxxyyy/.zxyyxzxx/xx...xy.y/.yyyyy Serpent hem
p 37 ..xxzXxx/.zxXHXxxz/..zxXxy/..xXxxxy/.xxXxyxxy/.xxyy..xy/...x..xy/.xy..xy.y/.y..yx..xy Flowing tendrils
q 48 .xzXxx/..xxxy/..yxy/..zxxy/..x.xy/...y.y Short vest
r 47 .xxXxx/.zxHXxy/..xXxy/.zxXxxy/..Xxxy..z/..xxy..xy/...yxxxy Curled wisp
s 36 ..xXxxXx/.zxHxXHxy/..XxyzxX/...xHXxy/..zXxxxyy/...xHXxy/..xXxxXxy/..XX..XX/..K....K Eagle breast
t 37 ..zxNxxy/.NNNNNPPP/.L.OOOO.L/...xXxy/..xx.xx/..xy..x/..J...K White shirt
""")
faces=panel("""
a 53 .XXK/HXxXK/XLLOK/XALAK/.LOK Gold locks
b 52 ..P/.ZxxP/PxxXyy/QAAAAQ/.WH.W/.QQQ Slit helm
c 43 ..xxx/.zxXxyy/zxLLLxy/yxALAxy/.KLLOKy/.x...xy Long veil
d 52 .NNP/NZPPQ/PZLLO/PLALA/..LLQ/.PQ Snow hair
e 53 .xzx/.xxxxy/xAANHA/yALOA/.yxy Hood
f 43 .NN....N/.OQP..PQ/.ZxxXzP/.xAAAx/.yWAWy/..yxy Horn helm
g 43 ...xxxy/.xxXxxxxy/..LLLxyyx/..ALAxy/..LLOK Windblown hair
h 63 .xxz/xxXxy/LALA/.LLK/.J Bob
i 53 ..X/.HXH/HxLxX/xALAxy/xLLOxy/x...xy Diadem
j 52 .zzx/zxxxxy/xQPXPy/xAAAxy/.QAQ/.yxy Blindfold
k 43 ..PxxP/.PxHXxP/.yPPPPy/..yQyy/.yxXXxy Sealed faceplate
l 53 ..K/.zxx/xxxxy/.yXxy/.yAxy/.x.yx Closed cowl
m 53 X...X/XzxzX/xWHWx/.xXy/.yy/.X Single lens
n 42 ...z/..zx/.zxzxy/.xzxxyy/.AWHWA/..yyy/..y.y Flame mask
o 43 z.....z/.xzxxxy/.xAxxAx/.xLOOxy/..OAKy/..yy Hound muzzle
p 43 ...Q/..ZNP/.PZxQ/.QAAA/.PZPP/..QQ Blind visor
q 53 .xzx/xxXxyy/xLALAy/xLLLxy/.xxxyy/..xy Bearded mask
r 53 .xzzx/zxyxzy/xyWWxy/.yxxy/.y.yy Orb face
s 43 ..NPZ/.OWAQ/XHXPO/.X.PQ/..OQ Eagle beak
t 53 .Lxxy/LxALA/.LLO/.xxy/.xy Bare brow
u 46 ..XHX/.zxxxxy/xxyAxyy Collar only
v 56 .X..X/.yxxy/.yXxy Crowned collar
w 56 .ZZP/PxXxP/.yxy Metal collar
x 53 .xzzz/zxxxyx/xAAAxy/yZWZyy/.yyxy/.yyy Mask of light
y 43 .z...z/.xzzzxy/xyHAAHy/.yyAyy/.xyyxxy/.x.x..xy/.y.y...y Tentacle jaw
z 63 .KK/HXLK/KALA/.LO Petite face
""")
halos=panel("""
a 50 .XHHX/X....X/.XKKX Halo
b 51 XHHHHX Flat halo
c 40 ..H...H/.X.HHX.X/.X....X Pronged crown
d 50 .NZN/N...N/.BWB Moon halo
e 40 .H.H.H./HXHXHXH/.KXKX Seven rays
f 51 .xzx/z...z/.yxy Dyed halo
g 60 .N/NHN/.N Star
h 51 .H..H/XHXHXK Tiara
i 50 .X..X/X.XX.X/.X..X Twin rings
j 41 HX....XH/.HX..XH Winged crown
k 61 .NX/X..H/.XK Ring
l 50 .ZZZ/Z..Z/.Z..Z Crystal
m 40 ...X/.XXHXX/X..X..X High arc
n 51 .GXG/G...G/.YGY Infected halo
o 50 .HxX/X...x/.X.H Fractured gold
p 40 ...H/..HNH/.X.H.X/...X Sunburst
q 40 HX....XH/..H..H/...H Falling star
r 40 ..ZPZ../.Z.W.Z/..ZPZ Prismatic disk
s 50 .AQAA/QA..AQ/.AAQA Black ring
t 40 ...H./XH.H.HX/..XHX/..X.X Flame crown
""")
angel=[wings,robes,faces,halos]
draw(0,100,angel,"""
qgzks ngzhd qqznj -dcab hnbas jhfte -bzh -ttbk -mgdo -cefl
gacnj -ibbs -lef9 -efjz -aafs -bhru -egqs -dhdqt scntf biajr
dknoj fern4 ahef9 ikqnj -jcbbq aeijm pddce -hajb -ebbo oalgih
-ghfo cabds jkgnj abaa -lfte tlrhc jepod fbbaus ghtb nnbcl
iiba mlfse cssg ahesh hlbcsq djbesz pnbdu fbdpi -cead edgro
khfel bknnj rlol4 oaar hbocm alfts jiat -dce -dcfw -eqbs
tnfau flhjt emif nccgi gahl3 qggk bmenj iaidu lhntf emcdi
moyr rnob anbes sbbjz jkfnj dnhte micaw gqbks jijgm fnoe8
phfau tjesg cnqj9 anbqs tlmp dibht oadgiy msefz jnpom cacdx
hfabs -nqts -ehfx -nfem -jaro -hhjf -bdkz -iec9 oleds -lqgl
""")
draw(100,208,angel,"""
-aqao -cdfy -dihe nbgkl vnbcu rnkja hddh+ kctjb ahfdl -bfcs
tnies fnbtpl assp cssht eeaae pjgr+ ghrbg riiag hnbam pdcbq
tjii fnceas olxsh tfrm3 pnqju oixpi hnfju agea ifdci omslh
pbya9 tjnpj fhrlg -icj qnbpel cihdm ahgcs jbfex -daqw fjnp+
emihl -ccrs grtk nafhi egcon bdag rkcnj dicgf lalrt flxq7
jfgsh oses nrrl thbjz -pms kndru hjap+ dlfjd bknnv opysc
laaph rnntf fnbpl obedi jhms lpxsh qgzgb pnbgm ihkfu fnnpe
hnicsp -ahri -lmce tjmps halpl pnbes ilrdu mfytw jnfsa adiso
bcgd fecfl lnnpi smil omdh qafk olgpc denpt edghr fliam
kacqb bcytv jcbcz hnfdl thqa anfpus -nqcs slxs qgih odipi
haepi gjrd ppyi mpyov -pyto ficau naebq ceane
""".replace('vnbcu','tnbcu').replace('os es','oses').replace('oses','oges'))
draw(208,294,angel,"""
jnjtf orrly asodr ngpf crwq7 erebi tnkt4 piqhb nrof lmjae dofcs eldb6 towm3 iiehi gorii qgzk
aocm7 flpp4 bmqaw qgzny cnbd3 qqjg nghe gftbe jbmce npmd tnmj7 dbbpz
nqhf jiod8 rnuo fjod orpf ssmt bnkeg mpkqi iojs drof alkp qgec nrrb gqkj
nqha eiprw lpvex qowf jnwci nggd fbuq7 tsmk comf goee ipra8 khhp qqzls1 alecl
hjpjt dskd9 gqcc3 mrof nfmb bgtd lsmgx jnjt4x eeac cnjpy mpof fixt8 qrzb jsoj
bihdc nqeo qghg nros dfae gblt fnqe7 pdkaw ihgn qgoh ngtd qgjf grmb
dcof4 ngdby rhmd
""")
tails=panel("""
a c6 .xx/zzxy/.xxy/..xy/..yy/..y/.y Brush
b b5 ....z/...x/..zx/.zxy/xyy Flag
c b8 .xxz/xxy/..xy/...y Stub
d b6 .zzx/...xy/.xxxy/xy Wavy tail
e b9 xxxy/.zxy/..xy/.xy/.y Hook
f a4 ..xxz/.xxy.y/.xy..x/xy...y/x Loop
g b4 .z/.xz/.xx../..xy/.xy/xxy High tail
h b7 ..N/.OPP/QPPQ/..PQ/...P Silver tassel
i b8 xz/.xx/..xx/..yxy/...yy/....y Trailing plume
j a6 ....D/...CH/..CHD/xxCY/..Y Fire tuft
k b7 .xxxy/.zy/x.y/.xy/..xy/...y Switch
l b8 xz/..x/...x/....y Lash
m c8 PZO/.P.. /.Q../P.Q./..P Steel chain
n b8 .xz/xxzxy/..xxx/..x/y.y Ragged tail
""".replace(" "," ").replace("P.. /","P../"))
horse=panel("""
a 38 .zzx..zxx/zxxxzzzxxxy/xxxXxxxxyxy/.xyyyyyxxxy/.x.x...x.y/x..y..y..x/A..A..A..AA Trot
b 29 ..zxzzzxx/..xHxxyxxyy/.yxxxyyyxxy/zz.y....yx/y..x....y.x/A..A...A..A Gallop
c 37 .zzx/zxXxxzzzxx/xxxXxxxyxxy/.xxxyyyzxyy/zx.y...xxy/x..x....xy/A.A.....y/.......AA Rearing
d 38 .zzx..xxx/.xxzzzxyxyy/.xxXxxxyyxy/.yxyyy.xxy/..x.y..x.y/..y..A..y.x/.A.....A..A Prance
e 49 zzzxxxzz/xXxzyxxxy/xxxyyxyyy/.y..x.y.y/.x..y.y.y/A...A.A.A Square stance
f 38 ..zz../.xXxzzxxx/zxxyxxxyxy/.yyxyyyxxy/..x....y/.xA....x/.A.....A Canter
g 38 .zzXx..zz/xXxXxzxXxx/xXxxXxXKxy/.xxXxyxxxy/.yyXy.yXy/.y.y..y.x/A..A.A..AA Barding
h 48 .xxzxxzz/zzxxxxxxy/xxxyyxyxxy/.yy...yy.x/.......y./.........y Wispy feet
i 38 .zxz...zx/.xxXxxzxxy/zxxyyyxyxy/yxx...yyxxy/...yy...xy/....xxyxy/......yy Fin body
j 38 .zxzx...z/xxXxxzzxxy/.xxxxxyxxy/..yy.yxyy/..yxxyy/...yy Cloud belly
k 49 .xzzzxxx/zxxyyxyxy/xxyxyyxyy/.xyyxxxy/..yyy..y Faceted body
l 38 .zzxxx.zzx/xXxxzxxXxxy/xxxyxxxyyyy/.yy..xyy/..y...xxy/......yy Gliding haunch
""")
torso=panel("""
a 31 .KK/KXKK/KLAL/.LOK/.zxzx/zxHxxy/LzxyL/.xxy Page
b 31 .zxz/.xXxy/.ALA/.LO/.PzxP/LPXxyP/.zxy.L/.xxy Knight
c 30 .HXH/.XKX/.LLKx/.ALAK/.LLK/.zxXxx/LxHxxyL/.xxXx/.xxxy Royal braids
d 31 .xxzxx/.LALxy/.LO.y/.zxxx/LzXxyy/.xxxyL/..xxy Streamers
e 31 .N.N/.OO/.AAA/.PZP/.PzxxP/.xXPxy/L.PxPQ/.xxy War helm
f 32 ..zx/.xxyy/.LAL/..LO/..zxy/..xxy/..xx Petite
g 31 ..X/.zxxy/.AAA/.yyx/.zXxx/LxXxyL/.yXy/.xxx Blind cowl
h 33 .zxy/.PP/.yy/.zzxx/.xxxy/.xxx Closed visor
i 35 .X..X/.zxxxy/LzXxyL/.yXxy Bare collar
j 36 .zXzx/..xxxy/..xyy Short stump
k 35 .ZP./.PxxP/xXxxy/yxXyy Raised cap
l 32 .zzz/zxxxxy/xHAxy/.xxy/.zXxy/.xXxy/..xy Idol
m 31 .x..x/.xzzxy/.AHHx/.LOK/.xxXx/.xXxy/.yxxy/..xy Beast mask
n 32 ..N/.NPQ/.PPP/.yxx/.xXxy/.yyxy/.xxy Blind idol
o 33 .zx/.ALA/..L/.zxxy/.xXxy/.xxy Effigy
p 30 ..X/.zXz/.AAA/.WHW/.QQ/.PzxP/LPXPxL/.xXy/.xxx Sentinel
q 31 ..z/..xxxy/.xLALx/.xLOXx/.zzxxxy/LxyXxyL/.xXxy/.xXxy Veil
r 30 ..N/.xxzx/.xZPy/.yPPy/.yxy/.xzzxy/.xPxx/.yxxy/..xy Sealed armor
s 31 .XHHHX/HXKX/.ALA/.LL/.zxxx/LxXXyL/.xxy/.xxy Flat hat
""")
sail=panel("""
a 70 ......N/....NZP/..NZZP/.NZOP/NZPPPP/PZPP/PPPQ/PP Swan sail
b 71 ....zx/...zxxy/..zxy.y/.zx.y/zxxyx/xyx.y/xy Dragon sail
c 72 ..NZ/.NZP/NZP/ZOZP/PPQ/P Winglet
d 91 ....z/...zx/..zx../.zxx../zxyyy/xxxy/y Feather
e 80 ..H/.HX.X/.K.HK/HX.H/.xxy/xxy/x/xx Flame crest
f 74 ...zzz/..zxxx/.zxyy/xxy/xy Low fin
g 73 ..PO/PZPPQ/QPZPP/.yQRR/.y Saddle
h 82 .X..X/.HX.X/.KXXK/.zxy/xyxy/xy Antler
i 82 .zz./zxxxy/xxxxy/xxyy/xy/x Hump
j 73 .H./.X.X/HHHHX/.XK./xy Banner
k 70 ..PZ/.PZQQ/.PP..Q/PQ/QRQ/QP/Q/Q Blade
l 70 ......X/.....K/..X.K/.X.K/ZPZP/QPQQ/PP/P Crossed pikes
m 84 .RRA/QQPA/ARQ./.PPQ/xxy Cannon
""")
draw(294,322,[tails,horse,sail,torso],"""
dg-eb ia-qd cebas bk-gs fglcl aefdl
cdgbs bhfq ggpc+ dabcs kf-ql jc-es ldfd eegma hbgql
lfco hafny gjbps ccfbs aa-ds mh-ebs
itgpg fabsg jdhm7 acbes mg-pk gfals ddgsu
""".replace('bk-gs','be-gs').replace('ggpc','gglc').replace('hafny','hafny').replace('gjbps','ggbps').replace('itgpg','iagpg'))
draw(322,406,[tails,horse,sail,torso],"""
iddm leeof chgn ficiv biho hkmly agfr dafgn
ce-j bdfn jags bihp cjjk lk-l cffm fe-j bhcae mbeo
mhgi cppj bkmk ggeox ia-i+ kggn bjfm bchm edbl eefbc
ed-ds lafo iegm kmvm dchp ckhl nijn afam fklm kagel
dcfn ibho dhqas hkmn7 aabe jdaj lifl cj-j4 kkbr feij
cf-h dihly bhhe gdhm la-o enlm jg-ik cbcae fgmm he-k
ibge dgkkp afhdsk ikio eifl3 dbdp faha4 cjfny fbhel cggd
mdgo ce-as lkml daoq jign hefm kagbq lkjk coho ae-ol
jghpx bimo ckio feca fidh3 ljgo
""".replace('iegn','iegn').replace('cppj','cgaj').replace('ckhl','ckhl').replace('kmvm','kbgm').replace('dhqas','dhaas').replace('enlm','eilm').replace('daoq','dadq').replace('coho','cfho'))
horn=panel("""
a 10 N...z/.N..xxy/..Xzxxxy/..xNAxy/.xLxxxy/xAx.zxy/y...xxy/....xxy/....xy Lance horn
b 01 ...x/N.zxy/.Xxzxxy/.xNAxyy/xLxxyxy/Ay.xxy/..zxxxy/...xxy Swept horn
c 21 ...H/..X.xx/..Hxxxz/.xWAxxxy/xxLx.xy/Ayy.xxy/....xy/...xxy Straight horn
d 02 .N/..Z...x/...P.zxy/..xxxXxy/.xANxxx/xxL.zxy/Ay..xxy Rising horn
e 11 .X/..K.zz/..Kzxxxy/.xLzxyy/xLxyxxx/Oy..xxy/....xxy/....xy Veiled horn
f 03 .N...x/..Pxxxy/.xxOxxxy/xxxxyyxy/Ay..xxxy/....xy Sealed eyes
g 23 .....x/....xz/..zzxxy/..xxXxy/.xxyxxy/..xxxy Bare mane
h 34 .N.PQ/.OZPQ/.Pxxy/.xyxy/.xxy Armor stump
i 12 ....x/..zxxy/..NAxx/.xxLxyx/xLx.xxy/Ay..xxy/....xy Pony muzzle
j 01 ....C/..HCHD/.CHDyyD/.xHAxyy/zxxxxyxy/Ayx.zxy/...xxy/....xy Nightmare muzzle
k 22 .N/.P.xx/.zxxx/xWAyx/Axy.xy/...xxy/..xxy Short horn
l 10 .N/..N/...X...z/..zXxxx/.xHAxxyy/.xxL.xxy/Ayy.zxy/...xxy/....xy Long horn
""")
draw(1013,1096,[tails,horse,sail,horn],"""
dagam jcbj4 efck6 fbaic aa-b2 bicc fgldg cggky kdgb ldhal gbca iegi abjci jdejx jghj4
bifg habdi
nbjl7 eefh lfak cffk jkig8 dbge2 agld eahhy ceca mgbb
hg-lv jdae4 bifa gglci kdegy fghh dhha ce-k bajdn kjgc3
ceib ajmg ek-c cffb bbhds lgle4 hkgky edal kf-b6 nafc
cife hdcbh fgja jbag lfgk7 kghh indd hbal ehfk biha
md-gh fi-gs efab aegf bcca8 cgbh dkhal igfo jglb acfa
hbbc ndda lf-k eacf cg-k aeak cffh jiigh ckme fgcl
kecd7 ceak jbgf3 bfha ibgc fcag
""".replace('indd','igdd').replace('igfo','igfd'))
beast=panel("""
a 47 .zxx/zxxxxxx/xOzxxzxyy/.Oxxxxyxy/.xOxyxxxy/..yy.yy/.x....x/KX...KX Standing
b 48 .zzzxxx/zxyxxzxxy/oxxyxxxy/.oozyyxy/.x..yxy/x...y..y/K...K..K Bound
c 37 ..zzx/.zOxxxzxx/..zxOxyxxyy/...xxxyxyy/..Oyxyyxyy/.xy...yxy/X.....y/.....KX Raised foot
d 48 .zx../zxxxxzxx/OzxxXxxyy/Ozxyxxyy/.yyxyyx/..x...x/..KX..KX Perched
e 57 .zzx/zxxyyx/Oxxzxxy/Oxxxyxxy/.Oxyxyxy/..xyyxy/..x..x/.KX.KX Upright
f 38 ..zxx/.zxxxzxxy/.Ozxxyxxyy/..Oyxxyyy/xx.y..y.X/X..K..K Running
g 47 .zXx/xXxxXxx/zXxyzzxx/Xxxyxxyxy/.Xxyxxyxyy/..XXyyXxy/..Q...Q/.PQ..PQ Plated
h 48 .zxz/.xxyxxzz/zOxyxxxyy/.OOxxxxy/..yxyyx/..x..y/..K..K Light feet
i 48 zxx/zxyzzzxxx/Oxyxxyxxy/.Oxyxxyy/..xyyyy/..xy.y/..y Ghost belly
j 37 ..zx/.zxxx/.xOxxxyxx/..xxxyyxxy/...Oxxxyxy/....yxxyy/.....yyy Hanging
k 48 .zx/zxxxzxxyy/Oxxyxyxyy/.xyxxyyy/...yyy Compact
l 47 ..zxx/.zxyxx/..Oxxyxy/.xxxxyzyy/.Oyxxxyxy/..yyxxyyy/...xxy/.xxxx Grounded
m 38 .zxx/zOxxzzzzzz/.xXxxxxyxyy/..yyxyyxyy/...y.yxy/....yyy Gliding
n 47 .zzxy/zxxXxxyy/xxXyxxzzz/OxxzxXxxxy/.xxxyyxxxy/.yxxyyXxy/....yy.... Barbed
o 48 .xxzx/zxxxzzxxy/xOxxyyxxxxy/.yOxxxxyy/y..xy.yxy/Q..y..y.Q/.P.P..P Bulk
p 47 .zzxx/zxxxXzx/.Oxxyxxyy/.xOxxxxyy/.xxyyxyy/yy....xy./PP...PP Glider
q 37 ..zzx/.zxxxzx/.OOxxxxxy/.OONxyxxyy/..OOxyxxyy/..yxxyxyy/....x..x/..PPO.PPO Deep pouch
r 47 .zxx/zxxxyyx/.OOxzzxxy/.xOOxxxyy/.yOOOxyxy/..yyxxxyy/...x.y/..PP.PP Pale pouch
s 47 .zxx/xOOxyx/.Oxzzxxyy/.OOxxxyyy/..Oxyyxy/..y..xy/..P...P/...P..P Lean pouch
t 47 .zxx/zxxzxy/.Oyxzxx/.OONxyxy/.OOOxxyy/..yyxyyy/...xxxy Pouch
""".replace('o','o').replace('ox','Ox').replace('.oo','.OO'))
bird=panel("""
a 21 ...C.D/..CCDCD/..zxxxy/.xNAxy/HHxxxy/K.DLxy/..DYxy/..Y.xy High comb
b 12 ...DCDD/..DDY/.zxxxy/.xHAxy/XHxxxy/.DDyxy/..Y.xxy Broad comb
c 22 ..H.H.H/..XHXHX/..xXxxy/.xNAxy/XHxxxy/.KDYxx/..Dyxy Crowned cock
d 23 ..C.C/.DCDY/.zxxy/XxNAy/..xxxy/.D.xxy Chick
e 12 ....xxD/..CCY/...zxxx/.XXHAxy/HK.Xxxy/..DCxxy/..Y.xxy Toucan bill
f 21 ...D/.DCDD/.zxxx/.xXxyy/HXxxy/..Dxxy/..Yxxy/....xy Blind drake
g 23 ...CD/..DDY/.zXxy/XHxxxy/.Dyyxy/....xy Closed beak
h 45 .D..D/.zyyy/zxzy/xxyy Comb collar
i 46 .Pzxy/xxyy/yy Short neck
j 11 .....C/...DCY/.DDCYY/..ZPxxxy/..xHAxy/XHxxxy/..DDxxy/..Y.xxx Plumed bird
k 22 ..xXD/.Dxxzy/.xPZxy/XxWAAy/..xQxy/.DYxxy/..Y.xy Metal beak
l 31 ....D/..DCC/..CYY/.zxxxy/HxHAxy/.xxxy/..xxxy/..xxy Thin hackle
""")
draw(406,489,[tails,beast,sail,bird],"""
bacbe kefaq fagc1 dddjo fgmk agges jaece fbhd9
dgefv kasj elkb cdfg lhhk1 biml
ce-d kafh bjgi egfi phgk fcfe
gmhi4 bgkb ndgax ck-i jcfj4 heaby fild bpaj7 lhaf adce
adcg cfge ge-d4 kcfg3 dpcby ha-ly imgc ckdd fiiak jhfai
iagg7 mbab fecl cdhk kkle li-d fiajx ajgby jafbt fg-g
deab chcg baclk ckgf ihhg ldfd fahk cehf ginn3 gggi
lkej kmlb aj-i7 bfebi hgajs eidj ggfl cjck bjah jdaf
jbbj4 pcaa pejly edgbl nimc bchdk egah lgfh djgkn gccb4
eagh bdji7 ai-k3
""".replace('kasj','kacj').replace('elk b','elkb').replace('elkb','elfb').replace('phgk','fhgk').replace('gmhi','gmhh').replace('bjgi','bjgb').replace('egfi','igli').replace('n dg','ndg').replace('k kle','kkle').replace('ginn','gimj').replace('bfebi','bfebi').replace('hjlg','hblg').replace('pcaa','fcaa').replace('pejl','hejl').replace('edgbl','edgbl').replace('ai-k3','aifk3'))
dragon=panel("""
a 12 ....X..X/...XK.X/..zxxxy/.xHAxyy/zxxxyxyy/AANAxyy/.O.Oxxy/....xxy Slanted fangs
b 03 ......N/....zXP/..xxHAxy/zxxxxxyy/AONOOyxy/.YYy..xy/....xxxy Open maw
c 12 ....X..H/...XHHX/.zzxxzxy/zxNAxxxy/Axxxxyyy/.OO.xxy/....xxy/....xy Gold crown
d 11 .....x/...zzx/..zxxyyx/.xHAxxy/.xxxyxy/xxxyxxy/AO..xy/....xy Hook snout
e 13 ....x/..zxxy/.xWAxy/xxxyxy/AO..xy/....xy Short head
f 12 ...N..N/..P..P/.zzxxyxy/.xXXxxy/xxxyyxy/AOOAxxy/..Y.xxy Blind wyrm
g 03 .....x/...zxyy/..xPxxxy/xxxxQxyy/AAOOOyy/....xxxy Veiled scales
h 34 ..x..x/..xxyx/.Xxxxy/..Xyxy/.xxyx Collar spikes
i 45 .zXzx/yxyxy/.yyx Plated stump
j 11 ....H/...HX.H/..zxxxK/..xWAxy/.Xxxxyxy/HK.xxyy/..Xxxy/..K.xy Bird dragon
k 12 ..zxxxy/.xPWxyx/..PPQxy/PZPPOxy/RARAxyy/.O.Oxy/....xy Machine jaw
l 11 .....x/....zx/....Xy/...Xxxxy/.zxNAxyy/xxxyxxy/AO..xxy/....xxy Long horns
m 03 ....z../..xXxxxy/.xAHAxy/xxxyyxyy/AAAOOOy/..YYYxyy/....xxy Scarred muzzle
n 02 ....D..D/...HC.DD/...zxxYxy/..xNAxxy/zxxxxxy/AOAOxyxy/.Y.Yxxy/....xy Fire mane
o 11 ..x...xx/...xxzxy/x..HAxyy/.xxxxy./.AO..xxy/...zxyxy/..yyxyy/....xxy Serpent beard
p 02 .....XH/..xzxXxy/.xNAxxxy/xxyyyxxy/yOO.xxy/.Y...xy/....xxx Twin saber
""")
sail.update(panel("""
n 71 ..x...z/..zHxxxy/..AOyyxy/.xxyyxxy/.xx..xxy/..xxxxy/xxyyyy Hydra heads
o 70 .z..x/zzx.yzx/HAy.HAy/Oyx.AOx/..xy..x/..xxyxy/..xxyy/..xxy/..yy Twin necks
p 71 ...zzx/..zxHxy/..AAOxy/....xxy/.zzxxy/HAxxy/OOyx/..xy Dual neck
q 80 ....X/...zXx/..zzxxy/.xzyyyx/.zyx..y/zyyxxx/xxyx.y/xx.y Grand sail
r 71 .zxxx/.xzyyxx/.zx...xy/..zx.y/..zxxy/..xxy/.xy Curl wing
s 81 .z..z/..x.x/.xzxy/..xxyy/.xyxz/yxxxy/xyy Spine
t 80 ....z/...zx/..zxxy/.zx.xy/.zy.yx/zx.y.xy/xx.y..y/xx.y.y Membrane
u 71 .....x/..zzxyy/.zxxxxxy/zxy.y..y/.x.yy./.xy..y/.x...y Fork wing
v 82 .PPOQ/PNWPQ/PRQRQ/.QRR/.Q/PQ Comms dish
w 72 ...NZ/..NZO/.NZOOZP/NZPPPOZZP/POQPRRQ/PPQ Flying deck
x 73 ..PZQ/.PZQOQ/PQQ..Q/PPQQQ/PQQ Disk
"""))
drag=[tails,beast,sail,dragon]
draw(489,491,[wings,robes,faces,halos],'-cgbx mnhcs')
draw(491,497,drag,'mavk hobk7 bftk jpcn4 cgce dllp')
draw(497,499,angel,'rnbebi -ehad')
draw(499,502,drag,'jgoc7 adbd4 bnuo4')
draw(502,504,drag,'mowkg hmxk7')
draw(504,505,drag,'epqa')
draw(505,510,angel,'-ach8 -bqjb -dymr -ica9 -esbg'.replace('-esbg','-etbg'))
draw(510,520,drag,'fpalv jeun hdvk7 klqdi boxk hnwk lopo4 bgqc1 jaqax eotn4')
draw(520,526,angel,'-nyle mnrhg rkfmz -hdic -bgen -ghfe')
draw(526,545,drag,"""
fgqcp afce gnoj bkaj1 epbdz engd7 aimoy bltov kgsb3
bonn4 cgpo1 fotcl jgqk4 kmbd7 jgao3
eoqa2 rbtm4 hnuax fgim4
""".replace('bkaj','bpaj').replace('rbtm','nbtm'))
draw(545,626,drag,"""
bdray ekde cffm jaib fhbg4
ldce cefd bgsln cdfd4 ahcg
edi fkih7 aopn hlxol ecgk hemhy beul hkmey dkbc ggmd
fg-c1 cd-h4 ibie kcfbx lehdk nrgh
bejhc ngsi diae kkti glan
ccee bipm eafd jqtn3 
hcads llto7 kihm hagf keci
hllo kdga fifg cfi iebe
keae4 gigh8 eldf cdfm agen9
dafgz dkmk7 lieg fejf ghmp
cc-h tgnce chfh ambe cegg
nlto egdd bmnmy dphde fgke
lkee fekd kxvp amml albe
hlnj bmax dagh4 cbfd hhei4
cffi ckle bkjp bgtd7 hhegf coqav
""".replace('edi ','edig ').replace('nrgh','no-h').replace('bejhc','bejc').replace('jqtn','jgtn').replace('cfi ','cfhi ').replace('tgnce','ngnce').replace('kxvp','kkvp').replace('bmax','bmxa').replace('hhegf','hheg4'))
jab=panel("""
a 12 ..Z..Z/.xHAxHA/.xxxyxyy/xAAAAxy/NONO.xxy/.O.O..xy/.....zxy/....xxy Bulging eyes
b 13 .x..x/.WAxWAx/xzzxyyxy/AAAYy.xxy/OOAO..yy/.O...xy/....xy Jagged teeth
c 12 ...xz../.xxxxyyy/xZAAZyyx/xzyy..xy/AAAA..xy/.ON..xx/.OO..yy/....xy Crooked neck
d 23 .ZX.Z/XHAxHA/xxxxyy/AAO.xxy/.OO..xy/....xy Short buckteeth
e 12 .x...x/.xzzxxy/.yXxyyy/xxyy.xy/AANY.xxy/ONO..xxy/.O..xy Masked grin
f 23 ..zxxxy/.xxxyyy/xxxy..x/AAAy..xy/NOO..xy/.O..xy Blind bite
g 34 .Zy..x/.xzyxy/..xxxy/..xxxy/..xy Twisted stump
h 45 .x.zzx/..xxx/..yx/..xx Ragged collar
i 12 ...H/.xXxxXx/zWAAWxy/xxYyxxy/AAAO.yy/NO.ONxy/O...xy Gilded fangs
j 13 .xx....x/.xWHYxxy/xxAAAxx/AOAOO.xy/.O..xxy/....xx/....xy Side grin
k 03 ..xxyy/...xNAxy/.zxxyyx/xxYy.xy/AON..xy/.OO...x/.....xy Downturned
l 21 x....x/xz...x/xWAxHAy/.xxxxx/..yAxy/NOAA.x/O...xxy/....xy Tall ears
m 11 ...z...x/...X..x/.xzxxxxy/..HAHxy/xxyyxxy/AAAAY.xy/ON.O.xx/O...xy Long stalks
n 21 ..HHX/.HX.HX/HXXHHXX/.YKY.XH/HXHHXHX/XK.H.XK/.HXHXH/..K.X Interlaced strands
o 23 ZZZZP/ZBNBP/ZNWWP/POPZP/.OO.xxy/....xy Ice mask
""")
draw(710,723,[tails,beast,sail,jab],'hgeoi gakil fmbc arfk9 krgj ldcb bqaml fqmbg df-j3 hman drcoi hrda bkpl'.replace('bqaml','bqml'))
draw(723,809,[tails,beast,sail,jab],"""
klam cfdc df-l gpbl4 kegh gddj3 jgrh
fcas4 dahl7 cifk igohe heig ckdk eign fpaq gbamz hdcl
ddee mmgj angb kpbk4 gcgi hixe bleb jefj7 fgsa lvbd
hegh gkdl dgmc icah bbgi fofm ijtl hlse mqgf caie
gqgj kgri hpgk fbvj cffd kalb dfcl9 hbef jqrmy jidh
klh dkbk alad ldfen ej-d4 gcad akoma hrkl fcih hegms
ckcd bpja girtb deify dfaf aqmk leaj bmbk cefg difli
eaef4 gjkai lkcd7 gjrm3 laib nsga hp-c cbgj3 eldl tghl
iife bcjk atib lhca cfdj kffe dffh bi-k ckgi
""".replace('fcas4','fcam4').replace('eign','eigd').replace('fpaq','fpab').replace('lvbd','lpcd').replace('klh ','kahh7 ').replace('girtb','girb').replace('nsga','noga').replace('tghl','tgil').replace('tgil','egil'))
sock=panel("""
a 42 .ZZNNNPP/.NZOZPPN/.NOOOONP/.NNZNPP/.NZNNPP/.NNNZOP/.NZNNPP/.ZNNNOP/.NNNNOP/.NNNZNOOO/.ONNNZNNNNP/..OPPPOOOO Ribbed sock
b 32 ZNPNP/NNNNP/NNNPP/NNNOP/ZNNOP/ZNNOP/NNPP/NNOPPP/NNNZZZN/OONNNOO/.PPOPP Folded sock
""")
draw(809,810,[wings,sock],'ga')
cobra=panel("""
a 33 ...zxxy/.zxxXxxxy/zxxNAANxyy/xxxyAyyxxy/yxyNOOyxxy/.xx.D.yxy/..xxLxxy/..yxxxy/....xy Flaring cobra
b 33 ..zzzxx/.zxXxzxy/.xxHAxyy/.AOAAOyx/..ODyyxy/...D.xx/....xx/....xy Biting asp
c 42 ...HX/..XKXX/.zxzxxy/.xWAHWx/..yxxy/...OOy/..xLxy/..xyy/...xy Regal snake
d 24 ..zxxxy/.xxHAxyy/AAAOOxyy/.Y...xxy/Y...xxy/....xxy/.....xy Long snout
e 44 ..zzx/.xzzxy/.xXxyy/..OOxy/...Yxy/..zxxy/..xyy Blind fangs
f 34 .zzXxxxy/zxxxXxxxy/xyxxXyyxy/.xyOOyyxy/..xXxxyy/...xxy/...xy Covered hood
g 57 .zzzxy/zXxxxyy/.xxXxy/..xxy/xxy Collar only
h 66 x.x.z/.xzxx/.xyx/.xXxy/..xy/..xy Scaly neck
i 43 .zzxx/.xLLxy/.xALAxy/.xLLxy/..XHx/..xOxy/..xOxy/..yxy Snake maiden
j 44 .xzx/xxHAxy/AAOOy/..Yxy/..xxy/..yxy/..xy Dwarf viper
k 42 ..P..P/.PzxzxP/.AAAAAA/.PWQWQP/.xPOPy/..zXxy/..xXxy/.xxXxy/.yxxy Helm and scales
l 23 ....x/.x..zx..x/.zxHAHxy/zxyyyxyxy/x.yOOy..x/..xDxy/..xxy/...xy/....xy Crested cobra
m 31 ...HHX/..XxXxX/.xxLLOxy/.xxALAxy/...LLK/..HxXxH/..xLxLy/...xXy/...xy/...xy Crowned naga
n 32 ...x/.xzxxyy/.xyZHAxy/.xAYyyxy/..O.O.xy/..D..xy/.D..xx/....xy/....xy Fork tongue
o 34 ...o/...xzx/.zxxXxy/.LALAxy/..LLOK/..xxxy/..xxy/...xy Masked naga
""".replace('...o/','...O/'))
coil=panel("""
a 2a .....xxy...z/.zzxxxyy..xy/zxxXxxxxyxyy/yxyyyyyxyyy/.zxxxxxxxxy/..yyyyyyy Double coil
b 1a ....zxxxy/..zxxyyxxy..x/.xyy.zxxxxy.x/..zxxxyyyxyy/xxxyyyyy..y Long curl
c 3a .zxxyxyx/.xxxxyyyy/.yyyyy.xxy/.zxzxzxxxxy/xxyyyyyyyy Tight coil
d 2a ....xxy..zzx/zxxxyxy.xy.y/.yyxxxy.y../....xxxxxy/.....yyy Right loop
e 09 .zzx...xxy/xxyy..xxxy/y..zxxyyy/.xxyyxyyxx/.yyy.xxxxx/...yyxxxy Left loop
f 4a ..zxxy/..xxyy/....xy/.zxxxyy./xxxyyyxxyy/yy...yyy Zigzag
g 2a ....zzxxy/.zzzxxxyy/xxxyy.yy...z/yxyyxxxxxxxyy/.yxxxxxyyyy Broad band
h 2a ....zxxx/.xxyxyyy/xy..xxy../....yxxy..z/......xxxyy/...yyxyy Swoop
i 3a ...xxy./...xxxxyy/..xyy.yxxxy/..xyy....yy/.xxxy./yyyy Slithering
j 2a .XXxxxxXX/.xxXXyxyy/..yyxxxxxyzx/zXxxxxXxxxXxy/.yyyxxyyyyy Jewelled coil
""")
frill=panel("""
a 15 ..z........z/.zx........xz/zxx........xxz/xy..........yx/.x..........x/..x........x Striped hood
b 42 z......z/xx....xx/.x....x Spikes
c 14 Z............Z/.NZ........ZN/..PZ......ZP/.ZP........PZ/..P........P Swept feathers
d 23 .P........P/PQ........QP/.PQ......QP/..P......P/..PQ....QP Plates
e 15 ..x........x/.x.........yx/x.y.x....x...x/x..xy....x..xy/.xy.......xxy Knotted arms
f 27 L..........L/xz........zx/.xx......xx/..x......x Raised fists
g 31 .H......H/X.xx..xx.X/..X....X/..X....X Forked crest
h 24 .xx......xx/..xx....xx/x..........x/xz........zx/.xx......xx/..x......x Long frill
i 23 ..X......X/.H..H..H..H/.X..X..X..X/H..........H Rays
j 14 .PZP.......PZP/..PQ......QP./..PQ......QP/..PQ......QP/..QP......PQ/..QP......PQ Cannons
k 25 .zxx..xxyy/zxxX..Xxxyy/.Xxy..xyyy/.yx....xy Clouds
l 16 .Z..........Z/NZ..........ZN/.ZN........NZ/..Z........Z Tiny sails
""")
draw(810,910,[coil,frill,cobra],"""
afis ddka jgm1 eiiy hfon cjkg bvih9 ifod ghis gjbg
hjk7 bfo2 dhi dgds4 gle dea7 hbl3 efc2 cbe ghd
fgjv ianf acli bkn jah efn fkgy acm1 gdj fcb
daf4 ihj c-g bkd3 jgl7 ehk ckdy bacp idn8 jiam4
gec bah3 haden f-o ihnv agh daby behdy hlj7 cai
jdkl gccbs cke egc avd4 ahi fljy jci efg7 dhh
ckc geis bcl3 f-j ahgy hfo6 ggl4 chj7 acf iab
dlb eccy bhdv afei bkj edh ii fden fbl7 abn
bcg jhl dchp een4 hfi aed cfgy bkm iad ajb
hlc gbk cld7 fk hyian dejoy gca3 eah7 eag4 fg j
""".replace('bvih9','bfih9').replace('ianf','iaf').replace('acli','acli').replace('bacp','bacp').replace('j i','ji').replace('jiam4','jia4').replace('haden','haen').replace('gccbs','gccs').replace('avd4','acd4').replace('ii ','ife ').replace('fk hyian','fkh hian').replace('dejoy','dejy').replace('fg j','fgj'))
arms=panel("""
a 27 ..zx....xz/.zxy....yxz/zxy......yxy/xy........xy/y.........yx/KN........OX Dropped claws
b 16 ..zx......xz/.zxx......xxz/xxy........yxx/xy..........yx/.x..........x/.xO........Ox Scooping
c 14 .ON........NO/.xx........xx/.yx.z....z.xy/..zxx....xxz/..xyy....yyx Overhead
d 17 ..zx......xz/zxxy......yxxz/Oy..........yO Hook arms
e 16 .x.........N/..x.......xx/.zxxy....yzz/.xx........y/xxy/xy/O Bent punch
f 25 .........x/...x....xx/.zxx....yxyy/zxxy.......N/xy....../.xxy/.yO Cross jab
g 15 NZ..........ZN/.x..........x/.xz........zx/..xx......xx/..yxx....xxy V arms
h 28 .zx......xz/zx........xz/xy........yx/.yO......Oy Inturned
i 17 ..zx......xz/.zxx......xxz/xxx........xxx/xXy........yXx/.y..........y/.PO........OP Bracers
j 16 .PZ........ZP/.zxx......xxz/.xxy......yxx/.xx........xx/.xy........yx/.xy........yx/zxx........xxz/OOO........OOO Knuckles
k 15 ...xz....zx/..zxx....xxz/.xxx......xxx/.xy........yx/xx..........xx/OO..........OO Outstretched
l 26 .x........x/zxxy....yxxz/yxx......xxy/.yx......xy/xxy......yxx/ON........NO Razor claws
m 18 .zxx....xxz/zxxy....yxxz/yx........xy/.y........y/.x........x/.OO......OO Long arms
n 26 .Z........Z/ZP........PZ/Qxx......xxQ/.xy......yx/.x........x/.Q........Q Gauntlets
o 28 .zx......xz/zx........xz/x..y....y..x/..xx....xx Coils
p 17 ..xx......xx/.xxxy....yxxx/xx..........xx/.y..........y Shell
q 24 .x........x/zxx......xxz/.yx......xy/.xx......xx/.yy......yy Rounded shoulders
r 17 ...z......z/.zxx......xxz/xxxy......yxxx/xx..........xx/.yy........yy Plates
s 26 .zx......xz/xxxy....yxxx/yxy......yxy/.xy......yx/..y......y Fins
t 48 zx....xz/xy....yx/y......y Tufts
u 16 .PQP......PQP/.RAA......AAR/.xx........xx/.yx........xy/.P..........P Cannons
v 25 .zx......xz/.xx......xx/..xy....yx/.xx......xx/xx........xx/.yx......xy/..xx....xx/.yxy....yxy/.x........x Tendrils
w 17 ....z....z/.xxxy....yxxx/x.xy......yx.x/y..y......y..y/..yy......yy/..x........x Root system
x 25 N..........N/NZ........ZN/ZZP......PZZ/.PPP....PPP/..O......O Flared feathers
y 14 .x..........x/.zx........xz/.zxx......xxz/..xy......yx/..xy......yx/...y......y High flanges
z 03 .N............N/.ZP..........PZ/..PZ........ZP/.ZZP........PZZ/..PPO......OPP/...PP......PP Wings
""")
base=panel("""
a 47 .zzzxzx/zxXxxXxy/xxzxzxxy/.xxXxxy/.yxyyxy/.xy..xy/xx....xx/PO....OP Wide boots
b 57 .zzxx/zxXxxy/xxXyxy/.yxxy/xxyyxy/xy..yx/P....P Lean
c 48 .zzzxxx/zxxxXxxy/.xXxXxy/.yyxyy/.x...x/xx...y/PP...PP Slouch
d 47 .zxzzxx/zxxxxxyy/xxyxzzxy/.xXxxXyy/..xxyx/.xy.xy/..y..yx/.PO..PP Step
e 47 .zxxxzx/xxxXxzxx/xzxxzxyy/xyxxyxxy/.xyxyyy/.x...y/xx...x/PPO..PPO Shaggy
f 58 zzzxx/xXXxxy/.xxxy/..yy/.x.x/OO.OO Short legs
g 47 .zPxxxP/PxxXPxxy/xQxxQxxy/.XHXxXy/.yxxyxx/.x...xy/PP...PP Armor
h 47 .zxXXzx/zXxOxxXy/.xxXxxy/.yHXXxy/.xxxxxy/.xyxyyx/..y..x/.P...PP Sash
i 47 .zzzxxx/zxxxyxxy/yxxyyxxy/.xxzzxy/.xyxyxy/..yyxy/...xy/...y Narrow point
j 48 .zzxzx/zxxxXxxy/xyyxxxyy/.xxxyxy/.yyxyy/..yy Hanging belly
k 58 .zxx/zxxxyy/.xyxy/.yyy Compact pod
l 47 .xzxzzx/zxxXxxyy/xxXxyxxy/.xxxxyy/.yxxxy/.xxyyxx/yy...yy Flattened coils
m 47 .zzzxzx/xxXxxXxx/yxxzxyxy/.xXxXxy/..yxxy/..xyxy/.xx.yxx/..y...y Split tendril
n 48 .zxzxxx/zxyxyxxy/yxyyxyxy/.xxxxyy/.xyxyx/.y..yx/...x.y Ragged fringe
o 47 ..zxzxx/.zxxxxyy/zxxXxXxy/xxzxyxyy/.yxyyxy/..yxxy/.y.yyy/y.y..y Ragged plume
p 57 .zxxx/zzxxxy/xxyxxxy/.xxyxy/.yyyy/.xyxy/.y.yx Curls
q 47 .zzzxxx/zxxWHXxx/xxzxzyxy/.yyxyxy/.x.xx.x/xx.xy.xx/Q..PP..Q Tripod
r 47 .zxzzzxx/xxXxxXxxy/xyxXxXxyy/.xxyyxyy/.y.xy.y/.x..x..x/Q..QQ..Q Splayed tripod
s 47 .zxzxxx/zxXWxxXy/xXyAxyxy/.yxxzxy/.x.xx.x/.y.yx.xy/.P..P.PP Short tripod
t 47 .zzXxxx/zxAHAxxy/xyyyxxyy/.zxxxxy/.y.y.xx/.x.x..y/xx.xx.xx/PP.PP.PP Eye tripod
u 47 .zzxxzx/zXyzxxxy/xxzXxxxy/.xyyyxy/.x.x.xy/.x.y..y/.P.P.PP Blind tripod
v 47 .zzxxzx/xxxWHxxx/yxxAxxxy/.xyyyxy/.xxyxx/..yyy/.x.xyxy/..yyx Rolling stone
w 47 .zzxxx/zxzxzxyy/xxyxyxxy/.xxxxxy/.xyxyy/..xxy/.yyy Carved base
x 47 .zzxxzx/zxxyxxxy/xyyzxxyy/.yxyyyx/.xxyyxxy/xy.x.xxy/yy.y.y.y Mantle
""")
gremlin=panel("""
a 23 ...zxx/x.zxxxyy..x/xxHAxxHAxxx/.yxxxyxxxy/...AAAAAy/...ONOyy/...yyy Bat ears
b 33 z..xx....z/xxzxxxyxx/xLxAAxLxy/.xHYxHxy/..yOAOy/..yxxy Frown
c 14 ..xzzxxyy/xxWAxxxWAxxx/.xyxAAAxyy/...AOAOA/...yyyy Grin
d 33 ..xxxz/zxxxyyxxz/.xxWAHAxy/..xxxxx/..yONAy/...yyy Goggle eyes
e 24 x..zzxx...x/.xxXXxxxxy/.yxxyxxyy/..AOOAA/..yxyy Blind grin
f 34 .zzxzy/xxxxxyxxy/.xyxyxyy/..yAAAy/..OO.O Covered eyes
g 46 .x....x/.zzzxx./xxxyxyxy/.yxxxy Bare collar
h 47 zz....zz/xXxxxxXy/.xyxyxy Stub
i 42 X.X.X.X/.HHXHH/.xxXxx/.HAxHAy/xyyxyyy/.AAAAA/.OOyy Crown
j 34 .zzxx/.xHAxy/xxyxxxy/.yOOAy/..yyy Pixie mask
k 23 x.........x/.xxzzxxxzx/.xxyxxyxx/..xyyxyx/..yAOOA/..yyxy Tall blind ears
l 24 .zxzzyxxx/xxWAxWAxxy/.xxyxyxx/..NOAOA/..yyy Side ears
""")
draw(626,710,[arms,base,gremlin],"""
dhaw xfj ugbg cges ihas
lids ehd9 nads kdls
xgj4 dfcy hbj feey zaav
kaid rac ecd xkj zeb
fhg rch iek amf3 qdcv
hfj tff nag pbl ihi
sjd kdi zja tif tfjq
oic ple4 rjf pcc qai
omb thj kel rhd zak
qbc mac bfd dce7 yga
ehac tfk efh pbj adc
zeh ehi ybk igf lbd
eba gad tka ehg cias
efc4 fbe tfj gad71 qjdv
zfl xkf jdj gfc fbd
chb rif ojb4 tkf dek
cda pkh3 lfj yee7 rccy
""")
hulk=panel("""
a 43 .Pzzzxx/.xxzxxy/xxHAWAxy/xyyAxyxy/.xOAOxy/.Oyy.O/.O...O Split jaw
b 33 ...zxxz/.zzzxxxyy/xxNAxxNAxy/yyxAAAxyy/.Oxyyyxy/.OO...OO Armored brow
c 44 ..zzx/.zxxxy/xHAxHAxy/xyAAAxy/.OxyyO/.OO.OO Hook teeth
d 43 .Xx..Xx/..xzzxy/.xxWAxy/..yyyxy/O.AAA..O/.OxyyxO/..OO.O Mandibles
e 34 ..zxzxx/.zxXxxXx/xxxyyyxxy/.yOAAAOy/..OxyxO/..O...O Shielded mask
f 43 ..zzz/.zxXxxy/xxxyyyy/.yyxxy/.AOAOA/.O..O Blind pincers
g 46 x..z...x/zxxXxxxy/xyyyyyxy/.yXxXy Neck plates
h 36 ...XX../..zxzxx/..xyxyx/.xyyyxyy Split neck
i 42 .PPPPPP/PNNNNNNQ/PBBBBBBQ/PBZNBNBQ/PBBBBBBQ/QAAAAAAQ/..RQRR Sad monitor
j 43 .PPPPP/PBBBBBP/PBNBNBP/PBBNBBP/PBNNNBP/.RQRQR Screen
k 32 .ZPPPPPQP/PPBBBBBBPQ/PBZZBBZBBQ/PBBBNBBBBQ/PBZBBBBZBQ/PBBBBZZBBQ/RQQQQQQQQR/.PP...PP Cracked screen
l 33 ..USUUU/.UIUUIUU/USUSUISIU/UUSIIUSSU/.IUIUSSI/..IUSIU/.UU..IU Lobes
m 32 .xxyxxxy/zxxyxyxxy/yxxyxyxxy/.xxAAxyy/..AOAOA/..xxyxy/..yxxyy/...y.y Faceless maw
n 43 .X.X.X/XHXXXXH/.xHAHWx/..yAyy/.OAAAO/.OyxyO/...yy King mask
o 43 .zzxxy/.xLALAxy/xxLLLxyy/.xxXxyy/.yxyxy/.Q...Q Tusks
p 33 ....zz/...zxxy/..xxAHy/.OXXXAAxy/..OAOAO/...yyy Squat
""")
draw(910,923,[arms,base,hulk],'pgc ehot cbj7 gdcl ktas ubog fcp9 bafc jam xfp hdox fgi7 kgas')
draw(923,924,[wings,sock],'qb')
draw(924,938,[arms,base,hulk],'xci vmm edo wio zdk7 ugb uah7 thd ojm nhns obc ggni xjl1 vml')
draw(938,1013,[arms,base,hulk],"""
dek thh
mbd wjg iaa7 kbcp fcos
pia thg rema rbf tfp
geno jogf mba rga hdcy
sjc dfo pmh pqg ylh
dah sji qic xcd4 ehg
ralv gday jdb pjk3 fbp
tfg3 zep cec sjb6 kad
pjpy leo rjb zge tbf
nac lhg imh3 ojc qld
cac dgp qja4 jmc bil
pee7 pgh dbcv gla aac
jeh tfd eggv veb ulc7
edp pmd3 hkp bra4 dafy
fbd zjp ebn scp xka
oad7 ghc zgb
""".replace('geno','gen').replace('jogf','jgf').replace('ggni','ggn').replace('edp','edp'))
xorn=panel("""
a 43 .z....z/.xO..Ox/.xAAAAy/xyAOOAyx/xxxxyxyy/.yyxyy Open rim
b 44 .xzxzxx/zNOAOONy/xAAAAAxy/.yxxxxy Crater
c 33 .z..z...z/.xxONOOxx/..xAAAxy/.xxxxxyxy/..yxyxy High teeth
d 34 ..xxxxxx/.xOONOONx/xxyAAAAyxy/.xxyyyxxy/..yyyy Square maw
e 43 ...X/..xxx/..zOxy/.xAAAyx/zxxxxyxy/.yxyyy Peak
f 43 .z..xx/.zx..xy/..xOxy/zxAOAyxy/xyyyxxxy/.xyxyxy Cloven peak
g 34 ..x....x/.zxxzzxx/xxAOAOAOxy/yxyxxxxyy/..yyyyy Crystal teeth
h 32 ...x..x/..zx..xy/.zxxyxxyx/xOOOOOOOxy/yAAAAAAAy/.yxxxyxy/..yyyy Pillars
i 35 ..zzzxxx/.xAONAOxy/..yAAxy/..xyyy Low lip
j 33 ..PZZZP/.PZZQZZP/.QAAOAAQ/.xOOOOOxy/..xxxxy Metal teeth
k 33 ....H/..X.H.X/.xHXHXHx/.xAAAAAy/zxyOOOxyy/..yxxxxy Crown
l 45 .zxxx/.xOAOx/..xxyy/..yxy Small rim
""")
draw(1096,1188,[arms,base,xorn],"""
esd iaas bqcq nghs lag9
uqj urhg jue dbk kac
xvi psl grcq twb
bsi prj ksbg iue fql rqh
nsf4 eui eua wrg eqa
osd pol buf orc pwf4
dqh kue xve rsd itb
csav hvf ohb sjd4 xuf twjy
phh qea dsb nqc eub
xsi+ ards xwd irc tue
eqhgu qsl hsd7 tsd
atif xtc kfa4 yul
rqh4 ose zci7 inb gud
xqj brb gqk nuf xse
pra jqc ime avd tei
pvc fue qdly hqa pml
ite rbh dsg oibx fsf
iba fqj zsd krg xqk
rmj kpd4 xqc
""")
ape=panel("""
a 43 .zxxzxx/zxxzxxyy/xyAOOAxy/yxOAAOxy/.xOOOxy/.yxxxy/..y.y Shaggy snout
b 34 ..zzxx./.xKxxKxy/LxALxALxL/.yLAAKxy/..KLLKy/..yyy Round ears
c 33 ...x..x/.zxxzxxxy/.xAAAAXxy/xxHAAHxyy/.xONNOxy/.yYAAYxy/..yyyy Roar
d 42 .x..xx/.zxxxzy/zxxXxxxy/xHAxxHAy/xyAOOAyy/.xOAAOxy/.yOOOOy/.yy.y.y Mane
e 43 .zzxxx/.xzzxxy/zxXxXxxy/xxyxxxxy/.xOAAOy/.xOOOxy/..yyy Blind tufts
f 34 ..zxxxy/.xxzxxxxy/.xyxyxyxy/.xyOAAOxy/..xOOOxy/..yyxxy Shag cover
g 46 .x...x/.zxzxxy/xxxyxxxy/x.xy.y.y Bare tufts
h 47 xx....xx/.zxxxxz/.xyyxyx Closed hood
i 33 ....X/...XXX/.zXHXHXxx/zxHAxxxHAx/yxYOAOOYxy/.xyOOOOxy/..yyxxy Royal muzzle
j 44 ..zx/.xxxxy/LALxALy/.xAAAxy/.yLLyy Marmoset
k 43 .Z...Z/..PzzP/.xxxxyy/xyAWWAxy/xyLOOLxy/.xAAAAy/..yyxy Tusks
l 33 ...zxy/.xxzyxx/XxHAxHAxX/.yxxxxyy/..OAAOy/..yOOOy/..xyy Beard
m 32 ...X..H/..XXHXK/.xxXxXxy/.WAAxxHA/xOOAxxOOx/yOOAyyOOy/.yyxyyyy Twin masks
n 43 ...z/.xxxxxy/xyNALNAy/xyLKKLxy/yxLALLxy/.yLKLKyy/..yyy Braided muzzle
""")
draw(1188,1291,[arms,base,ape],"""
ech3 iblg lal
dbi xek hcm djbb aelmx fbd icb9 mhnf bgal
jej ebn3 ked iad gfbs cfc aaj qdl1 lgi
dgdx ufc uhk7 zec jaml
ieh jgd racy keb7 shg tkf
paj xic ebl olg tnf pnh qxa zcel ojg xfj
skl ibe lcf pni ghb yda zady xch xgg4 jmc
pbd kae3 xod4 woc rll7 hbh ldn jeb rdb4 ega
maf3 zsa ced tfbi jgk dac7 igly hfk bnl def
smny tje1 klc tkh rhg efa kac9 rag pcj swd
cig kah dbb fcd xcn pbl sih tfay xpf vde
tbe fdl egc yaby xpfq zgb6 tkl ojh laf zlk
znhy
""".replace('ech3','ecj3').replace('jam l','jam l').replace('jaml','jcl').replace('xpfq','xijq'))
roo=panel("""
a 22 ..z..x/..xz.x/..xxxy/..xHAxy/.xLxxxy/AKL.xxy/....xxy Long ears
b 12 ...xz...x/...xxy.x/....xxxy/...xHAxy/.xxLxxyy/AKy..xxy/.....xy Pointed muzzle
c 33 z....zz/.xzxxy/.xNAxy/xxLxxxy/AO..xxy/....xy Short snout
d 13 ....x..x/...zzxxy/..xHAxHA/.xLKKLxy/AOOAyyxy/..yy.xxy Demon jaws
e 21 ...x/...xz..x/...xx.zx/....xxxy/..xHAxxy/.AKxLxyy/...L.xxy/.....xy Hare ears
f 23 ..x..x/..xzxxy/..xxxxxy/.xxLxyy/AKyy.xy/....xy Veiled muzzle
g 32 ..x..z/..xy.x/..xzxy/.xxxxy/xxLxyy/Ayy..xy/.....xy Blind ears
h 25 ....zx/..xzxxy/..xxyyy/....xy Headless neck
i 45 .X.XX/.zxxxy/.yxyx/.yxxy Bare ruff
j 22 ..X...H/..xxxXx/.xHAxHAy/xxLALLxy/ALKKKLyy/..KK.xxy/.....xy Lion mask
k 33 .zx..zx/..xzxxy/.xWAyx/Axxxyxy/..xLxyy/....xy Joeye
l 11 ....x..x/....x.zx/....xxxx/...zxHxy/..xALxxy/.xK..xxy/Ay...xxy/.....xy Needle nose
m 22 ..x...x/..xxzxx/.yxHAxy/xLLLxxy/AYYAzxy/.OO..xy/.....xy Open mouth
n 32 ..X..X/..HXXH/.zXHXxy/.xHAHHx/xLLxxxy/AL...xy/.....xy Heraldic head
""")
tails.update(panel("""
o b9 ...xz/..zxy/.zxxy/xxxy/xyy/y Broad plume
p b8 ...zx/..zxy/..xxy/.xxy/xyy Steep tail
q ba zx/xxy/xxxy/.yxxy/..yyy Ground tail
r b7 ....z/...zx/...xy/..zxy/.xxy/xyy/y Long upright tail
s aa xzxxx/.yxxyy/...y Slash
t a9 ..xxy/.zxxyx/.yyyx/.y..x/....y Broken tail
u a9 .zzx/xxyxx/xy..xy/....y/....x Sloped tail
v b5 ..X/.KX..z/...zxy/..zxy/.zxy/xxxy/yy Lightning tail
"""))
draw(1291,1398,[tails,beast,sail,roo],"""
oq-la hrgny cs-c dqdbe
fqhj1 qsgdg afd mrgm ogdll
eofm cg-c isdk rpjm3
ottk irih
vggn7 rrei lfdk cice iqrk
kedf fgla jtae qrfm bqgj
asca oadm kgfk ptcl tqgn
ifdl dsfm ftck4 btia7 qbbl
roam lrfl hrdi cgta
lfgh
oqag prcd hegb tssm
bk-l
dfgh vabn ikgi ckda tsgn
rthla fqah uqem4 ohgc lang
rdhg3 kqcfv cgmk lhdc opa n
orba qsqby cddk7 hs-hy grdl7
bpgfy fgda lekb qpch4 csak
eder phgi lb-k txgf
grhn bqgi hrbc itfk7 jqel ikhhy
ljce borl faam4 nrib ohgm
okfm4 dsle jriav iash bgn
krhi pgeo gqae7 ipcm jrdj
or-h7 qkij umdg vkan ahiy
prcl tquf lf-h fthn7
cesk jtfgy okgf7
""".replace('afd ','af-d ').replace('lang','la-h').replace('opa n','opan').replace('qsqby','qsqby').replace('eder','edek').replace('txgf','ttgf').replace('bgn','bggn').replace('pgeo','pgen').replace('umdg','umdc'))
save()
