"""SLEX Tiled trap engravings. Symbols are stable across insertions in rm.h.

The first 22 inherit the classic artwork. Each subsequent entry in trapart.tsv
names its foreground motif, footing and optional detail, in that order. An
optional ! swatch requests a material or literal color from the trap name.
The metadata records the drawing.c color independently, even for overrides.
These cues depict a *known* trap. They never consult its state or its victim.
"""
import csv
from functools import lru_cache
from pathlib import Path

# x, y and z are the highlight, body and shadow. Uppercase pixels are inlays.
TONES = dict(A='ORA', B='ZBE', C='HCK', D='LDY', E='BER', F='GFR',
             G='HGF', H='NHX', I='UIS', J='XKJ', K='XKJ', N='NOQ',
             O='NOJ', P='ZPR', Q='NQR', T='NTS', U='NUI', V='WVR',
             W='ZWV', X='HXK')
ANSI = dict(BLACK='A', BRIGHT_BLUE='B', ORANGE='C', RED='D', BLUE='E',
            GREEN='F', BRIGHT_GREEN='G', YELLOW='H', MAGENTA='T',
            BROWN='J', WHITE='N', GRAY='Q', BRIGHT_MAGENTA='I',
            CYAN='V', BRIGHT_CYAN='W', HI_METAL='P', HI_ZAP='B',
            NO_COLOR='O')

def _library(rows):
    out = {}
    for row in rows.strip().splitlines():
        key, cells, *label = row.split()
        if key in out or not set(cells) <= set('xyz./ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
            raise ValueError(row)
        out[key] = cells.split('/'), ' '.join(label) or key
    return out

BASE = _library("""
arc x...y......x/yx.yB.y...yx.y/.By..xx..B..yx/..VEVEVEVEVE live arcs
blade .N..Q..N..Q..N./.NO.OQ.NO.OQ.NO/RRRYRRRYRRRYRR/RRRRRRRRRRRRRR steel teeth
bow K.........K/OJJJJyyJJJJO/.K..XyyX..K/..XXJRJXXX firing channel
check NNAAOONNAANN/OOAANNAAOONN/AANNAANNAANN/AAOOAAOOAAOO chessboard
crack .OQ..Q...QQ.O./QRAAARRARARQRQ/..RA.RAARRA.R/.....RA..R fracture
down ..Q..y..Q../.R..yyy..R./RRRR.y.RRRR/.RRRRARRRR sunken plate
fog ..QO...Q...Q./.OQOQQOQ.OQQO/QQPPQPPQQQPP/.PRR..RP..R mist
grave .R.Q....Q..R./QRRROOORRRRQR/RRAOAOAOARRR/.RRRAAARRR grave soil
grid .PQQPPQQPPQQ./VRARRARRARRARV/.VRRRRVVRRRRV/..WAAAAAAAW circuit
hatch .XXJJXXJJXX./KRRRXXRRRRRK/KXJJXKJJJJXK/.JJJJJJJJJJ hinged hatch
ice .N..Z...Z..N/WZZWWNNWZWZZW/.BBWWBWWBBBW/..EEEWWEEEE ice
lava D..C.Y..C..D./CHHDCHCHDHCCD/.YCRYDDRYDCY./..RRRCYRRRR molten rock
mud .X..K..X.J..K/KJJXKKJJJKKJJ/.JRJJJJRJJJR/..RJ..JR.RR mire
nest .J.X...J..X.J./JXJKJKXKJXJKJ/.KJXXJJKJXJK/..JJJKKJJJJ nest
pit ..QOPPPQQOQ../.QRAAAAAAAARQ/RAAAAAAAAAAAR/.RRAAAAAARRR open pit
pool ..x..yy.x...y/.xyyxxzyyyxxyz/yzzyyyzzyyyzyz/.zzzyzzzyyzz pool
portal ..y.x....y.x../.xyyzzAAzzyyx/yzAAxyyyyAAzy/.zzyyxxxxyyzz rift
rose .I.U...U...I./UISSIUUISSIIU/.STTISUSSITS/..SSIUSISS rose knot
rune ..x..y..x..y./.yzyyyxxyyyzy/yzAAzzyzzAAzy/.zyyzzzzzyyz glyph ring
sand ..OXXXOOXXX./XKKXKXKXXKXX/.KXKKJJJKKX/..JJJKJJJ dune
scroll OXOOOOOOOOOOX/JOQRQQQRQQROK/OXOQQQQQQQQOX/.JJJJJJJJJJ parchment
sigil .x...y.y...x./yxzzxzyzxzzxy/.zyyzAAzyyz/..zzyyyyzz binding seal
spike .N..N..N..N..N/.O..O..O..O..O/OPQOPQOPQOPQOP/.RRRRRRRRRRR spikes
spring .O..QQQQ..O./PRRRRAARRRRP/.ROOPPPPOOR/..RRRRRRRR spring plate
stone .OQQQOOQQQOO./QPRRQRRQRRPQP/RQQRRQRRQQRR/.RRRRRRRRRR stone slabs
trap ..OOXXXXOO../.XKRRRDYRRKX/XKRRRRDYRRRKX/.JJJJJJJJJJ pressure plate
vent .OPPPPPPPPPO./QRARARARARARQ/PRARARARARARP/.RRRRRRRRRR grate
wire .Q........Q./.PQQOOQQOQP./RR........RR/QR........RQ tripwire
""")

SIGN = _library("""
blade ...N/..NP/.NP/OQ/J edge
bone ON.O/.OO/.NO/NO.O bone
bread .XX./XOOK/KJJ ration
coin .XX/HXXK/HXJK/.KK coin
cut ...D/..DD/.DD/DD/D slash
deny DD.D/.DD/.DD/DD.D denial
die NNNN/NANA/NNNN/ANAN pips
down .ZZ/.WW/BWWB/.BB descent
drop .B/.B/ZWB/BWE/.E droplet
fast X.X/.X.X/X.X haste
flame ..H/.CD/CHD/DHD/.D flame
gear .Q./QAP/.P. cog
glow .N/.H/NHN/.H/.N radiance
half .N/.NR/NPR/N.R split
heart U.U/UDD/.D heart
hit .H.H/.CH/HCH/.D impact
hit2 C.C/.H./CHC/.D crush
leaf ..G/GGF/GFF/F leaf
lock .Q./Q.Q/XXX/XJX lock
loop .WW/W.B/W.B/.BB cycle
minus CCC/DDK loss
moon .N/N./N.Q/.QQ moon
mud ..J/K.KJ/JKJ mud
note .XX/.J/XX/KJ note
plus .G/GHG/.G increase
poison .G/GGG/.F/.G venom
rain Z..B/..W/Z../..B shower
shoe JX/JK/JKX/JJJ boot
skull .NN/NOON/ANNA/.OO skull
sleep ZZZ/.Z/ZZZ sleep
smoke .Q/Q/.Q/Q smoke
star N.N/.H/N.N star
stop YDDY/DNND/YDDY stop
sword ..N/.NP/XP/JX attack
turn .W/BBW/..W/.BB reversal
twins N.B/N.B/W.Z double
up .GG/GHHG/.GG/.GF ascent
wait XXX/.K/.X/KXK delay
wave Q..Q/.QQ/Q..Q vibration
zap ..H/.X/HHH/.X/H spark
""")

# Each motif is drawn bottom-aligned on a 12px field, outlined after painting.
MOTIF = _library("""
acid ...x/...yx/.x.yx.F/.xyGyGz/..yGzyz/G..Gzz/GG..x/...G/..Gz acid splash
alien ..xxxx/.xyyyyz/xyyyyyzz/yAAyyAAz/zyAyyAzz/.zyyyzz/..zAzz/...zz
altar ...N/..CHD/...D/.QQxyyQ/NQzzzzQO/.RQPQPR/.RxyyzR/OQPPPQQO
answer x.x.yyy/x.y...y/x.y...y/xxx.yyy/..y.y/..z.y/..z.zzz forty two
anvil ....xxxxy/..NNxyyyz/..Qyyyyyz/PPyyyyyyz/.Rzzzzz/..zzz/.QRzzzQ/PRRRRRRP
armor xx....xx/xyy..yyz/yyxyxyyz/.yyyyyz/.yxyyyz/.yyyyyz/.KXXXKJ/.zzzzzz breastplate
army .xx....xx/.xy....xy/.yz.xx.yz/xzx.xy.xzx/.y..yz..y/.z.xyzy.z/...yyyy/...z..z
arrow .......xxx/.......xyy/......Qx.y/.....O..../....O/...O/..O/.QR/OOQ/Q.. fletched arrow
ash ..Q..x/.....y.Q/.x.Q/.z....Q/..R.x.yy/.QRRyyxxx/QRRARyzzy ash
axe .......yy/....Q.xyyz/...xxxQyz/..xyyxQOz/..xyyxKOz/...yzK..z/...K/...J/..J/.J
back ..x.xxx/.xxxyyyz/xxy...yy/.xy....z/..y....z/......y/...yyz anticlockwise arrow
balloon ..xxx/.xxyyy/xxyyyyz/xyyyyyz/yyyyyzz/.yyyzz/...z/...Q/..Q/...P
banana ....X/....K/..HHXHH/.HH.X.HH/HH..X..H/.XX.X..X/...XX banana peel
bars N..N..N/P..Q..P/OQQPQQO/P..P..P/P..P..P/QOOPQOQ/P..P..P/R..R..R iron bars
basin .NQQP/.NyyP/.Pyyz/.RzzR/..NOOOOOO/..OWWWWP/...QQPP/..QQP/..RRR
battery ...QQ/.OOOOP/.PyxxP/.PyyyP/.PyyyP/.PzzzP/.PzzzP/.RRRRR
beast x......x/yx.xx.xy/zyyyyyyz/.xAyyAz/.yHzzHy/.zzyyzz/.ONAAOO/..zzzz
bee .NQ..QN/.ON..NO/..O..O/.XAXXAy/JHAHXAXy/.XAXXAz/..z..z
bell ...x/..xxz/.xyyyz/.xyyyz/.xyyyz/.yyyyz/xyyyyyz/zzzzzzz/...X
bin ...QQ/.QQQQQQ/PPPPPPPP/.QRPQRQ/.PRQPRP/.PRPPRP/.PRPPRP/.RRRRRR dustbin
bird .....x/...xxxyH/x.xyAyz/yxyyyz/.yyyzz/yz..J./z..X.X
bishop ...x/..xxz/.xxAyz/.xAyyz/..yyy/..zzz/..xyz/.xyyyz/xyyyyyz
blade ........x/.......xx/......xxy/.....xxyz/....xxyz/...xxyz/..xxyz/.Oxyz/O.RO/J curved blade
block ..xxxyy/.xxxyyz/xyyyyzz/yyyzyyz/yyyzyyz/zzzzyyz stone block
bolt ......xxx/.....xxyy/....Pxyz/...P..z/..P/.P/xyy/zz crossbow bolt
bomb .......H/H...X.C/..JJJX.H/..PP/.QRARR/NRAAAAQ/QAAAyAR/RAAAAAA/.RAAAR/..RRR
bone OQ.....NQ/NOQ...NO/..NO.NO/...NO/..NOON/.NO..NO/NO....NO/.O.....O crossed bones
boot .xyxxy/.yOzzy/.xyyOz/.yOzzy/.yyyyz/.yyyyyx/.yyyyyyz/.zz.zzzz combat boot
boulder ...NQO/.OOQQQQ/.OQOQRPQ/OQQQRPPR/OQQQPPPR/QQPPRPPR/RQQPPPR/..RRRR
box ..xxxx/.xyyyyz/xyyyyyzz/KKJJJJJJ/JJJXJJJz/JJXXJJJz/JJJJJJz
bread ..xxxx/.xKxKxy/xXxXxxyy/xOXXXXyy/yXXXKKyz/zyyKyzz/.zzzzz
bridge ....xxx/..xxyyyxx/.xxyzzzzyx/xxyy....yy/KJ..K..K.J/KJ..K..K.J/JJ..J..J.J
bubble ..xxx/.xN..y/xN....y/x.....y/y.....z/.y...z/..yzz
bug x....x/.x..x/.zzzz/xyAyyx/.yAyx/zyAyyz/.zzzz/z....z
bullet ......xx/....xxyy/...xNQyz/..KXOPz/.KXKPz/QKKJz/.QJz/..J
burst ...y..x/.z.yy.y.z/.yyxxxyy/..yxNxy/yxyxNxyyy/..yxxxz/.yyz.yyz/.z...z explosion
candle ...x/..xy/..Nyz/...z/..OOO/..NOQ/..OOQ/..OOQ/.XXKKK
cannon ......QQ/.....QPP/...OQPPQ/..QPRR/.QPPQ/QPRRRX/.XKKXX/KKXJXKJJJ/.KKKK
chain ..xx/.x..y/.x.yy/..yz/.xy/y.y/yy linked rings
chaos .x..y..x/yx.xy.zx/.yxxxxz/..xNXx/zyxxxxxy/.z.xy.z/.y..z.y eight rays
chasm xxQ...Oxx/yyQ..Qyy/zy...Qyz/.zy.Qyy/...Qyz/..Qy/..z
check xxxAAAxx/xxxAAAxx/AAAxxyAA/AAAxxyAA/yyyAAAyy/yyyAAAyy chequers
chest .XXXXXX/.KXKXKXK/KXKXKXKXK/QQQQQQQQQ/JJJXHXJJJ/JJJXXXJJJ/JJJJJJJJJ/RJJJJJJJR
chisel .....xx/....xyy/...Qyy/...Qz/..Q/.P/.R/QQQQQ engraver
cipher x.y.xx./y.y..y/.x..yy/x.y..y/x.y.yy code
claw .x..x..x/x..x..x/x..x..x/y..y..y/.y..y..y/.y..y..y/..z..z..z
claymore ........Nx/.......Nxy/......Nxyz/.....Nxyz/...QNxyz/...Qxyz/..QxyQ/.J..QQ/J/X greatsword
clock ..xxx/.xNNNy/xNNAONy/xNNAONy/yNNAAPz/yNONONz/.yOOOz/..zzz
cloud ...xxx/.xxyyyz/xyyyyxyx/xyxyyyyz/.yyyzzz/..zz.y/....z
clover ...xx/..xxyy/..xyyz/xxyyyxx/xyyyyxy/yyzxyyz/...yzz/..y
coin ..XXHX/.XHXXKJ/XHXXXKKJ/XHKKXKKJ/XHKKXKKJ/XXHXKKKJ/.XXXXXJ/..JJJJ
cross xx....xx/yyy..yyy/.yyyyyy/..yyyy/..yyyy/.yyyyyy/yyz..zyy/zz....zz failure cross
crown H...H...H/y..yyy..y/xyxyxyxyy/xyyDyyHyz/.yyyyyyz/.zzzzzzz
crystal ...N/..Nxy/.Nxyyy/Nxyyxyz/xxyyxyz/.xyyyz/..xyz/...z
cube ..xxxxxx/.xNQOQOz/xyyyyyzz/x....yzz/x.yy.yzz/x.yy.yz/x....y/yyyyyy
cup .xxxxxx/xxyyyyzx/xyyyzyzy/.yyyyyz/..yyyy/...yz/..xyyz/.zzzzzz trophy
curse ..xxxx/.xyyyyz/x...yyz/z..yyyz/..yyyz/..yz/..z/..y curse hook
dagger ......xx/.....xxy/....xxyz/.Q.xxyz/.Qxyzz/..yz/.J.Q/J..Q
devil x......x/xy....xy/.yyyyyy/.yHyyHy/..yAAy/..zyyz/...zz/...z
die .xxxxx/.xyyyyx/yyAyyAy/yxyyxyy/yyAyyyy/yyyyyyy/zzzzzzz
disc ...xx/.xyyyyx/xxyXXyyz/.yyyyyz/..zzzz
door ..xxxx/.xxyyyz/.yJXJyZ/.yxKXyz/.yXJXHz/.yJJJyz/.yKKKyz/.zzzzzz
drain .xxyyyxx/xyzyyyyz/yz.xx.zz/zyz.xxyy/.yzzzyy/..yyyz/....z whirlpool
drop ...x/...x/..xxy/..xyy/.xxyyy/xNxyyyz/xxyyyyz/.yyyzz/..zzz
dung ...K/..XKK/...KJX/..XKJJK/.KJJKKJ/KKJKKJJK/JJJJJJJJ
dust x.....y../..y.x../.x...yy/y..y..z/..z.xy/y...yyz/..zzzyz disintegration
dynamite ...HC../....J./.XD.DJ.D/HDYDDHDY/DDYDDYDY/QOQOQOQQ/DDYDDYDY/DDYDDYDY/YYAYYAYA
elements ..CH...Z/..HD..ZB/..DD..BE/....N/.FG..QOO/FGG..OQP/FF....RR
eye ...xxx/.xxNNNxx/xNNyAyNNy/yNNAAANNO/.yyNNNyy/...zzz
fall ...xx/...xx/...xy/...yy/xxyyyyxy/.yyyyyy/..yyyz/...zz falling arrow
fan ...xxy/x..xyy/xy..yz/xyyyQ..xy/.zzzQyyyx/...yy..zx/..yyz/..yzz
fang NNOQQONN/NOyyyyON/O.QyyQ.O/..YDDY/...DD/...D
fast xx..xx/.yy..yy/..yy..yy/.yy..yy/zz..zz fast forward
field ..x.x.x/xy.y.y.y/yy.y.y.y/yy.y.y.y/yyyyyyyy/.zzzzzz energy field
filter xxxxxxxx/.yyyyyy/..yyyy/...yy/...yz/...z funnel
fish ...xyy/...yyyx/xyyNyyxx/yxyyyyAy/zyyyyyyz/..zyyy/....zz
fist ..x.x/xyxyyxxy/xyxyyxyy/xyyyyxyy/yxxzzzyy/yxyyyyyz/.yyyyyz/..zzzz
flag .X/.Jxxx..y/.Jyyyxyy/.Jyyyyyz/.Jzzzzz/.J/.J/.J
flame ....x/...xy/...yy/.x.yyx.y/.xyyyyxy/yyxxxyyz/yxxNxyyz/.yxNxyz/..zzz
fork QQ.....QQ/.PJJJJJP/.PP...PP/..PP.PP/...PPP/....P/....J/....J/....J slingshot
fountain .x....x/x.xx.x.x/..yxyy/..yxyy/QQQQQQQQ/.OPPPPQ/...PQ/..QPPQ/.QQPPPQ
frog .xx..xx/.Nx..Nx/.yAyyAy/yyyyyyyy/x.zzzz.x/y.yyyy.y/yy....yy
frost ...N/x..x..x/.x.x.x/..xxx/NxxxNxxxy/..xxx/.y.y.y/y..y..y/...y snow crystal
gate ..xxxxx/.xQyyQyy/xQzyyyzQy/xyyAAAYyy/xyAAyAAyz/xyAyAAyyz/xzAAAyAyz/xzAAyAAyz/xzAAAAAyz
gear ...xx/.x.yy.x/xyyyyxy/.yxAAyy/xyyAAyyy/.yyyyyy/.z.yy.z/...zz
gem ..xxxxx/.xNxxxyy/Nxyxyyyyz/.xyxyyyz/..xyyyz/...xyz/....z
gender ...xxx/..x..yx/..x..yx/...yyy/....y/..yyyyy/....y/....z
ghost ..xxxx/.xNxyyy/xxyyyyyy/xyAyyAyy/xyyyyyyy/yyyzzyyz/yzyyyzyz/z..z..z
giant ..xxxy/..yAyz/..zzzz/.xyyyyx/xyyyyyzy/yzzyyyzy/y.y..y.y/..y..y/.zz..zz
glass .xxyyy/xBNUXWy/xPWGDWy/yWEUITy/yHXCHWy/yWTWVEz/zzzzzzz stained glass
glove ..x.x/x.x.y.y/y.y.y.y..x/yyyyyyy.xz/yyyyyyyyz/zyyyyyyz/.zzzzzz glove
glue ...x/..xxy/..xyy/.yxyyz/xyyyyyzxx/yzyyzyyyz/z.y....z
grass x....x..y/.x.y.x.y/.xxxyxyy/..yyyyy/..zyyz grass blades
grave ..QOQQ/.NQOQQQ/.QQRQQP/.QRRRQP/.QQRQQP/.QQRQQP/PRRRRRRP headstone
grid .x.x.x./xxxxxxx/.y.y.y./yyyyyyy/.y.y.y./yyyyyyy/.z.z.z.
half .xx..xy/xxy...yy/xyy..yyz/xy..yyyzz/yyy..yyz/.zz...z bisected disc
halo .xxxxx/xy...xy/.yyyyy/...x/..xxx/...y
hand .x..x.x/.x.xx.y.y/.y.xx.y.y/.yyyxyyxy/x.yyyyyyy/xyyyyyyyz/.yyyyyyz/..zzzzz
head ..xxxx/.xyyyyyz/.xyyxyyz/xyyyAyyz/.xyyyyyz/.yyyyyz/..zzyy/....zz
heart .xxx.xxx/xNxxxyyyy/xyyyyyyyz/.yyyyyyz/..yyyyz/...yyz/....z
heel x..x/xyxz/yyyz.yz/zyyyzxyz/z.yyyyyyz/z..zzzzzz/z heeled shoe
helm ...xxy/.xyyyyyz/xyxyyyyz/yyyyyyyy/zzzyzzzz/y..y..yz/y..z..z helmet
hill ....x/...xxz/..xNxy/..xyyyz/.yyzyyzx/xyzyyyxxz/zyyyyyyyzz mountain
horn ........x/.......xx/.....xxy/....xQxy/...xxyy/..xQxyz/.xxyzy/xQxyz/yyz spiral horn
horns xx....xx/xy....xy/xyz..xyz/.xyyyyz/..yDDy/..yyyy/..z..z
hourglass xxxxxxx/.QXXXQ/.QXKXQ/..QXQ/...X/..QXQ/.Q.X.Q/.QXXXQ/zzzzzzz
icicle NNZZWWW/ZWBZZWW/.WBZZB/.W.BWB/.W.BW/...B/...B
info ...x/...y/......../..yy/...y/...y/...y/..zzz information
javelin ........xy/.......xxy/......Qyy/......Jz/.....K/....K/...K/..K/.K/J
key ......xxx/.....x..xy/.....xy.yz/....xyyyz/...yy/..yyyz/.yy/yyz/.z
knife ........N/.....xxyy/....xxyyz/...xxyzz/..Qzzz/.K/J
knot .x..xy/.yxx.y/..xyxy/.xy.yxz/y..x..z/zyyyyzz/...y
lamp .....xx/...xxyy..x/x.xyyyx.y/xxxxxyyxy/.yyyyyzz/..yyy/.zzzzz
lava ..C...D/..H..CH/.HHC.HD/.DHHCDH/HCHHDDHD/CDDHDYYD/.YDDYYY
layers ...xx/.xxxyyy/xyyyyyyz/.yzzzzx/.xyyyyz/.zzyzz/..zyz
leaf .....xxx/...xxyyy/..xxyxyz/.xyyxzyz/xyxxzyzz/xyyzyz/yyzzz/z
leg ..xxxy/..xyyy/..xyyy/.yyzz/.yy/.yy/.yyx/.zzzzz
lens .xxxx/.xNNxy/xN..xy/x...yy/.xyyyQ/.....QK/......KJ/.......J lens
lever .....xx/....xxyy/....xyyz/....Qzz/...Q/..Q/.QP/QQQPP
lie .xyyxx/xyyxyyz/yyAyyAy/yyxxxxz/.yzzzyyyyy/..yyyz long nose
list .xxxxxxx/.xAyyAAz/.xyyyyyz/.xAyAAAz/.xyyyyyz/.xAyyAAz/.zzzzzzz menu
lock ..QQQ/.Q...Q/.Q...Q/xxyyyyy/xxyAyyz/xyyAyyz/xyyyyyz/zzzzzzz
loop ..xxxx/.x...xy/x..y.yy/x...yyyz/y/y..x./.yyyyz/...zz
mace .....x.x/....xyyyx/....xyxyz/...Qyzyyz/..QP..z/.QP/QP/K/J spiked mace
machine .Q.x.Q/.Q.y.Q/QQQQQQQQ/RAAyRAAR/ROOQQOOR/RARAARAR/PRR..RRP
magnet xx....xx/QQ....QQ/xy....yz/xy....yz/xy....yz/xyy..yyz/.yyyyyz/..zzzz
map xx...xx/xOx.xOOy/xOXyNQOy/xOQXOOQy/xOOyXOOy/xOQOOXQy/xxyOOyy/..Oyy
mask x......x/xyxxxxxy/yyAyAyAy/zyyyyyyz/.yyzzyy/..yyyy/...zz
meter .......x/.......y/....x..y/....y..y/.x..y..y/.y..y..y/zzzzzzzz bar graph
mine ...xxy/..x...y/.y.....y/xxyyyyyyy/yzAAAAAyz/yzAAAAAyz/yzAAAAAyz
minus xxxxxxx/yyyyyyy/zzzzzzz reduction
mirror .xxxxx/xNQQPxy/xNPPPPy/xPPQPPy/xQQPPPy/.yyyyy/...y/...z
monster x......x/xy....xy/.yxxxxz/.yAyyAy/.yyyyyz/yNONNONz/..zNNz fangs
moon ...xx/..xy/.xy/.xy/.yy./.yy...x/..yyyy/...zz
mouse ...Q/..Q/...Q/.xxyyz/xxyyyyz/xxyzyyz/yyyyyyz/.yyyyz/..zzz computer mouse
mystery ..xxx/.x..yy/....yy/...yy/..yz/..z/..../..y unknown
nest .NN..NN/ONNOONNO/OOOQOOOQ/JXJJXJKJ/.KXKJXK/..JJJJ
nexus .x.....x/.y.xx..y/.yxyyxyy/..yAAy./yyyyxyyy/y..yy..y/y......z
noise xyx.zy.yy/.zzyy.yyy/xy.xyxy/y.zzx.y.x/yyx..zzyy/zx.zx..y signal breakup
note ...xxx/...y.y/...y.z/...y/...y/.xyy/xyyz/.zz
nurse .NNNNN/.NNDNN/.NDDDN/.NNDNN/.XXXXX/xNXyAyx/yxyyyyz/..zzz healer
pack ..KKK/.K...K/.xxyyyz/xyyyyzzz/xyyXyyyz/yKXXXKyz/zKKJKKzz/.zzzzzz backpack
pain ..y..x/..xyxy/YDxyxDy/..yxxy./.xyDyDx/.y.D..y/...Y
paint ..xxx/.xx.Dyy/xyGyxyyz/xyyxxAyz/yByyyyz/.yyyyX/..zzzzz palette
pants xxxxxxx/yXXXKyz/yyyxyyz/yyz.yyz/yyz.yyz/yyz.yyz/zzz.zzz
patch ...y.y/.xxyyyx/xyxxxyz/.yxyyyzy/yxyyyyz/.zzzyzz/..y..y stitched patch
paw ..x..x/.xy..xy/y.y..y.y/y..xx..y/..xyyy/.xyyyyz/.yyzzyz
pendulum ....Q/....P/...P/...P/..Q/.xxyy/xyxyyz/xyyyyz/.zzzz
percent xx.....x/xy....y/.....y/....y/...y/..y...xx/.y....xy/y
perfume ...XHH/....K/..xxxyy/..yzzzy/..xNNxy/.xyyyyzz/.xyyyyyz/..zzzzz atomizer
pick ....QQQ/..OQPPOQ/.QPRRK.P/Q..KK..P/...K/...J/..J/.J pickaxe
plant ..x..xx/.xy..xy/..yyxy/x..yx..x/yyyyyyy/..zyzz/...y/...z
plasma ...x/.xyyxyx/.xNWxyy/xyNWNyyx/.yyyWyz/.yxyxyz/...z
plug ..Q..Q/..P..P/.xxxxxx/.xyyyyz/.zyyyyz/...zz/...Q/....P
portal ...xx/.xxxyyz/xxy..yyz/xy.yx.yz/xy.yz.yz/xy..yyyz/.xyyyyz/..zzzz
psi x..x..x/y..y..y/y..y..y/.yxyyy/...y/...y/..zzz mind
quake ...x/..xx/..yx.x/..yyyyx/.yyyyyyz/y.yyyy.zz/..yz.y/..z..z
question ..xxxx/.xx..yy/.y...yy/....yy/...yz/...z/...../...y question mark
rain ..QQQQ/.NQOOQQQ/OQQPPQQQP/RRRRRRRRR/.x..x..x/y..y..y/..z..z
rainbow ...DDDD/..DCCCCD/.DCHHHHCD/DCHGGGGHCD/CHGBBBBGHC/HGBE..EBGH/GBE....EBG
ray .......xy/..x...xy/..y..xy/x.y.xy/.yyxyyyx/..xyz/.xy.y/xy..x beam
razor .NQQNQQN/OQQQQQQO/RRPQQPRR/OQQQQQQO/.NQQNQQN razor edge
ribbon .xxx..xxx/xyyyxxyyy/zyyyXXyyy/.zzxxyzz/..xy.yz/.yy..yz/.z....z
road ...xxyy/...yNyz/..yyNyyz/..yyyyyz/.yyyNyyyz/.yyyNyyyz/zzzzzzzzzz
rock ..xx/.xxyy/xyyyyz/yyyyyz/.zzzz
rocks ...xx..QQ/Q.xyyz.PR/P.zyyz/.Q..z.yy/.....xyyz/OQQ..zyzz/.RP falling rubble
ruler xxxxxxxx/yAyAyAyz/yAyAyAyz/yyyyyyyz/zzzzzzzz
saber .......W/......WN/.....WN/....WN/...WN/..WN/.QQQ/.R/PR glowing sword
sand ...x/.x...x..x/..y..yxx/.xyyyxyy/yxyxyyyy/zzzyyzzz
scales ...x/..xyx/xxxxxxx/y..y..y/y..y..y/yy.y.yy/...y/..zzz
scatter x.x..x/yy.....yy/...y...yy/..xy./y.yy...x/..zz..zy
scent ..x..x/.y..y/.y..y/..y..y/..y..y/.z..z
screen .QQQQQQQQ/QQxxxxxyyP/QxyyyyyyzP/QxyxyxyyzP/QyyyyyyyzP/PRRRRRRRP/...QPQ/..PPPPQ
scroll .xxxxxxx/xNONNNNy/xOQQOOOy/.NNOQOOy/.NQQOOOy/.NOOOONy/xxyyyyyz/zzzzzzz
seven xxxxxxx/yyyyyyy/.....y/....y/...y/..y/..z seventh glyph
shield xxyyyyyzz/xNNxxxyyz/xxyxyxyyz/xyyyyyyyz/.yyyyyyz/.yyyyyyz/..yyzyz/...zzz
ship ....x/...xxx/...yzy/.x.yNy.x/.xyyyyyx/xxyyyyyyx/y..zzz..y/...D.D
shirt .xx...xx/xyyxxxyyz/xyyyyyyyz/y.yyyyy.z/..xyyyz/..xyyyz/..yyyyz/..zzzzz
shoe xxy/xyyxx/yxyyyxx/zyyyyyyy/QQQQQQQQ/zzzzzzzz platform shoe
shovel .xxx/x...y/.xxx/..J/..J/..J/NNQPP/OQQPP/.QQP/..P
shuffle x.....x/.yy..yxy/..y.y..z/...y/..y.y..x/.y...yyy/y.....z
shuriken ...xx/...yx/..xyzyyxx/xxxyAyz/..zyyy/....y/....z throwing star
skull ..xxxx/.xNxyyz/xyyyyyyz/xAAyyAAz/yAAyyAAz/.yyAAyy/..yAyA/..zzzz
sleep xxx/...y/..y...xx/.y.....y/yyyy..y/.....yyy slumber
slime ....xxx/.yyxxyyz/xyyyxyyyz/xyyyAyyyz/yyzyyyzyz/y..y.y..z/z..z
sling .......xx/..QQ..xyy/.Q..Q..zz/K...K/K..K/.K.K/.JJ/..J sling and shot
smile ..xxxx/.xxyyyz/xyAyyAyz/xyyyyyyz/yAyyyyAz/.yAAAAz/..yyyy
smoke ...QQ/.Q.Q..Q/Q...QQ/..x..Q/.yxxyyz/xyyyyyyz/.yyyyyz/..zz.z
sock xyyy/xyyy/OOOO/xyyy/xyyyxx/xyyyyyy/.zzzzzz
sound ....x/..xx..Q/.xyy...Q/xxyy.Q.Q/xyyy.Q.Q/.yyy...Q/..zy..Q/....z speaker
spark ....x/...xy/..xy/..xyyyy/....yy/...yy/..yz/..z
spear ........x/......xxy/.....xxxy/.....yyz/....K/...K/..J/.J/J
spike ....x/....x/...xy/...xy/...xy/..xxyz/..xyyz/..xyyz/..zzzz
spikes ...x/...x..x/x..x..y/x..xy.y/y.xyzyy/y.xyzyyz/yxyyzyyz/zzzzzzzz
spiral .x....y/.xy..xy/..yxxy/...yy/..yyxy/.yy..xy/.y....y double helix
stairs ......xxx/......yyz/...xxxzzz/...yyz/xxxzzz/yyz/zzz stairway
star ....x/...xxx/xxxxyxxxx/.yyyyyyy/..yyyyy/.yyy.yyy/.yy...yy
stars ..x/.xyx/..z...x/.....xyx/.x....z/xyx/.z
statue ..OOQ/.NQQQP/.QQRRR/.OQRR/.PQQQ/..QP/.OQQP/QQQQPP/PRRRRP stone bust
stop .xxxxx/xyyyyyy/xxNNNyy/xyyyyyy/.zzzzz
storm ..QQOQ/.OQOQQQ/QQQPPPPQ/PRRRRRRP/...H..x/..HX.y/.XHH/..H
sun x...x...x/.y.xxx.y/..xyyxy/.xyyyyxy/xxyyyyyyx/.yyyyyyy/..yyyyy/.y..z..y
swarm x.x..x.x/.y....y/y.y..y.y/...x.x/x.x.y/.y.y.y/y.y...x.x/.......y
swirl ..xxxx/.xx..yy/x...y.yz/x..xy.yz/xy..yyy/yy...z/.yyxx
sword .......Nx/......Nxy/.....Nxy/....Nxy/.X.Nxy/..Xxy/..XX/.J..X/J
swords x......x/xy....xy/.xy..xy/..yxxy/...yy/.KyyyyK/..K..K/.J.KK.J/J......J crossed swords
target ..xxxx/.xy..yx/xy.yy.yx/y.yAAy.y/y.yAAy.y/yy.yy.yy/.yy..yy/..yyyy
tentacle ..xxxy/.xy..yx/x....yz/x..xyyz/..xyyz/.xyyz/.xyyy..x/..yyyyyz/..zzzzz
throne x......x/xx....xx/xyyyyyyz/xyKKKKyz/xyKDDKyz/yyKKKKyy/xxyyyyxx/yyzzzzzy/zz....zz
tome .xxxxxxx/xNyyyxyyz/xxyyXyyyz/xyyXHXyyz/xyyyXyyyz/xyyyyyyyz/xOOOOOOOz/.zzzzzzz spellbook
torch ...xy..y/..xyxyy/..xNyyz/..yyyz/..QQQQ/...KJ/...KJ/...KJ
tree ...xx/...xyy/..xyxxz/..xyyyz/.yyxyyyz/xyyyyyyyz/...KJ/...KJ
tub yyyyyyyyy/.yNNNNNy/.yyyyyyz/..zzzzz/..P...P
tunnel ..xxxx/.xxyyyy/xyy..yyz/xy....yz/xy....yz/xy....yz/xy....yz
turn ..xxx.x/.xyyyxx/yy..xxxx/y...yyy/y/.y...y/..zyy clockwise arrow
twins .xx...xx/xyyz.xyyz/xyyz.xyyz/.zz...zz/.xx...xx/xyyz.xyyz/y..z.y..z
vial ..XX/..KK/..NO/..NO/.NNOQ/NyyyxQ/OxyyyP/OyyyyP/.PPPP
virus x..x..x/.yxxxz/.xyyyz/xyAyyyz/.yyyyz/.yyzyz/x..z..z
wall QOOQROOQQ/QQPPRQQPP/RRRRRRRRR/OPROQQRPQ/PPRQPPRQQ/RRRRRRRRR
wand .......H/....x.HNH/.....X.H/....y/...y/..y/.z/z
water .x..x..x/..xyyyx/x.yxxyy.x/.yNyyyxy/..yyyyy/...zz
wave ...xxyyy/..xxxy/.xNyy..x/.xyyyyxz/xyyyyyyzzz/yyzyyzyyzz/zzzzzzzzz
web x..x..x/.xyyyx./.yxyxy./xyyyyyx/.yxyxy/.xyyyx/x..x..x
weight ...QQ/..P..P/..P..P/.xxyyyz/.xyyyyz/xyyyyyyz/xyyyyyyz/zzzzzzzz
wing ......xxy/....xxyyz/..xxxyyz/.xyyyzz/xyyxyyz/yyyyzz/.zzz
witch ....x/...xy/..xyyy/.xyKKKz/xyyyyyyz/.QOAOOP/.QOOOOP/.Q...P
wolf x......x/xy....xy/xyyxxxyz/.yyAyyA/.yxyyyy/..zyyA/..yyzz
worm .xx..xx/xyy.xyyz/xxyyxxyy/xyyx..yz/.....yyz/..yyyyz
zap .....xxx/....xxy/...xxy/..xxxyyy/....yyy/...yyy/..yy/.y lightning
""")

def _paint(code, color):
    spec, _, pigment = code.partition('!')
    parts = spec.split('.')
    motif, foot = parts[:2]
    accent = parts[2] if len(parts) > 2 else ''
    if len(parts) > 3:
        raise ValueError(spec)
    tone = TONES[pigment or ANSI[color.replace("CLR_", "")]]
    canvas = ['M'] * 256
    def put(design, x, y):
        pixels = {}
        for j, row in enumerate(design):
            for i, p in enumerate(row):
                if p == '.':
                    continue
                if not 0 <= x+i < 16 or not 0 <= y+j < 16:
                    raise ValueError((code, x+i, y+j))
                pixels[x+i, y+j] = tone['xyz'.index(p)] if p in 'xyz' else p
        for i, j in pixels:
            for u, v in ((i-1,j), (i+1,j), (i,j-1), (i,j+1)):
                if 0 <= u < 16 and 0 <= v < 16:
                    canvas[v*16+u] = 'A'
        for (i,j), p in pixels.items():
            canvas[j*16+i] = p
    base, label = BASE[foot]
    shape, desc = MOTIF[motif]
    put(base, (16-max(map(len,base)))//2, 16-len(base))
    w = max(map(len,shape))
    put(shape, (16-w)//2 + int(bool(accent)), 11-len(shape))
    if accent:
        detail, detail_desc = SIGN[accent]
        put(detail, 1, 1)
        desc += ' with ' + detail_desc
    return ''.join(canvas), desc.capitalize() + ' over ' + label

@lru_cache(maxsize=1)
def _render():
    out = {}
    with Path(__file__).with_suffix('.tsv').open(encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            symbol = row['symbol']
            if symbol in out:
                raise ValueError('Duplicate trap ' + symbol)
            out[symbol] = _paint(row['art'], row['game_color'])
    return out

def drawings():
    return {key:val[0] for key,val in _render().items()}

def notes():
    return {key:val[1] for key,val in _render().items()}
