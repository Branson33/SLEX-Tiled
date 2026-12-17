"""Manual overpaint on specific 16x16 legacy sprites. All offsets are hex x,y.
Each instruction begins at the supplied x,y. The period leaves the old
pixel alone and slash starts a new row. M erases to background slate.
Sheet numbers belong to the fixed index, never to the game roster.
"""
from pathlib import Path
import json,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'tiles'))
from pigment import ANSI

notes="""
1 91 ..C/.CD/.CHD/.HDCD/HCCDC/CCCDD 18 CDM/D.D|A high flame rises from a red abdomen.
2 91 .V...V/..Z.Z/V.ZWZ.V/.ZWNWZ/V.ZWZ.V/..Z.Z/.V...V 38 VZV|A six-point ice crystal balances above the abdomen.
4 25 Q..Q/.JRJ 7b ..J.J/..J.J/.JR.RJ/JR...RJ|Forked feelers and two short pairs of grasping feet.
5 0a ..AF/.AFA/AF 66 FGF/FFF/FFA/FFA/FFA|A forest-green fly probes the ground with its curved mouthpiece.
8 68 JJ/KJ 18 .GG/GFF 43 ..G/.GF/GF d8 .G/GGG/.FG|Green spit arcs ahead of the beetle's brown thorax.
9 42 ..CAA/.CA..A/C 86 C.CK/C..C db .A/AA/.A 64 KK/KJ/KKK/CC|Orange jaws and a recurved hook on the ridged carapace.
11 81 ..QQ.A/.QPPQ./QPPQPQ/QPQPA 2a AAA/AQA/AA/A|Smoky silver forewings and a pointed black sting.
12 21 .QQ../.QRQQ/..Q.Q/..R.Q 6a QQR/.AQ/..AQ/..A.Q|Jointed gray forelegs reach above a narrow waist.
14 44 ..Q/..Q./.QRQ b1 .QQ/QZBQ/.QB 17 QQ/QBQB/.QB|Separate blue bubbles above a silvery froth.
16 73 .C/CHC/XCX c9 CCC/CCC/CCC/CCC/CCC/CCA/AA 34 .X/.HC/CHX/CCC/CDD|An amber dome spills over one edge of the low body.
17 25 .Q/.R/..Q/..R b2 .QV/..Q/.V/V/.VQ 3d QQRRRQQ/.RRRRR|Two wisps hang over a murky mound with gray streaks.
19 34 DDH/DDD/CHH/.BBC 67 DC/BDC/.BE/.EBE 9b DD/..EBC/...CEB/....CEE/.....BE|Scarlet face, blue wing bars and a long yellow-green fan.
21 a2 ..C/.C./CDH/CCHC/.DCC 7c ....D/.D.CD/CCDDCD/CCDDC|Flames lick up from the tail and the raised wing.
22 47 QQQ/QFQ/RFQ 8b .AR/.QHR/..AQR e7 AQ/QA/QA/QA/QA/QA/AR 24 .Q/.Q|A thick scaled tail turns up behind a gray jaw.
24 10 ...C/...C/..CC/..CH 73 .H/.H/H 39 HH ee .H ee M 54 H|Tall ears and a yellow muzzle on a small dingo.
25 24 MM.MM/MM.MM 26 JLLLL/JJJLJ/K.J 6a DDD/..X d2 .J./LJL/J.L 31 ..JL/JJL 57 N./NN 42 JJ/JL/KJL b4 JJL|Floppy ears, a curled tail and a bell on a red collar.
26 7a VNZNW/WWNWV 61 ..Z/.WZ/WZW/WZV/WV 3e ..V|A high ridge of ice-blue guard hairs above a white coat.
28 81 .Q..Q/.DAAD/.DQDD/QQDQQ/AQQQQ/.AAA/..D 39 NO/.N|A second, pale-muzzled head and long fangs.
30 c0 .H/.CH/.HC e3 H./H./HC/HC/H b9 HHH/HCH|Tall curled brush with a pale belly and yellow tip.
32 72 ....NW/..NWNW/.NVNWV/ZNWWV/ZNWV 3b WVN/WVW|Layered, windblown winter ruff.
34 39 QN/NNNN/.NNN/.N.N/.O d6 J/JP/JP/JP/J 9a JJ 63 .J/JJ/KJ/KKKK 1b N/N.N|Foam hangs over a thin jaw and bristling coat.
36 42 ..Z/...Z 31 ...Z/...B/..ZZZ/.ZZBZZ b9 BBBZ/ZZZ/BZZ/..B/..Z 28 ZZ/ZZZ/.Z 81 .Z/.N/.N/ZNZ/BWW 3a ZW/WB/W/W|Thick icy facets and icicles along the lower edge.
37 01 .Y/Y.D/...Y/....D b0 ...D/..D/..Y/.D e3 .Y/Y/.. 6b YY/D.D|Burst vessels and two bright branching red veins.
39 34 .H/CHH/H.H/H.CH 88 HHAA/CHAA 2b HD/HH/.H 9d .HCH/HHH|Thick golden cheek ruffs and tiger stripes.
40 19 HH/HN/NN/NN/N/N 49 NH/NH/ON/.N/.N 4d HHH b0 .H/.HH/..HH/..HH/..HH/.HH 49 NN/ON/NN/NO/NO/ON|Two curved ivory blades drop past the lower jaw.
42 a1 ..C/.D/DDH/.CHD/..DH 33 C..D/.D.D/.CDH/.HDD 8b CHCCD|Forked flame tail and ember-tipped ears.
44 22 ..Q/..QR/.QP/RQ c3 Q/.QR/.QP/.Q 68 QQ/RQ/AR/.Q b9 QA/RQ|Pale swept horns and dangling claws against dark wings.
46 4d NN.LL/LLOOLL/OO..ONN 27 .L/L/LL/LL/LL/ONL/LN 73 .J/JJ/J 4a LLO|Long bare feet and a walking stick with a white grip.
47 a4 .Q/.Q/.Q/QQOQ/QRQR/.J/.J/.J 69 DDDDD/JRDD/JJJ/.JJ|A broad red beard frames the face beside a steel pick.
48 38 QQ/QA/AJ 92 ....Q/...PQ/..QP/..Q/.Q/RQ/.J 5b QR|Gray hood and pale, upswept dagger.
50 43 ..DD/DCCDD/..DD 5a JJJJ/JLJJ 2a JJ/JKJ/JKJ/.J|Brown jerkin, red hat and a pack at the hip.
51 26 ....Q/...QR/..QR/.QR/QR/Q 6a QQAR/QAA 5c .Q 02 ..Q/.RQ/QAA/QR/QQ/.QQ/..R 56 Q/J/Q|A sweeping silver blade and a dark sash.
53 a2 .QQ/QRQQ/QHQH/QXQ/.QQ/.R/.R/.R/.R 5d QAQQA|A tunnel lantern crowns a walking pole.
55 29 O....R/QR.OOQ/RQ.OQA/.Q.NA/.O.P 67 JQQ/OOJ/JOO|Wraps pulled loose around the arms and waist.
56 b7 ..Q/.QOQ/.QQR/.J/.J/.J/.J/.J 6a DD/ODD/OOJ|An axe head above tight wraps and a tattered red beard.
57 29 JJ/JJ/JO./.OJ/..OJ 77 JF/JJ.J b5 .J/.L/JL/LL/LL/R|A brown-stained face and outstretched crooked arms.
58 3a QND/QQYD/..Y 93 .D/.YD/.YD/.YDD/..Y 79 DDYD 92 MMM/MDD/DDD/MDD b6 DDD/DD/YY|A torn red hood and one skeletal hand hanging low.
59 8a .QQON/QRNQN/QNNRR/QNRQ/.QQ 23 Q/QQ/QO/.O/.J/.J/.J/.J|Steel pike and an ivory shield with a bright boss.
61 43 .I/.X/IXI/XXX 99 .I./IXI/XHX/.J/.J/.J/.J 68 II/IT 01 .I/IXI/IHI/.J/.J/.J/.J/.J/.J/.J/.J 4b JJ/JJ|A magenta coronet and a gem-headed sceptre.
62 32 ..G/.GV/GFV/FVG 9a FVGGF/.FGVG/..FGGV/...VVGF 27 WG/GW|Swept dorsal crest and a tapering fish tail.
63 b2 ...Q/..QQ/.QQA/.QA/QQ/Q/J/J 49 DDD/DDJ/YYJ|A red mail tunic and broad chopping blade.
65 62 ...N/...W/..NW/.ZWV b8 .VV/VWZ/VWN/VWW/.VW/..V 4d VWV|An ice shield, frosted crest and teal boots.
66 24 .QQ/QONQ/QN/.O/.OO/.Q 6a QQQQQQ/NQQQON/..Q|A bandage tail unravels over the shoulder.
67 58 QQQQQ/QQAQ/QRQR b5 ....Q/...QA/..QA/.QA/QA/Q|A blind gray face and raised stone cudgel.
69 43 ..Q/.Q.Q/Q.Q.Q/QQQ.Q/RAQQA 9a QQQ/R.Q/.QQ|Frayed limbs surround a gray, open mouth.
71 42 ..Y/...D/..DD/..QDD/..YYD c8 .Q/QQ/Q/QA 7b DQQD|A swept-back bloody crest and small hooked gray wing.
72 04 ...V/..VP/.VVP/VVPV/VVP/VP/V 9a Q/QQQQ/..R 56 VR/VP|A teal flight wing spreads behind a red-beaked mask.
75 62 ..G.H/.GFHH/GFH 28 GGF/GGF a7 GG/FG e3 .G/GF 09 GF/FG/GGF/FF/GF|Green spots and an acid splash on the jelly.
76 93 ..K/.KJ/KJK/YJ 3c JJK/JKKKK/.KJCJJK/..JJ 12 .K/KJ/J|Ochre membrane hangs below a thick brown seam.
77 82 .D/.DD/DD./DD/DB/BDD 3a DDDD/DDY|A broad-shouldered kobold with an oversized red crest.
78 b3 .I/IXI/.X/.J/.J/.J/.J/.J/.J/.J 46 IXX/IUI 69 IIXI|A pointed magenta sceptre marks the lord.
80 01 ..G/.FG/GGV/GF/F 8b ..GGG/.GVVF/GFFV 46 VVV 35 F|Leaflike ears and a long green tail in shallow water.
81 2a .RR/QRQ/RRQR 92 ..Q/.QRQ/QOQQA/QQQA/.QA b6 .J/.J/.J/.J/.J 5a QQQ 98 JJJJ|Boulder hammer and a gray stone guard.
83 26 N/NQ/NQQ/.QJ/..JJ 9c ..J/.JO/JN 5a JJR|One bare arm reaches high from a weathered brown coat.
84 c6 ..J/.KK/..J/..J/..J/..J/..J/..J/..J 2d ...J/.KJJ/JKJJJ|A high crooked climbing staff and brown rocky footing.
86 4c ...Z...Z/..ZWBWZWBWZ/.ZWWBZBBBWZB/WBWWBWWBWZWW 9a BZW/ZBW|A ribbon of bright spray curls under the water nymph.
87 3a ...QR/..RR/..Q/..R/.QR/.A 94 QQ/QR/QR/RR/RQ/R 52 QQQ/OQR|Rough gray stone flanges break the conical body.
90 27 .Q/QQ/.QP/.QR/..QR/..QR/..QR/..QA 80 ..QQ/.QQQQ/QQQQQQQ 83 PQPPQ|A broad hump and sloping silver forehead on a heavy giant.
92 25 .NN/NNNN/LLNN/..O 4a ODN/NDL/.N/N.N|Clumped ears and white foam on a pink muzzle.
93 24 .QQQ/Q..QQ/Q 87 .Q..QQQ/Q.Q...Q/Q.QQ..Q/.QQQQQ 4c Q 56 Q|Bent cave-gray legs protecting an egg sac.
94 55 ....J/..JJ/.JK/JK/JJ 91 ....J/..JJ/JJ/J c9 .KJ/..J 56 JJ|A solitary brown spider rears on two long legs.
97 81 .R...Q/..R.Q/...Q/..QA/.QA 77 QAQQ/RAQA/RAQA b9 RRQ/ARQQ|Long black mane with a charcoal forelock and silver highlights.
99 b1 .Z../.VZZ/ZZVVV/VZZV 46 VVZ/ZVW c9 VWZV/.ZW/.V 2b VV/WVZV/.WZ|Frozen wind breaks into blue-green ice shards.
100 90 .B../.ZN/BZB/B 1a BBB/.BZ/..BZ/..BZB/..ZBBB 5a W|Blue arcs leap beyond a dark vortex.
102 b0 ...C/..C/..D/..DH/.CHD/CHDD/HDC 36 CH/H 0a ..C/.DC/..CH/..CDD/..D|Forked flames rise above the spinning mass.
103 16 ..Q/.VQ/QVQ 8a QQF/VRQ/.RQQJ/R.JQQ 32 ..Q/.QQ/.R|Sickly gray patches on a decomposition worm.
105 18 JJ/JKJ/KJQJ/JRQK/JQRQ/JJJ 66 QJ/QJ|A small ringed dung ball tucked into the first coil.
106 41 ...G/..GF/.GF/GF/G 6c GF/FGGF./.GFFGF/.FFFGGG/..FFG|A foaming green pool under the acid worm.
107 81 .Y/YDY/YDY/DD 5a JDY/YYJ d7 .D/YDY/YY/..Y|A red leech with a dark, distended belly.
108 28 RR/RJQ/PRQ 94 ....D/..DD/.DDQ/DDQ/DQ b9 DR/DDQA/DDA/.D|A red rock drill at each end of the burrower.
109 56 .KJ/JKJ/JKK 3b JJ/JLLJ/.JJLLJ/...JJJ|A folded brown tail curves back below the head.
112 20 ...SS/..STS/.STTS/STS 23 .SSI/ITTI/IIIT/ITSS 7a N.N/N.N 7d STSST/SSTSSS/.SSS|Violet spines and paired ivory teeth above a thick lower coil.
114 32 ..Q/.QR/QRA/RA 98 QARA/ARR/QRRQ/.ARAQ/..RRQ/...RQ/....Q 6d RQR/.Q|Gray pinions pulse around a black core.
116 1a J/JJ/JKJ/.JKJ/.JJJ 51 J/JJ/JK/JK 7a LKK/LLK|Long ears, an upright tail and a light pouch.
118 b4 ..NWZ/.WWZ/WWZ/.W/.NW/.NWW/..NWZ/...W 72 WHW 8a WHX 02 .N/NW/WN/WW/W 66 WNW/.W.|A turquoise mantle and feathered, two-tier wing.
119 12 ..N/...N/N.NNN/.NNN/..N a9 ...NN/..NON/.ONO/NO.N/N..N/N...N 4d N.O 90 .N./..N/N.N.N/NNNNN/N..N|Ivory flight feathers scatter starlight.
120 52 ..L..Q/.LL..QQ/LL..QQQ/LLLQQQ 2c MLM/LML/LL b9 Q/QRR/.RR/..R 04 NN/NL/NL/LL/NL/NN/LL/LL 9f MMMMM 22 I/II/III|Two halves divide a humanoid into flesh and gray shade.
121 26 JJD/KDJ/KJDK/JMMDD/...J 8a DDKK/JDD/.JJ|Squared red wing membranes and a broad tail.
122 71 Q...Q/.Q.Q/.PQP 29 Q..Q...Q/QQQ.PPPQ/.Q..PN/.P|Gray plumage between narrow, spread wings.
124 45 .D...D/NNAANN/.NAAN/.N..N 8b RRQ/QR 02 AA/ARA|Two long white fangs below ruby eyes.
125 10 ...C/..C/.DH/CHD/DD d1 ..C/.C/ADH/DH/HD 66 YDD/DD/.D 31 .H/DC/HD 73 M|Flames flicker at the tips of a red bat's wings.
126 59 CC/CKC/KKJ/CKC 9a KCC/CCK/CC/.CC/..C 51 .CC/..CC 68 CK/CK|Orange paws and a curled monkey tail.
128 21 J/KKJ/.JJK/..JKJ 79 .JJ/..KJ/..JK/..JJK/....JKK/.....JJ|A winged silhouette trails a long ochre tail.
129 80 .Q/QR/QP/R a3 .QQ/QPQ/QRR/QQQ c8 QPR/RRR 50 .Q.Q/PPQP/QPQP 56 BB|A blunt crest and two gray knobby wing plates.
130 72 .....WZ/....ZWN/..NQPZ/.NWQP/WPQQ/QQP/QQ 5c WQW|A silver pinion edged with turquoise climbs over the back.
131 23 .I/II/IS/IS 85 .TTII/ITIII/II.SI/I../IT 6a I..I/II d0 .I/.UI/.IS/.IS/.SI/.SI/TS/IT c6 II/I.S/II|Long magenta brows and a dark violet wing membrane.
133 b1 ..Z/..N/.ZN/NZN/ONN/NON/NO/NO/OO 7a NNN/OO 01 ZZN/NNZN/.NNZN/..ZN 8d MM.MM/MM.MM/MM.MM|A tall, folded white wing with ice-blue trim.
134 09 .CC/CCCH/.CDC/..C ba ..L/.LCH/HLCH/HHHC/..C 12 .H./.HC/CHHH/CCCH/DDCD/.CD 9e MMMMM/MMMMM|Orange flame at the tail and warm breath on the snout.
135 50 .Q/AQA/RAA 95 ...AQA/..AQQA/.AQAA/AQAAA/RAA/AA 4b QA|Twin swept horns and black wing with a gray leading edge.
136 1a BB/EBWZB/.EEZ/..BE 98 ..B../.EEEBE/EZE.E/BBE 13 BB/ZB/.Z/.Z e0 .B/.Z/.Z/BB/BE/BE/EB/EB/BB c8 EWBB|A blue thunderbolt snaps forward under raised wing claws.
137 10 ...X/..HH/..HX/.HHH/..HH c5 .HX/HHC/HH/XH/HH/HH|Wide lemon frills flare beside a small head.
138 a3 ....G/..GG/GGF/GFLF/FGF/FV/F 4a GG/FF/.G 00 .G./.GG/FGGF/.FFG/..GF 04 F/FF/FFG/FGFG 4f .MM 92 G/FG b7 FV|A leaf-shaped green wing and a pale chin barb.
139 16 .Q/QRQ/.RR 9a QPPQP/QRQRP/QRQRR/QP/R 21 .Q/.PQ/.PQ/PQQR/Q.Q 6b MM..M/MM.MM/MM.MM/MM.MM 16 CCCH/CHH|A broad gray flank guarded by curved shoulder scales.
140 90 ..Q.W../..WNWN/..QZWN/.WZQWO/WNQPO/.WQ/..Q 37 ZWQ|Overlapping silver scales and a crown of cyan spurs.
141 09 ...I/..TI/.TIS/ITSI/IS 92 ...S/...SI/..ITS/.IITS/IIS 66 III|Magenta foreclaws curl under an indigo fringe.
143 06 .Z/..NO/.NZ/.ZW/.NZ/..N/N 83 WZ.O./.ZN.N/..ZZN/..ZZZN/..ZON 00 N/NN/NZ/NN/NN/N/ZN/ZN/ZZ ba ..M/M.M/MMM/MMM/MMM/MMM 19 NNO/NWZ|Icy white belly plates with a serrated shoulder ridge.
144 b2 ...C/..H/.HCL/HCLL/CHL/CHL 18 .C/CH/CHHL/CCC 10 .C/.CH/.HHL/CHHL/CHL/CL 0a CCL/CCH/CH|Orange fans flare beside a smoldering throat.
146 20 B/EE./.BE/..BBEB/..ZB 0a ..E/EBE/.ZBB/..EB/.EBZ/..B|A swept horn and a blue-white spark above the foreclaw.
147 b0 ..G/.GF/GGF/GFF/FFG/GGFF/FGG 0b .G/GG/FVFGG/..FGFF 03 ..G/.GFG/.FGG/FGF/FVF ab MMMMM/MMMMM/MMMMM/MMMMM/MMMMM a8 FVFG/GG ab FVFG/FGG/FFV/FF|Broad green dorsal fin and a pool of poison.
148 8a ...H/.HHX/HXHH/HH.X/HXH 09 .XH/.HCH/HCHCH/H..HH 00 .H.H.H/HXHHXH/.HXHXH/.XHXHX/.HHXHX/.HH 66 HXH/HHX 2d MMM/MMM/MMM 47 HHH/HHH|Yellow-gold shoulder spines and a ruff of hot scales.
150 08 ..Z/.WW/BZBB/WBZW/.WZBW//ZWWBZWWZWZBBBZZB/BBWBWWBBB 84 WW/ZW|A broad white-tipped wave curling around a water spirit.
151 00 .....G/..G.GG/.GGF.G/GFFGFG/.GFF/GFG d9 G/FG/FF 1a GFV/FGV|Leafy yellow-green lobes over a low lichen crust.
152 7a JJJ/KJK/JK/JJK/..J 80 .J/.K/JK/J c2 .K/JK/KJ|Paired brown fungal caps on woody roots.
154 08 FGF/GFFV/FFFF/FV/FFV/..FG 6c ...G/.GFGFGG/FFFGFFF|Green tendrils spread low at the root.
155 a0 ....D/..D.D/..D.CD/DDCCD/DCDCH/CHCD 55 CDH/CH/D|A red spore cluster rises from flame-colored lobes.
156 12 ..IT/..IT/.SI/.ITTT/IITTT/III 9b TIS/ITI/TIT/.TI 50 TI/TITI/ITI/.TS/.SS|Two tiers of violet shelf caps shade a narrow stalk.
157 4b VVVV/VFWVF/.VVFF/.VFFVF/..FV 34 WVVW/.VW 30 VV/VC/FFV/FWV/VV|Clotted teal slime creeps from pink fruiting bodies.
158 70 A/QQA/ARAA/ARA/QQA 9b .AQA/.QAAQA/AAQQAQ/AA.QQ|Charcoal crust broken by pale cracks.
160 1a NNQQ/ONNN/ONRQ/QQQ/.Q b4 ....O/...NQ/..NQ/.NQ/QQ 66 N|A white steel shield and a slanted blade.
161 80 .I/.UI/IIUI/IXII/.X b8 ...I/..IXI/..IRI/.J/.J/.J/.J|An ornamental magenta crest with a matching mace.
162 92 Y/DR/YDD/DDD 4a DYDDYY/YYDYYD 02 ...L/.LLL/LLLL/LLLL/LLL/.L 91 MMM/MLL 66 LLL|The red belted giant raises an empty fist.
163 01 ....Q/..QPQQ/.PQQRQ/QOQPQR/QPQQQR/QRRRQ/.QRRA/.RRA e9 QQ/QR 6b QRR 09 QQP/QPQ/QR/Q 9c QP/QQR/QRRA/QQR b0 MMMM/MMMM/MMMM/MMMM 0c RRRRR/QPQQRR/QQPQQQ/QQQQQQ|A gray boulder held above the shoulder.
164 83 ....V/..VVV/.VVVW/VWVV/VV 0b VV/WV/VV/VV/.V 00 V/VVV/VWVV/VVVV/VVV/VF/VF/VF|A teal fur mantle and wide wrist guard.
166 20 .ON/..NN/..ON/NNONN/N/NO/..N 8a NZWZN/ZNWZN/..N 9d NW/ZO|A ragged white collar and frost-rimmed belt.
168 00 ..BZ/.BBZ/BZB/BE/BZB/..B/..ZB 7a BEBEBB/EBBE|An electric bolt splits the air above a blue girdle.
169 03 ON/OO/NO/O/VV/NV 78 OWWVO/NVVVO c3 ...O/..ON/.NNO/ON/N/O|Teal and ivory wrappings peel away from both shoulders.
173 49 .B/..QB/..RRB 90 QQ/.BQ/.QB/..BB fe B 08 GB/GG/GQB/GQQB/GQ/G 01 .Q/QQ/QQ/QQ/QA 2d MMMMM/MMMMM/MMMMM ed M/M/M|Blue ribs and loose flesh hang from the two-headed corpse.
174 00 O./ON/ONNO/.OOON b0 ....O/...NO/.ONO/ONN/O 5a KKQQKK/JJRQQJ|Broad horn tips and a heavy bronze nose ring.
176 20 .D.D.D/.DXDXD/.XXXXX 1a DD/DDY/DDY/DD/.D 90 .X./.D/.DD/DYY/DYY 0b DDD/DDY/DDY/DDY 78 LLL|A red cap and cloak with a gold coronet.
177 c0 .B/BBZB/BEZB/.BB/.J/.J/.J/.J/.J/.J/.J 4a BEB|The ogre mage lifts a blue orb on a staff.
178 14 AA/ARAQ/AQRQ/AAQ/AA/A/.AQ/.QA/.AAQ/.RAA 9d AQA/QA/AA 91 .A./...AA/.AA/AAA/AA|A tattered black mantle and gray shadow at the feet.
180 03 O/NON/.NON/.ON/.O 73 .I/UI/II 0d .IAAA/IIIA/.AAA 2d IG|Pale slicing horns and magenta scythe claws.
182 21 .DDD/DYD/..D 5a DYDD/DYD c4 ..D/.DY/DD/D/D/DD/DDD/.DD 47 Y|Twin red wisps above a bony face and high collar.
183 32 .F/.FF/..FG/..FO/FGO 9a FO/OF/OF/OFF/..FG|Emerald linen strips drift from pointed ears.
186 20 .B/BZB/.P/.P/.P/.P/.P/.P/.P/.P/.N 74 BXBB/BZZ|A blue spear head and sapphire circlet.
188 23 .QQ/QRQ/RA/QQ/RR 84 AQ/RA/QAQ/ARAQ 4a QR 72 QA/QAQ/QQQ|The charcoal hood has small silver eyespots.
189 14 ...X/.XHX/XHXH/..X 9a ...XH/.XXXH/XXHH/HX|A golden head fan with a hooked ochre tip to the tail.
190 14 .GGG/FGGFF/FGG/FV 79 GVFG/VF.GG/FG.GF b8 ..FG/.FGF/.FG 9a GGG|A flaring green hood and small protective coils.
192 00 .AA/AQQAA/AQAAA/AARA/AAA 47 QRAQ 5b QAQ/QR/QQR|A black hood extends over the brow in an armored cap.
193 70 X.H.X/XHHHX/.XHX/HXX 08 .XXX/XHHX/HXXH/XHX/XX|A tall golden diadem above a heavily plated coil.
194 00 .G..G/.GF.GF/GGFGGF/VGFGF 88 ..GF/.GGG/VFGG/GF|A defensive head fan and green tail spike.
196 20 ..F/.GF/GGG/FGF/FVF 94 ...G/.F.GG/FFGGF/FGF 4b FGFGF/GVGF|Patches of lively green shoots on a pudding.
198 17 FG/.FG/GFGG/GFGG/.FG/FF/FG b0 ..G/.GF/FGF/GF/F 7a FGFF|A stoppered green vial and sample tube.
200 02 .B/.ZB/BZB/.BP/..BB 9b BBWZ/.ZZBB/..BWBW/....BZB|A leaping arc from antenna to tail.
201 34 F/FV/FV/.FG 1b FGF/GFFF/FF.FG/.GG 97 GGGF/FGF 7a GGG|Two green stripes run down the folded garter snake.
203 03 .Q/.QR/QR/QRP/QQQ 99 QQ/.QP/..QQQP/..PQQ/..Q|A slate hood and a diamond-shaped tail.
205 30 ...X/..XHH/.QQQQ/QQQ/QQ 09 .Q/QQR/QQ/AA/RA 74 QAA 1a QQQ/RAQ|A golden mark across the raised king cobra's hood.
207 00 NZ/ZWWN/.OZN/..N 09 ZZ/ONN/OWW/WO/ON/N 8b ZWN|A pair of icy tusks and thick icicles on one arm.
208 19 .B/BWBW/WZWW/WWB/WBWBW/WBBWZZ 85 BZW/WWB/WBW|A webbed hand dissolves into a crest of blue water.
209 02 QQ/QRA/.RA/.AA b0 ..Q/..QQ/..Q/.QA/QAA/A 7a QAAAR/ARRAQ 18 Q/RQ/QR/RA/QQ/QA/QR a5 QR/RQ|Jagged slate horns and a heavy black sash.
211 05 .F/FGG/FG/F 0b G/FFGG/GGVGGG/VFGGGGV 68 FVG/VFF|Green fins ripple under a massive blue carapace.
213 00 .B/BEZB/BBZ/.E/.E/.E/.E/.E/.E/.E 79 EBE/BBE|A blue crystal lights the vampire's tall casting rod.
215 00 .J/JJJ/JKKJ/JLJK/JJJ/.JJ/.JK/.JJ 8a QN.NN/.O..O|An upraised fist and two long teeth on a jutting jaw.
216 40 .D...D/.YD.YD/JDDDYDJ 09 RY/JRR/JJ/YY/Y c9 .Y/Y.Y/YYY/..Y|Short red horns and grasping fingers.
218 27 Q/.Q/..QI/..II/.QQ 9a IQI/.QI/..II/...I 63 AI.I|Magenta eye sockets and upturned nails.
219 39 Q/QP/QQQ/R.QQ 99 QRQQQ/.QQ..Q/.QRQ 78 QRR 90 .Q/QQ/.Q/.R/QQ|The ghoul twists forward with splayed gray fingers.
220 49 NNNN/NONL/LNON/NLLL 2b .L/LN/LL|Unarmed traveler in a white tunic.
223 11 ...J/..JK/.JKL/JKLK/JKJ/JJ/J/J/J c8 NN/OON 79 ONOO|The caveman shoulders a huge knotted club.
227 12 .N/.JNN/..J/..J/..J/..J/.J/..J/..J/..J/.J b5 .N/.NJ/..J/..J/..J/..J/.JJ/.J/J 4a JL|A feathered shaft and a narrow recurved bow.
228 30 .X...X/.X...X/..XXX/.AAAA 07 ..N/.ON/ON/NO/.J b8 DDD/DYY/DD 4a OLL|A long silver edge, a crescent crest and a layered sleeve.
229 11 .Q/.Q/QQQ/.Q/.J/.J/.J/.J/.J 9a NQQR/QQQ|An upright silver cross and gray vambrace.
230 28 .J/JJJJ/JXJX/XXXJ/JJJJ/JOJJ 7a NNNO/NNNO|The shopkeeper holds a gold-clasped chest against a white apron.
232 00 .J/XJK/XKK/.K/.J/.J/.J/.J/.J 8a ONNO/NO.N 28 JJL|A miner's pick, canvas satchel and broad hat.
234 00 ..NNN/.NNDN/.NNNN/..J/..J/..J/..J/..J/..J/..J 37 JJL|The guide carries a white trail marker atop a staff.
236 0a QQON/QNNQ/QQQQ/.JJ/.JJ/.JJ b0 .N/.XN/NN/XN/X 77 NXO|A heavy axe and tall white feathers.
237 00 .D/.C/DCCH/DHH/CHD/.J/.J/.J/.J/.J b6 D/DC/DD 47 JJL|The tip of the staff blooms into fire.
239 10 .OOO/ONNNO/OAAOA/OQQOO/.QR/.J/.J/.J/.J/.J/.J 86 QQR 38 JLL|A skull staff with a gray jaw.
240 80 ...Z/..ZN/.ZNZ/WZW 3a NO/NON/OON/..N/..N|A long sleeve of white silk below a star-tipped cap.
242 31 ..L/..LL/.LLL/.L/..LL/.LL 9b ONO/.NON/O.NN|A light veil drapes from a long braid.
243 01 .D./.CD/CHC/CYD/DD/.D/.D/.J/.J/.J 7a CHC 37 JJL|A firebrand above a red and gold vestment.
244 03 ..W/.WZW/WZNZW/.WZW/..W/..P/..P/..P/..P/..P 8a ZW|A six-pronged frost crystal atop a narrow staff.
245 01 .Q/QQQ/.QQ/..Q/.Q/QQR/QOQ/QOQ/QQQ/.Q 6a QORQ 46 QL|An incense burner and gray winding cloth.
246 27 .H/HXH/.N/..N/.NN/.NN/N 79 NN/ON/NN/NN|White tabard and small candle held low.
248 14 .I/IHI/IU./.H/.I/.I/.U/.U 9b U/XUU/UUI/.UI|A patterned wrap and a chain of bright charms.
250 23 .D/DY/D/YY/Y/D/D 77 DDD/DDY b6 .Q/.QP/QQ/QQ|Red chevrons and an officer's sword.
252 01 .F/FF/FG/FV/FF/.J/.J/.J/.J/.J/.J 7b FGF c6 FF/GVF 28 JJJ|A green pennant and green guard shield.
253 01 .X/.XH/XXH/XHX/XH/.XX 6a XXX/XHX/XXX/.X|The gold golem has pointed gilt shoulders.
254 02 PP/VRVP/VPVV/VQQV/QQQ/VQ 77 VWVVV b2 .V/VV/VR/VV|Large iron plating with teal oxidation along the joints.
256 10 .N/NZN/NZN/ONO/.O 59 ZWZ/WNW/ZZZ/..N 9c ..Z/.ZOZ/ZZZZ/N.N|A diamond headpiece and prismatic knees.
257 30 .WWWWW/WWWZWWW/WBBBBBW 0a BEW/EW/WE/W/W 7a WBZE|Two broad sapphire facets and long cyan claws.
259 03 B/BZ/BWN/ZZW/BBZ/.ZZ 8b ZZB/BBZB/.WZZ/..BZB|Angular blue crystals jut from one arm and one knee.
261 00 O/ON/QQO/..Q 29 QQ/QNQ/ONOQ/.OQQQ 96 QOAQ/ONO|Gray bone armor curls around the shoulder and chest.
263 30 HHHH/HXHHX/H..HH 8b HXH/HHHH/.XHHH/..XHH/..XX 79 .XH./.HHH/XHH 1b HYHH/HXH/HH|A golden turban and a golden spiral of smoke.
266 31 ..C/.CD/CCD/DDC/CDK 7b DCDCC/DCMMDC/..D..D|An orange ridged back, broad tail and splayed feet.
267 44 ...F/..FF/.FVFF/FGGFG/SV c8 .GG/GF/FV 0b D/DD/D.D|A broad green head with a forked red tongue.
"""
def compile_art():
 refs=json.loads((here/'index.json').read_text())
 out={}
 for row in notes.strip().splitlines():
    if not row.strip():continue
    actions,note=row.split('|'); num,*parts=actions.split(); i=int(num)
    assert len(parts)%2==0,(i,parts)
    m=refs[i]; p=list(m['img'])
    for xy,mask in zip(parts[::2],parts[1::2]):
      x,y=(int(k,16) for k in xy)
      for j,line in enumerate(mask.split('/'),y):
        for u,c in enumerate(line,x):
          if u<16 and j<16 and c!='.':p[j*16+u]=c
    assert m['key'] not in out
    out[m['key']]=[''.join(p),note]
 return out
if __name__=='__main__':
 path=Path(sys.argv[1])
 path.write_text(json.dumps(compile_art(),ensure_ascii=True))
