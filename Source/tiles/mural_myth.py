"""Mural plates for the mythical creatures, restless dead and their kin.

All patterns are drawn directly on the tile grid. Lowercase letters are
material roles, capitals are inks, a dot leaves the layer underneath intact.
A plate is assembled on a 16 x 16 canvas before any contour is drawn.
For off-type creatures the old figure is the underdrawing, so a dragon
class vehicle keeps its wheels and a spore never acquires a human head.
"""
from collections import Counter
from zlib import crc32
import re

from monster.paws import Canvas
from monster.traits import _INK
from pigment import ANSI

FAMILIES = frozenset("""
dragon angel archfiend demon imp jabberwock grue umber xorn ghost lich
zombie mummy wraith vampire yeti naga nemese
""".split())

# Shadow, local hue, reflected light, glint. Black dragons are ink-black
# along the wings with a cool reflected edge, distinct from silver scales.
_RAMPS = {
    'A':'ARPZ','B':'EBWZ','C':'KCLH','D':'YDCH','E':'SEBZ','F':'VFGW',
    'G':'VFGH','H':'KXHN','I':'STIU','J':'RJKX','K':'JKXL','L':'JKLO',
    'N':'QPZN','O':'RQON','P':'RPZN','Q':'RQON','R':'ARQP','S':'RSTU',
    'T':'ASTU','U':'STUN','V':'RVWZ','W':'VBWZ','X':'JKXH','Y':'AYDC',
    'Z':'PBZN',
}
_GEMS = {
    'fire':'DCH','magma':'DCH','volcano':'DCH','lava':'DCH','flame':'DCH',
    'ice':'EBZ','frozen':'EBZ','frost':'EBZ','cold':'EBZ','winter':'EBZ',
    'venom':'FGH','acid':'FGH','poison':'FGH','plague':'FGH','slime':'FGH',
    'wind':'VWZ','sea':'VWZ','water':'VWZ','mist':'VWZ','cloud':'VWZ',
    'death':'STU','nether':'STU','void':'STU','shadow':'STU','magic':'STU',
    'storm':'BXH','lightning':'BXH','thunder':'BXH','electric':'BXH',
    'sun':'CXH','holy':'XHN','gold':'XHN','golden':'XHN','blood':'YDU',
}


def _stamp(c, x, y, pattern):
    for dy, row in enumerate(pattern.split('/')):
        for dx, k in enumerate(row):
            if k != '.':
                if not 0 <= x+dx < 16 or not 0 <= y+dy < 16:
                    raise ValueError('Plate outside the tile: '+pattern)
                c.dot(x+dx, y+dy, k)


# Each animal has a real jaw line, a dark socket, paired nostrils or teeth,
# a breast plate that curves under the chin, and an articulated near wing.
_SNOUTS = (
    '..hhtb/.hbAabs/hbbhbs/sAAbbs/.OtAss/..ssb',
    '...htb/..hhAbs/.hbeAbs/hsbbbs/AAAAss/.OtOss',
    '..htbbs/.hAAhbs/hbebbs/sbbAs/.sAOss/..sbs',
    '...htbb/..hAebs/.hhhbs/bAbAhs/.OAAOs/..sbbs',
    '...htbb/..hhbb/.hhAebs/hAbbbbs/.sstAs/..ssbs',
    '..htbhb/.hbAebs/hhhbbbs/bAsAs/.OtOAs/..sbbs',
)
# Gilded horns, antler hooks, coral horns, swept ears, blade crest.
_HORNS = ('...N/..NO/.OQ', '.N..N/.O.ON/.QOP', 'N..N/NO.O/.QO',
          '..tth/..hb/.bs', '..N/..O.N/.OOO', 't.t./hbhb/bbs',
          '..h..h/.hbhhb/.bbbs', '...N/.NON/.OQ')
_WINGS = (
    (8, 1, '....tt/..hhbs/.hbbbs/hbs.bs/hbs..s/bbs/bs'),
    (8, 2, '...htth/..hbbbs/.hhbs.b/hhbss.s/hbss/bbs'),
    (8, 1, '.th/.hbhh/.hbbbh/hhbsbhb/hbs.sbs/hbs..s/bss'),
    (8, 3, '.....t/.thhhb/hhbbbs/hbbsbs/bs.ss'),
    (8, 2, '...tth/.hhb.hb/.bhb.bs/hhbs.s/hbs/bss'),
    (8, 1, '...t/..thhh/..hbbbh/.hbbs.s/.hbbs/hbs/bbs'),
    (8, 2, '....thh/...hbbs/..hbhbs/.hhbs.s/hbbs../bs'),
    (8, 1, '..tthh/..hbb.h/.hhbs.b/.hbss/hhbbbs/hbs..s/bs'),
)
_TAILS = (
    (10, 7, '....t/...hh/...sb/...bs/hhbs/bss'),
    (10, 8, '...th/....b/...hb/hhbb/bss'),
    (10, 9, '...th/....b/hh..s/sbbsb/.ssb'),
    (10, 10, 'thh/bbbhs/..ssb/...bs/..hb'),
    (10, 8, '..t/..hb/...sb/hh.bb/.bbs'),
    (10, 8, '....h/..thb/...sb/hhbs/.bs'),
    (10, 10, '..hhh/hbs.s/bbs'),
    (10, 9, '....h/...hs/hh.b/.bbs/..s'),
)
_TALONS = (
    '.hbs..hbs/.bs....sb/NOs...NOs',
    '..bs..hbs/.hb...sb/Obs...NOs',
    'hhs..hbs/sb....sbs/.Os....NOs',
    '.bs..hbbs/sbs...bs/Os...Nbs',
    '..bs...bs/..sb..hbs/.NOs.NOss',
    '.hhbb..ss/.b.....sb/NOs...Obs',
)
_PLATES = (
    '.hbbb/.Omsbthhh/..mmhbhbbs/..mmdhbbbs/..smmmbss/..bs.sbs',
    '.hbbb/.mmsbbhth/..mmthhbbs/..smdhbbs/..smmbbss/..bs.sbs',
    '.hbbb/.Ombbhhhb/..mmhbbsbs/..smmhbbs/..ssmdhbs/..bs.sbs',
)


def _dragon(c, n, z, size):
    small = (size < 3 or re.search(r'\b(baby|wimpy|wee|tiny|young(?! adult)|crawl)\b',n))
    # Wing and tail hang behind the chest. The near foot sits on top of
    # the belly. A whelp has a snub nose, a big eye and unfledged wings.
    face, wing, tail, foot, horn, belly = (z//d for d in (1,7,41,503,2371,19013))
    if small:
        wings = ('..ht/.hbs/hhs/bbs', '.thh/.hbs/hbs/bs',
                 '.th/.hbb/hbbs/bss', '...h/.htb/hbss/bbs',
                 'th/hbh/hbbs/bs.s', '.thh/hbb/hss/bs')
        heads = ('.httb/hhAebs/hsbbbs/sAOsb/.sbs',
                 '..hhb/.hAebs/hhbbbs/bAsss/.sbs',
                 '..thbb/.hbAeb/hAbbbs/.OAsb/..ss',
                 '.htbb/.hAebs/hhbbbs/bsAOs/.ssb')
        ears = ('..th/.hb', '.N/.O', 'h.h/bb', '.O.O/.QO', '..tt/.hb')
        _stamp(c, 9, 5-(wing%2), wings[wing%6])
        _stamp(c, 3, 4-(horn%2), ears[horn%5])
        _stamp(c, 2, 5, heads[face%4])
        _stamp(c, 5, 9, 'hbhthh/mmbhbbs/smmbbbs/.smbbs')
        _stamp(c, 10, 9, ('...h/..hb/hbb/ss','..th/..sb/hbs',
                            '...t/...b/hhbs/sss','...t/..hb/..s/bbs')[tail%4])
        _stamp(c, 4, 12, ('.bs..bs/Os..Oss','.hs..sb/.Ob..Obs',
                           '.bs...bs/Obs..Os','hbs..bs/.O..Obs')[foot%4])
        return 'fledgling dragon'
    _stamp(c, *_TAILS[tail%8])
    _stamp(c, *_WINGS[wing%8])
    _stamp(c, 3, 6, _PLATES[belly%3])
    _stamp(c, 2, 12, _TALONS[foot%6])
    _stamp(c, 3, 1-(horn%2), _HORNS[horn%8])
    _stamp(c, 1, 3, _SNOUTS[face%6])
    # Separate neck from eye even on black, amber and white heads.
    if any(k in n.split() for k in ('old','ancient','elder','master','great')):
        c.dot(7, 5, 't')
        c.dot(7, 7, 'm')
    return 'winged dragon'


# Distinct, whole-tile studies. Each string is a left-aligned stack of rows
# inside the one-pixel outline margin. Do not scale or antialias these marks.
_STUDIES = {
    ('dragon','hydra'): (
        'river hydra',
        '.....hth/....hAeAb/.ht..bhbs..ht/hAeb..bs..heAb/bhbs..bs..shhb/.sb..hbs..bs/.hb..hbs..bs/..hb.hbs.hb/..hbbhbbhb..h/...hmhmhbb.hb/...bmmbhbbsb/..hbsbbbsbs/..bs....sbs/.OOs....Oss'),
    ('dragon','wyvern'): (
        'swooping wyvern',
        '...t........t/...hh......hh/..hb.s....hbs/..hbbs...hbbs/.hb.bs..hbs.s/hb..hbs.hss./s...hbbhbs/..Othhhbbs/.heAbhbbhbss/hAbbsmbbs..sb/.OAsssbs..hb/....hb.sb..st/...NO..NO..bs/..........hb'),
    ('dragon','dragon'): (
        'ember dragon',
        '..O...N...tth/...Oht..hhb.b/..hheAb.hbbss/.hAbbbs.hbs.s/.sAAOs.hbs/..Obbs.hbs/.t.smbhbbb..ht/ta..mmbhhhb..b/....smbbbbs.bs/....hmmmdhhbs/..hbsmmhbbs/..s..sbs.sbs/.OOs.hbs..sb/....OOs..OOs'),
    ('dragon','sea dragon'): (
        'cresting sea dragon',
        '.....h...h/....hbh.hb/..htbbbhb/.hhAebbs/hAbhbhbs/.sOAsbbs/...hhmbs...t/....mmbs..hb/....smbs.hhbs/..hthmbbhb.bs/.hbsmmbbb..bs/hbs.bbhhs.hbs/s..ttbbbbsbs/....sssss'),
    ('angel','angel'): (
        'angel at prayer',
        '.....XHHX/....H....H/t....XXXX....t/Nt...hthb...tN/ZNZ.hOOLKb.ZNZ/.ZNPhLALAbPNZ/.PZNhLLLbNZP/..ZPbhXhbsPZ/..ZOXbNmXbOZ/.NP..hOOhs.PN/.P..hhmmbb..P/....hbmbsbs/...hb.mbs.bs/..hb..msb..s'),
    ('angel','archon'): (
        'archon with solar disc',
        '....XHHHHX/..XH......HX/.H...tNt....H/X...hXHXb....X/h..hbsesbs..t/ht..bAZAbs.hh/.thhbNXNbbht/..hbNmXmNbbs/..ObXhbhXbO/.O.OshXhbs.O../h..hbmXmmbs..h/..hbh.mbsbhs/.hbs.bmmb.bs/.s..hbs.sb'),
    ('angel','couatl'): (
        'plumed sky serpent',
        't.........h..t/Nt..h..h.hb.tN/ZZt.hthbb..tNZ/.PZthAebbsNZP/.ZNPhhbbbsPNZ/..PZbsmbbNZP/..NP..msb.PN/..P...mmbs.P/.....hhmbs/...thhbbs/...hbbs/..hbs.hth/..sbbh..s/...ss'),
    ('demon','horned devil'): (
        'hook-horned devil',
        '.N..........N/.ON...hh...NO/..QOhtbhtbOQ/...hhsbbhhs/..hhAebbAeeb/..bsOAYAOss/.thb.OYO.hhb./hbbbhhbhbhhbs/sbs.hmbbmh.bs/.bh.hhmmbs.bs/.OO.sbmbbs.OO/....hb..hbs/..hbs....sb/..OO....OOs'),
    ('demon','ice devil'): (
        'glacial devil',
        '..Z...Z.....Z/..PZ..PB...ZP/..ZPZ.hh.ZZP/...Zhhthbbs/..hhAeAAeAhs/...bOOYOOss.Z/...hbshbhs.ZP/.ZthbbZbbs.P/..bZ.hmmbbhb/.hb.Pbmbb..P/.OO..bhsbs.P/....hb..sb.P/...hb...sb.P/..OO...OO..P'),
    ('demon','pit fiend'): (
        'pit fiend with cleaver',
        '...........ZN/..O....N..ZPP/..OOthNO..PQP/.hthbbhhs.PPR/.hbAebAebs.RP/.shOAAYOb..J/..hbmOmhh..J/.hbhhmmmhhbO/hhb.shbhbs.J/bs..hhsbbs.J/OO.shhssbs.K/...sb...bs/..sb....hhb/.OO....OOss'),
    ('imp','imp'): (
        'crouching imp',
        '../...O....N/...hO.htO..h/..hhbhhbs..hb/.hheAbAeAs.bh/.sbOAAYOs..bs/..sbbhhs....s/..t.hhmbh..bs/.hbhsmbbbbsb/..s..mbhss/....hbs.bs/...Oss..bh/........OOs'),
    ('imp','quasit'): (
        'quasit on tiptoe',
        '.../..t..O..N..t/.hb..hhhb..bh/hbs.hAeAeb.sbh/s.hbOAAOss...s/..hb.sYs.bbs/....hhmhh..b/.hb.bmmmb..OO/..bbbsbsbs/..s.hb..bs.h/...bs....hbs/..OO....Oss'),
    ('jabberwock','jabberwock'): (
        'curl-horned jabberwock',
        '..ht.h....th/.h..hb..hh.b/.httbb..hbbs/.heAebs.hb.s/hbbbbs.hbs/OAAAO.hbs/.Obbs.hbshhh/..hbs.hbbbs.b/..hmhbhbs..bs/..hmmhbbbs.h/..bsmsb.ss/..b..hb.bs/.bs.bs...sb/OO.OOs..OOs'),
    ('grue','floor grue'): (
        'floor grue',
        '.../.../.../...t.....t/.t.hb...hb..t/.hbbhthbhbbhs/.bAeAsbbAeAsb/hbbAAAAAAAAhbs/hsONAOAAONOsbs/bbsAAAYAAAssbb/bbsOOAOAOONsbs/bs.hhhbbsbbs.s/OO.........OO'),
    ('umber','umber hulk'): (
        'umber hulk with pincers',
        '....hthhh/..thhbbbhbh/..hhAebAeAs/..bAebbsAeb/..bOAOOAObs/.hh.OAAO.hbh/thhbhhbhhbhsb/hhbsbhmhbbhhbs/bbs.hmhmbs.bbs/bbs.smbmbs.bbs/OO..hbbbsb..OO/.O.hbs..sbs.O/..hbs...hbb/..OO....OOs'),
    ('xorn','xorn'): (
        'three-footed xorn',
        '.......hh/......hbbs/..N.O.NOsO.N/.hhOOOOOOOhhb/..hAAAAAAAhs/..hhOYOYOhs/.hbhhtthhbhbs/hbshAebAebshbb/bs.hhhbbbs..bs/OO.sbmmbbs..OO/..hbsbbsbs/..bs.hbs.sb/.bs..bs...bs/OOs.OOs...OO'),
    ('ghost','ghost'): (
        'lantern ghost',
        '.....ttth/....thhhhh/..thhhbbbbs/..hhAAhbAAs/.hbbAAhbAAs/.hbbbbhbbbs/.hbbbsAsbbs/.hbbbAAbbs.ht/..hhbsbbbs.hb/.h.bbbbbbbbs/.s..hsbbhbs/....bss..bs.h/....s.....sb/...........s'),
    ('ghost','shadow'): (
        'shadow at the threshold',
        '.......th/.....hhbbs/....hbAsss/....bAeAes/....bsAAAs/..hbbbsAsbs/.hbshhbbsbbbs/hbs.sbbs.ssbs/hb...sbs...sb/s...hbs.....b/..hhbs......s/.hbs....hs/.sbbbbbs..s/....ssbbs'),
    ('ghost','shade'): (
        'wandering shade',
        '........ht/......thhbs/.....hhsAAs/....hbAeAss/....hbAAAA/....hhssAs..h/.t.hhbbhs..hb/.hbbsbshbbsb/....hbbbs..s/..thhbss/..hbs.hbs/.hb..hbs/.s...bs/....sb'),
    ('lich','lich'): (
        'lich with soul lantern',
        '.......thh/......hhbbbs/..t..hbNOOObs/.ata.hOAAOAAO/.hbh.bONAONOs/..X..bbOAOAs/..J..hhmXmhb/..J.hbhbmbhbs/.OOObb.hmb.bb/..J..bhmXbs.O/..J..hbmmmbs/..J.hbsbm.bs/..K.bb.smb.sb/...hs..sb..ss'),
    ('lich','master lich'): (
        'crowned master lich',
        '.....X.H.X..t/.....HXXHH.ata/....hhOOObs.b/....hOAAOAO.X/....hONAOOs.J/.t...bOAOs..J/ata.hhXXXhh.J/.bOOhbhmmbbOO/....sbbmmhbsJ/...hbhmXm.bsJ/..hb.bmmhbs.J/.bs.bbmb.ss.K/.s.bs.sm.bs./..hs..sb..bs'),
    ('lich','arch-lich'): (
        'arch-lich with living fire',
        '....H..X..H/....XXHHXXX/.t..hOOOOOs/.at.bNAOAOs/taa.hONAONs..t/.a..bbOAOss.ta/.X..hXbbbXh.a/.J.hbhmXmhhbO/OOOhshmbmhsb/.J..hbmXmhs/.J.hh.bmb.hb/.J.bs.bmss.bs/.Khb.shmsb..s/.hs..hs..ss'),
    ('lich','demilich'): (
        'demilich in blue fire',
        '..t......t/..a...t..aa/.aaathhhtaaat/.athNNNNOOha/..hNNOONNObs/..ONAANAAAOQ/t.QOeAOAeAOs.t/a.PNOOAOONQ.aa/ta.hOAQAOh.ha/.at.OOOOQ.ta/..ahbsssha/..a..hta.a/.....a...t/.........a'),
    ('lich','tiny lich'): (
        'tiny frost lich',
        '../..../..../....../.......thh/......hNOObs/..Z..hOAAOAO/.ZNZ.bsNOONb/..B..sbOAOAs/..OOOhbhmhhbs/.....bsmXmbs/.....hbmmmhb/....hb.sb.hs/...hs..ss..s'),
    ('lich','real tiny lich'): (
        'reading a forbidden book',
        '../..../..../..../.......hhht/......hNOObs/..t...OAAOAO/.ata..OONOOs/..b...hbOAOsh/....NN.hb.NNbs/...ONOONNOOObs/...JOQOQOQOJs/....JXXJXXJhs/....sb..sbb.bs'),
    ('zombie','new zombie'): (
        'freshly risen',
        '..../.....hthbh/....hbbhONs/....hAebAAs/....sbbsAOs/.....OAOQO/.OOhhhhsbs/....bshhmbs/..OObsbmYhhs/......bhbsbs/.....hbss..O/....hb..ss/...sb....bs/..Oss..OOss'),
    ('zombie','zombie'): (
        'shambling corpse',
        '.../....hthbb/..hhhbOOOs/..hAebAAOb/..bbAONOb/...OAOQshh/..OOOshhhbs/OOhhbbsbbsb/....sbsmhbs/..OOhbsbhhbs/......bsssbs/......bs..sbs/....hbs....s/....Obs..OOs'),
    ('zombie','human zombie'): (
        'reaching human revenant',
        '.......htb/......hbbhh/O....hAAbeAb/OOh..bbAOONs/..hh..OAOAs/....hhbhbhh/.....hOmbhbs/.OOOhbOmbshbs/.....smbhs.sO/......bssbs/......bs..sb/.....hb...bs/....bs....sb/...Oss...Oss'),
    ('zombie','skeleton'): (
        'ribcage and broken blade',
        '......NNNOO/.....NOOOOQ/.....OAANAA..N/.....ONOAOQ.ZP/......OAOA.PP/..NOONNNOOKXJ/OQ..ONOONQOJ/.O...OOOOQ.O/.O..ONOONQ/.Q....OQ/....QOOOQ/....O...Q/...O....O/..OO...OO'),
    ('zombie','ghoul'): (
        'scuttling ghoul',
        '.../.../..../.....htbb/....hbhbbshh/...hAeAbAebhb/...bOOAAOshbs/....sOYOshsbb/..thhbYbsbbsb/.hhbsbbbs..sb/.bs...sbs.hbs/hb...hbs..bs/OO..OOs..OOs/...O'),
    ('zombie','rat zombie'): (
        'sewer rat revenant',
        '../..../..../..../....hh/....hbs..O.O/.hhtbbhhOQOO/..hhAebbhbhbs/.hbbOObsbbhbs./UOAsObbbsmbbsb/..O.hbs..bb..s/....bs..sb..bs/...OO..OO.hbs/..........ss'),
    ('zombie','newt zombie'): (
        'crooked newt revenant',
        '.../..../..../..../..t......hbb/.heAb...hb.ss/hhbbbs.hb...s/bsOAOhhbs..bs/..ssbbbbs..bs/..hbYObbbhbs/.hb..hb.sbs/OOO.hbs..sb/....OO...OO'),
    ('mummy','mummy'): (
        'split linen shroud',
        '.....NNNOO/....NOOQQOs/....OQAAeAs/....AeAOOOs/....ONNQOOs/.....NOOhs/..ONNNhhmhh/OQQQOOmbbNOb/....hNOOQhss/..ONNQObb.NO/.....OQNOs.O/....OOb.hb..O/....bO..Os..Q/..OOO..OOO'),
    ('mummy','human mummy'): (
        'trailing linen',
        '.....NOO/....NOOQQ/....OQOONO/....AeAAeQ/....NOOQQO/.....hOOb/.OOOOhhOQOs/O..OQOOhhmb.Q/..O.NOOQQbOQ/....QhhOOs/....OQb.Ob/....hb..hOs/...OO....OQ/..OOs...OOO'),
    ('mummy','pharaoh'): (
        'serpent diadem and crook',
        '.......H/.....XHHXX...X/....XhhHhhX.XH/...hXbOOObXh.K/...XhAeAeAhX.K/...hXOOQOQXh.K/...Xh.OOO.hX.K/....bXhXhXb.OO/..OOOXhXhXhOOJ/....hQOOOQb..J/....hsQOOQs..J/....XbOOQQs..K/....bQNOOQb/....XXhhXXX'),
    ('wraith','wraith'): (
        'shredded dusk cowl',
        '......thbh/.....hhbbbb/....hhAAsbs/....bAeAAebs/..t.bsAAAAsbs/.ta..bbsAsbss/.a..hhbssbhbs/.OOhbshmhs.bbs/....shbmbbs.bs/....hsmbbhs..s/...hb.bs.ss/..hb..s...sb/..s..bs....s/.s..s'),
    ('wraith','wight'): (
        'barrow swordsman',
        '.....htbh/....hbhbbs..Z/....bAeAes..P/....bONOOQ.ZP/....shOAs..P/...hthhhhbsP/.hbbshsmhbKXK/hb..hbmmbs.O/OO..bmbbbs.J/....hssbhb/....bs..sbs/..hbs....sb/..bs.....sb/.OOs....OOss'),
    ('wraith','barrow wight'): (
        'ruined tomb shield',
        '....t.hh.h/....hhhhbb..Z/...hbbhbbs..P/...sAeAAeb.ZP/...bONOOQs.P/..hthbOsbs.P/.hObhhmmhb.XK/.OhbbshmhssO/..Ombbbmbs.J/..sbbsbbbs/...ssbsshs/....sb..sb/...hb...sb/..OO...OOs'),
    ('wraith','banshee'): (
        'keening veil',
        '....thhtt/..thhONNObh/.thhOAAOAAhh/.hbhNNAANOhsb/hbhhOAAAObbsbh/bsbshOAObhsbbs/s.hbmXhXmbs.bs/O..hhmmmbbb..O/..hb.bmhb.bs/.bs.bshmbs.bs/.s..s.bbsbs.s/...bs..s..s/..hs..s...bs/.s...s.....s'),
    ('vampire','vampire'): (
        'crimson opera cloak',
        '.....hbbh/....bAAAbb/....AOAOOs/.hb.OeOOeQ.hb/.sbh.ONONbhs/..sbYOsOYYs/..hbbsNXsbbs/.hbbsbOObsbbs/.bs.hbssbs.bs/Oss.bhXhbs.ssO/.s.hbsbbss..s/..bs.b..bs.s/.s..sb..sb./...hbs..sbb'),
    ('vampire','vampire lord'): (
        'bloodstone coronet',
        '....X.H..X/....XHXHXX/....sOOOOs/..h.OeOOeQ..h/.hhb.OAOOs.hh/.sbhhNsONhbbs/..sbYONNOYbs/.hhbsbXXbshb/.hssbsOObs.sh/O..bsbhhbs..O/b.hssbhbsbs.b/..bs.hb.bs.sbs/.bs..bs.bs..s/....hbs.bbs'),
    ('vampire','vampire mage'): (
        'bloodstone staff',
        '..a...hbh/.ata.hbbbs/.hbh.OOOOs/..X..OeOeQ..h/..J.h.ONO..hb/..J.sbNANhbs/.OOXbhbmbhbbs/..J.shbmbs.hb/..J.bbhmbbs.O/..J.hshmhbb/..J.bsbsbsb/..Jhb.bs.ss/..Kbs.sb..bs/..ss.hbs..s'),
    ('vampire','fire vampire'): (
        'flaming cloak',
        '......Chh/..H..hbbbs/..C..OAOOs..H/.HC..OeOeQ..C/.CCb.NDANb.CH/.DhbhOOOhbCYC/..shbsNXsbbsD/..hbbmhhmbbs/.bs.hshhhs.bh/O.s.bhhbhs..O/.s.hbsbbs..Db/.Csb..b.bs.Y/.Y...sb.sb.D/....hbs.bhs'),
    ('vampire','star vampire'): (
        'astral bloodsucker',
        '......t/.t....h....t/..h..hbb..h/...hhhhhbb/..hheAebbbh/.hhOAYAYAOhs/thbNOAAAOObbht/.bssOYOYOssb/..sbshbssbs/b...hs.hb.bs.h/h..hs..sb..hb/.bss...hs...s/..s....b.h/......sbh'),
    ('yeti','yeti'): (
        'winter mane',
        '.....httb/...tthhhhhb/..thOhhhbhht/.hbhAebAeAsbb/hhbbLAAALbsbhb/hbhsONONbs.hbs/bsb.hbbbhs.bs/hsb.bhmhbs.hb/bbs.hhmhbs.bbs/OOs.bmbmbs.OO/..hbhbsbbbs/..bsbs..sbs/..bs.....bb/.OOO....OOO'),
    ('yeti','ape'): (
        'knuckle-walking ape',
        '.../..../.....hthhb/....hhhhbbbs/..hthALALbbhs/.hhbLAAALLhbsb/hhbbhLLLbbbsbs/hb.shhhbbs.bs/bs..sbbsbs.bs/hb..hb..bs.bbs/sb..bs..sb.ssb/OO.Obs..Os.OOs'),
    ('yeti','monkey'): (
        'curled tail monkey',
        '.../.../....hhhb/...hhbbbs..hh/.hbLLbbLLsh..s/.bsLeLAeLs..bs/...hLALbs..hb/..hhbmbbs.hs/..bs.mbs.bbs/.Lb.hbhbsbs/....bs.sbs/...hb..bs/..LL...LL'),
    ('yeti','owlbear'): (
        'hook-beaked owlbear',
        '...h....h/...bththb/..hheOOehh/.hbOAeAeOhs/.bhhOXKOhhb/.hbhhKhhhbbbs/hbbbbOhmbshhbs/bbs.bmhmbs.bbs/hs..hmbmbs..sb/OO..hbbsbs..OO/.O.hbs..hbs.O/..hbs....sb/..hb.....ss/.OOO....OOO'),
    ('yeti','sasquatch'): (
        'highland sasquatch',
        '......thh/.....hhhbb/....bhLALb/....sbLLLb/....hbhhhbs/..thhhbmhbbs/..bshbmmmbbs/.hb.bhmmhb.b/.bs.hbmhbs.bs/.L..shbsbs.LL/....hb..bs/....bs..bbs/...bs....bs/..LLL...LLs'),
    ('archfiend','bigoted math teacher'): (
        'spectacles and slate',
        '......JKJJ/.....JXXKJJ/....JLLLKLJ/....JZNANZK/....JLLALKJ/.X...JKLLJ/.hX..hOYOhs/..X.hbOYObhbs/..LLhbOYObJKJK/....bshhhsJVRK/....bhbmbsJNWK/....bs..bsJJJK/....bs..bs/...hhs..shh'),
    ('nemese','adventurous wizard'): (
        'wandering wizard',
        '.......hh/......hbsb.t/.....hbbss.aa/....hhbXbs.ta/..thhhbhhhhXK/....OeOOeQ..J/....NOONOb..J/..thhNNOhbs.J/.hb.bsOmbbhOO/O..hhbXhmbs.J/..hbsmbsbsb.J/.bs..bs..bb.J/.s..bh..shb.K/...hbs..sshb'),
    ('nemese','militant paladin'): (
        'sunburst on a tower shield',
        '.....XH/....ZPXPZ...N/....PQQQP..ZP/....AePAe..ZP/....OPPPQ..ZP/..ZPPPXPPP.P/..QhhhOOhhhXK/.PXXXhhmhbbO/.XhHhbmmhs.J/.HHXHHsXmbs/.XhHhbbsbbs/..XhXbs..bP/..PXPs...bs/..PPR....PPR'),
    ('imp','manes'): (
        'clawing manes',
        '.../.../.../.....hthh/....hheAbs/.t..hbbAAbs/.bh..hhObbs/..hbbhbsmbbb/...sbbhmmhbs/..hhbsbmhbs/..b..hhbssbb/.OO..bs..hbs/....OOO..OO'),
    ('imp','homunculus'): (
        'winged homunculus',
        '.../../...O....N/....LhLKL/...LeLLeK..t/t..KLLLKK.hb/hbb.OAObbhsb/hsbbhLmhbs.s/s..bhmmhb/..bs.mhbbs/.OL..bs..bL/....hbs..hs/....LO..LO'),
    ('imp','dretch'): (
        'dretch with knuckle spurs',
        '../.../...t....t/...hhhhhb/..hbAeAebs/..hbsAAObs/.hbbOAOAbbs/thhbshhhbbbs/hbsbmmbmmhbs/bb.hbbmbhbsb/OOsbhbbhbsOO/..hbbs.sbsb/..OOO...OOO'),
    ('imp','lemure'): (
        'melting lemure',
        '.../../.../....thhh/..thhhbbb/..hAAhbAAs/.hbbhbbsbs/.hbAOAAOsb/..hbbsbbbs.h/.hbhbbbbsbhs/hbbbhhhbbsbs/.sbbbs.bbbbs/..bs..ss..ss'),
    ('imp','rutterkin'): (
        'crooked spear carrier',
        '../...........O/.....O.....NQ/....hhbb...Q/..hbAeAebs.J/..sbONAOQb.J/....bObhbb.O/..hhbmhbbhbO/.hs.hmmmb..J/O..hhssbbs.J/..hb....bs.J/..bs...sb..J/.OOs..OO...K'),
    ('imp','nupperibo'): (
        'blind nupperibo',
        '.../..../....hthb/...hhhbbb/..hbbbbbs/..bsOOONs/..hhbsbhh/.hhbmmmmbbs/hbshmmmbmbb/OO.bbhhbbbs/..hbbssbbbs/..sb....ssb/..OO....OOO'),
    ('ghost','minighost'): (
        'little ghost',
        '.../.../.../.../......thh/.....hhbbbs/....hAAhbAs/....hbbbhbs/..h.hbsAsbs/..hhhbsAbbbs../...sbbbbhhb..h/....hbbs..shh/....s.bs'),
    ('dragon','fiery drakken'): (
        'furnace drakken',
        '.../.../...h....h...H/..hbh..hh..HC/..hebbsbh..C/hhbbsbbshhhbb/hAAsbmmbhhbss/.O.ssmmdhbhbbs/...hbsmmmmhbb/..hbs.ssbbshb/..bb...sb...b/.OO...OO...OO'),
    ('angel','ki-rin'): (
        'kirin with floating mane',
        '..H...O....t/..X..X..h.hb/..Xhhbhhbhh/..heAbbhbs/.hbbbhbsb...th/sONsmbshthhhhb/....hbshhbbsbs/....bmmbbbbs.b/..hhbsmmmsbs.s/.hb..bss..bs/.b..hb...bs/X...bs...sb/....X.....X'),
    ('demon','horned creature'): (
        'horned creature with tusks',
        '.N........N/.NO......ON/..OO....OO/..hhhtthhh/..heAbbeAb/.OssbAAbsO/..bOAAAAOs/..hhOYYOhb/.hbssbbhhbs/sb.hbbhbb.bs/O..bsbbbs.O/...bs..sb/..hb....bh/.OOO....OOO'),
    ('demon','spined devil'): (
        'spined devil',
        '.....N..N/..N..hOOb.N/.O.thhbbbhsO/.QhbAeAAebhs/..bOOAYAOOb..N/N.htsbbhhbs.Os/.hbhshbhshbs.s/Oss.hmXmb.bs.s/bs..hbmbb.OO.s/OO.hbhsbbs..hs/..hbs..shbsbs/..bs....sbs/..sb.....bb/.OOs....OOs'),
    ('demon','succubus'): (
        'velvet-winged tempter',
        '..h..O..O..h/.hb..hthh..bh/hbs.hLhLLb.sbh/hbs.bLeAeK.sbs/bbs.bLLOKb.bbs/bs.bhhsXhbh.sb/s..hbbmmbbs..s/..L.bmhbb.L..t/...hbbmbb...hs/..hhbssbhs..sb/..sb.b.bsbhbs/....sb..bs/....hbs.hbs'),
    ('demon','incubus'): (
        'high-winged deceiver',
        'th...O..O...ht/hbh..hthb..hbh/hbs.hLLLhb.sbh/hbs.bAeAeK.sbs/bbshbLAAKbhsbs/ssbhtbhhbhhsss/..bhsbmmmshb/.hs.hbmbbh.hs/O..hbsXXhs..O/...hbhsbhbs/...bs...sb/..hb....bs/..bs....sb/.OOs....OOs'),
    ('demon','marilith'): (
        'serpent swordmistress',
        'N....hhh....N/P...hLXLLb..P/P...bLeAeK..P/KXK.bLOLKh.KXK/.LhhbhhhbhhbL/.s..bmXmbb..s/hbbhbmbmbhhbbh/O..bhhsbhb...O/.LL..bmbs..LL/...hbmFmbbbh../..hFbs.mbGGbs/.hFVGbhhbFFbs/.sFFFGFFFVbs/..sssbbsss'),
    ('demon','erinys'): (
        'winged avenger',
        '.....t.h.....N/ht..hthhb...ZP/bhb.hLLLhb..RP/hbs.bAeAeK..P/s.hbhLLOb.hhP/..shbmXmbbKXK/.hbhbbmhbshL/.L..bsbmbs.J/..hhbbmbbs.b/.hbbsbssbhs.b/.sb..b..bs..bs/....hb..bs..s/....bs...b/..OOs..OOs'),
    ('demon','water demon'): (
        'fluked water demon',
        '....h....h/..h..hbbh..h/..bhhthbhbbs/.hbhAeAAebbh/..bbOAAAOhs/.t..bOYOs..h/hbhhhbmbhbhbs/Obshmbhbbs.OO/...shmmbs/..hhmbbbbs..h/.hbbshhbbs.hb/hbs.sbhbbbbs.s/bb...ssbbss/..s....s'),
    ('demon','bearded devil'): (
        'forked beard and halberd',
        '...N....O..N/..O.hhhhO.ZP/..hhbAebAs.ZP/..bhLLAAKs.PP/...JXOOXJ..P/..hbJKXKJ..J/.hbshJXJbhsJ/hb.hbJJsbOOO/Ob.hbmmbs..J/..hhshhbs..J/..bsb.sbs..J/..bs...bs..J/..sb...hs..J/.OO....OO..K'),
    ('demon','barbed devil'): (
        'barbed devil',
        '....O....N/.N..hhthhO..N/..hbhbbbbhhs/..bsAeAAeAs/N.hbOAYAOhs.N/.hhshhOOhshh/Ohs.bhmhbb.hs/bs.hbmmmbb.bs/O..hbbhbhb..O/..hssbbbsbs.hO/.Obhs..sbbs.s/.hbs....sbbsb/.bs......bs/.OO......OO'),
    ('demon','chasme'): (
        'glass-winged fly demon',
        '....s....s/.O...hthh...O/NZN.hbAebs.NZN/ZPPZheAbesZPPZ/.ZPZbsAAbsZPZ/..ZZhbsYbhZZ/.hhsbbshhbsbb/h..hhbmXmbs.b/b.hssbmbbsb.b/.hs.hbmbs.sb./.b.hs.bbs..b/...s..sssb/...b.....s/..s'),
    ('demon','vrock'): (
        'carrion vrock',
        '.....NOO....t/t...OeAOQ..hh/hh.XXKOOs.hhs/hbhK..OQhhbbs/bsbbhhbbhbsbs/bsshhmmmhbs.s/s..hsmbmbsb/..hb.hmhbsbs/.hb.bhbbs..b/OO..bsbbs.OO/..hhbs.hbs/..bs....bs/..b.....bs/.XX....XXX'),
    ('demon','babau'): (
        'blade-horned babau',
        '.........N/......NNO/....OOOOQ/....OeAeO/....QQAOs/.....bbhs/..OObhmhhbs/.Ob.bsmbs.bb/Ob..hmmbs..s/O..hhsbbs..O/..hs...bs/.hb....sbs/.sb......b/OO......OO'),
    ('demon','hezrou'): (
        'squat hezrou',
        '.../.../..thh...thh/..heAbhheAb/.hbbbshbbbs/hbOOOOOOOOhs/hhbAYYYAAbbhb/hbsbmhhmmbsbb/bs.bhmmbbs.bs/hhbsmbbbbssbh/bss..ss...sbb/OO........OOO'),
    ('demon','bone devil'): (
        'scorpion-tailed bone devil',
        '..N...N....t/..ONNOO..hhbs/.OAAOAO..s..b/.ONOAON....bs/..OAAOs....s/.OOQQOQO..hb/O..QOQ.QO.bs/O.ONONQ.OOhs/.O.QOQ...bs/..NNQOQ.hb/..OQ..OOs/.O....Q/.Q....O/OO...OO'),
    ('demon','nalfeshnee'): (
        'tusked nalfeshnee',
        '.....thh/..h.hbhbbs.h/.bhheAbeAhsb/hbOALALALAObs/bsOALLLLKQOss/.shhQOOOQbhb/.hbbhmmmhhbbs/hbs.hhmmmb.bs/bb.hbmmmbbs.bb/OO.hmbbmbbs.OO/..hbsbbbhbs/..bb....sbb/..sb.....sb/.OOO....OOO'),
    ('demon','balrog'): (
        'fire whip and black wings',
        '.H..O....N..H/CH..OO..NO.HC/Chb.hhhhhb.bhC/hbbheAbeeAbbhb/hssbOAAOObsbsb/s..hbshhbhbs.s/CHhhhmhmhhbbb/C.bs.bXhbh.bs/HCb.hbbhbb.OO/.O.hbsbbbs..C/.C.bbs..sb.C/.H.bs...sb..C/H.hb.....s..CH/.OO....OOO...C'),
    ('demon','mail daemon'): (
        'winged courier',
        '.Z...O..N...Z/NZ..hhthhb..ZN/ZNZ.bAeAeK.ZNZ/.PZhbLOLObhZP/..ZhhbmhbhhZ/...bOOOOOOb/..LOQOOOQOOL/..LOOQYQOOOL/...OOOOOOOs/...hbbsbsb/..hb.....bs/.hb.......s/.Os......OOs'),
    ('demon','djinni'): (
        'djinni on a wind column',
        '....ZZXZZ/..O.ZXHXZ/...OONNOOQ/....hebbeb/....hbmmbs/..hhhhhhhhh/.hbshXmmhbsb/bs..bmbbhs.bs/O...hhbhhs.OO/.....bbbs/....hbbhs/..hhbs..s/.hb...hh/.sbbbbbs'),
    ('demon','efreeti'): (
        'efreeti in a pillar of fire',
        '......H../....CCXCC/..O.hXXHhs.O/...hheAAehs/...bbOAAOs/.hhbhbsbhbhhs/hbs.hhmmhb.bs/bs.hhhmmbb..O/O..hbmmhbs..C/H...bbhbs..HC/CH..hhbb..CH/HC.hhbsbsHC/.CHhbbbhhs/..sbbbbs'),
    ('demon','dao'): (
        'stone dao',
        '....hhthh/...hhbbbhs/.h.bsAeAebs.h/.b.hbOAOAbs.b/..hhbhhbhhhs/.hbhshmhmbhb/hbb.hbmmhb.bh/OO..bmmmbs.OO/...hbmhbhs/....sbbhbs/...hbshbss/.hbshhs..hb/..sbb..bhs/....sbs'),
    ('demon','marid'): (
        'marid of the waves',
        '.h...ZPZ...h/.bh.hZZZb.hb/..bhhebeAhbs/..sbbsOOObs/...hhbhhbhhs/.hbshmbmmhbsb/hb..hbmmbs..b/O...bhhmbs.OO/..thhbbbs...h/.hbs.bmmbs.hb/hbs..shhbbbbs/.hhhbbbs..bs/..sbs..ss'),
    ('demon','sandestin'): (
        'robed sandestin',
        '....tthhh/...hbbXbbh/..hbAeAAebs..t/..bshOAOAbs.aa/..bbhbbhhbs.a/.hhbbmXmbbhsO/hbs.shmmhsb/O..hbshmbbs/..hbsbmmbbhs/.hbs.bhms.bs/.bs.bhsbss.s/.s..bs..bs/..hbs...sbs/..ss.....ss'),
    ('zombie','ghoul mage'): (
        'ghoul with ritual staff',
        '..O/...OO...hthh/..OaO..hbbbbs/..QQO.hAeAAeb/..J..hbONAOQs/..J...sOOYs/..J..hhhmhhs/.OObbshbmmbbb/..J..hbmhs.bb/..J..bhXbss.O/..J.hbsbbbs/..J.bs..sbs/..K.bs...sb/...OO...OOO'),
    ('zombie','ghoul queen'): (
        'ghoul queen with diadem',
        '....X..H..X/....HXHHXHH/....hbbbhs/....bAeAeQ/....bOAOAb/.t...OAOQ..t/.hbhhhXhhhbh/.b.bhmmmbb.b/.O..bmmmbs.O/....hhXhhs/...hbhmbhbs/..hbshmbsbb/.hbs.bmb.sb/hss..mbs..sb'),
    ('zombie','gug'): (
        'gug with split jaws',
        '.....t..t/...hhbOOhhh/..hhbOAObbb/.heObOAObOeb/.hbbsOAObshb/..sbOAYAOss/.hbhhOYOhhbs/hbsbbbhbbhsbs/bh.bsmbmbs.hs/OObbbhmhhbbOO/..O.bhshb.O/..hbs..hbb/..sb....sb/.OOO....OOO'),
    ('dragon','red dragon'): (
        'red dragon breathing fire',
        '.......N....th/......NO..hhhb/....hhhtbhbbbs/...heAbbsbbs.b/..hbbbhbsbs..b/.hbOAAshbsb/..Ob..smbbbbh/HC..bbhmmhhbbs/CHC..Oshmmbbsb/D..hhsbmmmbs.b/..hs.bhsssb.bs/..O.hb..sb.bs/....bs...bhs/...OOs..OOs'),
    ('dragon','black dragon'): (
        'black dragon poised to strike',
        '..N..N.......t/..Ohtb....hhhb/..hbebs..hhhbs/.hbbhbs.hbssbs/hsAAbbs.hhs..s/.O..hbs.hb/O..hbbsbhbs/.hhmmbhhbhbh/.hhmmmbbbhbb/.bssmmbhsbbs.h/..b.sbsb.hbs.b/..b.hb...bshs/..s.bs..hbsb/.OO.OO..OO'),
    ('dragon','blue dragon'): (
        'blue dragon casting a spark',
        '........thh/.....N.hb.hb/..htNQhbbs.bs/.heAbbhbss..s/hbbhbshbs/OAAOshbshbs/H.Osbhbmmbb..h/ba..shmmbhbs.h/..a.hsmbhbbssb/..bO..smbbsbs/..t...hbsbhs/.....hs...bs/....bs....hb/...OO....OOs'),
    ('dragon','green dragon'): (
        'green dragon at rest',
        '.../.....N....htth/...thO..hhbbss/.hhAebs.bsbb.s/hAbbbbs.hsb/bsOAOshbbs..th/.ssbbhbmbhhb.s/..smmhbsmmbs.s/..smmdhbbsb.hs/..hmbhbsbss.b/.hbssbssbbsbs/OO..OO..Oss'),
    ('dragon','yellow dragon'): (
        'yellow dragon aloft',
        '....N....ttthh/.h..O...hbbs.s/.bhhthbhbsb..s/.heAbbhbbss/hbhbbssbbs/sAOOshbshhbbbs/..smbmhbss..bb/OOhmmbhhs..hb/..hhsmmhbs.bs/..bs.sbhb..bs/.OO....hbs..h/......hs...bb/.....OO....s'),
    ('dragon','white dragon'): (
        'white dragon above the ice',
        '...Z.N...tt/..ZO.N..hhbh/..hthO.hb.bbs/.hAeAbshb..hb/hbbbhbbbs..ss/sOAOhsbbss/..Z.mmbhbbs..Z/.Z..bmmbhhbshb/Z.Z..smhbbbsbs/....hbsmmbbsb/..hbs.bssbs/..bs.hb..sb/.OOs.bs...b/....OO...OO'),
    ('dragon','gray dragon'): (
        'gray dragon guarding a ledge',
        '.....N...h/....NO..hb/.htbhb.hbbh/hAebbb.hb.bs/hhbbhshhs..s/sAOOshbb..h/..smbhbhhbbshh/..smmbhhbbsbsb/.hmmmdhbsbb.bs/.hbssbhbbs..hb/.bs.hbs.sbbsb/OOs.OO..Os'),
    ('dragon','silver dragon'): (
        'silver dragon unfurling',
        '......N....h/....tNO...hb/..hhhb..hhbs/.heAbs.hbhbs/hAbhhb.hbs.s/.OAOhs.hbbs..h/..ssmmbhhbshbs/.hbmmmbbhhsss/..bsmmbbbbs/.OO.hsbbbhhs/....sb.sbs.bb/..hbs...bs.ss/..bs....b.hs/.OO...OOO.O'),
    ('dragon','orange dragon'): (
        'orange dragon stretching',
        '../......N..thth/...htNO.hhbsb/..heAbshbbb.s/.hbbbhbbs...s/hbsOAbsbs/sO..bmhbbh..th/..hhmmhbbbh..b/.hbsmmbbsbhshb/.bhhmmdhbssbs/..sbs.hhbs.b/.OO..hb...bb/....OOs..Oss'),
    ('dragon','shimmering dragon'): (
        'shimmering dragon with butterfly wings',
        '...t..N..thhh/..hthNO.hbsbh/.hhAbbs.hbs.s/hbebhbs.hs.hb/sOAOhs.bss.hb/..smbs.hhsbs/.hmmmbhbhhss/hbbhmmbbhbs.bs/O..smmdhbbs..b/..hbssbbsbs.hs/..bs..sshs.bs/.OOs..hbs.bs/.....hbs.bs/....OO..Os'),
    ('dragon','deep dragon'): (
        'deep dragon leaving its lair',
        '....N.../....O...thh/..thbh.hbhbs/.heAbhshbsbbh/hbsbbbsbs..ss/.OAOssbh...bs/.hmmmbbhhhbs./.hbsmmmbbhhbs/.bsbshbhs..bs/Ohb.hs.b...hb/.bs.bbs...hb/.O.OOs..hbs/.......hb/.......s'),
    ('dragon','baby red dragon'): (
        'red whelp with its first flame',
        '.../.../......O/...tthb...hh/..hheAb..hbs/..hbbbs.hbbs/.hAAObs.hbs/H.O.smbhbb..t/C..hmmhhbbs.b/..hbsmmhbbsbs/..O.hmmbhbs/....hbhbs/..OOs..OOs'),
    ('dragon','baby black dragon'): (
        'black dragon hatchling',
        '.../.../.../....h..N/....hthb..t/..hheAbs.hb/.hhbbss.hbs/.sOAOhhhbs/....mmhhbbs/..hhmmmhbbbsh/..bsbmhbbsbs/..O.hs.bs/....O.OOs'),
    ('naga','red naga'): (
        'red naga spreading a scarlet hood',
        '.....thhh/....hhbbbhb/...hbAeAAebh/..hbhhhbbhbbh/.hmhbOAAOshmb/.hmb.hYYb.smb/.bs..hmmb..bs/..s..smbs..s/.thh..mbs/.hb.bhmmbh..h/hbs..smmmhb.b/hhbbsbbhhbbs/.sbhhhbbbs/...ssbbsss'),
    ('naga','black naga'): (
        'black naga rising',
        '.....ttth/...hhhbhhh/..hbhbAebbs/..hbAbbbhbs/..sbOAOssbs/..hs.Y.hmb/.....hmbs/....hmbs..hh/....mbs..hb.s/..hhmmbhbb..b/.hbsbmmbs..bs/hbhhhbbhhhbs/.sbbbhhbbbbs/...sssssss'),
    ('naga','golden naga'): (
        'golden naga guarding a pearl',
        '...hthhh/..hAeAAeb/..bhhhhhs/.hbsOAOshb/.bmh.Y.hmb/.bs.hmbs.b/....smbs../.hh..smbs..h/hbs.hhmmbshb/hb.hb.hmbhbs/bs.hbs.hmbbs/..hbhhNOObhs/.hbbbsNOQbbbs/..ssbbbbss'),
    ('naga','guardian naga'): (
        'guardian naga with diadem',
        '....X.H.X/....XXHXX/...hhhXhhs/..hbAeAAebs/.hbshbhbbbsb/.hbmOAAOsmbs/.shb.YY.hbs/..s.hmbs.s/....mmbs...hh/..thhmmbbhbbs/.hbbsmmmbhbs/hbsbshhhbbbs/.sbhhhbbbss/..ssbbbs'),
    ('naga','red naga hatchling'): (
        'red hatchling tasting the air',
        '.../.../.../....hhh/..hhAeAbs/.hhbbhhbs/.sbOAOssbs/..s.YYmhb/...Y..mbs..t/..hhh.mmbshb/.hhbssbmmbbs/.sbhhhhbbhs/..ssbbbss'),
    ('angel','movanic deva'): (
        'movanic deva with shield',
        '....XHHX/...H....H../..Z.XhhX..Z/.NZ.hLLKb.ZN/NZP.hAeAK.PZN/.ZN.hOLLb.NZ/.PZNhhXhbbNP/..ZZhbhmbhP/..XHHXhmb.L/..HXHHmbbs/..XXHX..hb/...XX..hs/....hs.hs/...hhs.bh'),
    ('angel','monadic deva'): (
        'monadic deva descending',
        '....XHHX/t..H....H...t/Nt..XhhX...tN/ZNZ.hLLKb.ZNZ/.PZ.hALAK.ZP/.ZN.hOLLb.NZ/..ZNhhXhbbN/.OOhhbhmbhOO/...hbhXhbs/..hsb.ambhs/..s..hmbs.s/....hs.hs/....s..hs/.......s'),
    ('angel','astral deva'): (
        'astral deva carrying starlight',
        '......H/....XH.HX/..N..XHX...N/.ZN.hLLKb.NZ/.ZP.hALAK.PZ./NZNZhOLLbZNZN/.PZNhhXhbbNZP/.at.hbhmbh..Z/.tNtabXhbs../.atLbhmbhsL/..hhbmmbhhs/.hs.hmbs.sb/.s..shb...s/...hs.bbs'),
    ('ghost','glib hand'): (
        'spectral reaching hand',
        '.....t/....hh.ht/..thhb.hb..h/..hbbs.hs.hs/h.bsbbhbhbsb/hb.bhbbhbsb/bsbshhbhbs..hh/.hbbhhhbbs.hs/.hbbbbbbhbsb/..sbbbbbbhs/...shhhhs/....bs.bs.h/....s..sbb/...s'),
    ('jabberwock','vorpal jabberwock'): (
        'vorpal jabberwock with curled neck',
        '..th.h.....h/.hb.bs...hhb/.hthbb.hbhbs/.heAeA.hbss.s/hbbhbbhbbs/sOAAOs.hbs/..Ossb.hbbh../.hhbmbhbhhbbbs/O...hmbhhbs..b/..hbbmmbbs..hs/.OO.bsbbs..bs/....bs..hbs/..hbs....b/.OOs....OOs'),
    ('umber','water hulk'): (
        'water hulk with fins',
        '....h..t..h/.h.hhhtthhh/.hhbAebbAebh/..hAeAbsAebbh/.hbOAOYAOObb/hhhshhOhhbhsbs/hbs.hbmmbhs.bh/bbs.hbmmmbs.bs/OO.hbshhbsb.OO/..hbbs..sbb/..bs.....bb/.hhb....hhs/OsOs....OsO'),
    ('yeti','carnivorous ape'): (
        'carnivorous ape',
        '..../...thhhtb/...hheAeAbs/..hbOAAAOshhh/.hhbOYYYOshbbs/hbshOAOAOshshb/bb.hhhhbbs.shb/hb.bhmhhbs.sbs/Ob.hsbbhbs.OO/O.hbs...bs/..bs....hb/..sb....hs/.OOs....OOs'),
    ('imp','blood imp'): (
        'blood imp with forked tail',
        '.../.../...O....N/...hhhtbb..h/..hbAeAeK..hb/.hhbOAAObhbs/hbs.sOYObs.s/s.bbhhmhhbs.b/..L..bhbs.L.b/.....bhhbs.hs/....hb.bshbs/....bs..bs/..OO..OO'),
    ('imp','tengu'): (
        'tengu with feathered fan',
        '.....hth/....hbXhbs/..hhheAbs.h..h/.hXXXbbbs.hhhb/hb.hOOObb.hbhb/bs.bhXhhs..hh/s.hhsmbhbhhL/..Lhbsbbbs.J/..hsbhhbs/.hs.b..bs/.s.hb...bs/...bs...hh/..OO....OO'),
    ('demon','bar-lgura'): (
        'long-armed bar-lgura',
        '.../..O..thh..O/..hbhhbbhbs/.hbbAeAeAbs/hhbhLAAALLhsb/hbs.bOAOObs.bs/bb.hhhhbhbs.bs/bs.bhbmmbs..bb/hb..hbbbs...bs/OO.hbs.hbs..OO/..hb....sb/..bs....hs/.OOO....OOO'),
    ('demon','nabassu'): (
        'winged nabassu',
        'th...O..N..th/hbh.hbNOhb.hbh/hbsbheAAehbsbh/hs.hbOAOObs.bs/bhhbshOOhshhbs/..bbhbmhhbbbs/.hb.hhmhbs.bs/OOh.hbmbhs.OO/...bhbbbhb/..hbs..sbsb/..bs....bss/.hb......bs/.OO.....OOO'),
    ('zombie','ghast'): (
        'cracked-bone ghast',
        '.../....thhh/..hhbhhbb/...AeAAebs/..hOAYAOQs.h/..bOAOObs.hb/.hhbshbmbbs/hbss.hhmbbs/bs..hbsbbs/OO.hs..bhbs/..sb.....bs/..bs....hbs/.OOs....OOO'),
    ('mummy','dwarf mummy'): (
        'bearded mummy',
        '../.../.....NOO/....OOQOO/..NOOQOQO/...OeAAeQ/..hhXXJXhb.O/.QOhbXJXbOOO/OQ.bQOJOQh.b/..hbONOOQbs/..ObhbOOsbb/..OOs..OObbs'),
    ('mummy','elf mummy'): (
        'pointed-eared mummy',
        '......NOOO/.....OQOQOb/...L.OOQQO.L/....LOeAeOL/.O..bQOONQ/.NOOOONQOb/..Q.hOOhOOb/OQ..OhhQOOOs/...NOOQOQ.bbs/..O.OQhhO..Qs/....OO..bO..O/...ON...QO/...O....bQ/..OO...OO'),
    ('mummy','ettin mummy'): (
        'two-headed mummy',
        '...OOO..NNO/..OQOOOONQOO/..AeAeOQeAeO/..OQQOOOQOOO/..hhOQOOOQhs/.NOOhhOQOQQbs/.OObOQOOOhhbs/OQ.hhbONOOO.Os/O..QQOOQOOb.OO/..NOhhhhhOO.Q/.ObOOQQOOQOs/O.bOO...OQOs/..OQ.....OQ/.OOO.....OOO'),
    ('mummy','giant mummy'): (
        'giant mummy',
        '.....NOOOO/....OQOOOOO/....OQeAAeQ/....OOOQOOO/..OOhhOQOOOb/.OQOOQhhQOQQO/.QOOhhONOOQQO/OOh.hOQOOQ.hh/Ob..OOOQOQ.OQ/QO.hhhNOOOs.OO/.Q.OOOQOQQO.O/..OQQ...OOQ/..OOb....Obb/.OOOs....OOO'),
    ('mummy','gnome mummy'): (
        'gnome with wrapped cap',
        '../..../......hh/.....hbhs/....hhhbs/....NOONOs/...OQeAeQb/OQ..OONOQ/OONNOOQOOb/..b.hOOQOOQ/..O.QOObbs.b/...OQOb.QO.O/..OOO..OOO'),
    ('mummy','kobold mummy'): (
        'snouted mummy',
        '../.../........OO/......NOOQ/.....hheAOQ/....NOOQQOb/....OOQOOQ/..hOOObhQOQ/..O..bOOOQs..Q/..Q.NOQOQQs.OO/..O.QQb.QOOOs/...OOb..OO'),
    ('mummy','orc mummy'): (
        'tusked mummy',
        '..../....NOOQQ/..GOOQOOQOG/...GOeAAeQF/..OOOQOQQOO/..hOONQOObhs/OQbQOOQOQhQO/.OOO.hNOOQOQO/..Q.bhhNOs.OQ/..O.QOQQQO.OS/....Ob..QO..Q/...OOQ..OOb/..OOO..OOO'),
    ('mummy','troll mummy'): (
        'troll with dangling linen',
        '....O..ONOO/..NOQQOOOQO/...OeAAeQQO/..ONOOOQObb/..bhOOQhhOOQ/.OQOhhQOOOQOb/OOh.OOOQhhb.OO/OO..QOOOQQb.OO/Qb.hhhQOOQs.QO/O..QQOOQOOOb.Q/O..QOb...OOO.O/..OOQ...OOb/.QOO....bOOO'),
    ('zombie','dwarf zombie'): (
        'dwarf in a ragged beard',
        '.../.../......htbb/....hhhbhbb/....OeAAOOb/..hJKLOJKhs/.hbsJKXKKshb/ObsbJKXJhhbO/..hhbXXbhb.O/..bshbbbbs.O/...bs..sbbs/..OOs..OOs'),
    ('zombie','elf zombie'): (
        'undead elf',
        '.....htXbb/..L.hLOOQh.L/...LOeAAOQL/....LAOONb/.....hOAs/.OOthhhbhs/...hhsbmbbs/....bhOQb.hs/OOhhbsQObb.O/....hsbshb/....bs..bs/...hb...sb/...bs...hb/..OO...OOs'),
    ('zombie','ettin zombie'): (
        'ettin revenant',
        '..hthh..thbh/.hbObbbhOOQb/.bAeAObsAeAOb/.sOOYOb.ONOOb/..shOOsbOOYs/.hhbhhbbhbbs/.bsbhOYOhbbbs/OOs.bhOQbs.bs/O..hbhmbbss.OO/..hbhhsbbhs.O/.hbs....bbs/.bs......bs/.Os......OOs'),
    ('zombie','giant zombie'): (
        'giant revenant',
        '.....hthb/...hhhObbs/...OeAAOOQ/...bOAYNQO/.hhhOAOObhh/.bbhhhbsbhhbs/hbs.hOAYbhhbs/bs.hbOAOhs.sbs/Ob.hbhmmbs..OO/..hhbsbbbs..O/..bsb..shbs/.hbs....sbs/.bs......sb/OOs.....OOs'),
    ('zombie','gnome zombie'): (
        'gnome revenant',
        '../.../.....thh/....hhb/....hbbs/...hOeAOQ/..OOhOObbs/.O.hbOAsb/...hhbmmbbs/.OObhsbbs.OO/....bs.sb../...Ob..Obs'),
    ('zombie','kobold zombie'): (
        'kobold revenant',
        '../.../.......O/....hhbb/..hhAeAbs/.hAbOOYbs/.ssOQOQhs/..hhhbsbbs/.Obsbbmmbs..h/O..hbbsbss.hs/...bs..sbsbs/..OOs..OO'),
    ('zombie','orc zombie'): (
        'orc revenant',
        '.../....hthhb/..G.hFGAObs.G/..FGFeAFGObF/..OhOAYOOsO/..hbbOObbhs/.hshhbsbbhhb/OO.hbOQhbbsb/O.hbhOQhbs.O/..bsbhssbs.O/..hb..sbs..O/..bs...hs/.OOs...OOs'),
    ('dragon','three-headed hydra'): (
        'three-headed river drake',
        '.....thh/....hAebs/.ht..sOss.hth/hAeb.hbs.heAbs/sObb.hbs.bsOs/..bs.hbs.hb/..bs.hmshbs/..bshmmbbs..h/..hhmbmbhbs.hs/..bsmmmbhbsbs/...hbssbbs/..hs...shs/.OOs...OOs'),
    ('dragon','tiny dragon'): (
        'tiny drake',
        '../.../.../.../.....ht/....hhbs..t/...heAbs.hb/...sOsshhbs/.....hmbbhs.h/.....bmhbbbs/....OOs.Os'),
    ('dragon','baby orange dragon'): (
        'stretching orange hatchling',
        '.../.../.../.../....N..hhht/..thb.hbbsb/.heAbsbs..s/hbbbs.hb/.sOshhmbh..t/...smmbbbs.b/...hbsbhbbs/..OOs..OOs'),
    ('dragon','baby shimmering dragon'): (
        'iridescent hatchling',
        '.../.../.....h..t/....hh..hh/..thhb.hbsb/.heAbs.hb.s/hbhhbs.hbs/.Os.hmbhhs.h/..hhmmmbbs.b/..Oshbbsbbb/....hs.bbs/...Os..Os'),
    ('dragon','baby silver dragon'): (
        'silver hatchling',
        '.../.../.../....O..O.../....hthb..th/..hhAebs.hbs/.hhbbhs.hbss/.sOAs.hhbs./....hmmbhbbs/.hhshmbbs.hb/.b.hbsbs..s/O..OO.Os'),
    ('dragon','baby white dragon'): (
        'snow hatchling',
        '.../../.../.../...th.N..tt/..heAbs.hbbs/.hbbbhshbs.s/.sOAOs.hbs/...hhmbhhbs.h/..hs.mmbs.bbs/.O..hbssb/...OOs.Os'),
    ('dragon','baby yellow dragon'): (
        'yellow hatchling',
        '..../.../.....h/....hh..ht/..thbh.hbhb/.hAehbsbs.s/hbbsbbshb/.O.smbbhbb../...hhmmbbs..t/..Oshmmbbs.hb/....bs..bsbs/...Os..OO'),
    ('dragon','baby gray dragon'): (
        'stone-gray whelp',
        '../.../.../...thh...t/..hhebs.hb/.hbbbbh.hbs/.sOAsb.hbsb/....hhmhhs..h/...hbmmmbh..b/..hs.hmmbbbs/..O..bsshs/....OO..Os'),
    ('dragon','baby deep dragon'): (
        'cavern whelp',
        '../.../.../.....N/....hO..ht/..thbss.hbsb/.heAbb.hbs.b/hbhbss.bbs/sO..mmmbhhbs/...hhmmmbhss/..hbshhsbs..h/..O.hbs.sbbs/....OO..OO'),
    ('dragon','baby blue dragon'): (
        'storm hatchling',
        '../.../.../.....ht....t/....hhh...htb/...heAbh.hbsb/.hhbOAsbhhss/hb..mbbhsbss/..hhmmmbbb..t/.Oshhmbbsb.hb/..hb.bs.hbbs/..OO.OO'),
    ('dragon','baby golden dragon'): (
        'gilded hatchling',
        '../.../....N/...htO/..hAebb.thh/hhbbbs.hbsb/hAOAs.hbs.s/..ssmbhbs...h/...hmmmbh..bs/...hsbbbhbbs/...bs..hbs/..OO..OO'),
    ('dragon','baby green dragon'): (
        'verdant hatchling',
        '../.../.../.../...hh.N/..hAebb..htth/.hbbbsb.hbs.b/hsAOs.hbbss.b/....mmbhbbb/.hhhsmmbsbhs.h/.s..hbs..sbbbs/....OO...Os'),
    ('dragon','adult golden dragon'): (
        'gilded dragon guarding a sunburst',
        '...O...O..htth/...hhNO..hbbhs/..heAbs.hbs..s/.hbhbbs.hss..s/hbsOAOs.bhs/.O..smbhhbs/.H.hhmmbhhhb/XHXO.smmhbbbs/.H..hhhmmhbsbs/....bsbbbsbs.s/...hb..sbs..hb/..hb...hs..sb/.OOs..OOs.hs'),
    ('naga','black naga hatchling'): (
        'midnight hatchling',
        '.../.../.../.....thh/....hAebbs/...hbhhbbs/...sOAOssb/....Y.bmb/......mbs..hh/..hth.mmbhbsb/.hhbhbsmbbs.b/.sbbbhsbbhbs/...ssbbbss'),
    ('naga','golden naga hatchling'): (
        'glittering juvenile naga',
        '.../.../.../...t..h/...hhthbs/..hbAeAebs/..sbhbbhbs/...sOAOss/....sYmb..h/.....hmb.hs/.hthhmmbbsb/.sbbhbbsbs/...ssbsss'),
    ('naga','guardian naga hatchling'): (
        'young sentinel naga',
        '../.../.../.....X/....thhh/...heAebs/..hbhhhbbh/..sbOAOssb/...shY.bs/....hmmb../..hthmmbhs.hh/.hbshhbbbhsbs/..ssbbbbsss'),
}


# Snakes turn their hoods toward the viewer. Leave a real opening between
# the back coil and the foreground loop. Hatchlings keep a second tooth.
_HOODS = (
    (3,1,'...thhh/..hhbhbbs/.hbAeAAebs/hbhbbhbbhbs/bmbsOAOssmb/bmb.hY.bsmb/.bs.hbs.bs/..s.mbss'),
    (3,2,'..thhhhh/.hbAeAAebs/.hhbbhhbbs/hmbsOAOssbs/bhb.hY.ashs/hs..mmb..s/s...mbs'),
    (4,1,'...t/..hhhb/.hhbbhbs/hbAeAAebs/bbhhhbbhs/bssOAOssb/sb.hY..bs/.s.mb.bs'),
    (2,2,'..thhthhh/..hAeAAehb/.hhhbhhhbbs/hmbsOAAOshbs/bmb.hY.hsmbs/.sb.hmbssbs/..s..mbss'),
    (3,1,'.....t/...thhb/.hhAebAehb/hbhhbhhbhbs/bmbsOAOssmb/hmb.hY.hsmb/bbs.bm.bbs/.s..mbs.s'),
)
_COILS = (
    (2,8,'.....mbs...h/..thhmbs..hb/.hbssmmbhbs/hhhhbssmbsht/hbbbhhhbbbsb/.ssbbbbbbss'),
    (2,8,'.....mbs.hh/.thh.mmbs..b/hbbbs.smhbsb/bs.hhthbbsb/.hbhbbbsbbbs/..ssbbbbbss'),
    (1,8,'......mbs/....thmmbbhs/..hhbbsmssbh/.hbshhhtbhbs/hbhbbbbbbsbs/.ssbbbbsssbbs'),
    (2,8,'.....mbs..h/..hhhmmshb/.hbss.mbsb/hbs.hhbhhhbs/hsbbhbbbssbs/.sssbbbsbs'),
    (1,8,'......mbs.hhh/..thhhmbs.b.s/.hbssmbsssbs/hhhtbbbhs..s/.bsbbhhhhhbs/..ssbbbbbbss'),
    (2,8,'.....mbs..t/.hthhmbs.hh/hbs..hmbbb/.bhthbbs.hbs/.sbbbbhthbbs/...ssbbbbss'),
)


def _naga(c, n, z):
    if 'hatchling' in n or 'mini' in n:
        _stamp(c, 4, 4, (
            '..thh/.hAeAbs/hbbhhbs/.sOAOss/..mYb',
            '.hhh/.bAebbs/hhbbhbs/sOAAOb/..hYb',
            '...hh/.thhhbs/hAeAAebs/hbOAOhs/..bYb',
            '...t/..hhbs/.hAeAbs/.hbbhbs/..sOOs',
            '..thhb/.hbAeAb/sbhhhbs/.bOAbs/..sYbs',
        )[z%5])
        _stamp(c, 3, 9, (
            '...mbs...h/...mmbhhs/.hhsmmbs/hbbhhhbbb/.ssbbbbss',
            '...mbs..th/...mmbhs.b/.hhsmmbbs/hbbhbhhbs/.ssbbbss',
            '...mbs..hh/..hmmhhs.s/.hbsbbbbb/bbhhhbbbs/.ssbbbss',
            '...mbs..h/..thmb.hs/.hbssmbb/hbhhhbbbs/.ssbbbss',
        )[(z//5)%4])
        if z%3 == 0:
            _stamp(c, 3, 4, 't/hb/s')
        elif z%3 == 1:
            _stamp(c, 10, 3, '.h/hb/bs')
        return 'naga hatchling'
    _stamp(c, *_HOODS[z%len(_HOODS)])
    _stamp(c, *_COILS[(z//5)%len(_COILS)])
    if z%4 == 0:
        _stamp(c, 1, 3, 't/hb/.hs')
    elif z%4 == 1:
        _stamp(c, 13, 3, '.t/hb/bs')
    elif z%4 == 2:
        _stamp(c, 6, 0, 't.t./hbhh')
    return 'hooded naga'


def _grue(c, n, z):
    _stamp(c, 3, 4, (
        '..hhthbb/.hbbbhbbs/hAeAbAAebs/bssAAsAsbs',
        '...tthh/..hhbhhbs/.hAeAAsAes/bsssAAsbbs',
        '.ht....ht/.hbhhhhbs/bAeAbAAeAs/bsssAAssbs',
        '....tht/.hhhhhhbs/hAeAbbAebs/bssAAAsshs',
        '..thbhhh/..hbbhhbs/.hAeAAAebs/bsssAAsbhs',
    )[z%5])
    _stamp(c, 3, 8, (
        'hNONANOONs/bAOAAAAAOs/bAAAYYYAAs/hONOAOONOh/.hbbbbsbs',
        'hNOANOAONb/bOAAAAAAOs/bAYYAYYYAs/hOANOAONOh/.shbbbbhs',
        'bNONONOONb/bOAAYAAYOb/ssAAAAAAss/bOONOONOOb/.sbshhbs',
        'bONAOAAONs/bAAAAAAAOs/sYYAAAAAYb/hOANONOAOs/.sbshhbss',
    )[(z//5)%4])
    _stamp(c, 1, 6, (
        '.h/hb/bs/bs/h.s/bs/OO',
        '../.b/.b/hs/bs/.b/.O',
        'h/hb/.b/.s/.b/bs/OO',
        '../.h/.b/.s/bs/hb/O',
    )[(z//20)%4])
    _stamp(c, 13, 6, (
        'h/b/s/b/hs/.b/.O',
        './b/bs/.s/bs/hb/O',
        '.h/hb/b/s/b/bs/OO',
        'h/bh/bs/b/s/hb/OO',
    )[(z//80)%4])
    _stamp(c, 4, 1, (
        'h....h/bb..hb/.s..bs',
        '......h/..h..hb/..bbbs',
        '...t/..hhb/.hbbs',
        '.....t/....bb/...bbs',
        '..t/.hb/hsb',
    )[(z//320)%5])
    return 'lurking grue'


# Keep crowns and staff heads independent. Tiny liches and the hovering
# jeweled skull have their own whole-tile paintings above.
_COWLS = (
    ('..thh/.hhbbbs/hbONOObs/hOAAOAAO/bbONAONs/.sOAOOs', 1),
    ('X..H..X/HXHHXHX/bOONOOQ/bAAOAAO/hONOAOQ/.sOAOA', 0),
    ('....thh/..hhbbb/.hbOOOOs/.hOAeAeb/.bONAOOs/..bOAOA', 1),
    ('..htthh/.hbbbbhb/.bOOOObs/hOAOAAOQ/bOOOAONs/..OOAOs', 0),
)
_STAVES = (
    (1,1,'.a/ata/bhh/.X/.J/.J/.J/.J/.J/.J/.J/.J/.K'),
    (1,2,'ta/aaab/.hh/.X/.J/.J/.J/.J/.J/.J/.K'),
    (1,1,'..t/.ta/.ab/.J/.J/.J/.J/.J/.J/.J/.J/.J/.K'),
    (1,3,'OON/OaO/.X/.J/.J/.J/.J/.J/.J/.K'),
    (1,2,'t.t/hah/.b/.X/.J/.J/.J/.J/.J/.J/.J/.K'),
)
_ROBES = (
    '...hXmXhh/.hhhbmmbbhs/OObshmmhs.bs/..hbhXhbb..O/..hs.bhmbs/.hs..smb.bs/.s..hs.s..s',
    '...hXhmXhb/..hbbmhmbhb/OOhhbmXbsbs/..b.hmbsbsO/..hbhbsbss/..hb.sbs.bs/.hs.bss..bs',
    '...hhmXmh/..hhhhhbbs/OOhbhbmbhbs/..bshbXbsbs/..hsmmbbs.O/..bhs..bs/.hs...bs.bs',
    '...hXmXh/.hhbbmbhbs/OObhmmhbsbs/..bsbhmbs.bs/..hshbmbbs.O/.hbshb.bs..s/..s.sb..s',
    '...hXmXhhs/..hhbmmbbbh/OOhhbmmhsO/..b.hbXhs/..bhbmhhbs/.hb.bsbs.sb/.s.hb..bs.s',
)


def _lich(c, n, z):
    royal = re.search(r'\b(king|queen|lord|master|arch|ruler|prince|emperor)\b', n)
    head, y = _COWLS[1 if royal else (0,2,3)[z%3]]
    _stamp(c, 5+(z//3)%2, y, head)
    _stamp(c, 2, 7, _ROBES[(z//6)%len(_ROBES)])
    _stamp(c, *_STAVES[(z//30)%len(_STAVES)])
    _stamp(c, 2, 8, 'O/O')
    if z%7 < 3:
        _stamp(c, 13, 5, ('.t/ta/a/h/b/s','a/ta/.a/.h/b/s','th/.a/a/h/bs/O')[z%7])
    return 'lich with reliquary'


def _fiend(c, n, z):
    # A tail and oversized brow distinguish imps even when they share a
    # palette with a larger creature. Devil feet end in cloven hooves.
    _stamp(c, 3, 3, (
        '..hthhb/.hhhbhbb/hhAebAebbs/bbOAAAOss/.sOYAYOs/..sbsbs',
        '..thhbh/.hhbhhbb/hbAeAAeAbs/bbONAOObs/.bOAYAOs/..ssbbs',
        '...thhb/.hbbhthbs/hhAeAAeAbs/bObAAAsOs/.sOAYAOss/..sbbbss',
        '..hhhhhh/.htbhhbbs/hbAeAAeAhs/sbOOAOOss/.sbOYObs/..sbsss',
    )[z%4])
    _stamp(c, 2, 0, (
        'N..........N/NO........NO/.OQ......QO/..Q......Q',
        '..N......N/..ON....NO/..OQ....QO/...Q....Q',
        '.N........N/.O........O/.QO......OQ/..Q......Q',
        '..NN....NN/.O........O/.OQ......QO/..Q......Q',
    )[(z//4)%4])
    _stamp(c, 2, 8, (
        '..hhbhbhh/.hbhsmmshbs/hs.hbmmhb.bs/b..hbsbbs.bs/O.hb...sb.O/..bs....sb/.OOs...OOs',
        '...hhbhhb/.hbhsmmshbs/hb.sbmmbs.bs/bs..hsbb..O/O..hbs.bs/..hb...sb/.OOs..OOs',
        '..thhbbhbh/.hbhsmmsbbs/hb.hbmmhb.bs/bs.bsbbbs..b/OO.bs..bs..O/..hs...sb/.Oss..OOs',
        '...hhbhhbh/..hbhmmshbs/.b.hbmmhb.bs/hb..bsbhs.bs/O..hb..sb.O/..hs....sb/.Oss...OOs',
    )[(z//16)%4])
    _stamp(c, 1, 5, ('h/hb/bs/.b/.s', 'h/hb/.s/.b/.b','..../.h/hb/bs/s',
                       't/b/bh/.b/.s','././h/hb/b')[z//64%5])
    _stamp(c, 13, 5, ('t/hb/bs/.s/.s','./h/b/s/b','h/bb/bs/.b/s',
                       '.h/hb/b/b/s')[z//320%4])
    return 'horned fiend'


def _celestial(c, n, z):
    # Body faces the viewer so the two layers of feathers can fold or
    # extend independently. Auspicious ring behind the hairline.
    _stamp(c, 5, 0, ('..HH/.X..X/..XX', '.XHHX/X....X/.XXXX',
                      '.H..H/..XX/.X..X','..t./.XHX/X...X')[z%4])
    _stamp(c, 5, 3, ('.Xhhb/XOOLKb/bLALAs/hLOLLs/.sOOs','.thhb/hNOOLb/hALALs/hOLOLb/.sbOs',
                      '.tXhb/hXOLOs/hALALb/bOOLKb/.bOOs')[z//4%3])
    _stamp(c, 3, 8, (
        '.hNhmXhhs/LhbhmmbhbL/..shXmbs/..shmbbs/.hb.mh.bs/.s..mb..s',
        'hhbhXbhhhs/L.bhmmhbsL/..hbXmbs/..hsmhbs/.hs.sb.bs/hb..bs..bs',
        '.hbhXhhb/.LbhmbhbsL/..bhXmhb/..hbmmbs/.hbbmmbbs/hbs..ms.ss',
        '.hbhXhhhh/L.bhmbhsbL/..hbmbs/..hsmmbs/.hbsmhsbs/s..bm.b..s',
    )[z//12%4])
    for side in (0,1):
        wing = (
            't/NZ/ZNZ/.PNZ/.ZNZ/..PZ/.NP/.P',
            '.../t/NZ/ZNZ/.PNZ/NZZP/..PZ/.P',
            't./NZ/ZNZ/NZNZ/.PZP/.ZNP/.PN/.P',
            '..t/.NZ/NZP/ZNZ/.PZP/.ZNZ/..PN/..P',
        )[z//(48*4**side)%4]
        if side:
            wing = '/'.join(row.ljust(4,'.')[::-1] for row in wing.split('/'))
        _stamp(c, 11 if side else 1, 1, wing)
    return 'winged celestial'


# The prismatic bands belong on scales, hood and wing membranes. Painting a
# line blindly through the full figure hides eyes, teeth and the open jaw.
def _prism(c, n, z):
    young = re.search(r'\b(?:baby|wimpy|young(?! adult))\b', n)
    if young:
        _stamp(c, 9, 3+z%3, (
            '...ZT/..BTT/.WET/WEE/VF',
            '.WWZ/WEET/.BET/.EV',
            '..WTI/.BET/WFT/FE',
            '...I/..TT/.BTS/.EE/WV',
        )[z//3%4])
        _stamp(c, 9, 7, '.V/GF')
        _stamp(c, 5, 9, 'HGGFFW/HXFGWEB/.XFFEEB/..VVBET')
        _stamp(c, 11, 9, ('..U/.II/TT', '..I/..T/.TT/TS', '...I/..TI/.IS/TS')[z//12%3])
        _stamp(c, 3, 12, ('.FGG..EB/ONV..ONT', '..FG..BW/.ON..OE', '.FFG...E/ONF...OB')[z//36%3])
        _stamp(c, 2, 3+z//108%2, (
            '..O..O/..XCCX/.CADDD/HCAHDY/DODDYY/.YCHG',
            '.....O/..OCCH/.CHCDD/HCAADY/DYODCY/.YYHG',
        )[z//216%2])
        return 'rainbow whelp with folded wings'

    _stamp(c, 7, 0, (
        '.....NZ/....ZWP/...WBPT/.WBEBTI/WVVEB.S/BFE..T/FVF..S/FV',
        '.....ZI/...WBBT/..WBBTS/.WEET.S/WV.T/FV/FV/.F',
        '...Z/..WBZT/.WBBTTI/WVET.ST/FEB..S/VFS/VF/.V',
        '...NZ/..WBEI/.WBE..I/.BVTT.B/WET..S/FV...S/F/FF',
        '../..WWWZ/.WEEBTI/WET.S.I/FV..T/F...S/.V/.V',
    )[z%5])
    _stamp(c, 10, 7, (
        '....U/...IT/....T/...TS/..IT/TTS',
        '...UU/..IT/..S.T/....I/...BT/TTS',
        '../..IT/....T/...IS/...T/.IT/TS',
        '...../...../...../.BTT/ETTSI/...TS/....U',
        '..I/.UT/.S/.S..I/..ITT/ITT',
    )[z//5%5])
    _stamp(c, 4, 6, 'CCHG/HGHF/XHFFGFW/XGGGFFEB/.XHFFWEBB/..XXVVEE/..VV.BE')
    _stamp(c, 2, 12, (
        '..FF...VEB/.FG.....BT/ONV....OOS',
        '.FVV...VV../FG.....BET/ONV.....OOT',
        '...GV...EB/...F...BB/..ON..OOV',
        '...FV...EET/..FF.....TS/.ON.....OOS',
    )[z//25%4])
    _stamp(c, 1, 0, (
        '....O.N/....XXO/...HCC/...CADY/.HCAHDY/DDDCCY/YAAAY/.O.OC',
        '..O...N/..X.HXO/..HCCX/.HCAHD/CCDADY/YAYYDY/.O.CH',
        '../....N/.O.CXXO/..HCCA/.CAHDY/CCDCDY/YAOAYY/..OCH',
        '../......N/....OX/.HCCDY/CCAHADY/YDCCDY/.OYOC',
    )[z//100%4])
    return 'prismatic dragon with banded wings'


def _rainbow_naga(c, n):
    if n.endswith('hatchling'):
        _stamp(c, 3, 3, '..HCCC/.HCDDAY/CCHDANY/DAYDCD/.OAOHC/..Y.GF...U/....GF...IT/..WWGFF..IT/.WBBHGFETT/..EBBBETT/....EESS')
        return 'rainbow hatchling'
    _stamp(c, 1, 1, '...U....U/..IDDCCDDI/.TDCCHHCCDT/.TCNAHHANCT/.EHACHHCAHE/.BHCCDDCCHB/..WFOAAOFW/...FGYYGF...TI/....GHXF....TI/..ZWGHXFWW.TT/.WBVGHXFWETT/WBBEFXXEBETS/.BWWBBBETS/..EEETTS')
    return 'rainbow cobra hood'


_HYDRA_COUNT = ('', '', 'two', 'three', 'four', 'five', 'six', 'seven',
                'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen',
                'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen',
                'nineteen', 'twenty')


def _hydra(c, n, z):
    count = next((i for i, word in enumerate(_HYDRA_COUNT)
                  if word and n.startswith(word+'-headed ')), 3)
    if n == 'baby hydra':
        _stamp(c, 2, 4, '....thh/....beh/....bs/..ht.bs..ht/.ebs.hb..be/.hb..bh..hb/..hbbhbbbh/...hhmhbs/...smbbs/...bs.bs/..Os..Os')
        return 'hatchling with three heads'
    # Spread the necks in ranks, with smaller heads behind the two large
    # jaws. On the largest broods, some heads are partially obscured.
    _stamp(c, 2, 9, (
        '....hhhbb..th/...hbmmhbbs.h/.hbshmmbsbbbs/.bssbbssb.s/.bs....sb/OO....OOs',
        '..hhhbbs/.hbbmmhbbht/..bhmmbbbbs.b/.hbsssbss.sh/..hs...sbss/.OOs..Os',
        '...hhhb...th/..bbhmmhhhb/..hhmmbsssbs/.bbssbsb.hbs/hs....b....s/Os...Os',
        '....thhh/..hhmbbhbs..t/..bhmmbbsb..h/.bhssbbs..hbs/hbs..shs.sbs/OO...Oss',
    )[z%4])
    # Two foreground jaws project beyond the upright necks behind them.
    # The last rank of a large brood is glimpsed between those two jaws.
    back = count - 2
    tiers = (back+4)//5
    for row in range(tiers):
        heads = min(5, back) if tiers==4 else (back+row)//tiers
        for j in range(heads):
            narrow = tiers==4 and row==3
            x = (5+2*j if narrow else
                 7 if heads==1 else
                 4+6*j if heads==2 else
                 3+4*j if heads==3 else
                 1+(12*j)//(heads-1))
            y = (0 if tiers>=3 else 1)+row*(3 if tiers>=3 else 4)
            y += (z//(5*3**(5*row+j)))%(3 if tiers==1 else 2)
            left = x<=7
            stem=x+int(left)
            c.line(stem, y+1, min(10,max(5,stem)), 11, 'b')
            if tiers==1:
                c.line(stem+1, y+1, min(11,max(6,stem+1)), 11, 'h')
                _stamp(c, x-1 if left else x-2, y,
                       '.thh/heAb/sObh' if left else 'hht./bAeh/hbOs')
            elif heads<5 and not narrow:
                _stamp(c, x if left else x-1, y,
                       '.th/ebs/.b' if left else 'ht./sbe/.b')
            else:
                _stamp(c,x,y, 'th/eb/.s' if left else 'ht/be/s')
        if tiers==4:
            back-=heads

    for side in range(2):
        pose = z//(7*31**side)
        high = 2 if count<4 else 4 if count<8 else 6
        y = high+pose%(8-high)
        x = 1 if count<4 else int(pose%3 == 0)
        neck = x+3
        # Curve the throat back into the rib cage.
        for v in range(y+2, 12):
            dx = min(2, max(0, v-9))
            for k,ink in enumerate('hbs'):
                xx=neck+dx+k
                c.dot(15-xx if side else xx, v, ink)
        head = (
            '..thh/.heAbs/hbhbbs/sAAOs/.Os.b',
            '....t/..hhb/.heAbs/hbbbs/sOAs',
            '...t/..hhh/.heAb/hhbbbs/.OAs',
            '...th/.heAb/hbbhbs/AAOs/.Osb',
        )[pose//7%4]
        if side:
            head = '/'.join(r.ljust(6,'.')[::-1] for r in head.split('/'))
        _stamp(c, 10-x if side else x, y, head)
    if count > 9:
        stride = z//17%4
        if stride == 0:
            _stamp(c,0,11,'..hb/.hb/hbs/OOs')
        elif stride == 1:
            _stamp(c,11,11,'hb/.hb/..hb/..OO')
        elif stride == 2:
            _stamp(c,0,12,'th/.hb/..s')
            _stamp(c,12,12,'.th/hb/s')
        else:
            _stamp(c,5,13,'hhbb/bs..bs/OO..OO')
    return 'layered hydra with paired foreground jaws'


# Bears live in the ape class. Give the adults a high shoulder hump, round
# ears, protruding muzzle and heavy short legs. Cubs sit on their haunches.
def _bear(c, n, z, size):
    if size <= 2 or 'cub' in n or 'younges' in n:
        x=3+(z//4%2)
        _stamp(c, x, 4+z%2, (
            'hh....hh/bhthhhbs/hhhhhbbs/bAebAeAb/bbOAAObs/.sOOOOs',
            '..hh...hh/..bhthhbs/.hhhhhbb/.beAbAeb/OOAObbbs/.OObbss',
            'hh.....hh/hbthhh.bs/.hhhhhbbs/.bAebAebs/.bbOAAObs/..sOOOOs',
        )[z//2%3])
        _stamp(c, x-1, 9, (
            '...hbbbs/..hbhbbbs./.hb.hmh.bb/bsb.mmb.shb/hsbsbbs.bs/bss....ss',
            '...hbbs/...hhbhbs/..bmbhhbshh/.bsmmhbbsbs/.bbsbbsshs/hs....bss',
            '...hbbs/...bbhbbhh/..bhh.hbbbs/hbsms.bbsbs/bsbssshbb/.ss...ss',
        )[z//8%3])
        return 'bear cub with cream muzzle'
    # A far leg shows in the opening between the near paws.
    _stamp(c, 3, 9, (
        '...hbbhhbs/..hbbbsbbs/.bbb.s.bb/..bs.s.sbs/.bhs...bss/OO....OOs',
        '..hhhhbbbs/.hbbbsbbbbs/.bbs..s.bbs/.bs..ss..sb/bs.....hb/Os....OOs',
        '..hhhbbbbb/.hbbsbsb.bs/.bbs.ss..bs/..bs....bs/.hbs...hbs/.Os....OOs',
        '..hbbbssbbs/.hbbsbs..bs/.bss..s.hbs/.hbs..s..bs/OOs....OOs',
    )[z%4])
    _stamp(c, 4, 2+(z//4)%3, (
        '....thh/...thhhhb/..hhhhbbbh/.hhhhbbbbbs/hhhhbhbbbb/hbbbbbbbss/.bbsbssbb',
        '...th/..hhhhhb/.thhhbhhhb/.hhhbbbbbbs/hhbhbhsbbbs/hbbbbssbbs/.sbs..ssbs',
        '....hhh/..thhbhhb/.hhhbbbhhh/hhhhbbbbhbs/hbhbbbbbbbs/sbbbbssbbs/s.bbs..ss',
        '...h/..hthhhh/.hhhhbhhhhb/.hhbbbbbbsb/hbbbhbbbbbs/hbsbbssbbs/sbsbb..ssb',
    )[z//12%4])
    _stamp(c, z//500%2, 2+(z//48)%5, (
        '..bb..hb/..hhAbhb/.thhhhbs/.hAeAbbs/AAOONbbs/.OOOQbs/..ssbs',
        '....bb/..hhhhb/.hhAeAbs/hOOObbb/AAOOQss/.OOAs',
        '...bb.bb/..hbAhbs/.hAeAbbs/hNOObbs/AAOOsb/.sss',
        '..bb..b/..bAhhbs/.thAeAbs/.OOObbbs/AAONQss/.OOss',
    )[z//192%4])
    if 'rabid' in n:
        _stamp(c, 1, 8+(z//48)%5, '.WZ/W.Z')
    return 'bear with rounded ears and broad paws'


def _owlbear(c, n, z):
    _stamp(c, 3, 8, (
        '..hOmbhh/.hbbmbbbs/.bhbbmbbbs/.hbbsbbsbs/.hb...sb/hs....sbs/OOO...OOO',
        '...hmbbh/.hhhmbbhh/hbbmbbbbs/.hsbbsbbs/.bs...bs/.bb...hbs/OO....OOOs',
        '...hbhhh/.hhOhmmbbs/.hbbbmbbb/..bsbbbs/.bs..bbs/OOs..bss/.....OO',
        '...mmmbb/..hmhmbbh/.hbmbbbbs/hbsbbbsb/bs....bs/OOs...hbs/......OOO',
    )[z%4])
    for side in (0,1):
        limb=(
            '..th/.hhb/hhbs/hbs/bs/bs/OO',
            '..h/.hb/hhs/bbs/.bs/.h/OO',
            '...h/..hh/.hb/hbb/bs/OO',
            '...h/..hb/.hbs/hbb/bs/bs/bs/OO',
            '..th/.hhb/hbbs/bs/.h/.OO',
        )[z//(4*5**side)%5]
        if side:
            limb='/'.join(r.ljust(4,'.')[::-1] for r in limb.split('/'))
        _stamp(c, 11 if side else 1, 4+(z//(100*2**side))%2, limb)
    _stamp(c, 3, 1+z//400%2, (
        'h........h/bhthhhhthb/.hOOOOhhb/.OHAAHAOh/.OAOOOAOhs/.hhXKXhbs/..bbKbbs/...Ombb',
        '.h......h/.bhhthhhb/hhOOOOOhhh/hOAHAOHAOh/bOOOXCOObb/.hbhXKhbs/..hhKhbs/...smbs',
        'h.......t/bh..h..hb/hhhhhhhhh/hOHAbAHOh/hOOOXOOOb/.hhXKbhb/..hhKbbs/...OOOb',
    )[z//800%3])
    return 'owlbear with hooked beak and feather tufts'


def _donkey(c, n, z):
    # Long ears break the skyline. Keep the muzzle in front of the neck.
    x = 1 + (z//5)%2
    _stamp(c, x+1, 1, (
        'h..h/bh.bh/.h.sb/.hbbs',
        '...h/h..h/bh.b/.bbb',
        'b...h/hb..b/.b.hb/.hhb',
        '....h/h...b/hb.bs/.hbb',
        'h....h/.b..b/.h.hs/..hbs',
    )[z%5])
    _stamp(c, x, 4, (
        '..hhbs/.hAeAbR/.hbbbbR/OOObbbs/AAOsbbs/.O..sbs',
        '..hhhbR/.heAbbs/hhbb.bs/OOOs.bs/AOO..bb',
        '..hhbs/.hhheAs/.hbbbbs/.OOOhbs/AAO..bs/OOs',
    )[z//10%3])
    _stamp(c, 5, 7+(z//30)%2, 'hhhbhhhb/hhbbbbsbs/bbbmbbbbs/sbbmmmbs/.s...ss')
    _stamp(c, 4, 10, (
        '.bh....bs/.b.s...s.s/.b.s...b.s/.b....b/RR...RR',
        '.hb....bbs/.sb...sb/.b.s..b.b/b..s..b..b/R....R...R',
        '.bh....hb/.b.s..b.b/.b.s.b..b/b.s..s..s/R......RR',
        '.hh....hb/.b.b...bb/.b..b..bs/.b..s...b/RR.....RR',
    )[z//60%4])
    _stamp(c, 13, 6, ('h/.h/.b/.s/.R', '.h/hb/..b/..R/..A', 'hbb/..b/.s/.R')[z//240%3])
    return 'long-eared donkey'


# Zombie and mummy classes include actual animals. Preserve their anatomy,
# then identify the undead condition with exposed ribs or crossing linen.
def _dead_drake(c, n, z):
    _stamp(c, 8, 0, (
        '.....O/....ON/...NOs/..O.bh/.Ob.bs/O.bb.s/O.b..s/O.s/Os',
        '..O/..NOO/.O..bO/O.h.bO/O.b.sO/Ob..s.O/O...s/Ob',
        '....O/..OOO/.O.bhO/O.bh.s/O.bs.s/O.s..s/O...s/O',
        '.....O/..OOON/.O..hO/O.O..O/O.hb.O/O.b..O/O....s/O',
    )[z%4])
    _stamp(c, 5, 8, 'ObOONOO/OAOAbAO/hAOAOAO/sAbAOAb/.sb.sbs')
    _stamp(c, 7, 12, (
        'ss..hss/hO..O../OO..OO',
        's..hb/Os..Os/Os..OOs',
        '..b..hO/.O...Ob/OO...OO',
    )[z//4%3])
    _stamp(c, 2, 11, ('..O/.Ob/O/OO', 'OOO/..s/..O/.OO', '.O/..O/..b/..OO')[z//12%3])
    _stamp(c, 11, 8, ('....O/...bO/..O/Ob','...O/...O/..hs/OO', '..h/...O/..O/Ob')[z//36%3])
    _stamp(c, 1, 1+(z//108)%3, (
        '.....O/..h.OO/.hhOOs/.OADAb/OAOOOs/.AAOA/O.Ohs/..hOb',
        '....O/..hOOO/.bOOOs/hOADAb/OOAAOs/AOAOO/.AOs/..hOb',
        '.O...O/.bOhO/.hOONb/hOADAs/ONOAO/AAAOOs/.O.Oss/..hOb',
    )[z//324%3])
    return 'skeletal dragon with tattered wings'


# Whole studies use the same border and materials as the humanoids.
_STUDIES.update({
    ('mummy','cat mummy'): (
        'linen-wrapped cat',
        '././..........h/..t..t....bh/..bbbh...Ob/..ADRb..hOb/.hOOOR.bOO/..bbhOOOOb/.ONNPOObOb/..PORNNPhs../..bbbOORhb.O/..bb..sb.hO/.Os...Os'),
    ('zombie','cat zombie'): (
        'undead cat',
        '././..........s/..t..h...hb/..bhhb...b/..ADAb....b/.ONOhb...sb/..hbbhOOObb/..hbsAObObs/...bshOAO./...bs..bs/..Ob..hs'),
    ('zombie','green cat zombie'): (
        'undead green cat',
        '././...h..h/..thbhb/.hADAb.....hb/OOhbhb....s.b/.bsbOOOhb.b/.sbsObObsbs/..b.AhA.bs/..O..b..s.b/..s..s..b..s/.Os....Os.Os'),
    ('mummy','dog mummy'): (
        'linen-wrapped dog',
        '././...OOb/..hbOOh...h/hhAbhPbb..Ob/AAOObPOOORb/.OObbOORON/.P..OORONb/...hh.PObb/OORb..b..b/...b..b..O/..Os..s.Os'),
    ('zombie','dog zombie'): (
        'undead dog',
        '././..hh/..hbbh/..ODAb.....b/.hONOsb...hb/AAOOssOOOhbs/.ss.bbObObb/....shOsObbs/...bb.b.bbb/...O..s..s.O/..Ob....Os.O'),
    ('mummy','wolf mummy'): (
        'linen-wrapped wolf',
        './...h...h/..hbh.hs/..bhbhb/..OOORb/hhADeOb/AAhbPObb...O/.OOs.OORN.hOb/....PORNOOhbs/...bbOOONbs./OOR...b.Pbb/...s.hs..s.b/..Os....Os..O'),
    ('vampire','wolf vampire'): (
        'undead wolf',
        '././...h..h/..hbhhs/.hhheAb/hhAAhbb....t/AAOOYssb..hb/.O.OYbhbhhbs/..Y..bYbYbbs/.....hYbbbs/....hb.bb.bs/..OOh...sb.b/.......Os..Os'),
    ('zombie','fox zombie'): (
        'undead fox',
        './././..h..h/..hbhb.....OO/.heAb...htbh/OOObb..hbbh/.YbbOOObsbs/...sOhObbs/...hbsbs..b/..Os...Os'),
    ('mummy','bat mummy'): (
        'linen-wrapped bat',
        './././..th.....ht/.h.b.h.h.b.h/h.hbbObObbb.h/b.bhODADObb.b/b.bbOORONbs.s/s.s.bOOOR.s.s/...s.PON.s/.....hbh/.....Os'),
    ('zombie','bat zombie'): (
        'undead bat',
        './././.....h..h/.O...bbbb...O/ObO.hODDOh.ObO/O.bONOOOONO.bO/b.s.bYAAYb.s.b/b.s.hOOOOb.s.s/s.s..OAO..s..s/.....OsO'),
    ('vampire','bat vampire'): (
        'undead bat',
        './././h............h/bh..b....b..hb/bhbhhb..hbhhbb/bYbhsbOObshbYb/sYbsODAADObbYs/sYYbbAAAbbsYYs/sY.s.OYYO.s.Ys/.s...sOOs...s/......YY'),
    ('mummy','horse mummy'): (
        'linen-wrapped horse',
        '..h.h/..bhbh/..hAbhb/.ONORbb/OOORbbs/POO.Obb/..b.POONOORhh/....OORNORbb.b/....hOORObsb.s/....bs..bb.s.O/....h.O..b...O/....b.s..b/.ORPb...Os/..OR....OO'),
    ('zombie','horse zombie'): (
        'undead horse',
        '...h.b/...OOOb/..ODAOhs/.ONOOhb/OOOA..hb/O.s...Oh/.....hONOOOhb/.....bOAOAOb.s/....ObO.O.OO.s/....bs..s..b.b/....O..b..O..s/...O...s.AO/...s......b/..Os.....Os'),
    ('zombie','unicorn zombie'): (
        'undead unicorn',
        './N....h/O..hhb/.ObOObb/..OADOhb/.ONOObb/OAO.sbb/..OObhbOOOb.hb/....sOAOAOOb.s/...OOO.O.Oss.h/..O..b..b.O.b/..s..O..s.O.b/..O..s....b.s/....Os....Ob'),
    ('mummy','monkey mummy'): (
        'linen-wrapped monkey',
        '././...OOO/...PORN..hh/.hbbORbhb..b/.bADAsbb..hs/..OOORb..bs/..bOOb.hhs/..OROObbs/..bOOObs/.hs.hsbs/.O..s.s/..OO.Os'),
    ('zombie','monkey zombie'): (
        'undead monkey',
        '././...hh......hh/.hOONbh...h..b/.bODARb...b..s/..OAOOb...s.b/..hOOs....hb/..sOOOb..bs/.s.OsObbhs/.O.OAOssb/O..s..sb/..hb..O/.Os...Os'),
    ('mummy','rat mummy'): (
        'linen-wrapped rat',
        '././././....hh.h/....hbbh/..hbORNOO..hh/.hAbOONPOOb..b/LLOOONPONs..s/.L.bhhbbs..b/..LLs..LLss'),
    ('zombie','rodent zombie'): (
        'undead rodent',
        '././././....hh/..h.bbh/.ODbhOOOh...L/LOObhObObs.L/.Y..bOAO.sbL/...LLs..LL'),
    ('mummy','spider mummy'): (
        'linen-wrapped spider',
        '././..h........h/.b..hOOOh...b/b..hOORNOh..b/s.hhOORONbh.s/...bOOROObb/.hb.hONOb..bh/b..hDDDDhh..b/s.b.bOOb.b..s/..s.b..b.s/....s..s'),
    ('zombie','spider zombie'): (
        'undead spider',
        './././h...hOOOOh...h/.b.hOOAOOOb.b/.sb.OAOOAObbs/..bbssOssbbs/.h..hDDDDh..h/b..hsOYYOsh..b/s.b.bO..Ob.b.s/..s.b....b.s/....s....s'),
    ('mummy','ant mummy'): (
        'linen-wrapped ant',
        './././..h..h/...b.b...hOOh/.hbbs...ONRNO/.eAbOOOhOONOR/Os.bsORsObbs/..s.b.s.b..s/.b..b..s.b..b/.s..s..s.s..s'),
    ('zombie','ant zombie'): (
        'undead ant',
        './././.h.h../..bb....OOOh/.hDDb..hAAOOh/OOAbsOObOOOb/O.Ossbbssbs/.b.b..b.b.b/b..s..b..s.b/s.....s....s'),
    ('mummy','chicken mummy'): (
        'linen-wrapped chicken',
        '././...DC/..hODOb/.XAOORb/..Ybbb.....h/...OORbb..Ob/...POORNOObs/...bONORONs/....bONORs/.....bbbs/.....X.X/....XX.XX'),
    ('zombie','chicken zombie'): (
        'undead chicken',
        './...DD/..ODDO/..ODAO/.XXONOh/..Ybhs....h.b/..bOObbb..bb/..bOAOOOObs/...sAOAOOs/....sbOss/.....X..X/.....K..K/....XX.XX'),
    ('zombie','raven zombie'): (
        'undead raven',
        '././...hb/..hOOb/hhODAb/..QOObbh/...hbOOOb/...bbOAOOb/...sbOAAAbs/....bOAOObsb/....sbs..hhsb/.....Q.Q...ss/....QQ.QQ'),
    ('zombie','bird zombie'): (
        'undead bird',
        './././......th/.....ODOb..../..KXOOOhb.hbs/....shOOOhbb..h/....sAOOOssbbb/....s.O.O..sbs/.....b.s......s/.....K.K/....KK.KK'),
    ('mummy','newt mummy'): (
        'linen-wrapped newt',
        '././././..hh..hOOb/.hebhOORNNOb/LLhbORNObbbbh/.bh.bOOs..s.b/.s..s..OOR..b/...........bs/.........hbs'),
    ('mummy','gecko mummy'): (
        'linen-wrapped gecko',
        './././..h.....h..ht/..b....h..hb/.hbh.ORNObb/.eAbhONORs/OhbbRNOObb/..b.bOR..s/.h..b.OR..h/....h'),
    ('zombie','lizard zombie'): (
        'undead lizard',
        '././././..hb.h../.OAb.s...h..th/OOOhbOOOhb.hbs/YYbhAObObsbs/.s.s.OAO.bs/.b.b...s.b/..s....s.s'),
    ('zombie','gecko zombie'): (
        'undead gecko',
        './././...........h/.....h..b..b/..hh.bs.s..b/.OAbhOOOOhbs/OOObOOAOObb/.Y..bsOs.s/...b.....b/..h.......h'),
    ('zombie','zombie bee'): (
        'undead bee with torn wings',
        '././...ZZ....ZZ/.ZPPZ..ZPPZ/.ZPZ..ZPNZ/..PZ..PP/...hONhhh/.hOOhAhAOb/.hDAhAhAOhs/OOAbhAhAOs/.YsAbAOs/..b.s.s'),
    ('yeti','panda'): (
        'round-eared panda with black eye patches',
        '...RR.....RR/..RAAANNNNRAA/..RANNNNNNNAQ/...NANZNNARN/..ZNRANNNNARN/..ZNAAANNAAAZ/..PNNNAANNNZA/...QZNQONNP/..RRAQZZPARA/.RRRAAAARRRA/.RAANNNNNZAR/RRAPZNNNNPARRA/AARNZZNNPAARRA/.AA.QPPP..AAA'),
})


def _couatl(c, n, z):
    for side in (0,1):
        feathers=(
            'N/ZN/NZN/PZNZ/.NPZ/.ZNZ/..NP/..P',
            '..N/.NZ/NZP/NZNZ/PZPN/.NP/.P',
            '../N/ZN/NZN/.ZNZ/NPNZ/.PNZ/..P',
            '../.N/NZN/PZNZ/.PNZ/..NP/.P',
            'N/NZ/.NZ/ZNZ/.ZNZ/.PNG/..ZP',
        )[z//(5**side)%5]
        if side:
            feathers='/'.join(r.ljust(4,'.')[::-1] for r in feathers.split('/'))
        _stamp(c, 11 if side else 1, z//(25*2**side)%2, feathers)
    _stamp(c, 3, 7, (
        '...hmmbs/...hmbbs/..hmbbs/.hmbbs..h/hbbbs..bh/sbbhhhbbs/.sbbbbb/..ssbs',
        '....hmb/...hmb/..hmbs/.hmbs..th/hmbs..hbs/sbbb.hbs/.hbbbb/...ss',
        '...hmb/....hmbs/....hmbbs/..h...hmbs/.hbs..hmbs/..bhhhmbs/...sbbbs',
        '...hmmbs/...hbbbs/..hmbbs/.hmmbs/.hbbs..hh/..hbhhbs/...sbs',
    )[z//100%4])
    _stamp(c, 4, 1+z//400%2, (
        '..X.H.X/..hXHX/.hhbbhbs/.bAeAebs/.OOAAOOs/..sYYbs/..hmmbs',
        '..t..H/.hbhXbb/.heAebbs/hOAAObs/.OYAOss/.Yhmbs/..hmbs',
        '.H..X..H/.hXthhX/.hbAebbs/hhhbbbs/AAOAAOb/.OYYOss/..hmbs',
    )[z//800%3])
    return 'winged serpent with curled tail'


def _kirin(c, n, z):
    _stamp(c, 4, 6, 'bb..hhhbh/bbbhhbbhbs/hmbhhbhbbs/.mmbmhbss/..bbs.bbs')
    _stamp(c, 1, 9, (
        '...hb...hbs/..hs.hb....b/.h...b....bs/X....b....b/....X...XX',
        '...bb...hbs/.hh.b..s..b/h...b..s...b/X..b....X..b/..X.......X',
        '....b....bs/...h.h..s.b/..b..s..X..b/.X...b......b/....X......X',
    )[z%3])
    _stamp(c, 12, 3, ('..t/.hh/.hs/hb/.bb/..s', '.th/hbb/hb/.s/b', './...h/..hb/.hb/hbb/.s')[z//3%3])
    _stamp(c, 0, 0, (
        'H.....N/.X..hh/...Xhhhtth/...hAeAhhb/..hhbhbbsh/.Ohhbbs.hb/.Os.hmbb.h/....hmb',
        '.H....h/..X..ht/..X.hhbbht/...hhbbhbs/..heAbhs../.hhbbbhhb/sOO..sbs/.....hmb',
        'H.....h/.X..h.bh/..X.hhhhb/..hbAeAhhh/.hbbbhbs.s/hOOO.bhh/.s...hbbh/.....hmb',
    )[z//9%3])
    return 'single-horned kirin with flowing mane'


def _jabberwock(c, n, z):
    # Forked whiskers, hanging incisors, bent neck, little flapping wing.
    _stamp(c, 8, 1+z%3, (
        '...hht/..hb.b/.hb.hb/hbs..b/bs...s/bs',
        '..hth/.hb.bs/.b.hb/hbbs/hbs/bs',
        '....ht/..hhh/.hb.b/hbs..b/hb...s',
        '.thbb/.h.bbs/hbb..s/hb...s/bs',
    )[z//3%4])
    _stamp(c, 3, 7, (
        '..hbs../..hmbhhh/..hmbhbhbs/.hhmmbbbbs/OObmmbbss/.hs...sb/hb...hs/OO...OOs',
        '.hb/.hmbhhh/..hmbhhbhs/..hbmbbbs/.hbmbbbbs/O..bbs..bs/...bs...sb/..OOs...OO',
        '..hb/..hmb.hhh/..hmbbhbh/..hmmhbbs/.hbmhbbbs/O..bs..hs/..hb....sb/.OO....OOs',
    )[z//12%3])
    _stamp(c, 11, 7, (
        '...h/..hb/..bs/hbs', '...h/.hhb/.s.b/..b/.bs/hs',
        './.hb/..sb/..hs/hbs',
    )[z//36%3])
    _stamp(c, 1, z//108%3, (
        '.ht.h./h..hb/httbbh/hAeeAbs/hbhbbbs/OAAAOss/.Obhbs/..hbs',
        't..h..h/hh.b.h/.hhbhb/.heAebs/hhbhbs/OAYAO/.Obbs/..hbs',
        '..h.h.h/.h.b.hb/.bhhbh/.heAebs/hhbbbbs/OOAYAO/..sObs/...hbs',
        't...ht/bh..bh/.hhbhb/.hAehb/hhhbbbs/AOAAOs/.O.Oss/...hbs',
    )[z//324%4])
    return 'long-necked jabberwock with drooping incisors'


def _imp(c, n, z):
    _stamp(c, 3, 2+z%3, (
        'O......O/hO....Oh/.hhhhbb/hAeAAeAb/.bOAAOs/..sYbs',
        '.O....O/.hO..Ob/hhbhhbs/.heAebbs/.bOAAYs/..sObs',
        '..O...O/.hhOhOh/hhbhbbbs/.eAAeAb/.OOAOs/..sbb',
        'O.....O/.OhthOb/.hhbbbs/hAebAeb/.bOYAOs/..ssbs',
    )[z//3%4])
    _stamp(c, 2, 8, (
        '..bhmbbs/.hbhmbbs/h..bbbbs/O.hb..bs/..bs..sbs/.OO...OO',
        '..hbhb/.h.bmbbs/.O.bmbbb/..bs..bs/.bs...sb/OOs....OO',
        '...hbhb/..hmbbbs/.hb.mbbs/O..hbs.bs/..hs...bs/.O.....Os',
    )[z//12%3])
    _stamp(c, 9+z//144%2, 3+z//288%3, (
        '....h/...hbh/..hbh/...b/...b/...b/..bs/hb',
        '..h../.hbh/...b/....b/....b/...b/.hb/b',
        '...t/...hb/..hbs/...b/..b/.b/b',
        '../...h/..hbh/...b/....b/....b/..hs/.b',
    )[z//36%4])
    if z//864%3==0:
        _stamp(c, 1, 7, 'h/b/.h/..bs/..O')
    elif z//864%3==1:
        _stamp(c, 1, 9, '.h/hb/O')
    return 'crooked-horned imp with a barbed tail'


def _hulk(c, n, z):
    # Four points of light above two pale mandibles. Either claw can be
    # raised, held close, or braced against the ground.
    _stamp(c, 4, 6, (
        '..hhmbh/.hbmbbhb/hbhsbhbs/hhbmmbbb/bshmbsbs/.bsbbbs/..bsbs',
        '.hhhbh/.hbhhbb/hhbmmbhs/hbbbmbhb/.hmsbbs/.bbbbbs/..bsbs',
    )[z%2])
    _stamp(c, 3, 11, (
        '..hbbsbbs/.hbsh..bs/hs....hbs/OO....OO',
        '..hbs.hbs/..bs..sbs/.bs....bs/.OOs..OOs',
        '..hbbhbs/.hbs..bs/.bs...hbs/OO....OOs',
        '.hbsbbbs/hhs..bhbs/Os.....bs/......OOs',
    )[z//2%4])
    for side in (0,1):
        limb=(
            '...th/.hhhb/hhbbs/hbs/hbs/bs/OO/.O',
            '../..th/.hbbs/hhbs/hbs/.bs/.OO',
            '.O/ONO/hbs/hbhb/.hhbs/..bs',
            '..hh/.hbh/hbbs/hbs/bs/bs/hb/OO',
            'O.O/hOhb/bhhb/sbhs/.bhs/..bs',
            '..hhb/.hhbs/hhbs/bs/.bhs/..OO',
            'O..O/O..O/hhbh/hbhs/.hbbs/..hs',
            '..hh/.hbb/hbhs/bs/Os/O',
        )[z//(8*8**side)%8]
        if side:
            limb='/'.join(r.ljust(5,'.')[::-1] for r in limb.split('/'))
        _stamp(c, 10 if side else 1, 1+z//(512*5**side)%5, limb)
    _stamp(c, 4, 1+z//12800%2, (
        '..thhh/.hhbbhb/hAeAAeAb/heAbbAeb/bOAAAObs/.OOAOO',
        '...hthh/.thbbhh/.bAebAeb/heAAeAbs/bOAAAOs/.sOAO',
        '.h....h/.bhhhhb/hAeAAeAb/beAbbAeb/bOAAAOb/.OOAAOs',
        '..htth/.hbhhhb/hAeAAeAb/beAbbAeb/bOAAAOb/.sOAAOs',
    )[z//25600%4])
    # Add shoulder plates where a raised arm meets the breast.
    _stamp(c, 4, 7, 'hbs...bh')
    return 'burrowing hulk with mandibles and four eyes'


_STUDIES.update({
    ('grue','multicolor grue'): (
        'rainbow grue with serrated jaws',
        './.C..........T/.DC..H..F..TI/.DDCCCHHHFFET/.DCANAAANAFT/DCHAONOONATTI/CHOOAOAOAOOEE/HFAAYYYAYAAEB/FGAOAOOAOAOEB/.FGBBEEBTTTI/.BE..EE..TT/.BE......TS/.OO......OO'),
    ('grue','tala grue'): (
        'many-hued grue with saw teeth',
        './..H.......N/.CHH.....NZ/.CCHHHFFFBT/DDCAAFFEAAEI/DCCHNAFANETT/DCHOAOAOAOET/CHNOAAYYAAOE/.HFONOAOONBE/..FGBEEBTTS/..GB....TS/..O......O'),
    ('jabberwock','baby gryphon'): (
        'gryphon chick with pinfeathers',
        '././..ZOO....ON/.NOAOh..ZO/XXOOOb.ZOOP/.KZObhOPP/.hOOhbbbs..h/..bhbbbbbhs/..hhbs.bs/.XX...OO'),
    ('jabberwock','gryphon'): (
        'gryphon with hooked beak',
        '..........ON/..NZN....NOP/.NOAOQ..ZOPN/XXXNOQ.NOPNX/K..ZOZ.OOQK/.hOOOhOOQ/..hhhbPOhb..ht/..bhhbbhbbb..b/..shhbbbbbs..b/..Xh.ssbbsshs/..KX..bb..s/.XX...bh..b/......OO..OO'),
    ('dragon','manticore'): (
        'golden mane and scorpion sting',
        './.........YDD/..XHHX..Y..DC/.XKKKKX..C..D/XKAeAeKX....Y/XKLOOLKKhh.b/.KOOOOKhbbb/.hKKKKhbhbbs/..hhbsbbbbbs/..bs.bs.hs.b/.hb..s..b..s/.OO....Os..O'),
    ('dragon','porter manticore'): (
        'laden manticore with barbed tail',
        './..ht....O..DY/.hhhb..JJJ...D/hKAebhJXLJ..C/OKObbhJJJJ.hb/.OOOhhbhbbbs/..bbbhbhbbs/..shsbsbhbb/..bb..hsssb/..sb...s.bs/.OO...O..OO'),
    ('dragon','klieau manticore'): (
        'bat-winged manticore',
        '.......hhht/..hh...hb.b/.hbbh.hb.bs/hhKHXhbbs.s/hKAeKhbs...YC/OOLOKbhbb...D/.OOObbbbbbh.D/..bhbmbbbbsb/..bbbbbbsb.s/.hb..bs..sb/.bs..b...bs/Os..Os..OOs'),
    ('dragon','yellow manticore'): (
        'sun mane with arched sting',
        './..XHXX...KDD/.XKKKXX.....Y/.KAeAeK....D.C/hKLOOLKh...Y/bKOOOOhhhbbs/.bKKKhbbbbb/..bbhhmhhbbs/..hbsbbsbss/..bs..bs..s/.hb...hs..b/OO....Os..O'),
    ('dragon','dnd triceratops'): (
        'three ivory horns and a flared frill',
        '././.....thb/..O.hhhhs/..Ohhhbhh.hhh/.OOhbhbbbhbbbs/OhheAbbhbhbbbs/hhbbbbsbbbbbbs/OObbsbsbbsbbs/..bs.bb.b.bs/..hs.s..b.bs/.OO....OO.OO'),
    ('dragon','dnd tyrannosaurus'): (
        'walking tyrant with tiny arms',
        './.hhhhh/htheAbbs/hbbbbhbs/OAOAOAOb/.OAAOObs/..sssbmhs/...hhhmhbs/O.O..mbbbbs..h/.....hbmbbshhb/.....sbsbbbbs/.....b...bs/....hs...s/...OO...OO'),
    ('naga','hydra-snake'): (
        'triple hood with interlaced coils',
        '..../.....hhh/....hAeAb/.th.hbObb.hh/heAb..bs.hAeb/bOOb..bs..OOb/..hs..bs..bs/..bbb.hb.shs/....bbhbbbs/...hhmmbbs..h/..hhmmbbs.hbs/.hmhhbbbhhbs/hhbhmbbssbs/.ssbbhhhbs'),
    ('naga','petty hydra-snake'): (
        'twin hood and tail curl',
        '././..hh....hhh/.hAeAb.heAb/.bOOOb.bOOb/...bhs..bs/...sbh.hb/....bbbbs/..h.mmbbs..h/.hbmmhhhbs.b/.sbbbbs.hhs/..sbbbbs'),
    ('angel','snake angel'): (
        'serpent with halo and pearl wings',
        '.....XHHX/....H....H/...N.XHHX..N/N.PZ.hhbh.ZP.N/ZNZ.heAbb..ZNZ/.ZNbhOObs.hNZ/.PP..YYbs.PP/......hms/..h...hmb/..bh..hmbs/..sbhmmbbs/....sbhbs/......hb/.....hb'),
})


def _drawing(c, family, n, z, size):
    plate = _STUDIES.get((family,n))
    if plate:
        _stamp(c, 1, 1, plate[1])
        return plate[0]
    if family == 'dragon' and n.endswith('hydra'):
        return _hydra(c, n, z)
    if family == 'yeti':
        if re.search(r'\b(owl ?bear|owbear)\b', n) and not re.search(r'\b(shaman|flying|baby|clock)\b', n):
            return _owlbear(c, n, z)
        if re.search(r'\b(bear( cub| younges)?)$', n):
            return _bear(c, n, z, size)
        if n.endswith('donkey'):
            return _donkey(c, n, z)
    if family == 'zombie' and (n == 'zombie dragon' or re.fullmatch(r'(?:grunt |weaum )?dragon zombie|dead-eyes .* dragon', n)):
        return _dead_drake(c, n, z)
    if family == 'angel':
        if n.endswith('couatl'):
            return _couatl(c, n, z)
        if n.endswith(('kirin','ki-rin')):
            return _kirin(c, n, z)
    if family == 'jabberwock' and re.search(r'\bjabberwock$', n) and size>=3:
        return _jabberwock(c, n, z)
    if family == 'imp' and re.search(r'\bimp$', n):
        if not re.search(r'\b(cocoon|larva|weapon|fighter|arena)\b', n):
            return _imp(c, n, z)
    if family == 'umber' and n.endswith(' hulk') and size>=3:
        if not re.search(r'\b(visor|mine|special|bramble|flying|player|dice|king|space|party|snore|sleeping|slumber|thorned|incredible)\b', n):
            return _hulk(c, n, z)
    if family == 'dragon' and n in ('bone dragon','skeletal dragon','zombified drake'):
        return _dead_drake(c, n, z)
    if family == 'dragon' and (n == 'spiral wyvern' or re.search(r'\b(rainbow|multi-hued|multicolor)\b', n)):
        return _prism(c, n, z)
    if family == 'naga' and n in ('multi-hued naga','multi-hued naga hatchling'):
        return _rainbow_naga(c, n)
    if family == 'dragon' and re.search(r'\b(dragon|dragom|drake|wyvern|pseudodragon|psuedodragon)s?$',n):
        if not re.search(r'\b(head|headed|humanlike|eyes|skeletal|mechanical|bone|undead|chinese|japanese|sea)\b',n):
            return _dragon(c, n, z, size)
    if family == 'naga' and re.search(r'\b(?:mini)?naga(?: hatchling)?$',n):
        if not re.search(r'\b(humanlike|headed|soldier|man|lady|ninja)\b',n):
            return _naga(c, n, z)
    if family == 'grue' and re.search(r'\bgrue$',n):
        return _grue(c, n, z)
    if family == 'lich' and re.search(r'\blich$',n):
        if not re.search(r'\b(archer|bow|gun|sword|warrior|knight|reaper|hand|star|flying|worm|winged|headless)\b',n):
            return _lich(c, n, z)
    if family == 'demon' and re.search(r'\b(devil|demon|pit fiend)$',n):
        if not re.search(r'\b(woman|winged|flying|bearded|spined|barbed|water|bone|snake|girl|horse|sword|spear|fish|animal|bat|larva|fire|ice|dog|cat|headless|car|bird|wing|wingly|spider|centaur|armed|headed)\b', n):
            return _fiend(c, n, z)
    if family == 'angel' and re.search(r'\b(angel|archon|deva|seraph|planetar)$', n):
        if not re.search(r'\b(headless|fallen|wingless|sword|spear|bow|fishing|weeping|dark|rod|blind)\b',n):
            return _celestial(c, n, z)
    return None


def _ramp(n, raw):
    words = re.findall('[a-z]+',n)
    named = next((_INK[t] for t in words if t in _INK),None)
    ink = named or raw
    s,b,h,t = _RAMPS[ink]
    e = 'H' if ink in 'ARDEJKSYIVFT' else 'D'
    magic = next((_GEMS[t] for t in words if t in _GEMS),
                 'DCH' if ink in 'BPVZE' else 'VBW')
    # The natural yellow of the throat and the light edge of a scale
    # are distinct even for monsters with a yellow local color.
    m = 'X' if ink in 'NQOPWZ' else 'O'
    d = 'K' if m == 'X' else 'Q'
    return dict(s=s,b=b,h=h,t=t,e=e,m=m,d=d,a=magic[1])


def _stitch(q, p, raw):
    """Retain the source inks, including named colors and changing hues.

    Only use nonstructural marks. In particular never overwrite sockets,
    teeth, raised white edges, shadows or the only pixel of another ink.
    """
    have = Counter(q)
    if raw == "A":
        raw = "AQ"  # Black figures use a gray reflected edge in the field guide.
    missing = [i for i in dict.fromkeys(raw+p) if i not in have and i != 'M']
    if not missing:
        return
    # Select a short chain of contiguous facets inside the form, close to
    # the shoulder. The full spectrum of a multihued creature wraps around
    # this curve rather than scattering as isolated dots throughout the head.
    by_band = sorted((i for i,k in enumerate(q) if k not in 'AM'),
                     key=lambda i: (abs(i//16-9+((i%16)-7)*.45)+abs(i%16-7)*.35,
                                    i))
    for i in by_band:
        if not missing:
            return
        k=q[i]
        if have[k] < 2:
            continue
        have[k]-=1
        q[i]=missing.pop(0)
    if missing:
        raise ValueError('Insufficient pigment space on the plate')


_LIGHT = {
    'A':'R','B':'Z','C':'H','D':'C','E':'B','F':'W','G':'H','H':'N',
    'I':'U','J':'X','K':'X','L':'O','N':'N','O':'N','P':'Z','Q':'O',
    'R':'P','S':'T','T':'U','U':'N','V':'W','W':'Z','X':'H','Y':'D','Z':'N',
}
_DARK = {
    'A':'A','B':'V','C':'K','D':'Y','E':'S','F':'V','G':'F','H':'X',
    'I':'T','J':'R','K':'J','L':'K','N':'P','O':'Q','P':'R','Q':'R',
    'R':'R','S':'R','T':'S','U':'T','V':'R','W':'V','X':'K','Y':'Y','Z':'P',
}
_RIM = {
    'A':'P','B':'V','C':'K','D':'Y','E':'P','F':'V','G':'F','H':'K',
    'I':'S','J':'R','K':'R','L':'J','N':'P','O':'Q','P':'R','Q':'R',
    'R':'P','S':'R','T':'S','U':'S','V':'P','W':'V','X':'K','Y':'R','Z':'P',
}


def _carve(p, family, raw):
    """Re-ink the unique pose without destroying an off-type silhouette.

    Separate grouped planes from eyes and weapon marks. A single cold rim
    catches the upper, lit edges. Keep dark occlusion below overhangs and
    between the limbs. Spectral material takes reflected light from below.
    """
    q=list(p)
    spectral=family in ('ghost','wraith')
    for i,k in enumerate(p):
        if k=='M':
            continue
        x=i%16
        l=p[i-1] if x else 'M'
        u=p[i-16] if i>=16 else 'M'
        r=p[i+1] if x<15 else 'M'
        d=p[i+16] if i<240 else 'M'
        if k=='A':
            if (u=='M' and d not in 'MA' and (l=='A' or r=='A')) or (
                l=='M' and r not in 'MA' and (u=='A' or d=='A')):
                inner=d if u=='M' and d not in 'MA' else r
                q[i]=_RIM[inner]
            elif spectral and d=='M' and u not in 'MA':
                q[i]=_RIM[u]
            continue
        if k not in (l,u,r,d):
            continue
        if u in 'MA' and l in 'MA' and (d==k or r==k):
            q[i]=_LIGHT[k]
        elif r in 'MA' and d in 'MA' and l==k and u==k:
            q[i]=_DARK[k]
        elif u in 'AM' and r==k and d==k and k in 'AJRVSEY':
            q[i]=_LIGHT[k]
        elif r in 'AM' and u==k and l==k and k in 'NOGHWZ':
            q[i]=_DARK[k]
        elif spectral and d in 'MA' and l==k:
            q[i]=_LIGHT[k]
    _stitch(q,p,raw)
    if q==list(p):
        # A slender pose has no broad planes. Light a single left-facing
        # contour on the actual drawing without disturbing a one-pixel eye.
        counts = Counter(p)
        for i,k in enumerate(p):
            if k != 'M' and counts[k]>1 and (
                not i%16 or p[i-1]=='M' or i<16 or p[i-16]=='M'
            ):
                q[i]=_LIGHT[k] if k!='N' else 'Z'
                break
    return ''.join(q)


def fallback(family, name, p, stats):
    return _carve(p, family, ANSI[int(stats[1])]), family+' · cut light and cast shadow'


def paint(family, name, p, stats, trial=0):
    if family not in FAMILIES or len(p)!=256:
        return None
    n=name.casefold()
    raw=ANSI[int(stats[1])]
    c=Canvas()
    # Select articulated poses using the previous drawing itself. A roster
    # reordering does not affect a pose; homologous species may be distinct.
    if trial and (family,n) in _STUDIES:
        return fallback(family,name,p,stats)
    z=crc32(p.encode('ascii')) + trial*2654435761
    design=_drawing(c,family,n,z,int(stats[0]))
    if design:
        colors=_ramp(n,raw)
        c.p=[colors.get(k,k) for k in c.p]
        c.outline('A')
        _stitch(c.p,p,raw)
        return c.tile(),design
    return fallback(family,name,p,stats)
