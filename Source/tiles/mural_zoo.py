"""Original miniature animal and mechanical portraits. Native pigment codes."""
PORTRAITS = {}


def _draw(family, name, note, raster):
    rows = raster.strip().split()
    w, h = max(map(len, rows)), len(rows)
    if w > 14 or h > 14 or (family, name) in PORTRAITS:
        raise ValueError('Invalid animal plate '+name)
    x0, y0 = (16-w)//2, (16-h)//2
    p = list('M'*256)
    for y, line in enumerate(rows):
        for x, c in enumerate(line):
            if c == '.':continue
            if not 'A' <= c <= 'Z' or c == 'M':
                raise ValueError('Invalid pigment in '+name)
            i = (y+y0)*16+x+x0
            p[i]=c
            for j in (i-16,i+16,i-1,i+1):
                if p[j]=='M':p[j]='A'
    PORTRAITS[family,name] = ''.join(p),note


_draw('ant','ladybug','Spotted ladybird with a split scarlet shell','''
...P...P
....RQR
...RNRNR
.RRRAAARRR
.RDCDADCDR
RDCADADACDR
RCDDDAADDCR
RDAADADAADR
.RYDDADYDR
R.YYYAYYY.R
.R.RRRRR.R
''')
_draw('ant','scarab','Scarab with turquoise wing cases and gilded thorax','''
...X....X
..X.XHHX.X
..XXHHHHXX
.B.PZBBZP.B
..BXHXXHXB
.BWZBXXBZWB
RBZBBXXBBZBR
.BBBBXXBBBB
.RBEBXXBEBR
R.EBEXXEBE.R
.R.EBXXBE.R
....EEXE
''')
_draw('ant','termite','Serrated jaws and ribbed ivory abdomen','''
..X...X
...J.J
..KXKXK
..KHAHK
.Q.RKR.Q
..QQOQQ
.QOOONQQ
Q..QQQ..Q
..OONOO
.Q.OOO.Q
Q..QPQ..Q
''')
_draw('ant','wax bee','Amber worker bee carrying a small honeycomb','''
....ZZ.NZ
....ZNZZP
..X..PZZP
.XHAAHHXHAHX
HHNAHXAAXAHA
.AK.XJXJXJX
...KHXKR.J
..XHXXK
...XKK
''')
_draw('ant','giant fire ant','Bristling orange gaster crowned with flame','''
..........H..H
....C....HC.CH
.C..D....CHHCD
..DD..C..DCCD
.CHCCHHC.CDDC
CHNACKCHYCDDY
CYYDCYD.CDDY
C.D.Y.D..D.D
.D.C..D..C.D
C..D..Y...D.Y
''')
_draw('ant','black wasp','Charcoal wasp with translucent blue flight wings','''
......ZPNN
.R...ZPQQQ..NZ
..R.QPP..ZPZP
..RPRRRPPQP
.QHAQRQP.RRR
RQRRRRP.ARQQR
.R.R.R.R.RRRR
..R.Q..R.Q..R
.R..R...Q....P
''')
_draw('cockatrice','chick','Golden hatchling with a small tuft','''
....H.H
...HHXHH
..HHANHHX
.XXHHHHXX..H
...HHOHHHHX
...HOOHHXX
....XOOXX
.....K.K
....KK.KK
''')
_draw('cockatrice','turkey','Turkey backed by a broad barred display fan','''
......X.X..X
.....XKXKRXXKX
....XRQRQRRQRX
..D.RRPRPQPPR
.VWVRPRRPRRRRK
XHANVQQRRRQQRR
..DVPRQPPPRRK
..YVRPRRQRPR
...YRRPPRRR
....RRQRR
.....X.X
....XX.XX
''')
_draw('cockatrice','rooster','White cockerel with red comb and arching tail','''
...D.D
..CDDDY
..NNAZO...WWV
.XHAONO..WB.BV
XXYDNN.NWW.P.B
..YNNNNWWBPBP
..ONNNNNPPB.PB
..ONNNOOOOP..P
...OOONNP
....POOP
....X.X
...XX.XX
''')
_draw('cockatrice','tribble','Round tufted ball of tawny fur','''
..K..J..K
..JKJKJKJJ
..KXKKXKKJ
.JKXKLXKLKK
KKLKKXKKJKKJ
JKKJKKJKJKJJ
.JKKJJKJJKJ
..JJJKJJJJ
''')
_draw('cockatrice','tin hen','Tin-plated barnyard bird with rivets','''
..JXJ
..NOPQ
KKHAPQ...PQ
..YQPQ..QRRP
..OQPPPPPQP
..PQNRQQRRP
..RPRQPRQQR
...RRRQPR
....J.J
...JJ.JJ
''')
_draw('cockatrice','mechicken','Clockwork bird with winding key and jointed feet','''
...C..D
..JXXKJ...X.X
..XHAQJ..X.X.X
XKKQOQ....XXX
..JJKQKKJJ.X
..PQKXHXPQJJ
..JKXKRKXJ.P
...JRQXQJJ
....Q...Q
....K..K
..KKK..KK
''')
_draw('cockatrice','canary','Bright canary with blue-green collar and a forked tail','''
...XHHX
..XHAHXX
.XHHHXLH
..WWWWHX.
..HHHXXXHXX
..OHXHCXHXXH
...HHHXCK.XX
....XKKX..HXH
...KK.KK....X
''')
_draw('dog','stoat','Bounding russet stoat, pale throat and black tail tip','''
..K...K....RP
..XKXK....KK.R
.XAHXJK..K
JOLOKXKKXKJ
.JNNOLLKKKJ
...J.JOOJKJJ
..J..K.K..J
.J..K..J..JJ
''')
_draw('dog','mink','Low dark-brown mink with a white chin','''
.QJ..Q
.KJJKJ
KAJKKKJJJ
JOKJJKJKJJJ..J
.JNNJJJJJKJJJK
...RJOOOKJRRR
..R.J...R.J
.RR.R..RR.JJ
''')
_draw('dog','racoon','Masked face and broad striped tail','''
.Q...Q....RQ
.RQ.QR...QPPQ
.QOQOQ...RRRR
QRHAHRQ..QOOQ
.POAOQPKJRRRR
..OOLKJKJQPPQ
..QKJLJKKRPR
..RQ.OOQJRP
..R.R...RR
''')
_draw('dog','seal','Brown seal with a whiskered face, flippers and raised tail','''
...KKKK
..KLLXKJ
..AOKAOK
.OLOAOOJ
..KOOOKK
..KLOKKJ.....K
..JLLOKKK...KJ
.KJLLLKKKJJKK
JKKJLLKJKKJJ
KK..JJKKJ
''')
_draw('dog','hyena','A sloping gold coat dotted with dark rosettes','''
..K.K.JK
..HHXKXJK
..HAJXJXKK
XXOOJHXKJXKJ
JOOJKXJJXJKJ.J
..JKKJXHJXKKJJ
...JKXOOJK.JJ
...J.J..J.K.J
...K.K..K.J
..JJ.J.JJ.JJ
''')
_draw('dog','husky','Silver husky with a white facial mask and curled brush','''
.Q...Q.....ZZ
.PQ.QP...NQPP
.QNQNP..NQ.NP
QBNANBP.QP.P
.NONONQQQPQ
..JYRNPQPQQ
..NONNPQPPQ
..ONOONNPPQ
..NP.P..N.Q
.NO.OO.ON.OO
''')
_draw('dog','pet dog','White dog with red bandana, floppy ears and dark nose','''
....KKKK
...KNONNK
..KQNAONK
.ANNNNONK..N
.OONNOOJK..O
...DDDCNONOON
...DYYNNNKOOK
....DONNOOKKK
....ONOOO.OO
....Q.O..O.Q
...OO.OO.O.O
''')
_draw('feline','cat','Brown tabby perched with paws together','''
.J...J
.KJ.JK
.KXKXK
KHAGAHK
.JLOLK
..LNLKK...J
..KOLKJK.KJ
..KOKJKK..J
..KOJKJKJ.J
..OJOLKJJJ
''')
_draw('feline','pet cat','White cat with red collar and high curled tail','''
.O...O.....NN
.NL.LN....N.O
.NNONN....O
NWAOAWN...N
.OOLOO....ON
..DDDDNNNNOO
..NXNONNNNON
..ONNNNOONNO
..OQ.OOO.Q.O
..ON.N.OO.NN
''')
_draw('feline','serval','Long-legged serval with tall dark ears','''
.J...J
.JK.KJ
.KHXHK
.GAKAG....J
.KOOOKKJXKJ
..KJKXKJXK
..KXKOOKJK
..J.K..J.K
..K.J..K.J
..J.J..J.J
.JJ.J.JJ.J
''')
_draw('feline','sphinx','Gilded striped headdress, folded wings and a lion body','''
...XHHXX
..XEBEHHX
..BXLLLXB
..XHALAHX....Z
..BXLJXEB..ZZP
..XBXXXBX.NZQP
...HHHHHXZPPP
...XOKXHXOO.XX
...XOXKKXKXK.K
..XHXJKJJKXK.K
.HXHKJJJKXXKK
''')
_draw('feline','fat cat','Plump white cat with a curled tail resting at its paws','''
..O...O
..ON.NO
..NNONN
.ONANANNO
.ONNLNNNOO
NONONNONNO.
NOONNNNNNNO.N
.OONNNOOONO.O
..ONNNOQPPPP
''')
_draw('feline','cheetah','A running cheetah with tear markings and a ringed tail','''
..X.X........J
.XHAHX.....KJX
KHAHXKXHHXHKK
.LJLKXKHKHKXK
.JLXXHXKXKJXJ
...J.OOOLKJJ.K
..K.K...J.J..K
.J.J.....K..J
JJ.JJ....JJ.J
''')
_draw('feline','puma','Low emerald puma gathering for a spring','''
..F..F.....F
..GGFF....G.F
..HAFGFGG.F.F
.GOLFFGGGGFG
FLLOFGGOFGF
..FFFFOLGFF
.F...F.FF.F
FF..FF.F.FF
''')
_draw('rodent','hare','Long upright ears and folded brown haunches','''
..J...K
..KJ.KK
..LK.LJ
..KLKJ
..XKKKK
.KHAXKKKXK
KKOOXJKJKKJ
.LOOLLLJXKJO
..LLL.KJJKK
..KK.KKKJJ
''')
_draw('rodent','hamster','Round silver hamster holding a seed','''
.QP...PQ
.LQQPQQP
.QNOQQQQ
QOHAOAHOQ
QOLULULOP
QLLKXKLOR
.OLOHLLOP
.PQKKKQP
.LL...LL
''')
_draw('rodent','ferret','White ferret with a dark mask and long tapering tail','''
.JJ..J
.OONOO
KKHAHKO...NN
JOONONNNNNNNO
.OOONONNONOOO
..KJ.OOO.J.OK
.J.J....J.J.KK
.K.KK...K.K
''')
_draw('rodent','porcupine','Layered pale quills rising from a dark brown coat','''
........O..O
....Q.O.JOO.JO
...O.JJOJJJOJ
....JJQJKKQJO
..KKXKJJJJJJQ
.JHAKKKJKJKJJ
KJKKLJKKJKJJJ
.JOOLJJJJJKK
..J.J....J.J
''')
_draw('rodent','skunk','A white stripe along an upturned, bushy black tail','''
.......QNNNQ
......NPRRRRP
.....QNRRRNRP
.....ONR.O.QR
..P..PQNQ..RR
.RQP..PONP
.ROPQNONPR
RHORRQRARR
PORRRRRRPR
.R.P....R.R
''')
_draw('quadruped','llama','Long woolly neck and ivory fleece','''
..O.O
..NNN
..NHAO
.LNOO
.QOOO
..ONO
..ONO.NNNNN.N
..ONNNOONNNO
..NNONNONONO
...ONOOONOO
...P.P..O.O
...P.P..P.P
..RR.R.RR.R
''')
_draw('quadruped','bison','A dense copper mane and arched shoulder hump','''
.....CXXK
....CXCKKJ
OO.KCKCCKJJ.O
.OOKJKKJCCKJO
.KKKXXJKJKJKK
.KHAKKHJJJJK.J
..JKKJJJKJ.K.J
..ROORJK.J.J
...JJ.J..J.K
..RR.RR.RR.R
''')
_draw('quadruped','moose','Spreading ivory antlers, a drooping muzzle and brown coat','''
O.O..O.O
O.OO.O.OO
.OO.OOOO
...JKJJ
..KKXJJ
.JHAKKJ
KJKKJKJKKKKJ
JJRJKKJJKJKJJ
....JJJKKJJJJ
....KJ.J.JJ.J
....J.J...J.J
...J..J..J..J
..RR.RR.RR.RR
''')
_draw('quadruped','hippo','A broad turquoise hippo with two lower tusks','''
..W..W....W
..BWWBVWWWW..W
.WAWWAWVWVWWV.
VWZWWWWVVVVVV
VAVVVAVVVBVVV
.VONONOVVVVVP
..VWWWVVVVVP
..VV.VV.P.VV
.PP.PP.PP.PP
.PP.PP.PP.PP
''')
_draw('quadruped','rhino','Two ivory horns and articulated steel-grey hide','''
.O...P..QOOQ
.O..OQOQQPQQP
.ON.PQQPRQPQP
.OOQAHQRQPPPP
PPQOQORQPPPRPR
.RQQPPRRPRP.P
..RR.QRRRQ.RR
....P.R..R.P
...QQ.QQ.Q.QQ
''')
_draw('spider','millipede','Segmented body in a copper spiral','''
....KKKK
..KXKJKXKK
.JKJJJJJJJK
KKK.KKK.KKJ
JJJXKJKJ.JK.
.KJK.JKJ.JJJ
JKJKKKJ.KJK
.JKKKK.JKJ.K
..JJJJ.JKK
.....K..JJKK
.......J.K.J
''')
_draw('spider','spideroid','Chrome spider drone with a glowing blue eye','''
...P.QQ.P
..R.OQQO.R
.R.PPPQPP.R
Q.RQZPPZQR.Q
.RRPWQPRRP.R
R..PRPBPPR..R
.QRPRBBBPRRQ
.R.RRQQRR.R
.R.R.R.RR.R
Q.Q......Q.Q
''')
_draw('xan','ratbot','Copper clockwork rat on little steel wheels','''
.....D
.....P....X
.KK.QXQQ..J
.XQJXXKKJ.J.R
KAHKJXJJJJP.R
JKXXPPQQRPPRP
...RPRRPRR
...QR..QR
''')
_draw('xan','catbot','Golden cat automaton with a green visor','''
.H...H.....H
.HX.XH.....P
.HHXHH.....P
XGAGAGX...XH
XHHCHHXHHXH
..JRXJQXQXJ
..PRP.P.P.R
..PP.RR.P.R
''')
_draw('xan','dogbot','Steel hound with a signal light and brass joint pins','''
.....D
.QPQ.PP
QPHPRQQ....R
PQZRQPQ...RP
RPRRQQPQQQR
...DXYPXQXR
...RQPQRQPR
...P.R..P.R
..QQ.RR.Q.RR
''')
_draw('xan','bugbot','Green clockwork beetle with a ruby visor','''
....D..D
....R..R
.Q.GFGGFG.Q
.RPDDDDDDPR
..QPPQQPPQ
RPFGGPPGGFPR
.QFFGPPGFFQ
R.PFFPPFFP.R
.R.RRPPRR.R
.P........P
''')
_draw('xan','bed bug','Flattened chestnut shield and legs','''
...J...J
....KJK
.J.KANAK.J
..JKKKKKJ
.KKJXXXJKK
J.KKKJKKK.J
..JKKKKKJ
.J.JJJJJ.J
J...KKK...J
''')
_draw('bat','kiwi','Kiwi with a long ivory beak and rounded body','''
.....KXK
....KKXKKK
...KHAKKJKK
...OJKJKKKJ
..O.JKJKKJJ
.O...JKJJJ
O.....K.K
.....KK.KK
''')
_draw('bat','crow','Glossy black crow with pale rim light','''
...QQP
..QARRR
RRPQRRR
...RRRPQ
...QPRRPR
...QRRRRPR
....RRRARP
.....RRRRAR
.....R.R.RRR
...RR.RR..RR
''')
_draw('bat','falcon','Pale falcon with hooked yellow beak and folded wings','''
....PNNP
...QHANPR
..XXRNQRP
..XONNPPP
...NQONRPQ
...ONNPRQQP
...PQOQNPRP
....PRQQRPP
.....X.PPPRR
....XX..PPRR
''')
_draw('bat','toucan','Huge orange bill against a teal breast','''
.....WWW
.XXHXWAWR
CHHHXLZWR
CKKKKNZVVR
K....ONVVPP
.....LONPRRP
......ONRRRPP
.......X.RRRRP
......XX.XXRRR
''')
_draw('bat','swan','White swan with an S-shaped neck and lifted wings','''
..NNO
.XANO
X..NN
..NO
..N...N..N.N
.N....NNNNON
.N...NONNOONN
.N..NNONNOOO
.ONONNNNNOP
..POOOOOPP
''')
_draw('bat','heron','Tall wading bird with a straight ochre bill','''
.....QONJ
...XHNAOOJ
XXXX..NO.P
.....ON
.....KO
......LKJKK
......OJKJJK
.......LJKKKJ
........J.K
........X.X
........K.K
.......KK.KK
''')
_draw('unicorn','Pegasus','Winged white steed with layered flight feathers','''
...O...N.....N
..NO...ZN..NZ
..NNOZ.ZNNNZ
.NAHNNZPNNZZN
NOOZNNNOZZZZZ
O..NPZNPPPPP
..N.NNZZNN..NN
..NNNONNNOON.O
.N.QOOOONNOO.P
Q..N...N.OP.P
..Q..OO..P.O
.X..X..X..X
''')
_draw('worm','snail','An amber shell spirals above a trailing foot','''
P..P...KKXKK
O..O..KXLLXXK
.JJ..KLOKKXKJ
.KK..XXKXKKKJ
.KJJ.KXXLLKJJ
.JOJJKKKKKJJJ
..OOOOOOOOOOOP
''')
_draw('worm','bookworm','A bookworm peers over the pages of a red-bound book','''
.....KXK
....KNAKJ
....KNAAJ
.....JXK
..NO..JK..ON
.YNNO.JK.ONNY
.YNOOOONOOONY
.YOOOOPPOOOOY
.YYYYPPYYYYYY
''')
_draw('worm','glowworm','Pale segmented worm carrying a luminous green tail','''
....NNPO
...NNNPOO.
.ZZPPOPONNO
ZNZO.PP.PONO
.ZO.....ZOONG
PP........GGHG
..........GHNG
...........GG
''')
_draw('rustmonst','armadillo','An armadillo with overlapping plates and an armoured tail','''
......QQOQQ
....QOQPQPQP
...QPQPQPQRRP
..QAQPRPRPRRRR
.QQQPRPRPRRR.R
PRR.RPRPRPR.RP
...R.R..P.P
..PP.P.PP.P
''')
_draw('rustmonst','ankylosaurus','Spiked copper carapace, squat limbs and a heavy tail club','''
.....O.O.O
....KKKXKKK
.J.JXJXKXKJO
.KKKJKJJKJJK.X
KHAXXKKXKXKKXX
JKJJJKKJJJJ.KK
..K.J....J.K
..JJJ...JJ.JJ
''')
_draw('lizard','T-Rex','Tall white tyrannosaur with a jagged jaw and small forearms','''
..NNNNNP
.NNAONNNO
ONNNNOPPN
OANANONON
...YNYPPN
.OOOANNPPN
..NNNNNPPNN..O
....O.POPNNNOO
...OO.NOPNNPO
....POOPNNPO
....NO..OPP
...OO..NPO
..NN..NNO
''')
_draw('eel','koi','White koi with red patches and sweeping fins','''
.....DDON.OO
...ODDNONO.OO
..NNAONDDNONO
LNNNONDDONNOO
.OONNPONOP.O
...ONN.PON.OO
.....N...O..O
''')
_draw('flyfish','ibex','Long arched horns and the split hooves of a mountain goat','''
.OOO...OOO
O..PO.O..PO
P..OP.P...P
...QJJK
...HAJKJKKJJ
..JKOKJJKJKKJ
..RJOKKLKKJ.J
...J.JOLOK.J
..KK.K..K.K
.R..R..R..R
''')
_draw('piercer','roper','Tentacled charcoal stone roper with one gold eye','''
......QQ
.....PQR
....PQRRR
..Q.PRQQRR
.P.RRHAHRP.PQ
.R.PRAXARRP.R
..RPRQQRPP.R
.PRRANANRRR.R
RPQPRDYDPRRR.P
P.RPRQQPRRR.P
..RRPRR.RRR
''')
_draw('trapper','flumph','Sky-blue saucer with eye stalks and drifting tendrils','''
...NZ...NZ
...AB...AB
...PB...PB
..ZNBWWWBNZ
.BZZBBBEBBBB
ZWBWEBBEBEWBW
.E.B.E.B.B.E
B..V.B.V.E.B
.B.V..B..B..E
..B...B...B
''')
_draw('unicorn','ram','Crimson ram with curled gold horns','''
..XX..XX
.XKKXXKKX
.XCXYDXCX
..DDHADD
..DYOOYD.CCCC
...DYYCDCDDCD
...YDDDCDYDDY
...YYDDYYY.YY
...Y.Y..Y..Y
..RR.R.RR.RR
''')
_draw('unicorn','kelpie','Green river horse with a mane like tangled reeds','''
...F..F.W
...GFGFWV.W
..FHAFFFWVV
.FGFGGVVWF
GFFGGWFWVW...V
VF..FWFGFWVVWF
....VGGGFFGVFV
...VFFGVWFFVV
..V.V.F..F.V
.V.V..W.V..WV
F..F.W.V...W
''')
_draw('snake','viper','Emerald viper with black chevrons','''
.....FFFG
...FFGGFGF
..GAHGAGGF
.DVFGGGFFG
D....FVGGF
....FGGVGF
..GGVFVGFF...G
.FGGFGFFGVFGF
.FVGGFGVGVFF
..FFVGFFFGF
''')
_draw('eel','shell','A ridged garnet scallop with a pearl in its hinge','''
....D.D.D
..CDCYDYCDC
.DYDCYDYDYDD
CYYDCYDYDYDYC
.DYDCDCYYDYD
..DDCDYDYDD
...DDNONDY
....DOOND
..YYYDDDYYY
''')
_draw('lizard','gator','A toothy green alligator with a raised tail','''
.....F....G.F
....GAHGF.FGF
GGGGGFFGFVFGF
FFFONONOFFFVF
...YAAYFFFVF
ONANANF..F.F
GGGGFF..FF.FF
''')
_draw('flyfish','sky whale','Green leviathan with wing fins and a spouting crown','''
...W.W....ZN
....W...ZNNP
....V..ZNNP..G
..GGFGGNNP..GF
.GGFGFGPPFGGGG
GHAFGFGGGFFF.G
GGLLLLONNFF..F
.LLLOOONNNP
....LO..ONNP
..........PP
''')
