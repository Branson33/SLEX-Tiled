"""Name-bound 16x16 paintings of mythic encounters.

Draw the foreground directly into the fourteen-cell interior. The final
one-cell dark edge is the same outer contour used by the creature plates.
The paintings are keyed by family and display name, independent of order.
"""
from monster.paws import Canvas


PORTRAITS = {}


def _legend(family, name, design, study):
    key = (family, name)
    strokes = study.strip().split()
    if key in PORTRAITS or len(strokes) > 14 or any(len(row) > 14 for row in strokes):
        raise ValueError('Check painting for '+name)
    c = Canvas()
    for y, row in enumerate(strokes, 1):
        for x, ink in enumerate(row, 1):
            if ink != '.':
                c.dot(x, y, ink)
    c.outline('A')
    PORTRAITS[key] = (c.tile(), design)


_legend('angel', 'Saint Michael', 'Raised silver sword and fourfold pinions', """
.....XHHX....N
N...X....X..ZP
ZN..XKKKKX..ZP
PZN.KLLLAK..ZP
.ZNPOALALK..ZP
.PZNXLOLXZZ.ZP
N.ZNXPPPXXNHXH
ZNOPXNXPNXPLLJ
.PZLPNXPPX..K
.NPXKXXIXKR
.P.XPBXBPXRP
...PJRPPR.P
..PPR....PR
..XX....XX
""")

_legend('angel', 'Queen of Stars', 'Midnight mantle with seven stars', """
..N....N....N
....X.XHX.X
.N..XHXXXHX.N
...STLALOOTS
..SSTALALUTSS
..SITLOLITSS.N
N.STTXXHXTTTS
..TTSINITS.STU
.L.SSTIITS...L
..TSTISITST
.TSTSITIISSU
TSINSSNSSISTT
ST.ISITITN.SST
S.SSITTSST..SS
""")

_legend('dragon', 'Dragon Lord', 'Crowned longhorn with a violet flame', """
..X.H.X....UU
..XXHXX...UTS
.OHIUIT..UTSS
.ITHAUS.UTS.S
IUIIUTS.ST.SS
TAOAOSUTS..S
U.S.UTTTSST
I..IOXTITUTS.T
...TXOIITUTSSU
...TXXXITITTT
..TSXXTTSST
.UTS.ST..TS
.OO.UTS..ST
...OOS...OO
""")

_legend('dragon', 'Fafnir', 'Sinuous red drake resting on a hoard', """
......N..X
....NOO..CD
...CDDYYYCDC
..DHDADCYDYY
.CDDAAACYD.Y
DYO..DDCY
AN..CDDYY...CX
..CCDY.CCD..YD
.CDY..CDDY..YD
DYYXXDDYYCXCD
DHCXHHXCXCYY
.YXXKXHXDY
...YDDDYY
""")

_legend('dragon', 'Yamata no Orochi', 'Eight jade heads, two tiers of coiling necks', """
...GH....GH
.H.GFS..GFS.H
GFS.FV..FV.GFS
.VF.FF..FF.FV
..F..FGGF..F
H.VF..FF..VF.H
GF.VFGGFFGF.FG
.VG.FFFVFF.GV
..F.VFGGFV.F
H..FVVFVVFF..H
GFVFFGGFFFGVFG
..VVF.FF.FVV
..FF.VF.FFF
.FV.VV...VV
""")

_legend('dragon', 'Tiamat', 'Five chromatic heads above gold scales', """
.....O..N
.....CDDY
..Z..DHAY..G
.ZBP.YDY..GFG
.BAP.XDY..FHAV
.PB..XDD..VF
O.PB.XD..VF.T
NP.PBXXIVF.TIS
ADP.XHXIXITIUS
.NPXXHXIXTTSS
..PQXXHXXIKS
....XKXXKKS
..PXK..KIXK
.NO....OON
""")

_legend('dragon', 'Drakemother', 'Mother drake sheltering a spotted egg', """
...O......HT
...OO...XTTT
.UTIIT.TTSSS
.UAHTISTSS.S
TTTIITTTSS..S
SOAATTITSS
...SATITSS..H
.....TIUTTSTT
..NNN.XXTITTS
.NXNON.XXTSTS
.NONNON.XTSS
.QNXXONXTTS
..QQQQTTSS
..TTTSSS
""")

_legend('dragon', 'Dragonlord', 'Frontal wyrm with a brass jaw guard', """
T.O........N.T
UT.OOXXXXNO.TU
UTS.XXHHXX.STU
TTSTTHAHTTTSTT
TSTITTHATITTST
SS.STDXDTS.SSS
S.TTOXXXOTTS.S
.STTIXHXITTT
.TSUIXKXITSTS
TO.TUXKXST.OT
..TSIXXIITS
.TTSSTTTSTTS
.NOS....SON
.OO......OO
""")

_legend('dragon', 'Chromatic Dragon', 'Faceted wings with five bands of color', """
....N...XH
...NO..CHGGW
..TTU.HGWWBBP
.UAHSTGWBEESTS
ITTTTSWBEESSIT
SAOOSTBBESITT
...STCDEIITT
..CXXCDDDYS..I
.YXKXFGFGY..IT
.XKXGFGVBSSIT
.X.GGVBBESSS
..VXW.SST
..XW...TT
.OO...OOS
""")

_legend('lich', 'Kaschei', 'Cracked iron helm and hidden golden egg', """
....PQNNPQ
...PPRPQRRP
...QONOANOQ
...QAAOAAOQ
....OONOOQ
...JXOAOKJ
.OOXKXXXKJQ..N
QO..JXJXJQQ.HX
O..KKJJJJ.QOXX
..JJQOQQJJ.OXK
.JJXKKJXKJ
.KJP.JJ.QJ
.JQ...J.JQ
.OO....OQQ
""")

_legend('lich', 'god lich', 'Radiant bone mask above an orbit of souls', """
......X
...XXHHXHX
.XH..XIX..HX
.H..NOOOQ..H
X...AAOAA...X
H..IONAOOI..H
X.IITOOOOII.X
.IITTXHXTTII
UTTSTXIXSTTTU
N..TSIXIS..N
QA.TSTITS.AQ
..STISITSIS
.SS.ITS.TTS
.S...S...S
""")

_legend('lich', 'ubergod lich', 'Coronet of black stone and a severed eclipse', """
.P....Q......P
.RP.Q.RQ.Q..PR
..RPRPRPRPRPR
...AAQOOQAA
..ARRPAAPRRR
..QAROAAORAQ
..RRRAOQARRR
.QPRPAAAAPRPQ
PRRQRXPXQRRPRP
RA.QR.X.RQR.AQ
...QRRXRRR
..RP.RPR.RP
..PR.QRQ..RR
.P..PR.RP..P
""")

_legend('mummy', 'Khufu', 'Cobalt funerary headdress and pearl flail', """
......XH
....XHXHXK
...XPBPBPBX
..XPEOOOQEPX
..XBPADAQPBX
..XEPONOQPEX
..XBP.QQ.PBX.X
.PXEXHXIXHEXKJ
.OONOOHOOONQ.J
..QONNBNNOQOQJ
...XHXBXHX..PJ
...OPONONQ..QP
...QBONOBO...P
...XXXXXKX
""")

_legend('mummy', 'Nitocris', 'Lapis diadem and twin ceremonial fans', """
.....XBBX
.....BXKB
....XXHHXX
....WOLLLB
....WALALB
.N..BLLOLB..N
PZP.BKXHXK.PZP
PWB..XBBW..BWP
.P.XBNOOOWK.P
.KO.QBNNBQ.OK
....OBONBO
...QONBQOOB
..BONQBOOBQB
..XKKXXXKKXK
""")

_legend('naga', 'Naga Raja', 'Jeweled hood and three loops of jade', """
.....XHX
....XXHXX
..XWVWXWWVX
.WVWGHAAHGWV
ZVWBWWWVVVBWZ
WBVVOAAOOVVBW
VBVW.YY.WVVVB
.BV.VWXV.WVB
..WV.WXV.VW
...VWXHV....W
.WWVBBXWWWWVB
ZVWWWWVVVBVVB
VBBVWWWVVVVB
.WVVVVVVBBB
""")

_legend('vampire', 'Carmilla', 'Pearl corsage and sweeping red brocade', """
.....YYDDY
....DRRYYRR
....RYLOLOK
...RYRADALR
...DRRLNORY
..YRRRYLLRRY
...YDYNXNYD.Y
..YL..YNY.L
.L...RDRDY
....DRDDYY
...YDYRDYYR
..RYDRDRYYDR
.YYDRYYRYYYDY
YYRRYY.RR.RRY
""")

_legend('vampire', 'Countess Bathory', 'Ruby tiara and a silver mirror', """
....X.D.X...Z
....XXHXX..ZNZ
...RROOORR.ZBP
...RADOADQ..P
..RRLOONLR..X
..RYDNLNDR.LK
..YRRDXDRRLL
.L.YYDXDRY
L..YYXHXDD
..YDDRRDDYY
..YDYYRDRDY
.YRDRRRRDRYY
YRRRR.YRDRRY
RR.....RRRRR
""")

_legend('vampire', 'Count Dracula', 'High collar and an emerald signet ring', """
.....RRRR
....ROOROR
....RODOAD
..Y..LOOLO.Y
..DD.NLANNDD
..YDRGXDDYDY
...RRRNNRRR
...YRRONRRRL
.RRYRAOORRGK
RRYRAXXIRR
RYRRAQARRYR
YR..RR.RRYRR
R..RRA..RR.RR
..ARR...RRA.R
""")

_legend('zombie', 'The Headless Horseman', 'Black charger with pumpkin lantern', """
.........X
....RRR.CHC
...YPPRCDAD
.O.YRPQCYDY
PR.YRQQRRR
PHP.RYRYR..RP
PRRRXXYRYRPRR
.AAPQRPRRRR.R
..PRRRRRRRA.P
..RR.RR.RR...R
.PR...R..RR
RA...RA...R
.R..RP...PR
.K..K....K
""")

_legend('ghost', 'The Red Death', 'Red shroud and cracked ivory masquerade mask', """
......CD
.....CDDYY
....DDNOODY
...DYAAOAA.Y
..DYYONAOOYRY
..YDYAOOQYY
..DYYDCXDY.Y
.YDYYDCXYYD.Y
CY.YDRXRYDCY
..DYYDCYRYRY
.DY.YDYY.DY
.Y..YR.DY.YY
Y..YR...Y..Y
..Y......Y
""")

_legend('ghost', "Blackbeard's Ghost", 'Tattered tricorn and smoking match cords', """
N...RRRRR....N
PRRRPONOPRRRRP
.RRRRRRRRRRRR
...POOAOOP
.W.PRADOAP..Z
.V.RROOOQR.W
..VIRRPRRIW
Z.WRRRRRRRV.P
PPPRVRPRRRPPP
P..PIWXPIV..P
..PV.VRRV
.PV.VRRV.P
.V..PRV..VP
...VP..P..V
""")

_legend('demon', 'Mephistopheles', 'Ember quill and open contract', """
...N......O
...O.DDDYO
..YYYDDDDY..C
..RYLALALK.CH
..RYLOOLK.DC
..RIY.JKYDK
..YIDDXDYYK
.NOODXXDNNOK
.ONOONOQOOO
.OQQQOQQQOO
.OOOOQOOOON
..YYXKYY.Y
..Y.Y.YR
.RRY..YRR
""")

_legend('demon', 'The Grim Reaper', 'Reaping blade and bell of the ninth hour', """
.......ZZNNZZP
...PPPPQQR..Z
..QRPJ
..P..K..PRRQ
.Q...K.PAAAAQ
.....J.RAIIRR
.....JORAAARR
....OOPPRAPRRP
.....J.RQXP.RP
.....J.RPXP.RX
....RKRPQPRXHX
...RRK.PRP.RXK
..PR.J..RR
..R..J.R.RP
""")

_legend('demon', 'Baalzebub', 'Fly crown, compound eyes and glassy wings', """
......XH
..Z..XIIX..Z
.NZN.DCCD.NZN
ZPPZRDYDCRZPPZ
NPPZRROYRRZPPN
.ZN.RXPXKR.NZ
PPZPXRKXKRPPZP
ZZN.RKXXKR.NZZ
.P.PXRKKXRP.P
..RP.PXKP.RR
.P..RPKXR..P
P..P..RR..P.R
..R...R....R
""")

_legend('demon', 'Koschei', 'Casket, crown and a needle of bone', """
..X.H.X
..XKXKX...N
..ONOQO...O
..AAOAA...O
..ONOJO...Q
...OAO....P
.JKXKJXXJJQ
..O..OO.O.N
..KKXHHXKK
.JXKXJKJKX
.JXKXXHXXK
.JJKJKXXJJ
.J.Q...Q
..QQ..QQ
""")

_legend('demon', 'Pale Night', 'Billowing pearlescent mourning veil', """
.......NZO
.....ZPZZQP
....ZPPAAQR
...ZZPIAIAP
..ZPOZAAAQPR
..ZOQNPNPP.PR
.ZOPQZPNOPR.RR
.PP.RPZPQRPR.R
ZP.RZRPPPR.PQ
.P.ZPZQQPPR.P
..ZPRPNPQ.PR
.ZP.RQ.PR..PR
.P.PR..RR...R
..P.....R
""")

_legend('demon', 'Dagon', 'Coral trident and deep sea scales', """
....W.G....W
.W.VWGWW..GWG
.BWVIWIVB.VWV
.BVBVVVVB..X
..VVOOOOV..X
..WBVYAVW..J
..VWXXKXXWBJ
.WBVWVWVVBWW
BV.WGWVVB..J
O..VWVBBV..J
..WBVWVVV..J
.WVBB..VBW.J
.VV....VBWV
..BV...V.B
""")

_legend('demon', 'The Queen of Chaos', 'Split crown and four curling arms', """
....X.I..X
T...XIHHIX...T
IT.TTXITXTT.TI
.IT.SULALUS.TI
..T.SALALAS.T
.TSSTIOTUISSST
T..TIHXHHTI..T
.SUS.XIXI.SUS
T.TSTXIXITT.T
S..ISTTTTS..S
.IST.TLI.UT
TI..SLII..TS
.STS..T..SST
..TS..I..TS
""")

_legend('demon', 'Asmodeus', 'Ruby scepter and jeweled ram horns', """
..XX..H..XX
.K.OKXHXKO.K
.NO.YDDDY.ON
....LHADLY..D
...OLKAJLO.CHC
...YJOOLJY..X
..YYRXHXRYR.K
.YRYXKIKXYRRO
.Y.RYRXRYR..J
L.RYRXKXYYR.J
.RYYRYARYYR.J
.RR.YR..RYR.J
RR.YYR..RYY.K
R..KK....KK
""")

_legend('demon', 'Lamashtu', 'Lion mane and curved ivory talons', """
.XX..H..H..XX
.XKJXXXKXXJKX
..KXXLALXXKX
.KXXHALAHKXXX
..XKLAAALKXX
..XXOAYAOXXJ
..JXKJOJKKJ
.XIJKLXLKJIX
XK..XLLLK..XK
OO.XKKLKKJ.OO
..KXKJJJKXJ
..XX....KKJ
.KK......KJ
ONO......ONO
""")

_legend('demon', 'Lilith', 'Night wings and moonstone pendant', """
I..O......N..I
TT..OYDYDN..TT
.ST.YLLLLY.TS
.STTYLALAYTTS
.TSTYLLLRYTST
TSSTYDDYDYTSST
S..SYIZIYYS..S
..SAYYNYAYSS
..LYRYIRYY.L
...RYDYYRY
..YYRYDRRYY
.YYRR.RYYRY
.RYR...RYRYY
.R.....RR..Y
""")

_legend('demon', 'King in Yellow', 'Tattered saffron robes and a blank mask', """
...H..H..H
...XHXHHXX
...XHXKXHK
..XKONNNOJX
..KXOOOQQKX
..XKQOOOQKX
.HHXKXKKXXHX
XKXHHXHXKXKX
O.KHXKKXKHK.O
..XKHKJXKHK
.XHK.XKKX.JK
.XK.XK.K..KX
.K..X..J..K
J..J...K...J
""")

_legend('demon', 'Demogorgon', 'Twin crowned baboons and curling tendrils', """
.O..O....N..N
.KHXK....XHHK
.XLALK..KLALX
.KOAAO..OAAOK
..XYXK..KXYX
...JKKXXKKJ
.IKXXKIJKXXKI
TKJKJXXXKJKJKT
T..JKKXKKJ..T
ITT.JXKXJ..TTI
..T.JJKJJ.T
...KJ...JK
...XK...KX
..OO.....OO
""")

_legend('demon', 'Cthulhu', 'Sea-green head, six tendrils and bat wings', """
....WWGWW
I..WWVVVVW..I
VI.VFVVFVV.IVV
VIVHFFVVHHVIVB
BVVFVVVFVVVVBV
B.VWFWVWVVVV.B
V.WVFVGFGWVV.V
.W.VG.FV.GWV
V.VVF.VW.V.WV
W.V..GGGV..BW
..BWVFVVVVB
..VVBB.BBVV
.VVB....BVV
OOO......OOO
""")
