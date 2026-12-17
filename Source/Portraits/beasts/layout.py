from pathlib import Path
import json,sys
base=Path(__file__).parent.resolve()
from paws import Canvas,colors
from pigment import HEX
M=[json.loads(l) for l in (base/'list.jsonl').read_text().splitlines()]
parts={}
drawings={}
def st(layer,t):
 for row in t.strip().splitlines():
  key,xy,pattern,*desc=row.split()
  assert (layer,key) not in parts
  parts[layer,key]=(int(xy[0],16),int(xy[1],16),pattern,' '.join(desc))
def cards(n,layers,lines):
 for j,line in enumerate(lines.strip().splitlines()):
  i=int(line.split()[0])
  if i!=n:raise ValueError((i,n))
  for code in line.split()[1:]:
   assert n not in drawings and len(code)<=len(layers),(n,code)
   v=[]
   for name,key in zip(layers,code):
    if key=='_':continue
    if (name,key) not in parts:raise ValueError((code,n,name,key))
    v.append((name,key))
   drawings[n]=v
   n+=1
def render():
 out={} 
 for n,layers in sorted(drawings.items()):
  m=M[n]; p=Canvas()
  inks=colors(m); palette=str.maketrans('xyzw','RAQO' if inks[0]=='A' else ''.join(inks))
  notes=[]
  for layer,key in layers:
   a,b,k,d=parts[layer,key]
   p.stamp(a,b,k.translate(palette))
   if d:notes.append(d)
  p.outline()
  t=p.tile()
  assert len(t)==256 and not set(t)-set('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
  note=', '.join(notes)
  out[m['key']]=[t,note[:1].upper()+note[1:]+'.']
 print(len(out),'done')
 (base/'art.json').write_text(json.dumps(out))
 if 'preview' in sys.argv:
  from PIL import Image
  rgb=[bytes.fromhex(h) for h in HEX]
  pixels=Image.new('RGB',(16*17,((len(out)+15)//16)*17))
  for i,(t,note) in enumerate(out.values()):
   patch=Image.frombytes('RGB',(16,16),b''.join(rgb[ord(c)-65] for c in t))
   pixels.paste(patch,(17*(i%16),17*(i//16)))
  pixels.resize((pixels.width*4,pixels.height*4),0).save(base/'check.png')
# field equipment
st('A',"""
a 03 ..N/.NZ/.ZP/ZP/.X/..J short blade
b c1 .N/.NZ/.ZP/.ZP/.ZP/.ZP/HXK/.J/.J/.X broadsword
c 14 NPP/ZQR/.J/.J/.J/.J hammer
d c2 .Z/.WP/.P/.P/.P/.P/.X/.J/.J spear
e 16 PPQR/PAAA/..K/..J pistol
f c2 .NZ/ZBWP/.WP/.X/.K/.J/.J/.J crystal rod
g 13 .NH/HXH/.X/.X/.K/.J/.J gilded wand
h c6 .Xx/NxxR/Pxyy/.yx/.R shield
i b4 .N/..N/...Z/..P/.P/..P/..N curling lash
j 12 ...Z/..P/.P/Z/P/P/.P/..Q/.P/P whip
k b5 ...P/..NZ/.NZ/XPJ/.J/..K saber
l 03 ..x/.zx/.xx/.xy/.yy/..x/...x bow
m c4 .Q/PNP/.FX/..J/.J/J spiked mace
n 04 .PPR/PZQQ/..Q/..Q/.R/.R axe
o 13 .H./HXH/.X/..H/..K/..J/...J sceptre
p d5 .H/GxH/.H/../Z spark
q 05 .x/xz/.x/..x/..y/.x/x serpent
r 16 ZZR/NZO/NOO/QQ parchment
s 12 .Z/.B/WNW/.B/.V/.V/.V/.V star staff
t c3 ..Z/.ZQ/..Z/.Z/NZ/XP/J hooked blade
u b5 ..X/.XC/HXY/.J/.J/.K torch
v 06 PQRRA/RRRPP/...K/.JJ long rifle
w 15 .X/.P/ZWN/PVB/.P flask
x c5 GX./.X./xXG/.YF/.Y bloom
y 35 Q/NZ/XZO/.X/.K knife
z 13 .x/.x/xzx/yxx/yyx/..y/.y/..x pennant
A 10 ...N/..NZ/.NZ/.ZP/.ZP/.ZP/.ZP/XXX/.K/.J tall sword
B b1 ..X/.XXH/..K/.K/.XQQ/X/X/J/J polearm
C c5 ..P/.NZ/.ZQ/.ZP/.NP/..P claws
D 05 .NO./O/.O./OON/X/.K fork
E d0 .H/HNH/.H/../W/.Z glint
F 90 .N/..Z/.Z/.P/Z/..B/.W lightning
G 00 H./.X/../..X/.H./H sparks
H 10 .Z/ZBZ/.W/..Z/../.W bubbles
I 00 .X..X/.X..X/X..X/.X..X sound waves
J a0 G../.F/..G/.G/...G vapour
K c9 .x/.xz/.xy/xx/xy/.x/.z tail
L 19 ZZ/..P/...Q/..P/.P/N claw marks
M 10 .Z/Z/.P/..W./.Z...Z/...W frost
N 00 .X/..H/.XC/XC/CK/.Y flame
O c0 ..X/.X/XCX/HCK/CK/Y flame
P 41 X.H.X/XHXHX/KXXKK diadem
Q 30 ..NO/.Dy/DDx/xxxxy tasselled hat
R 10 H.H.X/XXHXX/XXXXX/A...A crown
S 00 .Z/.Z/..P/..P/..P forward horn
T 60 ....O/O..O.O/.O.OO/..OO/.O.O/.O..O antlers
U c1 H.H/.X/.X/.K/.J/.J/.J/.J/.J fork
V 91 ..H/.H/X/.X/..C/.X/..H coil
W b1 ...P/..QP/.QQ/.PP/PP/R steel fin
X c2 .H/HNH/.X/..X/.X/..H star trail
Y c3 .N/..N/.N/..N/.Z/..P froth
Z 01 .U/.D/YDY/.D/.Y/..Y/...Y ruby lance
""")
# kick, crouch, armoured and airborne stances
st('L',"""
a 4a yyyAxy/yy..xx/y...xy/y...yx/QQ..PPP split stance
b 1a NPO.xxyy/QQxxxyxy/...yy.xy/......xy/.....OQ high kick
c 3a ..xxxyy/.xx.Ayy/.xy..yy/.xx...yy/PPP...OO stride
d 4a ..yxxxx/.yy.xxyx/yy.AyAxyx/...y..XXP/..OQ side kick
e 3a ..xyyxx/.xy..xx/xxy..x/PPP.xy/....OQ springing step
f 4a ..xxyy/.xxxxx/.xxyyy/xyxyxy/xxyAyy long coat
g 2a .Pyyxxyx/.Nyyy.yx/..P...yy/.......yP/.......QP folded knee
h 3a ..xxxxy/.xx.Ayx/.x..yy/.y...y/XX...XH deep lunge
i 4a xyyxxx/xyy.zx/.yy.xx/..x.xx/..NQNN upright boots
j 2a ...yxyxxx/..yy..Axyx/.x....Axx/OQ...QQQ kneeling
k 4a xyxxy/xy..yx/yy..yx/..y.y/..PQP tucked feet
l 5a xxxxxy/xyxyyx/x..Axx/P..OQ curved step
m 4a yyyxxx/xy.xyy/x..yx/y..yx/N..OQR long stride
n 3a ..xxxxy/.xxyyyx/.xx..yyx/OQ....QO bowed knees
o 4a xxyyxx/yxyxyyx/.xx.Axy/.x..Ay/ZZ..ZO high boots
p 4a .xxxx/.zxyxy/.xxxxyx/xxxyxyyy/yyAAyyxy train
q 3a ..xxyxx/.yx..yx/.xy...xy/P....QQ crouch
r 3a ...xxxy/..xxyAxx/.xxy...x/XY....xy/.....QQ flying kick
s 4a .yyxxy/yxx..x/xy...yx/xy....yx/OQ....PQ wide step
t 3a ..xyyxx/..xy.xy/...y..x/.Qy...yy/OQ....OP raised heel
""")
st('T',"""
a 36 .zxxyzzxy/xxAxxxyyx/L..xxxy.L/...XKX fencing jacket
b 26 ...PNZyxy/.zxxyxxxyx/Ly.xxyy..L/..xxXyy cuirass
c 36 ..zxzxxy/.Lxxyyyxx/L..zxxy..L/..XyXy cross belt
d 36 L..zxzy/.xxxzyyx/...xxxyxx/..yXHyy.L raised arm
e 26 .x.xxzzxy.L/Lxxxyxxxyxx/...xxxyy/...yXxx bent elbows
f 36 ..xxxxx.L/.zxxxyyxx/L.xxxyy../..XyXY sash
g 26 ..zxxxzyy/.xxXAxxx/.x.xxyxyx/L..yyxy..L doublet
h 26 ..ZNPNZZx./.ZxxyxPPyx/L..Pzxx..L/...PXxx ring mail
i 36 .zxxXxyxy/L.xXxzyx.L/..xxXy./..yxxX robes
j 36 ...xzxxyxL/..zxxxxyx/LxxxAxy/..yXKxy guards
k 36 ..xzzxxy/.xxxzxyyL/L.xAxAxy./..yXXXy brigandine
l 36 .XzxzXxyx/..xyxxyx.L/Lxyxyxyy/...XHX bandolier
m 26 ...NZPxxxL/Lxxxyyyyxx/..xXxxx/...XXXy steel collar
n 36 LxzXxxxy/L.AxyyxxL/..xzyyy/..xxyx sash
o 36 .xyxxzy./.xAxxxxyxL/L..xzyy/..yXKy halter coat
p 26 ...XzxxXxy/..xxyPyyxxL/Lxx.xxxy/...yXKy paldrons
""")
st('H',"""
a 51 .zxxxy/zxLxxy/xLNLAL/xLAALy/yxLLy./y..y..y swept bangs
b 41 ..XxxX/.zxzxxy/.xLLLxxy/.LALAL.y/..LLLy side knot
c 51 ..xxx/.zxxyy/xLLLxy/xALAxxy/.LLLy.yy bob
d 42 ..zzzxx/.zxxyxx/..LALAL/..LLLLy/..QRR helm
e 51 ..zzz/.xxxxy/yxxyyy/AWAAWA/.xxyy visor
f 41 ..KXXK/.XLLLKK/XxALAL.J/X.LLLy.J/J..L....J braids
g 51 .zxxz/.xxLxy/xLAxLA/xLLLxy/..y..yy/......y hood
h 41 ..zxxy/..xxzxy/.xLLALy/xxxLLxy/.y.Lyyx long curls
i 42 ..PPP/.zzxxxy/PPPPPyy/.LALAR/..LLO cap
j 51 ..PZx/.PPZzx/.xxxyx/AHAAHA/.yyxy faceplate
k 41 ....xx/..zxxyx/.XHXXxy/.LALAL.y/..LLL..yx/........y headband
l 41 ...xxx/..xzxxy/.xxxzyy/..AWHWA/..yyxy cowl
m 41 ..XKX/.XXKXKJ/.LLKLLJ/..ALALJ/..LLL.J/......J topknot
n 41 ...xxxyy/..xxy...y/.xzyx/.LAxLA/.LLLL hair ribbon
o 41 ...xx/...zxy/..xxyyy/xxxxxyxyx/..LAAL/..LLL pointed hat
p 51 .X.X/XHXHX/xxxxx/LAxAL/.LLL crown
q 41 ..xxx/.xzzxxy/.xxxyxy/.NALAN/..LLL/.y...y narrow hood
r 41 ...P/..PPZ/.PzzPQ/.PAPAP/.QPPQ beaked helm
s 51 .xx/.zzxy/zxLLxy/xALALy/yLLLxy/y..y.yx long locks
t 51 zz..x/xxzxx/.xLLLx/.ALALx/..LLL spiky hair
u 42 ..XXX/..XJX/XXXXXXX/.LALAL/..LLL brimmed hat
v 41 ..xzz/.xzzzxx/.xxxyyxy/..HAAH/.xyxyx masked
w 51 ..xx/.xzxx/.LxLx/ALALx/.LLL/..Q beard
x 41 .xx..xx/.xzxzxy/.LxLLLy/.LALALy/y.LLL.y cat ears
y 41 ..LX...L/.xzxxyx/.xzLxx/.LALAL/..LLL horns
z 41 ..xxxy/.xzxxxy/.xANANy/..xULx/..xyx/..x.yx/.y...x face tendrils
A 41 .z...x/..x.x/.zxxxxy/.xLLLx/.LALAL/..LLL feelers
B 41 .z...x/.xx.xx/.xzxxy/.HAxHA/..xxx/..N.N sabres
C 42 ..xzzx/.zxzxxy/..HANH/.xxzxyx/.yxyxy plated jaw
D 41 ..Nzxx/..HONH/.xxxxxy/..ALAL/..LLL bee crown
E 41 .Z....Z/.xx..xx/.xzzzxy/.xLALAx/...LLL winged helm
F 51 .zxxx/.xXxxx/XXKXXx/.ALAL/..LLL wedge cap
G 41 .z...x/.zxxxyx/.xLAAL/.xLLLx/y..xxxy tufted fur
H 42 ..xxxz/.xzzxxy/.ANAAHA/.xxWxy/..xyy chip mask
I 41 .z...x/...Xx/.xxLxy/.LALAL/..LLL/...J plumed
J 41 .zx...zx/.xzxzxx/.xzxxxy/..AHAAH/..NNxN snarl
K 42 ..G...G/.Gxxxzx/.xLAALx/..xUUy/..yy bulging eyes
L 41 ..xzzx/.xzzxxy/.HAxAHy/.xxxxxy/.yyxyx/..x.xy/.y...xx snaking locks
M 41 ..xzx/.xxxzyy/.HxxAHy/.xxLxxx/.yxyxy/.y.x.y moustache
N 41 ..X.X/..HXH/.xzxzx/.xLALAL/.xyLLL/.y...yx royal veil
O 41 .y...y/.yxzxx/.xxzyyx/.HALAHx/.xxLxxy/..O.O feline mask
P 41 ..xzz/.xzxzx/.ANANx/..xxyxx/..xzzxy/..xy.yx forked beard
Q 41 ..Z.P/..xzyx/.xxzxx/.HAxHA/..xx.y/..NN horn tips
R 41 ....x/..xzzx/.xzzxyy/..LALAy/.xLLLxx/..y..y hooded
S 41 ..xzx/...xx/.xxzxxy/.HALAHy/..xxxxy/..U.U snakeskin
T 41 ...xx/.xxxzxy/.NxxNAx/.xxxxyy/.NNNNN grin
U 41 .xx..xx/.xUxxUx/..xzxx/..ANAH/.LxxUy rat mask
V 41 ..zzx/.zxxxxy/.xxHAHH/.xzyxy/.yW.yW fanged mask
W 41 ...XX/.XXKXX/XXXHXKX/..ALAL/..LLL/.QQQQQ white beard
""")
st("B","""
a 13 .W..........W/NZ.........ZN/.PPP......PPP/.zZPP...PPZP/..Pzzx.xzzP/...Pxxxzx wing cape
b 03 ..x.........x/.zx........xz/.zxxy....yxxz/.xxyyxx.xxxyy/xy.yxyx.xy.yyx/y...y.x.x...y batwing cloak
c 52 .........Z/........ZP/.......ZP/......ZP/.....ZP/....ZP crossed steel
d 14 .xzzx/..xxxy/...xyx./...zxx...xyx/....yyyyyyxyy/.........xx fins
e 33 ......Z/.......Z/..zxxx..P/.zxxxxy..P/..xxxyy..P/..xyxyx.P/..xyxyzP/...yxy/.zxxxyyyyyx/zxyxyxxzxyyx/yyxyxxyyxyyyx coiled tail
f 13 ..y........y/.yx....y....x/.x..y..x..x.x/..xxxy.x.xxx/...xxyyxxyx/....xxxxyy/.xyyyxyyyyxx/x..xx...xx..x/y.x.......x.y/..y.......y spider mantle
g 21 ...x......x/..xx....zx/...x...zx/..x....x/.zx....yx/xxx.....xxx/xxx.....xxxx/xx......xxxx/x.......xxx/x........yy long tails
h 02 .....N........N/....P........P/...P........P/..P........P/.P........P/P........P paired swords
i 12 .x.........x/xyx.......xyx/.xxx.....xxx/..xx.....xx/.x..x...x..x/x....x.x....x serpent halo
j 32 .....x...N/........ZP/.......P/.....xy/...xxxxy/....xxyy/....xxxx/...xxxyxy/.xyyyxxxxy/xxyyxxxxyyy/yyxxxxxyyyxx/x....y..y..y train
k 11 .......x/x.......x/.xx......x/...xx....x/....xx...x/.....xxxxxx/...xxyy..xxx/..xx......xx./.yx........xx/y...........y shell fins
l 01 .......G/..G......W...W/..W.........N/....W/...........G/..G/............W/..W...W elf fire
m 20 .......H/....H/.H.....H/......H/..H/.........H/..H/.............H gold flares
n 01 .G...B.......H/..B....F....C/..D.......D/....H........T/..F rainbow
o 02 ...O.........O/..O..........O/..Q.........Q/..P.........P/..Q.........Q/..P.........P/.Q..........Q twin staffs
p 03 ...x.......x/..xz.....xz/.xxx.....xxx/.yyxx....xyxx/...yx....xyyyx/....y.....y..x/.x...........x/..x.........x/...x......xx/....x...xx engulfing tails
q 05 .Z.........P/ZZP.......NPP/.PP.......PP/..P.......P/..P.......P/..P.......P/.K.........K/.J.........J knuckles
r 21 ...x...x/..x.x.x.x/..x..x..x/.x.......x/x.........x/.x.......x/..x.....x/..x.....x/.x.......x/x.........x wire loop
s 32 ...........G/.........GGG/.........FG/........F/..xxy..F/..xxy.F/....yF/....F/...F/..F leafy spear
t 11 x..x......x..x/.x.x......x.x/..xx.....xx/..xx.....xx/..x.x...x.x/.x....x....x/x..........x/..x.......x/..x.......x/..y.......y insect legs
u 11 ..PP....PP/.PP......PP/.P........P/.P........P/.PP......PP/..PP....PP/...PP..PP/....PPPP/...PP..PP/..PP....PP/.PP......PP/.P........P giant pincers
v 11 ..x........xx/..yx......xy/...xx....xy/....x...x/....xxxxxy/...xx...xxx/..xx.....xx/.xx......xxx/.x........xx/x.........yx sweeping wings
w 00 ...B..Z....W/..B.........Z/...B.........W/...B..........Z/..W...........B/.Z...........W/.Z.........Z/.W.........B/..B........W/..Z.........B/..W..........B water ring
x 12 .Z...........Z/.ZP.........ZP/..P........ZP/..PP......ZP/..PPP....ZPP/....ZP..ZP reinforced wings
y 03 .xx.........x/.xx........xx/.xxx......xxy/.zzyx....xyxy/..xxxy..xxxy/...xxxxyxyy/....xyyxy/.x...y.y...x/x....y.y....x/y...........y folded wings
z 01 ...X..H...X/..X..HNH...X/..X...H....X/...X......X/....XXXXXX halo
""")
cards(2,"BLTHAA","""
2 _bdAa rghHf _ecbs
""")
cards(7,"BLTHAA","7 tneiev")
cards(10,"BLTHAA","10 _abjev _kpzF")
cards(12,"BLTHAA","12 vdhnb _oafFw cbmDo")
cards(17,"BLTHAA","17 _rdkC tsemv")
cards(21,"BLTHAA","21 htevj _gnyb")
cards(109,"BLTHAA","109 _bflc _qkrk")
cards(112,"BLTHAA","112 afghf _cmwn")
cards(118,"BLTHAA","118 bmfsX tbjTe yheCv")
cards(125,"BLTHAA","125 akmEp bpiog")
cards(128,"BLTHAA","128 zclmi vsfJk ymhNF")
cards(203,"BLTHAA","203 _bgca")
cards(205,"BLTHAA","205 _lnGe")
cards(211,"BLTHAA","211 _efar")
cards(216,"BLTHAA","216 _decg")
cards(225,"BLTHAA","225 cejvD _bost")
cards(232,"BLTHAA","232 huklE""".replace('u','m'))
cards(307,"BLTHAA","307 wchrp dgbtc nrdBE ibmkf")
cards(313,"BLTHAA","313 _tagw ddici")
cards(317,"BLTHAA","317 wmcam")
cards(320,"BLTHAA","320 hmpub")
cards(324,"BLTHAA","324 eiqLq".replace('qL','pL'))
cards(326,"BLTHAA","326 arknA")
cards(425,"BLTHAA","425 _ncuve")
cards(431,"BLTHAA","431 jhkoC".replace('o','O')+" _gasg _mlJk hckna _egrf zpjNs")
cards(438,"BLTHAA","438 bikmf _olOgP /pboX lrpvij".replace('/','m'))
cards(531,"BLTHAA","531 wkisz djgbb")
cards(534,"BLTHAA","534 kqdtl kdfoj ynhHe aajTkO")
cards(611,"BLTHAA","611 _ejKd _bgng")
cards(615,"BLTHAA","615 _ajie")
cards(617,"BLTHAA","617 qihQC dmert")
cards(620,"BLTHAA","620 _gcna")
cards(623,"BLTHAA","623 qsbJt jfpzU")
cards(626,"BLTHAA","626 pjoyq")
cards(707,"BLTHAA","707 _emsa _dnkn _sbhf _nhrd _ilawX")
cards(715,"BLTHAA","715 _jctah mflWm")
cards(718,"BLTHAA","718 _shue _btmk _rmgs _ohJc _gjai pddmx""".replace('_bt','_bp'))
cards(725,"BLTHAA","725 ydjzg")
cards(728,"BLTHAA","728 pfazt")
cards(732,"BLTHAA","732 _cokj")
cards(815,"BLTHAA","815 _fnxs _meiN _skap _qbbC _rhmw _ilive")
cards(823,"BLTHAA","823 _apRcH")
cards(825,"BLTHAA","825 _thiw _eenm _kavt _nbPh _fmuQf _sikA")
cards(832,"BLTHAA","832 _rden _jhte")
cards(915,"BLTHAA","915 _dntg _sebr _gopw _maci _ebslk efpSg _cjQk ipmtU")
cards(925,"BLTHAA","925 hseLd iockm _gadsE jidms")
cards(931,"BLTHAA","931 _pgVsX ejpvu")
cards(934,"BLTHAA","934 iokCv eabHvO ifnSC rkkva")
cards(1019,"BLTHAA","1019 _rfcf")
cards(1021,"BLTHAA","1021 _derw")
cards(1023,"BLTHAA","1023 _mkbgk")
cards(1027,"BLTHAA","1027 _ghjc bkatp")
cards(1032,"BLTHAA","1032 fdlud _sqNb".replace('_sq','_sm'))
cards(1034,"BLTHAA","1034 fdoJb aejzC ffpQo")
cards(1038,"BLTHAA","1038 fpjNsK")
cards(1115,"BLTHAA","1115 ecaaw")
cards(1117,"BLTHAA","1117 _gmgn _ahat _edyav _nlnr _bhlp")
cards(1123,"BLTHAA","1123 jmizq _gikf")
cards(1219,"BLTHAA","1219 _reAa")
cards(1224,"BLTHAA","1224 _thkyi")
cards(1238,"BLTHAA","1238 _mdsjg")
st("J","""
a 49 xy.yy.yyxx/xy.y..y.xy/xy.y..y.yx/xy..y.y.xy/OO...Q...OO walking
b 2a ..xyy...xyy/.xy.y...y.y/xx.y...y...x/O..Q...Q...x/...........O running
c 3a ..xyy..xyy/.xy.y...xy/.xx.yy...xy/OO..Q....y/........OQ loping
d 39 .xy.y..xyyx/xx.y...yxxy/O..Q...yyy/....x..xy/...OQ..OQ rearing
e 1a ..xxyy..xyy/.xy.y...yyxx/xx.y....xy..x/O..Q...OO...O sprint
f 49 .xxy...yxx/.xyy..y..x/.xy...y...x/.xQ...Q...yx/OQ.........O amble
g 29 ..xxyy..xx.../Nxx..y...yxy/..x..y....yx/..O..Q....O crouch
h 39 .xyy...yxx/.x.y...xyx/.xy...yxyx/.xy..yxxyy/OQP..OOyy seated
i 2a ..xyy...xyxy/.xxxy..yxxxx/OQyy..OQxxyy resting
j 49 xxyy..yxx/x.yy...yy/y..y....x/y..Q...yx/O.....OO trot
k 1a ...xxx..yy/..y.xy..xyx/.x...y....xx/N....O......N bounding
l 3a .x..y..yyyx/xy..x...x.yx/O...O..O...O bent legs
m 29 ...xy...xxy/..xy...xyyx/.xyyx..yyx/O..yy...yxx/..OQ.....OO strutting
n 49 xxxxyyyxy/xyxyyxxy/Axyxyxx/xxxyxxyzx/yyyyxyyyyx limbless coils
o 29 ...xyy...xx/..xx.....yyx/.xxxyxyxxxyy/yy.......xyx/.xyyxyyyyx coil
p 49 xzyyxyxyx/xyzzxzyyy/xyyyxyx sinuous belly
q 2a ..yyx..xxyy/...yy..xyy/.xyy...xx/y.....xy/xyyxzyy serpentine
r 2a ..xxxyyxyxx/..yxyy...yyx/..xy...yxyxy/xxxyyyxy/// low coils
s 39 .xx....xyy/.xxx.y.yyx/..x.yy.xxy/..y.y..xyy/..O.Q..OO close paws
t 1a ...yyx..xyy/.xxyx....xyx/O..xy..yyy.y/...O...O...Q pounce
u 4a xyy...xyx/.xy...yxxy/.xy....xy/OQ.....OQ squat
v 49 xyx.y.xyyx/y.xx..y..x/y..y.y...y/x..y.y...y/H..H.X...H tall hooves
w 29 ..xxy...xyx/.xAyy..y.xy/O..yx..y..xy/..xy..Q..xy/..O......O paw raised
x 29 ...xxy..yxx/..x..y..x/..y..y..y/.xy..x..yx/OO..OO..OO outstretched feet
y 19 ....x.xy..y/...xxxy..yy/Nxx..x...xxyy/....y..xy/...O..O spread claws
z 29 ..xyxy..xxy/Nxx.yy..xyx/...xy....yx/..OO....Nyy crouched
""")
st("K","""
a 56 .zzxxxx/.xxxzxxxy/xxyxxyxx/xxxyyyxy/yy....yy arched back
b 57 .zxxxxzx/xxxzxxxx/xxxyyyxx/yy.....y lean ribs
c 55 ...zzz/..xxxxx/.zxxzxxy/xxxyxxyy/xxyyyxxx/yxy...yy high haunches
d 45 ..zzz/.xxzxzz/.xxxyxxxy/xyxxyxyxy/xyxyyxyxy/yy...yyy shaggy back
e 46 .xxzz/zxxxyzzx/xxAxxAyxx/xyyxyxyyy/xxyyyy.xy brindled
f 47 .zzzxxzx/xzxyxyxx/xxxyyyyx/yy....yy thin waist
g 45 ..zzxxx/.zxxxzxx/xxzxxxxx/xyxxxxyyy/xxyxxyxyy/xyyy..yy barrel chest
h 54 xzzx/xxzxx/xxyxzx/xxyxxxxy/xyyxyxxy/xyxyxyxy/yy..yyyy high collar
i 57 ...zzz/.zxzxxyy/xxxyyxyy/yxy...xy low haunches
j 47 zzzzx/xxxyxzxxx/xyxyxxyxx/y.yyy..yy ridged spine
k 56 ..xxx/.zxxzxz/xxAxxyx/xxxyxxyy/yyxxxyyx spotted coat
l 55 x..xx/xxzxxzx/xAxyxAxy/xyxAxxxy/xyxxxxyy/yy...xyy striped pelt
m 46 .zzx...x/zxxzxxzx/xxxxxxxy/xyyyyyxy/xy....yx saddle
n 55 ..PPZ/.PzPPxx/Pxxyyxzx/xxPyPxxP/xxyxxxyy/y..yyyxy scale armour
o 46 ..xx...x/.xzxzxxx/xxzxxzxxy/xyxxxxyxy/xyyyy..yy rippling back
p 45 ....zz/..zxxxz/.zzxxxxxx/xzxxyxxxxy/xxxyxxyxyy/yxy...yyy hump
q 57 ..zxz/.xzxzxz/xxxyxxyy/yxyyyxy banded haunch
r 55 ..z..z/.xxzxxx/zxxxxxyx/xyxyyxxy/xyxyxyxy/xyy..yyx dorsal fins
s 56 .zxxzzz/xxAXXAxz/xyAAAAxy/xxyyyyxx/yy...yyy harness
t 46 .zz/.xxzzzzx/xxxyxxyxx/xyyxxxyxx/xyyy...yy shoulder crest
u 55 ...X/.zXxXxx/xxyyyyxx/xxyxxxyyy/yyxxyxxy/xy....yy gold saddle
v 54 ..z...z/.xx..xx/.xxzxzx/zxyxxyxy/xxxyxyxy/xxxyxyxy/yxx..yyy spikes
w 47 ...xxx/zxzxxxzx/xyxxyxxx/xxyxyyyy scaled belly
x 45 ...Z/..WZW../.xxWxxx/zxxyxxzx/xxxxyyyxy/xxyy..yy crystal back
y 45 xx..x.x./.zxxzxx/.xxxyxzyx/xxAxyyAyy/xxxyxxyxy/yy....yy dark spots
z 55 .zzzxx/zxxxzxxy/xyXyXyXy/xyxyxxxyy/yxxyxyyy/yx...yyy gilded plates
""")
st("Q","""
a c3 .xzx/.x.y/..yx/..x/.xy/xx bent tail
b c6 ...x/..zx/.xx/xy brush
c b1 ..zx/.xxy/..yx/...x/...x/...x/..xy/.xy high hook
d c8 xxx/..x/..y/.xy/..x curled tip
e a2 .zzxx/xxxyx/.x.yy/...yx/...xy/..xy plume
f c4 ..x/..zx/..xy/.xy/xx lifted tail
g b7 ...x/.xx/xy/x fork
h a3 .z/.x/..x/..x/...x/...x/..xy scorpion tail
i b6 ...../.xx/.xyx/..yx/..x/.xx/.x/x low curve
j b1 ...z/..zzx/..xx/...x/...xy/...x/..xy/.xx upright tuft
k a3 .zxzx/xxyxx/y..xx/..xx/.xy bottlebrush
l b4 ..x/..x/...x/...y/..zx/.xy kink
m 93 zz/.xx/..xy/...xy/...xy/..xy arch
n a2 ..x/..xx/.xxx/..xx/..yx/..x/.x spade
o c3 ...x/..x/.x/.yx/..xy/.xy zigzag
p b9 xx/..x/...x/...x/..yy/.yx loop
q b2 ..z/.zxzx/.xxy/.xy/..x/.xx/xx tuft
r c5 ...z/..zx/.zxx/xyy fan
s a1 .xxx/xx..x/x..xy/.xx.x/....x/....x/...xy/..x spiral
t b0 ..X/..x/..x/...x/...x/...x/..x/.x long tail
u b6 ...x/..zx/.xy/xy/..xy/...x split tail
v b3 ..z/..x/.x/..zx/..xy/.xy ripple
w 91 ..x..x/.zx.zx/.x.xxy/..xxy/.xyxx/..xyx/..yy twin plumes
x b3 .xx/x..x/.x.x/..xy/...x/..xy knot
y c5 .x./..x/..x/.y/.xy/..x/..y/.yx/.x whip
z a2 ..xxxx/.zxxxx/xxxzxy/yy.xxx/..zxxy/..yxy/..xx full plume
A 81 ..x...x/..zx.xx/.xzxxxy/.zzxxxy/.xxxxxy/.xxyyxx/.xxxyyx/.xyyyx great brush
B 80 x..x..x/x.xzx.x/xxxxxyx/xxyzxxy/.xxxyxz/.yxzxx/xxxyxxy/.xyxxyx/.yyyxy tail fan
C 83 z.x.z.x/x.x.x.x/xxxyxx/.xyxyxx/.xxxxxy/..xyyx tail fan
D b4 .zzz/.zyzx/.yxxy/.yyx/.xy flower tip
E 91 ..z/..zz/...zxx/...xyxx/....xyy/...xxx/...xy/..xy feather
F b6 ....x/..xx/xxx pointed tail
G 99 ..xx/....xx/.....x/...xyx/..xyy/xxxy trailing tail
H c1 .x/..x/..x/.x/.x/..x/.x/x thin hook
I b4 ....x/...x/..x/.x/xx blade
J c7 .x/x.x/...x/...x/..x/..x/...y dragging
K b2 ..x/.xxx/.x.x/..x/..x/..x/.x hollow spade
L c3 ..x/.xxx/.xy/..x/.xx/xx triangular tuft
M a0 ...z/...x/..x/..x/...x/....x/....x/...x/..x waving
N b3 ..x/...x/....x/...x/..x/.x open curl
O 74 ..W..W/.WZ.WZ/..WBW/..Wyx/..xxy ice ridge
P 74 ....N/..NPP/.NPPQ/PPQQY/.Y spike plate
Q 62 N.P.N.P.N/.QPxPPQP/.xxxxxx/..yyxx bone plate
R 91 ...C/..XC.X/.XHCXC/.XCKC/.CDYC/.CCYCD/...YY fire crest
S 62 .H..X..X/XH.XX.XH/KXXKXKKK/.yxxyxy crown spines
T 62 .P./.PN.Z.P/.xxPxPQx/..xyxxy sharp spines
U 93 .Z..Z/.PZZP/.xxyxx/.xyyyx ice crest
V 81 ......x/.x..xx/.xyzzx/.zzxxxy/..xxyx/..xyyx wing
W 72 ......Z/....ZN/..NZPP/.ZPPQ/.ZP/..P wing
X 71 ...zx/..zxxx/..yxxy/.zxxz/..xzy/.xy crest
Y 61 .N....N/.ZP..NP/..zPZP/...PP/....P twin wings
Z 80 ..x/..x.z/..xxzxz/.xzzxxz/.xxyxyy/.xxyyy/..xy mane
""")
st("D","""
a 13 ..x..x/..xzzx/..zxxx/..HAxy/Azxxxy/yyyNy/...xy pointed ears
b 14 ...xx/..zxxx/.xLAxy/AAxxxy/yyyxx/...y short muzzle
c 12 ....zx/...zxx/..zxyx/.xHAxx/AAxxxy/yNNyx/..U.x barking
d 24 .z...x/.xzzxx/.xxyxy/NHAHNA/.xxAxy/..NxN sentinel
e 14 ..zzxx/.zxxxy//Azzxxy/AAxyyy/..xxxy wolf snout
f 13 .xx..x/..xzzxx/.zxxxxy/.LAxxy/Axxxyy/OOxyy lop ears
g 24 .z...z/.xxzxxy/..zxxxy/.ANxNAy/.xLALy/..xyx forward gaze
h 15 ..x..xx/..xxzxy/.zxAxxy/Axxxxy/yyxyy low muzzle
i 12 .x/...zzzx/Azzxxx/AxHAxy/yyxxxy/..yxxy/..yxxy howling
j 25 .zzxxy/zxxxxxx/AxHAxxy/xxyyNyy/.yyYx/..xy shaggy jowl
k 13 ...zz/x.zxzxx/.xxzxyy/.HAxxyy/Azxxxyy/yyNxNy/..Uy heavy fang
l 23 ..xy.x/..xzxx/.zxxxx/HAxAHx/xxyxxy/.OLLO/..yUy split jaw
m 14 ...zx/..zxx/.zLAxx/Azxxyy/OOyyx/..yy long snout
n 22 ..z..x/.zxzxx/.xxxxy/.HANAH/..AAA/...N./..xy skull mask
o 23 .zxxzx/zxxyxy/.zHAxy/Axxxyy/yyNyy/..xy hanging ears
p 13 .x...x/.xx.zx/.xzxzx/..HAxy/Axxxyy/yOOO/..yyyy white ruff
q 13 ...x.x/..zxxx/.zzxxy/AxHAxy/yNyNxy/.xyxyy snapping
r 15 ..zzxx/.zxxxy/.xHAxy/Axxxyy/.Oyyx/..Uy tongue
s 14 ..zxxx/.zzxyxx/.WAxxyy/Axyxyxy/Oyyyyyy/...yy heavy fur
t 12 ...x/...zx..x/..zzxxxy/.zHAxxy/Nxxxxy/yyOxyy/...xx long ears
u 24 .zxx.z/.xxzxx/HAxAHy/xAOOAx/.yAAxy/.ONNO/..y snarling
v 13 ....x/..zzxx/.zxxxy/AzHAxy/yxxyyy/..yyx/..yy flat muzzle
w 14 ...zxx/.xxxxxy/HAxAHyy/xLAALx/yyUUyy/.yxyy panting
x 23 .x..x/.xzzxx/zxxxxxy/AHAAHA/xxxyyxy/.yxyyy/...x dark mask
y 14 ..xxx/..zxxx/.xAHxy/.xxxxxy/AOxyxy/yNxNy/..yy lower fangs
z 12 ...x.x/..zxzx/..zzxy/AxHAxy/yxxyyy/..xxyxx/.xyyyxy flowing beard
A 03 ..x.x..x.x/.zzzx.zzzx/.HAxy.xAHx/Axxxyyxxyy/yNyyxNxxyy/..xyxxyyy/..xxyxyy twin heads
B 03 .....x.x/.x.x.zxx.x.x/.zxx.HAH.zxx/HAyx.xAyx.AH/AxxxyNNyxxxA/.NyxxyxxyyN/..yyyxyy three jaws
C 01 ....x.x/.x.xzxx..xx/.zxxHAH.zxx/HAyx.Ayx.AH/AxxxyNNxxxA/.NyxxyxxyN/.x.x.x..x.x/.zxxzxxyxxx/HAxAHxxAHxH/AxxyxALxyxA/.NNxxyxxyN six jaws
""".replace('xy//','xy/.xHAxy/'))
cards(204,"QJKDAA","204 kbaf")
cards(206,"QJKDAA","206 jmep cakdI VewsJ")
cards(212,"QJKDAA","212 OdgkM glmr agwjE keoa")
cards(217,"QJKDAA","217 Qmln RzgA shhpX SsgB")
cards(221,"QJKDAA","221 rfoo bgiwQ parq eqacQ")
cards(227,"QJKDAA","227 PyyuL ZmpC")
cards(230,"QJKDAA","230 xjhtX Ytva")
cards(233,"QJKDAA","233 RblqN GxgiO jzlsb Biop")
st("D","""
1 44 ...x/.xxxy/.AHxy/..Axy charm
2 43 ..Z./.Zx..Z/.xZxxy/..xxxx/.xxxyy neck spines
3 44 .PZZP/.PWRP/.RPRP/..xxy control plate
4 34 ..xxx/.xzxxx/..xzxxy/.xxxyxy/..yyy shoulder ridge
5 44 x....x/yx..xx/.zxxx/.xxxyxy/yy..yy ridge
6 35 .ZP..Z/..P.P/..xzxy/.xxxyy/.xyyy spikes
""")
cards(237,"QJKDAA","""
237 ljam atfv ggiw sqp2Y Woey
242 Gzgc rlib qnfu VpocF vckh
247 DjzdP bma5i thk1E UvgiM Yecz
252 Ckl4Z srcdH bgfb VOav jxstb
257 urqpH WbgiQ VkerO Wgl1 RphkS
262 rgdo Lmtlf Bxv3q hxg4j eodhX
267 Fulb pzi6P SopxE tuxc VnraT
272 nwgdX yhstA bemdw Zavy cfg4
277 ajeo Weo3E ZonlN mckt WpbcF
282 Ynys btih jgiwr XfplO JhduR
287 eus5 resr bspyF HvrqH spgrg
292 DAkl glja EkmzX vkffi Udsjs
297 OpesH CouaG xzhxg Kmgkh Cozu
302 Ymp6 aribp ytegL bwfm cfknV
""".replace('Yecz','Yec5').replace('VOav','Voav').replace('resr','rptr').replace('DAkl','Dckl'))
st("C","""
a 23 x....x/xx..xx/xzxzxx/xHAHAx/xxUxxxy/.yOyy high ears
b 14 .x....x/.xxzxzx/.xHAxHA/zxxyUxy/.AxyxyA/O.yyy whiskers
c 24 x....x/xzzxxx/xAxAxxy/xHOHOxy/.xUxxxy/.yyyy forward gaze
d 13 ..x..x/..xzzxx/.xzxzxy/.HANxAN/OxxUxxO/.yxyyy/.O...O bright eyes
e 12 ..x..x/..zxzx/..xAxx/.xHAxy/UOxxxy/.Oyyxy/..yyy stalking
f 14 .x..x/.zxxxy/.xHAxy/Uxxxxyy/.Oyyx/..yy low ears
g 23 .x...x/.xxzxx/.HALAHO/OxUxxxy/.NyyNy/..yy saber fangs
h 14 ..x...x/..zzxzx/.zxxyxy/OHAxAHO/xxLUOxx/yxxyyxy/.yyy whisker pads
i 14 .zxz.x/.xzxzx/.xNAxxy/UOxxxy/yAxyy/..yy side glance
j 21 .x...x/.xx.xx/.xzxxx/xAHHAxy/OxUxxxy/.OAUOy/..Oyy/..yy tufted neck
k 24 x..x/xzzx/HAxAH/OxUxy/.Ayy kitten
l 12 ..zzzx/.zxzxzx/zxxzxxy/xHAxyAH/xxOUOxx/yxNNNyy/yxyUxyy/.yyyxy/..y.y thick mane
m 13 .zxzxzx/xzzxzxyx/zxxzxxxy/xHxAxHAx/xxOOOxxx/yyNUxyxy/.yxyxyy/..y.y full mane
n 22 ..X/.XHXHX/.XKXKX/.xzxzx/.HAxAH/OxOUOxO/.NNyNN crown
o 15 ..x...x/.xxzxxx/AAxxxAA/xHAxAHx/.OUOxxy/O.yy..O low scowl
p 12 .x....x/.zx.zxx/.xxzxxx/.xHAxHA/OxxLUxO/.NNNxNy/.y.Uyy/..yy teeth
q 13 ..x...x/..xx.xx/.zzxzxxy/.ANxAxy/Oxxyxyy/.ONyy/..xy side snarl
r 13 ..x....x/..xzxxzx/.zxxyyxy/.HAAHHx/UOxxxyy/.yyyyy striped face
s 24 x....x/xxzzxx/.xyxyx/xALALx/xxUxxxy/OxyyyO/.xyxy beard
t 14 .x...x/.xzzxx/OxHAxy/.Uxxxxy/Oxyyy/.yy short snout
u 24 .x..x/.zxzx/.HAxA/OLUxx/.Oxy/..yy cub
v 23 x...x/xxzxx/.xzxxy/xLALAx/xxUUxx/.yOyy white chin
w 14 ...x..x/..xxzzx/.xHAxyy/ULxxxy/.NxxNy/..yxy long fangs
x 13 ...x.x/.x.xxzx/.xzzxxx/.OHAHOO/.xAOAxy/O.xy..O/..yyy dark nose
y 23 .x..x/.xxzxx/.xAAxy/HAxxAH/xxUUxx/yNNNNy/.yyyy wild grin
z 13 .x..x/.xxzxxy/.HAxAHy/UOxxxyy/.yyxxy/..Oyy/..yy pale ruff
1 44 .xxxx/.xxxzxy/.xzxxyy/xyxxxy/..yyy neck stump
2 34 .Hx.xH/..xzx/.zxxxy/.xyyxy/.y..y forked collar
3 34 .N..Z/..WW/.ZPxx/..xxyy/..y crystal
""")
cards(421,"QJKCAA","421 ahba")
cards(423,"QJKCAA","423 JyfdL QnglJ".replace("ng","dg"))
cards(426,"QJKCAA","426 eclqX MhhdG WkgpO VtdgF Zvpmt".replace("pmt","pmR"))
cards(437,"QJKCAA","437 svxaE")
cards(442,"QJKCAA","""
442 Cpzmf gonw VisdG Yaglq Wgit
447 Efvj Gyv2F ritk Yunc xckzb
452 bpfu Whiu sbsb rkqf jmlgj
457 yms3 GpnqE Mrvxq akcj nfft
462 vlkaF JtxpL phsr Vunw ewpvV
467 YzmxO Fvdfd qobw mrtc Weba
472 hhdxP iwi2 UtpgO lgquw njirN
477 gkzja oevl XqznE tlfk Zbdci
482 Dcqj PnhjO uggs cofrk bifw
487 awmb Byap MdttG Kuqy Cfs1i
492 afjeN dkkh YwbiQ zxpq rpcdX
497 qbsn Rilw VdvhH Fjiu Qyea
502 xhwc whgnb Yzgpl cpuo dmemL
507 vrdka Gspy hvyrb Wviak jgftj
512 kmxiJ dqwz ljamf Yhhcc qto2
517 Vlgy uzsa WoqfO ydmw Jcark
522 Hrvp gtqd agbi ufc1 obrqE
527 MnjjD AwejT Ymc3e zkgm
""".replace("wz","wh"))
st("R","""
a 13 ...zzxx/..zxxxy/..ANxxy/.xxxxxy/UOOxyy/ONNN/..yy mouse
b 14 ..zz.z/.zxxzxx/.ANxUxy/xxyxxxy/UOxyyy/..yy side ear
c 15 ..z..zz/.zxzxxU/.ANxAxy/OxUOxyy/.ONNyy small incisors
d 12 ...zz/.xzUXx/..zxxxy/..ANxxxy/.xxUOxx/UOxyxyy/..NNy/..yy tall ear
e 23 ..xz/.zUxzx/.xxxxxy/zANxxy/UOxyyy/.Ny short muzzle
f 13 ...zzzx/..zxUUx/.zxxxyy/.ANxxxy/Uxxxxyy/.ONyy/..N round ear
g 34 ..zx/.zUx/.xxx/.ANx/Uxxy/.yy vole
h 13 ..zx..z/.zUxxzUx/.xxxxxxy/.HAxAHx/OxxUxxO/.NNNNy/..yy buck teeth
i 23 .zxzz/.UxUU/zxxxxy/xNAxxy/UOxxxy/Oyyxy/..yy paired ears
j 13 ...xxx/..xxUx/..zxxxy/.ANxxyy/ULOOxxy/.ONNy/..yy beard
k 14 ...zzz/..xUxxy/.xANxy/UOxyyy whiskered
l 14 ..xx.zx/.zUzxUx/.xxxxxy/xHAxAHx/OxUUOxO/.yyNNy snarl
m 22 .zz.xx/.xUxzU/.xxxxxy/zxzyxy/xANxxy/UOxyy/.Nyy twin ears
n 13 ...X.X/..XHXHX/..XXXXx/.zxxUx/.ANxxy/UOxxyy/.NNyy royal crest
o 24 ..z.zx/.xzxUx/.ANxxy/UOOyy/..Ny pup
p 15 ...xx/..zxUx/.zANxxx/UOxxxyy/.NNy low head
q 14 ...zzx/.xzxUx/.NAxxy/Uxxxyy/.OyyN/..N long teeth
r 13 ..zx.zx/.zUxxUx/.xAAAxy/.xHAxHA/OxLUxxO/.NNyy/..yy eye mask
s 23 ..zzz/.zUUzx/.xUUxy/xANxxx/UOxxxy/.NNyyy/..y giant ear
t 13 ..zz.zz/.zUxzUx/.zxyxxy/xAxAAx/OxUxxO/.NNyy front teeth
u 14 ...zz/..xUx/.zHAxxx/UOxxxy/.ONyy/.N neck ruff
v 23 .zz.zx/xUxxUxy/xzxxxx/ANxxyx/UOxyy/.y side profile
w 13 ....zx/..xxUx/.xzxyxy/.xHANxy/xxxyyy/UONNy/.yy pointed nose
x 22 ..x..x/.zxzxx/.xxUxxy/zxxyxxy/ANxxxyy/UOxyyy/.NN tall ear
y 14 .xx..x/.xUxzUx/.xzxxxy/OHAxAHO/xxUUxx/.NyyNy vampire teeth
z 24 .z..z/xxzxUx/xANxxy/OxUxx/O.yy.O winking
1 44 .xzxx/.xUxy/xxyxy/.yyy velvet ruff
2 34 ..Z.P/..zxx/.xxzxxy/.yxxxy split plume
3 44 ..zzz/.xxzx/.xxyy/xyxxy/y.xy neck tuft
4 45 ..NQ/.ZPQx/.xQxx/.xyxyy collar
""")
cards(814,"QJKRAA","814 Hlif")
cards(822,"QJKRAA","822 zminr")
cards(824,"QJKRAA","824 Akfd")
cards(834,"QJKRAA","""
834 tkaq sntlb EohhL Mbz3O nfnj
839 ycc4 Zrpd dgi1 Axyt JjgoD
844 yzetF Gklg Whqm Vndvf xfuv
849 bjx2 Zve4L ugj3 Bgah YnplN
854 MqdwN hpfk lpw1i Gdnac qyokJ
859 Wrfo Fvrhh Vxvdf Xksi xpszL
864 ctyqa inlz ehgyj Jfgvb bekr
869 Aydh Hczw jjs4r tabnL xvpcH
874 Wwbdl NdarD pkmkY Kzl2 zfmw
879 aezjH MtmrF uvg3O YjseH olzu
884 jgonI JtfaL Syg4G Brpx wsbn
889 hzmf Gmah cfxvF rgay Qwwa
894 sboeU dlik Pus1i qpqmh jzdtE
899 itwh cpwaX Eelm sktoa ktv2q
904 Trufo Wmre juilb Bum1j lbrg
909 YyplH obgiF Omh4 MewuL uqr1
914 Zxj2G
""")
st("G","""
a 14 ....z/.xzzxx/.xAHxx/UUxxxxy/URRxyy/NyyNy boar
b 16 ..zxxx/.xzxzxx/.xHAxyy/xxyxxxy/URLxyxy/NyyyNy/..yy low muzzle
c 12 .O...O/.O..O/.xzzxx/.xHAxyy/.xxyxxy/ULUxyyy/.yNyy tusks
d 13 ....O/O..O/.Ozzxx/xxzxxxy/.HAxyyy/.LLxyy/.AAyy cattle horns
e 12 ..O.O.O/O.OOOO/.O.OO/..zzxxy/.xHAxyy/Oxxyyxy/yxyy/..y antlers
f 12 ..OO.O/.O..OO/O.O.xxx/.xxzxxy/.HAxyxy/LLxyxy/yyxyy/..xy curled horn
g 13 ...xxx/..xzxxy/.zxxzxy/.ANxyxy/.xONyxy/xx.N.yy/xy/.xy/..x trunk
h 14 .zx..zx/.xxzxxx/.xHAxAH/OxUOOxx/xxAAxyy/yxxyyy/..yx bear
i 12 ....zz/O..Oxxx/.Ozzxxx/.zHAxxy/NOxxxyy/.Nyxyy/..yy horned frill
j 12 x....x/xx..xx/.zxxxy/.xHAxy/.Oxxxxy/Oxxyxy/yyyxyy long ears
k 14 .xxzx/.zxxxy/xAHxxy/UUxxxy/yyxyy short snout
l 14 ..N.N./N.N.N.N/.zxzxzx/.xHAxxy/Oxxxyxy/.yxyyy/..yy frill
m 13 ..Z..Z/..O.O/.xzzxy/.xAHxy/OxLxyy/.yxyy/..y short horns
n 14 ...zx/.zzxzx/.HAxxy/zxxxxy/xxxyy broad jaw
o 13 ...x.../.zxzxxy/zxAHxyy/xxxxyxy/ANNNNAy/.YUYxy/...xy bellowing
p 13 .zzzzz/zxxHAxx/xxxxxxx/NyNNNyx/.AYYAxy/.NNxxxy/..yyy heavy jaw
q 11 ..XX.X./..XHXX/.zzzzxx/zxxHAxy/xxxxyyy/NyNNNxy/.YYUyyy/..Nxxy/...yy royal jaw
r 15 ...z/.zzxxxy/zAHxxy/xxxxyy/UU...y flicking tongue
s 13 ...G/.zzGzxx/.ANxxyy/xxxUUxy/yxyxyyy/..x.y tendrils
t 15 ..z..z/.NAxxNA/xzxxxxy/UUxxxyy/yyxyyy bulging eyes
u 14 ...zz/.zzxxx/xxHAxxx/xxyyxxy/.N.Nxxy/..xyy fangs
v 12 ..zz/...xx/.zzxzyx/xHAxAxx/xxxxxyy/yyxxyyy/.xyxy crest
w 13 ...z.x/..zzxz/.xANxxy/xxyxxxy/NxyyNy/..yy ear fins
x 23 .x.z.x/.xxxzxy/HAxxxAH/xxUUxxx/NxyyyxN/..yyy mask
y 13 ....zx/..zxzyy/.xHAxyx/xxxxxxy/.yyxxyy/..yy long snout
z 24 ..zx/.zzxx/xNAxxy/xxUxy/.yyy newt
1 44 ...z/.zxxxy/.xxxyy/xyxxyy/.yxy neck
2 34 .z.z..z/.xxxzxx/..xxzxy/.xxyyy/.yyy spines
3 45 ..x/.xxx/xxyxx/xxyxy/.xxy shoulder
4 34 ..xxzx/.xxzxxy/.zzxzy/.xxyy/.yy hide fold
5 34 ..OO/..PQO/.Qxzxxy/.xyyy/.y scale
6 35 ..zzx/..zxx/..xxy/.xxxxxy/.yxyy neck
""")
cards(613,"QJKGAA","613 GyvoL Tdgpe".replace('pe','p'))
cards(621,"QJKGAA","621 lpwpX WkvoG".replace('pwp','swp'))
cards(625,"QJKGAA","625 Idpq")
cards(627,"QJKGAA","627 GxvyF Yewz")
cards(629,"QJKGAA","""
629 bqruX jzonh Ggwr lpfz mdk1N
634 PmgvF tifuH srqt agmsb Jbcz
639 RnaeQ Avpa KdlyN akbo ynlt
644 jhfwd ihqz Wrq3 Mrg2 Qtl5
649 Hxw4L BofvO rlbzX nggz YzdiH
654 bgiw Htbo Vjfz EosoT Fxk6
659 aqwwa Morz YbdlL Qgmy spiZ
664 csgwX Rrn2j ZpxvN".replace('px','fx')+" Ltb6M kgnr
669 JwpnF dkir XbhtD LnpkN mluu
674 gqbtH rujz Hhsi YynoI ozq4
679 Whmo idtwX Vgqg Blvaa jtflc
684 AesjH Wkcm Vtru Iazn zcxp
689 Ygw2 beyrd ehszX xfviO glmtQ
694 upntk Wjm5 DaghX VefzW Cgxl
699 bceyO qvziA hhnvj Gyl3 iwpz
704 rshkQ
""".replace('spiZ','spiz').replace('ZpxvN".replace(\'px\',\'fx\')+"','ZfxvN'))
cards(705,"QJKGAA","705 uygaS Zsvc".replace("svc","svb"))
cards(712,"QJKGAA","712 pycaB ZhgfR YvmdX")
cards(724,"QJKGAA","724 VulsJ")
cards(726,"QJKGAA","726 ragg sdhhX".replace("dhh","dhh"))
cards(729,"QJKGAA","729 MvffP cfmeT Ptnc _vmdQ DxgiS""".replace(" _vmdQ"," _vmdQ") if False else "729 MvffP cfmeT Ptnc")
cards(733,"QJKGAA","733 TagiQ")
cards(734,"QJKGAA","""
734 xgaea wpmhX mrj1 GznlB jskkJ
739 Zexpk nwtjX ebgnQ Roav".replace("Roav","Rjav")+" lfl3i
744 Yxbcg Vjqo Wvgd gokm bqwy
749 zfwxN Ydh1N cse2D KmfmP thha
754 CqgjH syze jboiV Ocrt grq6X
759 fbyjA etcck Quatn irbn Gvs5q
764 gunzX hgqk Vezg Xrpd Qdto
769 HgduO smlv hkenB kfi1 tavfL
774 dgiwH jercL ijbx zmpoA hlmk
779 cjn3I Fga2w Kiqj Fpbc CuviF
784 ovdfX fczaJ gbqnh Wdjt jgmfT
789 NwaiL JexdG apemF Vrw3 Yfvo
794 Grg2 WnqtO lsdeG Vsaln ZpffM
799 Uye6M nidxO Pwgob ucdjX Vgwt
804 mfj4 yuxcA fngl gkeeH zdv3
809 Eikr YhmwL Wkbgk Dthm hcxd
""".replace('Roav".replace("Roav","Rjav")+"','Rjav').replace('gokm','gxkm'))
st("W","""
a 61 .....x/...xxx/..zxxx/.zxxyx/.xxxyy/xxxy.y/xy.y wing arch
b 43 ..zzxxxxz/.zxxyy..xy/xxyy.x...y/xy...x/.x steep wing
c 70 ...x/..zz/.zxx/xzxx/xxyxy/xy.xyx/y..xyyx/.x...y swept wing
d 51 ....xz/...zxxz/..zxyyx/.xxy..x/xxx...y/xy....y/x long wing
e 32 ..x....xz/..xx..zx/.xxzxxz/.xxxxxy/..yxyy/...xx split fin
f 72 ........x/......zx/..xzxxx/.xxxyyx/xxyx..y/x..y wing tip
g 60 .z/.zx/.zxx/.xxxy/.yxxyy/.xxy.y/xx..x/x hooked pinion
h 61 .......x/....xxx/..zxxxxy/.zxxxyyy/zxxyyyxx/xxyyxxy/yxyy broad wing
i 53 .......z/.....zxx/..zxxxxx/.xxxyyxy/xxxyy..y low wing
j 40 ....zx/...zxy/..xzxy/..zxxy/...xxy/..xy..x/..x....x/.x pointed wing
k 60 ......z/.....zx/...zzxy/..zxxxy/.zzxxy/xxyxy/yxx/y feather fan
l 41 ..x/..xzx/.zxxxyx/.xxxyyx/..yyxyy/...yx/....x rounded wing
m 51 ...xx..z/..xzx.zx/..zxxxxy/.xxxxxy/.xyxxxy/..xyyy/...y notched fin
n 72 .x..x..x/.xxxzxx/.xzxxx/xzxxxy/xxxyy/x split rays
o 53 ..zxxx/.zxxyxx/.xyy.yxy/xx....yx/x......y curved fin
p 51 ..zxxx/.zxyyx/zx...xy/xy..y.x/.xy..../..xy/..xx loop wing
q 53 .....zx/..zzxx/..zxxy/.zxxy/.xy pointed fin
r 70 ....xx/..xzxyx/.zxxyyx/zxyy..y/xyxy..y/xx.x/.yx/..x rising wing
s 60 ...zx/...zx/..zyxx/..zxxxy/.zxxyxy/.xxy..y/xy.y forked wing
t 52 ....zxxx/...zxyxx/..zxy..xy/.zxy...yy/zxx.....y/xy glide
u 62 .Z..Z/..Z.ZP/.ZxPxPP/.xPxPyP/xxyyy/x ribbed sail
v 61 ..x.x/.zx.x.x/.xxxxzx/.xzxxy/.xyyy/..yx/..x rays
w 71 ......Z/....ZZ/...ZP/..ZPZ/.ZPP/ZPP/PP foam crest
x 50 .x....x/.zx..zx/.zxxzx/..xxxx/..xxyy/..xyyyx/...xy/...x twin wing
y 62 ...x../.z.xx/.xxzx/..xxxy/..xyy/.xx dorsal ridge
z 61 ..z/.zx/.zxx/.xxy/..xy/.xx/..x blade fin
A 40 ......Z/.....ZP/.x..ZP/.ZPPPN/.PPNZPPQ/PPPQPxPPPP/P.AAxRR..QP/..PP.....Q metal wing
B 70 .H.X.H/.XXXHX/.XXXXX/..xxy/..xy/..yx/..x crown fin
C 61 ..Z...Z/..P..Z/..x.P/..xP/..xx/..xy/..x horned crest
D 73 .zxxzx/.xUxUxx/.xxUxxx/..xyxy shoulder
E 53 .xzxx/..zzxx/.zxxyxy/xxxxy/xx dorsal membrane
F 90 .Z/..W/.Z/..B/.W/Z bubbles
G 31 .......W/..W..WW/.ZZ.BZ/..ZBW/.zxxx/..xyxy water crest
""")
st("F","""
a b5 ...x/..zx/.zxx/xxy./.xyy/..xx/...x forked tail
b a8 .zzzx/xxyxx/yy..xy/....xy/....x downturned tail
c b6 ..x/.zxzx/..xxx/.xxyx/.xyy/...x fan
d b3 ...x/..x/..x/.xx/xxy/xxy/.x rising tail
e a8 .zxx/xyyx.../..xx/..xyx/..xxyx/..y split fin
f a6 .....x/...xx/.zxxx/xxxyy/.xyxy/..x.y fan tail
g a6 ..x.x/.zx.x/.zxxx/xxxxx/.xyxxy/..y.yx tufted tail
h a7 ...xx/.zxxy/xxxyx/..xyx/..yyx/....x long fin
i a9 xxyy/..xx/...x/..yx/..xy bend
j a5 ..x..x/..x.x/..xxx/.xxxy/xxy/.xy rising fork
k a8 .zzxxx/xxxy./..xyx/....yx/.....y ribbon
l b5 ...x/..xx/.xxy/xxx/.xyx/..yx/..yx/..y long fluke
m b6 ...x/.zxx/xxxx/xyxy/y..x/..y/..x/.x streamers
n a7 .....x/.zxxx/xxxy/..xx/..xxy/..xxy/..xy sail
o b7 ....x/.xxx/xy/.xx/..x/..xy trailing fork
p a6 ....z/...zx/.xxx/.xyy/..xxx/..yyx/....x thick tail
q b4 ...z/..zx/..xx/..xy/.xxxy/xxxy/.xxy/..xy paddle
r b7 ...x/.xxx/xxx/..xy/..xyx/..y.y twin tips
s b8 ..xx/.zxx/xyyy/...x little fin
t a8 ....x/.xxx/xxy/..x/...x/...x/...y hooked tail
u b6 ..xx/.zx/xx/..x/...x/..x/.x whip
v 97 ..zxzx/.zxyyxx/xxxy..x/yxy..xy/.xyyx/..xyyy flukes
w 97 ...xx/..zx.xy/.xxx.yx/xyxyyx/..yy loop
x a7 .x..x/..xx/xxyyx/..xyy/....x crossed tail
y b5 ..x/..zx/.xyx/.xy/xyy/.xyx/..xy/..xy/...x long plume
z b6 .zzxx/..zxx/xxyxy/xyxx/.xxyx/..xyy fan
""")
st("P","""
a 5a .xy..xy/xy...y/O...O talons
b 6a xx.yxy/.y..xy/.O...N bent claws
c 5a yx.y./.x..x/.yy..y/..O..O diving
d 4a .x..xx/.xy..y/..y..y/.ON.ON raised claws
e 5a .xxyxy/.xyxy/..yx./...y folded legs
f 5a .xxyxy/..y..x/Oyy..yx/......O split kick
g 5a ..xxxx/..yxxxy/...yyyy/....y belly fin
h 5a .xxyx/.xyyy/.y pointed fin
i 4a ..x..x/.xyx.xy/xy..y.x/y...y..y/...x hanging membranes
j 4a ..x...x/.x...xx/y....x/....yy/...O curved claw
k 5a xx..x/xy..yx/.y..yy/..y..xy/...y ribbons
l 5a .xxxxy/.yyxxyx/...yyxy/....yyy/.....x keel
m 4a .xxxyy/xy..yy/y..y parallel fins
n 6a .xxyx/.yyxy/..xy/..y symmetrically finned
o 6a xxyx/..yy/..x racing fin
p 5a ..xy/.xx/.xy/..xy/..x ventral lobe
q 4a ..xxxx/.yxyyxx/.yx.xyxy/y...y..y fringe
r 6a .xyxy/.yx.xy/y../xy curled fin
s 4a ..xxxy/.xyxxxy/y..y.yy/..y...y forked keel
t 5a ...x/..xy/.xy./.y../.x streamer
u 4a ..yyxy/.yyxxy/..yx/.yy spur
v 6a .xyyx/..xyy/..x.xy/...x.yx/...y double tail
w 4a ..xx./.xxyy./x.y.y/y..x beard
x 5a .yyx/y.xy/..xx/..xyx/..y split fin
y 6a xxyxy/..xy/..yx/..yxy/....y angled keel
z 4a .xyyxy/.yx..yy/.y...xy/y.....y trailing streamers
""")
st("U","""
a 15 ..zzxx/.zxxxyy/TANxxyy/CCxxxyy/.yxyy hooked beak
b 14 ...xzx/..zxxxy/.xNAxxY/OOxxxxy/KKKyxxy/...xyy hawk bill
c 14 ..zzz/.zxxxyy/.NAxxy/CCCxxy/XXxyyy/..xyx duck bill
d 14 ..x...x/..zx.xx/.xzxxxy/.HAxAHx/OxyUxyy/.NyNNyy/.y..y long ears
e 15 .x..x./.xxzxxy/.xHAxxy/.LxUxxy/.yyNNy short fang
f 24 x...x/xxzzxx/xUxxUx/xHAxAH/xxUxxxy/.NyNNy/.yxyy muzzle
g 16 .x...x/.xzxxx/.HANxy/UOxxxy/yNxyy tiny fangs
h 14 ..xxzx/.zxzxx/.ANxxyx/Xxxxxyy/KKKxyx/...yy bird
i 15 .x.x..x/.xzxzxx/.xUxUxy/HAxxxAH/xxUUxyy/.yNNy leaf nose
j 14 ...zx/.x.zyyx/.zxzxxy/.xHANxy/NxxUxyy/.yNyy/..y bat muzzle
k 15 ..x..x/.zxzxx/.ANxxyy/xxxxxyy/NNNxxy/.yy fish teeth
l 16 ..zxzz/.xANxxy/xxxxxxy/Uyyxyyy round mouth
m 16 .zzzxx/zxHAxxy/xxxxxyy/xxxyyy/.yyy blunt face
n 15 ...zx/.zzxxxy/.xNAxyy/xxxyxyy/UUxyxy/.yy gills
o 16 ..zxzx/.zHAxxy/xxxxyxy/NNNxyyy/.xxyy fanged jaw
p 15 ..zzzx/.zxxxyx/xxANxxy/xxxxxyy/NOOOxxy/yNNyy big jaw
q 16 ..zzxxx/.xNAxyx/xxxyxxy/U.xyxyy/....y notched lips
r 15 ....xx/.zzzxxy/xANxxxy/xxxxyyy/yNNxxy/.yyy pike
s 16 .xxzx/.ANxxx/xxxxyxy/yxyxyy small head
t 14 ..zzz/.zxzxx/.xHAxxy/xzxxyxy/xxxxxyy/NNNyxy/.yy arched face
u 15 ..zzxx/.xxzxx/.HAxAHx/Uxxxxxy/.NNNyy/..yy twin eyes
v 16 ...zzz/.xzxxyy/xANxxxy/Uxxyxyy/.yxyy puckered lip
w 14 ...xx/..zxxzx/.xxANxx/xxxyxxy/xxxxyyy/NyNNNyy/.yy big bite
x 15 .zzxxzx/zxxxxyx/xHAxxyy/xxxxyyy/OOxyy/.yy square snout
y 15 ..x.x.x/.zxzxxy/xANxxx/xxxxxyy/OYyxyyy/..yy fin rays
z 16 ..zzz/.zxxxy/.NAxxy/xxyxyy/y.yyy flat head
1 66 .zzz/xxyyy/xxyxx/yyxy neck plates
2 46 ..xzzx/.zxzxxy/xxyxyxy/y..yyy/....yy fins
3 55 .Zxx../.xzzxyy/.yxxxy/xxxxyyy/.yx.xy ruff
4 36 ..zx..x/..xzzxy/.yxxxxy/y.xyxy/..y spread fins
5 56 ..xz.../..xzxxy/.zxyxyy/xxyxyy gold scales
6 45 ...x.z/..xzzxx/.xxyyxx/.xxxyxy/x..yyy/..y spiny collar
7 15 ...PPR/.PZPRR/PPxxRyy/.PXXPP/..RRRR metal nose
8 15 ..zzxx/.zxxAxx/xxxAAxy/xxxAxxy/Oxxyyyy/..yy side eye
9 14 ..xxxx/.zxxxxz/xxANxxx/xxxAxxxy/xxxxyxyy/yyNNNyy/..xy ballfish
""")
cards(108,"WFPKUA","108 tbcb c".replace(" ","",0).replace("b c","bc"))
cards(111,"WFPKUA","111 peged")
cards(114,"WFPKUA","114 cyali".replace('i','a')+" kmbfh gdajb zosqgH")
cards(122,"WFPKUA","122 hvdlbT")
cards(127,"WFPKUA","127 Akoc7N")
cards(131,"WFPKUA","""
131 mosqf txgk4O bsaig decrj kyizmG
136 lqpw2 nvdlfX hakoe geapj Wjxt3
141 aimfe pefa1X urhiw roabg ojdky
146 elcxf a sbqi".replace("a sb","asb")+" fnaye Ltatg".replace("L","l")+" qcwqi
151 vaksh yrdgeF czisfW xdfld knadf
156 qsefg gtahgX mfhwe sycra bliub
161 zvpleA gcisuQ jtazf faabe nwgqjN
166 hlwph kxbdiX xydgjA aobtf qknqe
171 rlghhX oqbfg ssfrj itdjf wsayaU
176 dnltiO hqfs4b ybaie ovbz6F vhdgbE
181 rrlxfJ mufli oejtd jwgxhE ancuh
186 zxbjeQ tckwf becrg Xkdba".replace("X","x")+" nxaq2
191 gdzy6C fagig qhbfd kycarM elcgaX
196 hjbbgN mvtz4X qkmoeO tbhee sdaff
201 pcakc wswb1
""".replace('Wj','wj').replace('a sbqi".replace("a sb","asb")+"','asbqi').replace('Ltatg".replace("L","l")+"','ltatg').replace('Xkdba".replace("X","x")+"','xkdba'))
cards(311,"WFPKUA","311 pjmdvG Bqgzt")
cards(322,"WFPKUA","322 vmira".replace("a","r")+"")
cards(327,"WFPKUA","327 nlqgpL")
cards(329,"WFPKUA","329 FvmpxH")
cards(533,"WFPKUA","533 sklz9")
cards(538,"WFPKUA","""
538 qosqs ychozG gydlra tgrxn Xqiz4M
543 ohzl2 nfkhkB caqmpI zevbs mhsexG
548 rxml1E jtlcw uepznA hazgwX cwpor
553 yvtksO olhjr acrt4F ennk2i gbhnyj
558 ktqtlJ prkxtb qsnfzY ivlkw msmsc".replace("msmsc","msmsv")+"
563 wfypwH xatmub dvvsh".replace("h","l")+" nwlk2G zxpwu
568 fhygnC pcldqL ulqev jfpx3 bzwtk
573 ysris rfoqz efnyo dkstpM Vqvzr".replace("V","v")+"
578 bnwln tpvws zjtgeb ryeio hmnkwE
583 jdiqzb".replace("iq","oq")+" lxsft qhzdo tsygmD wphzr
588 erlgwS cjkbtG ogdhr tqalcL".replace("c","6")+" glzswO
593 awvomn".replace("mn","sn")+" uppirB vmhku lydmx keaq3X
598 ctqplF mjmct hpynpH igofqP DfswsO
603 Fvzs5O dlpbuG njotrA qlmxeM".replace("e","z")+" ggwfy
608 bsrtwD rqlhvk oanfs
""".replace('Xqi','xqi').replace('msmsc".replace("msmsc","msmsv")+"','msmsv').replace('dvvsh".replace("h","l")+"','dvvsl').replace('Vqvzr".replace("V","v")+"','vqvzr').replace('jdiqzb".replace("iq","oq")+"','jdoqzb').replace('tqalcL".replace("c","6")+"','tqal6L').replace('awvomn".replace("mn","sn")+"','awvosn').replace('qlmxeM".replace("e","z")+"','qlmxzM'))
st("S","""
a 46 ...xx/..zxxy/.zxxy/zxxy/xxy/yyy raised neck
b 45 ...zz/..zxxxy/..yyxxxy/....yxx/.zxxxxy/xxxyy/y S curve
c 55 .zzx/xzxxy/xxyxy/.yxxy/.xxy/xyy braided neck
d 47 ...zzzx/..zxxyxx/xxxyyyxx/yyy...yy low arch
e 47 .zzxx/.xxxxy/.xyxxy/xxxxy/yyy knot
f 46 .zx/zxxx/xxxxy/xyyxxy/xxxyxy/yyyxyx curled breast
g 56 .zzzxx/zxxyyxy/xxxyyxxy/yxyxxyyy/xxxyy/yy coiled neck
h 45 ...zx/.zzxxy/.xxyxxy/.xyyyxy/xxyxxxy/xxxyyy/yy loop
i 55 .zxx/zxzyx/xyxxyx/yxyxxyy/xyxyxyx/xyyxyyy segmented neck
j 45 .zxx/zzxxy/xxxxxy/yyxxxy/..xxxy/.xxyy/.yy arched chest
k 56 ..zxx/.xxyxx/xxyxxy/yyxxxy/.xxyy/xyy short coil
l 46 ..zzzz/.zxxyxy/xxyxxyxy/yyxyxxxy/.xxyxyy/xyyy segmented back
m 44 ...zx/...xzxy/..xxxyxy/..yyyxxy/....zxy/.zxxxy/xxxyy long neck
n 57 .zzzx/xxxyxy/yxxyxxy/yxyxyxy/yyxyyy segmented arch
o 46 ...zzxx/.zzxxxxy/zxxyyyxy/xxy..xxy/xy..xyy/y trailing arch
p 56 .zzzx/zxyxyx/xyxyxy/yxxyxx/xxxyyy/yyy curled trunk
q 57 .zzx/xxxxy/yyxxy/..xxxy/.xyyy hook
r 55 ..zz/.zzxx/zxyyxy/xxyyxxy/yxxyxxy/.yxxxy triple coil
s 56 ...xxx/..xzzxx/.zxyyyx/xxxyxyy/yyyxxxy/.yyxy zigzag
t 45 ..zzx/..xxxxy/.zxyxxy/.xyxxy/xxxyy/xyy/y hood
u 46 ..zzx/..xyxx/.xyxyxy/zxyxyxy/xxxyyxxy/yyxyxyy banded back
v 47 ..zxx/.xxzxxy/xxyyxxy/xy.xxxxy/..yyxxy waving back
w 56 ..zxz/.xxzxxy/xxyxyxy/yyxyxyxy/..xyxyy/.xyyy pleated back
x 45 .zxx/zxyxy/xxyxx/.yxxy/..xxy/..xyxy/.xxyy narrow throat
y 47 ..zxzx/.zxxyxxy/xxxyxxyx/yxyyyxxy/yy..xyy ridges
z 46 ..zzxx/.zxzxxx/xzxxxyxy/xxxyxxyx/yyxyyyxy/.yy..xyy mantle
""")
st("V","""
a 13 ..zzxx/.zxHAxx/xxxxxxy/NyyNNxy/..Y.xy/.Y open fangs
b 14 .zxxzzx/zxHAxxy/xxyyyxy/UUIDxyy/....x split tongue
c 22 ..zzx/.zxxzx/zxHAxxy/xxxxxyy/NyyyNxy/...U.xy/..U hooded cobra
d 15 ...zx/.zzxxxy/xHAxxxy/xxxxyy/U..xxy/UU tongue
e 13 ...zz/.zxxzx/.xNAxxx/xxxyxxy/yyyxyy/.yxxy round eye
f 14 ..x..x/.zzxxzx/xHAxxxy/xyyyxxy/.N..Nxy horns
g 23 ..zzx/.zxzxx/HAxxAH/xxyyxx/NxyyxN/..UU/..U forked chin
h 23 .zzxxx/zxANxxy/xxxxyyy/yyyUxy/...U.x/..U mask
i 14 ..xzxxx/.zxzxxy/xAHxxxy/xxyyNxy/YUY..y/NYNNxy snapping jaws
j 15 .zzzx/.ANxxxy/xxxxxyy/xyxyyy/U..x flat snout
k 24 .zzx/zAHAxy/xxyyxxy/N..Nxxy/.UU..y/U curved fangs
l 12 .z..x./.xzzxx/xxHAxxy/xxxxyxy/UyNyNxy/U...xxy/.U...y high crest
m 22 ..zzx/.zxxxxy/zxHAxxy/xxxyyxx/xxyyyyx/yxy..xy/.y...y cobra hood
n 14 ..xxxz/.zxzxxx/xHAxxyy/xyyyxy/NyNNxy teeth
o 24 ..xxx/.zzxzxx/xANxxyy/xxxyxy/NyyNxy tiny jaws
p 15 ..zzx/.Zxxzxx/xAHxxyy/.xxxyxy/y..xy pointed face
q 13 ...xzxx/..zxHAx/.xxxxxxy/xxyyyyxy/yUy..xxy/.U...y/Y hooked head
r 14 ...zx/.xzzxx/xAHxxxy/Nxxxxxy/yyNNxy wide mouth
s 22 ..zxz/.xxxzx/HAxAHxy/OxxxOx/.N.Nxy/.y.xxy/..xxy glaring eyes
t 24 .zxx/zxHAxy/xxxyxy/Uyyxy/..xy short snout
u 15 ..zzxx/.xzxxy/xNAxxxy/xyNNxyy/NANNxy teeth
v 14 ..zzzx/.xHANxy/zxxyyyy/xxyNxxy/y....x upward gaze
w 22 ..x.z/.xxzxx/xxxzxxy/.HAxAHx/..xxxxy/.NyyNy/.y.xxy heavy brow
x 13 ...zzz/.zzzxxy/xxHAxxy/xxxxyxy/yyyUxxy/...Uyx/..U lance tongue
y 14 ...xx/.zzxxx/zxxxxx/xyxyyy/yxxxy/..yy folded tip
z 25 ..zxxx/.zxxxxy/xxyyxx/yy..xy/..xxy blind coil
1 14 ...zzxx/.zxNNNx/.xNYDYNx/xNYAAYNx/xNYUYYNx/.xNNNNy/..yyyy circle of teeth
2 24 ..zzx/.zxNxx/xNAYNxy/xYADNxy/.xNNxy/..yy tooth ring
3 14 ...zzx/..xxyxx/.NxYAxy/xNYUAxy/xNxYYxy/.NNNxy/..yy open maw
4 15 ...xzx/.zxyxxy/xxyxyxy/Uyyxyxy/..xyyy feeding tip
5 13 ....x/.xxzxxx/xxNYNxy/xNYAYNx/.xNYNx/.yxxxxy/...yyy drill mouth
6 24 ..zzxx/.zxYYNx/xxNYANx/xxYYYYx/.xNNNx/..yy side teeth
7 15 ..zzxx/.xNNNx/xNYAYNx/xxNYNxy/.yxxyy round maw
8 13 ..z..z/.xxzzxx/xxyyyxy/NxYUYxy/.NyyNx/.xxyy/..y forked maw
9 14 ..zzxx/.zxyyxy/xxNNNxy/yyYAayy/.NYYNxy/..yyy worm jaws
0 24 .xzxx/xxNxxx/xNYNxxy/xNxxyy/.xxxy single barb
A 13 ..z..x/.xxzzxx/xHAxAHx/xxUUxxy/yxyxyxy/.yx.y.y/y.y..y tendrils
B 22 ...zz/..xxxx/.xzxzxx/xHAxAHx/xxyxxyy/yxyxyxx/x.x.y.y/.y.x..y kraken
C 12 ..zxxxx/.zxxxxxy/xxANANxx/yxxUUxyy/xxyxyxxy/.x.x..xy/x..y.y/y..x..y squid
D 12 ...zzx/.zzzxxx/zxzxxxxy/xHAxAHxy/xxUUUUxx/.xyxyxyx/.x.xxy.y/x..y..y smiling squid
E 15 .xxzxz/xxAHAxx/xANNNxxy/xxAAAxxy/yxyyyxyy/.y.y.y watcher
F 13 ..xzzxx/.zzNANx/xANNAANx/xNAAANNx/xNNANxyy/yxxNNxy/.yxyyy whirlpool
G 24 ...zzxx/.zzxxxxy/NPPPAHxx/...xxxy/....NNy lance bill
H 12 ...xx.x/xx.HAHx.xx/HAx.xx.AH/.xx.xxx.xx/.x.xx.x.x/xx.HAH.x/HAx.x.AH/xxx.xx.x six mouths
I 01 .xx...xx...xx/.HA..AHA...AH/.xx...xx...xx/..xx..xx..xx/.xx.x.xx.x.xx/HAx.x.xx.x.AH/..xxx.xx.xxx/..xyxxxx.xxy many heads
""".replace('UUID','UUUD').replace('YAa','YAA'))
cards(315,"QJSVA","315 CnzH RroF")
cards(318,"QJSVA","318 sqzBq GomhE".replace('mh','m'))
cards(321,"QJSVA","321 wrzCX")
cards(323,"QJSVA","323 WozDP")
cards(325,"QJSVA","325 YnlAF")
cards(328,"QJSVA","328 FtyGh")
cards(330,"QJSVA","""
330 Wpof Gqbi inpAN lgdyX gwkjF
335 uorb hnsj RndkM VpmxN Bqnz
340 brtfH dpey YnlyE etyvG cpodF
345 Wgav YoryO Xnjha Vbnv Trsz
350 bqrw rpgjG SiiyW Wqqz jygrF
355 Ktdz VowyG gphdE OgrAH JnoyL
360 XrbvM Sqdtn ukvyH bygc OqnhA
365 tpeje namfa Cuon".replace("uon","fon")+" Gdrz Uqdr
370 rnejX hpni dqvd vpeoG supg".replace("upg","wpg")+"
375 Ynmas zoncG dbvA WprjA VglzN
380 WqayJ jnjzb Yoghf volaj VewrC
385 bpytk lrdp Wnqs ynqj avky
390 Hzze zpgt swwmL Gonvi giwp
395 crvbs vbnh Dpase Urtsy".replace("tsy","tsY")+" pooc
400 zqrtd MnhzG WrjhL Qnbin pzwk
405 yfrqB xqusP bdnen Vnyl alwo
410 FiwgH TqhfR lnzAJ rsezG Gpvia
415 qrrlF avdq nohtA gziog iqdh
420 Jpsj
""".replace('Cuon".replace("uon","fon")+"','Cfon').replace('supg".replace("upg","wpg")+"','swpg').replace('Urtsy".replace("tsy","tsY")+"','UrtsY'))
cards(923,"QJSVA","923 zqtc")
cards(929,"QJSVA","929 GnZI".replace('Z','z')+" Enmhq")
cards(933,"QJSVA","933 bpmj")
cards(938,"QJSVA","938 sopxX")
cards(939,"QJSVA","""
939 Vqno xozb jprv luti".replace("uti","fti")+" Wpsa
944 gpdyF sqhgh lfoe Gpmc VyraD
949 CnvqQ Jonla rlel TpkgX Bqmx
954 OqjvM bpys VrasH Wfzy hzbwO
959 dqodE GbwwA Wtej YclqF kpbg
964 biua EgsbH vnhd iqxwH oqjma
969 Tqvck Vrwyj Xnmh emlyG jydnf
974 mpazN FodrO lqet aumv srpgL
979 cnxkD WgfbM ypqk etwhb rons
984 Ipqx szpiO abvlN fnaqL Ddrg
989 VckcM Wfpyb Lrgaa sxrjJ BrmyG
994 gnytP nphnF ypbe UimwC QnuiX
999 hpqzE Gwlck knryW bqeo jjzt
1004 rnskE EqgiS hnqtb dterN hnpag
1009 GpmvB gptk Ywrwb VdlyX Woxd
1014 ZnnmH cpno OgdfD xrttC iqkj
""".replace('luti".replace("uti","fti"+"','lfti').replace('luti".replace("uti","fti")+"','lfti'))
cards(1114,"QJSVA","1114 lysi".replace("si","u4"))
cards(1122,"QJSVA","1122 Qnz1P")
cards(1125,"QJSVA","1125 Rrr8G Bnh5E")
cards(1127,"QJSVA","""
1127 rbjyF koq3 xnl9O Zgryh".replace("yh","yH")+" aph6
1132 Yty2 gqg4A dwi0 cqk7 Pou5
1137 mqw1H uqv6L Vav3a Bnem".replace("em","e8")+" hry2F
1142 Wpe4 Zpz7H Xolyq giz0 wrrzL
1147 irn5g Gnd3 thdy Hsl9J Csx1T
1152 ypb4 bpq8F Ygi0E bzm7 Fnh2N
1157 rqd4 Foq0 Swh5G dge6a Yas9O
1162 jpy3b TngzE Wbv1R Qol7 Dru0
1167 unp2H srx8F kqw9 Gfm1L lpz5X
1172 npk8 doeyE acs9 inp2A Qwryi
1177 Jpv5k Yqg6V Fue4G Akh3 Ofo9N
1182 Bzy1L Vfnt".replace("nt","n0")+" iae2a jyh8 zor7E
1187 Jyn5k upi4E GnnzR wzt6V bby2
1192 rpu0L vqf9b qnn8G Xwu1P zwz3H
1197 kpd6C Yir5L dpb2B wsi7N Ezr8F
1202 Dcj9 Kzv0C lvq5 gtm6 Vzx1
1207 lyo8L hpz3B QrqzI jgh9J fle2
1212 ayw1 Vpt4 isg0E kkx3D sbu7
1217 Wzu5 Lnm9F
""".replace('Zgryh".replace("yh","yH")+"','ZgryH').replace('Bnem".replace("em","e8")+"','Bwe8').replace('Vfnt".replace("nt","n0")+"','Vfn0'))
st("I","""
a 39 ...xxxyy/..x..x..y/.x..x....y/y...y.....y/y....y.....y splayed legs
b 28 ...xy..xx/..x..xx..x/.x..x..x..y/y...y..y...y/...y...y....y/..y.....y skittering
c 29 ..xxxxxxx/.x..xy..x.y/x...y.x..x.y/...y...y..y/...y...y..y claws
d 28 ....xxxy..x/.xx.x..xxx.x/x..x.x.x..x.x/y.x..y.y..y.y/..y.y...y..y/.y..y...y..y eight legs
e 38 ...xxxyxx../.xx.x.xx.x/x..x.x.x..x/y..x.x..y..y/...y.y...y/..y...y spider gait
f 29 ...x.x.x./.xx.xxx.xxy/x...x..x..y/.y.y...y.y/y..y..y..y hooked legs
g 38 .....xxyx/..xxx...x/..x.x.xx.x/.y.y.y.x..x/y..y.y..y.y/...y....y.y leaping
h 19 .....xxyxx/.xxxx...x..x/x...y..x....x/..y....y.....y/.y.....y stride
i 29 ....x.yxx/..xx.xx..x/.x..x.x...x/x..y..y....y bent legs
j 39 ...xxx..x/..x.x..x.x/.x..x...x.x/y..y....y..x/..y......y..y raised foot
k 29 .....x.x/..x.x.x.x/.x..x.y..x/x..y..y...y/y.y..y....y low legs
l 28 ...x.x.x.x/.xx.xxxxx.x/x.x.x.x.x..x/y.y.y.x..y.y/y.y...y..y./.y...y...y long spurs
m 39 ...xyxyx/.xx..x..x/x..xx...x/y..y...y straight shins
n 29 ....xxxx/.xxx.x.xyxx/x.x.x.x..x.x/y.y.y.y..y.y/..y..y....y hairy legs
o 48 ..xyxyx/.xx..x.xx/x...x..x.x/y...y..x..y/..yy...y tucked legs
p 29 ....xxxx/..xx.x..xy/.x..x..x..x/y..y.y.y...x/y..y.y..y...y wide stance
q 29 ....x..x/.xxx.xx.xx/x..x.x.x..x/..y.y..y...y/..y.y..y....y sprinting
r 39 .x.xx.xx./x.x.xx..xx/y..x.y....x/y.y..y.....y/.y....y leap
s 38 ....xxxx/.xxx.x.xxx/x...x.x..xy/y..yy..y..y/.y..y..y..y/..y...y..y tucked claws
t 19 ......x.x/..xxxx.x.x.x/.x.x.x.x..x.x/x.y.y..y...y..x/..y.y..y....y.y/.y...y..y overreach
u 68 xxx/xyx/yxy/.y stinger
v 58 .xxx/xxxy/xyy/y taper
w 68 xxxy/..xy/..yx/...y hook
x 58 .xxx/.xyy/.xyy/..x/.y thorn
y 68 xxxy/xyyx/.yyx/y..y split point
z 58 .xxx/.xyy/..xy short waist
""")
st("N","""
a 65 ....zz/...zxxx/...xxxy/..xyyxy/xyy.yy/yy bulb
b 54 ....zzz/...zxxxy/...xxzxyy/...xyxxyy/..xyxyyy/xxxy/yy banded shell
c 66 ....zzx/...zxxxy/.xyxyxyy/xxxyyyy/yy striped tail
d 64 ...zzzx/..zxzxxx/..xyxyxy/..xyxyxy/.xxyxyy/xx.yyy split wing covers
e 64 ....zzz/...zxxxy/..xxyyyy/.xxyxxyy/xxAxyxy/xxyyy plated back
f 55 .....zx/....zxxxy/....xxyxy/..xyyyxy/xxxy.xy/yy long waist
g 65 ....xzxx/...zxAxxy/..xAxyxxy/.xyxAxyy/xx.yyyy/yy spotted abdomen
h 65 ....zx/..zzAxx/..xAyxxA/.xyxxxAx/xxyyyyAy/yy..yyy bee bands
i 63 ....zx/...zxxx/...xxxxy/..xyxyxy/..xyxyxy/.xyyyy/xyy tall pod
j 56 .....zzz/....zxxxxy/..xxxyxyyy/xxxy..yyy/yy low waist
k 65 ...xxzx/..zxyxxy/..xxxyxy/.xyyxxxy/xx..yyy/yy rippled shell
l 65 ...zxzxx/..zxZAxx/.xxyAxxxy/xyyxyxyy/xx.yyyy/yy jewel
m 66 ...zxx/..zxzxx/.xxxyyy/xx.yyy short shell
n 54 .....xx/..zzxzxx/.zxAxxAxy/.xxxAxxxy/.yAxxxAyy/xxyyyyyy/yy spotted carapace
o 65 ...zzz/..xXxxz/.zxxyXxx/xXxyyyxy/yyxyyyxy/..yyyy gold spots
p 64 ...zzzz/..zxyzxx/.xxzAxxxy/.xxyAyxyy/xxxxyxyy/y.yyyyy beetle seam
q 65 ....xx/...zxzx/..xyxyzy/.xxyyyxy/xxy..yy/yy tapered bulb
r 54 .....zx/....zxzyx/...xyxzyx/..xxyyyxy/.xxxxxyy/xyxyyy/yy chitin ridge
s 66 ...zzxxx/..zAxAxxy/.xxAxAxyy/xxxAyAyy/yy..yyy striped sting
t 64 ....xx/...zxxx/..zxyyxx/.xxxyyxy/xxyyxxxy/y..yyyy folded shell
u 55 .....zzz/....zxyxx/...xxzxxy/.xxyyxyy/xxxyyyy/yy raised heart
v 55 ....zzz/..xzzxxx/.xxAAxAxy/xxAxxAxyy/xyxyyyyy/yy spotted oval
w 64 ..xxzzx/.xzyxyxx/.xxxyxxy/xyyyxyxy/xxxyyxyy/y.yyyyy ribbed oval
x 65 ....zxz/...zxxyx/.xxyHxyy/xxyyxxxy/xy..yyy/y eye spot
y 65 ....zzxxx/...zxyxxy/.xAAxAxyy/xxyyyyyy/xyy/y dark bands
z 64 ...zxx/..zxxxx/...xyxyx/.xxxyxyx/xxyAxxyy/xyyyyy wing joint
A 55 ..zzzzzx/..xAAHAx/..xGAAAx/..xxxxxx/.yyRRRyy/xxxyyy monitor
B 65 ..PPPPPP/.Pxxxxxx/.PAHAGAx/.Pxxxxxx/xPPRRRPP/y desk console
C 54 ...zzzzzx/...xBBBAx/...xBZZBx/...xBBBEx/...xxxxxx/..y.QQQ/xyyQQQQQ computer
D 54 ....PPPQ/...PxxxPQ/...PAHAxQ/...PxGxxQ/...PRRRRQ/.xxPQQQQQ/xyy server
E 55 ....xxxxx/....xAAAx/....xANAx/..xxxAANx/.xxyxxxxx/yyRRRRRRR terminal
F 64 ...xxxxx/...xBBW x/...xBWWx/...xBBBx/...xBBB x/.xyxxZxx/xy phone
""".replace("W x","Wx").replace("B x","Bx"))
st("E","""
a 14 .x..x/..xx/.zxxxy/.HAxxy/xxxyxy/yN.Ny mandibles
b 25 x..x/.xx/.zxxy/ANxxy/xxxxy/Ny.N round eye
c 14 x...x/.x.x/.zxxx/.ANxxy/yxxxxy/x..xy/.N.N long jaws
d 25 .x..x/..x.x/.zxxx/HAxAH/xxUxx/Ny.yN twin fangs
e 15 .x...x/..xzx/.xANxx/.zxxxy/NNyyNy pincers
f 16 .zxzx/.ANxxy/.xxxyy/OOyyNy bite
g 14 ...x/x.x/.xxxz/.HAxxxy/xxxxxyy/y.Ny.N/..y teeth
h 25 .x..x/.zxxxy/NANANx/xyxxyy/.NyyN facets
i 14 .x...x/..x.x/.zxzxx/NDxDDx/DDxDDx/.xUxyy/x fly eyes
j 16 ..zxzx/.zHAxy/xxxxxxy/.NNNy/.y.y low pincers
k 25 x..x/.zxzx/.AHxAH/xxxyxy/N...N/..N prongs
l 14 ..x.x/..xx/.xxzx/NHAxxxy/HHANxxy/.xxNNy/y...y jewel eye
m 14 ..O./.O.O/.Oxzx/xxANxx/yyyxxy/.NyNy beetle horn
n 15 ...x/.xxzxx/xAHHAx/xxxyxy/NyxNy/.yy brow
o 25 ..zzz/.xxxxxy/HAHHAH/xxxxyy/NyyNy spider eyes
p 16 ..zzx/.xANxx/ANxANx/xxyyxy/NN..NN twin bites
q 15 ...x./.xzzxx/HAxAHx/.xyxyy/xNyNy/..y hooks
r 25 .zxxz/xANANx/xxxxxxy/yNxNyy/N..N long fangs
s 15 .zzxxx/xHAHAxx/HHxHHxx/xyyxyyy/.NNyNy clusters
t 25 .x.zz/.xzxzx/ANANAN/xxxxxy/yNyyNy/.N.N triple eyes
u 16 .zxxx/.HAxxy/.xxxyy/.NyNy/N...N/..y claws
v 14 .x..x/..x.xx/.xzxzx/.HAxxy/.xyxyy/xy.Ny/y proboscis
w 16 .zzzxx/.xNAxy/.xxxxxy/x..y.y/y/y long needle
x 15 x...x/.x.x/.xxzx/.HAxxy/.xyyy/yxx/x/y sting
y 15 ..xx/.zxxxy/NAxxxy/.xxxyy/.y.Ny/y/y piercing barb
z 15 ...x.z/.xzxzx/.xNAxx/.yzxxy/xy..yy/y/.x slender needle
1 46 ..zx/.zxxyy/xxyyxy/xy.y waist
2 36 ..z...x/..xzxxy/..zxxy/xxyxyy/y..y collar
3 46 .zzx/.zxxxy/.xyxyy/y.y.y fringes
4 46 /.zzxx/xxyyxy/xxyy/..y folded plate
5 35 ...x...x/.x..x.x/.zxzxx/.xxyxy/.xyxxy/y..yy joint
6 56 .zzx/.xxxy/xyxy/yyy thorax
A 25 ..xxx/.xRAx/AAAHAx/xPxRxy/yNyNyN scanner
B 16 ..PPxx/.xGAGx/Axxxxxy/xxPPxy/N..N lens
C 15 .x...x/..xxxy/.zANxx/yxAxyy/xPPxyy/.y..N chip
D 15 .zxzx/.xGAGx/.ALLAx/PPxxxy/N..N sensors
""")
cards(0,"QINEAA","0 brpm _maiI".replace("_maiI","Wi aiI".replace(" ","")))
cards(5,"QINEAA","5 _iab _mckd")
cards(8,"WINEAA","8 xjfvG koscE")
cards(15,"WINEAA","15 CtnsS gkhhR")
cards(20,"QINEAA","20 PtdmE")
cards(23,"QINEAA","""
23 Srpj GfdgN Tlwk xnpmE _ijb
28 _rme hjfaO owr2 Qti3 Jdak
33 _olkF Ofv5 JuydW byea".replace("byea","bhea")+" Huxn
38 EdtcG TgrfB QjmaE _oab
""".replace('byea".replace("byea","bhea"+"','bhea').replace('byea".replace("byea","bhea")+"','bhea'))
cards(42,"WINEAA","42 itqgG emhxN")
cards(44,"QINEAA","44 Jxz4 QhtaF _qtgB")
cards(47,"WINEAA","47 ldsv")
cards(48,"QINEAA","""
48 Ryte Zvo5 sblnF GnujN orr1
53 Xcmd vrbbO Wikl _gdaW _ima
58 tdxf nzj3 Glnr voth yrvrG
63 _ngq unqb TtemW wspvO Lhsj
68 SWpe".replace("W","v")+" _xwc Gknh eldqB FtevO
73 Zdro Cfwa iunsT drveF dboo
78 GhcaW ktzhX SttmR hvx2N _sqn
83 Lwc2O _imbW Yqihj Wdue _nlfQ
88 JcehV TgaaH _mjf XrucD qya4
93 Cyns".replace("y","d")+" _ikbO WebkS NwshB glci
98 _unoH byraX Cjgc _qsq Gksd
103 Qvz6 _moc TtfrG vbra Wcah
""".replace('SWpe".replace("W","v")+"','Svpe').replace('Cyns".replace("y","d")+"','Cdns'))
cards(1020,"QINEAA","1020 ZdnsL")
cards(1022,"QINEAA","1022 Htvov")
cards(1025,"QINEAA","1025 ElgpN _dwrF")
cards(1029,"QINEAA","1029 stusC EtnsG xorqH")
cards(1037,"QINEAA","1037 QtwpO")
cards(1039,"QINEAA","""
1039 Pdnsv cfrrC Btws _igob _lq4
1044 Xfmo RencO shvoI _kdt WgssG
1049 Ybnhn Vdnr mbli GtfpP _nlorX
1054 Vdi3J Wma1a _uwdk Woc2i Dqgq
1059 vgfab Cdz6F MltuL _ccdD _ijfF
1064 StvnL Yoap _vinO Ttg5 Yzlu
1069 Gdwj qloeN Msgt ksns Wfdu
1074 jbsna GmqiH _cyrd WiabP Werc
1079 _woi _etoQ _lbrF vvscL Wjnm
1084 Xtdk QlqpB _qtrj WdkqV _vbyN
1089 cfzsA Eenn _imp Vmmf _ijoi
1094 _oquX _hd3 ZgglN _kdc jhsqb
1099 wdvy _xmqX WenpI GporP Sfng
1104 Vvw3D Ytho _mn2a Wgmy OxlnA
1109 Wmm6L hfndb _ldsc lnamj _eq1
""")
cards(1220,"WINEAA","1220 _iAA qmBC goDb".replace("Db","DB")+" zprD")
cards(1225,"WINEAA","""
1225 _mfC yjCD _uB1A _zC2P _xD4C
1230 tmAA pkeB _iED mocaX _wD2E
1235 fjCC BuA4 jhFA
""")
cards(1239,"WINEAA","""
1239 edjz AxB3W skED ghBC pivAE
1244 ynhxR BlssN gtivO zlg5 _mfw
1249 jugyR ymttG _vjxN bxzwG rdfj
1254 zplvB klbxL htewF vzdy".replace("vz","vf")+" ruqxE
1259 icacj _wqz qomg ogivX pxhy
1264 bcdmE yvnfO qjryG Fglr ngnbD
1269 dhnzJ _qj2k _iavN vzmcX".replace("vz","vm")+" rtrvM
1274 tfwaT bsqy yia1 _vdwP mqqc
1279 Qaayh".replace("Qa","Qp")+" hxlfG dscza _ibvE fgjw
1284 hrghB onqyW zfax _xfpA Gwjz
1289 _mge wkawN kvrvQ pchbX qgfmO
1294 njkyF uhrr _zntW gvlvI rtowD
1299 lvcy".replace("v","s")+" jmccA xtbwk _lnvC zvjxg
1304 _ulz _mqj alr2n otysL aphv
1309 qicz kfbg".replace("g","4")+" _jmyN xoixC drfg
1314 vdewY yekn sbfxW zevyj crgvF
1319 liayb _omh _uf3G bflyd qxtv
1324 ifrjX ydewO wmavj kggzL
""".replace('vzdy".replace("vz","vf")+"','vfdy').replace('vzmcX".replace("vz","vm")+"','vmmcX').replace('Qaayh".replace("Qa","Qp")+"','qpayh').replace('lvcy".replace("v","s")+"','lscy').replace('kfbg".replace("g","4")+"','kfb4'))
st("O","""
a 34 ......zy/....zxxxy/...POxxxy/..zzPxxxxy/.zxxAPxyxy/Oxxzzxyyyy/OQQPPQPPQQ/RR.RRAR.RR frayed sneaker
b 25 ......xy/.....zx.x/....xx..xx/...xx..zxy/PPZQQzzzxyy/PNPPQQQQQQR/PRRRRRR.RR steel toe
c 34 ......xx/.....xxx/....x..yy/...x..zxx/..x..xxyx/.xxzxxyxy/xxxyyyxyy/yyy..yyy/.....yy wedge
d 32 ......PQQQQ/......xxzxy/......xPxxy/.....zXxxxy/.....xPxxyy/....zXxxxxy/...zzPxyyxy/.zzxxxyAyyy/xxxxxyyyyyy/RRRRQQQRRRR/RR.RR..RRRR combat boot
e 42 ...zzzzzz/.x.xxxxyy/.xxzxzxyy/.x.xxxxyy/...zzxzyy/..xxxxyyy/..zxxxyyy/.zxxxyyyy/xxxxxxyyy/yyyRRRQQQ/......RR/.......R cone heel
f 23 ....NNONON/....xNNONO/....xxzxxy/....xxzxyy/....zxxzxy/...zxxxxxy/..xxYXXYxy/.zxxxxxyyy/xxxxxyyyyy/OOOOOOOQOO/RRRRRRRRRR winter lining
g 32 ....zzzzx/....xPxyy/....xzxyy/....xPxyy/....zxxxxy/...zxxxxyy/..zxxxyyyy/.zxxxxy.ay/xxxxy...y/yyyy....y/........y stiletto
h 23 .....zzzxxy/.....xxzxyy/.....xxUxxy/.....xUUUxy/.....xxUxxy/....zxxxxx/..zzxxxxxy/.zxxxyxyyy/xxxyyyyyy/RRRRRR.RR embroidered boots
i 32 .....zxx/.....zxx/.zzx.zzx/.zxx.xxx/.xxx.xxy/.xxyzzzy/.xxyxxyy/.zxyyyy/zzxy/xyyy pair of socks
j 32 ..zzxx/..xzxxy/..OROR/..zxxxy/..xzxxy/..xzxxy/..xzxxy/.zxzxxy/zzxxxyy/xxyyyy striped sock
k 43 ....zzzz/....NNOO/....xxxy/....xzxy/....xxxy/....xxxy/...zzxxy/..zxxxyy/.xxxxyy/xyyyy knit sock
l 33 ....xx..xx/....zz..zz/....xy..xy/....xy..xy/...zxy.zxy/..zxxy.zxy/.zxxy.zxxy/xyyy.xxyy ankle socks
m 33 ...zzzzzx/...NxONxxy/...xxxxxy/..zzxxzxy/..xxyxxxy/..xxyyxxy/.zxy..xxy/.xxy..xxy/xxxy..xxy/yy....yyy trousers
n 34 z.......x/.xx...zx/..zxzxxy/...xxxy/...xxy/....x knotted garment
o 33 ......Lxx/......Lxy/......Lxy/......Lxy/.....LLxy/...LLLxy/LLLLOxxy/Lxxxxxy/xyyyyy bare foot
p 32 .....xxxx/.....zxxxy/.....xzxxy/.....xxxx/....zxxxy/....zxxyy/..zzxxxxy/.zxxxxxyy/xxxxyyyy/yy striped cuff
""".replace(".ay",".yy"))
cards(19,"BOAA","19 _aJ")
cards(121,"BOAA","121 abk")
cards(123,"BOAA","123 ycf _dO")
cards(209,"BOAA","209 _i _jX")
cards(229,"BOAA","229 _fM")
cards(422,"BOAA","422 _kF")
cards(616,"BOAA","616 _eL")
cards(619,"BOAA","619 _mE")
cards(717,"BOAA","717 _lH")
cards(821,"BOAA","821 _pG")
cards(831,"BOAA","831 _gH")
cards(924,"BOAA","924 _nX")
cards(1024,"BOAA","1024 _hF")
cards(1116,"BOAA","1116 _o")
st("X","""
a 85 .DCH/FET rainbow band
b 96 DCH/FET rainbow patch
c 86 ..DCH/.T.E/F rainbow
d 87 D.C.H/.F.E.T rainbow freckling
e 77 .DCHFE/T rainbow streak
f 76 DCH/.FET rainbow sashes
g 96 .D/.C/HF/ET rainbow flashes
h 86 .HD./FC.E/T rainbow dot
i 56 I brooch
j 77 G emerald spot
k 87 ET blue slash
l 96 D.CH/.FE.T rainbow dapple
m 86 DH.CF/.E.T rainbow spot
n 87 CHD/.E.FT rainbow spot
o 75 .DCH/.FE/T rainbow spots
p 85 DCH/.FETB rainbow scales
q 57 Q silver stud
r 96 C orange stud
s 86 E blue spike
t 86 ..D/.CH/FET rainbow triangle
u 97 DCHFET rainbow stripe
v 66 .DCH/.FET rainbow triangle
w 78 ..DCH/.FE/T rainbow slash
x 75 DC/HF/ET rainbow bars
y 95 DCH/.FE/..T rainbow arch
z 86 D./.CH/.FET rainbow seam
""")
for i,v in {42:'b',62:'a',67:'d',97:'g',102:'c',128:'i',151:'f',192:'y',237:'m',246:'d',279:'o',299:'j',306:'b',309:'k',443:'w',485:'t',498:'c',511:'e',525:'h',547:'a',576:'g',584:'n',588:'p',589:'v',607:'d',684:'m',777:'c',787:'a',790:'f',829:'q',843:'l',848:'d',857:'b',895:'u',898:'t',914:'n',957:'x',980:'f',1006:'e',1134:'m',1198:'w',1214:'t',1254:'r',1264:'s',1270:'n',1275:'a',1282:'g',1291:'d',1323:'z'}.items():drawings[i].append(('X',v))
render()
