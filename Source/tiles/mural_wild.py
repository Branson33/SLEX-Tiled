"""Original wildlife miniatures and the corresponding anatomical lighting pass.

Coordinates below are pixel units. The silhouettes are centered in a 16-square
and keylined into a one-pixel gutter. The accent keys on the plates are actual
renderer inks. No random textures, IDs, file positions or runtime dependencies.
"""
from collections import Counter
import re
from pigment import ANSI

FAMILIES=set(('ant spider xan cockatrice dog feline rodent eel flyfish bat snake '
              'lizard quadruped unicorn worm worm_tail rustmonst piercer trapper').split())

PLATES = {}
def _plate(family, name, drawing, note):
    rows = drawing.strip().split()
    w,h = max(map(len,rows)), len(rows)
    if max(w,h)>14 or (family,name) in PLATES:
        raise ValueError('Invalid natural history plate '+name)
    x,y = (16-w)//2,(16-h)//2
    p = list('M'*256)
    for j,row in enumerate(rows):
        for i,c in enumerate(row):
            if c=='.':continue
            if not 'A'<=c<='Z' or c=='M':
                raise ValueError(name+' has unknown pigment '+c)
            p[(y+j)*16+x+i]=c
    q=p[:]
    for i,c in enumerate(p):
        if c!='M':
            for d in (-16,-1,1,16):
                if p[i+d]=='M':q[i+d]='A'
    PLATES[family,name]=(''.join(q),note)

# Six legs in profile. Keep the line of the thorax interrupted at the petiole.
_plate('ant','small ant','''
Q...Q
.Q.Q....NO
.NNA.N.NOO
ONOPAPAPP
P.P.Q.Q.Q
.P..P..P.P
''','Pale ant with bent feelers, tiny eye and separated abdomen')
_plate('ant','slow ant','''
.....O
Q...P....OO
.P.P....ONOP
..ON.QO.OOQP
.QAOPPPAPPP
PP.PAP.P.P
.P.P.Q..P.P
P..Q..Q..Q.Q
''','Low-slung pale gaster and drooping jaws')
_plate('ant','ant','''
Q....P
.P..P....NNP
..QP....NOOOP
.OON.NP.OOOOP
.NAOPNOAPPPQ
QA.PPPAP.Q
P.P.Q..P..Q
.Q..Q...Q.QP
P..PP...P..P
''','Alert white ant in mid-stride with silver head and raised gaster')
_plate('ant','giant ant','''
J....JK
.J..J.....KXK
..JK.....KXKKJ
.KXKJ.KK.JKKJJ
.JBKJKKKJAJJJ
KJJJJAKJA.J
K.J.JJ.JJK.K
.J.K.J..JK.JJ
..K..K...J..J
.J..JJ...JJ.JJ
''','Raised amber carapace with deep cuts between joints')
_plate('ant','soldier ant','''
.B...P
..P.P...ZP
.BBBPE.PBPE
BZBPBBZEBEE
BNABPEBBBEP
BPABEBEAEE
.EEEAAE..P
PE.B.P..EBP
P.E..EB..E.E
.PE.PP....EE
''','Steel blue shield head and opposing mandibles')
_plate('ant','red ant','''
.C...Y
..Y.D
..DDY..C....C
.DCDY.DDC.CCD
.DNADYDDYADDDY
DY.YY.D..Y.YY
Y.D.Y.D.Y...Y
.Y..D..D.Y...Y
.Y..YY..Y.Y
''','Scarlet scout carrying the abdomen low')
_plate('ant','black ant','''
...Q......Q
..R.R....R.R
.....R..R
....RRQRRR
..Q.RHAHAR.Q
...RARARRAR
...QARRRRAQ
.QR.RQRRAA.RQ
.R..RAARRR..R
...RR.PQRRR
..R.RPRRRAAR
.R..RRRAAAA.R
.....RAAAA
''','Obsidian ant viewed from above with brass eyes and blue-black plates')
_plate('ant','queen ant','''
...X.X.X
...XHHHX
....DXD
..T.UUIIT..ZN
...IINAI..ZBP
..IIATTI.ZBP
.TA.TTADIBP
..T..HIIT..UU
....TXHXTIIUIT
...T.ATTATIIIT
..T.T.AT.XTTTX
..T..T.T.HXHX
.TT..T..T.TT
''','Crowned queen, veined wings and gilt abdominal hoops')
_plate('ant','bee','''
....ZZ..ZN
...ZNZBZNZB
.J.PZZPZZP
..J.PZPP...H
..HHXAHHAAHH
.XNAHAHXAAHXA
.HAAHAHXAAHXAR
...JXXJRAJXJ
..J.J.A..R
.J..J..J
''','Honeybee with overlapping pairs of blue-glass wings and black bands')
_plate('ant','killer bee','''
....ZZ
...ZNP..ZNZ
..PZPP.ZZZP
.J.PBPZPP
..J.JXAHHA
.HHHHAAHHAX
XNDAXAAXXAHX
XDAYJAAXXAXX
.J.JJJ.AA.AJ
J.J.J.J....A
...J...J....R
''','Red-eyed bee banking to expose the stinger')
_plate('ant','yellow jacket','''
.....PZZZ
.J...ZNZP.NZZ
..J.PZBPZZPP
..XJHAAHHAAHX
.XAHAJAHXAAXXA
.HYJJ.JAA..J
HJ.H.J..J.J.J
J.J..J..J..J.J
..J.J....J
''','Wasp with folded wings, narrow waist and long front legs')
_plate('ant','queen bee','''
...X.X.X
...XHHHX..Z
...JHXHJ.ZNZ
..HHXXHH.ZBP
..HIAAIHZBP.Z
..JHXXHJBPPZP
...AAIAXXJBP
..J.XIHAAXHX
.J.JRRAHHAAHX
J.J..RXHHAAXJ
.J...JRAAXXA
.J..J.J..AA
.......J...R
''','Winged queen with magenta eyes, diadem and broad striped abdomen')
_plate('ant','giant wasp','''
...Z......Z
...ZZ....ZZ
...ZNZ..ZNZ
R..PZP..PZP..R
.R.PZP..PZP.R
..R.PXHHXP.R
.R.RHAXXAH.R.R
..R.XDHHDXR.R
..R.JAJJAJ..R
.R..JXHHXJ...R
...R.AAAA.R
..R..XHHX..R
.R....XX....R
.......A
''','A diving wasp, yellow face, spread legs and tapering black sting')
_plate('ant','firefly','''
....P....PZ
.....R..PZZP
....RRPPZZP
...RZAPRPP..W
...RPRRV..WZZW
..R..RRVAWZNNZ
.R..R.R..VWZZW
...R..R...VWW
.......R
''','Turquoise lantern under lifted wing covers')
_plate('ant','lumineous firefly','''
......Q.Q
.....PRRR
...ZPROAAR
..ZPP.RRRQ.P
.ZBPPRRGR.PP
ZPP..GGGGA.PZ
....GHNNHGA.Z
...RGHHHHGR
..R.FGGGGF.R
.R...FFFF...R
''','Lime lantern, bright yellow centre and unfolded flight wings')
_plate('ant','roach','''
J...........KJ
.J....JKKKJJ
..K..KXKKKJ.J
..JJKJKKKJJJ
.JKXKKJJKJJ
.JNAJKJJJJ.J
KJJJ.JJJ.J..J
J.J..J..J..
.J...J..JJ
''','Flattened roach with swept antennae and split chestnut wing cases')
_plate('ant','mithril beetle','''
...P...P
...Q.P.Q
..PQQNQQP
.Q.PBAABP.Q
.R.PPRRPP.R
..QNQRNQQP
RQZNPRNQPRQR
.RZQPRQQPRR
..PPPRQPPR
.R.PPRPPR.R
.R..RRRR..R
Q..........Q
''','Bright split wing cases, blue eyes and paired antennae')
_plate('ant','giant beetle','''
...R...R
...RA.AR
..R.RRR.R
..JCKAKCJ
RJ.JKKKJ.JR
..RRRRRRR
.RCXKJKCKR
JRKCKJKJKRJ
JRCJKJKKJRJ
.RKKJJCKJR
.JRJRJRRRJJ
J..RRRRR...J
''','Chestnut stag beetle with branched jaws and dark spots')
_plate('ant','giant tick','''
..R...R
...RQR
R..NAR..R
.R.QQR.R
..RQQQR
RRQLLOQRR
.RLLUUYRR
RQLUYYUQR
.RQUYYYR
R.RQYYR.R
...RRR
''','Engorged tick with four paired legs around a wine-red sac')
_plate('ant','giant flea','''
....OQQQ
...OQQPPR
..OQQRRQQR
..QQPRQQRP
.OQQRQQRP
.QHAQQR.R
.RQRRA.QR
..R..R.QR
.R..R..RP
R..R...R.P
...R..R..R
..RR.R...RR
''','Bent silver flea and long jumping legs')
# The old grid bugs and electric beetles had no clear face at dungeon size.
_plate('xan','grid bug','''
..I......I
..T..TT..T
.TT.TIIT.TT
...TITTIIT
TT.SSTTSSS.TT
.TTITNANITTT
..STITTTIS
.TTSTIZITT
.T.SSTBTIS
.T..STTTS..TT
.TT..STS...T
''','Square angular feelers and an electric seam in a magenta shell')
_plate('xan','spark bug','''
..W....N
...B..BW
.W.E.BB.....Z
..BBZBA....WB
.BZBNBA..EWB
E.EBABBBEBE.W
.E.WBEZEB..W
W.B..EE.EB
.B.....B..B
........B
''','Blue spark bug, forked wings and short crackling wake')
_plate('xan','arc bug','''
...H.....H
...XH...HX
....C...C
..CHHHCHHHC
..CNAACAANC
..KCCDKDDCK
.CK..CCC..KC
C...HCHCH...C
..CK.HCH.KC
.C..CCDCC..C
C...DCCCD...C
...K.DDD.K
..K.......K
''','Arcing gold feelers and raised orange elytra')
_plate('xan','lightning bug','''
....H.H
.H.JHHHJ..H
..XHAAHAJHX
...JXHJXJ
ZZZP.AHA.PZZZ
.PNZPAXJPZNP
..PP.XHX.PP
..X.HNNNH.X
.H..JHHHJ..H
....XHHA
.....HA
....H
''','Barbed lion-yellow tail and horizontal wings in flight')
_plate('xan','xan','''
...........ZZ
......ZN..ZBP
......ZBPZBP
....D.PZPBPP
....YD.YDDY
....CNDYDCYD
...YDAYD.YDD
..YDY.YDD.YDY
.Y..D.Y.D..Y
Y..Y...Y.Y
..Y....Y..Y
''','Extended red proboscis and folded abdomen')
# Narrow legs must remain separated from the head at the smallest zoom.
_plate('spider','centipede','''
...X......X
....K....K
....XHHHX
...XHAHAHX
..X.XHHHX.X
..X.PXHX.PX
.X.X.XHH.X.X
..X..PHHHX.X
...X.X.XHHX
......X.PHHX
.......X.XHX.X
.......X..X.X
.........X.X
''','Jointed gold segments swinging away from the mandibles')
_plate('spider','carrion crawler','''
......O..O
..G..G..G..G
...GFG.GFFG
..FGFGFFGFG.G
.GGNOFFONGGG
.GFGAAAFGGF.F
.FGFODODFF
G.FGDDDFGF.G
.GGFODOFGFG
.G.FFFFGG.F
F.GG.GGF.G.G
G.F.GF..F..G
..G.F..G
''','Leathery muzzle circled by a fringe of paralysing tentacles')
_plate('spider','nickelpede','''
.........Z
...P....P
....P.VPV
..ZPVZVWVV
.P.VPZVAWV
...PVPVVVZ.P
...VVPVPPVP
.P.VPV.P.P
P.VWPVP
.PWPVV.P
VZVV..P
.VPV.P
P.P
''','Plated centipede with a pale seam following its curved back')
_plate('spider','giant spider','''
.....UUII
..T.TIIITT.T
.T.ISTIIITS.T
.T.TIISSIIT.T
 T..TSITTIT.T.T
.TTT.TIITT.TTT
..TTSSTTSSSTT
..STIHIHIHITS
.T.TAAHTHAAT.T
T.T.SSTTTSS.TT
T.T..N...N..T
.T...P...P..T
.T...........T
''','Broad magenta spider with eight bright eyes and paired white fangs')
_plate('spider','barking spider','''
..K..CHHC..K
.K..CXCCCK..K
.K.KCXCCCJK.K
K.KJCHCCCJKJ.K
.K..KJCKKJ..K
..KKKCHHCKKK
.KKCHACJAHCKK
K.K.CXCCXC.K.K
K.KKJNANJKK.K
...KJYDYJ.K.K
..K..OAO...K
..K........K
''','Flaring orange palps and an open, barking mouth')
_plate('spider','phase spider','''
...P......ZZ
..P...ZWBZ.P
.P..ZBZBBO...P
..BPBBEBE.P..B
.B..ZEWBB.BBB
B..EBBBBEB
..B.ZEAABW.BB
.BBB.BBEEBBB.B
.B..E.WBW.B..B
B..B..N.N..B
..P...Z....B
.P..........B
''','Blue arachnid whose legs break into phase-shifted arcs')
_plate('spider','scorpion','''
....CCDY
...CDYYDC
...D...YD
...Y..D.YD
......Y..D
.D...D..YD.D
DC.D..DDD..DCD
CDDY.CCDDD.YDC
YDY.DYDDYD.YDY
..YDCDDDDDDY
..D.DHDHD.D
.D.D.YYY.D.D
..D..D.D..D
''','Scarlet scorpion in guard with a hooked stinger')
_plate('spider','giant scorpion','''
.......YDDDC
......Y...YDC
.......D...DCY
.....YDD..YCD
.........YDC.
.D.D..DCDDY
CDDY.DDYDD..D
DY.YDYDDCYD.YD
..YDDDYDD.DDCD
.D.DHDYD.D.YDD
D.D.DYDDY.D.D
.D.D.Y.Y.D.Y
D..D.....D
''','A curling tail sweeps sideways over nine red shell plates')
# Cockatrice, barnyard and tropical birds. The snake tail folds under the breast.
_plate('cockatrice','chicken','''
....D.D
...DCYD
..OKXKJ
.XANKK....JK.K
HHKKXK..JKKKKJ
..XXKJKKKKJ.J
..XCKKXXKKJJ
..KKXKKKKJJ
...KJKKJJJ
....JJJJJ
....X..X
...XX.XX
''','Rust-breasted hen with swept fan and scarlet comb')
_plate('cockatrice','cockatoo','''
......H.HH
....HHXHH
...XHHHH
..NNNNOO
.OZNAONNO
HHKONNNO
.J.NNONNN
...NNOOZNN
...ONNOONNN
....ONOOONNO
....P.OOP.OO
...PP.PP.NOO
..........OOO
...........OP
''','Swept citron crest, hooked beak and long ivory flight feathers')
_plate('cockatrice','chickatrice','''
...D.D
..DDD
..KKXK
.XANJK.....G
HKKXK...G.GF
..XXKF.GGFF
..KJXKFFF
...KXJJJ
....X.F.F
...XX..F
''','Small copper chick trailing a hooked green tail')
_plate('cockatrice','cockatrice','''
....D.DD
...DDYDD...FF
..HHXXY...FGGF
.XHAHH...G..GF
HXXLHX..GG..F
..XHHX.GG..F
..HHXHF...F
..XXHXXHF.FF
..KXXHHXGF..F
...KXXXJG...GF
....KKJF....GF
....X.X.F..GF
...XX.XX.FFF
''','Bright gold cockatrice with a serpentine loop and bloody red comb')
_plate('cockatrice','pyrolisk','''
....D..D...H
...DD.DD..HC
..DCHDD..HCH
..HHHCD..CD.H
.KHDBH.YDH.CH
HXXHCD.DC.DC
..CHHDYDYDC
..CDHCCCDD..D
..KCDCDC.DD.C
..NKDDDP..DHD
....KDJ..YCC
....X.X...DY
...XX.XX...D
''','Fire-eyed bird with tail feathers dissolving into flame')
_plate('cockatrice','parrot','''
...DDDC
..DCHCDD
.XHNAHDD
HXXLLDGGF
XK.DDGFGGF
K..DCGGGFFG
...DCHHGGFE
...YCCXBGBEB
....YCEBBEEEB
....R.DEE.EBE
..RRP.RPBD.DEB
.........CD.DD
..........D..D
''','Scarlet macaw with grand hooked bill and blue primaries')
# Dogs and cats. Preserve negative space under the belly and between the limbs.
_plate('dog','jackal','''
..K...J
..XK.JJ
..KXKXJ
..LAKKK
XKLJXK.OXKJ
JAJONKXKKKKJ
...OLJKKKJKJJ
...KKXOOOJJKJ
...KJ.K..J.JJ
...J..K.J..JJ
..K.KK.JJ..J
''','Slim ankle joints and high pricked ears on a desert jackal')
_plate('dog','fox','''
..D...D.....C
..CD.CD....OON
..CCCDC...ONNO
.CNAOCD...OCC
CDDOLCDCCDCCD
.YONOLCYCDDD
..ONNOCDYDY
...OLCCCDD
...YR.OLCDY
..RJ..R..YR
.JJ..JJ..JJ
''','Russet fox with a cream bib, white brush tip and black stockings')
_plate('dog','coyote','''
...K..J
...XKJJ
..KNXKJ
.JAXXK.KXKK
KLKJKKXJKJKJ
.JJOKKKKKKKJJ
...XKKOJJJKJKJ
...KJ.J.J.K.KR
..K.J..J..J..R
.K.J..J....J
JJJJ.JJ...JJ
''','A tawny coyote trotting with tail low')
_plate('dog','dingo','''
..X..X
..HXHX
..AHXX.....XK
.KOHXK...K.X
XKOLXXHHXKX
.JNOKXXXXXK
..LOXKKKKXK
...XKOOOOXK
...KK...K.K
..K.K....K.K
.K..K...K.K
''','Golden dingo, folded brush and white shirtfront')
_plate('dog','dog','''
...KKKK
..KNNKKJ
..LANLJJK
.KONLKJJJ..KN
ANONNJKJ...JK
.JJDNKKNKKKL
...XYYNKKCJJ
...NNNOOKJKN
...KOONNNONK
...JJ.J..J.K
...K..J..J.J
..OO.OO.OO.OO
''','Long floppy ears, a red collar and chestnut saddle on a white dog')
_plate('dog','large dog','''
...JJKK
..KXKKKJ
..NAOKJJ
.NONOKJJK..N
ANONNKJKKK.NK
.JDDYJKJKCKJK
...DDDNNKKKJJ
...XXNNNCKKJ
...ONNOOOOOJ
...JOK...NKJ
...KNK...N.J
...O.K..O..J
..NN.ON.OO.NN
''','Broad-shouldered hound, cream socks and a double collar')
_plate('dog','wolf','''
..Q..R
..QPRR
..QHAQR
.QPQRR.PQPQ
AQOORPQPQRPR
.AROQRRRRPQRQ
..OQJPPPPQRRRQ
...PPRQQRR.RPR
...QR.R..RR.RR
.PR.R..RR..R
P..RR.RR..RR
''','Loping timber wolf with dark saddle stripe and long cheek ruff')
_plate('dog','warg','''
....R.R
...QPRR..Q.R
..RHRPRRPRPR
.PRQPPQRQQPPR
AQQQRRPRRQRPPR
.ANANRQRPPPRRR
.JYNRPQPRRR.RR
...RRQRPR..R.R
...P.RR.R...R
..R..P...RR..R
.R...R..R..RR
PP..PP.PP.RR
''','High bristling shoulders, split jaw and protruding incisors')
_plate('dog','hell hound pup','''
...C..Y.....H
...DCDY....HC
..CHDDD....DC
..HAYDY....D
CDCHCDY.D.YY
YDYCDCHCDCD
..YCHCDDYYY
...DDCYDYDY
...D.AD..AD
..YR.RR.YRY
''','Small hellhound, ember eyes and a flaming tail')
_plate('dog','hell hound','''
....C...H....H
...CDY.HC..CHC
..CYDDCD.C.HD
..DHYCDHDCHD
.CDCDYCDDDCD
YYDDDCDCDDYD
.DNYHYDDYCYY
..YNDHYDDDDYY
...YYDYYY.Y.D
..D.D.Y..DD.Y
.Y..D...Y....Y
YY.YY..YY...YY
''','Hellhound with bared teeth and a mantle of fire')
_plate('dog','wolverine','''
..R.R
..XNQO.QQPP
.RHKKOOOKRRQ
RQQJJOJRKQKKR
AJJRJRRRRJJRRQ
..RRRKJKKRRPPR
..RKJRPPPRJRR
..RJR...R.J.R
.R.R.R.R..R
PQ.RR.RR.QQ
''','Striped silver mantle, stocky limbs and low bottlebrush tail')
_plate('dog','pit bull','''
.K....K
.KKKKKN
.KONNNN
.OKANANO
.ONNALNO....J
..NAANNKKKKJJ
..ONOONNNKKK
...DYYDNNOOK
...NOOONNNOK
...NKO.OOKKK
...O.O...O.K
..NO.OO.OO.NO
''','Front-facing bull terrier with a brown patch across one eye')
_plate('dog','shadow wolf','''
..R..R....P
..RRPR...R..R
..HARRRRRPR.R.
RQRRARRRRAARRR
ARRARPRARAAR.R
..RARARRRRAR.R
..RRRPRRARA.R
...RARARR.RA
..R.R.R..R..R
.P..R..R.R...R
RR.R..RR..R
''','Backlit wolf against long shadow wisps')
_plate('dog','mist wolf','''
....F..V....W
....VVVF...V
...VWFFF.WV..W
..FHZFVWVFFFV
VWVWWFFVWVWVF
.FFPVFVFFVFV.V
..VVVFVZWFV.W
...WFVWF.F.V
..V.FW..W.V.W
.W..V...V..V
V..W...F
''','A green vaporous wolf with a broken trailing edge')
_plate('feline','kitten','''
.K...J
.CK.KJ
.CLNCJ
.KNLNKK
KNAOANK...K
.KNINDK..KC
..LNOCK..C
..KNOLCLKC
..CNNOCKK
..KNOOKK
..NO.OOK
''','Sitting ginger kitten with oversized ears and a pink nose')
_plate('feline','housecat','''
.K..K......KJ
.CLKCK....KCJ
.HKHKL....K
.GACAG....K
.KONONCKCLK
..NINNNKCKK
..DYYDKKCKJ
...NXNNNOKK
...KKO..K.J
...J.K..J.J
..NO.O.ON.ON
''','Ginger tabby with a brass bell and upright hooked tail')
_plate('feline','large cat','''
..K...K.....KK
..CKKKC....K
..KNCKK....J.K
.LGAOGK....KCJ
.ONLINOKKCKKK
..NNNNKKCLCKJ
..LONONNOKKKJ
...NNOONNNOK
...KCK..K.KC
...K.J..J..J
..ON.ON.OO.ON
''','Large orange cat with a curled tail and a broad white blaze')
_plate('feline','jaguar','''
.K..K......K
.XAKCK....KK
XHACKKKXKKK
KOCJKXJCKJXK
JNNXKXKJXXKJ
..CKOJKKJCKK
..JJ.K..K.JK
.JJ..J.J.J.K
.K..K.J..K
''','Spotted ochre cat with a level slinking gait')
_plate('feline','lynx','''
..R....R
..JR..RJ...R
..XKXKXK...J
.JXVKAVXJ.XJR
KLOCXOLKKXKKJ
.JOONOOJXJKJ
..OQOOXKJKXJ
...KXKNOJJKK
...KJK..KK.J
...J.J..J.J
..OO.KK.O.KJ
''','Lynx with black ear pencils, cheek tufts and a stub tail')
_plate('feline','panther','''
...........RR
..R.R....RR.R
..QPR....R..R
.RHRRRRRR...R
PRRPRPRRRRRRR
ARARRRAARARR
..PRRARRRARA
.R.R.R..R.RR
R..R..RR..R
R.R..R...RR
''','Panther moving low with a blue sheen along the shoulders')
_plate('feline','caterwaul','''
..P....P...B
..QP..PQ..BB
..PPQQPP..P
.PQHRRHPQ.PPB
.PPNRANPPPP
..QRYDYRQR
.PQRYNYRPQP
..PPQQQRPQR
...QPRPRRR
...P..R.RR
..QQ.QQ..R
''','A yowling feline with its jaws wide open')
_plate('feline','displacer beast','''
.....B..W..EB
...BB..W..B.B
..E....B.B..E
..B....EB...E
B.E.E.EB....B
EBBEEBE.EBEE
EHDEBEBEBEEEB
AEERBEEBEESE
..BEESESEEESE
..E.E.E...E.E
.EE.BE.BE.B.E
BE.EE.BE.BE.ES
''','Blue six-legged hunting cat with twin trailing tendrils')
_plate('feline','kamadan','''
.....F...GF
.G..F...F....G
..F.F.G.F..FF
.K.FF.FFF.F
.XJKXFFFFFKK
KXAKCKJKXKXK
JNONKXKXKJXXJ
..KKNOKJKXJKJ
..J.JK..J.K.J
.J..J.K.J..K.J
JJ.JJ..K.JJ
''','Six living snakes erupting from the spine of a golden leopard')
_plate('rodent','sewer rat','''
....KX..KK
...KULKKXK
...JLKXKKKJ.L
..KKJKJKKKJ.YL
.KGAJJOKJKJ..L
UJJKOKOOLJJ..L
..LOJJ.JJYLLL
.LL..LL.L
''','Hunched brown rat with a pink inner ear, whiskers and naked tail')
_plate('rodent','black rat','''
....RR.Q
...RUPRRR
..QRRRRRRRR
..GRRAARRAR.Y
URRRQPRRRAR..L
..ORRAAARAR.Y
..RQ..RR..YL
.PP..PP
''','Black rat in profile, silver rims and green eyes')
_plate('rodent','giant rat','''
.....KK...KK
....KULKKXKKJ
....KYYJKJKKJJ
...KKXJJKJKJJJ
..KHGKKKKKKJJJ
.KAJJKKOKKJJJL
LKKLOOOOKJJJJL
.ONNOJJJJJ.JLL
...LL..LL..L.L
..L...LL.LL.U
''','Long face, chisel teeth and enlarged hindquarters')
_plate('rodent','rabid rat','''
.....UJ..J
....JXUKXXK
....KJKJKKKJ
...KXJJKKXKJ.L
..KHDAKJKKJK.Y
ULKJKJKJJJJ..L
.ONNKOOLJJLYL
.ONL..J.JJ
.N.LL.L.LL
''','Red eyes, foaming muzzle and kinked pink tail')
_plate('rodent','pack rat','''
.....XJJJJXJ
....KXKKKKXJ
....JJJJJJJJ
..KRKXKXXKXJ
.JULJXKJJKXJ
..JRKKKKJKKJL
.KNAJKJOJKJJ.L
UJKLOOOJKKJJ.L
..LL..KJ..JKLL
.L....LL.LL
''','A tiny rat weighed down by a chestnut pack with brass straps')
_plate('rodent','hellrat','''
..........H
....C.D..HC
...CHYD.CHC.H
...DDYYDCD.C
...HCHYDYDCD
..CHAYCCDDYC
DXDCDYDYCYY.Y
.YNYYYDYDY..Y
..Y.Y.YY.YDD
.YY..YY..Y
''','Flaming back, white incisor and smouldering tail')
_plate('rodent','rabbit','''
...N..ON
...NL.ON
...NLNON
...NOON
..NNNNONNNN
.NNANNONNNON
LNNNNOONNOON.O
..OOONNONNOONO
...NOOONOOO
..NOO.NOON
''','White rabbit, rose-lined ears and a raised cotton tail')
_plate('rodent','rock mole','''
....QPPP
...QPPQRR
..QQPRRRPR
..RQRRRRRR
ULRPRRRRPR
..RNLNORLNO
.PONONPOONOQ
QQRPQ.RPPQRR
''','Silver mole with wide scoop claws breaking through gravel')
_plate('rodent','woodchuck','''
...K...K
..KXKKXK
..HHLAKKJ
.KALOOJKJ
.JLNOKKKJJ
..XONKXKJJ
..KOKJJKKJ
..KLLJJJJJ
..XLOJKJJJ
.JLLJJJ.JJKJ
LLL..LLL.JJJ
''','Upright russet woodchuck clasping its forepaws')
# Water silhouettes favour negative space under fins and between tentacles.
_plate('eel','jellyfish','''
.....ZZZZ
...ZZBZZBB
..ZBWWZBBBB
..BWWBBEBEB
.BNZBZEZBEBB
BWBWBWBWBWBWB
.V.BVE.BEV.B
.B.E.B.V.B.E
B..V..E.B.V.B
.B..B.B.V.B
..B.V..B.B
.B...B.E
.....V
''','Translucent jelly bell and tentacles rippling in counterpoint')
_plate('eel','piranha','''
....YDD
...QPPQQ
.DDPDPPQQ..D
DDHXAPPQQR.DD
DOYDOORRPPDDY
.AANONOORR.DY
DYNDDDNDR..Y
.YYDDDY.D
....YD
''','Silver flank, blood-red belly, saw teeth and raised dorsal fin')
_plate('eel','giant eel','''
....WVW
..WWVVV.B....V
.WBVAAVV....VV
WVWVVVVB...VVE
AAOAN.VE...VE
.VVE..VV..VV
......VB.VVE
......VVVVE
.......VVE
''','Sea-green moray opening a tooth-lined jaw')
_plate('eel','electric eel','''
.......H
......HB..H
..BZ.BB.HH
.BZBBBBEB..BB
BNABBBBP...EB
EEHZBHBE..H.B
...EH.EB..EBE
....HEBEE.EB
....BBHEEBB
......HBBB
.....H
''','Lightning-yellow discharge across the bends of a blue eel')
_plate('eel','shark','''
.......Q
......PQ....P
.....PPQ...PP
...QPQQPPR.PR
.QPQQPPPPPRRP
QPAQPRRPRRPR
NOONNPPRRO.PR
.DNANNPPO..RP
..OONNOR....P
......PR
''','Grey shark with exposed teeth, triangular fins and forked tail')
_plate('eel','giant crab','''
..F.......F
.GF.G...G.FG
GWF.F...F.FGF
GGFF.H.H.FGFF
.FF.GVGVG.FF
..FVVVGGVVF
.FFGGGGGGFFF
F.VFVVVVVF.VF
..F.FOOOF.F.F
.F.F.....F.F
F.F.......F.F
''','Raised emerald claws and paired stalk eyes')
_plate('eel','kraken','''
.....DCCD
....CHDCDD
...DCDDDDYD
...DCDYYDYD
...DYDYYDDD
...DHAYYAHD
.D..DDCCDD..DD
D.D.DYDDYYD.D
D..DDYDDDDD.D
.DD.DDD.Y.DD
...D.D.D.Y..D
.DD..Y..D.D..D
D.D.D..D..DYD
.D...D..DD
''','Eight sprawling scarlet arms, amber eyes and a vaulted head')
_plate('flyfish','flying fish','''
.........ZP
.......ZZP
.....ZZWPP
...ZZWPP.P..B
...PWP..P.B.B
..ZLWXKJJPBX
.ZNAXWKKPY.BB
WLNNXJJJ....B
.VPPWBP
....P.BP
.......P
''','Spread translucent fin wings and a narrow blue tail')
_plate('flyfish','firefish','''
........H.C
.....H.HC.C.H
...H.CCHCCDHC
..HCDCDCHDDY
..CDCHXDYY..C
.CDHACDDYDDCD
HCNLCJYD.Y.DC
.DYXHDYC..D.C
..Y.CD.Y
....Y.C
''','Long tongues of flame carried like the fins of a lionfish')
# Bats with visible head, chest and wing membrane, separated from ground shadows.
_plate('bat','bat','''
..K........K
.KJK......KJK
KJ.JKJ..JKJ.JK
JJJJ.KJJK.JJJJ
JKJJKHJHKKJKJJ
JJJKKKCLKKAJJK
J.J.JLCCLJ.J.J
....JAJJJA
.....J..J
''','Brown bat with articulated wings, glowing eyes and a curled nose')
_plate('bat','fruit bat','''
K............K
KCK........KCK
JCCK..K.K.KCCJ
JCCCJKCKCKCCCJ
JKKCKHNHHCKKKJ
KJJJCKLKLCJJJK
J.J.JKJKKJ.J.J
.....JXCJ
......X
.....GF
''','Orange flying fox carrying a leaf and fruit')
_plate('bat','cave bat','''
.R..........R
.RP..P..P..PR
.RPPRQRRQRPPR
RPQPRHRRHRPPR
RPRRPRYYRPRPPR
RR.R.RNNR.R.RR
R....RPRR....R
......RR
.....R..R
''','Blue-grey cave bat with a pair of tiny teeth')
_plate('bat','rhumbat','''
.....X..X
..H..KXKX...X
.XHHKHAHAX..X
HXHXXXLXXXHXH
XHXXKXXHKXXHX
X.X.XKXXKX.XX
....K.JKJ...X
...K..KH
.......XK
........X
''','Golden bat banking over a curled tail')
_plate('bat','raven','''
....QPR
...QRRP...P
.RRRHRR..PR
RRRRRRRPRRR
...RPRRRRA
...RRRPRRPR
...RPRRRRPRR
....RRAAAARR
.....RRR.RRAR
.....R.R..RRR
...RR.RR...PRR
''','Hook-billed raven with blue sheen along its flight feathers')
_plate('bat','mobat','''
....R....R
.R..RQ..QR..R
RP.RRPRRPRR.PR
RRPRRHHHHRRPRR
RQRPRHYHRRPQR
RRRRRANANRRRR
R..RRPYPRRR.R
...RRRPPRR
....RARRA
....R....R
''','Stocky charcoal bat with big ears and a split muzzle')
_plate('bat','vampire bat','''
..R........R
.RYR.R..R.RYR
RYDYRRRRRRYDYR
RYYRRDRRDRRYYR
RYRYRQQQQRYRYR
RR.RANYYNAR.RR
R..RAQYYQAR..R
....RDNRDR
.....RRRR
.....R..R
''','Wine-coloured membranes, white fangs and a red mouth')
# Serpents. Ensure even a dark snake has a visible belly and eye.
_plate('snake','snake','''
.....KXKK
...JKXKKKJ
..XHAKKJKJ
.YJJJJLKJ
D...JLXKJ
....OXKJ...K
....LKJ...KJ
...JLKKJ..JJ
..KXKJJKKJJ
.JKKKXKKKJ
..JJJJJJJ
''','A chestnut snake poised above a thick loop')
_plate('snake','water moccasin','''
...DCDDY
..DCAHAYD
..YDDDDYY
..DYDDYY
.D..DLOD
....DODD
.....DODD...D
....DYDODY.DD
..DCDYDDDY.D
.DYDDYDDYDD
..YYYYYYY
''','Diamond-backed red water moccasin with a blunt triangular face')
_plate('snake','pit viper','''
..BZZBP
.BZBEBBB
BZYANEEE
.EZBBBBP
D...EEBB
.D..ZBBP.....B
...ZBBE....BB
..EBBEEBBZBBE
...EEBBEEEE
......BBP
''','Blue pit viper bearing a red forked tongue')
_plate('snake','python','''
....TUTI
..TUIITT
.ITAHIIS
.YTTSTOI
D...TUOS
...IUOT.TIT
..TUITIISTIS
.ITTSSTIIIUS
.TIUITITSST
.TSTTOOIIIS
..SSSSSSS
''','Heavy coiled python in patterned magenta scales')
_plate('snake','cobra','''
....ZZPPP
..BPZBBBBPB
.BZBBZBBPBBP
.BBZHAABBPBP
.BPEBBBBEBBP
.BB.D.PBPBP
..BP.DPBPB
...EBZBPE
....ZBEP....B
....ZBEE..BB
...BBBBEEBB
..BZEBBBEE
...EEEEEE
''','Cobra with sky-coloured hood and a pale vertical belly')
# Newts, geckos and crocodilians. The front limbs lead into the neck,
# not a separate head, and only the far leg is tucked beneath the body.
_plate('lizard','newt','''
...........XC
....H.....C..K
..HX.C.XH.C..K
LCHHXXCXCK..CK
HAAHCCCKCKCCK
.LXKKKK.KK
...C...K
..XKX.CKC
''','Gold newt with tiny splayed digits and a looping tail')
_plate('lizard','gecko','''
....G.G....G
..GG.GF...GFG
.GLHGFF..F..G
GNAGFGGFF..G
LGGGFGFG.FF
..OLLFFG
...F.F..FG
..G.G..GLG
''','Bright gecko perched on lemon-coloured finger pads')
_plate('lizard','iguana','''
....J..G.G
...GKJGKFGF
..GHAHJKGKFF
GKKKGGGJJFFJ
.JXGOOJJJKFJF
..JK.FF..J.KF
....J..KJJ..J
..JK..JJ....F
............J
''','Banded green iguana with a serrated crest and a drooping dewlap')
_plate('lizard','rhaumbusun','''
......U..U
.....IU.IT
..ITITITT.T
.IHAIISTUT...I
IUIITITITIS.UT
.YLTIISTTISTIS
..SI.TLLLT.TS
..TIT.S..S.S
..S..S.S.T
.TT..T.TTIST
''','A pink frilled lizard with long claws and a folded tail')
_plate('lizard','baby crocodile','''
....J...J...G
...FHF.FKJ.F
GGGFAGFFFGFG
FGGFFFJLJFJ
.NNOJLJKKJ
.....F..JJ
....JG..JJ
''','Short snout and a line of ivory baby teeth')
_plate('lizard','lizard','''
......F......G
...G..K.FGF..F
..GHGKFGGF.FF
.GAFFFFLG
GOLLLLF..FG
...F..F..F.
..FGF..FGFG
''','Green lizard with an ochre belly in a quick twisting pose')
_plate('lizard','chameleon','''
....F...KJF
...JHF.GJKKJ
..KNHAFGKFJKJ
.GKXHXJFKJFKJ
GGJJOKOJKKK.J
...KJ..KJ..JJ
...KJ..KJ.J..J
..JJ..JJ..J.JJ
...........JJ
''','Coiled tail, a striped dome and a large swivelling eye')
_plate('lizard','crocodile','''
.....G..G.G..F
....FHGFGFG.FF
G.GGAFFFFGFFF
GGGFFFFFOOFOF
NONONAJFFJJFJ
..AAYJ.OJ.J.J
NONON..F...F
GGG...FF..FFF
''','Open sawtooth jaws and a ridge of green armour')
_plate('lizard','salamander','''
....H..H....H
.C.HCCHCD..CH
.HCCDDCCCD.CD
CHAXDDCYDYCDD
YYYDDXHXXDCY
.D.CD.Y.DY.D
..CC...YY
.C.C...D.D
''','A salamander with golden heat spots and a fringe of flames')
# Grazers and heavy beasts.
_plate('quadruped','lamb','''
.....O.NN
.NNNNNNNNNN
NOOONONNNOON
.NANOONNNONOO
.QLLNONNONON
...ONOOOOOO
...Q.Q..Q.Q
..RR.R.RR.R
''','White lamb with pink muzzle and woolly crown')
_plate('quadruped','sheep','''
......NN..N
..N.ONNNNNNN
.QNNNOONONNON
PRQQNNNNONONNO
.QARQONONONNO
.RROOONNOONON
..OOONNNOOOO
....QPQQ.QQ
....R.R..R.R
...RR.R.RR.R
''','Dark-faced sheep in scalloped wool')
_plate('quadruped','goat','''
...J...J
..O.J.OJ
..JO.OJ
.NNNOO...NN.N
..AHNONNOONNO
.NOONNNNOOOO
QOOOONOOONNO
.N..NOOOOON
.N..Q.Q..O.Q
....R.Q.R..R
...RR.R.R.RR
''','Backswept horns, ivory beard and upturned tail')
_plate('quadruped','rothe','''
....KJKXK
..CKKKKJKKKJ
O.JXKJJKJJKK.O
OOJKKKJKJJJJO
.KKXKJJKJJJJKJ
.JKKJJKJJJJJ.J
..HAAHJJJJJJ.R
..KJJKJ.JJ.J
..JRRJ.J..J
..R.R.RR..R
''','Heavy shaggy rothe, pale horns and a sweeping fringe')
_plate('quadruped','giant badger','''
......QOQQR
....OOPRQPPPR
..OROQQPRRRRPR
.QRRORPPRRRRRR
ORHAOOQRRRPRP
RRQOOORRQRRP
...JRRRR.RR
..OO.RR.OO.R
''','A broad white blaze and dark eye bands on a digging badger')
_plate('quadruped','scramper','''
...F..F
..GFFFGF..GG
.FGAAGFFGGGFF
GKGKFGFGFFFFF
.JLLFOFFFFFF.F
...GFGFFF.FF.F
...F.F..F..F
..FF..F.FF..F
''','Spry green beast, upright ears and a lifted flank')
_plate('quadruped','squealer','''
..I..T.....TT
..UITT..UII.I
.UIIUUUITTTTT
.IAIAUIIUITST
.LULUYTTTTTST
..YYYSTTTTSS
...T.T..T.T
..SS.S.SS.S
''','Fuchsia piglet with a round pink snout and corkscrew tail')
_plate('quadruped','leocrotta','''
...DJ.D
...KDCD
..XHADKXDCD
.KKKXJDCYJDD
YYYDDXYYKJYDD
.NNNYCDYJYY.Y
..YYXXYJY.Y..Y
....DD.J..Y..Y
...J.D..Y.Y
..J..J.J...Y
.JJ.JJ.JJ.JJ
''','Long bony grin and sloping crimson mane')
_plate('quadruped','mumak','''
....QQPQQQ
..QQQQPQQPPP
.POPQQRPQPPPR
.QAQRQRPQRPPR
.QRRRRPQPRRPRR
.QPQQPPPPRRR.R
.QRPPPRRRRPQ.R
.Q.ONO.P.PRR.R
.QNNPR.R.PR.R
.QR.PR.R.PR.R
Q.RPQ.RR.RQ.R
.Q
''','Massive fan ears, curled trunk and short ivory tusks')
_plate('quadruped','cow','''
O....O
.ONNO..NNN
JNNNNJJJNNNN
.NANANJJNJJNR
.LLULNNNNJJJR
..LONNNJJNOOR
...ONNNOONONR
...NOOLLLOO.R
...Q.Q...N.O
..RR.R..RR.R
''','White cow with chestnut patches, a pink udder and hanging tail')
_plate('quadruped','mangler','''
....CC.CC
...XCCKCC...K
..CHCCHAACCCC
.CYHCYYYCCCJC
..CCHCCDCCJJ.C
..ONANJKKJJCC
..YNANJ.KJC.J
.CJJJ.C.K...K
C..C..J..C...C
CJ.JJ.JJ.J..JJ
''','Orange predator with long foreclaws and two rows of gnashing teeth')
_plate('quadruped','wumpus','''
.....V..V
....WV..VW
..WVVVVVVVV
.WVWWWVVVVVV
.WAAVVVAAVVPV
.VHVVWVVHVVPV
.VVOVVVOVVVVP
...OPPPPOVVP
.VVPPVWVVVPVV
.VPPPVPPPPVPP
''','Wide teal wumpus with a low underbite and little horns')
_plate('quadruped','bull','''
......PP
O...OQRRRPPR
ON.ROQRRRRRPR
.RPRPARRARRRR
.RHRHRRRRRRARR
.RQQRRRARRRR.R
..RARPRRARRR.R
..RRRPR..AR..R
...R.R..R.R
..RR.R.RR.RR
''','Dark bull with flared ivory horns and heavy forequarters')
_plate('quadruped','titanothere','''
......QQQQQ
....QQPPQQPPP
.Q.PQPQPPPPPR
.O.QQPPRRRQRP
OOQPAQRRPPPPP
QOOPPPPRRQPPPR
.PPRPRRRRRPR.R
..RRPP.R..PR.R
...PRR.R..PR.R
...QQ.RR..QQ.R
''','Forked horn over a blunt muzzle and sloping slate shoulders')
_plate('quadruped','mastodon','''
.....JKKKJJ
...KKKXKKKKJJ
..KKJKJJKJKJJJ
.KAKJKKJJKJJJJ
.KJ.KKJKKJJJ.J
OJ.NJKKJJKJJ.J
ONNNKJJKJJ.J.R
.J.KKJ.J.KJJ
.K.KJ..J.JJ.J
JK.KJ..J.KJ.J
.J.JJ.JJ.JJ.JJ
''','Woolly brown coat, heavy trunk and upswept tusks')
_plate('quadruped','juggernaut','''
....X.H.X.H
..XHHXXHHXHX
.XHHHXKXXHHXX
.HXKAAYAXXXKX
.XAAHHAAXXXKX
.HXJXXJKHXXKX
OXXKXXKKXKKKX
..RQRJRQRJRQR
..QRQ.QRQ.QRQ
..RRR.RRR.RRR
''','A wheeled gilt juggernaut, armoured plates and a red visor')
# Equines. Leave space for the horn, mane, tack and distinct hoof contacts.
_plate('unicorn','pony','''
..J.J
..KKXJ
.KAKKKJ
JKKXKKKJJKKK
JJ.KXKJKXKKKJ
...KKXLKKJKKJJ
...KJLLLJJJJKJ
...JJ.J..K.J.J
...J..J.J..J
..RR.RR.R..R
''','Chestnut pony with a short neck and shaggy mane')
_plate('unicorn','horse','''
...K.J
...KKKJ
..KAJKKJ
.KXXKJKKJ
KKKKKKJKKJ..K
JJ..KXKKKKKKJJ
....KXKKKKKJKJ
....JKKLLKKJJJ
...JK.J..JJ.JJ
..J.J...J.J.JJ
.J..J..J...J.J
RR.RR..R...R
''','A bay horse in running stride, flowing mane and black points')
_plate('unicorn','warhorse','''
...Q..P
...PQPRR
..PQPPRQ
..AHQQQRRP
.PPXKJJPYDYQ
RPPJKKPXHHXPR
RR.JXXPYDYYPPJ
...KQQPYDYPJJR
...JPPOOOOOJJR
...JJ.J..K.JJR
...Q..P..Q..P
..RR.RR.RR.RR
''','Chestnut charger in steel chamfron and red-gold caparison')
_plate('unicorn','white unicorn','''
H
.X..N.N
..X.NNZP
...XNNNZP
..NABNNZPP
.NNNONNNZ...N
NOO.OZNNNNONZP
QQ..NNNNOONNNP
...NOOONNNOOZP
..N.O.O..N.N.P
..Q..N..O.Q..Z
...Q.O.Q...O
..X.X..X...X
''','White unicorn with a straight golden horn and a windblown sky-blue mane')
_plate('unicorn','gray unicorn','''
..H
...X..Q
....X.QQQ
....QXQQQP
...QHAQQQP
..QQQQPQQP
..QP.PQQQQQQP
.PP..QQQQPPQRP
....QQQQRRRQRR
...Q.QPRR.P.RR
..Q..Q...P..RR
...P.Q..P...R
..P.P..P....P
...X.X.X...X
''','Rearing grey unicorn with pale flanks and four bronze hooves')
# Tunnel dwellers. Separate each segment with a deliberate ring and keep
# the tail visually quieter than the head.
_plate('worm','larva','''
.........NO
..O..NO.NNNO
.NNO.NNNONOON
NNNNOONOOOOPA
ONONONOPPOOA
OOOOPPO.PPO
.PP
''','Soft curled white larva with a dark mouth and cream rings')
_plate('worm','maggot','''
.....NON
..NOONNONOO
NONOONONONNO
ONOPPOPOPPAO
..PP..P.PP
''','Ivory maggot in profile with a segmented belly')
_plate('worm','baby purple worm','''
....UIUI
...IHNHNI
...UNAAAI
...INHNHIT
....TTIIT
I....TITT
ITITITTIT
.TTTTTTT
''','A little purple worm with a ring of gold and ivory teeth')
_plate('worm','long worm','''
......KXK
.....KNNNK
....KNAAANK
....XNAHANK
....JNAANK
.....KXKKJ
.....JLKKJ
....KJJJJK
...KXLLXKJ
K.JKKJKKJ
KJKXKJJJ
.JKJJJ
''','A long ochre tunnel worm with concentric throat and thick lower rings')
_plate('worm_tail','long worm tail','''
......KXKJ
....KJLKJJ
...JKXKJ.
..KXJJJ
.JKJJ
KJJ
''','Quiet tapered final segment with copper rings')
_plate('rustmonst','rust monster','''
.JJ......KX
K..K....K..J
K...K..K...J
.J...JJ...J
..K.KKXKKJ
..JXHAHJJXK.J
.KKKJKJKKKJJJK
JJJ.KKKXXKJKJ
...KJJKJKJJK
..K..J..J..K
.JJ.J..JJ..J
''','Two sweeping metal-sensing antennae and overlapping rust-red bands')
_plate('piercer','iron piercer','''
QPPPZQQPPQPZV
.VPZQQPPRVPR
.RPPZPQQRVV
..RPZVQQRR
..RPDAADR
...RQVPR
...RQVPR
....QVP
....QV
....PV
.....P
.....Q
''','Hanging spike of blue iron with a pair of red eyes')
_plate('piercer','glass piercer','''
.ZNNZPZNZPZZ
..ZNBZZZBNP
..PZBBZNZBP
...BNZNPBP
...PDNBDZB
....ZPZBB
....ZNZPP
.....ZBN
.....ZB
.....ZB
.....N
''','Transparent glass spike with fractured ice-blue planes')
_plate('trapper','lurker above','''
O...QQQQQQ...O
.PQQNNQQQQQPP
..PPQPQQPPPQ
..QPHRRRRHPQ
..RRODODODRR
..RPNANANP.R
.P.RQPDQPR..P
.QR.PPRRQ...P
R..P..R..R...R
....R....R
''','A folded ceiling with reaching flaps and a red throat')
_plate('trapper','trapper','''
F............F
GF..G....G..FG
.FGF.FFFF.FGF
.FGFFFFVFFFVF
.FFVHVVVVHVFF
.GFVAANAANAVF
.GFVNONONONVF
.FFFVYDYDYVFF
F.FFVVVVVVFF.F
FF..FFGGFF..FF
F...G....G...F
''','Green living carpet folding its corners around a toothy mouth')
_plate('ant','migo drone','''
...UGI..ZZ
..GIUIGZWWP
.GIUIGIVZP.Z
..IUGGGVPZZP
.VV.VFGFPZP
.V..FVGGVV.F
...V.FFGF.V
..V.V.FV.V.V
.V.V..V..V
...V..V...F
''','Small green fungal insect with a pink tuft and folded wings')
_plate('ant','migo warrior','''
...H.X.H
..XUIUIUX.ZZ
..HIUIIUH.NBP
...UHIUHZNP
X.XX.HXKPP..X
XHXHXHHHXXHXH
.K.K.XXK.K.K
..K.KHXHK.K
.K.K.XXX.K.K
..K..KHK..K
..K..K.K..K
.K..K...K..K
''','Yellow armoured fungal insect with upraised pincers')
_plate('ant','migo queen','''
....X.X.X
...XHHHHHX
....XUUIX
..ZUITUITIZ
.ZZTIUIIITZZ
ZPW.ITIIT.WPZ
ZP..XUUUX..PZ
..ITIXHXITI
.IT.ITTTTI.TI
T.T.TIUIIT.T.T
.T..TTITT.T.T
T..T.TIT...T
..T..T.T..T
....T...T
''','Magenta king-size gill fans under a golden crown')
_plate('bat','harpy','''
.....KKK
Q...KXKKJ....Q
QP..KLALJ...PQ
PQQ.JLKLK..PQP
RPQPKOLQKQPPRR
RPRQPQQQPPPRRR
R.RPRRLRRPRR.R
..R..QLQ..R
....QRPQQ
...R.PRR.P
.....X.X
....XX.XX
''','Copper tresses, layered slate primaries and hooked talons')
_plate('bat','byakhee','''
K...........K
JKJ...J.J..KJ
JKJK.KXKJ.KJJ
J.JKJHAHXJJKJ
J..J.KCJK.J.J
...K.JYJ.J..J
..KKKJKJJJK
.K.KXJKJKXK
K.K.JKJ.J..K
.K...J..K.K
...KK..KK
..J...K
''','Emaciated winged hunter with narrow pinions and hooked forearms')

# Pocket field guide. Familiar species get full miniature portraits so a
# squirrel does not inherit lizard anatomy, a whale is not a generic fish,
# and the rattlesnake in the rust monster group has a rattle.
_plate('ant','honey bee','''
.....ZNN
..PZ.ZNP
..PPBPZPP
.XH.AHHXAHH
HHHHAHHAAXHX
.HANAXXAAXHJAR
.JHJARAAAJJ
.J.J.J.J.J
''','Honey-gold flank and a straight, short stinger')
_plate('ant','flea','''
....OQ
...QOPR
..QQPRR
..ARQR
..RP.QR
.R..R.P
R..R..Q
..R..R.R
''','Compressed body, articulated hind legs and broad eye')
_plate('ant','wasp','''
.....ZZNZ
.N...NZZP..NZ
..P.ZP.PPNZP
.NNPZPP..ZNNP
NNANNNPPPNNPP
P.JPJP.J.J.P
.J.J..J.J...J
J.J..J..J
''','Snow-white wasp in level flight')
_plate('ant','butterfly','''
.BBB......BBB
BZZBB....BBZZB
BZWBBP..PBWZZB
.BBWWP..PWWBB
.EEBBPRRPBBEE
..E.EBRRBE.E
...BEEBBEEB
..BWWBRRBWWB
..BZBBRRBBZB
...EBB..BBE
..B........B
''','Paired blue swallowtail wings with pale eye spots')
_plate('ant','moth','''
...Q......Q
....QO..OQ
...QQROORQQ
..QOQOQQOQOQ
..QRPPRRPPPQ
.ROPQQRRQQPOR
.QPRPPRRPRRPQ
.RQRQPRRPQRQR
PQRQOQRRQOQRQP
PQRQR....RQRQP
''','Tent-folded moth wings with embroidered silver bands')
_plate('ant','bumblebee','''
....ZZ..ZZ
...ZNZ.ZNP
..ZPBPZBP
..BEHEBBHE
.BBHHEBBHHE
BNAHEEBBHHEE
ENAEHEBBHHE
.EBHHEBBHE
..R..R.R
.R.R..R.R
''','Round sky-blue bumblebee with thick pollen bands')
_plate('ant','grasshopper','''
G......G
.F....GFG
..F..GF.FG
.GHF.G..FFG
GAFFGGFFGFFG
FFLGFKGGFF.K
..F.F.GG.G.G
.F.F.G.....F
F..F..F....FF
''','Folded grasshopper shanks arched above the back')
_plate('ant','locust','''
.QP....RQ
...Q..R.QP
..QOQ.Q..P
.PHAQRPQOPPP
RPRRQQRRPQRQPR
.R.Q..R..P.R
Q.R..P..P...R
.R..R..P
''','Grey locust with a wedge of long folded wings')
_plate('ant','mosquito','''
.........NZ
......P.PZ
.......PZ.ZN
...Y.DDPZP
....CDCDY
...DYY.DDYC
..D..D.Y.YDDD
.Y..Y..D..D..Y
Y..Y...Y...Y
..Y........D
''','Sharp proboscis and blood-filled abdomen')
_plate('ant','dragonfly','''
NZZ......ZZN
.PZW....WZP
..PPGHHGPP
....HAAH
ZZZPGFFGPZZZ
.PWPVGGVPWP
....VGFV
.....FG
.....GF
.....FG
.....GF
......F
''','Emerald needle abdomen crossed by four transparent wings')
_plate('ant','beetle','''
..R....R
..RQ..QR
...RQQR
.RPHRRHPR
..RRRRRR
.RPQRQPRR
RRPRRRPRA
RRPRRRARR
R.RRRRAR.R
.R.RAAR.R
.R......R
''','Black beetle with split steel-blue wing covers')
_plate('cockatrice','partridge','''
..KXK
.KANJK
XKJNOJ
.JOJKKKXK..K
..XKKJJKKXKKJ
..KXKXKXKKJJ
..OKJKJKJJ
...KOOOJ
....K.K
...KK.KK
''','Rounded bronze partridge with barred wing feathers')
_plate('dog','weasel','''
.QQ.Q
.QOQP
QHAQQP.....QPP
OONPQQP.QQP.P
..OPQQQQPPPP
...P.OOOPRP
..Q.P...Q.R
.PP.P..PP.R
''','Slim silver weasel in a springing pose')
_plate('dog','badger','''
......OKKKOO
....OOKKKKJOO
...OJONKKKJJJJ
.OOJOWNKKJJJJJ
OJAHOOOJJJJJJJ
JOONOOJJKJ.JJ
..OJ.J...J.J
..OO..J.OO..J
.OO..J...O..JJ
''','Dark brown badger with white stripes on the face')
_plate('dog','little dog','''
..KKKKK
.KLNNNKK
.KNAOANK...N
.KNOAONK..NN
..NLLONNNK.K
..DYYDNOOKK
..KXNNKKKOK
..NOONOONO
..O.O..O.K
..N.N..N.N
''','Little white dog with chestnut ears and a brass bell')
_plate('dog','wild wolf','''
....P...R
....QPQR
..QPHPQRP..Q
.QPQPRRPPQQPPR
AOOOPPPPRRRPPR
..QQRPQPRPR.RR
..PRPQOPPRR.R
..R.P.R.R.P.
.P.R..P..RR
PRR...RR.Q
''','Lean wolf bounding forward with tail lifted')
_plate('dog','winter wolf','''
..Z...P.....W
..NZ.ZP.Z..WZ
..BNNZPZP.NZ
.NDNZNZNNNZP
NNNZZPZWPNNP
.AONPNNNPZPNP
..ZNPPZWZPO.NZ
..ZPPNZP.ZW..P
..PP.NP..VZ..Z
..V..W..P.W..V
.WW.PP.WW.PP
''','White winter wolf with icy blue mantle and windblown brush')
_plate('dog','white wolf','''
..N..P
..NZNP......N
..WHZNN....ZZ
.ZNNOZNNONNNP
NOOPZNZZNNOOP
..PNNNZPNNNO
..ZNPOOON.PN
..O.P..P.P.O
.N..N.P..N
OO.OO.PP.O
''','White wolf with a raised plume and blue-silver shadows')
_plate('feline','black kitten','''
.P...P
.QPRPQ
.RRRRR...P
PHARAHQ.RR
.RRURR..P
..QPPR..R
..PPPRRRR
..PRRARR
..RRPRRR
..RR.RR
''','Tiny midnight kitten, peach nose and amber eyes')
_plate('feline','leopard','''
..K..K......XK
..HXHX......K
.KACHKXHXKK.K
XXNOXKXKHKXHK
.JNXJXKXKXKJK
..XKLXOLOOXXK
..K.JK...KJJK
.K..J...J.J
KJ..KK.K..KK
''','Gold leopard with rows of dark rosettes')
_plate('feline','lion','''
...JKJK
.JKXXKKJ....J
.JXHHXXJ....JJ
JKAHXAHKJKXKKJ
JKXNNXKKJXXKJK
JJLOOOJJJKKKXK
.JJXXJJKLLLKKJ
..JKKJ..K.JJ.J
..J.J...J..J.J
.KK.KK.KK.KK.J
''','Full-grown lion with a radial chestnut mane')
_plate('feline','tiger','''
.J...J......J
.CHJHC.....JC
.JHHCH.....J
CHAJAHXJXJXKJ
JOXUOHCJCJCCJ
.OLLLXCCJCCJJ
..KCNNOOONCKJ
..JJ.C..J.C.J
..C.J..K..J
.OO.OO.O..OO
''','Amber tiger with black bars and a white muzzle')
_plate('piercer','rock piercer','''
.RPQOQQPRRRRP
QOQPQRPRPQPQR
.POQQRQRPRPR
..RQQRRRRP.
..PRHRAHRP
...PQQRPR
...RQOQR
....PPQR
....QRP
....QP
....PR
....Q
''','Grey limestone spike with glowing eyes under a chipped ledge')
_plate('quadruped','little pig','''
..U...U
..LULLL.QQ.L
.QNLLQQLQLLU
.LANLQLUQQQ
UUUYLLLLQQQ
LULUQQQQQP
..P..Q..P.Q
..R..R..R.R
''','Little pale pig with a curled tail and rose ears')
_plate('quadruped','deer','''
J...J.J
JJ..JJ
.J.JJ
.KJK
.XAKJ
KXOXK.......O
JJ.KKKXKXKKON
...KLOXOOXKKJ
...JKLOOLKJK
...K.J...J.K
...J.J..J..J
..J..J.J..J
.J..J..J.J
''','Antlered deer with cream flank spots')
_plate('quadruped','pig','''
..U..U..QQQ.L
..LULLLQLOQU.L
.LQNLLQQLOQQQ
.NALQNLLQQPQQ
UUUYLLLQQPPP
LUULQQQLLQQP
..QQLQQPPQ.Q
..R.R....R.R
''','Large silver-pink pig with a broad snout')
_plate('quadruped','boar','''
....J..J
...JKKJKJKJ
..KJXKKJJJKKJ
O.KXAJKKJJJJKJ
.OKKJOKJJKJR.J
KOKOKKJJRRRR.R
JJOJJJRJJ.JJ
..JK.J...J.J
..R.RR..RR.R
''','Bristling ridge, curved white tusks and a heavy forechest')
_plate('quadruped','bear','''
..R..R
..QPRRR.QPP
.QRRPRPQRRRP
RHQRHRRRRARRR
PRQORRRARRRAR
.RPRRRRARRPRR
..RRAPRPRRRR
..RR.RR.RR.R
.QP.QQ.QQ.QP
''','Black bear with round ears and silver claws')
_plate('quadruped','wild boar','''
...N.N.ON
..NNONNNQONOO
.QANNOOQONNON
OOONOONOQOONP
QOQPOOQOOPQP.P
QQQNOOPPPQP..P
..OP.P...P.O
..P..P..P..P
.RR.RR.RR.RR
''','White boar with pale bristles and short ivory tusks')
_plate('quadruped','elephant','''
...QQOQQQQ
..QONPPQONQQ
.QPQPQQPRPQQQ
.QARQRQPQQQPP
.PQPPQRRPPQPP
.PPNPPPPPPPP.P
.PONOPRQQRPPRP
QPN.QR.RR.PR.R
PQ..QR.RR.QR.R
.Q..OO.OO.OO.Q
''','Grey elephant with rounded ears and a curling trunk')
_plate('quadruped','mammoth','''
.....KKJJJJ
...KKXKJKKKJJ
..KKJJJKJKJK
.JKHXJJJJJKJ
.KJJKKJJJKJJ
O.KOJKJJJJJJKR
ONN.JJKJJJKKJR
..J.JKJJKJ.J.J
QQJ.KJ.J..K.J
.Q..QQ.QQ.QQ.Q
Q...QQ.Q..QQ
''','Woolly mammoth with upswept tusks and a shaggy mantle')
_plate('quadruped','polar bear','''
....N.N
...NONNN.NNNN
..NAONNNNONNNO
ANNOOONNNNNNNO
QQOONNNNNNOOPO
..POOONOOOONP
...NOO.PO.OOP
..OP.O.PP.O.P
.NO.OO.OP.O.O
''','Ice-white fur over a long neck with low ears')
_plate('quadruped','grizzly bear','''
..K..K..QQ
..OJJKQQKJJQ
.QXKKAKKKJKKQ
RXKOJJJKKJJKJ
.QOOJJKKJJJJJ
...KJQJKJJRJJQ
...KJ.J..J.KJ
...JJ.J..J.JJ
..OO.OO.OO.OO
''','Grizzly with a silver shoulder hump and great cream claws')
_plate('rodent','mouse','''
...NOO.NN
...NULONO
...NONONNN
..NNANNOON.L
.LNNNOOOON..U
..OOOQOOO.L.U
..LL..LLUUL
''','Ivory mouse with large rosy ears')
_plate('rodent','beaver','''
...K..K
..CXKXCK
..KACXCKK
.CKLKCKKJ
RLLLCJJKK
.NNOKKKKJ.KKJJ
...KKJJJJJKJJJ
..KJ..JJJ.JJJ
.JJ..JJJ
''','Chestnut beaver with incisors and a broad paddle tail')
_plate('rodent','hedgehog','''
......Q..Q
....PQRPQRPQ
...PQRPQRQRPR
..LPQRPRRPRQR
.OLARRPRPRRPR
ALLOOQPPPPRP
..OLOOOOORR
..RR.RR.RR
''','Hedgehog with spiked grey quills and a little pointed nose')
_plate('rodent','killer rabbit','''
..N...N
..NU.NUN
..NU.NU.
..NONNO.
.NNNNNNNONN
.NDANADNONNON
.NLYYLLONNOON
..NONOONONOONO
...YPNNOOOOOO
...D.OOP..OP
''','Wild-eyed white rabbit with bloodied teeth')
_plate('spider','little spider','''
..Q..OO..Q
.Q..OQQQ..Q
.Q.PQPQPP.Q
..PPQQQQPP
.P.HQHQHQ.P
P.PRONORRP.P
..P..P.P.P
.P.......P
''','Dappled little spider with bright gold eyes')
_plate('spider','tarantula','''
....UITUTI
.I.ITUIIUIT.I
.T.ITTIITTT.T
.TT.SITTIS.TT
T..TTIUIITT..T
.IT.IHAAHI.TI
.TITIITTIITIT
T.T.TANNA.T.T
.T..T.T.T..T
T...T...T...T
''','Bushy-legged pink tarantula with two ivory fangs')
_plate('spider','black widow','''
..R...Q..R
.R..QPRRR.R
.P.RRDDDR.R
.R.RRRDRR.R
.RR.RDDDRR
P.RRRRRRRP.R
.RRPHAAHPRR
R..RRRRRR..R
.RP.RQQR.PR
.P.R....R.P
.R.R....R.R
R..R....R..R
''','A jet spider with a crimson hourglass on a pear-shaped abdomen')
_plate('spider','frost spider','''
..Z...NN...Z
..P.NNZZNN.P
.Z.PNZWZZNP.Z
Z.P.PNNNNP.P.Z
..PZPNZZNPZP
.P..PBBBEP..P
Z.ZPNNZZNNPZ.Z
.Z.Z.PNNP.Z.Z
.P.Z.P..P.Z.P
Z.Z........Z.Z
''','A white spider with faceted crystal legs')
_plate('trapper','lurker','''
.NNNN...NNNN
..OZNZZZNZO
.ZZPPANAPPZZ
.O.PNNONNP.O
O..ONANANO..O
.NNOPYYYPONN
..Q.PPPPP.Q
.Q..P...P..Q
.R.P.....P.R
''','A pale white sheet folding down around a toothy seam')
_plate('unicorn','black unicorn','''
H
.X.R.P
..XPPRR
..RHRQRP.....P
.PRRRRPR....PR
RRPRRRPQRPPPRR
.A.RRPRRRRPRPR
..R.RRAPQPRRPR
.R..PR.RRARR.R
.R.R.R.R..RA.R
..R..R.R...R
....R.R...R
...X.X...X
''','Moonless black unicorn with silver mane and brass horn')
_plate('worm','acid worm','''
...GFGFGF
..FGAAGGGF
..GNNGGNNF
..FAGFAFGG
...GFF.GGF
......GGGF.G
.....GFFVG.FG
..GGGFGFVGFFG
.GFVVGGGFFGGF
..FGFGFFGVFF
''','Bright acid-green worm with a dripping maw')
_plate('worm','giant worm','''
...KXKXKXK
..KNONONONK
..KONAANNOJ
..JKNAHYNOJ
...KNAAAOJJ
...JKKKKKJJ
....OXXKJJJ
....JKKKJJK
..KXKXXXKJJ
.JKJJJKJJJJ
..JJJJKJ.KJJ
......JJ..JJ
''','A crown of giant worm incisors and heavy annular plates')
_plate('worm','bloodworm','''
.YDDD
YDHNYD
YDAADY
JDDYDD
...YCDY
...JDDD..D
..YCDD..CD
.YDDY..YDD
..DDYYYYD
...YDDDY
''','A blood-red leech with a ringed sucker')
_plate('worm','purple worm','''
...UIUITU
..IUONONUI
.ITNAAAANTI
.UANYDYDANY
.TANDAYDANT
..SNAAAANS
...TONONTT...I
...STTTTIS..IT
..TTIUIITS.IIT
.IITTTTTTSITT
.ITTITUITTISS
..SSTTTTTTSS
''','Purple worm rearing around a deep funnel of ivory fangs')
_plate('bat','duck','''
..GF
.GAFF
XXGFF......K
..NNO..OOJJ
..KJJOONQQP
..KXXKKJPOO
...LLLNOOP
....C.C
...CC.CC
''','Mallard with a green hood, white collar and webbed feet')
_plate('bat','penguin','''
....QPRP
...QRHRRR
..XXLLNRR
...NOONNR
..RNNNNNNR
.RPNNNNNNRR
R.PNNNNOOP.R
.PNNNNNOOP
..PNNNNOP
..CC...CC
''','Upright penguin with black wings and an ivory bib')
_plate('bat','hawk','''
....DC...D
...CHCD..DC
..DHADCD.CH
.XDOKDCCDCC
..KOKKCCDY
..OOXDDYDY
...KKYDDYYY
..XX.J..YDD
.........YD
''','Red-tailed hawk with a hooked bill and gold talons')
_plate('bat','peacock','''
..I.I.I.I.I
.IHBHWUHWHI.
UHWGHIIHGWHU
.IGFIUTIGFI
TIHI.B.IIHIT
.IWGABGYWGI
.UIXWBWBUIT
..ITUWBBTI
...TUBBBT
.....X.X
....XX.XX
''','Peacock with a magenta fan and emerald eye spots')
_plate('bat','eagle','''
.....NNO
K....NAO...JK
JK..HXOQ..JKK
KKJKNNOKKJKKJ
JKKJXKJKJKJKJ
JKJKJOKJKJJ.J
J.J.JKKJKJ..J
...K.KJJJ.K
....X.OO.X
...XX.OO.XX
......NN
''','White-headed eagle with spread pinions and a fanned tail')
_plate('rustmonst','rattlesnake','''
....CDY
..DCHDYD
.CYADDCD
..YDDDC.....O
.Y...CDY...OX
....YDCD..OX
...DYCYDD.X
..CDDDYDDY
.DYDCYCDDY
..YYDDYYY
''','Red diamond rattlesnake with a raised ivory rattle')
_plate('rustmonst','disenchanter','''
..ZZ
..BWBZ...BB
..BBWBZBBWB
.ZNAWBBWBBBE
.BWBBEZBEBBE
.Z.BBEWBWBEE
.B.BEBZBBBEEB
.B.B.EEEBEB.B
ZB.B.B..B.B.Z
.Z.Z.Z..Z.Z
''','Turquoise disenchanter with a long curling trunk')
_plate('snake','garter snake','''
...GGGFGG
..GHAHGHGF
..FGGGFFGF
.D..F.HGGF
D....GHGFF.
....GHGFF...G
....FGGGF.FFG
..GHHHGFFFGF
..FFFFHHHGF
......FFFF
''','Green garter snake with paired yellow side stripes')
_plate('snake','asp','''
...UUITUT
..ITAHITI
.TTIUUITTS
.Y..TTIITS
Y...IITTIS
..T.TTIISS
.TT.TUTTSS...T
.T.TIIUTITSIT
..SSTTITSSS
.TTT.SSTTSS
''','Pink asp with an extended forked tongue')
_plate('snake','king cobra','''
...X.X.X
...XHHHX
..QOQQQQP
.QPQOQOQPP
QPHQAHQAHQP
QPROPOPQPRP
QPQR.Y.QRPP
.QPQOYQPPR
..QPQPQRR
....PPPR
....QQQP...P
..QOQPQPQPPP
..PPQQQQPPP
''','A crowned king cobra with broad grey hood')
_plate('eel','tortoise','''
.....GFGFG
....FFKFXFG
.FFFFKFKGFKF
GHAFFKFKFKFF
.FFOFOFOFOFO
....F.F.F.F
...FF.F.F.FF
''','Green tortoise with a domed segmented shell')
_plate('eel','tadpole','''
..QRP
.PRRRR...P
QRHRAR...RP
.RRPRR..P.R
..RPRR.P
.....RR
''','Round black tadpole with a long curved tail')
_plate('eel','trout','''
.....VW
...WZZWVW..W
.WWWBWBWZVWW
WNAVUUUUVVVV
.ZZLOOZZVV.W
...PWWV....V
''','Turquoise trout with a pale pink lateral stripe')
_plate('eel','goldfish','''
....HXC....XHH
...HXHXC..XHX
.HHXCHCCCXCC
XHACXCCCHCC
HONLXXHCC.XHC
.OOLHXCC...XCH
...X.XH....CH
......C
''','Goldfish with coppery body and split flowing tail')
_plate('eel','alligator','''
....GFF...G.G
....AGFFFGFFFG
GGFGFFFVGFVFFG
OOONONOFOFFOF
.YYYYY.J.J.F.F
GFOFGO.FF.F.F
''','Alligator with open jaws and jagged scutes')
_plate('eel','sea horse','''
...NZNN
..NOANP
NNOZZNP
..L.QNP
..NOPNO.Z
..OONNOZ
..NONNO
...NNOP..N
....PP.N.N
......PQP
''','A white seahorse with an ivory belly and curled tail')
_plate('eel','swordfish','''
........H
.......HX
......HXXC..H
.....XHAHXC.X
XXXHHHCHOXXC
......ONNLC.X
........X...H
''','Golden swordfish with a long straight rostrum')
_plate('eel','octopus','''
....GGFG
...GGFFFG
..GGHFFHGF
..FGAFGAGF
.G..FVVVFG..G
FG.GFFGFVGF.G
.GF.F.G.F.FG
..G.G.F.G..F
.F.F..G..GG
.G..F..G.F.G
''','Green octopus with eight splayed tentacles')
_plate('eel','whale','''
..........P.Q
....QQQQ..QQQ
..QQOQQQP.QP
.QQPPPPPPPP
QPPRQPPPPPP
QNQPPQNPPQ
.NNNORPPO
..OONNPR
''','Blue-grey whale with pale lower jaw and a broad tail fluke')
_plate('eel','killer whale','''
.......R....PR
......RR.....R
...RPRRRP..PR
..RRRRRRAAAR
.RNNAARNNRRA
RAAAAANNPPAR
NNNNNONRR.R
.ONNNNAAP
......RR
''','Black orca with broad white patches and a high dorsal fin')
_plate('eel','seahorse','''
....HC
...HXCX
..XAHCC
XXLCXK
..K.HC.C
...HXCCXC
..XLXXXC
..HLKCK
...XXC..X
....C..XK
.....XXC
''','Orange seahorse with scalloped crest and spiral tail')
_plate('eel','giant squid','''
......G
.....GFG
....GGFGF
...FGFFFGF
..FFGVFVFFF
...FGVFVFF
....FHGHF
....FAFAF
.F.FGFFFGF.F
.FG.F.G.F.GF
.F.F.G.F.F.F
F.F.F.F.F.F.F
.....G.G
''','Long conical mantle with grasping arms and trailing tentacles')
_plate('lizard','normal frog','''
..GG...GG
.GHAG.GAHG
.GGGGGGGGG
.GGGGGGGGG
.FAFFFFFAF
GFGGOOOGGFG
.GGGOOOOGGG
G.GG.OO.GG.G
.GFG....GFG
''','Round lime-green frog with raised eyes and a cream throat')
_plate('lizard','leopard frog','''
..GG
.GHAFFG.FGF
GGGGJFGJFGFF
FOOGFGFJFJFF
..OFF.GFJGGF
..F.F..FFFF
.FF.FF.GGFFF
''','Green frog with leopard spots and folded jumping legs')
_plate('lizard','flying frog','''
N..N.....N..N
.NN..N.N..NN
.NO.NAHAN.ON
...ONNNNNO
...NONOONN
..NOONONON
.N..NNNNN.N
NNN.NNONN.NNN
...ON..NO
..N......N
.NN......NN
''','A white flying frog showing its broad webbed feet')
_plate('lizard','turtle','''
.....DCCD
....CDKDCY
..DDDCDKCCY
..HADKCCKDYD
DLDDLOLOLLLD
...YY.Y..Y.Y
..YD..Y.YY.Y
''','Turtle with hexagonal red scutes and a pale shell rim')
_plate('lizard','toad','''
...XK....K
..KHAKKKKX
.KKXKKJKJKJ
JJAJJKKJKJJJ
JOOLOKXKKKKJ
..LLLJ..KJKJ
..J.J.JJ.KKJ
.JK.KK..JJJJ
''','Squat toad with a pale throat and amber warts')
_plate('lizard','giant toad','''
..KKK...KKK
.KXAHA.JHAXK
.JKKKKKKKKKJ
.JKJKXKKJKJJ
.KAJJJJJJJAJ
KKJLLOOOLLJKK
JKLLOOLOOLLKJ
.KK.LLOLL.KK
JJJK.....KJJJ
''','Giant brown toad facing forward over an inflated throat sac')
_plate('lizard','skink','''
....F.....GGG
..GGGFGG..G.F
.GHAGGFGGF..F
GGFOOOOOFFGFF
....FF..F.F
...F.F..FF
..G....GG
''','Slim green skink with a light lateral stripe')
_plate('lizard','squirrel','''
...F.....GFF
..FG....GFVGF
..GHG..GG..GF
.GAOGFFG..VGF
GOLLFGGF.GGF
.LLXFGFGFFV
..XXLOFGFF
..FOLFGGF
...LOFFGF
..FFFF.GF
''','Green squirrel with an acorn and an arched bottlebrush tail')
# The glyph on the map sometimes hides a very different species. The
# swimming penguins do not share the ceiling spike of the piercer group.
_plate('piercer','onsen penguin','''
...NNNN
..OPPPPO
..RRRRRR
..RNARAN
.XCHXNNR
..RNNNNRR
.RPNNNNPRR
RPZNNNNOPR
R.ZNNONO.R
..POOOPR
..PX.RXX
.XXC..CC
''','Bathing penguin with a folded white towel and orange feet')
_plate('piercer','adelie onsen penguin','''
....RRRR
...RRNNRR
..XRANARR
XXCXRRRRR
...PNNNRRR
...NNNNNRRR
..ZNNNNNPRRP
..ONNNNNO.RR
..POONOOPRR
...PRRRR
..XX..XC
''','Side-facing penguin with a white eye ring and trailing flipper')
_plate('piercer','emperor onsen penguin','''
....QRRR
...PNRRRR
...RAHRRR
.XXRRRXKR
CCK..XHHXR
....OONNPRR
...ONNNNRRR
..PNNNNNRRRR
.RPNNNNNPR.R
R.PNNNNNOP.R
..ROOOOOOR
...PRRRRRRRR
..XXC...CX
''','Tall yellow-cheeked emperor with a long two-tone bill')
_plate('piercer','freezing penguin','''
....Z..N
....PZZP
...PRRRRP
...RNAANR
..PRNXXNRP
PPRZNNNNZRP
R.VNNNNNNV.R
..WZNNNNZP.R
..PZNNNZPR
.ZZPPPPZZ
.ZZ.W.ZPZW
..W...Z
''','Little ice-crested penguin balanced on a cracked ice floe')
_plate('piercer','giant penguin','''
....PPPRR
...PRRRRRR
...RNARANR
..PRNXXXNRR
.PRRNNCNNRRR
PRRPNNNNNPRRR
RRRNNNNNNNRRRR
RRPNNNNNNNPRRR
R.PNNNNNNNP.RR
..RNNNNNNNR..R
..ROOOOOOOR
...RRRRRRR
..CCX...XCC
.CCC....CCCC
''','Broad penguin, white belly between long arched flippers')
_plate('piercer','frozen bacteria penguin','''
....Z...Z
.....B.B
.Z..EBBBE..Z
..BBNARANBB
...ZNNXNNZ
.EEBNNNNNBEE
Z.ERNNNNNRE.Z
..ERNNNNOEE
...EZOOPBE
.B.BEEEEE.B
Z..WX..XW..Z
...Z....Z
''','Cobalt penguin with frost-tipped cilia around a white bib')
_plate('piercer','evil penguin','''
..Q....Q
..RQRRQR
..RRRRRR
..RDAADR
..RYXXYR
.RRCONCRR
RRRONNORRR
R.RNNNNR.RR
R.RONNOR.R
..QPOOPRR
..RRRRRRR
.XXC..CXX
''','Horned soot-black penguin with narrowing red eyes')
_plate('piercer','wandering penguin','''
....QRR
...RRRRR
...ONARQ...O
..XXONRR..K
...PNNPRRK
...NNNQQRPK
..ONNRRRQ.K
..ONRRNOQ.K
..RONNOPR.K
..PRRQR.RRK
.XCC..CC..K
XX.....CX.K
''','Walking penguin carrying a crooked staff')
_plate('piercer','toddling penguin','''
...QRRRR
..PRRRRQR
..QNAOANR
..ONXXXNO..Q
.QRNNNNNRRQ
RRPNNNNNOR
..QNOOONPR
..RRQQRRR
..XX...CCX
.XCC
''','Small penguin, one orange foot lifted mid-step')
_plate('piercer','rogue penguin','''
......BBB
....BEEEEE
...BEHHBBE
...BRRRRRR
...ERNAANR
..EEOXXXNO
.P.BBBBBBBEB
.N.EONNNRE.BB
.ZPBONNNER.E
.RRERNNNRER
...EROOPRRR
...ERRRRER
..CCC...XC
''','Blue-hooded penguin with a kerchief and bright knife')
_plate('piercer','spear penguin','''
..Z....VVVV
.ZNP..WVRRRV
.PPP..VNAANR
..K...RNXXNR
..K..VRNNNNRV
..KVVVNNNNNPRV
..K...ONNNNPRV
..K...ONNNOO.V
..K...VQQPRR
..K...VVRRV
..K..CXX..XX
''','Penguin in a teal hood bracing a steel spear')
_plate('piercer','elderly penguin','''
.....VVVR
....VQQPRR
....ONARQR
..XCCNNNQVR
....ONNOQRR
.JJ.PNNNRRRR
K..VNNRVRRRR
K..RRRVNNPVR
K...OONNNORR
K...PQQQPRRR
K...XX...XR
K..CC...CCC
''','Bent-backed penguin with silver brows and a cane')
_plate('piercer','penguin mom','''
....PVRV
...VVRRVR
...VNAANR
..XXONNNVR
...VENNNVVR
..RVNNNNNVR
..VVNQQQRVR
..RVRNANQVVR
..RVQOXXO.RV
...VOONNPR.R
...RRQQQRVR
..XXCC..CXX
''','Teal penguin sheltering a gray chick on her feet')
_plate('piercer','big fast penguin','''
....WVVV
...VRRRRV...VW
...RNAORRV.VRV
.XXCVVNNVRVVV
CCC.NNNNNRRV
...ONNNNNNV
..RONNNNNVRR
..VVOOOOPR..RR
...VRRRRVX
..XX.....CX
.XX......C
''','Penguin leaning into a sprint with swept-back flippers')

_plate('trapper','green killer tomato','''
......F.G
...G..GF.GG
....FGFGF
..GGVFGFFGG
.GHGGGGGFGFF
.GNFFGGGFFFV
GFANAFGFANAF
GFAANAAANAAF
.FAAAAUAAAFF
.FVNANOANAFV
..VVFFFFFVV
....VVVVV
''','Green tomato with a leafy calyx and a curved row of teeth')
_plate('trapper','red killer tomato','''
.......GF
...G..GF
....FGGFF..F
..DCDFFDDFF
.CCHCDDDDCDY
.CCCDDDCDDDDY
DCONANNANANDO
DDAAANAAANAAY
YDAAAUUUAAAAY
.DYANUUUNAAY
..YDONOONOY
...YYDDDYY
''','Ripe red tomato, serrated jaws under a sprig of green leaves')
_plate('trapper','beartrapper','''
...PPPPQQPP
.PQRRRRRRRRQP
PQONRONRONROQP
QRO..O..O..ORQ
Q............Q
P.....QQ.....P
PP.O.QPPQ.O.PP
QNOQOVVVOQONRQ
.RPPPQQQQPPPR
..RRRQQQRRR
......P..RQQ
......PQPR..RR
''','Open steel jaws enclosing a pressure plate with a short chain')
_plate('rustmonst','stone rattlesnake','''
...QQPPQ
..QOQRRRP
..QHAQPRR
..QOOQRRP...Q
.D...PRR...PQ
.....PRQP..QR
..QPPQQPRQRQ
.QOQRPRQPQR
.PQRAAAARRQP
..QPPQPRQRR
''','Gray diamondback with an upright segmented stone rattle')
_plate('rustmonst','petty rattlesnake','''
..CYYD
.CHDCDD
.DAHDYD
CDDCDYY....X
..DYY.....OX
...CDY...XX
..CYYDYDDY
.CYD..YCDY
.DCCDDDDY
..YYYYY
''','Small red rattler curled around a golden tail bell')
_plate('eel','hammerhead shark','''
..QQ....QQ
.PPPRRRRPPP
.PNAFFFFANP
..RRPPPPQR
....PPPQQ
P..PPPQRR..P
QPPPPPPQQPPQ
.QQPPPQQQRQ
..RQPPQR.R
....RPQ
.....QPQ
......QQ
.....Q..Q
....PR..QP
''','Hammerhead viewed from above, eyes at opposite ends of the bar')
_plate('eel','ocean sunfish','''
......PP
.....PPQ
....PPRQ
..PPPPPQQ
.PZNNPPPPQ
PNAPZPPQPRP
PPPPPQQPPQP
.OPPQRRPRR
.PNNPPQQPR
..QOQQQQR
....RQPQ
.....RQP
......PQ
''','Deep-bodied ocean sunfish with rounded snout and paired tall fins')
_plate('eel','sunfish','''
...K.KXK
..KXXXXXK..X
.XHHHHCCCKKX
XNAHXKXKXKJK
XXXXXXJJXK.X
.KXXOOXKKJ.K
..KOXXXKK
....KJK
''','Golden freshwater fish with a narrow gill bar and spiny dorsal fin')
_plate('rustmonst','dire armadillo','''
.....PQPPP
...QPNQRPRQ
..RQQQRQRRQRP
..RQQRRQRRQRR
.QHAQRRQRRPRRQ
QONQRQRRRRQR.P
O.RQ..RR.RQ..R
..Q..R..QQ..RP
.OO.RR..OO
''','Gray armadillo with vertical armor bands and a pointed snout')
_plate('rustmonst','glyptodont','''
.....NNZZ
...ZNNPNZNZ
..NZPNZZPNNZ
..ZPNZPNZPNP
..NNZNNZPNNPP
.NAOZPNZPNZPP
OONNPPPPPPPP.P
..NN.P.P.NP.PP
..PP.P.P.PP
.OO.OO.O.OO
''','Pale glyptodont with a tall mosaic shell and pillar legs')
_plate('eel','flounder','''
.....PPQQ
...PPQOQPQR
.QHAQQQPQQRR.Q
QQQOHAQRPQRQQP
OQPQQQPRRQRQRQ
.QPRQRQQRQR..Q
...RORQRQR
.....QRR
''','Flat gray flounder with a fringed fin and paired amber eyes')

# Index each ink by shadow, reflected light, and bright edge. Use an earth
# transition on fur and a cooler reflection on chitin. Opaque black remains
# available on all ramps for occlusions, pupils and the lower contour.
_RAMPS={
    'A':'ARP','B':'EBZ','C':'JKX','D':'YCH','E':'SEB','F':'RFG',
    'G':'VGH','H':'KXN','I':'STU','J':'RKX','K':'JCL','L':'KON',
    'N':'POZ','O':'QON','P':'RPZ','Q':'RPO','R':'ARP','S':'AST',
    'T':'STU','U':'YUL','V':'RVW','W':'VWZ','X':'KXH','Y':'AYD','Z':'PBN'
}
_FUR={'dog','feline','rodent','quadruped','unicorn'}
_HARD={'ant','xan','spider','rustmonst','piercer'}
_FISH={'eel','flyfish'}
_FIRE=re.compile(r'\b(?:fire|fiery|hell|infernal|magma|burning|ember|flame)\b')
_ICE=re.compile(r'\b(?:ice|icy|winter|glacial|frost|frostbite|snow|freezing)\b')
_TAINT=re.compile(r'\b(?:acid|venom|poison|poisonous|toxic|venomous)\b')
_THUNDER=re.compile(r'\b(?:electric|lightning|storm|thunder|shock|spark)\b')
_SHOE=re.compile(r'\b(?:sandal|shoe|stiletto|pump|slipper|boot|sneaker|espadrille|moccasins?|heel|loafer|flipflop)\b')

def _ink(color):
    value=int(color)
    return ANSI[value] if 0<=value<len(ANSI) else 'Q'

def _accent(name):
    if _FIRE.search(name):return 'CH'
    if _ICE.search(name):return 'WZ'
    if _TAINT.search(name):return 'GH'
    if _THUNDER.search(name):return 'BH'
    return ''

def _frame(p):
    # An explicit border prevents a row wrap at x=0 or x=15.
    return 'M'*18+''.join('M'+p[i:i+16]+'M' for i in range(0,256,16))+'M'*18

def _volume(family,name,p,game):
    """Relight a surviving pose without replacing unusual bodies or effects.

    Work on the existing painted regions, not bounding boxes. A distinct
    one-pixel mark can be a tooth, a glint, a gear, a spot, a crown jewel,
    or the eye itself. Preserve those and single-pixel veins. Relieve the
    *broad* fills, lift black feelers and legs, and separate the belly from
    the near limbs with a dark seam. Preserve every source ink.
    """
    q=list(p)
    counts=Counter(p)
    edge=_frame(p)
    field=[i for i,c in enumerate(p) if c not in 'MA']
    if not field:field=[i for i,c in enumerate(p) if c!='M']
    if not field:return p
    left,right=min(i%16 for i in field),max(i%16 for i in field)
    top,bottom=field[0]//16,field[-1]//16
    mid=(left+right)//2
    width=right-left+1
    height=bottom-top+1
    # Keep the unusual clock, shoe, prop, and display miniatures intact.
    # No body-plan marks on them even when their symbol belongs to a beast.
    prop=(family=='worm_tail' or bool(_SHOE.search(name) and 'water moccasin' not in name))
    if prop:family='prop'
    stripe='striped' in name or 'tiger' in name or 'tabby' in name
    spotted='spotted' in name or 'leopard' in name or 'jaguar' in name
    accent=_accent(name)
    cool=family in _FISH or family in _HARD or family in ('snake','lizard')
    pale=counts['N']+counts['O']+counts['Z']>len(field)*.50
    dark=sum(counts[c] for c in 'RSJYEV')>len(field)*.54
    def dab(i,c):
        was=q[i]
        if counts[was]<=1 or was==c:return
        counts[was]-=1
        counts[c]+=1
        q[i]=c

    # The keyline is lit only on the exposed advancing plane. A narrow
    # black appendage should remain legible on a dark floor. Keep corners
    # and drop-side ink dark so this also works on a bright tile.
    for i,c in enumerate(p):
        if c=='M':continue
        y,x=divmod(i,16)
        j=(y+1)*18+x+1
        l,r,u,d=edge[j-1],edge[j+1],edge[j-18],edge[j+18]
        if c=='A':
            if u=='M' and d=='M' or r=='M' and l=='M':
                if l==r==u==d=='M':continue
                dab(i,'P' if dark and cool else 'Q' if dark else 'R')
            elif u=='M' and d not in 'AM' and (r=='A' or l=='A'):
                dab(i,'P' if dark and cool and x<=mid else 'R')
            elif l=='M' and r not in 'AM' and x<=mid and y<=top+height*2//3:
                dab(i,'R')
            elif u==l=='M' and (r!='M' or d!='M'):
                dab(i,'R')
            continue
        if counts[c]<=3:continue
        near=(l,r,u,d)
        same=near.count(c)
        # A single eye or ear point is already drawn. Follow only the
        # body masses and the continuous rows of wing, shell or fur.
        if same<1:continue
        shade,half,lit=_RAMPS[c]
        if family in _FUR and c in 'JK':lit='L' if c=='K' else 'X'
        if c in 'NZOH' and pale:
            shade='P' if cool else 'Q'
            lit='N'
        lit_edge=u in 'MA'
        in_light=l in 'MA'
        underside=d in 'MA'
        back=r in 'MA'
        if underside and (u==c or same>=2) and not lit_edge:
            if shade=='A' and not back:shade='R'
            dab(i,shade)
        elif lit_edge and (in_light or x<=mid or l==c):
            # Avoid an unbroken white line on a long back.
            if in_light or l!=c or (r==c and edge[j-19] not in 'AM'):
                dab(i,lit)
            elif l==r==c:
                dab(i,half)
        elif back and (l==c or same>=2) and not in_light:
            dab(i,shade)
        elif in_light and same>1 and not underside:
            dab(i,lit if cool else half)
        elif same>=3:
            # Registration of broad surfaces follows each anatomy.
            # Hatch patterns are anchored to the painted mass, not the tile.
            a=x-left
            b=y-top
            if family in _FUR:
                if stripe and x>=mid and b<height*3//5 and (a+b//2)%3==0:
                    dab(i,'R' if c in 'RAY' else shade)
                elif spotted and x>=mid and a%3==1 and b%2==0:
                    dab(i,shade)
                elif b==height*2//3 and x<mid+1:
                    dab(i,'O' if c in 'KJXL' else half)
            elif family in ('worm','snake','lizard'):
                if (a+b//2)%4==2:dab(i,shade)
                elif (a+b//2)%4==1:dab(i,half)
            elif family in _FISH:
                if b==height//2 and a>width//3:dab(i,lit if c in 'BVEP' else half)
                elif b==height//2+1 and a>width//3:dab(i,shade)
            elif family in _HARD:
                if x==mid-1 and y<=top+height*2//3:dab(i,lit)
                elif x==mid and y<=top+height*2//3:dab(i,shade)
            elif family in ('bat','cockatrice') and x>mid:
                if (a-b)%4==0:dab(i,shade)
            elif family=='trapper' and abs(x-mid)==b//2:
                dab(i,shade)

    # Keep the source's named inks. A directed highlight on the upper
    # curve of the thickest mass is preferable to a random corner sparkle.
    def reflection(i):
        y,x=divmod(i,16)
        j=(y+1)*18+x+1
        around=[edge[j+d] for d in (-1,1,18,-18)]
        return (sum(c not in 'MA' for c in around),around.count(p[i]),-y,-abs(x-mid))
    candidates=[i for i in field if counts[q[i]]>1 and p[i]!='A']
    if not candidates:candidates=[i for i in field if counts[q[i]]>1]
    candidates.sort(key=reflection,reverse=True)
    if candidates and game not in q:dab(candidates[-1],game)
    if candidates and accent and not prop:
        i=candidates[0]
        if reflection(i)[1]>=2 and counts[q[i]]>2:
            dab(i,accent[-1])
            if i%16 and p[i-1]==p[i] and counts[q[i-1]]>2:dab(i-1,accent[0])
    if q==list(p) and candidates:
        i=candidates[0]
        dab(i,_RAMPS[p[i]][-1])
    return ''.join(q)

_NOTES={
    'ant':'Chitin highlights and leg separation',
    'xan':'Reflective shell seam and lifted feelers',
    'spider':'Dorsal glints and leg separation',
    'cockatrice':'Gloss and shading along the flight feathers',
    'dog':'Back, forechest and undercoat relief',
    'feline':'Shoulder relief and coat markings',
    'rodent':'Side lighting beneath the haunches',
    'eel':'Wet sheen and side stripe',
    'flyfish':'Light along fins and flank',
    'bat':'Flight edges and folded membrane',
    'snake':'Scale bands and belly relief',
    'lizard':'Scale shading and separated limbs',
    'quadruped':'Coat light and separated feet',
    'unicorn':'Light on the back and forechest',
    'worm':'Rim light and raised segments',
    'worm_tail':'Special display or worm segment edge contrast',
    'rustmonst':'Carapace seam and extremity contrast',
    'piercer':'Chiselled hanging facets',
    'trapper':'Relief on folded edges',
}

# Only replace the families of poses that lost a diagnostic feature at
# tile scale. Each body has its own mount points for the muzzle, trailing
# brush, wings and limbs. Existing single-species paintings take precedence.
from zlib import crc32
from functools import lru_cache
import gzip
import json
from pathlib import Path
from monster.paws import Canvas
from monster import traits

_COATS = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', (
    'RQP','EBZ','KCH','YDC','SEB','VFG','FGH','XHN','SIU','JKX','JKL',
    'KLO','MMP','PZN','QON','RPZ','RQN','RQP','RST','STU','YUL','RVW',
    'VWZ','KXH','RYU','PZN'
)))

def _finish_animal(c,source,game,n):
    # Keep the old enamel colors and ANSI cue in an unbroken flank band.
    # Put these only on the body surface, never over the eye, teeth or rim.
    colors=traits._palette({'color':ANSI.index(game)},re.findall('[a-z0-9]+',n),set(),False)
    coat=next((k for k in colors['inks'] if k in source),game)
    dark,base,light=_COATS[coat]
    face='H' if coat in 'AREDFIJSTVY' else 'N'
    lookup=dict(s=dark,b=base,h=light,e=face)
    surface=[i for i,k in enumerate(c.p) if k in 'bsh']
    c.p=[lookup.get(k,k) for k in c.p]
    c.outline()
    have=Counter(c.p)
    inks=[k for k in dict.fromkeys(game+source) if not have[k] and k!='M']
    if inks:
        surface.sort(key=lambda i:(abs(i//16-8+(i%16-8)*.45)+.28*abs(i%16-8),i))
        for i in surface:
            k=c.p[i]
            if have[k]<2:continue
            have[k]-=1
            c.p[i]=inks.pop(0)
            if not inks:break
        if inks:raise ValueError('Missing flank area for pigments '+str(inks))
    return c.tile()

# Each leg joins the lower edge of the rib cage. The far pair are in
# shadow. The stepping, pawing and bounding paws must remain separated.
_FRONT=(
    'bb..s/b...s/b...s/hh.ss',
    '..bb.s/..b.s/.b.s/hh.ss',
    '..bb.s/.bh..s/b....s/hh..ss',
    '.bb.s/b...s/.bb..s/...s.ss',
    '..bb.s/.b...s/b...s/hh.ss',
    'bb.s/b..s/.b..s/hh..ss',
    '.bb.s/.b.s/b..s/hh.ss',
    '..bb.s/.b....s/hh.....s/......ss',
)
_HIND=(
    's.bb/s..b/s..b/ss.hh',
    's.bb/.s..b/..s.b/.ss.hh',
    's.bb/s.b/s..b/s..hh',
    's.bb/.sb/.s.bb/ss..hh',
    's.bb/s..bb/.s...b/ss..hh',
    's.bb/.s..b/..s..b/..ss.hh',
    's.bb/s.b/..bb/..hh',
    's.bb/.s..b/s...hh/ss',
)
_BRUSH=(
    '...h/..hb/..bb/.bbs/bbs',
    '..hh/.bbh/bbs/b',
    '.hh/hbbh/b.bs/b..s',
    'bbh/.bbh/..bb/...s',
    '..h/.hbh/.bbh/..bs/.bs/bb',
    '.h../.bh./..bh/..hb/.bbs/bb',
    'bb/.bb/.hbb/..bs/..s',
    '...h/..bb/.bbs/bbs/b',
    'hh./.bb/..bb/..bs/.bs/bb',
)
_DOG_HEAD=(
    '...h.b/..hbhb/..beAb/.hbbbs/AOOObb/..OObs',
    '..h..h/..bhhb/.beAbb/Abbbbs/.OOObb/...Obs',
    '....h./..hbbh/.heAbs/hbbbbb/AOObbs/..OObb',
    '...h../..hbhh/..eAbb/.bbbbs/AOOObb/..bbs',
    '.h...b/.bhhhb/.beAbb/bbbbbb/AOOObs/..Obbs',
    '....h/..hbb./.hbeAb/.bbbbb/AOOObb/..bObs',
)
_HORSE_HEAD=(
    '..h..b/..bbsb/.heAbss/.bbbbbs/hbbsbbs/AOs.bbs/....bbs/....hbb',
    '...b.b/..hbbss/..eAbbs/.hbbbbss/.bbs.hbs/AOb..hbs/.....bbs/....hbb',
    '....h/...bhs/..hbAbss/.hbbbbbs/AObb.bbs/.Os..bbs/.....bbs/....hbb',
    '..h.b/..hbhs/.heAbbs/.bbbbbs/AObs.bss/.ss..bbs/.....bbs/....hbb',
)
def _stride(c,species,n,z):
    horse=species=='horse'
    heavy=species in ('boar','bear')
    cub=bool(re.search(r'\b(?:pup|cub|baby|little|petty|small)\b',n))
    level=10 if horse or heavy or cub else 9
    front=_FRONT[z%len(_FRONT)]
    rear=_HIND[(z//11)%len(_HIND)]
    c.stamp(1+z//37%2 if heavy else 2,level,front)
    c.stamp(7+z//41%2 if heavy else 8,level,rear)
    if heavy:
        c.stamp(4,5,('..hhhhh/.hhbbbbbh/hbbbbbbbbh/bbbbbsbbbs/bssbbbbbbs/bs.sss.bs',
                     '..hhhh/.hhbbbhh/hbbbbbbbh/bbbsbbbbbs/bbbbbbbbbs/bs.sss.bbs',
                     '...hhhh/..hbbbbhh/.hbbbbbbbh/bbbbbbsbbh/bbsbbbbbbs/bs.sss.bs')[z%3])
        if species=='bear':
            c.stamp(1,3+z//19%3,(
                '.bb..hh/.hbhhbh/.beAbb/.bbbbbb/AOObbb/.OObbs/..sssb',
                '..hh..b/..bbbbh/.hbeAbb/.bbbbbb/AAOObbs/.OOObb/..sbb',
                '.hh..hh/.bhhhbh/hbAbAbh/bbOAOOb/sbOOObs/.sbbbs')[z//7%3])
            c.stamp(13,6+z//29%2,'hb/bs' if z%2 else 'h/s')
            return 'Round-eared bear with a high shoulder, a pale muzzle and heavy paws'
        c.stamp(1,4+z//7%2,(
            '...h.b/..hbhbs/..eAbb/bbbbbb/LLNbbbs/LUNNbs/..sss',
            '...b../.hhbbhs/.beAbb/.bbbbb/NbbNbbs/LLNNss/LUs',
            '.b..b/.hhhbs/.beAbb/.bbbbb/LLbNbb/LUNNbs/..ss')[z//5%3])
        c.stamp(12,4,'..b/.hs/bs' if z%2 else '.hh/.sb/b')
        return 'Bristled boar with an upturned ivory tusk and a blunt snout'
    brush=_BRUSH[(z//29)%len(_BRUSH)]
    # Some brushes start at the root, others at the tip.
    y=7 if horse else 6
    c.stamp(11,y if brush[0]=='b' else y+2-len(brush.split('/')),brush)
    # Mount the tail root to the rump even in the highest sweep.
    if horse:
        c.stamp(4,9,'bb/bb')
        c.stamp(5,6,('hh.hhbh/bbhbbbbb/bbbbsbbb/bbbsbbbs/bs.ss.bs',
                     'hh..hhh/bbhhbbbh/bbbbbbbh/bbbsbbbs/bs.ss.bs',
                     'hhhhhh/bbbbbbhs/bbbbsbbb/bbbbbbbs/bs.ss.bs')[z//5%3])
        c.stamp(1,1+z//7%2,_HORSE_HEAD[z//13%len(_HORSE_HEAD)])
        if 'winged' in n or 'pegas' in n:
            c.stamp(8,1,('.....NZ/....NNP/..NNZPZ/.NNZPZ/NZPZZ/ZPPZ/PP',
                         '.Z.N.Z/.NNNNZ/NNZPZ/NZNP/ZPPZ/PP',
                         '...ZNZ/..ZPZ/.ZNZPP/ZNZPP/ZPP/PP')[z//31%3])
            if 'unicorn' in n:c.path('X',1,1,3,3)
            return 'Flying horse with long layered pinions rising above the withers'
        return 'Long-necked horse with an arched mane, switch tail and separate hooves'
    if cub:
        c.stamp(4,7,'hhh.hhh/hbbhbbbh/bbbbbbbb/bs.sssbb')
        c.stamp(1,4,'.h...b/.bhhhb/.beAbb/hbbbbh/AOOObbs/.OOObb/..Obs')
        return 'Young canine with upright ears, pale chin and compact barrel'
    c.stamp(4,5,('hh...hh/hbhhhbbh/bbbbbbbbh/Obbsbbbbs/bs..ss.bs',
                 '.h..hhh/hbhhbbbh/bbbbsbbbs/OObbbbbbs/bs.sss.bs',
                 'hh....h/bhhhhhbh/bbsbbbbbh/Obbbbbsbs/bs..ss.bs',
                 '..h.hhh/hhbhbbbh/bbbbbbbbs/Obbsbbbs/bs.sss.bs')[z//17%4])
    c.stamp(1,2+z//3%3,_DOG_HEAD[z//23%len(_DOG_HEAD)])
    if species=='hound':
        c.stamp(5,4+z//3%3,('sb/bb/s','sb/bbs/.s','sh/bb/ss/.s')[z//7%3])
        c.stamp(4,8,'YYYX' if 'real ' in n else 'RRP')
        return 'Long-eared hunting hound with a narrow waist, collar and bounding paws'
    return 'Sharp-eared wolf with a dark nose, pale throat and a swept brush'

# Curl the outer feelers back toward the head, leaving negative space
# above the carapace. The rear feeler and tail move independently.
_FEELER=(
    '..hh/.h..b/.b..b/..s.b/...s',
    'hh/h.h/.b.h/..b.b/...s',
    '.hhh/h...b/b...b/.s.b/..s',
    '...hh/..h.b/..b/..s/...s',
    'h.h/.bhb/..b.b/..s.b/...s',
    'h..h/h...h/.b.b/.b.b/..ss',
    '.hh/h.b/.sb/..b/..s',
    '...h/..hh/.b.b/b..b/.ss',
)
@lru_cache(maxsize=1)
def _shell_profiles():
    # Identify this anatomy by the original art brief. This also covers
    # unusual generated names, while excluding shoes, vehicles and people.
    out=set()
    for book in ('ordinary','reviews'):
        path=Path(__file__).with_name('monster')/(book+'.json.gz')
        with gzip.open(path,'rt',encoding='ascii') as f:
            out.update(v['name'].casefold() for v in json.load(f).values()
                       if v['family']=='rustmonst' and v['note'].startswith('Forked feelers,'))
    return out

def _shell(c,n,z):
    c.stamp(1,1+z%2,_FEELER[z//7%len(_FEELER)])
    c.stamp(6,1+z//5%2,tuple(s[::-1] for s in _FEELER[z//11%len(_FEELER)].split('/')))
    c.stamp(3,5,'bb..bb/.b..b')
    c.stamp(11,8,'bs/b')
    c.stamp(10,4+z//13%3,('...hh/...bb/..bb/.bs/bs',
                              '..hh/.h..b/b..bs/..bs/bbs',
                              '...h/..hb/.hb/bb',
                              '....h/...bb/..bb/.bb/bs',
                              '.h.h/.bhb/..hb/.bb/bs',
                              '...h/..hb/..sb/.bs/bs')[z//17%6])
    c.stamp(1+z//31%3,9+z//37%2,('..b..s...b/.b...s....b/b...s.....b/b..ss.....bb',
                 '..b..s..b/..b...s..b/.b....s...b/hh...ss..bb',
                 '..bb..s.bb/.b...s...b/.b..s...b/h..ss..hh',
                 '..bb.s..b/.b...s...b/b....s....b/...ss.....hh',
                 '..b..s...b/.b....s..b/.b....s.b/.hh...s..bb')[z//23%5])
    c.stamp(1+z//41%2,5+z//19%2,('..hhh.hhh/.hbhhbhbbh/hbeAbbshbbh/bbbbbhbsbbs/.OObbbsbbs/..sbs.sbs',
                           '...hh..hhh/..hbbhhbbbh/.hbeAbbshbb/hbbbbbhsbbs/OObbbsbsbs/..sbs.sbs',
                           '..hh..hhh/.hbhbhbhbh/.beAbbshbbs/hbbbbbbsbbh/OObbssbbbs/..ss..sbs')[z//29%3])
    if z//47%3==1:
        c.stamp(9,4+z//19%2,'..h/h.h/hbh')
    elif z//47%3==2:
        c.stamp(1,7+z//19%2,'hh/O..A/.OO')
    if 'flying' in n:
        c.stamp(9,2,'...ZZ/..ZNZ/.ZNZ/ZZP/ZP')
    if 'enchant' in n:
        c.stamp(1,8,'..b/.bb/hb/b/b.h/.b')
        return 'Disenchanter with paired feelers and a long curled proboscis'
    return 'Armoured rust beast with two arching feelers, raised tail and hooked feet'

# Splayed feet and a tail that visibly doubles back are more legible than
# a solid wedge at this resolution. Reserve the lower half of the tile
# for toes and the throat. A newt gets a blunter head and smoother back.
def _reptile(c,n,z):
    c.stamp(8,2+z//17%3,(
        '..hhh/.h..bh/....sb/....bh/...hb/.hbb/bs',
        '....hh/...bhb/.....b/....bh/...bb/.hbh/bb',
        '....h/....hb/.....b/....hb/..hhbs/.bbs/bb',
        '...hh/..h..h/.b..sb/....hb/..hhbs/.bbs/bb',
        '.h.../..h../...hb/...bh/..hb/.hb/bb',
        '.....h/....hb/..hhbs/.hbs/bb',
        'h.hhh/.b..bh/..bbhb/....ss/..hhb/.bbs/bb',
    )[z//5%7])
    c.stamp(3,4+z//13%2,(
        'h.b..s..h/.b....hs/..b...b/..s...s',
        'h...s.h/hb...b/.b....s/..s...s',
        '...bh..s.h/..b.....s/..b....s/..s...s',
        '.h...h.b/bb....b/.b...b/..s..s',
        '.h.b...h/bhb...bs/..b...s/..s...s',
    )[z//23%5])
    c.stamp(4,7+z//29%2,(
        'hhh.hhh/bbhhbbbh/bshbbhbb/Obbssbbs',
        'hhhhhhh/bhbbbbhh/Obhbhbbs/.ss.ssb',
        'hh..hhh/hbhhbbbh/bhbbbbbs/Obbssbb',
    )[z//11%3])
    if 'newt' in n:
        c.stamp(1,6+z//3%2,('.hhh/hbeAb/bbbbbh/Obbbs',
                             '..hh/.heAb/hbbbb/ObObs','..hhh/.hbeAb/bbbbbb/OOObs')[z%3])
    else:
        c.stamp(1,5+z//3%3,(
            '..hh./.heAbh/hbbbbb/AAAOss/OOObs',
            '...h.h/..heAb/.hbbbb/bbbbs/OOObs',
            '...hhh/.hbeAb/hbbbbb/AAOObs/OOObs',
            '..h.h/.heAbh/hbbbs/OAbbb/.OObs',
        )[z//19%4])
    c.stamp(2,10,(
        '...b..bs/..b.....b/.b......bs/h.h....h.h',
        '..bs...b/.b......b/hbh....b.b/.......h',
        '...bs.bb/....b...b/...b....hb/..h.h..h..h',
        '..b...bs/.b...b/bb...bb/h.h.h.h',
        '..b....b/..bb..bb/..b.....b/.h.h...h.h',
    )[z//31%5])
    return 'Low amphibian with splayed toes and a ribbon tail' if 'newt' in n else 'Long-tailed lizard with a lit jaw, bent legs and splayed toes'

def _glide(c,n,z):
    c.stamp(4,1,(
        '......NZ/....NNZP/..NNZPZ/.NZZPP/.ZPZP/PPP',
        '...NZ/..NZPZ/..ZZPPP/.NZPZPZ/NZPPZP/ZPZP',
        '.....NZ/....NZP/...NZPPZ/..NZPZP/.NZPPZ/ZPPP',
        '..N/...NZ/..NNZZ/.NNZPZP/NZPZPPZ/ZZPPP',
        '....NNZ/...NZP/..NZPP/.NZPPZP/NZZPPZ/PPP',
    )[z//7%5])
    c.stamp(10,4+z%3,(
        '....h/...hb/..hbb/.bhs/..sb/...bh/....b',
        '...hh/..hbb/.hbs/bb/.sb/..hb/...hh',
        '....h/...bh/..bh/.hs/.bh/..sb/...bb',
    )[z//11%3])
    y=6+z//3%2
    c.stamp(1,y,(
        '..hhhhh/.hbeAbbhhh/hbbbbbbbbbbh/sbbsshhhbbb/.OONNOOss/..sOs',
        '...hhhh/..heAbbhhh/.hbbbbbbbbb/hbsbhhhhbbbs/.OONNOOsss/..ssO',
        '..hhhh/.heAbbhhh/hbbbbbbsbbbb/sbshhhhbbbs/ONOOOObbs/...ss',
    )[z//5%3])
    c.stamp(5,8+z//19%2,(
        'hZZ/ZZZP/.ZPZP/..PPPP/....PZ',
        '.hZZ/.ZPPZ/.ZPZP/..PPZZP/...PP',
        'hZZZ/ZZPZZ/.ZPPZP/..PPZP/...PPZ',
        'hZZ/ZZPP/ZPZP/.PPP/..PZ/...P',
    )[z//17%4])
    if 'piranha' in n:c.stamp(1,y+3,'ANANA/.ONO')
    if 'bone' in n or 'skeleton' in n:c.stamp(6,y+1,'O.O.O/NNNNN/O.O')
    return 'Leaping fish with a forked tail and two extended translucent flight fins'

def _potato(c,n,z):
    c.stamp(4,10,('bb..s/b...s/.b..s/hh..ss','bb.s/b..s/b...s/hh..ss','b..s/.b.s/..b.s/.hh.ss')[z//3%3])
    c.stamp(4,2,('..hhh/.hbbbh/hbbbbbh/LeAbAL/LOLLKO/.LLLJ',
                 '...h/..hbh/.hbbbh/bbbbbbb/LAOALJ/.LLLJ',
                 '.h...h/.bhhhb/hbbbbbb/LeAbAJ/.LLLK')[z//5%3])
    c.stamp(3,7,'..hhhh/.hbbbbb/bbbbsbbs/bbXRRXb/.ssbss')
    c.stamp(1,7+z%2,'..b/.b/bb/LL')
    c.stamp(8,5+z//11%3,('KH..X/.XKK/.JJK/.XKXK/XLXKLK/KXKKKJ/KJJJJJ/.JJJJ',
                             '.XK.K/..JX/..JJ/.XKXK/.KKXKJ/XKXXKKJ/KJKJKJJ/.JJJJ',
                             '.KXKX/..JK/.XXKK/KXKLKK/KJKXKJ/.JJJJ')[z//7%3])
    if 'old' in n:c.stamp(5,6,'OOO/.OO/.Q')
    return 'Hooded potato carrier, both hands supporting a tied burlap sack'

def _obelisk(c,n,z):
    y=4 if 'little' in n else 1
    c.stamp(5,y,'..O/.PQR/PQQRR')
    for j in range(y+3,12):c.stamp(5,j,'hbsAR')
    c.stamp(4,12,'QQQQRRR/RRRRRRR')
    if 'reflection' in n:c.stamp(3,3,'Z/NN/ZNZ/.ZNNZ/..ZZZN/...ZZNZ/....ZNNZ/.....ZZZ/......NZ')
    if 'refraction' in n:
        c.stamp(2,3,'N/NZ/.NZ/..NZ/...NW/....WB/.....BT/......TI/.......I')
        c.stamp(9,5,'..H.H/.X.X/XXX/.I.I/..T.T')
    if 'inversion' in n:
        c.stamp(3,10,'PPPQQRRRR')
        c.p=c.p[::-1]
    if n=='black obelisk':c.stamp(3,13,'RQQQQQRRR/RRRRRRRRR')
    return 'Faceted black obelisk on a stepped plinth'

def _flytrap(c,n,z):
    c.stamp(4,5,('...b/..bb/.bb/.b/..b/..bb/...b/...b',
                 '.b/.bb/..bb/...b/...b/..bb/..b/..b',
                 '..b/.bb/.b/.b/..b/...b/...b/..b')[z%3])
    c.stamp(1,8+z//5%2,('GHG.......GGF/.FGGF...GGFF/.FFGF..FF/...FFF.F/....FFF/..FFF.FFF',
                          '..GG.......G/GFGGF....GGF/.FFFFG.FGGFF/...FFF.FFF/....FFF.F/..FF..FF',
                          'G..........GG/FGG.....GGGGF/.FGG..FGFFF/..FFF.FFF/....FFFF/...FF.FFF')[z//7%3])
    c.stamp(1,1+z//11%2,('......hhhh/....hbbbbbh/..hbbbbbbbs/.ONANANANss/NAAAAAAAAYs/.ONANOANAbs/..hbbbbbs/...ssss',
                            '.....hhh/....hbbbh/..hbbbbbbh/.ONANANbbs/NAAAAAAYss/..NONONAbs/.hbbbbbbs/...ssss',
                            '..hhhhhh/.hbbbbbbh/hhANANANbs/NAAAAAYbss/.NANONAbsh/..bbbbbh/....sss')[z//13%3])
    return 'Carnivorous plant with a toothed jaw above a bent stalk and broad leaves'

def _spider(c,n,z):
    # Draw the four pairs from the body outward. Avoid horizontal bars
    # joining all the feet together at the edge of the tile.
    stance=z%3
    for side in (-1,1):
        x=7 if side==-1 else 8
        tilt=(z//(7 if side==-1 else 11))%3
        spread=(z//(13 if side==-1 else 17))%3
        ankle=(z//(19 if side==-1 else 23))%3
        knee=(z//(29 if side==-1 else 31))%3
        c.path('b',x+side,6,x+side*(2+ankle),4,x+side*(3+spread),1+tilt)
        c.path('b',x+side,7,x+side*4,4+tilt,x+side*6,3+spread+ankle)
        c.path('b',x+side,8,x+side*(3+knee),7+stance,x+side*6,8+tilt+knee)
        c.path('b',x+side,9,x+side*(3+spread),11,x+side*(3+ankle),12+knee)
        c.dot(x+side*(3+knee),7+stance,'h')
        c.dot(x+side*4,4+tilt,'h')
    c.stamp(4,2+z%3,('..hhh/.hhbbh/hhbbbbh/bbbbsbs/sbbbbbbs/.ssbss',
                        '...hh/..hbbh/.hbbbbh/.bbbsbs/.sbbbss/..sss',
                        '..hhhh/.hhbbbh/.hbbbbs/.bbbbbs/..sbbss/...ss')[z//5%3])
    c.stamp(5,7,'..bbb/.bssbb/beAAbeb/sbbbbbs/.O..O')
    if 'widow' in n:c.stamp(6,4,'DDD/.D/DDD')
    return 'Spider with four bent pairs of legs, a rounded abdomen and pale fangs'

def _ant_profile(c,n,z):
    c.stamp(1,2+z%3,('h...h/.b.b/..b','..h..h/..b.h/..bb','h...hh/.bb.b/...b','h...h/hb...b/..b.b/..bb')[z//11%4])
    c.stamp(2,9,('..b..b..b/.b..b....b/b...b.....b/h..h......h',
                 '..b.b..b/.b...b..b/b....b...b/....s....s',
                 '..b..b..b/.b..b....b/.b..b.....b/h...s.....s',
                 '..b..b...b/..b...b...b/.b....b....b/h....s.....s')[z//17%4])
    c.stamp(1,5+z//5%2,('.hhh/hbeAb/bbbbb/ssbss/s..s','..hh/.hbeAb/hbbbb/ssbbs/.s.s','..hh/.heAb/hbbbbs/bbsss/s..s')[z//7%3])
    c.stamp(5,6+z//13%2,'..hh./.hbbhb/bbbbbbs/.sbs')
    c.stamp(10,4+z//3%4,('.hhh/hhbbh/bbbbs/sbbs/.ss','..hh/.hbbh/hbbbs/bbbbs/.sss','.hhh/hbbbh/bbbbs/.sss')[z//19%3])
    # Let the petiole show on both sides of the thorax.
    for x in (5,10):
        for y in (6,7,9):
            if c.get(x,y) in 'hbs':c.dot(x,y,'s' if y==7 else 'A')
    c.stamp(3,7+z//5%2,'eA')
    c.path('b',4,4+z%3,4,6)
    c.dot(3,5,'b')
    if z%2:c.path('s',11,8,11,10)
    else:c.path('s',11,8,10,9)
    return 'Worker ant with bent feelers, paired jaws and a raised oval gaster'

def _cat(c,n,z):
    lion=n.endswith('lion') and 'mountain' not in n
    tiger=n.endswith('tiger')
    c.stamp(2,10,_FRONT[z%len(_FRONT)])
    c.stamp(8,10,_HIND[z//7%len(_HIND)])
    c.stamp(10,2+z//11%2,(
        '..hh./.b..b/....b/....b/...s/..s/.s',
        '...hh/..b.b/..s.b/....b/....b/...s/..s',
        '..hh/.b..b/.ss.b/....b/...b/..b/.s',
        '....h/...bh/..b/..b/...b/...b/..s',
        '...hh/..b/..b/...b/....b/...s/..s',
    )[z//13%5])
    c.stamp(4,6,(
        'hh.hhhhh/hbhbbbbbh/bbbbsbbbb/Obbbbbsbs/.s.Os.sbs',
        'hh...hhh/bbhhhbbbh/bbbbbbbbb/Obbbsbbbs/bs..Os.ss',
        'hhh.hhh/bbbhbbbh/bbbbsbbbh/Obbbbbbbh/bs.Os.bbs',
    )[z//17%3])
    if lion:
        c.stamp(1,2+z//19%3,(
            '..sbsb/.shhhbs/sbhbhhbs/sbeAAebs/sbONXObs/sbOLOObs/.sbbsbs/..sss',
            '...sbsb/..bhhhbs/.sehAbhb/OObbbbhbs/.OOOLbbs/..bbbsbs/..sbsbs/...ss',
            '.sb.bbs/.bhhhbh/sbeAbeh/sbhbAhbs/sbONNObbs/.sbOObbs/..sbbbs/...sss',
        )[z//23%3])
        return 'Lion with a fan of mane around the muzzle and a tufted tail'
    if tiger:
        c.stamp(7,6,'R..R.R/.R.R.s/.s..R/..R..s')
    elif n.endswith(('jaguar','leopard')):
        c.stamp(7,7,'R..R.R/.R../...R.s')
    c.stamp(1,3+z//3%3,(
        '.h...h/.bhhhb/.beAeb/hbbXbb/OONLNO/.bbObs',
        '..h..b/..bhhh/.heAbb/hbbbbb/OOOLbs/.OOObb/..Obs',
        '.h..h/.bhhbb/heAbAb/bbLObb/ONNObs/.bObs',
        '...h.b/..hbhb/.heAbb/hbbbbb/OOObs/.OObs',
    )[z//5%4])
    if 'tooth' in n:
        c.stamp(2,8,'N..N/N..N/O..O')
        return 'Barred hunter with two long ivory canines and a curved tail'
    return ('Striped hunting cat with white cheeks and a curved tail' if tiger else
            'Big cat with lit whisker pads, a narrow flank and a long upturned tail')

def _rodent(c,n,z):
    mouse=n.endswith('mouse')
    c.stamp(9,2+z//3%4,(
        '..UUU/.L...U/.....U/.....L/....U/..UL',
        '..LL/.U..U/.....U/.....U/....L/..LL',
        '....U/.....U/.....L/.....L/....U/.UUL',
        '..ULU/...U/....U/.....U/....L/..LL',
        '...LL/..U..L/..U..U/.....U/....L/.ULL',
        '.U/..L/...U/....U/....L/..LL',
    )[z//5%6])
    c.stamp(4,6+z//7%2,(
        '..hhhh/.hhbbbh/hbbbbbbh/bbbbsbbs/Obbbbsbs/.ss.bs',
        '...hhh/..hbbbh/.hbbbsbh/bbbbhbbs/Obbbbsbs/.ss..ss',
        '..hhh/.hbbbh/hbbbbbhh/bbsbbbbb/Obbbbbs/.ss.ss',
    )[z//11%3])
    c.stamp(10,7,'UL/U')
    c.stamp(2,4+z//13%3,(
        '.hhh/hLUbh/hUUb/.bbs',
        '..hh/.hLUh/.hUUb/..bs',
        '.hh/hLUb/hLUb/.bs',
    )[z//17%3] if mouse else ('.hh/.hUb/.bs','..hh/.hUb/..ss','...h/.hUb/.bb')[z//17%3])
    c.stamp(4,6,'b/b/b')
    c.stamp(1,7+z//23%2,(
        '..hh/.heAb/hbbbb/UOObb/..Obs',
        '...hh/..eAbb/.hbbbb/UOObbs/.Obs',
        '..hhh/.heAbb/hbbbbb/UOObb/.Obs',
    )[z//19%3])
    c.stamp(3,11+z//29%2,('..s...s/.LL..LL','..s....s/..L...LL','.s....s/LL....LL')[z//31%3])
    return 'Round-eared rodent with a pointed pink nose and bare curling tail'

def _fish(c,n,z):
    if n.endswith(('flatfish','flat fish','flounder')):
        c.stamp(1,4+z%2,(
            '....hhhhh/..hhbbbbbh/.heAbbhbbbs.h/hbbeAbbssbbhb/bbbbbbbbbbbsb/.Obbbbsbss..s/..sssss',
            '...hhhh/..hbbbbhh/.heAbbbbhh..h/hbbbeAbbbhbhs/.bbbbbbbbbs.s/..OOOObbs/...sss',
            '....hhhh/..hhbbbhhh/.hbeAbbbbbs.h/hbbbbbeAbbbhb/bbbbbbbssb..s/.OOObbbs/..sss',
            '....hhhhhh/..hhbbbbbbh/.heAbbshhbbsh/hbbbheAbbbbhb/.bbbbbbbbs..s/..OObbsbs/...sss',
        )[z//5%4])
        return 'Flatfish with its two eyes on one side and a low fringe fin'
    c.stamp(10,4+z//7%3,(
        '...hh/...bh/..bb/.bs/..bb/...bh/....h',
        '..hhh/..bb/.bs/bs/.bb/..bb/..hhh',
        '....h/...hb/..bb/.bs/..bs/...b/...hh',
        '...hh/..hb/.bb/bs/.bb/..hb/...hh',
    )[z//11%4])
    c.stamp(4,4+z//17%2,(
        '...h/..hbh/.hbbbhh',
        '.h.h.h/bhbhbh/bbbbbb',
        '...hhh/.hhbbh/hbbbsbh',
        '...hh/.hhbh/bbbbbs',
    )[z//13%4])
    c.stamp(1,6+z//19%2,(
        '..hhhhhhh/.heAbbbbbhh/hbbbbshbbbbh/bbbbhbhbbbs/Obbbbhbbs/.OONOObs/..ssss',
        '...hhhhhh/..heAbbbbhh/.hbbbbshbbb/bbbbbsbhbbbs/.OObbbhbs/..ONObs/...ss',
        '..hhhhhh/.heAbbhsbh/hbbbbshbbbh/bbbbsbbhbbbs/OObbbhbbbs/..OOOOs/...sss',
    )[z//23%3])
    if n=='catfish':
        c.stamp(1,10,'OOO/P.PP/P...P/.P...P')
        return 'Broad-faced catfish with trailing barbels'
    if 'goldfish' in n:c.stamp(7,10,'hh.bb/hbb..bh/.b....h')
    return 'Round-bodied fish with a gill plate, a low dorsal fin and a forked tail'

def _frog(c,n,z):
    c.stamp(2,3+z//5%2,(
        '..hh...hh/.heAb.heAb/.hhbhhhbhb/hbbbbbbbbbh/bbAAAAAAAbb/.ONNNNNNOb/.bOOOOOObs',
        '.hhh...hhh/.heA...Aeh/.hbhhhhhbh/hbbbbbbbbbh/bAAAAAAAAbs/.ONNNNNNOs/..OOOOOOs',
        '..hh..hhh/.heb..Aebh/.hhbhhhbhb/hbbbbbbbbbh/bbAAAAAAAbs/.OONNNNNOs/.bOOOOOObs',
    )[z//3%3])
    for sign in (-1,1):
        x=3 if sign<0 else 12
        lean=(z//(7 if sign<0 else 11))%3
        c.stamp(x-1,7+lean,('hh/hbb/bbs/.s','hh/hbb/bbs/bs/.s','hh/hbb/bbs/bss/.s')[lean])
        c.line(x,10+lean,x+sign*2,12+lean,'b')
        c.line(x-sign,9,x-sign*2,12,'s')
        c.stamp(x-sign*2-1,12+lean%2,'hbh')
    if z//13%2:c.stamp(1,5,'h/b/bb')
    if z//17%2:c.stamp(11,4,'h/.hb/.bh/..b')
    if z//19%2:c.stamp(2,2+z%2,'.hh/.bh/.bb')
    if z//23%2:c.stamp(11,2+z%2,'hh/hb/bb')
    return 'Broad frog with raised eyes, a pale throat and folded jumping legs'

# Humanoid exceptions from the M1_HUMANOID entries of S_RUSTMONST.
_UPRIGHT=('alongshore intwined', 'aquatic monster', 'attractive hildaunt', 'backing feel asexuality',
 'beep litten', 'blue absence of noise', 'bulletator amberite', 'bulletator disallaer',
 'cannibal poxed', 'cantilevering whirligig', 'casbah belgium',
 'collectivize choosiest areolae', 'complainant saintly overargumentative', 'derphy rogue',
 'dice filial osmium medium', 'dour subject', 'drying sheeney', 'enchantanator', 'erosator',
 'fluidator ander', 'fluidator basch', 'fluidator bruh', 'fluidator inta',
 'fluidator klasch', 'fluidator kormich', 'fluidator rumo', 'foliate disaffiliation',
 'forever and three days not-judger', 'gramophone decliner',
 'halfpenny arthrography unshipped', 'hc destroyer', 'hc destructor', 'hc foreprayer',
 'hildaunt', 'hurdled microradiographical', 'inapt dinnerware',
 'insanitation keyway resold obviously', 'killer youyoulousy', 'knife supplier',
 'kurikkushitekudasai, anata no okane wanaku natte imasu', 'lumbered delicti',
 'margrave coquette', 'metabolic engram but', 'moderation utilise', 'muzzle frazzled',
 'nastroscha', 'newspaper-stealing robber', 'obtrude daneweed', 'office rotter',
 'petty hc foreprayer', 'phalarope jacobin underestimating', 'pompeji icker',
 'pompeji monk', 'practice provost', 'pressurization accordance inadvisable calmer',
 'quirt plangency', 'religious monster', 'renting ganged graffiti', 'rich person',
 'robber monster', 'rogue archer', 'rogue warrior', 'rogue wizard', 'rooty',
 'rouge hc lady', 'roving rostrum', 'scandal recutting soothest', 'shapelessly sacrificed',
 'sleepwalking pulley', 'strictly religious monster', 'supranational scrappiest',
 'tectonic walled', 'trans-inclusionary radical misogynist', 'unscarred sterilely',
 'visible youth', 'weapon stocker')

def _upright(c,n,z):
    # Use forward and rear feet, a sloping shoulder line and a lit belt.
    # All grips are on the arm facing away from the cloak.
    c.stamp(4,10,('bb.bs/b..bs/b...s/RR..RR','bb.bs/.b..s/.b..s/RR..RR',
                  '.bb.bb/.b...b/b.....b/RR...RR','bb.bb/b...b/b..b/RR.RR')[z//5%4])
    c.stamp(3,5,('..hhbh/.hbbbbb/hbObbsbs/bsbbbsbs/sRRXRRbs/bbbbssbs',
                 '...hh/.hbbbbb/hssObbbs/bsbbsbs/.RRXRRb/.bsbbbbb',
                 '..hhbb/.hbbbbbb/bbbObssbs/bbsbbssb/bsRRXRRb/sbbbsbbbs')[z//7%3])
    c.stamp(4,1+z%2,('..hhh/.hbbbs/hbbbbb/.LAOAL/.OJJLO/..LL',
                      '.hhhb/hbbbbs/hbhhhb/hLAOAL/sLLLJs/.sLLs',
                      '...bh/..hbbs/.hbbbbs/hLAOALs/sLLKLLs/.sLLbs',
                      '..hhh/.hbbbs/hhhbhbh/.LAOAL/.LLLKb/..LL')[z//11%4])
    c.stamp(1,6+z//19%2,('.bb/.sb/bb/LL','.hb/bb/b/.LL','..b/.b/.b/.LL')[z//13%3])
    c.stamp(10,6+z//23%3,'hb/bLL')
    if n=='rich person':
        c.stamp(4,1,'.RRRR/.RRRR/.XXXX/RRRRRR')
        c.stamp(10,7,'.XX/.JK/XHXH/KXXXK/KKXKK/.JJJ')
        return 'Magenta merchant with a tall hat and a gold purse'
    if 'archer' in n:
        c.stamp(10,5,'PPPPQ/RRRRR/.J/.J')
        return 'Hooded rogue archer presenting a silver pistol'
    if 'wizard' in n or 'prayer' in n or 'religious' in n or 'monk' in n:
        c.stamp(4,1,'....h/...bb/..hbbb/.hbbbbh')
        c.stamp(11,2+z//17%3,'.W/WNW/.W/.K/.J/.K/.J/.K/.J/.K')
        c.stamp(3,10,'sbbbbbs/bssbbbbs/hbbsbbbss')
        return 'Spellcaster with a long robe and a turquoise crystal staff'
    if 'warrior' in n or 'knife' in n or 'weapon' in n or 'killer' in n:
        c.stamp(11,2,'..N/.ZP/.NP/.ZP/XXK/.L/.J')
        return 'Armed bandit with a shining blade and a broad belt'
    garment=z//31%6
    if garment==0:
        c.stamp(1,2+z//37%2,'..h/.hbb/hbb/bs/b')
    elif garment==1:
        c.stamp(8,1,'.hhbb/..bbb/...bs/....s')
    elif garment==2:
        c.stamp(1,9,'..b/.bs/hbs/bbs/ss')
    elif garment==3:
        c.stamp(3,1,'...h/...hh/hhhhhh')
    elif garment==4:
        c.stamp(1,5,'X/K/.K/.K/.J/.K/.K/.K/.J')
    if z//41%2:c.stamp(3,10,'sbbbbbs/bssbbbbs/hbbsbbbss')
    c.stamp(11,7+z//17%3,('.X/.J/XHX/KXK/.J','LL/.J/JKJ/JXK/KJJ','.X/XX/JXJ/JJ')[z//29%3])
    return 'Hooded traveler with a small bag in the forward hand'


_OTHER={'upright':_upright,'cat':_cat,'rodent':_rodent,'fish':_fish,'frog':_frog,'shell':_shell,'lizard':_reptile,'glider':_glide,'carrier':_potato,
        'obelisk':_obelisk,'plant':_flytrap,'spider':_spider,'ant':_ant_profile}

def _species(family,n,p,game,trial):
    if trial>7:return None
    subject=''
    if family=='dog':
        if re.search(r'\bhound(?: pup)?$|^hound of ',n) and n!='skeletal hound':subject='hound'
        elif re.search(r'\b(?:wolf|direwolf)(?: cub)?$',n):subject='wolf'
    elif family=='quadruped':
        if n.endswith(' bear') and not n.startswith('teddy '):subject='bear'
        elif n.endswith(' boar'):subject='boar'
    elif family=='unicorn':
        if re.search(r'\b(?:horse|warhorse|battlehorse|pony|pegasi|pegasus|stallion)$|^winged .* unicorn$',n):
            subject='horse'
    elif family=='rustmonst':
        if n in _shell_profiles():subject='upright' if n in _UPRIGHT else 'shell'
    elif family=='lizard':
        if n.endswith(' frog') and n!='giant speckled tree frog':subject='frog'
        if re.search(r'\b(?:lizard|newt)$',n) and not re.search(r'\b(?:dead|tentacle|skeletal|deformed|arch|master|sensei|grandmaster|pinball)\b',n):
            subject='lizard'
    elif family=='flyfish':
        if (re.search(r'\b(?:flying|winged|levitating|flight|jumping)\b|flyfish$',n)
            and n.endswith(('fish','piranha')) and not n.endswith('jellyfish')):subject='glider'
    elif family=='piercer':
        if n.endswith('potato-er'):subject='carrier'
        if n.endswith('obelisk'):subject='obelisk'
    elif family=='trapper':
        if n.endswith(' plant') and n!='died plant':subject='plant'
    elif family=='spider':
        if (re.search(r'\b(?:spider|widow|tarantula)$',n)
            and not re.search(r'\b(?:trapdoor|tentacle|undead|swarm|rocket|armor|clock|demon|skeletal|zebra|striped|smartwatch|miska|recluse)\b',n)):
            subject='spider'
    elif family=='ant':
        if (n.endswith(' ant') and 'army' not in n and 'armor' not in n
            and 'samurai' not in n and 'soldier' not in n
            and not re.search(r'\b(?:queen|king|swarm|flying|winged|cyborg|robot|dead|skeleton|undead|mimic|wing|migo)\b',n)):
            subject='ant'
    elif family=='feline':
        if (re.search(r'\b(?:tiger|panther|lion|jaguar|leopard|puma)$',n)
            and not re.search(r'armed|weapon|sneaker|zombified|dead|handicapped|haunted',n)):
            subject='cat'
    elif family=='rodent':
        if (re.search(r'\b(?:rat|mouse)$',n)
            and not re.search(r'\b(?:visor|pseudo|pack|mole|thorn|spotted|stingel|prick|quill|skeletal|undead|swarm|intelligent|vapor|mole|fire orb|tiny|goon|hired)\b',n)):
            subject='rodent'
    elif family=='eel':
        if re.search(r'\b(?:bass|carp|flatfish|flat fish|catfish|goldfish|flounder|bream)$',n) and 'tiny' not in n:
            subject='fish'
    if not subject:return None
    c=Canvas()
    # Body posture comes from the original drawing. On an overlap check
    # use the next stride, leaving display order and tile numbers irrelevant.
    z=crc32(p.encode('ascii'))+trial*2654435761
    if subject in _OTHER:label=_OTHER[subject](c,n,z)
    else:
        label=_stride(c,subject,n,z)
        if trial>=4:
            if subject in ('wolf','hound'):
                c.stamp(2,1+z//5%2,('h..b/hh.bh/.bb','h...b/.h..b/..bb','h.h/.hbh/.bb')[z%3])
                c.stamp(7,4+z//7%2,'h.h/bhb')
            elif subject in ('boar','bear'):
                c.stamp(7,3,'..h..h/.hbhhb/hbbbbhb')
            if trial==7:
                c.stamp(3,11,'bb/.b/..b/.hh')
    if subject=='upright' and trial==7:c.stamp(1,1,'..h/.hh/hhb/.bs/.b/.s')
    if subject=='ant' and trial>5:c.stamp(7,3,'..h/.b/b/b')
    return _finish_animal(c,p,game,n),label


def paint(family,name,p,stats,trial=0):
    if family not in FAMILIES:return None
    game=_ink(stats[1])
    plate=PLATES.get((family,name))
    if plate and game in plate[0]:return plate
    low=name.casefold()
    if not plate:
        proposal=_species(family,low,p,game,trial)
        if proposal:return proposal
    note=_NOTES[family]
    if _SHOE.search(low) and 'water moccasin' not in low:note='Leather and edge contrast'
    return _volume(family,low,p,game),note
