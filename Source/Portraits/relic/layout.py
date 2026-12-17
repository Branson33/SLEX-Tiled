import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent
from pigment import ANSI,HEX
from paws import TONES
models=list(map(json.loads,open(here/'list.jsonl')))
notes={}
def plate(text):
 d={'0':('',0,0,['.'])}
 for line in text.strip().splitlines():
  key,n,x,y,p=line.split()
  assert key not in d
  d[key]=(n.replace('_',' '),int(x),int(y),p.split('/'))
 return d
def flip(d):
 return {k:(n,16-x-max(map(len,p)),y,[s.ljust(max(map(len,p)),'.')[::-1] for s in p]) for k,(n,x,y,p) in d.items()}
side=plate("""
a sickle 1 1 ..xx/.z/yx/Ax/.yx/..yxx/...yy
b fin 0 4 z/xz/xxz/yxxzx/.yxzx/..yyy
c curl 0 7 ...xxx/.yyxx/yzx/Azx.z/.Azxx/..AA
d falling_beads 1 8 ..zx/.zyy/.y/...x/zx/.y
e sparks 1 3 .N/WNW/.N/..B/...N
f feather 0 1 NZ/ZPZ/.ZPZ/Z.ZPN/.PZPxx/..ZPPx/...RR
g bat_wing 0 2 ...z/.zxxy/zxSyxx/xSSyS/xyAyy/A..A
h hook 0 3 ..yy/.xxzy/.x..y/.zy.yx/..A.yy
i splinter 1 1 .O./.ZP/.P/.x./..y/..yx/..Ay
j maw 0 6 .zxx/Oxxy/AnA/..A/.OANx/..yxxy/...Ay
k boulder 0 6 ..QQ/.QORR/QRQx/RAxy/.AAx
l crescent 1 5 .zx/zx/xxy/xxxy/.yxx/..AA
m smoke 0 3 .x/...x/..yx/.zxx/..Ayy/z...y
n thorn 0 8 ...zz/.zxx/xxx/xy..x/y
o orb 0 5 .xx/zNxxy/xxxy/.yAy
p slab 1 5 .zzx/xxxy/xzxy/xyxx/xyxy/AyA
q wisp 0 8 ...xx/.xxxy/zxy/xA/.z/..y
r thread 0 3 zz/x.z/x..x/x...x/.y../..y
s slime 0 8 ...zx/.zzxx/zxxxy/xy.y/A..y/...z
t paired_spines 1 3 z..y/xz.y/.xxy/..yy/zx.x/.yyx
u leaves 1 4 G./FG./.FGG/G.FF/.GFx
v vent 1 5 PZRP/QRQx/AARy/ZPQx/RARy
w silk 0 3 Z/PQZ/P.Pxx/P..PX/QRQxy/Q..PR/.R..Q
x facet 1 5 ..z/.zzx/Nzxy/zxxy/.xyA/..y
y candy_twist 0 5 z../zx.y/xxzx/yxxx/zy.y/z..A
z motes 1 6 z/....x/..y/...N
A tusk 0 8 ...xx/..zOx/..LJ/.OQ/NO
B tongue 0 7 ...Y/.YYU/DUU/.Y/.UUY/...D
C rib 1 2 .OOQ/O..Q/Q.OOQ/Q..Jx/.OOQ/...J
D icicle 1 6 ..z/zxxy/zZP/.ZQ/.P/.P
E scroll 0 5 .XXJ/ONNOJ/OGQO/ORDO/OQQO/ONNL/.XXJ
F flower 0 2 .II/.UI/UHXI/.IU/.F/..F/..Gx
G wave 0 3 .zx/zNxx/x.yx/..zx/.xxyx/zxyA
H halo 0 2 ...H/.XX/X/X/H/X...x/.XX..x
I coal 0 4 .D/C.H/CX.C/DHCD/.YDx/..Yx
J craw 0 8 ..xxx/.zxxy/.x..A/xA/xy./.y
K chain 0 7 ...OP/..QR/.OO/O.Q/.Q/.P/P
L lancet 0 4 N/ZP/.PR/..Qx/..Xxy/.HX.A
M net 0 6 .O.O/O.QQx/QQ.O./Q.QQx/Q.O.R/R
N tuft 1 2 .z/zxx/zxx./.xzx/..yx/...x
O pearl 1 9 .zz/zNxxy/.xyy
P drip 1 6 ..zx/.zxx/.xxx/.yA/.x/.y/./.z/.x
Q hammer 0 2 .QPP/QZPQR/RPQPR/.J/.X/.J/.Lxx/..Ay
R bolt 0 2 H/CH/.X/.XHX/...X/....H
S shield 0 6 .XHX/XZPZK/XBPBK/KPZPK/.KPK/..J
T blade 0 2 N/ZP/ZQ/.ZQ/.ZP/.XHX/..Jx/..AX
U claw 0 4 N/.O.Ay/L.Qx/LQxx/.xxxy/.yyA
V cup 0 5 .H/XXXH/.KX/.J/..Lxx
W wand 1 2 .N/WNW/.W/.K/.J/.K/.Lxx/.Ax
X crossbow 0 3 .K/.KQ/.X.Q/HX..Q/KLxxQ/.X.Q/.KQ/.J
Y bottle 0 4 .KX/.ZZ/.QP/ZGWZ/PFGP/.PPx
Z club 1 5 .zxx/zxxy/yxxy/.Ayy/..yx
""".replace('AnA','AOA'))
base=plate("""
a booted_stride 3 9 ..xx..yy/.xx....yx/.yA....xy/.y......y/zxy....zxy/AA......AA
b plinth 3 9 .xxyyxxx/.AAxxAAy/ZZPQQPPQQ/PRRRPPRRRR/RARAAAARRA
c curl 4 9 ...xxxy/....xzxy/....Axy/..zzxy/xzxxy/AA...xy
d drip 5 9 .zxxxx/..xyyx/..x..y/..y/.../..z
e sting 5 9 xxxxx/.xxy/.yx/.zy/.x/.A
f pool 1 10 ..xzxxxxyxx/..zxxxxxyxxy/.zxxxyxyyAyxx/xyyAAyyxx..Ay/...xy
g gas 4 10 xxxyxxy/..zxxxy/..xxy/.zx..y/x.../..x
h hanging_teeth 4 9 OxxxyxyQ/LOOOOPOQ/.OQ.OQ.O/.Q..O/....Q
i coil 3 9 ...xxxy/...AAyx/..zzxxxyy/.zxxy.zyxy/.xyyxxxxyA/..AyyyyA
j bristle 3 9 ..xxxxyx/.xxzxyyxx/.y.zxAy.x/x..yx....y/....y
k stone 4 9 .xxyyxy/.QxPxyxx/OPRQRRxx/QRRARAAR
l plates 4 9 xzxxxxxy/.xyyxxy/..zzxx/.xxyyyx/.AAAAA
m tentacles 2 9 ..xzxxyxx/..zxxyxxx/..x.yx.x/.xy.yx.xxy/x...Ax...xy/..y..x..y
n bubbles 4 9 .xxyxxx/.yxzxx/..y.x../z...yy/......x
o stem 4 9 ..zxxxy/...zxy/...xy/..zxxy/zzxyxxyy/.y..y.y
p skirt 2 9 ....xxyx/...xxxyxy/..zxxxxxyy/.zzxzyxxyyy/AyyxyyyxyyA
q wisps 2 10 ..xxxyxxyx/..zxxy..yx/.xyx./.x..x.y/x...y
r stalactites 3 9 zxxxzxxxyx/xxzzxyxyxy/y.xy.xyy.y/..y...x/......y
s star 3 9 ..xyyxx/.xx.xxyx/xx.zxxy.xx/..y.yy....y/....x
t thorn 4 9 .xxzxxx/..yxxy/..yxy/..Ax/..y/.z
u clawed_feet 2 9 ...xyyyx/..xxy.yxy/.yy....xy/.y.....y/OOx...OOQ
v double_coil 2 9 ...zxxxx/..yxxxxxx/.xyzx.zyxy/..zx...yx/..yyyxxxxy/xx......yy
w web 3 9 ZxzxxzxpxQ/xPQZQPxQxP/.QP.x.PQP/.Q.ZP..QR/...PP
x kite 5 9 .xxxxx/zxxxxy/.xxxy/..zy/..x
y stalks 3 9 ..xxyxx/...x.xy/.z.x..y.x/x..x..yxy/x.xy...A
z droplets 4 9 ...xxyx/...yxxy/..x..y/.......x/.x
A lunge 2 9 ...xxyxx/..xxR.yxx/..KA...Rx/..J.....JX/.KK.....XA/AA
B trousers 4 9 .JXXKK/.xxAxy/.yx.Ay/.J...J/.K...J/AAA..AAA
C sabatons 3 9 ..QRQQR/.PRR.RR/.KA...X/.P....R/NOQ..QPPQ/AAA..AAA
D high_boots 4 9 .xxXxy/.yx.xA/.xA.xy/.QR.AQ/.RP.RP/PP.A.PR
E raised_knee 2 9 .xzxxxxy/.KAx.Axx/.R...yx/RR...Rx/.....Q/....ARR
F shoes 4 9 xxyxxy/.xA.xy/.L..J/.K..J/zNO.xZO/RAA.RAA
G spurs 3 9 ..xxyxx/.xx..yxx/.P....P/AQ....RA/XR....RX/A.A..A.A
H tailcoat 3 9 .yxxxxy/.xRyxRy/.xJ.yJxy/xQ..yQ.y/xR...R..y/RR..RR
I robe 3 9 ..zxxxx/...xyxy/..zxxyxy/.zxxxyxy/.XKXXXKK/zxyy.Ayyx
J kick 1 9 .PPxxxxxy/P.P..yxxy/A.....yx/......Py/.....PR/.....AA
K mantle 2 9 ...xxxyy/..zxxxxyx/.zxyxyxxyy/.xyxxxyyxyy/xXKXKXKXKXXy/Ay..y...y
""".replace('zxpx','zxPx'))
top=plate("""
a horn 5 0 .O/.L/.xy/.xxy/..yx
b bulb 6 0 ..xx/.zNxy/.xxxy/..yy/...x
c crown 4 0 H...H..H/XH.XXX.X/.XXKXXX/.XHDHXK/.JJJJJJ
d vapor 4 0 ..x/.....x/..x..yx/.xxxxxy/x...y
e spark 6 0 ...N/..WHW/...N/x
f flame 5 0 ..D/..C.D/.CHCD/DCXHD/.CDY
g antlers 3 0 Q..O.....O/OO.O...Q.O/.OOQ...OOQ/...Q..Q
h hooks 3 1 xx....xxx/x.z..z..x/.xy..yxy/..xx..y
i crystal 6 0 ..N/.zZx/zZxxy/.Zxy/.xy
j gem 4 2 ..zXXH/.XHXJXK/XKXJ...J
k ridges 3 1 ...x.x./.z.xzx.x/.xzxxyxyx/yxxyxyxyy
l leaf 5 0 GG....F/FGG.FGF/.FFGFG/..FKF/...J
m mushroom 4 1 ..xxxxx/.zNOxxxxy/zxxxxzxxx/yyAyAyyyA
n bud 3 1 .x...x/.xzx.xxzy/..xy.xy/.yyxyy
o hood 3 1 ...xxxx/..zxxyyx/.zxx....y/.x..x..yy/x........y
p slab 4 1 .xxxyx/.zzzQxxR/xyyAyyxR/QPRRPQQR
q plume 6 0 ...zxx/.zzzx/.xy/..y/..A
r ring 4 0 ..XHHX/.X....X/X......X/.X....X
s spire 5 0 ...z/..zx/..xx/.xxxy/yxyxxy
t thorns 3 0 z....z..z/.x..zx.x/.xx..yx/..xxyyx
u halo 4 0 .XHHHHX/X......H/.XKKKKX
v vent 5 1 .PRPRQ/.QRPRP/PQQPPQQ
w eye_stalk 5 0 .xxx/.NADy/.Yxy/..xy/..yx
x chute 4 1 .x....x/.zx...xz/..z..zy/..xyyx
y rocks 3 1 ..QOQ/...QR.QQ/.RQPRQRRR
z wisp 5 0 ..x/.x/...y/..xx
A circlet 5 1 .XXHXX/XJXDJXX
B hood 4 0 ....xx/..zxxxy/.zxy..y/.y.....y
C horns 3 0 O........O/.Q......Q/.LQ....OQ/..J....J
D bandana 7 1 ...CC..C/YDDDDCC/....Y..Y
E tuft 4 0 .x.x./.zxzxx/.xyxyxy
F loops 2 1 .xx......xx/x.z.....z.x/.xxy...yxx
G mask 5 1 ..X/XHXKXH/X.JJ.X
H spikes 4 0 ..P.P./.ZP.PZ/.RP.PRQ
I veil 3 1 .zxxxxxxx/.xyy..yxy/.y.....xy/.x......y/x.......yy/x........y
J beret 4 1 .xxxxxxy/zzxxzyy/..AA
""")
face=plate("""
a slit 5 6 .AAA/AYNDA/.AAA
b snarl 5 6 NA..NA/.A..A/AOAAO/..YY
c gaze 5 5 .AAAA/ANZDNA/ANAAYA/.OQRA
d glower 5 6 zA..Az/AHAAHA/.y..y/..AA
e cyclops 6 5 .AA/ONZA/NAAO/RAAR
f grin 5 6 W..W/A..A/.AAAO/.LOOQ
g glare 5 6 AA..AA/NDA.AH/.A..A
h mask 5 5 AZAAZA/AWAAYA/.AAAR/..OR
i squint 6 6 A..A/HAAD/.AA
j gem_eye 6 5 .Ay/ANHA/ADDA/.AA
k downcast 5 7 AA.AA/.W..W/..A
l skull 5 5 .OONQ/OAAQAO/.AROQ/.OAOA
m horde 5 5 NA.ANA/.AQ.A/.NAAY
n gills 5 5 ..AAA/.ANZA/.AAA/yy.zz
o maw 5 6 Z...Z/AAAAAA/NOAYAO/.YYY
p crack 6 5 .A/..Ay/.yA/.A/..A
q glyph 6 5 .zxx/Axz/xzyA/yyx
r tooth_gate 5 6 AOAAOA/AAOAAA/.YYYO
s seam 5 7 ..AAyA/AAyyz/z
t fangs 5 6 .AAOA/AYAAAY/.O..O
u rune 5 5 ..H/.XAX/XA..X/.KXK/..J
v lattice 5 6 AOAOQ/OAOAQA/.QAOA
w swirl 5 5 .zxxy/zx.yN/x.zxA/yxAy/.yy
x chip 5 6 .zZ/.xyy/y...x
y jaws 5 6 ..yAAA/yAAOAO/AOO..Q
z mark 6 5 .zQ/.zQ/..A/.x/AA
A holes 5 5 .A.A/.y.AA/x.A..y/.A.y
B spiral 5 5 .zzzz/zyyyz/z.zAy/zzzyy/....y
C puncture 5 7 .AOA/AOAOA/.YYY
D claw_marks 6 6 .P.z/z.Q./.y.A
E stamp 6 5 .A./AXA/XAXA/AXA/.A
F cross 5 6 .O..O/..OO/.R..R
G heart 5 5 .DD.DD/DDUDDD/.DYYD/..DY
""")
hero=plate("""
a mail 4 6 .zxxxxz/.yzxzyy/.yxxxxy/..xzxxy/..yXHyy
b brigandine 4 6 zxxxxxxz/yxQxyPxy/.xzyyQy/.xyPxxy/..XXKX
c robes 4 6 zxxxxxxy/.zQAzxy/.xxzxy/..xyxy/..XXQX
d stripes 4 6 .zxzzxx/.OOOOOO/.xxxyyx/.OOOQQO/..xxyx
e armor 4 6 zPZPPQPx/xPQPPQRy/.xPQRxy/.yyXxy/..QQQR
f coat 4 6 ..xxxx/.zXxyXx/.xxXxxy/.yxXXxy/x.xyxy.x
g mailcoat 4 6 zyzzxxxy/yxXyxXyy/.xQQQxy/.yRxxx/..JJXJ
h corslet 4 6 .xxxxx/.zxNOxy/.xzQxyy/..xXXx/.xyyyxy
""")
head=plate("""
a braid 4 1 .yyyyy/.zzxxxy/yxLNLxxy/xLALLALx/xKLXLJ.y/.xKJLy.y/..xyy..x
b helm 4 1 ..xxxy/.zZPxxy/.zxPxxy/RRRRRRRR/.ANAANA/.xyxyyx/..yAy
c rogue 5 1 ..xx/.zxxx/zxxyyy/xNLLLy/AZAAYA/.KLLy
d locks 4 1 ..zzz/.zzxxx/zxLOLyx/xKALALxy/x.LJL.xy/y..y..yxy/y......xy
e beak 4 1 ..xxxx/.zzxxx/.xLLOLy/OKALALOQ/.AQQQRA/..POPR/..O..Q
f tentacles 4 1 ..xxxx/.zZxxxy/.zxxxyy/.AHAAHA/..xxyx/.xyxyyx/.x.y.xy/x..x...y
g eyeshade 4 1 .zzxxx/.xxyyxy/.LNLLOK/.AWWAAY/..KLLJ/..JAJ
h elder 4 1 ..QQ/.OONQQ/.OLLLKQ/.OALALQ/.OLJLOQ/..OOQQ/..QOQ
i veil 4 1 ..yyy/.zxzxyx/.xLLLKy/.LAJALy/.xxxxxy/.yyxxyy
j robot 4 1 ..RZZP/.PQRQPR/.QZZZPR/.ARRRAR/.RPQQRR/..RAAR
k ears 3 1 ...xxxx/..zxxxyx/K.xLLLKy.K/.LLALALLQ/..KLLKyx/...JLy.y
l plaits 3 1 ...xzy/.zyxxxyy/.xxLLLyxy/.yLALAL.y/.x.KLL..x/y...J..x/y......y
m tusks 4 1 ..yxy/.zxzxyy/xxAxHAxy/.xxxyxy/.ONAAOQ/..yxyy
n widow 4 1 .xxxxxy/.xLxxKy/xLOLyLKy/xLALALyx/y.KLL..y/..JJA..y
o crest 5 1 ..x./.zzyy/xxLLOx/AAALLy/.LKAxy/.yJA
p visor 4 1 ..QQQ/.ZPZPQR/.PQXQPR/.AHAAHA/.xPPPxy/..yRy
q curls 4 1 .xxxzyx/zzzyxxyy/xxyLNLxy/.xALAKy/yxLLJyyx/.y.xy..y
r witch 4 1 ...xxy/..zxxyy/zzxxxxxxy/.xNALALx/.yLLKJy/.x.yy.x
s mystic 4 1 ...N/.zXHXK/.xLOLKx/.AALLAy/..KLOJ/.yyKxy
t monk 4 1 ..LLLL/.LNLLLK/.LLLLLK/.LALALK/..KLLJ/..JAJ
u shock 4 1 .x.x.xx/xzzxxyy/.zxLxyyx/.LALAKx/.xLLJLy/..yAA
v phantom 4 1 ..zyyx/.zzxxxy/.xAAANy/.AyAHAA/.xAAYAy/..yAyy
w band 4 1 .xxxxy/.zyzyxy/XXXXXXK/.LAALAK/.LKLLJ/..AJA
x brim 3 1 ....xx/...zxxy/..zxxyxy/.yxxxyxyy/..LANALK/..KLJLy/...yAy
y seer 4 1 ..XXH/.xxXzxy/.xAAAAy/.AANBDA/.xAAAAy/..yyxy
z split 4 1 .xyx.xz/.zzxxyy/.xLLxKy/.LAxyAy/.KLLxyy/..Jyy
""")
def draw(m,stamps):
 ink=m['design']['inks']
 x=ink[0] if ink else ANSI[m['color']]
 y,z=TONES[x]
 if x=='N':y,z='P','Z'
 if x=='A':x,y,z='R','A','Q'
 tint=str.maketrans('xyz',x+y+z)
 p=['M']*256
 for n,a,b,rows in stamps:
  for j,row in enumerate(rows,b):
   for i,c in enumerate(row.translate(tint),a):
    if c!='.' and 0<=j<16 and 0<=i<16:p[j*16+i]=c
 return ''.join(p)
def setart(index,body,codes,*,people=False):
 for i,code in enumerate(codes.split(),index):
  if code=='-':continue
  assert i not in notes,(i,code)
  if len(code)!=6:raise AssertionError((i,code))
  parts=[body,side,flip(side),base,head if people else top,top if people else face]
  try: st=[p[c]for p,c in zip(parts,code)]
  except KeyError:raise KeyError((i,code))
  note=st[0][0]+' with '+', '.join(s[0]for s in st[1:] if s[0])
  stamps=[st[k]for k in (3,1,2,0,4,5)]
  notes[i]=[draw(models[i],stamps),note]
def H(i,code):setart(i,hero,code,people=True)
coin=plate("""
a flat_shilling 3 4 ...zzxxx/..zNHxxxy/.zxyyyxxxy/zzyxxxxyxy/zxyxxxxxyy/xxyxxzxyyy/.yxxxyyyxy/..xxxxxxy/...AyAyA
b tilted_obol 4 3 ...zzxx/..zNzxxy/.zxxyxxyy/zzxxyyxyy/zxyxxxxyy/xyxxxyyyy/yxxxyzyy/.xzzzxy/..yyyA
c square_token 3 4 .zzzzzzz/zzxyyyxxx/zxyxxxxyxx/zxyxxxxxyy/zxyxxxxyxy/xxxyyyxyxy/.xxzzzzxyy/..yAyAyAA
d penny 4 5 ..zzxx/.zNxxxy/zxyxyxxy/zxyxyxxy/xxyyyxxy/.zxxxxy/..AyAy
e chipped_doubloon 2 3 .....zzzx/...zzNxxxy/..zNxyyyxxy/.zzxyxxxyxxy/.zxxyxxxyyxy/xxxyxxxxyyx/.yxyxxxyxyy/.yxxxyxxxy/..yxxzzzy/...AyAyA
f medallion 4 3 .zzxxxy/zNxxxzxy/zxyzyyxy/zxyxxxyy/zxyxxxxy/xxyxyyxy/yxxxyxxy/.yyzzxy/..yAyA
""")
H(0,'aWYDaE')
setart(1,coin,'dz00ep')
H(2,'fTZAco')
H(3,'bQEIfC')
H(4,'cTTGkq')
H(5,'gVLHhc')
H(6,'eSZClA')
H(7,'hfgJdF')
setart(8,coin,'b0e0ju')
setart(9,coin,'ahhc0a ekkytj fppIoE dpzf0b bmmguh eptbsi apmbdj frZHqk ctvx0v d00z0q')
setart(19,coin,'bONibB czr00y efpxld aKAhpf cwgd0m cssf0t bwrx0i dPsd0j eABfkr efgldk')
setart(29,coin,'cxxp0u bxivsz dNob0c aHdi0w egghnj ckbkyd dzs00s aPPg0e d0k00C aEtj0g')
setart(39,coin,'fkzecj dbf00a dscg0x ekkcyu a0sfyk cwruxa awOf0q dk00yx flZuqc fsspcf')
setart(49,coin,'akmydc cfngow bieuej cmPg0a atlicb fbxexn dntfpj cz0o0e bfbuxg dzccog')
setart(59,coin,'ehhIpb aPdigq flNxok cgwoEj ctpksj dm0nei bkkifh aupflb dbm0dc d00c0p')
setart(69,coin,'eQcinq brwccE cdzx0m effkqy fpQHcn cwbfsh efgxid bPsijd bmqcua aKQv0i')
setart(79,coin,'dpzfnc bmhrdn dkzj0f crfxji dzw00C c0mxob')
def finish():
 json.dump({models[i]['key']:v for i,v in sorted(notes.items())},open(here/'art.json','w'))
 print(len(notes),'last',max(notes),'missing',sorted(set(range(max(notes)+1))-set(notes))[:30])
 if len(sys.argv)>1:
  from PIL import Image
  s,e=map(int,sys.argv[1:3]);grid=Image.new('RGB',(180,18*((e-s)//10+1)),'#202b33')
  for i in range(s,e+1):
   if i not in notes:continue
   pic=Image.new('RGB',(16,16))
   pic.putdata([tuple(bytes.fromhex(HEX[ord(c)-65]))for c in notes[i][0]])
   grid.paste(pic,(18*((i-s)%10)+1,18*((i-s)//10)+1))
  grid.resize(tuple(v*5 for v in grid.size),Image.NEAREST).save(here/'view.png')
food=plate("""
a apple 3 2 ....GFGG/....JFF/.zzxJxzx/zNxxxxxxxy/zxxxxxxxxy/xxxxxxxyyy/xyxxxzyxy/.yxxyxxyy/.yxyyxxy/..AA.AA
b wrapped_loaf 3 3 ..xzzxx/.zxxxNzxy/zzOxxOxxxy/zOOOOOOOyy/xLLKJKJKxy/yyOQOOQOy/.Nxxyxxzy/.xzxxyyy/..AyAyA
c cream_pie 2 4 .....O/..NOONOONO/.ZOLNOONLLQ/OONOLLOOOLOQ/XXXXXXHHXXXK/KXKXJXKXKXKJ/.zzzxxxxxxy/..AAAAAyAA
d skewer 5 0 ...J/..zzx/.zNxxx/.zxxyy/..yyy/.ONNLK/.OLLKJ/..KKJ/.WWGGF/.GFFFA/..FFA/...J/...J/...J/...J
e hot_sauce 5 1 .YYYY/.DDDD/.JKKK/.zxxY/.zNxY/zZxxxy/zxxxxy/HXHHXK/LNOLLO/XHXXKJ/xxYYxy/AYYYYA
f dumpling 4 5 ..zzxy/.zLLKxy/zNLOLLxy/zxLJxxxy/xxxxxxyy/.yxxyxy/..AAyA
g layer_cake 2 3 ....HC/...OYOOON/.zOOOONNLL/NOOLLOLLOOQ/OXXKXXKXXKJ/LLONLLLOONQ/zxxxyxyxxxy/ZZQOQQQOQQQ/AyyyyyyyyyA
h roast 2 4 ....zzxxx/...zNxxxxxy/..zxxxyxxxy/.yxxyyxxxyy/OQyxxzxyyy/OO.yxxxyy/...AyyyA
t willow 2 1 ....FGFG/.FGGFGFFGFG/GFFGFJFFFFG/GF.JKJ.JGF/G..JKJJK.F/F..JXKKJ..F/...JXKJ...F/..JKJKJ/F.KJKXKJ/..JKJJKJ/.KJJKJKJJ
""")
setart(85,food,'d00o0q eTLAsd c0000t aWEFdj gTLCph bDDsgg a0000x hQZApb bVZHFf gSLCpf awwGln fZWDbf bFTFnc tuuogd eII0fg')
setart(100,food,'cwWFlc ebit0r bTLGnB hAIKfc fpz00b f0zcaj bpz00d aKtmoe fd0c0q Gmmfdi'.replace('Gmm','gmm'))
setart(110,food,'f0ox0c brMjoa gpkbpr akGibf fptx0a ehhc0g ckQukc awrwln c0x0ig bnltoi')
setart(120,food,'fm0x0c hKrcog aYzxgk cvtvke btpv0n fw0zbs hbSteg cPdibo fpz0je gvtbki')
setart(130,food,'ffv00v f0sf0i aQJuaf fp00kd bs0c0k cxxiqs gkkfym aPqila cwfmdv f0mn0e')
setart(140,food,'h0000x hpZAmu fbh00k fN000n c00f0b aPdoib fzof0C bnsxeg gkkerp hnmtdi')
setart(150,food,'bggshz akkuok fwmndb hPsapc erbwja bBAiht aWRHhf enoeug fz0f0n fyz0Gf')
setart(160,food,'e0po0E agbghq fbb0si cxxe0B btpf0r fkkk0f cppt0d bvwCvf fmmq0a gMwgwc')
setart(170,food,'aHxbje hvvtyr gtwtpC f0jc0i h00x0k bCvkgy f0mc0x apICto f00d0t fO00zj')
setart(180,food,'byyfmq')
blob=plate("""
a dome 2 4 .....zzxx/...zzNxxxxy/..zNxzzxxxxy/..zxxyxxxxy/.zxxyxxxxxy/.xxxxxxyyxxy/zxxyxxxzxxxy/yxyxyyyyyxxy/.yyAyy..yyy
b slime_drop 4 3 ...zz/..zNxx/..zxxx/.zxxxxy/.zxyxxy/zxxxzxxy/xxxyxxxy/yxyyyxyy/.yxxyxy
c pool 2 6 ....zzxx/..zzNxzxx/.zxxxzNxxy/zxzyxxxxxxy/xxxyyyxxzyxy/yxxxyzyxxxyy/.yyyAy.yy
d bead 4 5 ...zzxx/..zNxxxy/.zxxxxy/.xxxyxy/zxxxxyyx/xxyyyxyy/.yy..yy
e ooze 3 3 ..zxxx/.zNxxxy/zxxxzxxxxy/zxxxNxzxxy/xyxxzxxxy/.xxxxyxxy/.zxxyxyxx/.yxxxyyxxy/..yyy..yy
f two_lobes 3 4 ..zx...zx/.zNxxy.zxx/zxxxxy.zNx/xxxyxyxxxy/yxyxxxxxyy/.yzxxxyxyy/.xxyxyyxxy/.yxyyy.yyy
g prayer_manual 3 5 .zzxxxxxx/zNNOOOOOx/xOQOQOOQx/xOQOQOOQx/xOQOQOOQx/xOOOQOOOx/yxxxAxxxy/..AA.AA
""")
H(181,'dYEAwJ')
setart(182,blob,'d00z0B')
H(183,'hTEGle')
H(184,'fYYFqD')
setart(185,blob,'g0000x')
H(186,'aLRBog')
setart(187,blob,'cO000s')
H(188,'cWUFnd')
setart(189,blob,'eGPfuu')
H(190,'gIZEtD')
H(191,'aZZAu0')
setart(192,blob,'aUlfcb bxxf0q')
H(194,'eTvCjH')
H(195,'cURmyr')
setart(196,blob,'dk000f aAjvgv bKkcyi ffgmdd dh0coj aGgb0a ekpHkj bchaii'.replace('bchaii','bchihn')+' d00cok evjx0c')
setart(206,blob,'d0m0op afkkyb bnmtzj f0k00e cszf0g aGGfzm bxx0ig atptqp dbh00k ckzxyp')
setart(216,blob,'d0sc0k fuwfla bxxtej aQqide foKjbf eiptph cAhr0a dv0x0q d00i0a bmqIdh')
setart(226,blob,'bQZBoC eh0ohf djntuC aQtKqw fxxois eFNqbe cPufld akSh0g fvvciy ergHhz')
setart(236,blob,'bkpkyv ctpfkt d0p000 f0v00r dzm00x dd0c0g bVzxdf cjLryq afm0dj btpyeh')
setart(246,blob,'eZVo0u dt0f0k fnixec bGmeeu ePsHuk aMribg dw0xqc bOoxnj cmmetn')
eye=plate("""
a scarlet_lens 3 3 ...xxx/..zOOOxy/.zNAAAYxy/zNADDDAYxy/zNDAADAYxy/zODANDAOxy/xyADDDAYxy/.xyAAAYxy/..xxyyyx/...yyy
b slit_orb 3 4 ...zzxxx/.zNOOLOOxy/zNOOAAHLOy/zOH(AH)HHOxy/xOLAHHALOy/xyLAAOLOxy/.xxxLOxxy/..yyyyyy
c planetoid 4 4 ..zzxxx/.zZNOOxy/zNOAAAOx/zOAWAAOy/zOABAZOy/xQAAAQxy/.xyOQxy/..yyyy
d star_gaze 2 4 z....xxx/.xzOOOLxxxy/.zNOAAAOxxxy/xNOAHHNAYxy/xyLAHHAAyxy/.yxyAAAQQy/..yyzzxxy/....yyA
e brood_eye 2 3 ...zzxx/..zNNAOx..z/.zOAAANx.zOy/zOAIUAOxxAxy/zOAAAAOy.yx/xxQOOQxxy/.xyxyyxAxy/..yxxNAOxy/....xyyyy
f blind_orb 3 4 ...zzxx/.zNxzxxxy/zNxxxxxxxy/zxxxyyxxxy/zxyxxxxxyy/xyxxxxyxyy/.yzzzzxyy/...yyyy
g powder_bomb 3 1 ....xxX/...XPX/...QQP/..zyyyxy/.zQxxxxyy/zQRxxxyxxy/zRxxAAxxyy/xRxxxxxyyy/xyRxxxxyyy/.xRxyyyyy/..yyyyyy
""".replace('H(AH)H','HAAAH'))
setart(255,eye,'cb0e00 f0en0E fRz0fB')
H(258,'eRWHyH')
setart(259,eye,'aIzkC0 eObnb0 dkkmy0 eomhw0')
H(263,'hWEGal')
H(264,'aRTHnG')
setart(265,eye,'cUVa00 g0If00 eOom00 aHequ0')
H(269,'cchmyw')
H(270,'aUcvyC')
H(271,'gLTEoD')
setart(272,eye,'ehoj00 dxoei0 cnkx00 cbz0z0 dwwf00 bptc00 akcxy0 dvrh00')
setart(280,eye,'cRdf00 c000n0 appj00 c00x00 bfk0e0 drLto0 fMwc0B cbn000 dptBv0 eOXHw0')
setart(290,eye,'afgmg0 fPdczw aptiA0 ck0x00 b0qco0 c0w000 dfv0v0 bppb00 akbj00 cP0c00')
setart(300,eye,'c0tf00 cp0r00 aGmgu0 btnx00 cO00o0 ffgw0w c0m0z0 bGsi00 f0000p axnoi0')
setart(310,eye,'ch0f00 c0ky00 dLTeC0 fpPbvr amqr00 b00ia0 aP0o00 c0bb00 dvCh00 aghha0')
setart(320,eye,'c0dc00 akQky0 emqfd0 ci0g00 fmoIdp bfbh00 c0kr00 cP0o00 cbsze0 c0mc00')
setart(330,eye,'aIIsf0 ebPd00 dntt00 fsPizq bhrj00 cfp000 c00h00 cp0H00')
fungus=plate("""
a toadstool 2 3 ....xxxx/..zzNOxxxy/.zNxxxxOOxx/zxxxONxxyxxy/zxyxxyyyxyyy/AyAAOLLOAA/...JOOLQ/...OLLOQ/..QQOLOOQ/..AQQOQQA
b chanterelle 3 3 .zZzzxxx/.zxxyxxyy/zxyyxyxyxy/yOOOQOQOOQ/.QQLOLQOR/..yOLOQ/..zLOOQ/..xLOOQ/..QOOQRR
c bracket 3 3 ...xxx/...LJyzzxx/..zxLxxxxxx/.zxxLyyyy/xxzyJKJ/.yyJJzzxxy/...LKxxxy/..zLKJyy/.xxLJJ/yyLLJJQ
d button 4 5 ..zzxy/.zNxxxy/zxxxxNxy/xxNxxxyy/yyOLLOAy/..OQLO/.QQQLQ
e mold 2 5 ....xxx/.zx.zxy.xx/.yxxxyyzNx/..xyxxxxxxy/.zzyxxzxyxy/zzxyyxyyyxyx/xyyxyxyyAxyy
f stalk 5 2 ..zxx/.zNxx/.xxxxy/.yxxy/..OLA/..OL/..OL/..OLQ/.zOLx/.xOQy/zQOQy
g spore 4 4 ..xzx/.zxNxxy/xyxzxyxz/zxxyxxyy/xyzyxyxx/.xyyyxy/..AxAA
h colony 2 3 ...zzx/..zxNzxx/..xyyyxy/.xx.OQ..zxx/zNxxyQ.zNxxx/yyxyOQ.Ayyy/.OQ.OLxzQL/.OL.zxxxQQ/OQQ.yyyxQQ
i puffball 3 3 ....zzx/..zzNOxy/.zNNxxxyy/zNxxyyxxxy/zxxxyxyNxy/xxyxxxxxyy/yyxxxxxyy/.yxxyxyy/..yOQQA/..OOTQR
""")
setart(338,fungus,'eIu0fA')
H(339,'cTUHnm')
H(340,'cXVIgm')
setart(341,fungus,'eO0z0x')
H(342,'gQSEoJ')
H(343,'aKhAqa')
H(344,'dYIBuw')
H(345,'eTvApc')
H(346,'hWLJlf')
H(347,'cYRFdI')
H(348,'fPDBzh')
H(349,'c00fyc')
H(350,'hNVGil')
H(351,'gTTBkg')
setart(352,fungus,'e0zzqx cz0000 b0000s e00f0A f00000 d0000x g0e00p h00000 aez00u i0n000 e0ef0E bq000w em0g0q')
H(365,'aWPFai')
H(366,'hgvGdC')
setart(367,fungus,'g0mf0i imqf0g')
H(369,'cQCIhN'.replace('N','n'))
setart(370,fungus,'g00ynf dv000v aptz0k bPFAld ajAo0t cptipb d0mg0c fR0xqe e0mbzk atQHoh')
setart(380,fungus,'ePsims cpp00g iPdc0e dgb00s f0nx0a avjv0l bpti0E d0mryc gp000g eptf0j')
setart(390,fungus,'bWeI0p cQcvmr g0ke0t g0mc0x eghf0d hkQkhd ik0x0w hFuybn fOoyng e0qz0C')
setart(400,fungus,'bQUA0h ckkb0k gxxx0e iGgkyc b0Ppol hbmd0j d0sx0n cEhc0d dp00sh at00ce')
setart(410,fungus,'cptvck d000oa iWTHqc gm0n0k ahrrod eztf0a dgf00e cptxiu h0k0yd irKist')
setart(420,fungus,'hPsm0t dbv00i ek0f0g f00x0q anmt0h ctp00j if0xoe bvtj0a gm0ine d00czp')
setart(430,fungus,'h0s00w itpx0t bmGxqn dnt00c akLtif cfIHdg d0p0xv gk0xzk d00r0b gx000u')
setart(440,fungus,'fmKczB bwrwng aw0x0t c0v0zg d0Dexj aqmrzt akkr0d eOoz0z itpc0y fO0rnj')
setart(450,fungus,'amqgzq dn000y hgfj0v g0k00p e0mg0x imq0zj')
grue=plate("""
a void_crescent 3 2 .....xxxy/...zxRAAA/..zxRA/...xAAA/.xRAAAyyy/xRAAAAAAxy/xRAAAAAAAy/xRAAAAyy/.yRAAA/...yRAAAA/....xyyyy
b cloak 4 2 ...zzx/..zxAx/.zxAAA/xxRAAAxy/yAAAAAAxy/.AAAAAAy/.yAAAAA/..yAyyxx/.xRAAAAyy/.yA...AA
c abyss 3 3 ....zyyy/..zRy/.zRRA/zxAAAAyyz/xxAAAAAAAA/yAAAAAAyy/.RAAAA/.yRAAAAxx/..yyAxxxy
d dusk 4 4 ....xxx/..zxRAA/.zxAAAA/zRAAAAAAy/xRAAAAyy/.xAAA/..xyAyy/...yyA
e spectre 3 2 ..zzxyxxy/.zxRAAAy/..xAAAAAAA/.xAAAAAAA/xxAAAAAy/yAAAAA/.yxRAAAAA/..xAAAyyxy/.xAA....Ay/xR...Ay
f mask_of_night 3 2 ....xxxxx/..zxzAAA/.zxAAAAx/xxAAAAAAAy/yAAAAAAAA/.xAAAAAAA/..yRAAyy/...yyAyy/..xyXyyyx/.yRxyyyAy
g dark_slipper 3 5 .......z/......zx/......xy/.....zxy/....zxxA/..zzxxRA/.xxxyA.A/yyAA...A
""")
setart(456,grue,'fXLDGh bEKEIi aIDFmb eWRBJg gvvJ0a dxx0iF fYEDFh bWKAss aGxIic d0z00t')
setart(466,grue,'eooKnj dR0x0u dk0f0j dbv00t bMwodh aROrnk cAjohv emwugf bPsf0y dv000j')
setart(476,grue,'dn00zi cGmicn fpphpE d0pc0a e00f0s btpb0v a0ccof fqmIza bPci0q dgm00k')
setart(486,grue,'cgMecl db0r0k d0Af0t brwo0a avvjkv ftptuh eUZAod cImb0y bTxKij evLtto')
setart(496,grue,'fIUuvg dt0r0f bPdomy d00eok cmGfye d0vx0q bhEoAi ewMfgo dm0o0b cAafie')
setart(506,grue,'bj0rog fvvx0k agPq0i djvr0s eImf0j bw0oza d0Kc0d dm00za cSHbcd aPsc0i')
setart(516,grue,'dbp0pa cwMicf dPd00f ehhc0k fppbGl cj0f0b d000qk avvexj dtpr0t df0000')
setart(526,grue,'bEKucd eTTukg cptk0u fLvtxo dzexqd d0xe0p appf0E dP0c0c cv0r0d eO000a')
setart(536,grue,'b0cixp dbp0qb cmmczf fhhemj aRmbug bQUAca eh0eoc dgq00b fnqtdk amnrdi')
setart(546,grue,'dx0r0F cppbte dmz00g ekkuyl bgp0pC dk0x0e b00o0g f0PCoa cgfhhb an0t0j')
setart(556,grue,'emqg0z bmci0j aqNrdl ccku0t dn00ok')
H(561,'aQVBgc')
H(562,'gUUutn')
H(563,'cYWKlA')
H(564,'bhrAoa')
H(565,'eTSGpc')
H(566,'fWZEmk')
H(568,'hLJFqa')
H(569,'gWYHwB')
H(570,'bLTAoD')
H(571,'hWEJni')
H(573,'cGGfvt')
H(574,'agUmma')
H(575,'bqGgyo')
H(576,'dPsffn')
H(577,'gooKyw')
jelly=plate("""
a bell 3 3 ...zzxxx/..zNOxzxy/.zNOxxWxx/zNOxxxxWxy/zOxxxxxyxy/xxxxyxxxyy/xxyyxxyxxy/xyyyxyyyxy/yyyyyyyyyy/.zzxxxxxx
b gumdrop 4 4 ...zzx/..zNzxy/.zNxzxy/.zxxzxy/zxxxzyxy/zxxxyxxy/xxxxxyyy/yyxyyyxy/.zzzxxx
c gelatin 2 4 ...zzxxxx/..zNOzzxxy/..zOxxxxxy/.zNxxyyxxxy/.zOxxxyxxxy/zxxxxxxyxxxy/zxyxyxyyxyxy/yyxyyyyxyyyy/.zzzxxxxxxx
d droplet 4 5 ..zzz/.zNxxz/.zxxzxy/zxxzxxy/xxxzyyy/yyyyxyxy/.xxxxx
e syrup 3 3 ....zzzz/...zNxxxz/..zNxxzxxy/.zNxxxyxxy/.zxxxyxxxy/.xxxxxyyxy/zxxyxxxyyy/xxxyyxyyxy/yyxyyyAxy/.zxxxxx
f twin_bells 2 4 ...zz...zz/..zOxx.zzxx/.zOxxxyzxxy/.zxxzxyxxxy/zxxxxyyxxxyy/zxxxyxxyxyxy/xyyxyyyxyyyy/.xxxxyxxxxx
""")
setart(567,jelly,'cGPf0y')
setart(572,jelly,'f0sf0s')
setart(578,jelly,'bntx0i chhf0b aIRjau d0wf0f bVRbox eahc0j fPsmoe b0eexs aQJIoo cptfpg')
setart(588,jelly,'ePscfq d0c00f cffppA amqrdk d00x0e dm0e0a ewMwgv bImexj aq0c0g b0m0zi')
setart(598,jelly,'dh0o0h avv0ty cKQiFt bFhcng eptuyd aEzf0k fbgf0s cGPfts dbm000 ehKc0n d0px0f dh0c0E')
setart(610,jelly,'fsd00e dm0taj d0m0uB bGIesj epvi0d fv000a d00f0g dntxzf avpAkl bPs0zc')
setart(620,jelly,'cmmgun ehrz0t aQ0f0i bmqv0b dz0rzp efLegg cvNr0t dv000r bKKb0d cwMegi')
setart(630,jelly,'aHt0pg eGYc0n d000op bbf0zs f0wx0j ahhx0f bR0tog eONEnb aUZAqi ctpv0q')
setart(640,jelly,'fOFOnd'.replace('OFO','OFo')+' d0e0zc bq0cuj cAvjgt e0mczb afbkye d0000y dk0o0g bPdoif')
mimic=plate("""
a coffer 2 3 ...zzxxxxx/..zzXxxxXxy/.zxxKxxxKxx/.yxxKyyxKxy/.AOAAOAAAOA/.A.AAAAO.AA/.AOAYYAAAOA/.XXKXKXXKXK/.xxyxxxxyxy/.yxyyyyxyAy
b wardrobe 4 2 .zzXxxxxx/zxXKxyKXy/xxKxxxKxy/xxKxXxKxy/yyKxyyKxy/AOAAAAAOA/.AAYYYAA/AAOAAAOAA/xzXxxxXxy/xyXyyxKyy/yyJ...Jyy
c purse 4 4 ..X..X/.JKXXKJ/zxzzxxyy/xxxyyyxy/yOOAAOOA/AAAAAYYA/xxxyxyxy/.yyxxxy
d casket 3 3 .XxxxxX/.HXzzxXxy/zKxxyyKxy/xKxxxXKxy/yKOAAOKxy/.AAAAYAxy/yAOAAOAxy/xKxxxXKxy/xyXyyyXxy/.yy..Ayy
e yawning_chest 2 2 ........xx/.....zzXxxy/...zzxXxxyy/.zzxxXxyyO/xxxXyyOOAA/yyOAOAAAAA/...AAAYYYA/.AOAOAAAOA/.xxxxXxxxx/.yKxxXxxKy/.yKyxxxAKy
f twin_drawers 2 4 .zxxX..Xxxz/.xxyK..Kxxy/.xyyKxxKyyx/.KOAKyyKAOK/.AAAYAYAAAA/.YAOAAAOAAY/.xxXxxXxXxy/.yKKyyKyKyy
g socks 3 3 .HXX...XHH/.KKJ..HKKH/.HHX..HXXH/.HXX..HXKH/.HHX..HXKH/.AHX.HXXKJ/.HOX.HXOOK/HXXK.XXXKJ/HKKJ.KKJJ
h boot 2 3 ....xxxxxy/....zNxxxx/....xKXKxy/....xxKxxy/....zxXxxy/..zzxxxxyy/.zNxxxyyyy/xxxyAOAOAy/yyAAAAYAAy/AAAAA..AAA
i sneaker 2 4 .....zzxxx/....zOQxNO/...zOPxRRO/..zOPxRxxO/.zOQxxxxyO/zNxxxyyxxO/xONANAONOO/YYAAYYAYAY/AAA.AAA.AA
""")
setart(649,mimic,'amUDdn bhPFoh dXWAvd g0000C hKKJ0b i0nF0k fwMElg a00z0q e0z00s bWEIui')
setart(659,mimic,'cm000a dhRk0f bkkIic cc000i afg00o eUlpob fmgqdt dK0c0y axxr0d c0wfze')
setart(669,mimic,'bAjHop dpnt0s cvvr0t cbP00n agbroB eTQugf atplkc dp0t0q c0M00j cs0o0r')
setart(679,mimic,'fPsvwm avvu0g bmGbuc eQkkga dPdczw c0i0Ab afbooe exxjiC dbg0zi bKKiwd')
setart(689,mimic,'ck0c0a dmm0zp evQrkp aGkuyh bqKAdc cF00qg cp0rja eGmtts dKJgoE cP0cxw bFuG0i')
setart(700,mimic,'fIqsdk dkkb0f cfm0ej f0m0dB bPsreC cgbf0s ch0o0f aUY0nb dvvH0g cP0o0a')
setart(710,mimic,'d0sf0x afg0oa c0wc0r c00ooa c0st0q fDDf0r dtptka b0A00o eqNrdm b0me0t')
setart(720,mimic,'aCrjoi c00f0t fvvf0v eChroc d0cvoi afqgzk bh0o0E cA0cph drhizg aSTukd')
setart(730,mimic,'bq0g0a dM0x0k a0mt0t cv0o0g c00i0a eh0jod')
pierce=plate("""
a chisel 3 2 ...zxxx/.zzNxxxyy/zxQxxxyxxy/zxQxyxxyyy/xxQxxyyxxy/.yQxxxyxy/.yQxyyyy/..zxyxy/..zxyy/...xyy/...xy/...y
b splinter 4 3 ..zzxxx/.zNxxxxz/zxzzPxxx/xxyxPxyy/.yxxPyy/..xxPy/..yxPy/...xQy/...xQ/....R
c lance 3 2 .zzxxxxxx/..zNxxxxyy/.zZxzyxyxy/yyZxyxxxyy/.yxxyyxyy/..xxyyxA/..zxyA/..yxxy/...zxy/...zQy/....Q/....R
d spike 4 4 ..zxx/.zZxxy/zxPxxxyy/yxPxyxy/.yPxyy/..Pxy/..PQy/...P/...Q
e fork 2 3 .zzxxy..zx/.zNxxyxzzxx/xxzzPxyxxyy/xxxyPyxxxyy/.yxxPxyyxy/..yxPy..xy/..zxy...y/...zy/...x/...A
f keystone 3 2 .zxxyxyxx/zzQxxyPPxx/zxQxyyPxyy/yxQxxyPxyy/.yQxxxyxy/.yyQxxyy/..yPxyy/...Qxy/...Qxy/...Py/....R
""")
setart(736,pierce,'aTBACg eYeDud bUUDbn cmgBdj fYTFpg aTKGna cTLBqb bmGodo eWiFph fvpHxg')
setart(746,pierce,'cwwAgt aUJIkb ekkr0h'.replace('ekkr0h','ekkr0h')+' ftpB0r dbP00f apvkmc btpijh e0mooc c00f0a afmezq')
setart(756,pierce,'bPd00x d0w00p dbw00i d0m00s e00f0v fppIjd dm0r0a aw0f0b cvvimc dn000a')
setart(766,pierce,'bfgp0d eww00t afpkgh dv0c0i cgfhkb aImoft bZn0zg dh000g ftpH0q egfhjo')
setart(776,pierce,'dk000b fvvexn dk0x0z d000oa dp0cld akkfpi bXXAij cpsiTd'.replace('cpsiTd','cPsitd')+' bfg00p dA0c0t')
setart(786,pierce,'egn0ng aftpvm b0cc0j dh00cE dO00og cQkIyb b0s0ze dm000f erwc0i agmtqe')
setart(796,pierce,'amqf0u brh00y d0mcgg bv000c cfd0zp fvvAso akkx0v b0R0eg cDge0b epttkv')
setart(806,pierce,'cPdiib bq0o0e afp0ka eAic0s d0jc0a b0000t f00oai aghuph dqm00q')
pudding=plate("""
a melt 2 4 .....zzxxx/...zzNxxxxy/..zxzzzxxxy/.zxxxxyxxyx/.xxxxyxyyxxy/zxzxxyzyyyxy/xxxxyxxyxxyx/xyyxyxyyxxyy/y..y.y..yx.y/.........y
b tar 2 5 ....zzxxx/..zzNxzNyx/.zxxxzxxxy/.xxxyxxyyxy/zxxyyxyyxxx/xyxzyxxyxzyy/xyyxyxxyyyxx/y..y..y...yy
c jellyfish 3 3 ....zzxx/..zzNxxxz/.zNxxxxxxy/.zxxyxzzxy/zxxxxyxxxy/xxyxyxxyyy/yyxxyxxyxy/x.yxxxy.zy/y.x.yxy.xy/..y..y..y
d clump 3 5 .....xx/..zzNxxx/.zxzxxxxy/xxxyxyxxy/xxyxxyyxxy/yx.xy.y.xy/.y.y....y
e folds 2 3 .....zx/....zNxxy/..zzxxxxxy/.zNxxzxxxxy/zxxxyxxyxxy/xyxzxxxyxyx./yyxyxxyyxxxy/.yx.yxyy.yy/..y..xy..y/...x..y
f twin_swells 2 4 ...zx...xx/..zNxy.zNx/.zxxxyxxxx/.xxxxyyxxxy/zxxxyxxxzyy/zxyxxxyyxxzy/xyyxyyyxyxyy/.y.y.yy.y.x/.....x....y
g letter_P 3 2 zzzzzzzzy/xNNNNNNNzy/yxxyyyxNzy/.xxA..xNzy/.xxA.xzNzy/.xxxzNNzy/.xNNNzyy/.xzyy/.xzy/zxzyx/zNzyx/y.y.y
h lobed_brain 2 3 ...zz...zx/.zzNxzyNxzy/zNzyxyyxyyxy/zxyxxzyxxxzy/xxzyyxyyzyxx/zxyxzyxyxxxy/xyxxxyxyzxyy/.yxxxyyxxyy/..yyy..yy
i drawstring_bag 3 2 ...zzxx/..xxxxy/...KXXK/...JxJy/..zNxxxy/.zxxxxxyy/zxxxxxyyxy/xxyxxyxxyy/xxxxzyxyyy/.xyyyyyyy
j torn_mantle 2 4 z..........z/xz.z....xz.x/xxyx.zx.xxyz/xxXzxxzXxxyy/yxxyyxyyyyx/..yxxxyyx/...yxyxy/....yxy
""")
setart(815,pudding,'d00fzk')
H(816,'eUQHmJ')
setart(817,pudding,'g00000')
H(818,'bETGal')
setart(819,pudding,'hRmeka'.replace('ka','k0'))
H(820,'gLLBlo')
H(821,'aZZEmC')
H(822,'cTLAiD')
setart(823,pudding,'iPs0eB')
H(824,'hTKDqa')
setart(825,pudding,'afplci')
H(826,'gWEDfc')
setart(827,pudding,'bmmfzb eGqfde')
H(829,'cggIfC')
setart(830,pudding,'jRnt0q')
setart(831,pudding,'bgf00r dp0c0f eAic0t a0kujg cptAah bhhtkq aPdczp cwri0b dfg0dx eKkuyd')
setart(841,pudding,'agb00f d0sx0j bmf00u d0jc0v d00o0i dbs00y f0s00d d0w00q ekkicb cvve0a')
setart(851,pudding,'bPs0lk ej0r0g amq0dp c0Ufob fptx0f d00exz aN0etj dh0f0a d00czg bGGfda')
setart(861,pudding,'dv0cxt apt00c fch0bi cLmIqg e0mq0j d0kc0i d0xr0b f00oik bAv00t d00b0e')
setart(871,pudding,'eTQHdr f0s0xq cptxkg aVWAcb bCCr0v am0rzg dm0r0p dff00a ewwmsg ffb00C')
setart(881,pudding,'aIUrpq bGsfec cPd00b bmmf0i ekntya ah0c0k d00ezp dgh00i cONjbg eptHku')
setart(891,pudding,'dbv00g bmqf0x eImyff'.replace('eImyff','eImyfq')+' ccceli dJ0o0d bAvrda aNKyje emqivp fAjigh b0mezf')
setart(901,pudding,'avAfki cppina eMwfug')
rubber=plate("""
a elastic_arc 2 3 .....zzxx/...zzxxyxyz/..zxxy...xz/.zxxy....xy/zNxx.....xy/zxxxxy...zy/xxyxxxy..y/xyy.yxxyxxy/y....yyyyy
b loop 3 3 ...zzxx/..zNxzxy/.zxy..zxy/.zx....xy/.xx....zxx/xzxxy..xyy/xyxxxyyzy/y..yxxxy/...xyyy
c stretched_ring 2 4 ....zzxx/...zNxxxy/.zzxxzxxxy/zNxxxyyyxy/xxxxy...zxy/yxxy....xxy/.yxzy...xy/.yyxxxyxy/...yyyy
d band 4 5 ...zzx/..zxNxy/.zxy.zxy/.xxy..xy/zxyx..zy/xy.yxxxy/y..yyyy
e figure_eight 3 3 ..zzx...x/.zNxxx..zx/zxy..zyzxy/zxy..zxyx/.xxxxxxyy/.yyxxxxy/..zxxxyy/..xy..xy/..yxxxyy/...yyy
f spiral 2 3 ....zzxx/..zzNxxxxy/.zxyyy.yxxy/zxy..zx..xy/xy..xNxy.zx/xxy.yxxy.xy/yxy..yy.zxy/.yyyzzzxyy/...yyyyy
g river_asp 2 2 ..zzxxx/.zNAxxxy/DxxOOxxy/..yy..xx/.....zxy/...zzxy/..zxxy/.zxxy..zzx/.xxxxyxxxyy/..yyyyy..xy
h whip_snake 1 3 ........zzxx/.......zxAxxD/..zzxyyxyyy/..xyyxxx/..xyAyy/...zxxx/....yxxyy/xx...yxxy/zyxxyxxyy/.yyyyyy
""")
setart(904,rubber,'eWhIAm aYLDqg cTKBCj bLWApd fT0Jqf aIIHfg g0dc00 h0Pf00 bWDIoc cKmEda')
setart(914,rubber,'eKqHzk fKmKdC aJvBGd bLJAcg cEVHEc fETIoi aYEBnl eTvHcb eLSCag bTLHnb')
setart(924,rubber,'cGW0cg atpxkb bWRAef cAjoot d0z00k bKrfae aAjfpr fxx0ij eqmgzh cp0f0c bkk00j')
setart(935,rubber,'aP0o0d eCUunc fww00i dP0o0a bvvf0b dw0r0k cwMb0u afv0kg eptl0v bfgq0y')
setart(945,rubber,'d00xqj ev000b fkkc0r bhho0y d0c0ie cptr0k d00xba bmqIdt aGdi0f d0vo0a')
setart(955,rubber,'dp0e0C cWQjEp fhhc0s akkkyq eMwivB cImIfg bP0c0g awr0md d0kr0n dshx0e')
setart(965,rubber,'fCaecd bPsIlj d0w0zi cvGx0f eww0qg aptikl b0mIdp dqmczb d000na ehrB0t')
setart(975,rubber,'c0Kfoq amqrzg bPsc0b atpf0d bvpxtc fNmrdi cv0o0j d0ko0a apPfkt eTUBCx')
setart(985,rubber,'fptivq aPRAgi bmqH0i dbf00f ch0xot dPdczn dt0ejj ckk00F dm00zk dk000x')
setart(995,rubber,'efOmbh cGmrdt dfp0jk')
rust=plate("""
a rust_shell 1 4 .L.....zzxx/K..K.zzxKxxxy/.KK.zNxxyxyxyy/..JKxxyxxyxxyy/...Kxyxxyxxyxy/...Jxyxyxyxyy/..KJKyyxyyyyxy/..J..JK..JK..J/.....J....K
b copper_mite 2 4 X.X..zzx/.K..zNKxy/.JKzxKxxyy/..xKxxxKxy/..Kxyxxyyy/..Jyxyyyy/..K..J..K/.J..K..J
c hooked_beetle 1 3 ...K/..K...zzxx/..K..zNKxxxy/K..Kzxxyxxyxy/.KKKxxxyxxyxy/..Kxyxyxyyyxy.J/..JxyyxyyKJKJK/..K.JK..J...J/..J..K..JK
d plated_weevil 2 5 K....xx/.K..zNKxy/K.Kzxxyxxy/.JKxKxxxyy/..JKxyyyy/.K..J.J.K/.J.K....J
e rust_fiend 2 3 .X....xxx/K..X.zNKxyy/.K.Kzzxxyxxy/..KJxxyxyxy/...xxxyxyyy/..JKxyzxxy/..Kyxxyxyxy/..JKyyyKKyyK/..J.J.K.J..J
f twin_carapaces 1 4 .X...zz..zx/K..KzNxxyxKxyy/.K.KxKxxyxyxxy/..JxxKxyyxyyyy/..KyyyyKxyyyy/...KK.J...JKJ/..J...K..J..J
g brass_R 3 2 zzzzzzzxy/zxyyyyyxy/xx....yxxy/xy....yxxy/xy...yxxy/xxxxxxxy/xxyxyxy/xx..yxyy/xx...yxxy/xy....yxyy
h barbed_armor 1 3 ...X...zzz/.X.K..zxKxy/..KK.zxKxxyy/K..KzxxKxxyxy/.KJxKxxKxxyyy/..Kxyxyxyxyy/...Jyyxyyxy/....KJyxKJ/....JJ..JJ
""")
setart(998,rust,'bT0E0k hYSIpd aWTDqg eLRBJa cXYHso gfb00x bTLAcg eQZAht hXxFig atpHcd')
setart(1008,rust,'cvVIco eWYGlf afgj0m hWTBpg cTLSqd'.replace('cTLSqd','cTLHqd')+' eTJAgb bRmAdl hGmIek aTKGAd cUZBgo')
setart(1018,rust,'fvEAvf bQZA0j')
bare=plate("""
a footless_carapace 1 4 .X...zzxx/K..KzNkxxy/.KKzxxKxxyy/..Kxxyxxyxyy/..xxyxxyxyyy/..Jyyyxyyyy/...KK.JJ
b shelled_larva 2 4 X..X..zx/.K.K.zNxxy/.KKJzxxKxy/..KxxKxyxy/..Kxxxxyyy/...Kyxyy
""".replace('zNk','zNK'))
setart(1020,rust,'fPs00q d0c00e brht0s')
setart(1023,bare,'aPs00u')
setart(1024,rust,'ckKigg b00e0v hTUHqb dgm00r')
setart(1028,bare,'awrffa'.replace('ffa','f0e'))
setart(1029,rust,'apnt0v')
setart(1030,bare,'bqmczn')
setart(1031,rust,'ek0f0v dv0t0c a00rwi')
setart(1034,bare,'bpt00i')
setart(1035,rust,'dfb0od d0wc0g bmqzel aAJAho d0ke0f dbt00k f0000e eO0ybg bPGA0g ak0x0a')
setart(1045,rust,'ckkbic dt0c0j afMw0u b0Le0b egPdnd d0V00d cknteo htpr0s eFNe0j d0mo0u')
setart(1055,rust,'bPsbek afb0kq htTGgd cGm0zh dfm00i d0sr0g dA0c0n ePsr0v d0w00x bmMwng')
setart(1065,rust,'dv0e0r aG0fkj dw0rqe bptf0t cN0xnf fbd00t b00uke d0k0yE')
setart(1073,bare,'atpekb bvvovg')
setart(1075,rust,'emwqhi arhfpd ckQIyb d0s0ds dv0x0y abpikh d0n00e bxx00u erhrgn cfmo0d'.replace('cfmo0d','cfm0od'))
H(1085,'gEEDlq')
H(1086,'aCKDnb')
H(1087,'hETJdi')
H(1088,'fQTHkB')
H(1089,'eXECaC')
H(1090,'bWYEff')
H(1091,'aTKBue')
H(1093,'cWLFqd')
trap=plate("""
a folded_mat 1 5 z...........z/zz...zz....zx/xzzzxNxxzzzxyy/yxxxxxyyyxxxy/.yyxyAyyxyxyy/..yAAAAAAxy/...yzzzyxy/....yyyy
b rug 2 4 xz......xz/xxz....zxxz/xNzzxxzxxyy/zxxxyyyxxyy/yyxyAyyxxyy/.yAAAAAyyxy/.xxzyzyxyy/.y..y...y
c canopy 2 3 .zz....zzz/zxxy..zxyxy/zxyxzzxxyxyy/xxyxyyxyxxxy/xxyAAAAyyxxy/xyAAAAAAyyx/.yAAxxyy.y/.y.zzxxy..y/x...y..y
d napkin 3 5 z......zx/xxz..zzxy/yzxzzxxxy/.xxxxxyxy/.yyAAAxxy/.xxyyyxyy/y..y..y.y
e awning 1 3 z............z/xz....zx...zx/xyzzzzxxzzzxy/xxxxyyyxxxxyy/.yyxxAAxyyyy/..yAAAAAAxy/..yOAAOAAy/...xyyyxy/....yxyy
f split_scarf 2 4 z...z.....x/xz.zx...zzx/xxzzx..zxxyy/.xxxyxzxxyxy/.yxyyyxxxxy/.yAAAyAxyy/y..xyyxxy/...y..y.y
""")
setart(1092,trap,'aE0d0u')
setart(1094,trap,'d0c00b afb00s bq0gze fwr00a amqf0u c0sfov fm0z0c dbb00t eGmbue afp00b')
setart(1104,trap,'d0p0ja eTtx0r bptf0j dbP00f a0Af0t crhbyb fPsinf d0wb0u bk0x0c d0tf0b')
setart(1114,trap,'dPd00d dh0c0e f0000a aTnt0i b0px0j c0ho0t evtbpg agPiza bPsikr ckkign')
setart(1124,trap,'a0sf0w epplvg d00b0d d0p0zi dm0x0c b0c00q fk000n d00cog d0wc0i cGPftw')
setart(1134,trap,'awuFle'.replace('Fle','fle')+' c00jog b00j0d aqmc0a dk0kyi ePdizq afgkyd d00xyg bQZIbs cAJiht avve0b')
setart(1145,trap,'b0m0zh dq0g0i agb00j d0Ao0t akky0u ch0t0s e0Ke0f afptcd cQkfkn b00ros')
setart(1155,trap,'f0w00k d00e0a avvczv cMwr0q egmqmd aKKucb bTnt0g c0moxf de0x0e eAJIlo')
setart(1165,trap,'bPs0qj dh0f0i dw0f0c dr0c0e a0Q00y')
turret=plate("""
a swivel_gun 1 4 ....zzxxxx/....zNxPxxyy/.QPPQxzPxyyy/ARPPRxxPxxyy/....yyxxyyy/......PQR/.....QPPQR/....zxxxxyy/...yyyyyyyy
b twin_cannon 1 3 .....zzzxx/PPPPzxNxxxy/RRRRxzPPxxy/....xyyxxxy/PZPPzxQPPxy/RRRRxyxxxyy/.....yyAyy/......PPR/....zzxxxyy/....xyyyyyy
c recoilless_gun 2 5 ....zzxx/...zxNxxxy/PZPRzxyxyy/ARRRxyyxxy/....yQPRy/....PPRR/...zxxxyy
d mortar 2 2 QPPQ/PZPQR/.QQPRR/..QPRRzzxx/...RzzNxxxy/...xzxxxxyy/...xyxzyxxy/...yyyxyyy/.....QPR/....zxxyyy/...yxyyyyxy
e siege_engine 1 3 .......xxx/.....zzHXXxx/....zxzxxNxxyy/ZPPPQPPPFxxxxy/ARRRQRRRFxxyyy/....xxPPxxyyy/.....yyxxyy/....RPPPPPR/...zxyyyyxxy/..yxxyyyxxxyy
f catapult 2 2 ...QOQ/...QQR/.KJ.R..K/.KKR..J/..KJRKJ/...KJR/....JR/..zzxKyxy/..xyxxyyy/..yyyQxxxy
""")
setart(1170,turret,'c0000x a0v00a d00liF c0p00g c00x0a b0vbpE f0h00d aLEFkb')
setart(1178,turret,'dfww0a b0w0vi ekkkyc d0Rxqj a0kc0u c0Pc0i efm0dk b0ww0a c00eyE c0s00d')
setart(1188,turret,'c0vb0j bptirp d0feon e0sysg cw0fes afpx0i dK0eob c0mo0k bkky0q eTQbuc dwMryc bqm0dh')
setart(1200,turret,'eChf0f apto0j d0N0nh b0VxwC c0g00f a00oqi epticq bChv0g c0mr0a dkkekd')
setart(1210,turret,'brG0gc c0dc0j ewMxhg a0mxzd bGmfui d0qb0i cPsopq eKKicc c0ntvt bhEA0g')
setart(1220,turret,'abf00x c0moqx eGPx0q dTQAqa akQIyb b00cnq b0do0c f0locj c0me0a c00f0v')
setart(1230,turret,'d0Ne0g b0wwti c0wc0j ap0xpm c00coq eZQbvc b0kkya f0Aotn evvkuj a0wwec')
setart(1240,turret,'c00xzj b0Po0b avp0tj d0Pr0a c00b0p b0wicn arwo0t cbA00s c0ko0x f0Jo0C')
setart(1250,turret,'e0stkv c0vbqe a00rqh d0x0ig b0xicj')
wall=plate("""
a battlement 3 3 zxzx..zxxy/xxyy..xyyy/yxyyyxyyxy/zzzxQzzzxy/yxxyQyxxyy/yyAyAyyAyy/zxxQzzxxxy/xxyQyxxxyy/yyAyyAyAyA
b pier 4 2 .zzzzzxx/.xyxQxyy/.yyyQyyy/zxxxQxxxy/xxxxQxxyy/yyyAyyyyy/zxQxxxxxy/xyQyxxxyy/.yyyyyyy/.zzxQxxyy/.xyyQyyxy
c rubble 3 4 ....zzx/...xxyxy/...yyQyy/.zzQzzzxy/yxyQyxyxy/xyxyyyAyy/zxyQxxyQxxy/yxyQyyxQyyy
d bastion 2 3 .zzxxx.zxxx/.yxxxy.xyxy/.yyyyyQyAyx/zzxQzzzxxQxy/xxyQxxxxyQxy/yAyAyyyAAyyy/zxxxxxQzzzxy/xxyyxxQxxxyy/yyAyyyAyyyAy
e parapet 3 3 .zzxx/.xxxxy..xx/xyyyAy.zxy/zxxQzzzxxy/xxyQyyxxxy/yyAyyyAyAy/.zzxxQzzxy/.yxxyQxyxy/.yyyyAyyyy
f broken_tower 2 2 ..zzz..zz/..xxy..xy/..yyy..yy/.zxQzzzzxx/.xyQxxxxyy/.yyAyyyAyy/.zzzxQzzzx/xxyxyQxyyxyz/yyyAyAyyyAyy/xxQzxxxQzxxy/yyQyyyyQyyxy
g heart_card 4 2 XXXXXXXK/XNNNNOOK/XNDNDNOK/XNDDDNOJ/XONDNOOJ/XNONNNOJ/XONNNNOJ/XNDDDOOJ/XNDDDNQJ/XONDOOQJ/XOONNOQJ/KKKKKKKJ
h court_card 3 2 .XXXXXXXX/XNONNNNNOK/XNRRRNNOQK/XNQNQNOOQJ/XONNONOOQJ/XNOQQNNOQJ/XNQRRRNOQJ/XOONNNOOQJ/XOQOONOOQJ/.KKKKKKKK
i speaker 3 3 .zzzzxxxx/zxxxQxxxxy/xxQRAARQxy/xyRAQQARyy/xyAQPPQAyy/xyRAQQARyy/yxQRAARQyy/yyxxQxxxxy/.yyyyyyyy
""")
setart(1255,wall,'iRvb00 bWWApd c0z00s aKLDqf eTZAog bIWJnb dfgEei cTTBqa azvj0g etRkya')
setart(1265,wall,'gLnAqh hQTHcG fQvb0g hL0Jnj gffKci emqIck hUUE0E gTKCog bTYAlc aRvuyi')
setart(1275,wall,'dQKx0c')
setart(1276,eye,'f0Kx0E')
H(1277,'eTvBph')
setart(1278,wall,'bTvlvh amTHng fRIjwo eKZCum d0sf0a aCh0pr ekkexf bhhi0E c0mc0n dwMw0u avv00o bPsH0j')
setart(1290,wall,'e0z00x cbP00p bxxjhg dKKigb ePsb0u ch000n cfp00e c00czg f0R00m cgm00d')
setart(1300,wall,'bptl0a am0f0n c0kc0i fq0g0a eh0f0r dPdilc a0Rx0h cW0ngd efg0od dbbrok')
setart(1310,wall,'bP0c0i apto0g fNmr0j c0v0pa ek0t0f bwMfwB aGf00p c00zse eAJAut fM0wqa')
setart(1320,wall,'c0Qf0g dggh0i fpttkj c00eno evvryc am0r0a cqm00b c0pc0f bA0c0o cv000s')
setart(1330,wall,'ck0e0a c0kr0d ck00ha aGmidn c0wx0i cfbk0j ec0r0b fHReuk bP0oes a0pxvC')
setart(1340,wall,'dww00i fChe0g cv0f0n bMWHwc eKcioh amq0zq dw0x0B bPdHif efbkkg cKKcon')
setart(1350,wall,'emqivd c00r0j bkKA0g fkkegd awwo0b dVQbuc c00t0r ekvfkn bNUIbc cA0oio ePs00d')
def enamel(i,x,y,stamp,label="spectrum inlay"):
 pix,note=notes[i]
 q=list(pix)
 for b,row in enumerate(stamp.split('/'),y):
  for a,c in enumerate(row,x):
   if c!='.':q[b*16+a]=c
 notes[i]=[''.join(q),note+' and '+label]
def inlay(brush,where):
 for spot in where.split():
  i,xy=spot.split('-');enamel(int(i),int(xy[0],16),int(xy[1],16),brush)
inlay('DCHFET','16-5a 26-4b 73-4a 106-59 118-5a 201-4a 205-5a 235-5a 282-54 399-5a 405-59 492-59 540-5b 578-5a 589-58 595-5a 603-5b 662-5b 683-5a 765-59 787-59 794-58 806-5a 841-59 991-49 1051-5a 1065-59 1076-5a 1077-5b 1105-58 1145-5a 1150-5a 1205-5a 1208-59 1210-5b 1289-5b 1316-59 1320-5a 1323-59 1347-59 1357-59')
inlay('DC/..HF/....ET','198-38 222-59 311-48 434-37 468-48 583-49 601-39 809-48 938-38 974-58 1052-37 1070-49 1163-28 1310-39')
inlay('....ET/..HF/DC','471-38 485-39 612-39 667-34 699-49 779-34 990-39 1211-4a 1325-48 1334-49')
enamel(185,6,7,'I/.I','magenta bookmark')
enamel(506,10,8,'Q/.Q','silver glint')
enamel(694,8,3,'W','aqua bead')
enamel(966,12,8,'BB','blue trim')
enamel(1003,5,3,'III','purple bevel')
enamel(0,6,7,'XX.H/.X/X','gold sash')
enamel(3,5,4,'AWAAWA/.Z..Z/..Z.B/.Z...Z','ice blue tendrils')
enamel(85,6,2,'AN.HA/.ODA/.../N..NO/.AOA/..D/..../.H.H/.AYA','three skewer faces')
enamel(86,7,2,'CD/.X/..H','flaring wick')
enamel(89,5,2,'W.Z.W/.ZPZ','frosted icing')
enamel(94,6,3,'WNNW','pale visor')
enamel(98,4,8,'..XL/.LO..OL/.LOOOO/..OLQJ/..OQ','knotted beard')
enamel(186,5,4,'ZA.NA','split visor')
enamel(339,5,4,'ANANA','pearl eyes')
enamel(345,5,4,'AHAAHA','gold visor')
enamel(459,6,3,'QB/.R/Q','rune on cap')
enamel(463,5,6,'AWH.HWA/.RAAAQ/.Q..Q','glowing eyes')
enamel(466,5,9,'W...W/.RBR/.P.P','glowing collar')
enamel(566,5,4,'HAAAH','amber glare')
enamel(576,5,4,'AHAAHA/.G.G/.F..F','amber eyes')
enamel(649,4,8,'ON..YO','inner fangs')
enamel(737,4,4,'Z..W/.W','spirit glints')
enamel(745,1,5,'XHPZP/YAARR/XHPPQ','launch tube')
enamel(829,5,5,'.PS.P/.Q.Q/Q..P/.P','lilac tendrils')
enamel(907,6,2,'H.H/.X./..X','gold stud')
enamel(923,5,6,'H...H','yellow eyes')
enamel(1005,5,5,'AHAAHA','yellow eyes')
enamel(1012,7,5,'XH.X','gold edge')
enamel(1016,7,5,'XHX/.X','gold keel')
enamel(1261,5,4,'.../...W/.BZ','sky rune')
enamel(1279,4,9,'W....W/.P..P/..ZP','mist curl')
if __name__=='__main__':finish()
