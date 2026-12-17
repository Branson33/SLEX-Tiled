"""The court plates. Each line on the desk specifies a painted stencil with
a label, an origin, and the rows of cells to set. Dots leave the layer below.
The lettered layouts after the plates are individual sprite compositions in
roster order. Only the slate colour M erases a pixel.
"""
from pathlib import Path
import json,sys
D=Path(__file__).resolve().parent
from monster.paws import colors, Canvas
from pigment import ANSI
roster=list(map(json.loads,(D/'list.jsonl').read_text().splitlines()))
def tray(s):
 t={}
 for row in s.strip().splitlines():
  if not row:continue
  k,n,x,y,p=row.split()
  assert k not in t,k
  t[k]=(n.replace('_',' '),int(x),int(y),p)
 return t
# Head plates. Wear the jewel or hatband directly against the brow.
heads=tray("""
a swept_bangs 4 1 ...AA/.AJKJAA/AJKXJJJA/.JKJLLA/.ALALAL/.AJLLA/...AA
b boxed_beard 5 1 .AAA/AJKKJA/AJXJJA/JLALAL/ALKJKA/.JJKJ/.AJJA
c curled_moustache 4 2 ..AAAA/.AKJJJA/.ALXLLA/.ALALA/AJKLAJJ/.AAJA
d dark_bob 4 1 ...AAA/..ARRRA/.AQPRAA/.ARLLLA/.AALALA/.RAULA/ARA.AA
e sunlit_tresses 4 1 ..AAAAA/.AXHHKKA/.XHKKLLK/.XKLALAK/.XKLLLLJ/AHKJULJK/AXJA.AKJ/AJ...AJ
f flower_braid 4 0 .....HU/...AUUUH/..AXHKUJ/..KXLJJA/.AKLALA/.AJLLLA/..XKUA/...J..JK/.......J
g wire_glasses 5 1 .AAAA/.RQQRA/ARLLLA/ANARNA/.LLLKA/..JJA
h hood 4 1 ...AA/..AzxA/.AzxxyA/.AxAALA/.yABABA/.yALLA/AxyAAyyA
i silver_hair 4 1 ....A/..ANOAA/.ANOQQQA/AOQOLLQ/..QLALA/.AQLLL/.ARALA
j high_knot 5 0 ..AA/.ARPA/..Ax/.ARQRA/ARPRRA/ALALAL/.LLLA/..AA
k war_crown 4 0 .H..X..X/.KXXHXK/.AXWXKA/.ARJLLA/.AALXLA/.AXLKXA/..AJJA
l far_side_braid 3 1 ..AA.AAA/.JXJAJKKJ/.KAAKLLLK/JJ.AKALAL/K..AJLLL/J...AJLJ
m faceplate 4 1 ..AAA/.APzQRA/.QZPxPA/.RxAxAA/.AxAARA/..PAQA/..ARA
n windswept 3 1 .A.A.AA/.KAKXXKA/A.XKJLLLA/.AKJLALAL/...AJLLA/....AJAA
o hooded_eyes 4 1 ....A/..AxxA/.AzxyyA/.AxAARA/.yANANA/.yxAxyA/AxyyyRA
p pith_hat 3 1 ....AA/...OXKA/..OXOXKA/.JXXXXKJA/..ALALA/...LLLA/....AJ
q civil_cap 4 1 ...AAA/.AzxxxA/.AxAXAAA/.ARLLLA/.ALALAL/.AJLLA
r three_point_crown 4 0 .X..H..X/.HXWXHXK/.JKXXKJ/.AXJLLJA/.KJALALJ/AKJLLLJ/JJAYLAJ
s scarred_brow 5 2 .AAA/AKXXKA/AJLXLA/ALAYAL/.LXLJ/.AJJ
t high_silk_hat 4 0 ..AAAA/..ARQA/..ARRA/.AxxxxAA/..RALAL/..ALLL/...AJ
u bald_pate 5 2 .AAA/ALLLKA/ALXLKA/ALALAL/.LLLJ/.AJJ
v visor_helm 4 0 ....zA/..AxxYA/.AzQARA/.QZQQRA/ARAAAAAA/.xAYAYA/.RAxRA/..AAA
w wizard_point 3 0 ...AxxA/...zxA.y/..AzxxA/.AzxxyyA/AxxxxxyyA/..QALAL/..ONLQ/...OQ/...Q
x mask 5 1 .A.A/AxxxxA/AzyxxA/AANAHA/.RxyRA/..AA
y high_collar 4 1 ...AAA/..APQRA/.ARALLA/.ALALA/A.AJLLA.A/AxAAYAAxA/.yxAAxyA
z long_beard 4 1 ...AAA/..AQOQA/.AQLLLQ/.QLALAQ/.QOLLOQ/..NONQ/...OQ/...Q
A wood_ears 3 1 ...AAAA/..AFGGFA/.AFGLXLA/L.FLALAL.L/.XFGLLLFX/..FALAF
B swept_leaves 3 0 ..GX...A/..FG.AxA./...Gzxxy/A.xxLLLA.L/.LxLALALX/..yALLA/...AA
C court_ears 3 0 ....X/..HXKXH/..KXWXK/L.KLLLLKA.L/.XKLALALX/..AJLLXKA/...AJ.AXJA/.......K
D bandit_veil 3 1 ...AAAA.A/..Azxxxxy/L.AxLLA..L/.LALALALX/..Axxyy/...AxyyA
E pale_locks 3 1 ...AAAA/..AONQOA/L.OOLLLQ.L/.XQLALALX/..QALLLOA/.AQA.AOA/..Q...QOA
F black_feather 3 0 .A.....A/.P..AQA/.RPQOQAA/A.RQLLLQL/.LRLALAL/..RALLL/...AA
G pronged_helm 3 0 ..z...X..z/..xAzxA.x/..AxPxxyA/L.APQQPR.L/.LxANAALX/..PxxQyA/...APA
H flower_tuft 3 1 ....AAA/.AUHKKXXA/.IUKXLLKA/L.KLALAL.L/.XKULLJKX/..JA.AJKA
I circlet 4 1 ..AAA/.AOHXKA/.XJXWXX/.KJLALAL/AJAXLLJ/KKALLJK/J..AA.KJ
J ringlets 4 0 ..KA.AA/.XJJKXXA/.JXKJLLK/.KJXLALJ/.JALLLLK/KKJALAKJ/JA...AJK/.....KJ
K dark_spectacles 5 2 .AAA/ARPRRA/ALLLLA/APAAQA/.LLKA/.AYJ
L horned_mask 3 0 A.......A/L.A...A.L/.XAxxxAX/..XZxxK/..AyxxA/..ADAHA/..RxoRA/...AA
M iron_lens 4 0 ....B/....A/..AQZPA/.AQPRRA/.QPANWA/.RPAARA/..VPRR/..AAA
N flared_cowl 3 0 ....X/..AXHXKA/.AxzxxyyA/.xxAAyyyA/AzxAWAWxyA/xyAALLAyxA/yA..AA..y
O kingly_mitre 4 0 ...HX/..HXKX/.AxXHKA/.AzxxxA/.AALALA/.AQOLQ/...OOQ/....Q
P tied_scarf 3 1 ..A.AAA/.xxxzxxA/.yAxxxyy/y..JLALAL/...AJLLA/...AYLA
Q slim_beak 3 0 ...AAA/..AzxyA/..zxxyyA/.AxyAHAA/.yxAAMXKX/yAxyAy.K/.AyyyA
R red_rosette 4 0 ...A.A/D.AJJJJ/UHUKJLKA/YDJLALAL/.JKLXLJ/.JKAYAJ/JJ...AJJ/J.....A
S curling_vipers 3 0 .GFA..GFA/G..AFFA.GF/.GFGAFF..G/..FGLLLF/FGFADADA.F/G.AFLYLFF/.GAFAL.F
T writhing_feelers 4 0 ...AA/..AzxA/.AzxxyA/.xxyxyA/.yANANy/.AxzyyA/.xyxyxx/Ax.x.yAx/y..y...A
U boar_tusks 3 1 ...AAA/..AzzxA/.xxyxxxyA/..yADADx/..xLLKxy/..OxxyOA/...AA
V blue_goggles 4 1 ...AA/..AOPA/.AQPRRA/.BZABZA/.VLXAVA/..JLLJ/...AA
W broad_hat 2 1 .....AA/....Axxy/..AzxxyyA/AzxxxxxyxyA/...ALALAL/...AJLLJ/....AJA
X long_ears 3 0 ..RA...AR/..APRAAPA/..ARQQRA/.AQzyPRA/.AxAHARA/.yxLLYLA/..AAAA
Y bone_face 4 1 ..AAAA/.ANOQOA/.AOOOQA/.RAORAQ/.AOAAO/...OOQA/...AA
Z veiled_headdress 4 0 ...AAA/.AzxxxA/.xQzxzyA/AyyxxyyA/.xLALAy/.xyxyxyA/yxAyAAxy/Ay....Ay
0 bent_cap 3 1 ...AA/..zxxy/..x..xA/..AzxxyA/.AxxyxyyA/..JALALX/..ALXXL/...OQO
1 star_cap 4 0 ....AA/...Axzy/...zxA.H/..AxxA/.Axxxxy/.XXKXKX/.LALALX/..LLLJ
2 acorn_cap 3 1 ......G/....AXF/...AzxxA/..AxxxxyA/.XKKXKKKX/..JLALAL/..KLLXK
3 beard_and_cap 4 1 ...AzA/..AzxA/..AxxxA/.Axxxxxy/..LALALX/.QOLLQ/..ONQQ/...OQ
4 miner_lamp 3 1 ...AxxA/..Azxxyy/..xXHXXyA/.AyNNHyyy/..JALALX/...KLLJ/...AJJA
5 drooping_cap 3 1 ....AAA/..AzxxxA/.AxxAxxxy/..y.xxyyy/.H.AKALAL/....LLXK/...AJJA
6 crowned_knave 4 1 .....H/..X.XKX/.AxHXKX/.AxxxyA/.XALALX/.JLLXL/..KAAK
7 long_tassel 3 0 ......AA/.....xxyA/....xzy.y/...AxxxAH/..AxxxyA/..XKKXKK/..LALALX/...LLXL
8 copper_curls 3 1 ...AxA/..AzxxA/.AxxxxyA/..KXKXKK/.KKLALAL/.KJLLXK/JJ.ALA.J
9 moon_cone 4 0 ..zA/..xxA/..xyxA/.AzxxyA/.XHXKXX/.NALALA/..OLLQ/...Q
- empty_gorget 4 4 A.....A/PRAAAQP/.xRRRxy/..AAA
_ blindfold 5 2 .AAA/AzxxA/AxRxxA/.RRRRA/.yxxy/.AJJ
""".replace('xoR','xxR'))
# Each torso connects a neck near (7,6), belt at (7,10) and limbs.
coats=tray("""
a mail 3 6 .AAA..AAA/AQzPxxQzxA/.RxQxQxRA/..xPPxA.L/..AJXJA
b belted_tunic 3 6 ..AA.AA/.AzzxxyA/Axxzxxyxy/AL.xxyA.L/..AJXJA
c frock_coat 3 6 ..AA.AA/.zxyNxyxA/.xxANAyxA/.RyARxy.L/.LxzAxxy/..yA.Axy
d split_sleeves 2 6 ...AA..AA/..AxxzzxyA/.Axx.xxy.xy/Azx.yXxA..L/Ly..AXyy
e court_mantle 2 6 ..AA...AA/.AzXxXxxzA/.xyxHXxxyyA/AzxxKxxyxxy/xxAyxxxy.Ay/xA.yxXxyA..L/y.AxyA.xy
f padded_gilet 3 7 .AzxxxxA/.xAzzxyxA/Ax.xxxA.L/L.AXKXA
g raised_fist 1 5 .LL/.LA..AA.AA/.AxAzxxxzyA/..xx.xxyxxy/.....AyXy.L/.....AXJA
h open_jacket 3 6 AA.AA.AA../.zzzQzxyxy/.yxNQNxxA/.AAyQxy.L/LLAxAxyA
i tunic_and_sash 3 6 ..AA..AA/..xzxXZxA/.LxXHxxyxL/LL.Xxxy..A/..KKXJK
j stole 3 6 .A.AA.AA/AzZXxxXzxA/xxAxxxAyxA/Ax.XxyK.LL/.LAXxyKA
k armored_spaulders 2 6 .AAXA..AXA/.QzQxxxQPQA/AxxPzxxPyyR/AQAAxyxy.RA/.L.AAXJA..L
l low_bow 3 7 .AzzxxxA/AxxKXxyAxy/LL.yxyy.LL/..AXXKA
m smock 3 6 ..AA.AA/.NOOxOOOA/AQOxxxOxO/LL.OXxQ.L/..AOQOQA
n side_throw 1 6 .....AA.AA/.LxAzxzxxyA/.AxxxAxyxxL/.....KxxyL/.....AJA
o bent_elbow 3 6 ..AA.AA/.zzxzxxyA/Ax.xXxy.L/.LLxxxyAL/..AJXJA
p pilgrim_cape 2 6 ...AA..AA/..zxzxxyxxA/.AxxOxxy.LL/AxxAOXyy/xyx.QxyA/yA.AOQxy
q doublet 3 6 .AAA.AA/AzxxHxxz/xxAXxHxyx/L.Axxxy.L/.AKXKXA
r shawl 3 6 ..AA.AA/.AzxxzxyA/Axxxxyyyy/.yANxQA.xA/L.AOxQ...L
s flared_gown 3 6 .A.A..AA/AzLxLLxzA/L.AXzKx.A/.L.xxyA.L/..KXxXK
t twin_gauntlets 1 6 .PQA.AA..AA..PQ/..PxzxzxxyxxPP/.....Axxxy/.....xQxyA/.....AJXA
u bow_tie 3 6 ..AAA.AA/.AxDYDxxy/.AxANxyAXy/.RxNNxy.L/.LAxxxyA
v scale_armor 3 6 .QA.A..QA/AAxPzPxxQA/QxAzQxxy.P/L.RPPQA.PA/..AXXJA
w waistcoat 4 6 .AA.AAA/.xxOxxxy/AzxOOxyAR/LAXXXA.L/..xyy
x chain_harness 3 6 .AA...AA/AzLQxLLzA/LxAQxQL.LL/LL.xQxy.A/..KXKXK
y robed_chest 3 6 ..A...AA/.AZxzPxxy/..xxXxyA/Axxyxyyxy/LLAYYYy.L
z battle_scarf 2 6 .xxyA..AA/A..xxxxxyA/...PQAzxPxy/..LL.AxxP.L/....AXXX
A headless_armor 2 6 .AQA...AQA/.QZAxRxPxxA/AxPRPzQQyxR/.PAAPxxA.QA/LL.AKXKKA.L
B downstretched_cuffs 2 6 ...AA.AA/..xzxxzyx/..xAzxy.yA/.Ax.xxy.Ay/.x.AKXK..xy/LL........L
C tank_top 3 6 .AA.A.AA/ALLxzLxLL/LK.xxxA.L/.LLXxXA.LL/..KXKKK
D apron 3 6 .AA..AA/AzxOxxQxxA/.xAONOOAy/L.AOQOQ.L/..AOOQQ
E high_epaulettes 2 5 .XHXA...XHX/.zxAaaaaAxy/AxxXXxxXXxxA/.yQAzxxxAPy/..L.XxXy.L/....KXK
F crossing_arms 3 6 .AA...AA/AzxOxxQxy/AxLLxxyAA/.AxQxLLA/..Axxxy
G twin_punch 1 6 .LL..AA.AA/LLzxzxxyxyA.LL/.AxxAyzxxxyxLL/.....xxyy.AAA/.....AXKA
H high_fins 2 4 .z........z/.Zx......zx/.zxy....xz/..zxxyxxxy/...Axzxyy/....xXyA/....KXK
I wide_ribs 3 6 ..AAAAA/.zxxxzxy/.AZzxxxyA/.xzxxxxyy/..AyXXy
J coiled_cloak 3 6 ..AA.AA/..xzxyy/.Azxxxy/.yxxzAxy/AxxxXxyA/.yAxxA
K metal_shell 3 6 .AA..AAA/APQxQPzxA/.PxAzxQPP/.RAxBxxA/.APQRQxA
L folded_wings 2 5 A.........A/QPA......PQ/.QzxxAxxzQ/.APzxzxxPR/...Pxxxy/....AXX
M spherical_body 4 6 .AAAAA/Azzxxxy/zxxxxxyy/xxxzxxxy/.yxxyyy/..AXXA
N ribboned_crest 4 6 .AA.AA/.AzHxzy/.zxxxxyA/.yAxxxyxA/..AXJA.A
O tiny_bib 4 8 .Azxxxy/..xOXy/..AKJA
P tool_apron 3 6 .A...AAA/AxQNNNNxyA/yAANxBQA./P.AQQxQxL/L.AKXKA
Q sealed_suit 3 6 .AA.AAAA/ANQPLxxQA/.PxLxxyQR/..QXBQAA/..RPRPR
R tool_belt 2 6 ..AA...AA/.AQxzPxxQ/AQ..xxxQA/.L.AxzxxQ.L/..JXJKRKXJ
S ring_mail 3 7 .AAXXA./.xxQxQxyA/Ax.QPxy.A/L.AXXXA.L
T silk_blouse 4 6 ..A..A/.AONLQNA/AONLxQOO/L.Axxy.L/..AXJA
U one_shouldered 3 7 ..Azxyx/.AxxXxxy/LxAxxxy.L/..AJXJA
V tight_doublet 4 7 .AzxxzA/..Xxxyxy/Ax.xxx.L/L.AXKA
W soft_vest 3 6 ..AA.AA/.Jxzxzxy/JJ.xLxyxy/L.AXxKy.L/..AKXKA
X armored_cuirass 2 6 .AQA...QA/.ZPPxzzxPA/PR.APxQyQRA/L..AxPxA.Q/....AXKA.L
Y officer_buttons 3 6 .A.A..AA/AxxHzHxxy/.zxXxXy.L/LL.xxxx.L/..AxXxA
Z belly_mail 3 7 .AxxxQA/.QPzxxPQ/PLPxzxQAL/..JXKJA
""".replace('aaaa','AAAA'))
legs=tray("""
a guard_boots 4 11 .zxAxy/.yA..yA/.PA..RA/PRA..ARR
b folded_boots 4 11 .xxxxyA/AJ..JK./.J...AJ/KK...AJJ
c stride 3 11 ..zxxxyyA/.xxyA..RR/.QA...AQA/QQA
d knee_lift 4 11 .xxyAxxxA/.RA.AA.RRA/.QA/RQA
e high_heels 4 11 .KxxyyK/.A..A./.zA.xA/.AyyAyA
f divided_robe 3 11 ..AzxxyA/..zxyxxy/.AzxyyxxA/AXxXA.AXK
g wide_hem 2 11 ...AzxxyA/..AzxzxyyA/.AzxxyxxxyA/AXHXKXKXKXK
h coattails 3 11 ..AxAxyy/.AxR.RAy/AxJA.AJAy/.JJA.AJJ
i sash_skirt 4 11 .zxxxy/Axzxxyy/.LL.LA/.KA.AJK
j hiking_boots 3 11 ..xA.xyA/.xA..Axy/JJ...AJ/JKK..AJJ
k high_kick 4 9 ........xA/......xxAA/.AxxyxxA/..xA.A/..RA/.RRA
l side_kick 2 10 .xxA/.Axxxxxxy/.A....ARA/......AQ/......ARR
m march 4 11 .PxAAxyA/.AP..AR/..PA.AR/..RQAARRA
n stalking 3 11 ..xxxyyA/.xxA..yyA/.xA....AJ/JA....AJK
o block_heels 4 11 .xxAxy/.xA.Ax/.RA.AyA/ARR.R.Ay
p heel_kick 4 10 .......xxy/..xxxxyAAy/..xyA/.RA/.R.A
q leather_pants 4 11 .JJKAJ/AJK.AJ/KA..KJA/JJ..AA
r billowing_skirt 2 11 ....zxxxy/...zxZxxxy/..zzxxOxyyA/AxxONA.NQyxy
s ringed_tail 2 11 ....zxxy/...AzxxyyA/.AzxxA.Axxxy/AxxA.....Axy
t trailing_hem 3 11 ..AxzxyyA/..zxxAxyy/..XxA.Axyxy/AxYA...Axyyxx
u curly_tail 3 11 ..Azxxxy/..zxxyA..A/...zxxxy.x/....yxyxy
v rippling_veil 2 11 ...Azxyy/...zxxxxyyA./.zxxAxyy.xxxA/AyA..AyA....y
w flared_boots 4 11 .xxAxx/.J...J/AxA.AxA/Axy.Axyy
x tendrils 3 11 ..zxxxyy/.xAxxAAyA/Ax.yx.Axx/A..y...A.x
y shell_base 3 11 .AxxzxxxA/AxyyyAyyxA/.RPA.APR
z shackle 3 11 ..xxAxy/.ARxxxyA./.PA..PRRQ/RRA.AA...Q
A trousers 4 11 ..xAxy/.xx.Ay/.xA.Ay/AJA.AJJ
B baronial_train 2 11 ...AxXxyA/..AzxXxyyA/.AxxzXxxyxy/AXHXKXKXKXKXA
C clockwork_pistons 3 11 .PPPAPxQ/.QA...RA/.RRA.PR/RQP..AQQR
D swept_back_heel 3 11 ..AZxxy/AxyA.Ay/A.A..AR/.....ARRA
E ballet_shoes 3 11 ..Axxy/..LA.ALA/.X.....x/AJ....Ay
F dancing_sash 1 11 ....Azxxy/A..zxyAxy/.zxyA..yA/.AA...y
G loose_pants 3 11 .AzxAxxyA/.xxA.AxyA/..PA.AQ/...RRRRR
H low_boots 4 11 .xxxxy/.xA.Ay/KJJ.AJJA
I seated 2 11 .AzxAxyyxA/AxyxxxAxxyA/.AxxXKXxA
J three_toes 3 11 ..zxAxyy/.xz...xy/OKO..AOOO
K snake_coil 2 11 ....zxxxA/.XxxAxxxxyA/.AyyAA.xxyxy/AzxxxxxxxxyyA
L long_train 1 11 .....AzxxyA/....zxxxxy/..xzxxzxyy/AxxyyAxyyA
M treads 2 11 ..ARxQxRA/.PQPQPQPRQA/ARARARARARA/.QQQQQQQQQ
N lunge 3 11 ..zxxAAxyA/..xA....y/.PA.....AA/RRA
O finned_trail 2 11 ...AzxxxA/.WxzxyyAA/..zyAxyxyx/.Ay..yA..Axy
P skirted_knees 3 11 ..zxzxy/AxxxxxxxA/..L...L/.AA.AAA
Q backwards_leap 3 11 .AzxAxyy./.xA..Axxxy/.A.....AA/..A
R ghostly_folds 3 11 ..zxxyyA/.zAxxxxy/.x.yAyAxy/A..A.y
S perching_claws 2 11 ...xxAxyyA/.xxA..Ay.Ax/.Ay....y/..O...OO
T rounded_boots 4 11 .AxxyyA/..J.JJ/.KJ.AKK/AA..AA
U bubbles 3 11 ..AzxzyA/.z.xxxA.W/..xyA.z/.x..y..yA
V crossed_heels 4 11 .xxxyA/..L.LL/..AL./.JA.AJ
W serpentine 4 11 .zxxyA/.xyxA..yA/..xxxx.yA/...yxxxA
X smoke_wake 2 11 ...zzzxxA/A..zxAxyyy/.xxyy.Ax.Ay/.y....y
Y sparks 3 11 .W.xzxzxy/.A.xA.y..z/...y..A/..A
Z hover_gem 4 11 .zxxyyA/..xWy/...x
""")
# Arms, tools and luminous punctuation
props=tray("""
a axe 10 3 ...JA/.AQKAQ/.ZPJPQ/.A.J.A/..JK/..L/..J/.J/.J
b longbow 10 2 ..KA/..QJ/..Q.J/..Q..J/..Q..J/..Q..J/.LJ..J/..Q..J/..Q.J/..QJ/..K
c cane 10 7 ..XH/.LX.A/..K/..J/..J/..J/..J/.JJ
d dagger 10 6 .....N/....ZP/...PP/.LXP/..JK/.J
e lightning 10 1 ....H/...HN/..NH/..HHH/...H/..H/.WNW/..B/.L
f flame 10 4 ...D/..C.D/.CHCD/.NHHD/..CD/.LK
g rifle 8 4 .......A/......QA/.....QA/....QA/..APQA/.RQAL/JA.R
h halberd 11 1 ..N/..ZP/.APQA/.QRPA/..A/..J/..J/..J/.LJ/..J/..J/..J/..J/..J
i scepter 10 2 ...X/..XNX/..XWK/...K/...J/..XK/.LX/..J/..K
j poleblade 10 1 .....N/....NP/....QP/...PP/...J/..K/..J/.LJ/.J/.K/J/J
k iron_key 10 5 ...XH/..XMJ/..XX/.LJ/.XX/.J/.XK
l lute 7 5 .......X/......J/.....K/..KKXL/.AXHK/.JKAK/.AKXK/..JJ
m mace 10 3 ...Q/..ZQQ/.QXPPQ/..PPR/..AJ/.LK/.J
n cutlass 10 3 .....Z/.....P/....QP/...QP/..PQ/.LXX/.KAA
o orb 10 4 ..BBB/.BZNWB/.BWWVB/..VVB/.LLA
p flask 11 5 ...X/..ZP/..VP/.ZGGV/LVFGV/.VVV
q book 10 6 .J...J/.OOJOQ/.ONJOQ/.OQJOQ/LLKJKK
r crook 10 2 ..XXX/.HX..K/.K...J/...KJ/...J/..K/.LJ/..J/.J/.J/.J/J/J
s broadsword 10 1 ...N/..NZP/..ZQP/..ZQP/..ZQP/..QPR/.XHXKX/..LJ/..AJ/..X
t torch 10 2 ..D/.CD.D/.CHCD/.NHHD/.DCD/..KK/.LJ/..J/..A
u blaster 10 6 ....D/..APPP/.PQRRR/.LA.R/.A
v laurel 10 3 ....G/.G.GF/.FGF/...GFF/..FF/.LF/.F
w wand 10 2 ....Z/..ZNNZ/....Z/...A/...K/..J/.LJ/.J
x cross 10 2 ...H/...X/.HXNXK/...X/...K/..LK/.L.J/...J/...J/...J/...J/...J
y shield 10 6 ..XH/.XzzxX/AXxxyK/.KxXxJ/.KxyyJ/..KxJ/...J
z rapier 10 2 .....N/....Z/....P/...P/...P/.XQX/.LK/.J
A blue_aura 0 2 ....B/..BZ/..Z/.B/.B/.VW/.VB/.W/..B/...W
B back_banner 0 1 .xxzx/.zyyJ/.xxyJ/.y.yJ/....K/....J/....J/....J/....J/....J/....J/....J
C counting_coins 11 4 ..XH/..KX/.X/..XH/..KX/L
D twin_knife 0 5 N/PP/.PQ...AA....QP/..KX..AA...XP/...X.......LX
E frozen_shards 10 2 ...Z/.Z.W.B/.BNWZB/..ZZB/...B/..VB/.L
F folding_fan 10 5 ..H.XH/.XXHXK/.KXXJ/LLKJ
G guitar 7 4 .......K/......J/.....Z/....PA/..AQL/.DxPA/.xZyA/.AYA
H parcel 10 7 ..XJX/.JXJJ/.ZxXxA/.xxXxA/LyxXyA/.AAJA
I arc_blade 10 3 ....B/....N/...BN/...N/..BN/.LN/.A/A
J plant 11 4 ...G/..GF/..F.G/G.FGF/.FF/LF
K brass_knuckles 10 7 ..XHX/.LLLK/.AKKA
L lantern 10 7 ..AA/.LJ.K/..J.K/.AQQQA/.KHHXJ/.KXHXJ/.AJJJA
M meteor_spear 0 1 ..z/.xZx/.zNy/..X/..Q/..P/..P/.LL/..Q/..P/..P/..P/..Q/..Q
N necklace 10 6 ....X/.L.X.X/.K.X.K/..X..X/..X.K/...X/...I
O golden_halo 3 0 ..XXHHXX/.X......X/X........X
P pistol 11 7 .AQPP/.QRAA/LLA/.A
Q quill 10 4 ....N/..ONO/..OQ/..Q/.L
R scythe 9 1 ..AXX/.PQZNA/P...AJ/.....J/.....J/....K/....J/..LJ/...J/...K/..J/..J/.J/.J
S shadow_trail 0 2 ..A/...RA/.R.R/R...A/A/..R/.A/R/A
T wrench 10 2 ..Q..Q/..P.QP/..QPPA/...PA/...R/..P/.LR/.P/R
U golden_staff 1 2 ..XH/.XWKX/..HX/..K/..J/..K/.LL/..J/..K/..J/..K/..J/..K
V mirror 10 3 ..XXK/.XZNZX/.XZWZK/.XZZPK/..XKK/.LK/..J
W wing_feathers 0 2 N..............N/ZO............OZ/ZQO..........OQZ/.ZQO........OQZ/..NPO......OPN/..ZQ........QZ/.N............N
X thunderbolt 0 1 ..H/..H/.H/HHHH/..H/.H/.H/H
Y buckler 0 6 ..XK/.XzxyK/.zXXxA/.xXxyA/.AXyJ/..AA
Z shooting_star 11 1 ..Z/.ZNZ/..Z/..B/...B/....W
0 satchel 0 8 ...KK/..JLK/.XHKKJ/JXAKKJ/JKXKJA/.AAAA
1 black_wings 0 2 A..............A/AY............YA/.AxA........AxA/.AyyA......AyyA/.xyA........Ayx/A..A........A..A
2 small_sparks 1 3 .z/..A........z/z............x/...........z
3 sea_foam 1 10 .Z..........Z/B..W.......W/..B.........B/.WBW......WBWZ/ZB.........BB
4 bubbling_mist 0 4 ..z/.............z/..A..........zy/.z..........y/..............z/z..............y/.y
5 petals 0 1 ...U/...I........U/..U..........I/..............U/.I...........U/..U
6 sound_rings 11 4 ...x/..x.x/...x.x/.x.x.x/..x.x/...x
7 seal 4 7 .XK/..XX/.XLK/.J
8 hammer 10 3 ...AA/..QQPP/.QPPR/.ARRA/..J/.KJ/.J
9 amethyst 1 4 ..I/.UTI/.STT/..S/..L
- open_palm 10 7 ...L.L/.LXLK/.AA
_ flickering_dust 1 7 .z..../...........x/..y...........z/.z/............y
""")
extra=tray("""
a high_plume 7 0 .DDCCC/..DD..D/...Y...Y
b pack 0 6 ..JJK/.KXXK/.KXK/.JJK/.JK/.AJ
c cape 0 7 ....zx/....xy/...xxA/..Ayxy/..yxA/.xyyA/xxA
d left_knife 0 5 .Z/.P/.Q/.QA/JXKL/..J
e left_hand_light 0 4 ...B/..BNB/..W/..A
f sparks 0 1 ..H........H/.NHN......HNH/..H........H
g mist 1 11 .Z/..........W/..W........WZ/WW....B......B
h sprig 2 1 G.G/FG/.F
i emerald_eye 5 4 .W.W
j jewels 1 5 .X/..H/...K/.X
k kites 1 0 .H..........B/...X.........W
l forked_tail 0 9 .x/xx/..xA/..xA./..yxxy
m left_bat_wing 0 1 ..A/.xyA/.xzxA/AxyyxA/Ay.Ay/A
n rune 0 2 .GG/.F.G/.GF/.F/.G
o left_orb 0 5 .BBB/BNZWB/BWWVB/.VVV/..L
p feather 2 0 Z/NQ/.Q/.P
q pennant 11 0 .xzzz/.xyxy/.x..y/.K/.J/.K/.J
r scabbard 0 10 ...JJ/..KA/.JR/JA
s streamers 0 5 .I..U/UIUU/I...I
t hammer 0 3 ..RA/PPQQ/PQPR/.AR/..J/..K
u moon 0 1 ..H/.X/.X/..XX
v veil 1 2 .S/...T/.SI/..S/.T/..T/T
w second_wing 10 2 ....A/...xyA/..xzxA/.xyxyA/..Ay.A
x poison 0 10 ..G/.GGF/..F/G..G
y blue_sash 5 8 ...B/..W/.B
z loose_locks 2 2 ..J/.XJ/..J/..K/.K/.J
0 tiny_crown 5 0 X..H..X/XXHXHXK/.XWKXK
1 blind_wrap 5 5 AyyyyA
2 little_cap 4 0 ...xA/..xxxA/.AzxxyA/xxxxyyyA
3 raised_ear 2 3 L/.LX/..L
4 floating_glow 11 2 .T/..W./.I..T/..U
5 banner_tail 0 10 K.K/.K/.J/...J
6 sand 1 12 .X.A........K/X..........K.K
7 scattered_droplets 10 0 ..B.Z/.W/....Z
8 dark_fog 0 11 .A.R/..R.A/.R.R
9 moon_pin 10 1 .H/..XH
""")
extra.update({k:props[k] for k in "WYAMBUDSX"})
rare=tray("""
a knotted_cap 3 1 ....xzA/...zxxyx/..AxxxyA/.AXXXXKX/..AAxxAA/...xxyy
b tall_blind_hood 4 0 ...A/..AzA/..zxxA/.Axxxxy/.xRRRRy/.Axxxyy/..Ayyy
c sealed_cone 4 1 .zxxA/.AxyyA/..xxyy/.Azxxxy/.XKXKXX/..AAA
d side_point 2 1 ...xxzy/..xy..xA/.x.Azxxxy/..Axxxyyy/....AA
e empty_miner_helm 4 3 ..XH../.PQQPR/.QPNNxP/AXXXKKXA
f plated_mask 4 1 ...AA/..AOPA/.AXQxxA/.QPARAx/AxxxxxXA/.ARAARA
g wool_cap 4 2 ..AAA/.Azxxxy/.zxxxxy/..OXOX/..ALLL/..LALAL/...AJ
h long_beard 3 1 .....X/...APQQA/..PzQzQPA/.AQPPZPQRA/..JALALJ/..KXLLKK/..KJXJKJ/...JXK
i bundled_beard 3 1 ...AxA/..QXQXQA/.AxxPHxyA/..JALALX/.XJKLKJKJ/..XKJKJ/...JXKJ
j forked_beard 3 2 ...AZPA/..QPPZPA/.APQQPQQA/..NALALN/..NQJLON/.NOAJAQO/.OA...ON
k rat_muzzle 3 1 .AR....RA/.APRAARP/..RPxxRA/..AQRxPA/.QxAHxQ/..AxxULU/.Q.AOLA
l nicked_ear 4 1 .RA..QR/..PQAPQ/.AzxxRA/.xyAHRP/.AQxxxRQU/...AOOA
m wolf_mane 3 0 .A.....A/.QA..A.Q/.PQRAAPR/.APxxPAQ/.yAYxAHA/AxQxxxPPA/.yzxQRRA/..AyOAA
n bear_muzzle 3 1 .JJ....JJ/.KJKJKKJK/..JXXKKJ/.AJAHKAKJ/..KLLAJLJ/..JOLKOA/...AJJA
o broad_horns 2 0 O..........O/Q..........Q/.OKA....AKO/.AJOxxyOJ/..AxxzxxA/..AxDxxDA/...QOLLQ/....JAAJ
p demon_ears 3 0 ..x....x/..AxxxxA/.AzxAAxxA/..xzxxyyA/x.xAHAHyy/.xxLLKyxy/..yOAYOy
q hoodless_blindfold 4 2 ..AAA/.AKKKJA/.LJLLKA/.ARARRA/..ALLA/..AJ
r closed_helm 4 0 ....P/..PQPQA/.QZxPPQR/.PQxxxRA/.ARARARA/..RxyyA/...AA
s tufted_hair 3 1 ...A..A/..ARRPRA/..AQPxRxA/.APxLLKA/..JLALAL/...JLLL
t fish_gills 3 1 ...AZPA/.zxxPzxxA/.yxAHAyzy/..PxxWPyx/..VQxxAQy/...AA
u winged_hat 3 0 .Z......Z/.NQ.AA.QN/.APQZPQPRA/..QPxxyQ/..ALALAL/..QLLLO/...AJJ
v bottle_gourd 4 1 ....x/..XKF/..KxxA/.zzzxxA/AxxAyAy/.yxxxxyy/..AyAy
w second_head 4 2 ..AAA/.AzxxxA/.ALALAL/..JLLJ/..AKJ
x serpent_hair 3 0 .AA.GA.AA/GA.AFA..F/.FAGFFAFG/GGALLLFG/..LADAD/GFFAAYG/.F.AA.F
y crown_of_fire 4 0 H..C..H/CD.H.CD/.CHNHX/.XKXXK/.JALALL/.AXLLJ/..JXA
z insect_lenses 4 1 .A....A/..ARPA/.APQRRA/.AZWABW/.ARAPRA/..AQAA
""")
desk={}
def lay(start,s,cap=heads):
 for i,label in enumerate(s.split(),start):
  if label=='*':continue
  assert i not in desk,i
  head=cap
  if label[0]==':':head,label=rare,label[1:]
  h,c,l,p,*a=label
  desk[i]=(label,[(coats[c],legs[l],head[h],props[p],*[extra[k] for k in a])][0])
def paint(i,n,x,y,p):
 assert i not in desk,i
 desk[i]=('@',[(n,x,y,p)])
def save():
 out={}
 for i,(label,parts) in sorted(desk.items()):
  m=roster[i]
  base,shade,light,accent=colors(m)
  indexes=str.maketrans('xyzut',base+shade+light+accent+ANSI[m['color']])
  sheet=Canvas()
  for n,x,y,p in parts:sheet.stamp(x,y,p.translate(indexes))
  note=', '.join(q[0] for q in parts)
  note=note[0].upper()+note[1:]+'.'
  out[m['key']]=[sheet.tile(),note]
 (D/'art.json').write_text(json.dumps(out))
 print(len(out))
 if len(sys.argv)>1:
  from PIL import Image
  from pigment import HEX
  start,end,scale=map(int,sys.argv[1:])
  img=Image.new('RGB',(16*17,17*((end-start+16)//16)))
  for i in range(start,end+1):
   if i not in desk:continue
   for j,ch in enumerate(out[roster[i]['key']][0]):
    img.putpixel(((i-start)%16*17+j%16,(i-start)//16*17+j//16),tuple(bytes.fromhex(HEX[ord(ch)-65])))
  img.resize((img.width*scale,img.height*scale),Image.Resampling.NEAREST).save(D/'proof.png')
props.update(tray("""
! stable_broom 10 1 .....J/....K/....J/....J/...K/...J/...J/..K/.LJ/..J/.XKX/.OXXK/OXOXK/OXOXOK
@ baseball_bat 10 3 ....KX/....KK/...KX/...JK/..J/.LJ/.J
# paint_brush 10 1 ....I/...DU/...ZO/...O/...P/..J/..J/.LJ/.K/J
= bullwhip 9 6 ...JKK/...J..J/..LJ..J/.....J/...KK/...J/...J.A/....J
% trident 10 1 ...Z/.P.Z.P/.Q.P.P/..QQQ/...R/...K/...J/..LJ/...J/...K/...J/...J/...J/...J
& straight_razor 10 5 ....PQ/....NZ/...ZP/..ZQ/.Lj/.AA
""".replace('Lj','LJ')))
extra.update(tray("""
! coin_purse 0 9 ...X/..KJ/.XXHK/.XKXK/.AKJ
$ tiny_puppet 0 5 .AA/.LAL/..L/.QZQ/..Q/.A.A
% garden_path 1 11 .G.../..F........F.G/G.FG....GF.GGF/.FF......FF..F
@ halo 3 0 ...XHXX/..K....H/.X......K/K........K
* pair_of_eyes 2 6 .A.../NBN..../.A..../.../
"""))
# Delve, 0–95
lay(0,"0lkF 8fpp 1Vdhf 4ZlJg 5Soc 2Zk- 6SiU 3Zmsf 7ljI MKTTe")
lay(10,"6ZHy 2Vdb * 4QYPv 0KXue 5kndm 3GdK 4SHi3 6ZBg0 0phtb")
paint(12,'Windblown white trousers and a fluttering pink belt',1,2,'..........U/..AJJXXJJAKA/.AxzxOOxxy..U/.OxxOQxxxA...I/.ONxxQxNxA/.QOxxAQxxQ/.OxxA..OxOQ/.xxQA...OxxQA/.NxA.....QOxQ/AxxA......AQQA/.U.........I')
lay(20,"5HUW 7IM4 2OX_ 8fgG 9hAt 0SlK 1NU3 8gDW 4MK4 3Qj8")
lay(30,"4NW6 :aMR4 5fDZ 0LZWs 3vyRh 2JH3 -JX_ 1tQWp 8Vw0 7HU3b")
lay(40,"6IYBa 4ZcD -OHd 3MY3 -gvJ :bNs4 :cOS_ 8JSjl 2TVW 0JZ4")
lay(50,"-AgR 9ppwu 5NU2 0UQ3 1qmw 3Vu2 2JsJ 4HWW 5faG 8LZ_")
lay(60,"0Rrt -IH4 7Tsr 4OTQ 5IX3 :aOZ2 :bJEe :cSgJ :aOTk 2sPW")
lay(70,"-Bti 1gXb -GmK :apL8 0xQWh -Hy_ 8NZ4 :cMW4 5IUK 2OY4")
lay(80,"4SmT 3VJ- 9jRx 0lZC -ZHQ 1OY2 :bIs3 7Gl6 5NOA 3fcnb")
lay(90,"-US2 8gPi 7GYW 2IuJ :cpBx 0kOO3")
# Ambarannon to the elven and humanoid courts
lay(96,"maahq gwj6 coAC dTFSi")
lay(100,"fciQ qYjP hpfR vvas Dyrw wjgo Abbv aDzk Aicb BnDW")
lay(110,"DznD :fchAf Afn8 BogJ HtAd Ebcb PohP Apwr GXmY Dflk")
lay(120,"Bhhd HlNZ :obxc jzlz qbdnd Epbj EfDwf Fabz mklY EGnA")
lay(130,"DacI Fzdd BjQZ msByh vEmB AlHT EqgU Cjrxe Dhkh Ewwb")
lay(140,"xuhcr aGdK uold bFM- Gktja MHyeb THUE OyrR CEmot Ckhsq")
lay(150,"CeBi9 DclD vXwyc jQGzc EegI FcnP domDn VCap uwHe :uXas")
lay(160,"mQkId HsEN * fzyCm MAcwe JTPF Rxhk nCj8 Vbkd4 CjBo")
lay(170,"HpfR3 :sbjHb Dgch EyoUb Byfv CrgZk Csrfk CjF9a RsFW lVkn")
lay(180,"tYhF qRDg :rQau Dywrc NyBA mkkja dTop fhlC Zstwv esVV")
lay(190,"dtE- jnQ6 iYAu MEBi0 TLUO0 HdNb7 nwmo sGna LkfR :pLk1g")
paint(162,'Bubbling lime puddle spiked with a pair of steel blades',0,2,'....G/........zx....N/.N....xzxx...NP/.ZP..xzzxxx.ZP/..QP.xzxxxxQP/..XZxzxAxAxxX/G..xxzxxyxxxxA/..GxxxyxyyxxxyA/.xzxxyxxyyxxxxy/.AxxxyyyxxxyxxA/..yxxxA.AyyA..x')
paint(213,'A cracked skull surfaces in a foaming ooze between crossed blades',0,1,'.......AY/..G...AOOQA/.....ANOQOQ/..P..AROAOO...Z/..ZP.OROOAR..QP/.G.QP.OAAO..QP/.AxzXxOOOxxPXK/..xzxAXxxxxyAx/..zxyxxyyyxyxA/.xzxyyAyyyxxyy/xxzyA..AxxxxxA/.Ax.x....AyxyxA/y..x......y.A.x')
lay(200,"Zwmn GvcRp CEBif ibjn aJc9 tnkfl Fkvh :ttO3 kyfx BddI")
lay(210,"Jooh Gakcq mXlud * PBgD :yEmsp lzoCm eBPWf fGkKw RseAm")
lay(220,"dTDW7 exml cEce gymp JdV& qkkna vamz CtiRfk mXcg *")
paint(229,'Timbered trading stall under a pink striped awning with a shopkeeper and scale',0,0,'...AJJKKKJ/..AJxxHXxxJ/..KKKKKKKKKK/..NzxNxzNxxNx/.ONxxNxxNxxNOx/.QxyyQyyQyyQyx/..K.AAARR...K/..K..RLLA.XHK/..K.AALAL.X.K/..K..ALLA.OQK/.JKXKxxzxKXXKJ/.KJJJJJJJJJJJK/.KXXJXHJXXJJJK/.KXXJXHJXXJJJK/.AJJJJJJJJJJJA')
lay(230,"guhC nNan bPji ZdpW Hjjx zeyeh aDzj ugkm IHRW4 RyPp")
lay(240,"fVEF KFjc Jlpc :tHKW3 Gthsd CaFBq CsrUq CkfIf AVDbb :pEAWo")
lay(250,"LkD1b wrrWn rvFEw Hqmt4 :raNT qanP dBogm fglEw oWcz tqhzp")
lay(260,"EamIf GEAe vdfIc zJj3 Pbjbr :zrnZ bEmp TIoe1 maQgq LleRf")
lay(270,"WpA7 qYdI jxKn cYmg :yhko OyLfg FaRD :uXgna tczD dGld")
lay(280,"gcAq IJvwm icmq :phnsc lccjW aqTK bwh- uNjf ZjIou OepW")
lay(290,"zjvxw SxK3m wyReo kEBiUj opOr3 pYjmb sDa8 :fGdfk gubV bXwh")
lay(300,"fGkoq NtROe Hsgou iwBj cqbzp ogdk :svke doEF khjpx UJAn")
lay(310,"qGc@ :sbdG FSb6 hkfgb jpjT LEnfe lBkEw guac oQjmq armp")
lay(320,"aYhQ Qegth bshV dDap zpfJh sXas qhkSb hmck WwNP abzm")
lay(330,"xHdA AWhp Dpjz EpIB@ HidN CtgQ BjmZ CsFW tdhFu :yyrf")
lay(340,"gPQTB :hvja VQNu ldT! aiwr qcfq gRjT esg7o ibEQ wxAo$")
lay(350,"acAp zmgpu RTEF kbJqb dVeb rjLZu jfFx Rpjwi eTgA dhoC")
lay(360,"bnam KMj4 gGd6b :sCcG VDjpx auj- bhbJ reBFa prH0b sBNT")
lay(370,"aWjL ngl6 qXan jPbq wjEEm kkas@ :iEh8 :ypti vmNzY irro")
lay(380,"ugkO uHIoA LArt kpxAU Ojgxw vklIY cwhnY hdpZt :iqdn VPod3")
lay(390,"vymb3 gmcqg osck :paDDm jEfn kqpz fTFW$ gJEP ziGk :hnTa")
lay(400,"jWcd :saiT sQdK gmdp iuGq cDCk zpfqj ohnS qYbP mtDW")
lay(410,":fJd4 fVHS cuAY dTgQ MdaT pRjw CpfUi jgnz kyzk iDh#")
lay(420,"lFo- pcz= ZyrV gFjQb zrtUp aPi5 Wpcx :okfy0 eylN jGd-")
lay(430,"afDHb ZsrJh cEmh rsLi@ Yuhc :upDI OjB9 :ogN8l :uvds xrNE")
lay(440,"aJspx dglK nFNId sgcY KPdg xJX6e gPpC iHUOu jzAD LlKI!")
lay(450,"mEkWe Fvzj NhcR :tbfD zRNgc :rQwp4 tGd6 JsFV ldNk :zyrpc")
lay(460,"wht%g EWnS Rtp9m lzzDmw esEWv fkooW rTelw dmDEm cib= ibG=4")
lay(470,"ntct oWk0 PZNg KFn8 YpfAw agc33 ZCRW4 zXIg gcxt4 qzok")
lay(480,"UXKa Fznh wgbt6 lChMB wphqb Nvajx Bpcbx ucD= dsk=4 HGo-")
lay(490,"vXDMY Jgl= TjRep xyhDx jvnnb aoh- eyP- nTpb6 JTk6B :pGk1")
lay(500,"YigG vltSg tqHC! MKey4 fzRT RGlxd NxRi8 qekP yfldX eTVA")
lay(510,"ngkA Pocnx Ffdwe wHdW4 axtf$ KXcud fGPfm sNn= JPc= gmn4")
lay(520,"DEGi oHRRm VpluW nRNTb qmAQ wnh! Kff= IBr=m hhCdm :sdQow")
lay(530,"ani0 CetOe qEchd")
lay(533,"bOZ_ lNQW FBcA uHU37 rNB2 -ArB :qOH3")
lay(540,"vDq8 aVC- cRjK LkAYv :mHW4 eLD3 mKa2 -HZ4 -Iut -bKM")
lay(550,"BtuW3 :fVC4 uNZ_ :qgqW :yMU3 :bHD3 :rJu2 fmaL evjB :gOHz")
lay(560,"zMZ4 :gOW3 JfnXe -sVv bVu2 dOI4 :jJW2 :zLZW VWd= :qIY_")
lay(570,"IrtW :sOHk :mMK4 :vLrW moaA :bbghf igD3 aYc8 bDx3A qVw=")
lay(580,"gJv4 pnNH ZiKK :hOu2 aKj2 jXSa :pTWh bTjv eNO3 oKj3")
lay(590,"nOZ2 OJxr7 fYAq UgJK :mbS3 nhgk jNW3 -AvE UOZ4 -Sl8")
lay(600,"-OZ_ qknTh")
# Former tunnels
lay(602,"dDHP sCNA aknM afHk :kWdjl :lGo-l xgks Lpca")
lay(610,":kquF0 :lkayY :kBnN! :sXket :hZmf0 Wtqm oJRS :gqPC TbcWo :mwJdr")
lay(620,":mGnB :wGh-$ Pxkh :nxaK :nkja0 lQdg LcasW :mSJ8 jvan :vMzm")
lay(630,":oCCa :oXm8 TYRW Ulj= :hZfy :iSCa kvbz :jSoI fLRZ4 :pbi=")
lay(640,":tOI3@ QLJW zndWA TeeAm Ubkz :jZQa :sVHdz aFok uUv7x :oCwF")
lay(650,"pDHJ :hErA :qIW4 :gVGx :lUqk :uMY3 fGKb bSlN :zNZ4 :oKd2")
lay(660,"-OW3W aOIA -bAd4 :nIU_ :vLDW :pHUW :gOZJ PczC lHsN -gBh")
lay(670,":nMK4 :vOQW -zWB :jNZA :sBtn Mmp8 fOZ5 sXjQ :mOTW -KLA")
lay(680,":rVJ3 :tLW33 cFi8 -JH4 :bIU2 :fKZ2 :tLQ3 :kMy4 :hRhf :qOT_")
lay(690,":mLKWg :cOZ3 :mOJ4 :jRJh uIhA -KRA ZLDWg :sPcQ :bUs- sOZ0")
lay(700,":nVJ3 eCNOg :uDWW3 zOZQ -Hh33 :kGGK -JY4 :zUgW :oIml :cIZ2")
lay(710,":mEs6 -Kl4 :tHj3 :lzN% :nqH5 :rlJd :gJZ4 :iFNkB :tOU3 :qOZW")
lay(720,"bJnN :vEOW3 :jjx37 lJY5 dVTp :hXQW :pIb2 :bLV3")
scales=tray("""
a pointed_ears 3 2 A....A...A/Ax.zxxyxyA/.AxzxxyAA/..AyNxAH/..yzzxxxAA/...yOOyA
b jaw_horns 3 1 .A...AA/AxyAzxxy/..xxxAxx/..yzyHxy/..AxyxxxyA/...xOOAO/....AAA
c crest 3 0 ...C.CD/...DCD.C/..AxxxxyA/.Azzxxxy/..AxANA/..AxxxxxxA/...yOAAO
d whiskers 3 2 .A......A/.yx.zxyxy/..zxzxxyA/.yyANAHxy/A.zxxxA.xy/.AAyOOA
e pearl 3 1 ....AA.H/.A.AxxxX/..xxzzzxy/..xANxAH/...yxxxxA/..yxOOAA/.y..AA
f ribbon 3 1 .U.AA../UUUAxxxA..A/.UAzxxxxyA/..xAHxyH/..zyxxxyA/..AxOOAA
g tied_crest 3 0 .A.A/..zxxA/..AxXKxy/.xzxzxxy/..AyAxNA/..yxxyxxxA/...AOOA
h blue_comb 4 1 .W..W/.BVWVW/.Azxxxy/.xzyxxA/xAAHAHx/..xxxyK/..AOAA
i wild_jaw 3 2 ..A...AA/AxxzxxyyA/.xyyANAx/..zxxxxzxA/..OAYAOO/...yxxA
j horn_circlet 3 1 X...X..H/.KXHXXXK/.xzzzxxxA/..yxAHxy/..xxxyyyA/...AAA
k king_crown 3 0 ..X..H..X/..HXWXHXK/A.XXXKKXA/.xxzxxxx/..AxHNxA/..AzxxxxyA/..xJOAOJJ/...JJKJ
l queen_tiara 3 0 .....N/..X.WXW.X/..KXXHXK.A/A.xxzzxxA/.yxANxAN/...xyxxxy/..J.AOOA
m blind_crest 4 1 .A.z..z/.xzyxx/.zxzxxy/.yxxxA/..yxyyx/..AOAO
n shadow_cowl 3 1 ...Axxx/..Azzxxy/.AxxxyyyA/..ARRRRA/...AxyyxyA/...AOAOA
o plated_brow 4 2 ..AAA/.AQPPPA/.PZPxPQA/.xAAAAA/..xxxxxA/..OAxOA
p crooked_snout 3 2 ..AzA/.xxxxyA.A/..zyyxxx/..AyAHxA/..AxxxxxA/..yAOAOAA
q flat_dish 3 1 .AWZZZWA/GGGFFGFGG/.FAGGGAF/.AANFANA/..XKXKKA/..AGAFA
r twin_pom 3 0 .....D/.....Y/..A.J..A/.NQONNNQ/..NANAN/..NOAON/...OQA
- severed_frill 3 4 .A......A/.xA....xx/..yAxxxy/..AxxxA
""")
def scale(i,s):lay(i,s,scales)
scale(728,'jZQrU bblsh')
scale(730,'fokFm ahpdl cOTJ dVH6 pgkr gcP= eTob fVce dTipb kZHS')
scale(740,'lsPi qCk3 flv= aVrH hWlE bXmz cVJa iGJm dcf9 rMf2')
scale(750,'gCSc mOQW fNOA nNH6 -VHd -qj! jgf9 cbNH ncs3 eCW2')
scale(760,'iWKn dLDW pbck aVHl cBk6 -Jgr gZsg -ktR acG8A dVHy')
scale(770,'eFja mOH4 iMX2 fDQ3W aHUW gpNk hUpJ eJZ4 kvGz -lJK')
scale(780,'pSR3 cOT4 nLVW fOY2 oUHd jZJWa eLW4 pkhE bQdW aOZ4')
scale(790,'fVkn cOHc -Ou4 dlw3 hOZ3 joNt3 gIUE iVs8 aLKW mJu4')
scale(800,'oOH2 -OZW bQq%g -Jj2 aOJ3 epfA pOHz jJS3 cMs4 inP8')
scale(810,'aJuq gEm3b -OVG oPkR hdu6 aOZ2 kWKB fTt7g dOSd -OH_')
scale(820,'bGa8 cOW2 fLYW')
moss=tray("""
a clover_buckle 3 1 ...xxxxy/...xzxxy/..AKXHKKA/.xyxyxxxyy/..KALALX/...KLXK/...JKJA
b felt_hat 3 1 ..AxxxA/..zxxxA/..XXKXK/.AxxxxxxyA/..LALAL/...LKLL/...JKJ
c pine_bowler 3 1 .....G/...AxGFG/..Axzxxxy/.ZKXKXXKA/.AxxxxyyyA/..JALALA/...KXLK
d tilted_hat 3 0 ...AAAA/...AzxxA/...Axzxy/..xXKKXKA/.xxxyxxxxy/..KALALJ/..JLLXJ/..JA.AJ
e gilt_ribbon 3 1 ...xzxyy/...zxxxy/..KXHXKKA/.AxxxxyxxA/..XJALAL/..JXLLJ/JJ.AA.J
f wide_brim 2 2 ...AxxxA/..AzxxxyA/..AKXHXKA/AxxyxxxyxxyA/...ALALAL/....KXK
g royal_bowler 3 0 ..H..X..H/..XXHXHXK/..xzxxxy/..XKKHXK/.AxxxxyxyA/..JALALA/..KKLXK/...KJJ
h pulled_brim 3 1 ..AxxxA/..Azxxy/..KXWXK/.xxxxyxxxA/..AyxyyA/..KLLL/...XKJ
i veiled_cap 3 1 ...AxA/.zxxxxyA/.AxXKKKA/AxxxyxxyxyA/...AAARA/...JXXJ
j bowler_rim 3 3 ..AzxxxA/.AxxxxyyA/.KXHHXKKA/AxxxxyxyyyA/..AAAAA
k little_hat 4 3 ..zxxx/.Axxyy/..KKXK/.xxxxyy/..LALAL/...LLL
l braided_band 3 2 ..zxzxy/..AXKXK/.AxyxxxyA/.XKLALAL/.KJLLXJ/JJ...KJ
- empty_ruffle 3 5 ..A....A/.OQAAAQQ/..QOQO
""")
paint(825,'Charcoal garment tied with gold bows, drifting on a spiral of sparks',1,2,'..N......Z/.X.......Z../AK....Z...XKX/.HXKKHXKKXJA/A..AxxxRA..XA/....AxyyA...J/.N...QRA/.Z...AR/......A....N/.....A....Z/........N/..Z....Z')
def clover(i,s):lay(i,s,moss)
clover(823,'cVjC lCk3 * dJoW gZHC! kOZ9 eSl7')
clover(830,'bZJm aWjg dScgW eTo9 lDiI kUdC aFh0')
clover(837,'iIh2 gWur -JbW')
clover(840,'bEhW ifj3 hxl8 kOH2 fQgn3 lMZ2 -lQW -dj6 gPca bpJH')
clover(850,'cxdd fIUT -Gak eVw7 hBC3 ayNK dvT3 -Ir2 cJZ4 -tDLW')
clover(860,'bwcD kDJ3 eOHZ -pfRa -JW4 -NZ2 aOS8 kOVW iJrR dNX4')
clover(870,'hLSW -Ic3 gKpA cfQ3 dLKW bOZ2 cHYW lTsN emDW gIcfB')
clover(880,'esBF fJjC aIv4 kOZ4! -Cse dNj5 iXq37 bkkBy cyRb fMW4')
clover(890,'dDTWl gURF iOPc aEh9 bJw8 kOhA fJZ2b cGd= hLUW iOZ_')
clover(900,'hngI')
extra.update(tray("""
& rainbow_ribbon 0 3 .DCHEFT/DI....I/T
= belt_of_cogs 3 10 .PQPXRPQA/..RA..RA
# tesla_lead 0 1 .W/.P/APA/.W/.A/..B/..A/..AW
+ coil_pack 0 4 ..QPA/..PPQ/.QQRA/.PBQA/.PAPA/.PPP
^ short_horizon 0 11 ...xzy.........x/..xy.........zx/zxA..........y/.....xxyyy
"""))
# Nymphs of orchard and spring
lay(988,'fscz5 JScVh')
lay(990,'lTkbh dBED& azkdh nanCh eTDE3 IJhvu RgkC3 eTL5@ rsBk5 fRFWh')
lay(1000,'JnoV lTk0j :xXK1x HtF63 dCp5 ZyU3 eWep% fvDWf jBnAh EpcJh')
lay(1010,'RBif! Isvlf IgO37 :qsi6 -JZ2 :mnD5 fOH5 lMK2 eJWA dIa5')
lay(1020,'-sBv :pVHS JNO3 -rS5 lJFp :bTs5 Ugx33 -HX4 lVw37 FOT2')
lay(1030,'IMK3 RNY5 fDJJ eJH0h :nMP5 dUv3 -rH3 lJX4 JtK3W HuS6')
lay(1040,'IsB9h eEik IqL3e dvTV :qLQ3 :mUkJ lYQ3 eJU5f ROY5 Jqtr')
lay(1050,'-eL3 efWJ :bgiN :qkBS :cLW3 lOTC fOQW :aOW5 dMZ9 RbNWa')
lay(1060,'-rRV :rsG3 JHYWi :pJQ3W lIu2 EcgQ -MH2 eNW4s flkD IHR2')
lay(1070,':qTK5 :aOH9 dWhQ fOZ4 :nOW_ EbN3% -Uvx')
# Workshop
lay(1077,"APjT BRCK FQmu")
lay(1080,"VQaI3 dRDT iPje+ fQpIW MKM2# bWka3 EXn8 gmAT MRY=+ :zQUuA")
lay(1090,":oRxH MEae# jgcnr :zKZe MKM4+ fRpEW * bYca3")
paint(1096,'Brass calculating engine with a bead register and paper tape',0,1,'...ONQ...A/....ONQ.AZP/....OONQAPAA/.AQPxxxRPPXA/.AXxHAAAxxxKA/.APxXXKXXQXQA/AQPQXKXKXKxPQ/PRAPxAAAAAxAR/QAAKPxBxxxPRA/.QPxPRPPPxARA/.ARTXKXKXKxPA/.PXAAAREAAxP/.QPxPPRRRQQPR/.AA..AA..AAA')
lay(1098,"MQx3# :kRst")
lay(1100,"VPwk :zIu2 :mKW4 dPxWa MJqW :tJK4 MKH2 :zEtW3 fXcW VMs2")
lay(1110,"qajT cPBg+ vRHP MKm3W :rKC4 Mctu# eQj3 :zRsT -XC8A :fPmM")
lay(1120,"-XJT :mRj! :qMj8 MNQW -UVT gPDTW :zHG4 :kKZ2 MOu4 JOT8")
lay(1130,"pDQk MRQW :bQp3 iPGTB :rXnT :qVc3 :fScQ :zKq2 :tOZ3 VXKT")
lay(1140,"MIZ4+ :tRH3 fXDW# qOHQ MRaC! eZbT lKj2 :kMY2 :qPp9 :zQP8")
lay(1150,"VZbK MAc3X :mRGW :zQK4 :uNZ2 UQmT :rZu6 VgdT qPN3 VSQW")
lay(1160,"fKz4 -JjW :pMz2 :mKM2 -OH! cVnT gBnWb -MvT iYml")
# Light and vortex
core=tray("""
a blinding_core 4 4 ..xzxx/.xzzzxx/xzNNNzxy/zNNNNNzy/zNNNNNzx/xzNNNzzx/.xzzxxy/..xyxy
b solar_facet 3 4 ...xxxz/..xNNNzx/.zNNNNNx/xNNNzxxx/.zNNxyyx/..zNNxzy/...xxzy
c starburst 3 3 ....N/.z..z...N/..zNz..z/...zNNz/xzzNNNNzzx/...NNz/..xNxNz/..xzx..z/.x..x
d hollow_sun 4 4 ..xzzx/.xNNNzx/zNz..yzx/zN....xx/zN....xx/xzx..zxy/.xzzxxy/..xxyy
e shooting_star 3 4 ........xz/.x....xzNN/..zzxzNNNz/..xNNNNNx/.zNNNxzz/NNzx...x/x
f square_sun 4 3 ...z/..zNx/.zNNNx/zNNzzzN/xNzzNxzy/.xNzzyy/..xNzy/...xy
g nova 3 3 ..x..x/...zzNx/.zxNNNzx.z/xNNNNNNzz/..NNNzzNxx/.zNxNNNx/.x..xNx/.....z/.....x
h ion_core 4 5 ..zNNx/.NNNzzx/xzNNzyy/xzNNxy/.zNNzxx/..zNx
i crescent 4 4 ..zzNx/.zNNx/zNNx/zNz/.../zNxx...z/.zNNzzz/..xzzx
j flower 3 3 ....zx/..x.zNx.x/.zNNNNNzx/.xNzXzzxx/..zXHXz/.zzzzXNNx/.zxzNzzzx/....zx
k storm_eye 3 5 ..zzxxxxxx/.xzzxxxxy/.AxyyyAx/AyxA.AzzA/.xyxxzxA/..AxyyA
l whirlpool 3 5 ...AyxxxA/..xzzxAxxy/.xzxAyxyy/..Axyyxy..x/.yxxzzxx/AxyyyA
m crosswind 2 5 ..Azxx..zxxA/Azxxxxzxxxy/.xzzxxyyyA/.Ayxxxyxz/AzxxyxxAy/.xyyyA
n funnel 3 4 .AyyAAAAyA/AxxxzzzxxxA/.yxxxzzxxy/.AxxyyyAy/..zxxxzxy/...Axyyx
o embers 3 4 ..x..x/..zxxyxAxx/.zxxCHHxxy/.AxHXxxyA/..zxxxxyA/...yxyy
p cyclone 2 4 ....zzzx/..zNNzzxyA/.NxxAxyxxyA/.xA.zzy.Ayx/.yx.zzAxyxy/..yxxxzxxA/...yxxxxA
q torn_sail 3 4 ...xxxA..z/.zzxxxxzzx/zxxzyxxxA/..yAxxyy./...xxzxy/..yAxxxxy
r thunderhead 2 4 ..zzz..Axz/.zxzzxxxxxxy/xzxxxxxxzzxy/AxyxxxxyyyA/..yxxxzxA/..Ayxxxy
s mist_band 3 4 ...xxx/Azxxzzzzxy/.zxxxyAyy/.AxyyxyA.x/..xzzzxx/..xyyy
t dark_maelstrom 3 5 ..zxxxxxy/AxxxAAAAy/xxy..xAxy/yxA.AzAxA/.yxzxxyy/..AyxxA
u mutating_coil 3 4 ....zx/....zzzx..z/.x.xyxxzxzy/AxxxA..zyA/.AxzxyxxA/...yxxzxy
v sleet 3 4 .zx..zz/..Zxxzxy.A/.xxWWxxxyy/..xyzzxxx/.zxZxZxy/AyyxyA
w burning_draft 3 4 .z..zx..x/.zx.xzxzxy/xCCHHCHxx/..DDyxxxy/.CHHCCDx/..DyyxyA
x twisted_center 3 4 xx.zx/..yxxzxz/..xx.xzzzxx/...yxyyxxA/..xzzzxy/.Ayxyyy
y sour_gas 3 4 ....Gxx/..FxGxxF/FxGxzzzxyG/GzxxxGHHxA/.FxyxxxGx/..Axxxxy
z smoke_ribbon 2 5 .Axxxxxx/..yzxxzzzzxy/....AyyyAxxy/.zxzzzxxxxy/..xxxxxyA/....AA
""")
crown=tray("""
a sky_glints 1 1 ..z.......N/..........z/z...N/............x
b gust 1 1 ..AxxxxxA/.zxxzxxxxxy/.yA....Axxxyy/.....Axxyy..A
c clouds 1 1 ....z...A/..zxzxx.xzx/.xxxzzxxxxxxy/xyyyAxxyyy..yx
d fast_tail 0 1 z/.xz.....x/..xzzx/..xzzzxxx/......yx
e lightning_arc 1 0 .........N/........Nz/........NNNx/.......N/.Z....z
f scalloped_rim 1 1 ....A.....z/..xzxz...xx/..xxxyxxxzzxy/.yxAxxyxxxA.yy
g gleam 3 0 .....x/.....z/....xNx/.....N/.....z
h halo 1 1 .....zzzz/..xzz....xz/.xz........z/xz..........x
i twin_sparks 2 1 .z......N/xNx....zNz/.z......N
j upper_rings 2 0 ...xxzzz/..x.....z/..zxzzzxx/....yyy
k long_wisp 1 1 .......xzzz/..xxzzzxx...x/..xzxxA....zyA/.y....xxxxyy
l curling_billows 1 0 ...xzzxxxA/..zx....xxA/.yA.....xxyy/xzzxxxxxyyxA
m crest 1 1 ......A..z/..Azxxxyxz/..zxxAAyyA/.yxxxy...AA
n winter_crown 1 1 .Z..B...Z/..WBZB.WBW/.zWxzWzxzzxy/xzyAxxyyyZ.A
o showers 1 0 ...x......x/.z.x..z....z/.....z..xx/z..z.......x
p flat_vortex 0 2 ..zxzzzxxxxxy/.zx..AyyA..xyA/yxxxzzxxxxxy.A
q jagged_tongues 1 0 ...x...x..z/...z..xx.zx/.xzxxzxxxxx/xxyyxxAyxAxx
r broad_arc 1 1 ....xzzzzx/..zxNNNNNzx/..xNNxxxyyxy/.xzzA....A.yx
s rising_spiral 1 1 .......zxzzA/......xzy.Ay/.x..zzz..Ay/..xxxxyyyy
t horned_veil 0 1 .z...........z/.xz........zx/...zx....xx/...zxxxxxzz.A
u molten_wind 1 0 ..D.......C/.DC..CD..DC/.CHD.CH.CHD/..DCHHHHCCD
v gold_crown 2 1 .H...H...H/.XXHXHKHXK/..XXXWKXK/..KKKKKKK
w violet_squall 1 1 ...U.I.....U/.I.TUUU..UUI/..UTIITTUT./.TUUIIUTITUTT
x neon_prongs 2 1 .T........F/..E......H/...T....C/....B..D
y shadow_veil 1 1 ....RRAAA/.AARRQQRRRAA/AARAAA..AAAAA/.A......RA..AA
z pin_flare 3 1 .....Z/....ZNNZ/.....Z
""")
foot=tray("""
a descending_sparks 1 10 ...x.......N/..z.........x/......x....../.....Z/..x
b flash 2 10 .x..z.x/....Nxx/..zNNNx...x/....z/....z
c hanging_bulb 4 10 ..zNNx/..AQQA/..QPPQ/..RQRA/...AA
d diverging_rays 0 10 ....z...z/...x....x/.z.......x/.x........z/............x
e trailing_sheen 1 10 ......xxz/..xNzxxx/..Nzxx/..zx/.x
f constellation 1 10 .N......N/....x..zNz/x.......N...z
g glints 3 11 ...x...z/..z....../..x
h afterglow 2 11 ..xzzxxy/.x....xzx/.yxzxxxy
i twin_flashes 2 10 .z.......z/zNz.....xNz/.z.......z
j ray 2 10 ..x.zNx.x/....xNz/.....N/.....z/.....x
k tiny_twister 4 10 .xzxxxxy/..Axxy/.xxxA/.yA
l leftward_curl 1 10 ....Axxzxy/...xzxxxy/...AxyyA/..xzxxy/.yxxA
m vortex_point 3 10 ...xxzxxy/.zxxxxyy/..xyAy/..xxxyy/....y
n rain_whip 2 10 ..xWxxxyy/...xxxzxx/..Z.yyWxZ/..x..W...B/.....B
o hanging_loop 2 10 ...xzzxxxy/..yzxxxxy/....Ayxy/....zxxy/.xyxxxy
p fan 1 10 .....xzxxyA/....xxxzxA/.....yxxzxy/..Axxxzxxyxy/.xyyA.Axy.A
q trailing_knot 3 10 ..xzzxxy/..yyxxxxyy/.....Axzy/...xzxxxyA/...Ay
r shrinking_spiral 3 10 .xzxxxzyy/..yyxxxA/..Azxxy/.....y
s tailhook 2 10 ...Axyzxxy/.....AxxxxyA/.....xzyy.xy/...AxxyA..y/.xyyyA
t cold_ring 2 10 ...Wzzxxxy/..AAxZzyA/...WyyxZ/..zzzzzxxy/.AyyyyyAA
u boiling_coils 2 10 ...CDxzxxy/..xHCxxxD/..AyCCxA/....DCDxy/......Dy
v long_ground_sweep 1 10 ....zxxxxx/..xxxzxyyy/...AyxyA/....AzxxyyA/..xyxxxyxyxy
w smoky_tendril 1 10 ......zxxyA/.....AyxyA/..xxzxxy/..AxxyA/.xy
x dirty_swirl 1 10 ....yxxxxxA/...zxGxxxy/....Ayyx...G/.G...GxxyA/....F..y
y midnight_tail 2 10 ...AAAAAA/.ARRQQRARA/..AAARRA/.....AAA/....A
z twist 3 10 ..xxxzxxy/....yxz/.zxzxy/..yyxxxxy
""")
def elemental(i,s):
 for j,label in enumerate(s.split(),i):
  if label=='*':continue
  assert j not in desk
  h,c,l,*a=label
  desk[j]=(label,[crown[h],core[c],foot[l],*[extra[k] for k in a]])
lay(901,'ldk@f * * sDkWk eTkwf * * tyQwv')
elemental(902,'hag del')
paint(906,'A ray dispersed into prismatic bands by an exploding flare',0,1,'............xz/.....z....zzN/.........xNNz/..N....zNNz/......zNNNx/...x.xNzzx/....zNNNz/..zNNNzNx/.xNNzx.xN../.Nzx....x../xx/....x.....x')
paint(907,'Focused white laser filament between two violet flares',0,3,'...z......z/..zNx....zNz/..zNNxxxxNNz/.xNzNzzzzNzNx/NNNNNNNNNNNNNNNN/.xNzNzzzzNzNx/..zNxxxxxxNz/..zNx....xNz/...z......z')
elemental(909,'gac icb hgf')
paint(912,'Seven colour prism with a liquid tail and two glints',1,1,'...D....E/...DD..ETT/..DCH.FET/..CCHFFET..z/..HHNNNET.zNz/.xCHNNNFG..z/.xDNNNHGC../.TxHNNGCD/..EFxFIGD/...ETIIx/..RxIyx.A./.xTy.yx/Ay....yxx/.........y')
elemental(913,'rafk mje ibav ldhg qcs zfg dei')
elemental(920,'iea kjn hhh ecj rcdw ofh tgi hbe xcbs gij')
elemental(930,'abe edau fca zdbg hajf zdg agi rjhw ragU rgjt')
elemental(940,'sbe vajk qbh ihd dij gfeW idg ahb ecfk rfa')
elemental(950,'zhe zbi gge7 rih dfb hci qjfW obe! ehg jha')
elemental(960,'tfj& vbf ifg deg zdh gdj xge bjf jgi tcd')
elemental(970,'hgaA abc iajW oang zbg ief dga# rajv hbg acs')
elemental(980,'tfb gha tjis hbcg ejh hen gaag fih')
# Gale-walkers
lay(1169,'lNk3^ dTpA^ * RTke^ fzDW^ egE5^ dvVW^ uqdk^ JXpgW^ rsFA^')
lay(1179,'fTVW^ APjM^')
elemental(1171,'uwu')
elemental(1181,'bzmf yty wrl5 qts8')
lay(1185,'bYhx^')
elemental(1186,'vyx')
elemental(1187,'alk lpn etk gqm hsoW')
elemental(1192,'ars hpng sxl bxq erp ztr glq bnl')
elemental(1200,'aqk vxo ipa htw osi epo hnn7 qslv ktp# fkr')
elemental(1210,'jmx cszv iorW akn gek zqk jxr gpr tsq bud')
elemental(1220,'asr ozt izm knp6 mpv drv pqrB dvnU pkz atq')
elemental(1230,'gkr tmgW hzq nlp zsw als qmv fmtB zmng cpoW')
elemental(1240,'crsj iuk gqo xps hmv5 jnr xlm ibn rez dhk')
elemental(1250,'vsk ern kpl4 otu fvn qns bvt hrk zyk cql')
elemental(1260,'xsk tkh frpA')
# Touch-ups for mixed inks
def glaze(i,n,x,y,p):desk[i]=(desk[i][0],[*desk[i][1],(n,x,y,p)])
glaze(16,'leather wraps',2,7,'JJ')
glaze(33,'spectrum wings',0,3,'DC............TE/.H............F')
glaze(93,'striped brim',5,5,'DCHFET')
glaze(543,'jeweled belt',6,10,'C.E')
glaze(551,'iridescent metal',5,5,'DCHFET')
glaze(559,'prismatic sword',11,2,'....D/...C/...H/..F/..E/.T')
glaze(583,'green jewel',7,12,'NG')
glaze(592,'striped spine',13,7,'D/C/H/FET')
glaze(601,'enamel plates',3,7,'DCH.....FET')
glaze(658,'prism case',5,8,'DCHFET')
glaze(661,'rainbow aura',1,4,'.H/F/E/T')
glaze(684,'prismatic mask',5,4,'DCHFET')
glaze(706,'silk collar',5,5,'DCHFET')
glaze(712,'scale tips',4,4,'D......E/F......T')
glaze(723,'rainbow fringe',5,10,'DCHFET')
glaze(756,'gemmed circlet',5,2,'DCH.FE')
glaze(769,'shield boss',11,7,'..D/..F/.ET')
glaze(779,'feathers',5,7,'DCHFET')
glaze(789,'ear tips',3,2,'D.......T/.C.....E')
glaze(857,'rainbow ruffle',5,6,'DCHFET')
glaze(873,'rainbow hatband',5,4,'DCHFET')
glaze(938,'iridescent arc',5,1,'DCHFET')
glaze(983,'diffraction halo',4,1,'..CHFE/D......T')
glaze(985,'spectrum streak',5,6,'.....DC/.HFET')
glaze(1026,'prism belt',6,10,'HFET')
glaze(1038,'rainbow feathers',0,3,'D..............T/.C............E/..H..........F')
glaze(1041,'dyed trim',7,12,'FET')
glaze(1051,'motley hem',6,13,'DCHET')
glaze(1060,'colored mirror',12,4,'.H/FE/T')
glaze(1124,'wrench of colors',13,4,'..D/.C/H/E/T')
glaze(1145,'rainbow vest',5,9,'DCHFET')
glaze(1161,'multicolor buckle',4,10,'DCHFET')
glaze(1232,'prism rings',4,1,'..CE/D......T')
if __name__=="__main__":save()
