"""Working pasteboard for 16-pixel stamps. Codes identify the five layers from the strip below."""
import json, sys, os
from pathlib import Path
base=Path(__file__).resolve().parent
from monster.paws import Canvas,colors,HEX
data=[json.loads(z) for z in (base/'list.jsonl').read_text().splitlines()]
art={}
codes={}
stamps=[{} for _ in 'HTBLR+']
for stamp in stamps: stamp['-']=(0,0,'','')
def parts(slot,rows):
 d=stamps['HTBLR+'.index(slot)]
 for row in rows.strip().splitlines():
  tag,x,y,title,pixels=row.split()
  assert tag not in d,row
  d[tag]=int(x),int(y),title.replace('_',' '),pixels
def paste(i,rows):
 for code in rows.split():
  if code.endswith(':'):
   assert i==int(code[:-1]),(i,code)
   continue
  assert 5<=len(code)<=6,(i,code)
  codes[i]=code
  m=data[i]
  c=Canvas()
  palette=str.maketrans('xyzw',''.join(colors(m)))
  labels=[]
  for layer in [2,3,4,1,0,5]:
   if layer==len(code):continue
   try:x,y,title,pixels=stamps[layer][code[layer]]
   except KeyError:raise KeyError(i,code,'HTBLR+'[layer]) from None
   c.stamp(x,y,pixels.translate(palette))
   if title:labels.append(title)
  if m['key'] in art: raise ValueError(i)
  art[m['key']]=[c.tile(),', '.join(labels[::-1]).capitalize()+'.']
  i+=1

parts('H',"""
a 5 1 auburn_locks .KCCJ./KLLKJJ/JALAJK/JLLLJK/J.LK.JJ/J....KJ
b 5 0 topknot ..JJ/.KJJK./.RxxR/RLLLJ/ALALJ/.LKJR/..J
c 4 0 sun_crown X..H..X/XHXXXHX/.KxNxK/.LLLKJ/.ALALJ/.LLKJJ/..KJJ
d 4 1 dark_curls .RRRR/.RQQARR/ARRLALA/ALALAJ/A.LLKAR/A....A
e 6 1 cropped_hair .JKK/.KJJA/LLLKA/ALAJJ/.LKJ
f 4 1 feather_cap W...A/.Wxxxxy/.Vzzxxy/xxxALLJ/..ALALK/..LLKJ
g 6 0 braid ...J/.KKJJ/KJXLJ/JLLAJ/ALALK/.LLJKJ/....XK/.....KJ/.....X
h 5 0 hood ..x/.zxx/.zxyy/zxAAyy/xNHAAy/xAAAyy/y..yy
i 4 1 pale_bob .ONNQ/ONNNOP/OLALAP/OLLLJP/O.JK.P/Q....Q
j 4 0 scarf_tail ...xx/.zzzxxxyy/.xxyyy..x/.LLLA...yy/.ALALJ...y/..LLJ/..yy
k 5 1 bobbed_hair .zxxx/zLLxxR/xALALy/xLLLJy/xALJyy/..A..x
l 4 1 silver_mane ..OOQQ/.ONNOQR/QOLLQRR/.ALALQRR/.JLKJ..Q/.QR....QR
m 4 1 iron_beard .RRR/.LKKRR/LLLAJA/ALAJJR/.RAAAA/.RQRRA/..RA
n 5 2 bald .OLL/LLLKK/ALALJ/LKLJJ/.JJ
o 4 0 braided_crown H...X/.XzXJxx/.XHXxyy/.LLLJxy/.ALALKy/.LLKxxxy/..K...yy
p 5 0 ponytail .....KK/.KKKKJJJ/KLLKJ.JJ/JALALJ..J/JLLKJ...J/..KJ
q 5 1 black_wrap .xyyy/zxxxxR/LLLLJA/ALALJR/.RxxAy/.yyy.xx
r 5 0 ginger_beard .CCKJ/CKJJJJ/KLLLKJ/ALALKJ/LLKKJ/.CKJJ/.KKJ/..J
s 5 1 steel_helm ..PR/.ZPQQ/ZPzzxx/RALALK/.LLKJ
t 4 0 tiara ...H/.JXWXKJ/.KLLKKJ/JALALJJ/JLLLKJJ./J.KK.JJK/J.....J
u 5 1 long_veil ..xx/.zzxxy/.LLLxy/ALAJxy/.LKJxxxy/.y..y.xxy/.......xy
v 5 0 bat_lord A....A/.ARARA/.RAAA/AOOOQR/ADODAA/.NUNR
w 4 0 wizard_hat .....xzzx/....zx...y/...zxxy/..zxxxx/zzxHXXxyy/..AOAR/...QRR/...OP
x 5 1 streaked_crest ...x.z/.xxzx/.zxyyy/ALAJJ/.LLKJ
y 4 0 horned O......O/Qx..x.P/.zxxyxy/.yHAAHy/..xxxy/..NANy/...yy
z 6 0 turban ..H/.Nxxxy/zxxxzy/xzXyy/LLLJA/ALAJR/.LLJ
A 4 0 caveman .JJJJ./KKKJJJ/KLLLKK/LALAJJ/LKJJJJ/.JKRJJ/.JRJ
B 5 1 square_jaw .LLKK/LLLLKJ/ALALJJ/LKLLKJ/JAARJ/.KKKJ
C 4 0 cyclops ..xxx/.zxzxx/.xNAONy/.xNAOPy/.xyyyx/.NOANy/..xxy
D 3 0 antlers O..O....O/XK.J..J.X/.KKxxxxK/..zyxxy/..HAXAH/..xxxxy/..ONNy
E 5 1 beast_mask .x...z/.zxxxy/xHAHxy/zzxxxA/NAONy/.yy
F 4 1 tusks O....O./.xzzxxy/.HAAHxy/.zzxxy/ONxNOy/.yyyy
G 4 0 long_ears ....X/O...xxy/.xxzxxxy/..AHxAxxz/.zxxyyx/.OAOxy/..yyy
H 4 0 horned_helm O..A...O/.PxxzxyP/.zXxXxy/..AHAHY/..xyxxy/..NANY/...yy
I 4 1 long_nose ...xzz/.zzxxy/.HAxAy/zxxxyy/.ONAOy/..xy
J 4 0 bull_skull N......N/O..RR..P/.PJJJJP/.JHKHJ/.KOOOK./.OAJAO/..OQO
K 4 1 jutting_jaw .zxxxy/zHAHxy/.xzxxy/NxxyNy/.OAOAy/.zzzxy/..yyy
L 4 0 snake_hair .xx..xx/zyyzxxz/.zxxyxyz/zHALAHyx/xLLLJx.y/y.LKJyx../.xx..y
M 4 2 fanged_maw zxxxxxy/yONONy/AAAAAA/xONOOy/.yxxxy
N 5 0 winter_hood ..Z./.NNNN/ONNxNQ/NOAAxQ/OHDHNO/NOQQNQ/..QOQ
O 4 1 stone_brow ..Qzxy/Qzzxxyy/.AHAAHy/.zxxxyy/.AOAy/..yy
P 4 0 bull_face Q.....O/Q..x..O/.zzxxx/.AxAxAy/.KLLKK/.JAJAJ/..KJ
Q 5 1 scowling .zzxx/xAxAxy/xxxxyy/OAANy/.xxy
R 4 1 pointed_cap .x..X/zxxxXY/.xyxxy/.AHXHAx/.xxxyy/.NANy
S 5 1 skull .ONN/NOOOQ/OAOAQ/.OAO/.ANA
T 3 1 snout ....xxx/..zzxyy/.AHxAyy/zzzxxy/NOAONy/.yy
U 4 1 spined_brow x.x..x/.zxxxxy/.xAOAy/.zxxxy/..NAN
V 6 0 iron_jaw .A.P/.RRPR/PQQPR/xAAHA/.PQR/NOONR/.RR
W 4 0 pale_whiskers ..OOO/.ONNxQ/OOxxxy/OAxAOQ/OxxyQ/.OQOQ/..OQ
X 4 1 shaggy_mane .KJKKJJ/KzxxJJJ/JHAxAJJ/.xxyJJKJ/.NNOJJ/.JKJ.J
Y 4 0 warlord X...H..X/.KXXzXK/.zxxyxy/.AHAAHy/.xxyxy/.ONANO/..yxy
Z 4 0 bone_crest ..NO/N.OK..N/.OOQOO/.AHAHR/.NOAO/.AOA
1 6 2 sprite .zxx/zALAx/.LLx/..K
2 5 2 imp x...x/.zxx/.AHxy/zxyy/.Ny
3 6 2 wisp ..z/.zx/HAxy/.yy
4 5 3 eye .yyy/zNAOx/.xxy
5 5 2 eyeless_shell .zxx/zzxxxy/.xyyy/.yy
6 4 0 closed_visor ...z/.zzxxx/.zxxxyy/..QQPR/.xxxxy/..xyy
7 5 1 faceless_veil .x/.zxx/.xxxy/zxAAxy/yRAAyy/yy..yy
8 4 0 blind_crown X..X.X/.XXzXK/.zzxxy/.xxyyx/.ANOAy/..yyy
9 4 1 gaping_fangs .xxzxy/.ONONy/AAAYAA/AYYYAA/.ONONy/..xxy
0 5 2 hollow_husk .OPQ/.NNOP/QOQQ/.NNN/.OP
""")
parts('T',"""
a 4 6 buckled_coat .zxLxxy/.xzxHxy/.zxxyy/.AHXRy/.zxxxy
b 4 6 doublet xzxxxxxy/.yLJzx/.zxzxxy/..JXJy/..zxxy
c 4 6 silk_cape zOzxzOOy/xxyXxxyy/xyzzxy.y/y.JXKy..y/y.zzxx..yy/..x..y...y
d 5 6 open_tunic zZxxNy/xzLLxy/.xxxxy/.XXKy/.zxxy
e 5 6 sash .Oxzxy/xzNxxy/.xONy/.yxNO/.zzxxy
f 4 6 flared_kilt .LzOxJy/..xHxy/..KJJ/.zzxxxy/zxxxyxyy
g 4 6 gold_medal .XxxXxK/.zxHxxy/..zxxy/.RKXJy/.zxyxyy
h 5 6 short_jacket .xKx/.zxxy/.Jxy/.zxx
i 5 6 robes zxxxzy/xxOzxy/.xHxy/.zzxy/.zxxyy/xxzyxy
j 4 6 rivets zXxxxzK/xxzzxyy/.xHyHxy/.JXJJA/.xyxxxy
k 4 6 epaulets HXXxxHHX/.zONHx/.xNOxy/.yXXxy/.zxxyy
l 4 6 laced_jerkin .zxJxzy/.xOJOy/.xJOJy/..JXJ/.zxxyy
m 4 6 pectorals zzxxxxxy/zxxzxxxy/.yyxyyy/.xzxxyy/.JXJJJR
n 4 6 burly_belly .zxxxxy/.zzzzxy/zxxxxyyy/zxxyxxyy/.yxxxyy
o 3 6 shoulder_plates zZzxxyZZx/xxPxxxxyP/.yxzxxxy/.RAAXRAR/..zxyxy
p 4 6 pauldrons .OPxxxOQ/zxxzQxyy/.zxPRxy/.JXAJy/.xxyxy
q 4 6 fur_collar OONOQOPQ/.zPxOx/.zxzxxy/.yyKyy/.zxxxxy
r 4 6 ragged_smock .zxxyxy/xOxxxyy/.xOxxy/.xyOAy/.x.zxy
s 4 6 straps zzJJxxxy/.xxJXxy/.zJJJxy/.XxyJxy/JJXJJJR
t 4 5 stone_scales ..zxy/.QzxxPQ/zxxQxyxy/xQxyQyy/.yzxyxy/.yxxyy
u 4 6 tattered_cape zxyzzxyy/xyyyxxyy/yy.zxxy/y.JKKJ.y/y.zxxy.yy/.xx..yy.y/.y....y
v 4 6 harness .xzxxxy/xJzxxJy/.xJXJyy/.zxxzxy/.JXJJJ
w 3 6 heavy_plate .XXxxxxXX/zZxxxzzxxy/.xxzyxyyy/..RQPxxy/..xxxyxy
x 4 6 ribs OONxxONQ/.zOxxQy/.xOQQxy/.zQQOyy/..xOy
y 5 6 narrow_core .zxx/.zxxy/..yx/.zxxy
z 5 6 coiled_heart xzzzxy/yy..xxy/.xzxxy/xxyyy/.xxxxy
A 4 4 cross_crystal ...z/..zx/.xzxx.y/.zzxxxy/.xzHxxy/.xzxyx/.xxyyy/..yy
B 4 3 great_wave ...zzxx/.zZx..y/zZxx../zxxxy.z/yxZxxzyy/.yxxxxy/.zyyxxy/zzxxxyy
C 4 1 stone_keep z.z..zx/zxzxxxy/.xOxxy/.QxxPy/.xxPxxy/PQxxxyy/.QxxPxy/.xxPxyy/Qzxxyyy/.zxxyxy
D 4 3 dark_eclipse ..xxxx/.xyAAyy/xAAAAAAy/zAAAAAAy/xyAAAAAy/.xyAAAy/.yyxxy/..yyy
E 5 5 medallion ..z/.zXx/xxNzxy/.XXxy/.zxxy/.yyy
F 4 0 leaping_fire ....z/..x.zx/..z.zzx/..xxzxxy/.xzzxxxy/.zHzzxx/xxNHzxy/zHHNHzxy/zzHHzzxy/.zHzxxy/.xxxyy
G 4 3 broken_geode .Qzxx/zzxxxy/.xQxxyy/.yxyyy/..y..z/zz.xxyy/yQxxxy/.xyyy
H 4 1 hourglass zNzzzzy/.xxxyy/..xxy/..zy/...x/..zx/..xxy/.xNxyy/zNNxxxy/yyyxyyy
I 4 4 proud_breast .xzzzxy/zzxzxxyy/zxxyxxyy/.yxxyyy/.zxyxxy/.xzxxy/.KXKJJ
J 4 5 watching_orb ..zzz/.zNNNxy/xxNAONy/.xOOOyy/.xxxyxy/.yxyxy
K 4 3 cog ...P/.QxQxyQ/zxxyyxy/PxyAXyzR/zxxyxxy/.QyyxyR/...Q/.zxxxy
L 4 6 keel ..zx/.zxxxy/zzxyyxxy/.xzxxyy/..yy
M 4 5 river_mist ...zzx/.z.zx.y/zx.xxyy/.xy.yzxx/..zxxxy/.xxyy
N 4 3 nest_of_teeth .zzxxx/zxxyxyy/xxONONxy/xyAAAYxy/yxOYONyy/.zzxxxxy/.yyxxy/..xxy
O 4 2 pearl .zzzzz/.zNZzxx/zzZxxxxy/zxxxxxyy/zxxxyxyy/xyyyxxyy/.yxxxyy/..yyyy/..xxy
P 4 4 rune_block zzxxxxy/zNNxxxP/zxNNxxy/zNxNxxy/zNNxxxy/yxxxxxP/yyxyxyy
Q 4 5 breastplate .zxzxyy/zzxxxzxy/zxxHxxyy/.xpQpxy/.JXKJJ/.xxzxy
R 5 5 thorn_vine x...xx/.zxxx/.xxz..y/..xxyy/.xxy/.zxx
S 4 3 lightning ...zzz/..zHx/..Hx/.zNzzxy/zHHHxxy/...zx/..Hx/.zN
T 4 5 skull_chest .zxzxx/zzxxzxy/.AAxAAy/.xxNxxy/.NONOy/..yyy
U 4 5 crystal_fan Z..z...z/z.zx..zx/zxzxxzxy/yxzzxxy/.xzxxy/..xyy
V 5 6 vortex zzxxxxy/.yzxz/..xxy/.zzxx/..yy
W 4 6 bandages OONxxNOQ/.xzOOPy/.NONxxQ/.xzyOQ/.ONNQx
X 4 5 opened_cage .PxxxQ/.AAPAAy/OOONOOQ/.AAJAAy/OOOQOQ/..OQ
Y 5 6 droplet .zzx/.zxxy/.yyxy/..xy/.xxy
Z 4 6 mail .OPxOPy/PxzPzxQ/.QxQxy/.AXRRA/.xxxxyy
""".replace('xpQpxy','xPQPx y'.replace(' ','')))
parts('B',"""
a 4 10 high_boots .zxxxxy/.zx..yy/.RR..AR/xPA..xR/AAR..AAA
b 3 10 braced ..zxxyxy/.zx..yy/.RA...xR/.PK...AR/AAK...AAA
c 4 10 riding_boots .zxzxx/.xxyy/..J.J/..K.JJ/.AA.AAR
d 3 10 stride ..zxxxyy/.zx..xy/.xx...xxy/.OR....xxy/AAR.....AR
e 4 10 skirt .zzxxy/.zxzxxy/zzxyxxyy/.K..JR/AAR.RA
f 4 10 robe .zxxxy/.zxzxxy/xzxyxxy/zxxzxxxy/XKXXKXXJ/..AR..A
g 3 10 wide_stance ..zxxxxy/.zxx.xyxy/.xx..y.xy/JJR...KJR/AAR...AAAA
h 5 9 small_step .zxx/.xyy/..x.R/.R..A
i 2 10 kneeling ...zxxxxy/..xxy.xxxy/.ARA..yyy/AAAR...ARA
j 2 9 soaring_kick N...zxxxy/Ozzzxxyxy/.yyy..zxy/......xy/.....OR/.....AA
k 4 9 rear_kick ..xxxy....N/.xxxxyzzxNO/.xx...yyR/.xR/..RR/.AAA
l 4 10 leaping .zxzxxy/.x...xy/Rx....xyAA/AA.....AA
m 3 10 heavy_gait ..xxzxxy/.zzx.xyxy/.xxy..xxy/Oxyy..yyR/AAAR..ONA
n 4 10 knuckles .zzzxyx/.xx..yy/zx....xxy/OAO..NAO
o 2 10 lunge ...xxxxxy/.zzxx.yxx/xxy....yyy/AA.....ARA
p 4 10 greaves .xxxxxx/.PQ..PQ/.xx..xx/.QR..RR/AAAR.AAR
q 3 10 spats ..zxxyxy/.xx...yxy/.OQ....Ny/.RA....AR/AAR...AAA
r 4 10 wraps .OxOOx/.xP..O/OO..xQ/xQ..OQ/AR..RRA
s 3 10 short_kilt ..zxzxyy/.zxxyxxxy/..KK..KJ/.KJ...KJ/.AA...AAA
t 4 10 twin_talons .zzxxxy/.xx..yy/NxN..xyy/... .NN
u 4 10 torn_hem .zzxxy/xxxyxyy/z.xy..xy/y.K...xxy/.AR....y
v 3 9 split_cape ..zxxxyy/..zxxxyy/.zxR..yxy/.xA..R.xx/x.RA.ARA.y/y.AA.A.A
w 2 10 greatcoat ...zzxxyy/..zxzxxxy/.zxx.yrxxy/zxx...yxyy/..AA...AA
x 4 10 wheels .zxxzxy/AARQPAA/OAOROAOR/ARA..AA
y 4 10 plinth .zxzxx/.xxzxx/PQxxxxP/zzzyxxxy/RQRQRRRR
z 4 10 talon_step ..zzxy/.xy..x/ON...A
A 4 10 smoke_tail .xxxxyy/...zxx/.zxxxy/zzxy/y....xx
B 3 10 wave_curl ..zzxxx..z/.zxzxxxy.z/zzxxxxyxyy/yxyyyyyy
C 2 10 coil ...zzxxx/...xxxy/..zxxxyzzxy/zzzyyxxyxxxy/yxxxxxxxyyy
D 4 10 spindrift ..xzx/..xyy/.zx...z/..y/z
E 4 10 spikes .zxxxxy/..xzxxyy/.xx..yy/.z...y.x/x
F 4 10 hot_ash z.xzxxy/.zzxy./.x.y.yx/z...y
G 3 10 stone_pile ..xzzxxy/.yxyQxxxy/zzx.xyxPy/xyy.Qxyy
H 4 10 hourglass .zzxxxy/..xyy/...x/..zxxy/.zHxxy/zzxxxxyy
I 3 10 icicles .zzxzxyy/.zxy..xyy/.zy...x.y/x.....y/......y
J 4 10 serpent_tail .zzzxy/..xxxy/....xy..z/..zzzyxx/..yyy
K 3 10 rubble ..zzxy/..yxxy.y/x..y..xx/.x...y
L 4 10 fin .zxxxxy/..xyy/.zxyyyy/zz/..y
M 3 10 strands ..zxxxxy/.zx.xyxy/x.xy.x.yy/y.x..y..x/..y
N 4 10 drips .xzxxyy/.z.xx.y/...xy.y/..x/.z....y
O 5 10 pendant .zxxy/zxxy/.xy
P 4 10 cyclone .zxzxyy/..zyyy/..xzxxy/...yy/...x
Q 3 10 bolt ..zxxxxy/....Hx/..zHx/..Hx/.z
R 4 10 silken_train .zzxxy/.zxxzx/.yxzxxy/..zxyxyyy/....xxxxxxy
S 1 10 fishtail ....zzxyy/.x..zxyy/..xxxxy/.zxxy/.x
T 4 10 torn_mist .zxxxxy/x.xyxy.x/y.x.y/..x...y
U 4 10 short_tail ..zxy/..xy/.xx
V 4 10 shroud .zxzxxy/.xzxzxy/zzxyxzxy/xxyyxyyy
W 3 10 frost_trail ..zZzxy.x/..zxxyyxxy/.xNN.....y/zyy
X 4 10 bottom_jaw .NOONNy/.AYSAYy/.xNONxy/..yxyy
Y 3 10 bandage_tail ..Oxxxy/..xOOQ/.OOT..J/..xOOxxy/.O..Qyy
Z 4 10 jets .zzxxxy/.RR..RR/CH...CH/.C....H/......D
1 3 9 boot ...zzx/..zxxy/..zxxy/.OONxy/ANOONy
2 1 10 tires .xzzxxxxxxxyy/AANzzxxxXxxAA/ANARAAAAAAANA/.AA.......AA
""".replace('... .NN','....NN').replace('yrx','yRx'))
parts('L',"""
a 1 2 axe .P/.ZPP/NOOP/NOAP/P..K/...K/..LXx/..KJ/..J/..J
b 1 4 baton RR/QR/.RA/.RA/..LKx/..AJ/...A
c 1 6 claw ON..x/xxzxy/Nxy/..N
d 2 7 fist .xzx/xxy/LL/KJ
e 1 2 orb ..z/.zNx/..xy/.K/..J.z/..LLx/..KJ/..K/...J
f 1 3 torch .D/CC/CHD/.X/.J.z/.LKx/.JJ/.J/.J
g 0 6 pistol RQQRAx/ARAAKx/..ALL
h 2 2 hammer OQP/zzP/QQR/.K/.K.x/.LLx/.JK/.J/.J/.J/.J/.J
i 2 5 short_sword N/PQ/.P/.XXx/..K/..J
j 1 4 club .JX/.KJ/.KJ/..J.x/..Jxx/..LK/..JJ
k 1 1 pike .N/OPR/.P/.K/.J/.K..x/.LLxx/.KJ/.K/.J/.J/.J/.J/.J
l 0 6 dossier .OOQx/OONQxy/xOPJ/xzLK/.KK
m 0 4 mace .O/NxQ/.R/.K..x/..LLx/..KJ/...J
n 2 7 sleeve .yzx/.xxy/.x/.y
o 1 5 bent_arm L/KK.xx/.zxxy/..yy
p 1 3 staff .XX/..J/.K/.J..x/.K.zx/.LLxx/.J/.J/.J/.J/.J/.J
q 1 3 cudgel .R/.P/.R/.R.z/LLxxy/KJJ/.R
r 0 6 long_gun .PN/AQQQRA/RRALLx/...RK
s 0 1 sword N./NQ/.PQ/.PQ/..PQ/...P.X/..XXKx/....L/....J
t 0 2 electric_rod ..H/H.H/.HN/..H/..K.x/..LLx/..JJ/..K
u 1 6 shield .zOOx/zxxzx/xxHxxy/zxxxxy/yxxxy/.yyy
v 1 5 glove .LN/.LLzx/..Jxx/..yy
w 0 3 whip .KJK/J...J/J..J/.J.J.x/..J..x/...LL/....J
x 0 2 crossbow P...O/.P.O/.OR/OPQ/...Kzx/...LL/....J
y 1 1 crozier .XX/X..X/X.X/.X/.K/.J..x/.K.zx/.LJJ/.K/.J/.J/.J/.J/.J
z 0 4 gauntlet .PQ../zQzx/.xxyxx/..yyy
A 1 2 flare x/.z/..x/..x.x/.zxxx/.xxy/..y
B 0 5 wave ..zzz/.zx..y/zx..x/xy.zzx/.xxxy/..yy
C 0 2 horns z/zz/.zx/.xx/..xxx/...yy
D 0 1 motes ..z/.x//.z/....x//..z..x
E 2 4 arc ..z/.x/z/.x/.y.x/..xy
F 1 3 flame ..x/x.x/z.zx/zHxxz/xzxx/.yx
G 1 4 boulders .xx/Qxy/.y.x/...zx/.zxxy/.yy
H 0 1 wing z./zx/zzxy/.zxxy/zzxxx/.yyxxz/..yy
I 1 3 ice_lance N/ZP/.Z/..z/..xz/..xyy
J 1 6 steam .zzz/zy..xy/..zy/..xy/.y
K 1 6 crag .Qxzx/.zQxx/xxyy/.y
L 0 4 bolt ..z/.x/zxxy/..x.z/.x/.z
M 0 4 hooked_vine .zz/x..x/x.z/.x..x/..xxxy
N 1 8 sparks ..x/.y.z/z/..x
O 1 5 bubbles .x/.y..z/../.zxy/.xy
P 2 5 plates .zxx/Pzx/Pxx/.yx/.y
Q 1 6 shoulder_spike O..z/.Oxxy/.yxy
R 1 4 cloak ...zx/..zx/.zx/.zy/zxy/xy/xy/y
S 2 7 curl ..x/.xx/zy/x.z/.y
T 1 4 saw .O/.xx/Oxxxy/.xxx/Oxx/.yy
U 0 5 muzzle .OQRx/ARPxx/AQRxy/.RQ
V 0 3 ragged_wing x/xxz/.xxz/xyxxy/y.y.xy
W 1 7 splash .z./.x.zz/.xxx/.yyx/x
X 2 4 spikes O./.x./.xxz/OOxy/.xy/Oy
Y 1 2 tear ..z/..y/.../....x/zx.zx/.y
Z 0 5 energy_beam .z/xzHzzx/....x
1 1 6 net .OOO/OOxOx/OxOOz/.OOOy/..J/..J/..J
2 0 4 lens .PQ/P.WQ/PW.O/.PQ.x/...KLx/....K
3 2 3 radio A/A/RPA/RQRx/RWA/LLx/..y
4 0 4 book .JOOJ/JNOOJx/JOOOJ/.JJJJ/..LL
5 1 6 cuffs .QQ/Q.OxQ/.QQQ.Q/..L.Q
6 1 4 bag ...K/..K/.zxx/zzxyx/yxxxy/.yyy
7 0 2 bow K/.K/..K/..Q/...K/OKKKLx/..Q/..K/.K/K
8 1 3 greatsword .PN/.PN/.PN/.P/.PXzx/.XKJ/X..J/...J
9 0 2 banner .zzzX/xxzxK/.yxyK/....K/....K/...LL/....J/....J/....J
0 0 4 cannon .PQxx/AONQx/AQQRx/..RRJx/..LL
""")
parts('R',"""
a 10 3 axe ..P/..PQO/..PQN/..K.Q/.xK/xLK/.JJ/..J/..J
b 10 5 baton ....R/...RP/.zxR/xxyL/..RJ/.R
c 10 6 claws zx..O/xzzxO/.yyx/O..O
d 10 6 fist .zx/xxy/.xL/.JK
e 10 2 gemstone ....x/...zNx/....x/...K/x..K/.xxLK/..yJ
f 10 4 flame ....D/...CC/...HCD/x..J/.xLK/..JJ
g 10 5 revolver ..QRRA/.xLRAA/xxJJ/...R
h 10 4 hammer ...PPP/...OPQ/....K/x..K/.xLK/..J/...J
i 10 5 knife ....N/....P/.zxP/xLKX/.K
j 10 4 club ...KJ/..XKJ/..JK/.xK/xxLJ/..J
k 10 1 spear ...N/..QOP/...K/...K/...K/x..K/.xLK/..JJ/...J/...J/...J/...J/...J/...J
l 10 6 relaxed xz/.xx/.yK/..L/..J
m 10 5 mace ....N/...OQO/.z..P/xxxK/..LK/..J
n 10 6 elbow xzx/.yxx/..xy/.xy/.L
o 10 4 salute ...L/...L/.zxK/xxxx/..y
p 10 2 staff ...XX/...K/...J/...K/.zzJ/xxyLK/...K/...J/...J/...J/...J/...J/...J
q 10 4 cuffs ...QQ/..Q.N/.zxQQ/xxLQQ/..Q.O/...Q
r 10 4 rifle ....P/...RAA/...RR/.zRA/xxLL/.RR
s 10 1 saber .....N/....PQ/....P/...PO/...P/.xPX/xXKL/.JJ
t 10 5 taser ...H.H/..RNH/.zxRH/xxKJ/.R
u 10 6 buckler .xxz/.zxxP/xzHxy/.xxyy/..yy
v 10 6 purse xz/.xx./..LK/.XXKJ/.KXKJ/..JJ
w 10 4 lash ....J/...J.K/..J.J/.xzJ..J/xLL...J/.....J/....J
x 10 6 hanging_arm xz/.xx/..x/..y/..LK/..KJ
y 10 2 trident .O.O.O/.KXKXK/...K/...K/...K/.xxK/xxLK/...J/...J/...J/...J/...J
z 10 6 gauntlet xz/.xzP/.PPQ/.QQR
A 10 3 brimstone ....x/...xz/..xx/.zx/xxy
B 10 7 billow .zxx/x..zx/..zxy/.xxy
C 10 3 crest ....z/...zx/..zx/xxx/.yy
D 10 2 specks ...x//.....z/.x/..xx/....z
E 10 4 arc ..xx/....z/x..yy/.zxy
F 10 1 flare ...D/..x.x/.zx.z/.zHzC/..xzxx/.xxyy/xxy
G 10 6 stones ..zxx/x..Qxy/.xy/..zx/..xy
H 10 2 wing .....z/...zzx/..zzxy/.zxxxy/xxxzx/..yyx/....y
I 10 4 ice_spur ...Z../..Zx.Z/.Zxzx/xxxy/.yy
J 10 6 curl .zxx/.x..z/.xxxy/..yy
K 10 5 stone ..Qz/.zzxx/xxxyy/.Qxyy/..y
L 10 0 lightning ....z/...z/...xz/...xxy/..xz/.xz/xz/z
M 10 6 tendril .xz/.yx/..xx/..yx.x/...xy
N 10 8 falling_drops .xz/...y/...z/.....x
O 10 3 froth ...zx/...xy/x/..xxy/.zy
P 10 6 flange xzx/.zxx/.Qxy/..xy/..y
Q 10 5 spike ...O/.zx/.yy
R 10 6 cloak zx/.xx/.xxy/..xx/..xxy/..xyx/..y.xy
S 10 7 wisp xzy/..xy/...x/....z
T 10 5 blade ..Q/.zxQ/xxxyQ/.yxy/..yQ
U 10 5 barrel ..xQP/xzxQRA/.yxPRA/..RR
V 10 2 bat_wing ...xx/..xxyy/.xxx.y/xzxy/xyyxy/..y
W 10 6 spray ....x/x.z.x/.zxx/..yxy
X 10 3 spikes ...O/..x/...x.O/.xxxy/xx..O/.y
Y 10 5 tail .zz/.xx/..xy/...x.y/...xy
Z 10 4 ray ....z/..zHzx/xxy
1 10 6 pack .JKX/.xxzJ/.JzxJ/.xxKJ/..JJ
2 10 3 club_badge ...H/..HXK/...J/.zxK/xLLJ/...K/...J
3 10 2 aerial ....A/....R/....Q/...PRA/.zxRBR/xxxLRA/..y
4 10 6 book .JJJK/xONOK/.NOOJ/.OJJK/..L
5 10 5 chain ..R/.zRQ/xLQO/...Q/..O/..Q/...O
6 10 4 long_cape .zx/.xx/.xxxy/xxxxy/.xyxy/..yxx/..yxx/....xy/....xy/.....y
7 10 1 banner ..Kxxz/..Kzxx/..Kxy/..K/..K/.xK/xLK/..J/..J/..J/..J/..J/..J
8 10 4 cleaver ..PQQN/..PONN/..PQQ/.xK/xxLK/..J
9 10 5 lantern ...X/.zxJ/xxKJK/..XNX/..XHX/..JJJ
0 10 4 cannon ....P/.xQPR/xxNPA/.yQLA/..JJ
""")
parts('+',"""
a 4 1 laurel G.....G/.F...F/..G.G/...F
b 4 0 crest .....xzx/....xy/....X
c 5 0 crown X..H.X/.XNHX/.KXXJ
d 3 0 horns O........O/Q.......O/.Q.....Q/..Q...Q
e 3 1 nimbus ..XHHX/X......X/.X....X
f 11 0 plumage ..CCH/..HC/.CJ/X
g 0 4 streamers .DCHGF/..WET
h 3 0 spectral_band ....DCH/..HW...F/.G......B/T.......E
i 3 2 frills .Q.....Q/..P...P
j 5 11 bright_shoes ....../....G/WW..GGW/W...GG
k 1 12 flood W..BN/.B..W...Z/W....ZBB....W
l 0 10 flame_trail D.../CHD........C/.CC.......DH/..D.....DCH
m 4 8 badge ...X/..XHX/...K
n 3 5 white_hand NOO/ONN/.NO
o 2 0 sparks .....X/X/..X......H/............X
p 6 7 necktie .D/..Y/..D/..D
q 6 5 tusks O..O/O..O
r 6 2 blindfold zzzxy/xxxyy
s 5 4 moustache .JJJJ/J...J
t 0 6 muzzle_flash .H/NH.H/.HH
u 3 11 trailing_wrap .O./.Q...OO/..OOP..PQ/........OO
v 5 4 fangs N..N
w 6 6 cravat N.N/.O/.Q
x 3 5 scars ..D/...Y
y 11 1 sun ..H/.HNH/..H
z 1 1 moon .Z./ZZ/ZZ./.ZZ
""")
paste(0,"""
0: 1yjhH -BBZB tcksvb p v
""".replace('p v','pcje6h'))
paste(4,"""
4: -FFFC zagwe -FZAF ublse afkgf mjb8e
10: zifpy dkjtRh gejve bepso qfv8W wfieZ xllst pkl4W
18: CIZUHh VOLS0g
20: LQByIk -OKDY -FFAFc -BBBWc -CGKGc -GGGK -MPHHe rmlfF -SQLLc ymlas
30: XMJOM YwVHHh CjH6v KNNcc aRJok hZCca
36: -FACF -UIIIc -FHFYc -CChhe
40: -DDDDc -RMMVc -HHLDe -MPJHc -BQLBc -FFDV YvCcw -PKZZ pckekk hieyRz
50: -HHse 4YzNE 3VTRM 2hnmj 5MAcc YbETTh Ewhcf 3RSoS 1yzHd OQEAF
60: 4PJDH TODcn 7dJqL xaLse DWBou GajwM TtVgs -RVcn 4BBWo zCHe2
70: -Et8q 7LXMO 9mied -TCWJ Myqdk 6oMfk 2yvEc 8iVZY kbGod 1YJvo
80: KUQHI CDepm qsgbdh 2LzoN efa4v -TOrm 5LWBg -PphH XvlWh 1yODE
90: BnlsU XVXFM 3yUEJ TRCck hsote Htxl5 4zJpt aSEHV OPGIP yGmlA
100: 3LCoc -YzWE QzPJB 5yzQP DOFMP 1LLVn -NAEW zCVMK TBSHs UROco
110: oCRDDc HtCet -JzVn tWipm 2Yzcc iQCHF -Iszh 5hfva QGJeGh 4tEag
120: DpGRP 9dhwf Gdmsm
123:
""")
parts('T',"""
1 4 5 heart_gear .OPQxyP/zzxPQxxy/ANQAXAAA/zPAHxQxR/xxzQPxyy/.Qyxyyy
2 3 5 windshield ..PQQQQP/.PZBPxPQP/QzzxxyyxxP/ONPxxxxyNO/OZPAARARNO/.AAAQRAAR
3 4 5 panel .ZPxxxy/QQxzxxyQ/RDGHRAAR/PQPxzQxy/.RAARAR/.xxzxy
4 4 6 screws PzxPxzPR/zxxzxyxy/.PxPxyP/.xARAA/.zxxPxy
5 5 6 marionette QxzxP/.xxxy/.JXK/.zxxxy/..KJ
6 4 6 train .PQQPQ/zzxPPxxy/zxRNRxxy/.PxRyQQ/.zxxxyy
7 4 5 radiator .PxxxP/xzzxxxPQ/zARARARx/xPRPRPRx/xxPQQQxy/.xxxyy
8 5 6 oxygen_tank .xQzx/QOOxPR/QONxPR/QOOPPR/RQQQRR
9 4 6 chains .zxxxQx/OQxxQPx/.PORxxP/.XPQQO/.RAQRRA
0 3 5 chimney ..RAxxyR/RAPzxPRRRA/PxzPzxPPQR/.QxPQRxPRR/.xxxyxyy/.zxxQxyR
""")
parts('H',"""
! 5 1 glass_dome .zzxx/zNZxyy/zZxxyP/xxxyyP/RQQPRR
@ 4 1 sensor .RQQPQ/PPzxxxP/RADHARR/.xQQQy/.RxyR
# 5 0 antenna ...W/..Q/..R/PzzxxQ/RAHAAR/xPQxyR/RRQRR
$ 5 1 screw_head PPzQQQ/RPxxxP/PAAxAP/RxxyyR/.OPOR
% 4 1 chimney ..xxR/.PRxxQ/.RxxQ/RxzHxP/PAAPARP
^ 5 1 prism ...N/..NZP/.ZPPxx/PNQxyP/.PxxP/.RQQ
& 4 0 bolts .RRRRA/.QQQPP/.AxAAy/.zxxxy/PxxAxyP/.ANOOA/.QxyP
* 3 0 spyglass ....PPQ/...PNxP/..PPAAP/RNzzxPP/RQQPQQ/...RR
? 5 1 hinged_jaw .QPxx/QNxxxQ/AHGRAQ/xxPxxR/.POAOR/.QQQR
= 5 0 wooden_mask ...JJ/.XKJXK/.JALAK/XXKKKJ/.KJKJK/.JKKJ
~ 4 0 ribbon_hair zzz.f.z/yyxxxyx/..LLLJ/..ALAJ/..LKJA/..J.J
> 4 0 sprout G..F.G/.GF.G/..FG/.ONNO/.OAOAO/.ONOQ/..OQ
""".replace('.f.','.X.'))
parts('+',"""
1 3 0 strings x..x..x..x/Q..P..Q..P/P........Q/Q........P/P........Q/Q........P/P........Q
2 3 3 steam QP./..O/Q..P
3 5 7 heart .D.D/DDDDD/.DYD/..Y
4 0 5 tracks QP..........PQ/PQ..........QP/QP..........PQ/PQ..........QP/QP..........PQ
5 4 5 woodgrain ..J.JK/..J..J/..K.J
6 3 6 ram_horns XX.......X/JX......XJ/.J......J
7 5 5 red_brow .DYY
8 4 0 radio_beacon ..RRA/RPDPPA/.AAA
9 2 4 halftone R...Q/..R/Q../...Q
0 0 8 exhaust D.C/...D/CHC
""")
paste(123,"""
123: gqjieb eoaif amk8u -Y1HSo aZjef
128: CmmtG YwLke
130: AwmaKc pm2v1 hQws07 doagpk rcs68 kmkdz tkjHHj iWkdzk tmqps Bwgahc
140: AInhj LmCpe znmgr poq7v s22gd8 CnypW Xqjwc yQvao -72P1 x2xzb
150: uZjeg OtGahc knbvok oQj7uj atmdS gwl9eo CQDts k22qt NWp8Ic mmpcd
160: A4ph4 jvsgq Bvjoc awlwg YmlsFl som9rr oQmxt lZaoe iqbsoj cmjwd
170: dnivf 12xPz aq1od Der8uc stbh0 PwmjK dIp63 Htm6m rkqs6 gZkrI
180: FQLak pfphd >nndo Bnjom zibed Jmmcz Awm0U VvGUr
188: rZj8e kndi9
190: Ywj8H WOmpkq qlkdo 6mucj hDCcw zIbHe bvkpo -TcCc XoCcc qpegg
200: LmScMe akqpi Cmmhd Yws8Fl
204: 2nhoc 5YzQK smd8i LmCJW @4x0z wdsak
210: 8MAJM 9tcoQ uvcg4 3YCocd -Qmvf -YJYP 4SQDL ^4okH -yUoM TLBbc
220: 3zJcH BcGjh 5Yz2H GEkce DOlAI 7wuzz xXLJZ KkMci -yzdv LRCar
230: -Wrtd -NChU Eubcy -YzHf 8mkeH TaVJH dmGdk 6teph 2yh1n 9bxtA
240: -YOJW 4siPI Pqlec -SSHJh 2yUcj Nokcs 5Lhto HyCQR TzzNN 3yOKY
250: XoCeH -yUEJ 1hzod 1hAvj bvltv Fqoxe Pydij 3YUDH ytBzc QwGVI
260: 2yUnX 1ihgj 3yzEQ @4qcl DoVHt -VUPS -NlxH foCqL CONKU MGkpo
270: GvjqH XtGWX
272: =5rsd5 aiq4W kdjie h9p85 ~5zbvo J4pqc u5jtei H1ptu
280: k2xgv A4pa4 n7prg %02KU2 -Y1HHo m8duf2 C1Vkmh ?3p0r ^Zp8u @0G0U
290: &4gcc H9kkR #2xle M4gju ?1osa =4kip !1Z0k b5bis ~5ldo1 P4mzz6
300: 1hzsW ^UQHI #3x0t O4yGa *7mpe %72KQ4 !DGHu -5kHg
308: @7VQU 64pca
310: *3Ghs j9ivt #zJWe T1LHV =5ZZH 4OBOB H1CXY 3YJWH VTRJJ 7jGks
320: 3qUvX k9mNd ?4Cfk A1Jei 2YUPD 0MTpc C3kitz 5YUEW *4hlp 94Czt
330: d8Lsh YOXET 2hhco X7pQL OYOPG -1Bfrh -Lzko i3rwj 1hkpm n4Amv
340: p9loH 3yUcdh &4g9s 2VOQ- 8tYGa *7Cku 63CZX @yEUE E1ZVD -Nmmc
350: 1yJee 9Qgzx 3hzvd &4mzm -DRHV 7MAWH 5yhoz -Jzpc -zJHX ?9Csv
360:
""")
parts('H',"""
: 5 1 constable_cap .zxxxy/zxxXxy/ARARR/ALALJ/.LLJ
; 4 0 recruit_cap ..zxx/.zXxxxy/.yyRy/ARRRRR/.ALALJ/..LLJ
[ 4 1 bowler ...xxx/..xzXxy/zzxxxyyy/..ALALJ/..LLKJ
] 5 0 helmet ..X/.zzxxy/xzXxxy/RRAAAA/ALALKA/LLKJ
( 4 0 peaked_cap ..zzzxx/.zxxXxyy/.AKXXKA/ARRRR/.ALALJ/.LLLJJ/..JJ
) 4 1 visor ..zzzx/.XxxXxy/RARRAAA/.BZWJJ/..LKJ
< 4 0 inspector ...zxx/.xxHxxy/zzXKJKKxx/.RRRRAA/..ALALJ/..LLLJ/..JJJ
, 4 0 chief_cap ....X/.zxxKzxy/zxHXXxxy/YYXKKYY/.RRRRA/.ALALJ/..LLJ
. 4 1 cap_and_specs ..xXxx/.zzxxxxy/AAAARRR/.PZAZPJ/..KLJ
| 5 0 peaked_visor ...z/.xxHxx/xxXXxy/ARRRAA/NANARA/LLLJJ/.JJJ
_ 5 1 beret .zxxx/zXxxxxy/ARARyy/ALALJ/.LLKJ
/ 5 0 marine_cap zxHHxy/.xXKx/.ARAR/RAARA/LLLJJ/.JJJ
""")
parts('T',"""
: 5 6 star_badge xOAOXx/zzRxHx/.xRxxy/ARXARA/.zzxy
; 4 6 buttons .zxOOxxy/.RXRxXx/..zxXxy/..yXXy/.RRAAAR
[ 4 6 trench_coat .zxOPxx/zxxRAzxy/xxzAxxyy/.yxXxxy/.RAAAAR
] 4 6 patrol_jacket zXzxzXX/.xOAOxy/.xzxHxy/.zxXxx/.ARXRA
! 5 6 patrol_shirt xzLLxz/.zRXxy/.xRxx/RRXRRA/.xxxy
@ 4 6 breast_medals .zNxNxX/.xxQDHx/.xzQxxy/.JAXJR/.zxzxyy
# 4 6 flak_jacket .PxxzP/xxQQQQxy/.PRQPRy/.QQQQxy/.APARP
$ 4 6 bandolier zxxzxPP/.xXxPRx/.zxPxyy/.xPxHXy/.PRRARy
% 4 6 striped_sleeves xNxzzxNx/yyxOOxyy/.zxRxx/.xzHxxy/.RARAR
^ 5 6 fitted_vest zNzNxx/xzRzHx/.xRxxy/.XARJ/..zxx
& 4 6 checks .zxQPxxy/.PxzPQx/.xPzQPx/.PxyPxx/.RXAAR
* 4 6 long_collars zXxxxzXx/xzXAxXxy/.xXAXyx/.xxXxy/.zAJARy
""")
paste(360,"""
360: ;:hbo _!qkn epzdm :;abl [!cql ];guz :!dbo )!iz5 v:kcc y!dwV
370: [^cp4 :!b3n _;as5 #7i0b p!jqq ]#aub |$qXm (:gob [As2q :ic5b
380: ;]dbn )]wq5 <[clg Sxkbc Q&qdt h:MqJ _!bqt ([e5j :@g5b (;amq
390: ]@cb5 |%aot v[ibV y^lwe _@b32 )3dzr g:ksn ghsdo :#pgu <;v8m
400: =!htv [;ab4 _^d2b )!qgg (]cqb ];b1j <[w2o Srabc C&gbDo h;Dso
410: (;gq2 |$pte v:mvc L^kVb _]d3w ?3drz a]1gq )#mpu :]d8q [*cXk
420: ;]bp4 <@w2lb (:c5g /;qbm ]:dqd _[ei2 !8x0S Sxipi Q$qeph 3;AbE
430: [:a6v ,]bqz ];chl (feq4g n@dzo ,@aob |#ctq v*dej y]koV :;lq3
440: @7db0 k]k5sb (ovzu _ce8b ]:qi7 ,!a4q [@j2z <;sbd ):hlg /]bkp
450: .[w2v S]mu5 X*btxh h]AsE .^i4v ;$osb ,*pa6 (%qtw v@wcc y*ieV
460: ]@b3q #$q04 i:gkb |#q5u ,$bgd )4agr (:ps6 ;*d4b <]e2v [!l6d
470: _@wqg |]jo7 /[cb5 .;b2g S@a4c )&d9oo 3*MJS h!isd @:pzw sljge
480: ,kllH |@jtb vclkV L]kVH _;lH3 #plrH a^k8H f]js7 ,*ztHo )#lew
490: ]$jrb !3l0t (YqHb [:k2H /@l5p :%zsb ]!l1H <^j2t S;lvH ,&kdfo
500: h:AzH _$k5r dkjiq V#l0G [;qbz (:lH4 m;kjX ];l1q )*k1t v!j1V
510: ,ek1s y^l1b f!j13 ?4k1r u%j1i (#l1d O;kGj _!lgt ]$jr5 |%kq6
520: [!l2b /$j1v :]k1g <;l1p .[k2Hf Sxl1i Q$k1eo h^J1H ;:l1o eZjgw
530: Sifpe m9kwe P]l1H Q&jteh :^abh 1yzoo H@j1k ,cl1y V3Ztt @!xU0
540: )4GrU &;v0z (ka9m .]j2c |$l2t v^k2V L:j2i :@k23 ?7l2g ,#j2s
550: p*k2n ]oj2u #3k0E )$lrH _^k4e <[l2w (:j25 [*kq3 /]l2k .;j2e
560: Zrk2i Q&l2oh h:M2V ,iDes lclHeh ]:kfF N@lIe |%ltL _^jWe )8ZpM
570: :8keJ <@leK .]jOe w;leo h*kepz V3ZtZ /]jq5 (;k15 v^l5V y%j5z
580: [;l53 @3k50 ,kj5s i^1b5 ]#j5e V7lg5 )$krz /:l4w <@k25 f;jq5
590: ;]kd5 |*lk5 .[l5g Sxk5c Q&j5wh h@D5C _[abr Yqvss /!la5 |]kt8
600: v*jVa y:laH ,]k3a ?%lr8 g^jaw ]#k8a #4lg8 )3jr8 _@la2 <;j28
610: (:kl8 H]la7 :$jaq [*ka5 .!la4 S@kc8 Qslawh h;AaV Pkpke
619: -Yzrc
620: :;dmv -Lhob UjbRT 6@asW -Nq5f 2YJte ]#wgi -NXTC .gq2n 3yDOW
630: LwVWN (:dg5 2zUbN -tigc 5yEbe P1OSE @YGHZ .!a3v C9Pwt 7zPHF
640: ]!jHs 3yldt KQBZO Xwj4t 9@jdth 0%B1c h;kAH r*gfk -Igzm 6]ctq
650: -CWHC TqAdc p^lea -EBIG SnCZS 4YzQY Aomei -Yzei 7wP9f 1!qji
660: -Jwpo EONcn 6;J5i -Bmd5 u#Cun 2YCEX )9eba 3zCOW 4YzHD [@j7H
670: -Qmdb 5%Jvg TrCce -Ijpo ExJDY 8%mzs :ZJHH H3gUX 7uC1f ;bqek
680: CnVem iJCTC ]akZm g3Dwo .!bbl 5zBZW P9mju V7XTQ )oVOX Kmk1C
690: 4BLWE <bp5z &wgse 1hhvv 2Lcwe -VJdz -Paqo 1yjvnh )mmsg
699:
""")
parts('H',"""
' 5 1 linen_wrap .ONNO/ONOQQ/OAHAO/.OOQQ/.NQQ
" 4 1 loose_bandage ..OOx/.NNOPx/ONxAAQ/.xAHxQ/.OOQOQ/.QO..O/OP...Q
{ 4 0 death_mask .XXzxx/.XzHxK/XxXXxXK/XOAAOXK/XAXXAXK/XONNOXK/X.OQ..X
} 5 0 cobra_crown ...X/..HH/.XKXK/ONQONO/QAHAO/OOOQ/.XQX
+ 5 1 exposed_teeth .NxxO/OOONQ/QAAxO/OONQ/ONAON/.yxy
- 5 1 blank - 
""".split('\n- ')[0])
parts('T',"""
? 4 6 wound_wrap .OxQOxq/OONQQxyy/.xOYxQy/.xOOON/.Qxxyxy
= 4 6 wrappings .QQONxQ/xONNxOP/.OxxxOP/.xONNQ/.NOOQy
> 5 6 torn_bandage zOOQOx/OPxyxQ/.xNOP/.ONQy/.xxyQ/..OQ
< 4 6 gold_bib XQXxxQXX/.XxXXxP/.OxXxQ/.OOQONO/.zxxXxy
| 4 6 scaled_hide zzxxxxy/Pxxyxxyy/zxxPxPxy/.xPxPxy/.ARXAR
+ 3 6 paunch .zxxxxxyy/.xxzxxxyy/zzxxxxxyxy/yxxxyxxyyy/.JJAXJJA
~ 4 6 bone_vest OxxzzxNO/yOxxxOxy/.xOxOxy/.xXOXxy/.OOxOQy
/ 4 6 diagonal_scar zzxxxxY/.zxxYDxy/.xxYDxy/.xYxxxy/.AxRAR
""".replace('xq','xQ'))
parts('+',"""
! 4 2 flax_wrap .ONNOP/.xQ
@ 3 12 long_bandage .ONQOP/....OQQO/........QOQ
# 5 0 headdress .XxxX/XzXxXK/OQ..OQ
$ 3 3 golden_hoops X.......X/.X.....X
% 6 5 gold_beard XXK/.XK/.K
& 4 3 bone_mask .QQOQ/.xAAQ/.ONOQ/.QAQ
* 4 3 warpaint Y...D/.D.Y/..Y
+ 6 4 biting_tusks O..O/OANQ
= 3 3 goblin_ears z........x/.xx....xy/..y....y
""")
paste(699,"""
699: '=rcc
700: +>iod a?kwv p=bwH d>jef gWjsv "?vcx }<Yy4 {<mco# -=DHH 'Wrsc
710: i=kiu {Wpyzc j?grv +>1tl t<Vee! oXlcc& u?kmwh L>jefl '+Y0U "9M0r
720: bWls8! S?irx 0>rkz '=v8i +Wgdc -HCTN -NXDYh 1>zle "WJcs 1Yztv
730: }WlsH 9?Cbs 3yOHD 2>Jtv {=VgH T>Lto PWBXW '?JHG -Xj3w 8<VOE
740: 3yzvn 2YKdo 9>JHu -WlHk u?Chj X=dPX tXLQD -YURN A=BOZ }WCbdz
750: +WsQo 6=zxv {<gpRe a?e6j "XLXE -NCOM +Wwh4 2>Acv {=gcd "=J5k
760: E=bia l<rdv }We88e +?Byl -KATD 'Wls7 -Yzdc }XCHs 3YUHJ 5YBZO
770: .?kZn 1Wz4c 6>kbh -Ere4 2yLVH {<C6H +Wpln O?VGC '>Eke 1YCtv
780: UWMXX 1>BZe 2Whrc "=C3R 4YLpH 1Yzivy -yUTJ -Yzol '=dXP {<Cfu
790: 2WOUY +>eTO 2YJpf E?kOL }=w8u 3yDZH "Wg8d PWBKJ
798: F3p0Hd qmkiw
800: g+jau fvk7R Lvk8m a+jsn B+kgl jqv8s y+lHo H+g0z V|p0U W+pac
810: cmfxe% 5yzoo 1yzpi F+ghc G+zVc 3YTHO -Yhvd 5yUFD 9+muB B+skl
820: Q9iPN X+L5H 2yhvw F|lHz Uqkcp 1hbdt KrBRE -tGQK K+gbf E+OPDr
830: BqPOE 1yzoj 8OVGB 2nbie -Cmuc PhGMc 7/kzd 5yLlH C+gBO -yd7t
840: PmKEI 0mgrg -Kp2m 9+Mwe TsLwi -Yiqx 5YJHn YgDVA EmBZX 2Yztb
850: T+oXB F+hmm 3yzDo -nl7y l+scc -Nduk 2YJSW -Vmvz Q+yZz g+ShR
860: H+j8H O|CMY Upb4c 7+wx4 3YJAH KvCmi 5YzZv -Loqp 9wMkt YnCe7
870: Y+MHH -IGsm p+YZO TqgGP F+JQV
875: 2bzo6 1vhsu 2izpi 1hbls Fsg8u
880: Exncc Gomjk Qrlds Frdij Isb61 Glsiv T|Sci H|gsa Qdhjb K/b6v
890: gvkio= 2bkrr 2sh7v 2gzeec UlkxG jv1Ld= Hpga7 Gerib Uvlwc Xqg8kd
900: ZhVep IRgyW av1pu= Yopk7 pv1ir= Gql4e Y~wac% F|ba5 H/g8un Qlawdc
910: bpkiw= g+gi8= Gcgrcc
913: U|oWH TCJmj 2Yzdv EIHVD -Yheu B~d4t 2yzpc
920: X+G6f GvlpH 2yCHD 2qhi7 Q|RXCh 3YUcvh Eno0m -msro KcCPE PVMDH
930: -Jjco TnVOZ 5hkop G/JTW FSXET I9KDM H+eto -SlHa 9tone 2YJNW
940: Uzgtu -ykdo 2rzi8 2bjvd 3yWE- 2hhzt JtMGG -QxHH -yJio 3zCEH
950: 0eLyr 1hGpe 7MPZV -oJyw 2yzvv FqBcc VgEEP -JC5c Xqwm3 #8DOE
960: 1yUss U+MNX 2nkpc T+PHQ G+KYD -Imac 6wVZG F+q2e QpXYZ YMAKF
970: 2zJav -Vits Gwk61 H|CUD 5hivo F~J5b 1YktW 9+Clbh OqmTP 2YLDH
980: 2izko K+VOs -EzoH U+Che -Pye7 5YCZH GtEhsh XqGcz 5hMss -NTDO
990: I|Bvg
991:
""")
parts('H',"""
£ 4 1 loose_jaw ..zxOy/.xxYOO/.AAxAA/..xOAQ/.A...Y/ONOAQ/.xxy
€ 4 1 open_skull .OYULQ/OxYYYxQ/.AxAAxy/.xyxxQ/..OAO/.OQ
§ 4 2 missing_eye ..zzx/.xxYxy/.AHAAy/.xYOxy/..OOAy/..xxy
μ 4 1 ragged_tusk .xxxzx/zxyxyyy/.xHAxHy/Nzzxyy/xNOxNy/.yxyy
Ω 3 0 troll_king ..XX..HH/.KXHXKX/..xzxxy/.AHzAHy/zzxxxxY/.ONONy/..xxyy
α 3 1 crooked_nose ...zzx/.zxxyxy/.HAxAHy/zzxxyyy/xxyyONy/..xxyy
β 4 0 broken_horn Q......O/.x.z..Q/.zxzxx/.AAxAH/zzxxyy/.xxNOy/..yyy
γ 4 0 swept_mane ...JJK/..KJKKK/.zxxxKJK/.AHAKJK/zxxxyyJ/.xNONy/..xyy
δ 3 1 drooping_jaw .x.zzxy/..zxxxxy/.AHAxAH/..zxxyy/ONxxxyy/.xxyy/..y
ε 3 1 cleft_lip ...x.X/..zzxxyy/.AHxxHy/zzxxyxy/.ONyNN/..xxxy
ζ 4 0 tall_ears z.....z/x.zzx.x/.zxxxy/.xAHAy/zxxyyy/.NAON/..xy
η 3 1 war_mask O..z...O/.xxzxxQ/.QAHxAHQ/..xxyyy/.zONNO/..xxx
θ 4 0 blind_wrappings ..OOx/.OQxxO/.OOOQx/OQQOOy/OxYxxy/.NAyx/..yy
""")
parts('T',"""
Ω 3 6 heavy_collar ONOxxONQ/zzPxxPxxy/.xxyyxyy/.xzxxxxy/..KXJKJ
α 3 6 hunched_back .zzxxxzxx/zxxxxyxxyy/.xxyxxxxy/.xyxxyxy/..KXJJA
β 4 6 leather_straps zxxyJKxy/xJxJKxyy/.JKXxxy/.KJxxxy/.JAXRA
γ 4 6 pierced_ribs .QxxOOxy/OOYAAOxy/.xOYYxy/.OAYAxy/.xOOAy
δ 5 6 ragged_ribs .QxYO/OOOxxy/YOQQy/.OxxR/Y.Axy
ε 4 6 shreds zxxxxYY/.YYxxxxy/.zxxQyy/..AOxY/.xQ..xy
ζ 3 6 wrapped_arms OOOOxxxQON/OOyxzxQxOP/..NOOxxy/..xOOOxy/.QxyPQy
η 4 6 chain_pauldrons QzxxxyQx/OOQxxQPQ/.PzxPxy/.RzzSRy/.RJXRA
""")
parts('B',"""
α 2 10 stomp ..zzxxxxy/.zxx..xyxy/.xxy..yyx/OAOy...xxy/......OAyR
β 3 10 talons ..zzxxx/.xx..xy/xx...xyy/NO...NAO
γ 3 10 limp ..Qxxxyy/..xQ..y/..Q...OQ/.x....Ay/AA...RAR
δ 1 10 drag ....zxxxyy/..OxQ..xy/.OO....xy/AA.....xxy/......AAR
ε 2 10 gallop ...zxxxxy/O.xxy.xyO..O/.N..N.zxxy/y...y.XXXY/...xxyxxy/...y..y.y
""")
parts('+',"""
Ω 1 0 double_skulls .OO.......OO/OAOQ.....OAOQ/.NOA.....NOA/.QQ.......QQ/..O......OO
α 3 8 pustules ..G...G/G....F/..GF...G
β 3 8 venom G.........G/..G../.G.G.....G
γ 3 3 forehead_wound ..D/...Y.Y/...Y
δ 3 4 scattered_blood DY/.....D/..Y...Y/.D........Y
ε 2 3 goggles ...PNP/..RWRWR
""")
paste(991,"""
991: 2qhjp 2vkae -Y1OWj -YlHH
995: μβmsc ααghj β/oaa δαβcc ε~izcβ
1000: Kmαhm Hβnaw M+gzh T|dpcα F8ojsβ γ/m8c δβm61f α4p0Z μΩgniα ζsij6
1010: Iβmwe εqg4k wαfsp= Wcey4+ γβn4pε ζqVce ηαβ8j Q/pctz UlnxX HZokX
1020: αroiq Sγicm= $αxcz *βgdq Gvogv Ωηmh7 μqg6u xpm8i βαnmi Hopw4
1030: ηZp8k δαkvW F~mscd mβjmG= x:alvp Mαβcc T/mdcγ yzgmc DΩbbj Kβg8cδ
1040: uW1le= g|ja6= kq1pk= Lαgpc OtGamc HtmmK ΩΩn8c rqjku+ μαV0U η3GR0
1050: ocKcc= xvodb+ d~l7V
1053: -yzVc -Yzis 2yLod 7vlcH 2zEve TYOZX 5YDJW
1060: 2qzie P+ZUD μαk3v -Nmnm 8wβaz EαCdo ηβJ8k 2ilHt εcgyb ζηb7uh
1070: 2yUNW 3YOVA 2pzsk M+Mpt aclew FΩmmw 2Yzhf 2yhdx -Yzt5 U?EOP
1080: I~BXZ ΩwROHh Q~cfl δβjko -wjTP 6MCes η+hdW γαmeg i~Acz Psnwth
1090: -XgCU 4YOGN 2pz9e -BCOM Gbjch -KjHf αRCskh 1zJpi 4DCxd Mηg7y
1100: εzJch Krmsz lqncv H3kHe Gvd5n PηαTQ Xibcl 2yh5o TnCps D+CBM
1110: Jtmah ηMAFt Kmkio E+jGY 9ααZL 2zbcW 1hzee 3yzHe Rgkqc P+AFS
1120: §hccd gεjevγ qγleh 2δocBα Vγkri !3ZEW #Xipt θγmcc £εncd bδbsa
1130: ,γkcb §pβ7z Zδjpu mγma8 -XaccΩ €γMUH £7Z0U -uεsf eγb8s
1139: €WCZQ
1140: -γmceh 2yUdd dγC3v 2xBfc §εhXW aXjpe 9γδiw £εγco xδrtc E?BHJ
1150: -TδPX €edyy -Xzhc Kζγcc 3zDYD -XPHH 0Xhvn lγMHI £/mzd εγJaw
1160: §xAcW €βotf Tγoru SδCOW 0Ykjn 2yhsv 2xqco Zεltnh YXGHw θ=Jsc
1170: §γjHg HζmCQ £4αhk aεbcb TδBeH ZγLHe §oVHp 2yheq 3yDvi Eγgdl
1180: 7ζl7W 2yJUT -RTNX -Ykuv 3hLWe 2δmnc £εVGZ 9γERT uεrs6 EδCse
1190: -γCRK 3YJvp -Iγhj vδEAD yγJfc V#kcs £εGWA
1197:
""")
def touch(i,description,*strokes):
 m=data[i]; p,note=art[m['key']]
 c=Canvas(); c.p=list(p)
 for x,y,pixels in strokes:c.stamp(x,y,pixels)
 art[m['key']]=[c.tile(),description or note]
touch(2,'Peach silk, a magenta heart clasp and a sweeping sword kick.',(6,6,'I.I/.I'))
touch(4,'Orange bonfire encircled by embers.',(2,1,'.C....D/J/M....Y......C'),(6,7,'HNHH/.N/J'))
touch(6,'Tongues of fire roaring from a twin exhaust.',(2,8,'APPQRRQQPPA/..RYCCHDY/..RPRRAPR/..AA..AA'),(0,12,'C.H/..C'))
touch(22,'A crown of gold drips into a hollow, tyrannical blaze.',(5,5,'YHCCHY/CHDDCH/HDAADH/CAAADC/.HDDH/..YY'))
touch(36,'A white flame inside a twisting column of embers.',(3,1,'C/HJ/.C/..H'),(6,5,'..N/.NH/.NN/NNH/.NH/..H'))
touch(38,'Gilt braziers rising from an hourglass of blood-red flame.',(11,4,'..H/.CC/CHC/XXK/.K'))
touch(45,'Tattered green flame tugged by an eastern wind.',(7,1,'MFFGFGG/.M..FGGG'),(9,10,'F..G/.FGG'))
touch(47,'Cyan circuit paths across a field of blue lightning.',(5,6,'VV..V/.V.VV/.VVV/...V'))
touch(67,'A prismatic mane arcing over the coils of a blind vine.',(5,5,'DCHEFT/..CH'))
touch(91,'Gold-tipped jaws and a rainbow ruff.',(4,6,'DCHEFT/.CH.F'))
touch(112,'A rainbow over three irises and sharp claws.',(5,4,'DCHFE/.CH'),(2,6,'NAO'),(11,6,'ONA'))
touch(126,"A pair of green flying socks with white cuffs and turned-up toes.",(2,4,'..ONNNQ...ONNO/..GGFFV...GFFV/..FFGFV...GGFV/..FGGFV...GFFV/..GFFVV..GGFVV/.GGGFVV.GGFVV/.GFFVVMOFFVV/..VVVM..VV'))
touch(271,'A thick stone mantle with magenta spines.',(11,4,'.I/I.I/..I'))
touch(326,'A cyclops beneath a crescent moon with a spectral power display.',(4,7,'DCHFGTE'))
touch(708,'An enchanted black linen garment suspended between silver wings.',(4,6,'ONOOONNO/.QAAOAR/..OOQQ/..QAR'))
touch(810,'Amber crown over a magenta jewel and a thick gold beard.',(7,1,'I/.I'),(7,7,'IXI/.I'))
touch(908,'A green orc captain displaying a white gauntlet and a long sword.',(5,3,'GAHAGG/.FGGF/.GAG'),(4,8,'.FFFF/..F'))
touch(993,'A huge cobalt sneaker skimming the water on a white rubber sole.',(1,6,'.........ZZBE/.M....NZZBBBE/....ONOBBEBBE/...ONOBBBEEBE/..ONOBBEZZBBE/.ZBBBBBBZBBBE/ZNZBBBBBBEEEN/ONNNNNNNNNNNO/.WE..W...EEW'))
touch(994,'A stitched belt and blue trousers with winged pockets.',(4,6,'ZBBBBZZB/AAXXXARA/.BBEZZE/.ZBEEBE/.BBEEBE/.BEBMZE/BBEM.BBE/ZZO...ZZO'))
touch(1027,'A silver warrior with two blades and a turquoise belt clasp.',(6,9,'WWW/.W'))
touch(1074,'A turquoise pin and a trailing whip set off the brown cloak.',(6,7,'WNW/.W'))
touch(1137,'A rider with an empty collar brandishes a sword and torch on a galloping mount.',(0,8,'..J.J/..KKKJ/.KAKKJ/KKKKJJ/JJMMJJ/....J'),(6,5,'Y..Y/YRRY'))
(base/'art.json').write_text(json.dumps(art))
