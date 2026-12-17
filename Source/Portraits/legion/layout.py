import sys,json
from pathlib import Path
path=Path(__file__).resolve().parent
from pigment import ANSI,HEX
from paws import Canvas,TONES
cards=[json.loads(i) for i in open(path/'list.jsonl')]
def tray(src):
 d={'-':[]}
 for line in src.strip().splitlines():
  if not line.strip():continue
  key,x,y,design,*note=line.split(maxsplit=4)
  label=note[0] if note else ""
  d.setdefault(key,[]).append((int(x),int(y),design,label))
 return d
# Backdrop
back=tray("""
a 1 2 x....../zx...../Axx.../.yxxy./.yzyxx/.xyAyx/.x..Ay/y a bat sail
b 11 1 ...z/..zx/.zxA/zxxA/yxy/xyA/xyx/A..y
c 0 3 ...x/..xx/.zxy/xxyxx/yyxyyx/A..yx/.y.A/.A
c 11 3 .zxx./zx..x/yxyyx/xxyyA/yyAy/y..A
d 2 5 .zx../.zyxx/.xyyx/.xyxy/xxxy/.yyx/xyx/Ay/y hanging cape
e 9 5 .yzx./.yxx/.yyyx/..yxx/..yxy/..yyx/..yyxx/...yxy/..yy..y/.x
f 1 3 .z/.zx.........z/.xxxy.....xxA/.xyxyy..yzxy/.yAxyy.yxyy/..yxxyyyxxy/..xyyyyyyyy/..xyyyyyyyy/.xyyyyyyyyyx/.xxyyyyyyyyx/xxxyyyy.yyxxx/yxyyy....yyxyy/yA..........y cathedral mantle
g 0 2 zx...........xx/.zx.........zyx/.xzx.......zxyy/.xxzx.....zxyy/..xzx.....xyy/..xxxy...xyy/...yxxy.yyy feather fans
h 12 6 .zx/xxy/xyyx/.xyy/.xy/..yx/..xy/..y/..x
i 0 1 ..zz/..xzx/.x.yx/.x..xx/x...yxy/x..xxxy/.xxxyy/..yyy/..xy/.yx/.x
j 0 6 ....zx/..zzxx/..xyyx/.xxxyy/.yAxyy/x..yx/...xy/..xy/.yy half cloak
k 1 1 ....zW/..ZW../.W....../W......../W...........W/W...........W/.W.........W/..W.......W/...W.....W/...z....z corona
l 2 3 zx.........x/.zy.......x/.xx......zy/.zxyy..yxy/.xxy....yx/..xy....yy/.xxy....yx/.yy.....yy/.y.......yy/y.........x
m 0 7 ..zz/..xy./..x..y/.xy.yx/..xxyy/...yy/..xy/..y
n 10 4 .....H/....X/..AXX/.PHPA/..PA/..P/..y
o 1 4 ..P/..NA/..Z/..P/..RP/..ARQ/..RAQ/..RAQ/..OA/..P/..P side quiver
p 2 1 ..z/..Wx....z/..xA..Z.x/..xx..x.xA/..xzx.yxyA/.xxyx.xxyyx/.xyyxxyyAyy/xyyAxyxA..y/yA...yy
q 0 5 .xx/zyyz/xyA.yx/.xA.xy/yA..yx/....xy/....Ay/.xxxyy/x..y/y
r 10 2 ...zy/....xA/...yxy/..zyyx/..xAxy/.yA.zA/.y..x/..xxA/..y
s 0 5 ....xy/..zyy/...x../x..zyx/..yxxy/.yyyx/xx.Ay/y..y.A
t 1 2 z/xx......../yxx........xx/.xyy......xx/.yxxy...yxyy/..yAxx.yyx.y/..y.yy.yy..x/..y....y..y../.x.........x
u 11 4 ..x./...zx/.xxzy/..yyx/.XyA/..Ay/..yx/..x/.yA
v 0 5 .....y/..zyxy/.xyyyy/.xzxyy/.yxyAy/y.yy/.y../y
w 1 2 ...zz/..z../..z./.zx./.xy/..xy/..Axx/...Ax/..yx/..y/.x/xx attached streamer
x 8 5 ..yyxx/...yxyy/...yy.yx/...xyx.y/...yyA/..xyyA/..y.Ayy/..y..Ay
y 2 2 N./.Z....z/.P..../..........W/..W......./...........Z/...........z/............W/Z.........Z/..W......./../....Z glints
z 0 0 ......H...X/..X/............H/..H..........X/..X..........H/.X/............X/...............H/H gold motes
A 0 5 .....zz/...zyxy/.zyxyy/..xyyA/.xyAxy/.x..yy/x.yx/.xy/y
B 9 5 .....z/....xzA/..xxxA/.yxxyx/.xAAy/.yy.yx/..y..x/.y../.yx
C 1 0 .x........../.zy......x/..zxy...xyx/..xxy..yx.A/...xyyAyxy/...ayxyyxA/..y.xy.yA/.x..A..y/...yy
D 0 2 zx/.xzy......yy/.xxxyy..yxxx..x/..yxAxy.yxyyzxx/..xAAyx..xyAyA/.y..A...yAyA/y.........xA
E 2 0 zzzx..zxyyx/zxyy.....yx/A.x.......y/..y......y/...x..../.y......./
F 0 0 .Z........Z/..........B/..B.........B....../W...Z........../...........B../.W...........Z/......../.............W/..B..........B/..../B............../...........W../............Z/..Z
G 0 4 ..x........z/.zyx.......zx.y/zxxx......zxxx/.xyxy....xyAy/..yxxy...yxAy/..Ayxy..xyAy/..Ayyy.yxy./..xyy..y.y/..x...A..yy/..y.......y twin fins
H 1 1 ..J......X/..JJK...KJ/.JJKXKJKJ/.JXKGKJK/J.KJXJJX/JJKAJJJG/.JKJJ..JX/..KJ...JJ/.J..K...K/.K......K/J.......J
I 11 0 ..x/..xy/.zxy/zyxA/xyy/.yxy/.Ax/.xy/xA/A
J 0 5 ..Z/.Z/.W..z/W..zz/W.zyy/.Zxxy/.xyA/.x.A/y
K 9 5 ..ZX/..XH/..AXK/..AKJK/..AJKJ/..AJJ/..KKX/..AJ/XKK/AJ banner
L 0 3 zx............x/xzx........zxxy/yxxz......yxxyA/.yxxxy...yxyA/..xAyxy.yyy../..x.yyy.yxyx/..y..y..x.yzx/.y.......y.yA/.x.........y/...........x
M 0 5 ..z........../..xx......xx/.zxxy....zyxA/.xyyy...yxxxy/..xyy...xy.yA/..yy....A...x/.zyy......x/xxy..y..x.yyx/yA...x...x.Ay/....x
N 0 0 .......y/..x...z....../...zzxy.....x/...xxyxy..yy/..yxyyxxyyx/..yyxyyyxyy/.xyyAyyyxy/..yAy...y
O 0 1 ..N...........Z/..OO........ZO/..OPA.....ZOPA/...OPA...OPA/....OPA.OPA/.....OPR/.....RJP/....RJ.AJP/...RJ...AJK/..XJ......AX crossed blades
P 1 6 ....zzzzzz/..zxxxxxyyy/.xxyyxyxxyyzx/xxyyyyxyyyxxyy/yxyy.yxy.yxyyx/.xy...x...x.Ay/..y..y......y/...xyx
Q 0 1 ...D.......X/..HX......HD/.DXD...D..XY/..HXD.DX.YD.D/.CXDY.HY.DYHC/.DYY.YYDYHYX/D...DYYYDYAY/....YY.YY..D
R 1 6 .zxx/..xxxy/xxxyy/..yxA/..zy/..xx/.yx/.y/xy../y
S 0 4 .ZP...P..P./..P....PP./..OP..RO..ZPP/...OPOPRPP/...RPQ.AQP/....QQ..Q/....P...P/....Q...PR/....R...PQ/....P...R/........QP
T 10 5 ...z/..zxx/.xxAyy/.Ryy.A/.yx..x/.xA.yx/.y...A
U 1 2 .z.........z/..zx.....zx/..zyy...yxA/.zxA.xyxy.AX/.yx..AyA..yx/x...y...x...y/...y..x..x/
V 0 8 ....zy....xx/..zyyx....xyy/xyxxxy....yxxyy/.yyxyy....yxxA/..yAAx....yxxy/...y.........yy/yA.............x
W 2 0 ..H.X.X.H/..X..H..X/.H.X.X.X.H/..XJXJXJX/.X..J.J..X/.....X
X 0 2 ..z..........z/..xx..z.....xx/..xxy.x..z.yyx/.xyxy.yxyxxyyx/xyAyyxyAyAyAyyx/A....xyAyAy...A/......yyy
Y 10 2 ...Z/..z/..Wz/..x.../..xz.Z/..yyxW/..yxz/..Axyx/..x.Ay/....Z
Z 1 4 ..yx/..xxy/.xyxy/..xyA/.yxyx/.y..y/y.xAy/.yy.y/.y..A
""".replace('ayxy','Ayxy'))
# Feet and trails
base=tray("""
a 4 10 .yxxxyy/.xxA.xx/.xA..Ay/.yA..Ay/QR...ARRA guard
b 3 10 ..xxyyx/..xx.yyx/.xxA..yx/.yA...yy/RRA...ARR stride
c 4 10 ..xxxyy/.xyy.yyx/..xy..yx/..Ay..y/..KRA.RRK
d 4 10 ..xxyyA/.zxxxyyA/.xAxyxyy/xyAyyAxyy/yA.yA.xxxA fluted skirt
e 3 10 ..xxyyy/..zxyxx/..xxyyxy/.zxxyyxxy/xxxxAyxyyy/..y..yA train
f 3 10 ..xxyyxRKK/.xxAAyyAAA/..x/..y/.RK kick
g 4 10 .xxyxx/..xyyA/...xy/...yx/..yyA/..R poised
h 3 10 ..xxyyyy/.xxxAyxy/.xy..yyA/.yx...xyx/KKR...AAA planted
i 5 10 xxxxyy/xyyyxxy/xxyAyy/.yA.yA/RY..RA
j 4 10 .xxyxxy/..xyxy/..xyxA/.xyxy/.y.xxy/R...yy
k 1 10 .ANzxxxxxy/RxxxxyyAAy/....A...yx/.......yy/......RR
l 5 10 xxxxy/..xyyxy/.xx.Ayx/.xy..A/RRA
m 3 10 ..yxxxyy/.zxyxAyxy/xAxyA.Ayy/..xy...A/..RR
n 5 10 zxxxxy/xxyxyyx/xyy.yyA/yyA.Ayy/.y...y/A......A tatters
o 4 10 .xzxxxy/..xyxyy/..yyxyy/.xyyxA/.xAyyA/yy.AAAA
p 2 10 ...zxxyx/..zxxxyyxy/.yxxAyyyAAy/xxA.yx.A/yy...yA
q 1 10 ....xxxyx/....yxxyxxzxx/...xyyyyyyAxyy/..xyxxAyAAy..y/.yA..y tearing hem
r 6 10 xzxyy/yxxyx/..yyxy/..xy.Ay/..xyy/.xy
s 4 10 ..zxxyy/.xxxyy/.yxAxx/..yyxyy/y.AyyA/.xy hook
t 1 10 ....xxyyy/..zyxxxxy/zxxyyAyA/xAyy/y
u 4 10 ...xxyxy/..zxxyyx/.xxyyAyy/zxyAy/.yA.Az/..x
v 4 10 .xxxxyy/.xyy.yxxxy/xAxyyAAyyA/.xyAy..A/yy..x
w 5 10 xzxyy/xxxyxyy/.yxA.xxyy/.xyy.AAy/..A..y/...x
x 0 10 ....zxxxxxyy/..zyxyyyyyxx/.xxA.Ayyxxyyx/.xyxxA.AAxyy/.yxA coil
y 0 10 .....zxxxxxy/....zxyyyAxyy/....yxxAxxxyA/.zxxxAyyxyyA/xyyA...AAA
z 4 10 .zxxxyy/zxxyAxxxyy/yAA.AyyAxxA/.y.yyxxxyyA/.yxxyyyAA
A 2 10 ...zyxxyyy/.zxxyyyyxyxy/xxxyxxxyyxAyx/yAy..yy..yy.A/.....y fringe
B 2 10 ..zzxxxyy/...xxyyAy/.zyxxA.AAxy/..xyx....xyxxy/.yyA......AAA
C 3 10 ..xyxyxx/.zxAAyyxy/.xy...xxy/.yxA..yyyA/xyxxA.Axyxy talons
D 4 10 .xzyyxxy/.xyA.yyy/.yy.Ayy/xA..yA/xyx.xyA
E 3 10 ..xxyAyxy/.xxxA.Ayyx/Axy....RxyA/yAA....AAyx/..y......AA
F 1 10 ....yxxyyy/...xxy.Ayxy/..zyA...Axyx/.xxA....AAA/y.A.
G 3 10 ...xxyy/..zxyxy/.xxA.xxyy/..yy.AAyA/...A
H 1 10 ....xxxxyy/..zyxAyxxyyx/.xAy.Ayy..yxA/yy....x...A.y/A....A
I 4 10 .xxxxyx/xxyAyyy/xyA..yy/A....Ay/.....RA
J 5 10 .xxxxy/yxyyxxy/xyAyxyA/..xyyA/..RA/..AA
K 1 10 ....xxyxyz/....xyxyxxyx/..xxAyxAyyAxx/..yAyAyy.A.yA/xA..x.A
L 3 10 ..zxxxxyy/.xxyxyyyyx/xyxxyyyyyyx/yyAyy.yyAyA/....y
M 3 10 ..zxyyxy/.zyyxAyA/..xxA..y/.yA....yx/A......xyy
N 3 10 ..zxyyy/...xxxxyyy/.zxyyyA.AAxy/.x..y.....A/y
O 2 10 ...zxxxxx/..xxyyxyyyx/.yxAyAyyy.yx/yyy....yx..y/..y...yy..A
P 2 10 ...xxxyy/..zxxxyy/.yxxyyyxy/..xyy.yyxx/.KA......yx
Q 2 10 ...xzxxyy/..xyyyyx.A/.yxAxyAxx/xyy.Ay.xyA/..y....AA
R 4 10 .xxxyyx/..yxyyx/.xxy.Ayx/xyy...yxA/xA....RA
S 1 10 ....xxyxyy/.x...yyyxxy/.yyxxxyAAA/.AyAyyxAy/.......Ax
T 1 10 ....zxyxyy/...xxAyAyyxx/.zxy.AAy.yy/..yyA....x..y/yA.....x
U 3 10 ...zxxyx/..zxxAxyxy/.xxA...Axy/..yy...yxyy/....y..AA
V 2 10 ...zyxxyy/..xxyxAxyy/.yxxyy.Ayyx/xyxyy..yyxyyA/.AAA...xy..y
W 5 10 yxzyxA/.xyxxy/xAy.yy/.y..yxA/x....A
X 1 10 ....xyxzyy/....AxxyAxy/....yAyyxyA/.zxxA.yAyA/yAyyxyxyyA
Y 0 10 ..z..xxxxxy/.zxyyxxxAA/.xxyAyyyxy/.yxAyyAyAA/.Axy.Ax
Z 1 10 ....zxxxy/..yxyyAxxyxy/.yxA.yy.yyA/y..xyx...Axx/..y.yA....yA
""")
body=tray("""
a 4 6 .zxxxx/.xznOxy/.xxOAyA/.xxAxyA/.yXJyy lapel jacket
b 4 6 zxxxyyx/zxxzxyyy/yxxXyyyA/.xyyxxy/.JXJJJA gem jerkin
c 5 6 zxyyxA/xxOAxA/yxOZxA/.xOxyA/xxyyxy frock
d 3 6 .zzxxyxy/.xxxZxxyy/xxyyxyxyy/A.xyAxyA/..yKXKyA cuirass
e 4 6 .zxxxyzx/zxxXyyxy/xyxyxxyA/.xxxyyA/.yxXJyA silk wrap
f 5 6 .zxxxy/xzxyxA/.xOxyA/.xNxyA/xxyAyy bodice
g 3 6 zxxxyyxzzx/xyyxxyyyxy/A.xxyxyy.A/..yxyyyA/..RXJyyA pauldrons
h 3 6 .zxyxyZz/.xxOAOxyy/xxAOOOyxA/.xyOOAyy/..yxyxyA white bib
i 4 6 .zzxzyy/zxxxxxyy/xyxxxxxy/yxxyyyxy/.xyyxxyA round belly
j 3 6 ..zxxyy/.xzyyxyy/xyxAyyy/A.yxAyA/..xyyyx hunched spine
k 4 6 z.OOOO.z/xyzoXyxx/yyxyyxyA/.yJXJyA/.xxAyxA ruff
l 4 6 zxOyxOx/zxxOOxyy/xyxXyyxA/.xXyxxy/.XyxxyA sash
m 3 6 zx.zxx..z/.xxxzyxxA/.yxyxxxyA/..xxxxxy/..yxyAy jagged hide
n 4 6 .zXyxyy/.xOAOAyA/.xOOOyA/.xyOxyA/.yxOAyA ribs
o 3 6 .zxxyyxxy/zxyyzyxyxy/yxxyxxyyyA/.AyxyyyA/..xJyXyA bulky vest
p 3 6 .ZxxyXxyA/zxZyxJXxyA/.yxxZyyyA/..xyyXyA/..yxxJyA bandolier
q 4 6 .xzxxyx/.zxyxyA/..yyyA/.xxyxA/.yyAxyA narrow waist
r 4 6 .zxxyxy/.xxyxxyy/zxxyyxxA/yxXKyxyA/.yxyXAyA doublet
s 5 6 zxyxyy/xzxyxA/xAzyAy/..xyA/.xAxyA crooked frame
t 3 6 ..zxxyy/.zxyxxyyy/xxyxAxyyA/.yA.xAy/..yxxyA torn edges
u 3 6 ..zyxxxyy/.zxANNxyy/xyxAHNxyyA/.xxyAAyxy/..yyxxyA inner eye
v 4 6 .zxxxy/zxyxyxy/xyAxyyA/y.xxyyA/.yxAyxy split shroud
w 5 6 zzxyxy/xzyAxy/xyy.xy/AyxAxy/xyAyxA mist
x 4 6 .zzxyxy/.xyOrOy/.xyyxyy/.zyAOA/.xyxyy scales
y 3 6 ..zzxxxx/.zxxxyxyA/zxyxyxxyyy/xyyyxyAxyy/A.xyxyxyyA rind
z 3 5 ...zzx../.zzxxxxyz/zxyxyyxxxy/xyANAAANyy/xAAYDYAAyA/..yOyyOyA hungry maw
A 5 7 zzxxyx/xZyxxy/AxxyyA/.xAyyA low crouch
B 4 6 zxzxxyy/.yyzxyA/.zzyyA/.yxAxy/.xyAyy ridges
C 3 5 ...zxyxy/.zxzxxxxxy/zxxxyyyxxy/xxyyyxyyyA/xyxxyyyxyy/.xyyxyyyA lobes
D 3 6 ..zXxxy/.zxxyXxAy/zxyXyyyxyA/A.xxyxyA/..yyxxyA chain
E 3 5 ..zxzxy/.xxOOOOxy/xyZOAAOOyy/xAyOXYOyA/.xyyOyyA/..yyxxyA bone ring
F 4 6 zyxOxO.z/xxxyOyxA/.xyyOxyA/.xxyyyA/.yxOyxA neck bones
""".replace('nO','NO').replace('zo','zO').replace('Or','OR'))
face=tray("""
a 5 2 .RRQQ/RJLKLK/JLAALA/RLKLKL/.ARLJA/..AA spectacles
b 5 1 ..JKA/.JKKJA/JKLKLK/.LAKLA/.KHHHH/..AJJA gold grin
c 5 2 ..XKX/.XXXKJ/JXLOLK/.LALLA/.KLJLA/..KKA fair curls
d 4 2 ..RRAA/.RQRRAA/.RLLOLA/RAUALAA/RAKLDLA/A..AKAA raven locks
e 5 2 .KKJKA/JLKLJA/.LAKLA/JLKKLA/.AJLJA/..AAA stubble
f 5 2 .zyxxy/xzxyxyA/xLOLLxA/yLALLAA/yKLDLAy/x.AKA.y swept hair
g 5 1 ..yyxA/.zxyyyA/xxLOKyA/xAALAHA/yyKKLA/.yxULA/..AyA high quiff
h 5 1 .RQQQ/.QLLLL/QRALRA/QKLLKL/.QONOA/..QRR/..RA whiskers
i 5 2 .zxxyA/zxxxxyA/yyNyNAy/xyKKLA/.yKKJA/..AyA visor
j 5 2 .xzzxA/xxNxyyA/xAHAAHA/yxAAyyA/.AONOA/..AyyA ghoul
k 5 2 ..zyxA/.zxyyy/zxAxAxA/xxHAAHy/.yAAAyy/..xyyA cowl
l 5 2 .ZXxy/zxxxyyA/xyADADA/AxNyNyA/.yxxyy/..AyA pointed fangs
m 4 2 z.zzxx.z/xzxyxyxy/.yNAAHA/.xyxxxy/..yNyN/..AyA forked ears
n 5 2 ..OOO/.ONOOQ/OPAAOA/.OAROQ/.yQOOA/..OAQ broken skull
o 5 2 .zxxy/.xZzxxy/xAANAHA/yyzxyyA/.xOOyA/..yAA demon mask
p 4 1 ..O..O../..Z..O./.xOzzOx/.xyxxxyA/.xHAAHyA/..yKOyA/...AyA ivory horns
q 5 3 .zxxy/xxzyyy/yAAHHAy/.yxzyy/..xyA sly imp
r 4 2 .zzxxy/.xzxyyxA/xyHAyHAy/.xNxyNxA/.xyxyAyA/.x.yx.yA/.A..A feelers
s 5 2 .yzzxy/xxxyyxx/xyyzyxy/.yyyxyy/..xxxxx/..AyAy sealed mask
t 5 1 ...zA/..zxxy/.zxyyyA/zxAyyAy/yxZAAZA/yyAAAyy/.AyyyA wraith
u 4 2 ..xxxy/.zyzxxA/.xANHAy/..yAAyx/...xxyxxxy/....AAOAO long muzzle
v 4 2 .xx..xxx/.yxzxxyA/..xAHAy/.xxyyxxA/.yxOAyA/..yyA bestial brow
w 5 2 .zxzxx/.xyAyyA/xAOODNA/yAANOOA/.xyAAyA/..yyyA red iris
x 4 1 ..zxx/..xzyx/..xyxxy/.xyxxAy/.xAxHAyx/..yxAyy/..xyyA serpent
y 5 2 .zzzxy/zxzxxyA/xAAZNAy/.yxAyyA/..xAyA/..y.A hollow veil
z 5 2 ..zzx/.zxxxy/zOxOOxA/xxAxyA/Ayxyyy/.AyAyA bony jaw
A 5 1 ...xy/.xzxyy/.xzzyyy/.OLKLKA/..ALAA/.yKLLA/..AyA angled helm
B 5 2 .RRQRA/QRLLLK/RLANLA/.LKLKL/.RJJRA/..ARA dark beard
C 4 1 ...KJJK/..KXKJ/.JXJKKJ/.KOLLKKJ/.KLALAJJ/JKJLULKJ/J..KLA.J tied hair
D 5 2 .KKXK/.XLLLKA/.KALAA/.JLLKLA/.KJXKA/..KJA auburn beard
E 4 2 z..xxxy.z/xzzxLKKxA/.xLALLAA/..yKLLA/..xyLAy/..A.yA elfin ears
F 5 2 .zxxA/xxOOOy/xOAOAAy/.QOOOA/.yAOOA/..yyA hooded skull
G 5 1 ..KKX/.XKJKK/.JJJKKJ/JLOOLLJ/JLALLAJ/JKLDUKA/J.AAJJ ringlets
H 5 2 .OOOP/OOONOOA/ROAODA/QAAOOA/.OyOA/..A irregular skull
I 5 1 ..xxyA/.zxxyyA/xxNyxxA/yyyAAyA/xyNyNyA/..yxyA/..AyA grill
J 4 2 .z..zxA/.xzzxyy/zxyxxyA/.xUAADA/..xyxxy/..yNANy vampire
K 5 2 .OOOQ/.OKLLQ/OQRKRQ/QOLLKOA/.QLOQA/..QQA white mane
L 4 2 ..zxzxA/.xyyAxyA/zxAZAHyx/xyyAAyyy/.xyAyAyA/..AyA cavernous hood
M 4 2 z...z..y/.xzxxyyA/.xyNxNyA/.yxxxyxxy/..AyOyAA elongated jaws
N 4 2 ...OOA/..OOOQO/.yxAOAOO/.xyOOOQA/.yxAOAO/..y.AA bone totem
O 5 1 ...z/..zxx/.zxyxA/.xzyxyA/zxAzAyA/xxNyNAy/.yxAyy shade
P 5 2 .OQOO/OOOQQA/yAADAAy/yOAOAQy/yAyOQA/..AOA socket flame
Q 5 2 ..zxx/.zxOPO/xyyAAA/xAyxyy/xyyxyA/..Ayy blindfold
R 5 2 .yxzxy/xzxxxyy/xAANAHA/yxxyyAy/.xyxyxy/xAy.yAy/.A..y tendrils
S 5 1 ..xzz/.zxxyA/.xyxyyA/xxyyxxA/xyyxyyA/yxyxxyA/.xyAxy eyeless veil
T 5 1 ..QR/.QOQQ/.OOKQOA/ORALQOA/PKLLKOA/OKXUQPA/.AKA silver curls
U 4 2 ..xzyxyA/.xyxyyxy/.xAHAAHA/.yxNyNA/..AyyyA/..yA spade chin
V 4 2 .XJJJX/.JXLKJJ/.JLAKLA/.KLOKLKJ/.JJLDLAJ/J.AJJJ.J chestnut locks
W 4 2 ...zzxy/..xxyyyA/..xAOAHA/..xyxyAA/.xyxyyxAy/..Ay.A rag mask
X 4 2 .yzzxy/.xxzyyxx/.xOAyAxy/..OOxQyA/..OxAxyA/..AyyA cracked bone
Y 4 2 ..xOxyA/.zxyxyy/.xyLKLyA/.yLALAA/xyxKKLyA/A.AyyA riding hood
Z 4 2 .zxxxxA/.xzxZzxA/.xyAAxyA/.xAyAyxA/.xyxyAyA/..yAyA empty helm
""")
arm=tray("""
a 3 7 .zx/xxA/xyA/KL/LA/A lowered fist
b 1 6 .K/...zx/.LZxy/.KxxA/..AA upturned palm
c 1 7 ....x/.zxxx/LKyyA/AL outstretched hand
d 2 7 .zxx/xxyA/.yxy/..KL/..AA belt grip
e 2 6 ...z/.zxx/.xyA/xyA/xy/LA/A stooped fist
f 1 7 ...zx/..xyA/.zyA/.xA/xy/NAN slashing nails
g 0 4 .O..Z/.NAN/..xx.z/...xxx/...yyA raised pincer
h 1 6 ...zx/..xyy/..yxA/.zxA/.xy/.yA/O.O curled claw
i 0 7 ...zxy/.zxxyA/OxyA/NAO hooked talon
j 2 7 ..zx/.xxy/.xyA/.yx/xy/xAA/.O short claws
k 1 4 .N/..x../.Nz../..xyz/..yyx/..AAA high guard
l 1 4 .NHH./.HXKX/.JJKJ/..Kzy/..Lxy/..KAA/..J maul
m 2 1 .N/.Z/.NP/.PN/.PN/.PR/.PR/XXXx/.LKA/.J/..J sword
n 1 2 .W/.Z/..Z/.z/..W/..Wzx/..Lxy/..KL/.A frost spell
o 1 5 ...J/.OJ/..J/..Jyx/.JKAA/.J/J pointer
p 1 7 .XO.z/.OONz/JOPOA/JOOOK/.JXXA folio
q 1 6 ..z/.zzxy/..xxA/zxyA/xxA/.xx/..yA torn sleeve
r 1 6 .W./.z..x/..xxA/..yx/..A reaching wisp
s 0 1 ..X/.XHX/..X/..J/..K/..J/..J.z/..Jxx/..LA/..J/..K/..J/..J/..J star staff
t 0 5 .Hx/.zx/..y/.xzyxx/xxyA/.A flame palm
u 1 2 .O/OAO/.P/.P/.P/.P..z/.PzxA/.LKAA/.P/.P/.P/.P/.P spear
v 1 8 ...zy/..xxy/.xyA/xyAA/x...x/.zxyA/.AA tentacle
w 0 4 .Z/.z..x/.xx./..xxxy/...yxA/...A mist hook
x 1 6 .zzxy/zxxyA/xAAxA/yyAxA/.xyA/.yA veil fold
y 0 1 .X.X/.XKX/..X/..K/..K/..K.z/..Kxx/..Kyx/..K/..K/..K/..J trident
z 2 6 ..zy/zxxA/xyy/.A/..x./.y/.A sparks
A 1 1 .N/.ZN/.NP/.NP/.NP/.NP/.NP/XXXxx/.KA/.J/..X broadsword
B 1 5 .xx/.zxy/..yzx/..xyy/...yA/.xA/x wing spur
C 0 7 .zx..x/.xxxyx/.yAXxy/..AyyA/..KyA/..A shield
D 1 4 ..AQ/.AQPR/RQOPR/.RKLx/..Jxy/..J/..J/..J/..J hammer
E 2 7 ..zx/xxyA/xAx/xyA/.yy/..x/..A coattail
F 0 2 .D/.XH/HXD/.DY/..z/..xzz/..Kxy/..LA fire
G 1 6 ....z/ZPRRR/AAAxx/..Jyy/...A pistol
H 1 3 .RPQ/.OPPQ/.QAAQ/..Q/..Rxx/..KAA/..R/..R/..R axe
I 2 7 ..zx/.zxy/xxA/.AA small fin
J 1 4 ..z/.zx/xxAy/.xxxA/..yxA/..A folded fin
K 0 7 ....zy/..zxxy/..xyA/.xA./xy..y/.xxyA/..A long coil
L 1 4 .zz/zxyA/A..xx/..zxy/..yA/..A curled horn
M 0 0 ...z/..z/..xy/.zxy/.xyA/..xyx/..yxxA/...yA spire
N 1 6 .z/..yxx/.zyyA/.xA/x..x/..x.A/..A rags
O 1 6 ..xx/.zxxA/xxyyx/xAzA/y.xA/AxA/.A folds
P 1 4 ..W/.W/..Z/.W.xz/..Zxy/.HA spell
Q 0 7 ..xx.z/.zxxyx/..xyyA/.xAyA/y..A/A ragged fin
R 0 7 ..zxyx/.xyAyx/zA..Ax/A..yx/..yx/..A rib struts
S 1 2 .XH/.XX/..K/..K/..K/..Kzz/..Kyx/..KKA/..J/..J/..J/..J/..J long rod
T 1 7 AP.../A.Rxx/.PRxy/..RKA/.P./.P/.R crossbow
U 0 8 ...zxx/..xxA/xyyA/y..x/.y/..y leaping sparks
V 0 4 .xy/.Ax/..Axy/..xxxy/..A.yy/.x/...y hooked ridge
W 0 5 ....z/...zy/..zyxx/.xyyAA/.yxA/..x./..y slash
X 0 5 ..X/.XHX/.AXA/..yzzx/..yxA/..A orb
Y 2 4 .P/.QN/..P/.OPx/.KKy/..J/..J/..A dagger
Z 1 7 ...zx/.zxyy/..yAA/.yAy/..A talon tips
""")
crest=tray("""
a 4 0 ......O./O.....O/.OO..O/.yO.yO ox horns
b 5 0 ..x/.zzx/xxxxyA/yyxyyxA cap
c 4 0 X..H..X/XX.X.HX/.XKXKX/.XXJXX crown
d 3 0 ...xy/...zxx/..xxxyA/xyyyxyxyx witch hat
e 4 1 .OPOOO/QZQOQQO/.A...A laurel
f 4 0 .D...X/..DD.XD/.HXYXD/..YYXY flames
g 4 1 .zxxyx/.xXJXy/xyxxyyxA formal cap
h 5 0 .XHHX/X....X/.X..X halo
i 4 0 .z..x...y/..xxxyyy/..yyA.y swept crest
j 4 1 ...R/..RJA/RARARA dark crown
k 3 0 .x./.xy....x/..xy..xy/..Ay..yA horns
l 4 0 ....N/..NNP/..PN/..Pxxy plume
m 3 0 ..X/..AX..X/.XKXKX/XJXJKJX diadem
n 3 1 .zxxyy/..xyxyy/..yxAxyy veil
o 3 0 .z..x/.xxxyy/.yxyyx/..yxxy slouch hat
p 2 1 ....zz/...xxyy/..xxxxxy/xxxyyxyxyy brim
q 3 0 .xy....xy/x.yx..y.y/x..x..x.y/.y.y..y ram horns
r 5 1 ..D/.XDX/XXXXX ruby
s 3 0 ...Z....Z/..zx....x/..xy..xyA/.AAx..yA twin points
t 4 0 ..Z/..xX/..xxx/..yxxy crest
u 4 0 ....xx/..xxyx/..yx..x/...y tassel
v 2 1 ....z../.zzxxxzx/xyyxxyyxy graduation cap
w 3 0 .x.....x/..z..xxy/..yxyx/..y.x antlers
x 2 0 ..x....x.x/x.y....x.y/.xx....xy/..yx..x forked rack
y 4 0 ...N/..XPX/..XZX/.XXXXXX mitre
z 3 1 .W...W/..Z.W..Z/...W.Z mist
A 4 0 .....Z/..zxZ/..xXx/..xJy feather
B 3 0 ..y....y/.zx...yA/.xxyyxA/..xxyA horns
C 2 1 .y....xy/.xzy.yxA/..xyAyA/..A...A broken tips
D 3 0 ....N/...zA/..xxA/.xxxyyA spire
E 3 0 ...x/..xxzyx/.xyyxyy/.yy..A hood
F 4 0 ...H/..XXK/..XKX/.XKYKX golden helm
G 3 0 ......x/.x...xy/.xy.xxA/..xyxy claws
H 3 0 .N......O/..N..O.O/..P.O.O/..PP.O feathers
I 4 1 .XPXXX/.XKXKX/XXXKXXX circlet
J 3 0 ....zz/...xxyy/..xzyAy/..xxy..y curved hat
K 3 0 ..P...P/.P.Q.P.Q/..P..P/..Q..Q iron horns
L 4 1 ....zxy/..zxxAy/.yyA..y forelock
M 3 1 .zyxzxy/.xxyyyxy/xxxxyyyxx beret
N 4 0 ...x./..xy...x/..zxy.xy/..yx.yy fire crest
O 4 1 ..X/X..X.X/..X.X floating gold
P 4 0 ..XH/..XXX/.XXXKX/.KXKXX gilded cone
Q 3 0 ....Z/..Z.z.Z/.zxxyxx/.xxyxxyA ice crown
R 3 0 .x....y/.xx...xy/.xyy..yx/..x...y cat ears
S 3 0 ..x...x/...x.x/..x.xy.x/...x.xy spines
T 3 0 .....A/....QA/..RRRAR/.RQQRQQR cap
U 3 0 ...x/..zxA/.xzxxyy/.xy..yyA hood tip
V 4 0 .W....W/...Z../.Z..Z floating sparks
W 3 0 .Z....z/..Z..zx/..x.xZ/...xx crystal
X 3 1 ..XKX/.XKXKX/XXKJKXK helmet
Y 2 0 ..x..x..x/.yx..x.x..x/..xyxyxyxy/...yyyxy rack
Z 2 1 ...R..x/..zzxxyx/.xxxyxyy....../xyyxA..yxy head wrap
""")
base.update(tray("""
1 3 10 ...xzxxy/...xxXxy/...zyxxy/.xxxxxyy/xxyyyyAA/AA..A.AA platform boot
2 5 10 xzxyyy/xyXyyA/xyxxxyxxA/xyyxxxyyyA/AA.AAAAAAA riding boot
3 4 10 ..zxzxy/..xxyxy/..yxxyx/..yAyxxy/A.A.AAyy heel
4 2 10 ....xyxy/.zzxxxyy/zxxxxyyA/yyAA..y/......A toe box
5 2 10 ...zxxyyx/..zxyyx.y/.xxA..yyy/yy..x....x/.x airy train
6 1 10 ....zyxxxy/..zxxyyyxxy/.xy.Axyy.xy/.y...y.A.x/y..x...x ringlets
7 5 10 xzxyyx/yAyxxxxyx/..AxyyAyx/.xy..x..A/y loose hem
8 1 10 .....xyyxx/..xxyyyxxAA/.x..xyxy..x/x.x..A.yy/.........x forked trail
9 3 10 ..zxxyyy/.zxyAyxy/x..yy.x..x/.x.A.x.A../....x drifting flakes
"""))
face.update(tray("""
0 4 2 .....z/.xzxyx/.yxxxxy/xyyxyxyA/..yxxxy/..yxA raised folds
1 3 2 ...z..y/..zxzyy/..xyxxy/.xyAAyxx/xyyx..yx/.A....A corner spines
2 4 3 ...zzzz/.zzxxxy/zxxyyyA/.yxxyyx/A..AyA rolled cloth
3 3 2 ..x...y/.xzy.xyA/..xxxxyy/..xyyyA/...xyxy/A..y..y antler ridge
4 3 1 ....z/...zxy/..xxyxy/.xxzyyx/..yxyxxx/.xyxyyA/..x.y..y shoulder fin
5 3 3 ..y...y/..zzxxxy/.xxxyyyxA/xyx..yyx/.A.y.A collar
6 3 3 .z..zx/..xzyxx/.zyyxxyA/...xxxy/.y.yxyx layered plates
7 3 2 ......x/..z..x/..xx.yz/.xxxxyxx/yyAxxyyy/..xy.A.y bent spikes
8 4 3 ..A...y/.zxyAx/zxyyxxy/xxyyAyA/xyA.y folds
9 4 2 ...z/....x/.xzxxxy/.yxyyxxA/xyxAyxxy/..y..x vapor
"""))
def compose(card,code):
 c=Canvas()
 main=card['design']['inks'][0]
 shade,light=TONES[main]
 tbl=str.maketrans('xyz',main+shade+light)
 labels=[]
 if len(code)!=7:raise ValueError(code)
 for n,(letter,stamps) in enumerate(zip(code,(back,base,body,face,arm,arm,crest))):
  for x,y,s,label in stamps[letter]:
   if n==5:
    s='/'.join('.'*(16-x-len(row))+row[::-1] for row in s.split('/'))
    x=0
   c.stamp(x,y,s.translate(tbl))
   if label and n in [2,3,4,5,6] and label not in labels:labels.append(label)
 return [c.tile(),', '.join(labels).capitalize()+'.']
out={}
lookup={}
for line in open(path/'folio'):
 if not line.strip():continue
 idx,*codes=line.split()
 assert len(codes)==10 or int(idx)==1380, (idx,len(codes))
 for i,code in enumerate(codes,int(idx)):
  if len(code)!=7 or code[2] not in body:print("Bad code",i,code);continue
  assert i not in lookup
  lookup[i]=code
  try:out[cards[i]['key']]=compose(cards[i],code)
  except:print(i,code);raise
for jewelrow in (path/"jewels").read_text().splitlines():
 s,*spots=jewelrow.split()
 rec=out[cards[int(s)]["key"]]
 pixels=list(rec[0])
 for x,y,color in spots:
  offset=int(y,16)*16+int(x,16)
  assert pixels[offset]!="M",(s,x,y)
  pixels[offset]=color
 rec[0]="".join(pixels)
json.dump(out,open(path/'art.json','w'))
if 'show' in sys.argv:
 from PIL import Image
 sheet=Image.new('RGB',(17*20,17*((len(cards)+19)//20)))
 for i in lookup:
  t=Image.new('RGB',(16,16))
  t.putdata([tuple(bytes.fromhex(HEX[ord(px)-65])) for px in out[cards[i]['key']][0]])
  sheet.paste(t,(i%20*17,i//20*17))
 sheet.resize((sheet.width*4,sheet.height*4),Image.Resampling.NEAREST).save(path/'all.png')
