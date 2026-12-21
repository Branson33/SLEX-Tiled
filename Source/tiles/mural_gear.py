"""Carved 16 × 16 equipment, goods and provisions.

Dots in the drawings are transparent. Lowercase inks are relative to the
named material, rivets and jewel. Each stanza is one sprite or part of one.
A repeated form can change its mounts, clasps, cuffs, facets and inlays.
No table order, native object numbers, or undiscovered properties are used.
"""
import re
from hashlib import sha256
from pigment import color_words
from terrain import Canvas

FAMILIES = set('weapon armor ball chain tool rock venom food coin illobj'.split())

# highlight, shade, reflected light. The darkest black pieces use a
# charcoal field to leave real black for negative spaces and the keyline.
_RAMPS = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ',
    'QAP ZEP LYK LYC BSZ GVW HFW NXO USU KRX LJO OJK RRR NOZ NQP '
    'ZRQ ORP PAQ TRT ZSI NIY WRF ZVB HKL DSU NPB'.split()))

# Heraldic devices for shield faces, clasp brooches, folded hems and badges.
_DEVICE = {
    'flame': '..e./.ee./.ehe/eNhe/.ee.',
    'frost': 't..t/.tt./teet/.tt./t..t',
    'sun': 'e...e/.ttt/.tNt/.ttt/e...e',
    'moon': '..tt/.tt/tN/.tt/..tt',
    'skull': '.ttt/tNtNt/tdtdt/.ttt/.t.t',
    'leaf': '...e/.eeh/eehe/ehe/t',
    'tear': '..e/.ehe/eNhee/ehhee/.eee',
    'heart': '.e.e/eNehe/eeeee/.eee/..e',
    'thunder': '..et/.et./teet/..e./.e..',
    'crown': 't.t.t/tetNt/.ttt/.ded/.ttt',
    'wing': 'ht..t/.ttt/ttett/.ttt/..t',
    'gem': '.ttt/tNhet/.tet/..t',
    'star': '..t/.tet/teNet/.tet/..t',
    'mark': 'teet/t..t/.tt/..t/.t',
    'spiral': '.ttt/t..t/t.et/.tt./...t',
    'link': 'ttt/t.t/.ttt/.t.t/.ttt',
    'shield': 'ttttt/tetet/teNet/.tet/..t',
    'hourglass': 'ttttt/.tet/..t/.tet/ttttt',
    'eye': '.ttt/thdht/.ttt',
    'mirror': '.ttt/tNhet/tehet/.ttt/..t',
    'mask': 't...t/ththt/t.t.t/.tet',
    'quill': '...ht/..hht/.htt/.tt/t',
    'coin': '.ttt/teett/tNtNt/tteet/.ttt',
    'arrow': '..ttt/...tt/..t.t/.t/t',
    'mountain': '..t/.t.t/t.t.t/ttttt',
    'dragon': 'e...e/tt.tt/tthtt/.dtd/.t.t',
    'cross': '..t/..t/ttNtt/..t/..t',
    'lotus': '..e/t.e.t/teNet/.ttt',
    'eagle': 't..tt/ttte./.ttt/..t/.t.t',
    'rook': 't.t.t/ttttt/.tet/.tet/ttttt',
    'hammer': '.ttt/ttttt/..e/..t/..t',
    'anchor': '..e/.ttt/t.t.t/.ttt/..t',
    'sword': '..t/..t/..t/tte tt/..e'.replace(' ', ''),
    'bow': 'tt..t/.ttt/..e/.ttt/t..tt',
    'wind': '.tte/.t.t/..t/tet/tt',
    'ox': 't...t/.ttt/.ded/..t',
    'web': 't.t.t/.tet/teNet/.tet/t.t.t',
    'swan': '.ttt/t..t/..t/tttt/.tt',
    'claw': '.t.t./t.t.t/.t.t./.tet/..t',
    'clock': '.ttt/t.t.t/t.ttt/t...t/.ttt',
    'bird': '.ehe/te et/.ee/.ee/.t.t'.replace(' ', ''),
}
_CHOICE = tuple(_DEVICE)
_SIGNS = (
    ('dragon', r'dragon|wyrm|drake'), ('flame', r'fire|flam|infernal|volcan|burn|molten|hell|hot '),
    ('frost', r'ice\b|frost|winter|snow|freez'), ('moon', r'moon|luna|night'),
    ('skull', r'death|dead|necrom|skull|gothic|grim|doom|vampir|bone'),
    ('cross', r'holy|angel|sacred|nurse|healer|priest|paladin'),
    ('leaf', r'leaf|elven|nature|woodland|greenery'), ('heart', r'lov|heart|bride|bridal'),
    ('ox', r'bull|horned|viking'), ('clock', r'time|clock'), ('eye', r'ey[e]|vision'),
    ('lotus', r'flower|floral|hawaii|rose|lily|cherry|sakura'), ('web', r'spider|web'),
    ('star', r'star|glitte|celestial|shimmer|cosmic'), ('eagle', r'eagle|falcon'),
    ('crown', r'crown|princess|royal|queen|king\b'), ('wing', r'wing|feather|fly'),
    ('thunder', r'tesla|storm|lightning|electric|thunder|speed'), ('sun', r'sun|solar|radiant'),
    ('tear', r'water|sea\b|aqua|rain\b'), ('gem', r'gem|crystal|jewel|diamond'),
    ('spiral', r'magic|rune|enchanted|arcane|wizard|mage|mystic'),
)
# Bezel details used on narrow pieces that cannot fit a full device.
_CLASPS = ('.t./tNt/.t.', 'ttt/ted/ttt', 'tt./tNe/.ed',
           '.et/te./t..', 't.t/.e./t.t', '.t./ttt/ddt', 't.t/tet/.e.',
           'ttt/t.t/tet', 'tet/.N./.e.', 'tt./.te/te.', '.ee/te./.e.',
           't../.et/t..', 'ttt/ddd/.t.', 't../ttt/..t', 't.t/.N./.t.',
           'tet/.t./dtd')
# Blades and shafts point north-east. The grip on the south-west diagonal
# has a dark interruption for the hand, a wrapped section and a pommel.
_BLADES = {
    'Sword': '........gh/.......ghb/......ghbs/.....hbbbs/....hbbbs/...hbbbs/..hbbbs/.hbbbs/hbbbs',
    'Broadsword': '........gh/......ghhb/.....ghbbs/....ghbbss/...ghbbssd/..ghbbssd/.ghbbssd/ghbbssd/hbbssd/bbssd',
    'Dagger': '.....gh/....ghb/...ghbs/..hhbsd/.hhbsd/hhbsd/hbsd',
    'Rapier': '.........g/........hs/.......hs/......hs/.....hb/....hb/...hs/..hs/.hs/hs',
    'Crescent sword': '.........g/.........h/........gh/.......ghb/.....ghhbs/...ghhbbss/..hhbbssd/.hhbssd/hhbsd/hbsd',
    'Chipped blade': '....g.h/...ghbs/..hhbsd/.hhbsd/hhbsd/hbsd',
    'Forked edge': '.......g.g/......hshs/.....hsbs/....hsbs/...hsbs/..hhbs/.hhbs/hhbs/hbs',
    'Saw': '.......g/.....h.gh/....ghhbs/..g.hbbs/.ghhbbs/.hhbbs/ghbbs/hbbs/hbs',
}
_GUARDS = (
    'g../ht./.tt./..tet/...tt/....th/.....g',
    '.tg/.td/.tt./..tNt/...tt/....tt/....gd',
    'g.../.t../.tt./..tet/...tt/...dtt/.....tg',
    '.te/.th/.t../..ttt/....th/....et',
    'h.t/tth/.tt/..te/..dttt/....t/....h',
    'tg/t./.tt/..ttt/...t.t/....ht',
    'ge/.t/.ht/..ttt/...ttt/....d.t/......h',
    'ht/.t/..t/..tet/....t/..gttt/....t',
)
_POMMELS = ('.tt/.ed/td', '.ht/hts/.d', '.h./tet/.t', 'hd./tet/.d',
            '.ht/tbs/ds.', '..t/.N./tdt', 'tht/.bt/..t', '.ht/hbd/.dt')

# Helmets and cuirasses look straight out of the icon. The neck is open
# so the viewer can tell a folded cloak apart from a rigid breastplate.
_BODY = {
 'Breastplate':
   '..httt....ttth/..hgbsddddbbbd/.hgbbhttttbbbs/ghbbhhbbbbssbbd/hbbhhbbbbbbssbs/'
   'ttghhbbbbbbbstt/.dghhbbbbbbssd/..hbbbbsbbbss/..hbbbsdssbbs/..stbbbsbbsts/'
   '..dhtrbbbrtds/..hbttrrrttbs/.ghhbbttttbbss/.tttbbddddbstt/....tbbbsst',
 'Chain mail':
   '..httt....ttth/.hhbbsttttsbss/ghbhbbbbbbbsbbd/hbhbhbhbhbhbbsd/thbbbhbhbhbhbst/'
   'ssbhbhbhbhbhbss/.dhbhbhbhbhbsd/..hbhbhbhbhbs/..hbbhbhbhbss/..hbhbhbhbhbs/'
   '..ttttttttttt/..sssrtttrssd/.hbbbhbhbhbbss/.tbtbtbtbtbtbt',
 'Dragon scale mail':
   'g...t.....t...h/gh..bh...hs..hs/hbh.bhtttsbs.hbs/hhbhhbbbbbsshbs/thbbhbhhbhbhbst/'
   '.tthbshbshbstt/..hshhbshhbss/..sbhbsbhbsbs/..hhbshhbshbs/..hbssbbssbbs/'
   '..tbbbhbbbsst/..dtttttttttd/.hhbtbshbstbbs/.stbhbbbsbbts/..t..tttt..t',
 'Belted robe':
   '....gt....ht/...ghbt..htbs/..ghbbbtthbbss/.ghbbsbhtbtbbss/.hbbssbhtbbbsbs/'
   'ghbbshbhtbbbsbs/hbbbshtbbbbbsss/ttttbtttttttttt/....ttrrttts/...ghbbbtbbss/'
   '...hbbbhtbbss/..ghbsbhtbbbss/..hbbsbhtbbsbs/.ghbbsbhtbbssbs/.tttttttttttttt',
 'Tunic':
   '..httt....ttth/.ghbbhtddthbbbs/ghbbbshhthbbsbs/hhbbbsbbtbbbsss/hbbsbhbbbbbbsss/'
   'tttshhbbbbbbsst/.d.hbbbbbbbs.d/...hbbbbbbbs/...hbbbbbbbs/...hbbbbbbbs/...tbbsbbbst/...stttttttd',
 'Draped cloak':
   '.....ghhhb/....ghbbbsb/...ghbsssbbd/...hbsdAdsbbs/..ghsdAAAdsbs/..hbtbdddbtbsd/'
   '..hbbtttttbbss/.ghbsbbbbsbbssd/.hbbshhbbssbbsd/.hbshhbbbsbbsbs/ghbshhbbbsbbsbs/'
   'hbbshbbbbsbbsbs/hbsshbbbsbbbsbs/hbsshbbbsbbbsbs/ttbbttbbttbbstt/.stt..tt..tttd',
 'Helmet':
   '....ghhhh/..ghhbbtbbh/..hhbbbtbbbs/.ghbbbhthbbbs/.hbbbbbtbbbss/hhbbbbb tbbbbsd/'
   'tttttttttttttt/hbddddttddddbs/hbdAAAssAAAdbs/hbsAAAbsAAAsbs/hbs...bs...sbs/hbs...td...sbs/.ts........bt/.d..........d',
 'Visored helmet':
   '....ghhhh/..ghhbbbbbh/.ghbbbhbbbbb/.hbbbhhhbbbss/hhbbbhbhbbbbss/thhhhttthhhhht/'
   'hdddddddddddds/htAAeeeeeAAAtd/.htddsssssdtb/.ghbbhtssbbbs/..hbsbsbsbss/..hbsbsbsbss/...tbbtbbbt/....tttttt',
 'Kite shield':
   't.....hh.....t/ht..ghbbhs..ht/hgttbbbbbhttbs/hhbbbbbbbbbbbs/hbbbbbbbbbbbbs/hbbbbbbbbbbbbs/'
   'hbbbbbbbbbbbbs/.hbbbbbbbbbbss/.hbbbbbbbbbbss/..hbbbbbbbbss/...hbbbbbbss/....hbbbbss/.....hbbss/......ths/.......s',
 'Tower shield':
   '.ghttttttttth/hhhbbhtbbbbbst/hbbbbhtbbbbbss/hbbbbhtbbbbbss/hbbbbhtbbbbbss/hbbbbhtbbbbbss/'
   'hbbbbhtbbbbbss/hhhhhhttssssss/hbbbbhtbbbbbss/hbbbbhtbbbbbss/hbbbbhtbbbbbss/hbbbbhtbbbbbss/'
   'hbbbbhtbbbbbss/.ttbbhtbbbbst/...tttttttt',
 'Round shield':
   '....ghttth/...hhbbbbbst/.ghhbbbbbbbbt/.hhbbbbbbbbbs/hhbbbbbbbbbbss/hbbbbbbbbbbbbs/hbbbbbbbbbbbbs/'
   'hbbbbbbbbbbbbs/hbbbbbbbbbbbbs/hbbbbbbbbbbbss/.hbbbbbbbbbst/.thbbbbbbbss/..thbbbbbst/....tttttt',
 'Dragonhide shield':
   'e.....hg.....e/ht...hbbh...ht/hhtthbbbbhtths/.hhhbbttbbhhh/.hbbbtbbtbbbs/hhbbtbbbbtbbss/'
   '.hbtbbbbbbtbs/.htbbbbbbbbts/..htbbbbbbts/.hbstbbbbtsbs/.t.bstbbtsb.t/...thsttsbt/.....hbbt/......ht',
 'Loose scales':
   '.....ghhh/....ghhbbs/...ghhbbbss/...hhbbbbbss/..ghbbbsbbss/..hhbbssbbss/.ttttbtbtbttt/'
   '.hgbss..hhbbs/hghbbss.ghbbbss/hhbbbss.hhbbsss/.hbbss..hhbbss/.thbs....hbbst/..ts......hst/...........t',
 'Trousers':
   'httttettth/ghhhhbbbbb/hbbbbbbbbd/hbbsbbbbsd/hbbbsbbsbs/hbbbsbbsbs/hbbss.bbbd/hbbs..bbbd/'
   'hbbs..bbbd/hbbs..bbbd/tttt..tttt',
}
_BODY={k:v.replace(' ','') for k,v in _BODY.items()}

_ACCESS = {
 'Tall boot': 'gttttttt/hbbbbbbs/tthhhhtt/.hbbbbbs/.hbbbsbs/.hbbbsbs/.hbbsbbs/.hbbbsbs/.hbbbshbs/'
   '.hbbbbhhbs/.hbbbbbbhbss/.hbbbbbbbbbst/.tsssstttttttt/.dddd..dddddd',
 'Heeled boot':'gttttttt/hbbbbbbs/tthhhhtt/.hbbbbbs/.hbbbsbs/.hbbbsbs/.hbbsbbs/.hbbbsbs/.hbbbshbs/'
   '.hbbbbhhbs/.httssbbhhss/.st..stbbbbst/.dt....sttttt/.dt......dddd',
 'Low shoe': 'ghh....hb/hbbsssshbs/hbbbbbbsbbs/hbbbbbbshbss/hbbbbbbbbhhbb/httbbbbbbbbbst/'
   'tssstttttttttt/dddd..ddddddd',
 'Sneaker': 'gth.....hg/htbhbbbhhbs/hbbshbbsbsb/hhbbttbhbsbs/hhtbbttbbhhbb/thbbbbbttbbbst/'
   'hhhhhhhhhhhhh/tttttttttttttt/dssddssddssdd',
 'High heel': 'g........h/hh.......ts/hbh.....tbs/hbbh...thbs/htbshttbbhbb/.st.stbbbbbst/'
   '.dt..sttttttt/.dt....dddddd/.dt',
 'Sandal': 'ghttht/hbbbst/.hs..hb/.hb...hb..th/.hb....hbhtbs/.hb...thb..hb/ghhhhhhhhhhhbs/hbbbbbbbbbbbbs/tttttttttttttt',
 'Strap heel': 'ghhhht/hbbsst/.hs..hb/.hb...hb/hhb....hb..ht/hbbh....hbhts/htbbh...th.bs/.t.ssbhht.hbb/.t...shbbbbbbs/.t.....ttttttt/.s',
 'Wooden geta': '.....ghh/....hh.bs/...hh...bs/..hh.....bs/.hh.......bs/ghhhhhhhhhhhhs/hbbbbbbbbbbbbs/ssssssssssssss/..hbs....hbs/..hbs....hbs/..sss....sss',
 'Footwear': 'gttttht/hbbbbbs/.hbbbbt/.hbbhbt/.hbbbst/.hbbsbbs/.hbbbhhbs/.hbbbbbthbs/.hbbbbbbhhbs/.hbbbbbbbbbbss/.ttttttttttttt/.ddd..ddddddd',
 # One open palm per side. Separate fingers and a projecting thumb stay
 # legible even when the material and the wrist setting share a hue.
 'Gloves': '..g.h/h.h.h/h.h.b/hbhsb/hbbbs.h/hbbbsgh/hbbbbbs/hbbbbs/.hbbs/.tttt/ghbbbs/httttt',
 'Gauntlets': '..g.h/g.h.h/h.h.h/hshsb/ththt.g/hbbbsth/htbbbbs/hhbbbs/.shbs/.tttt/.hbbs/ghhhbs/hbbbbt/tttttt',
 'Mittens': '.ghh/ghhbb/hbbbs/hbbbs/hbbbs.g/hbbbshb/hbbbbbs/.hbbbs/.hbbs/.tttt/ghbbbs/tttttt',
 'Boxing glove': '.ghhh/ghhhbb/hhbbbs/hbbbbs/hbbbstg/hbssthb/.htbbbs/.shhbs/..sss/.ttttt/.hbbbs/.ttttt',
 'Bracers': 'ghtttt/hbbbst/htbbbt/hbbbst/hbbbst/hbbbst/htbbbt/hbbbst/tttttt',
 'Crown': 'e.....e.....e/hh..ethi..hh/hhh.htttt.hhs/.hhtbbbbbths/.thhbbbbbht/.htttttttth/.hdbbbbbbds/.tttttttttt',
 'Hat': '...ghhhbb/...hbbbbbs/..ghbbhbbs/..hbbbsbbs/..tttttttt/.ghbbbbbbss/ghbbbbbbbbbs/.stttttttts',
 'Conical hat': '.........ghht/.......ghhbst/......ghbss.t/.....ghbbs/.....hbbbs/....ghbbbbs/....hbbbbbs/...ghbbbbbbs/'
   '...hbbbbbbbs/..ghbbbbbbbbd/..tttttttttt/..hbbssssbbbs/.ghhbbbbbbbbs/hbbbbbssssbbbs/.tttttttttttt',
 'Foil cap': '......N/.....NZP/.....NZPP/....NZbZP/....ZPbNP/...NZbNZbP/...ZPbZbbP/..NZbNZbPZP/..ZPbZPbPNP/'
   '.NZbNZPbPNZP/.ZPbZbPbNZbP/NNbNZbPbNZbPP/ZPbZbPbPNZPPZP/.PZbPbPNZPPQP',
 'Winged mantle': '...ghh/..ghhb/.ghhbs/hhhbbs/hhbbbs/hbbbbb/hbbbbss/hbbbsbs/hbbssbs/hbsbss/h.bssb/..ss.s/..s',
 'Headband': '.ghh....ghh/ghbhb..hbhbs/hhbbbs.hbbss/.tbbtthbbbs/..stttttss/.gh....hbs/.t......t',
 'Long ears': '.gh.....gh/hUUb...hUUb/hLUb...hLUb/.hUb...hUb/.hUb...hUb/..ht...ht/..hbbbbbss/.ghbbbbbbs/.ttttttttt',
 'Visor': '.ghttttttttth/gttbbhhhbbbstt/htdeeeedeeeedt/htdZeeedZeeddt/.tddddd dddddt/..ttt..ttttt',
 'Bodice': 'ht.......ht/hbht...thbt/hbbht.thbbt/hbbbhtbbbbt/.httttttth/.hbshtsbbs/.hbshtsbbs/hhbshtsbbsb/ttttttttttt',
 'Mushroom': '....ttth/...hhbbbs/..hheebbbt/.ghhbbbbbbt/hhbbbbeebbs/ttttttttttt/...hbbbs/...hbbbs/...ttttt',
}

_HEAD = { # offset, followed by the head of a shafted item
 'Lance': (8,1,'....ghh/...ghbs/..ghbbs/.ghbbss/ghhbss/hbbss/tsst/.td'),
 'Halberd': (5,0,'........hg/..g....hbs/..hg..hbs/.ghhbtht/ghhbbtbt/hhbbsttbs/hbss...hbs/hs......hs/s.......s'),
 'Flared axe': (3,1,'..g.....h/.ghhbb.tht/ghhbbbstth/hhbbbstt.bs/hbbbstt..ss/hbsbs/hs.s/s'),
 'Crescent pole axe': (3,0,'..g.......t/.ghh.....tt/ghhbb...tt/hhbbhh.tt./hbbbbbttt/hbbbssttb/hsbbss..bbt/s..ss...hbbt/........sbst/.........ss'),
 'Twin axe': (2,1,'...g/..ghh/.ghhbbs..th/ghhbbbstthh/hhbbbsttbhbs/hbbssttbbhhs/hss..sbbbhhs/s.....ssbhhs/........sshs/..........s'),
 'Pick': (3,1,'ghhhhb/.sshhhbbs/....hhthbs/.....stthhs/......ss.hh/..........hb/...........s/...........s'),
 'Broad mallet': (4,1,'..ghh/.ghhht/ghhbbst/hhbbsttb/tbbssttbh/.tsshthbbt/..t..hbbstt/.....hbbst/......tst'),
 'Knobbed mace': (6,1,'...ht/...ghhbt/.ghhbbhbs/tghbbthsbt/htbbthsbbd/.hbtssbbs/..ttsbbt/....ts'),
 'Morning star': (5,0,'.....g/.....h...h/.h..ghh.h/..tghhbbt/..hghbbbst/ghhbbbbsbbh/.hbsbbbss/.stsbsssst/.....s...s/.....s'),
 'Tapered club': (4,1,'......hhb/.....ghhbs/....ghhbbbs/...hhbbbsss/..hhbbsssd/.hbbsssd/hbbssd/hbsst/hss'),
 'Fork': (6,0,'....h...g/...hb..gh/..hb..ghs/.hb..hbs.h/hb..hbs.h/ht.hbs.h/.ttbs.h/..tsth/...tt'),
 'Staff': (8,1,'..ghh/.hbeeb/hbNeeeb/hbeeeeb/.tbbbt/.httth/tst'),
 'Pike': (9,0,'....gh/...ghs/..ghbs/.ghbs/hhbs/hbs/tst'),
 'Crescent hook': (1,1,'g............h/hggg........gh/.hhhhhhhhhghht/..ssbbbbbhttbs/.....ssstt.ss/.......ht'),
 'Arrow': (8,1,'....ghh/..ghhbs/ghhbbbs/.stbbs/..t.ss/....s'),
 'Dart': (9,1,'....gh/...ghb/..hbb/..bs/.ts'),
 'Brush': (6,1,'...g..gh/..gh.hhb/.ghbhhbs/hhbshbbs/hbbhbbss/tbbbsss/.tttss/..stt'),
 'Broad paddle': (7,1,'...ghhb/..ghbbbs/.ghbbsss/ghbbssbs/hbbssbbd/hbbbbss/stbbss/.ttss'),
 'Mesh paddle': (6,1,'..ghhhbs/.hbsbshbs/ghsbsbsbs/hbsbsbsbs/hsbsbsbss/hbsbsbsbs/htbsbsbs/.tbbhhs/..tts'),
 'Slender stick': (9,1,'...gh/..hhb/.hbs/hbs'),
 'Tapered stake': (8,1,'....gh/...ghb/..ghbs/.ghbbs/hhbbss/hbbss/hbss'),
}
_FIXED = {
 'Bow': 'h/htb/h.hbb/O..hbs/O...hbs/O....hbs/O.....hts/O.....tbt/O.....tbt/O.....hts/O....hbs/O...hbs/O..hbs/h.hbb/htb/h',
 'Crossbow': '..h/..htb/..h.hbb/..O...hbs/..O....hbs/..O.....hts/..O......hbs/ghhhhtttttttth/htbbbtbssbbttbs/sttttbs..hbs/..O.....hts/..O....hbs/..O...hbs/..h.hbb/..htb/..h',
 'Linked weight': '.....ghtth/....gt...th/...ghh....h/...tt....ht/..hbs....th/..hbs...ghhb/.hbs...ghhbbs/.hbs..ghhbbbss/.hbs..hbbbbsss/hbs...hbbbbbss/hbs....bbbhss/ts......sss/ht/td',
 'Coil': '.....ghhhbs/...ghh....bs/..gh.......bs/.gh.........bs/.hb...hhh...bs/hb...hb..b...s/hb..hb...b...s/hb..hb..ss..bs/.hb..b.....bs/.hb...bbbbb/..hb......../...hbbbbs/..ht..sstttbb/.ht.........ss/th',
 'Interlocked links': '.........ghhhs/........gh..bs/.......gh...bs/......gh....bs/......hb...bs/......hb..bs/..ghhshh.bs/.gh...ghbs/gh...gh/hs..gh.s/hs....bs/hs...bs/hbs.bs/.ssss',
 'Tasselled lash': 'hg....h.....g/.hh...bh...gh/..hh..sb...hs/..sb...b..hbs/...bb..b..hb/....hb.b.hb/.....bbbhb/.....httb/....httt/...hbs/..hbs/.hbs/hts/tt',
 'Jointed rods': '...ght.htt/..ht.tlt.td/.ht......ht/ghb......ghb/hbt......hbt/hbs......hbs/hbs......hbs/hbs......hbs/hbs......hbs/hbs......hbs/hbs......hbs/htt......htt/tbs......tbs/ttt......ttt',
 'Sling': 'th........ht/tb........bs/.hb......hs/.hb......hs/..hb....hs/..hb.ht.hs/...hbQQbs/...hbQRbs/..hbbttbbs/..stbbbssd/...stttsd',
 'Star': '.......g/......gh/.....ghbs/.....ghbs/g...ghbbs/ghhhbttthhhbs/.hhbhtMthbbs/..ssbtttbbs/....hbbbs/....hb.bb/..hhbs.sbs/..hs....bb/..s.......s',
 'Cartridge emblem': '..ht.....ht/.hhbs...hhbs/.hbbs...hbbs/.tttt...tttt/hhhbbs.hhhbbs/hhbbbs.hhbbbs/hhbbbs.hhbbbs/hhbbbs.hhbbbs/hhbbbs.hhbbbs/htttbs.htttbs/hdddds.hdddds/tttttt.tttttt',
 'Spherical pickup': '....thtt/....td..t/...ttttt/.ghhhbbbs/ghhbbtbbbs/hhbbbtbbbs/hbttttttbs/hbbbbtbbbs/.hbbbtbbs/..hbbtbs/...ssss',
 'Wheel': '....ghhhh/..ghhbbbbbbs/.ghbs.b..hsb/ghb.s.b.hs.bs/hb...sbh...bs/hh....th...bs/hbbbbtNtbbbbs/hb...htt...bs/hb..hs.bh..bs/.bbhs..b.hbs/.hbb...b..bs/..shbbbbbbs/....sssss',
 'Fantasy longarm': '.....gtttt/.....stttd/....ghhhhhhttt/....hbbbbbbsbst/ghhhbbbbttttttt/hbbsttssbbbbs.d/hss.bsts..ss/bs..bs.hb/s..hs...bs/...td...ss',
 'Fantasy sidearm': '..h....gtt/.ghtttthhhht/ghbbbbbbbttth/hbbbbtttttttt/hbbsst.b..sd/.hbss..t../.hbs.ttt./hbbd/hbs/sts',
 'Claw set':'....g...g...g/...h...h...h/..hb..hb..hb/.hb..hb..hb/.hb..hb..hb/ghbbhhbbhhbbt/hbbbhbbbhbbbs/hbsbbsbbsbbbs/httthttthttts/.bbbbbbbbbbs/.ttttttttttt',
 'Knuckle guard':'..ghhhhtthhb/.hhbthbbhbbbt/hhbbsbbsbbbsbt/ht..t..t..t..t/ht..t..t..t..t/.tttttttttttt/.bs........bt/..bs......bt/...tttttttt',
 'Orb':'.....htt/....ht..t/....ttttt/...hhhbbbbs/..ghhhbbbbbs/.gghhbbbbbbss/hghhbbbbbbbbs/hhhbbbbbbbbbss/hbbbbbbbbbbbss/hbbbbbbbbbbsss/hbbbbbbbbbsshs/.hbbbbbbbsshs/.sbbbbbssshs/..ssbbsssss/....sssss',
 'glow blade': '...........gh/..........ghb/.........ghbs/........ghbs/.......ghbs/......ghbs/.....ghbs/....ghbs/...ghtt/..thth/.thbs/hts/ts',
 'long beam': '...........gh/..........ghb/.........ghbs/........ghbs/.......ghbs/......ghbs/.....ghbs/....ghbs/...ghtt/..thth/.thbs/hts/ts',
 'double glow blade': '............gh/...........ghb/..........ghbs/.........ghbs/........ghbs/.......ghts/......ttht/.....thbt/....httt/...ghbs/..ghbs/.ghbs/ghbs/hbs',
 'double beam': '............gh/...........ghb/..........ghbs/.........ghbs/........ghbs/.......ghts/......ttht/.....thbt/....httt/...ghbs/..ghbs/.ghbs/ghbs/hbs',
 'glass orb': '....ZZZZ/..ZNNZZZPP/.ZNNZBBBBBP/ZNZZBBZBBPBP/ZNZBBBBBBBPP/ZZBBBBBBBPBP/ZBBBPBBBPZPP/PBBBBBBZPZPP/.PBBBBBPZPP/..PPBBBBPP/....PPPP/...tttttt/..tbsssstt/.tttttttttt',
 'leash':'ghhhh/ht..bs/ht..bs/.tthb/...ts..ghhhb/...th.gh.ghbs/....tgh.hb.bs/....t..gh..bs/......gh...bs/.....hbbhhbbt/.....sbbtttt/......ht/......t',

 'torch': '......X/.....XH/...X.HHC/..XHXHHC.X/..CHNHCHXC/.CXHNNNHHC/..CHNNNHCC/...CCCCCC/...htttth/...hbbbs/....hbs/....hbs/....hbs/....ts',
 'blindfold': 'hh.......gh/htb....ghts/.htb..ghts/ghhhhtttbbbstt/hhhhbbbbbbsbbs/htbbbbbbbbbsbs/htbbbbbbbbbsbs/.sttttttttttt/.sbbt....bs/hbbt.....bbss/hst.......bss',
 'looking glass':'......gghhh/.....gZZZBBt/....gZZZBBBPt/....tZBBBBPPt/....tBBZPBPPt/....tBBPPPPRt/.....tBPPPRt/....ghttttt/....ht/..ght/.ght/ght/ht',
 'lemon':'..........X/.....XHHHHX/...XHHHNNXH/.XHNNHHHHHX/XHNHXHHHHXX/HHHHHHXHHXX/HHXHHHHHXX/HXHHHXXXX/XHXXXXX/KK',
 'cherry':'.....FGGFGG/.....GF.F/....FF...F/....F.....F/..LFDD....F/.DLLDDY..DDD/DDLDDDY.DLLDY/DDDDDDY.DLDDY/YDDDYY.DDDDDY/.YYYY..YDDDYY/........YYYY',
 'orange':'......FFFFG/...GG.FGFF/...FFJFF/..LLCCCCCK/.CLLCCCCCCK/CLLCCCCCCCKK/CLCCCCCCCCCK/CCCCCCCCCCKK/CCCCCCCCKCKK/KCCCKCCKCKK/.KCCKCCKKK/..KKKKKK',
 'banana':'...........J/..........HX/..........ON/.........NNX/.........NHX/.......HNHXX/.....HNNHXX/J..XHHHHHXX/HHHHHHHHXX/.HHHHHXXX/..XXXXX',
 'tin':'..PQQQQQQP/.PZZNNZZZZP/PBNOPPRRZZQQ/PRPPPPPPPRQP/PRZZPPPPZPRP/PNNNNOOOOPRP/PZQQQQQQQPRP/PZQQQQQQQPRP/PRPPPPPPPRQP/.RPPPPPPPPR/..RRRRRRRR',
 'pizza':'...KKXKKKK/...LHHDDHHK/..KLHDYDFHLK/.KLHHDDHHDHKK/KLDDHHFHDYDKK/KHDYDHHDHHHKJ/KHHHHHDYHDDKJ/KLHFDHHHHYDKJ/.KLDDHHFHHKK/.KHHHHHDDKK/...KKKKKKKJ/....JJJJJ',
 'cheese':'.......HHHHH/.....HHXXHHHH/...HHHHHHHHHHH/.HHXXHHHHHXHHH/HHLHHHHHHHHHHH/HXXXXKKXXKKXXX/XKKXXJJXXXKKXX/XKKXXXXXXXXXXX/XXXXKKXXXXKKXX/KXXXKKXXXXKXXK/KKKKKKKKKKKKK',
 'horn':'............g/...........gh/..........ht/.........ghb/........thbs/.......ghht/......ghhbs/.....httbs/....ghhhst/...ghbbbs/..httbbs/.ghhhbs/hhbbbs/thbbs/.tst',
 'flute':'...........ght/..........ghbs/.........ghbs/........ghbs/.......ghbs/......ghbs/.....ghbs/....ghbs/...ghbs/..ghbs/.gttt/ghbs/hbs/ts',
 'can opener':'.........ghhhs/........ghbbbs/......thb.h.s/.....ghht..s/.....hbNts/...ghbbttbs/..ghbs..hbs/.ghbs...hbs/ghbs....hbs/hbs....hbs/ts.....ts',
 'iron hook':'......ghhh/.....gh..bs/.....hb..bs/......tbtt/.......hs/.......hs/.......hs/.......hs/.g.....hs/ghh....hs/hbt....hs/hb....hs/.hbbbbbs/..sssss',
 'acid syringe':'.............g/............h/...........h/.........gb/.......gNZbs/......gNWGPs/.....gNPWGs/....gNGGGs/..g.gZPWs/..hghZPs/...httb/..bs.hs/gbs..s/.bs/..s',
 'secret key':'....ghh/..ghbttbs/.ghb...hbs/hhb..g..bs/.hbs...hbs/..ttbbbtt/....ghs/....hts/....hbs/....hbs/ghtthbs/hstthbs/..tthbs/..tttbs',
 'bota mochi':'....QQRRR/...QQOYSSR/..QNYRRRYRS/.QYYSRRYRYS/.YQSYRSYRSR/NRYRSSRSRRRRO/ONNNNOOOOONOO/.PPPOONNOPPP/...QQQQQQQ',
 'laserxbow':'..g/..hbb/..Z.hb/..Z..hb/..Z...hb/..Z...ghb/..Z....hbs/ghhhtttttttttg/hbbbttNNbbbbbbh/ss..bs.hbs/..Z.hshhb/..Z.s.hb/..Z..hb/..Z.hb/..hbb/..g',
 'Hydrant':'......gh/......ht/....ghhbbs/...ghbbbbbs/..tttttttttt/...hbbbbbs/...hhttbbs/ghthtghstbsthh/hbshthbstbstbs/hbshsttssbstbs/ttthbbbbbstttt/...hhbbbsbs/...hbbbbbbs/..thhhhhhsst/..ssssssssss',
 'Hunting horn': 'gghh/hhbs/hhbs/hbbs.......gt/.hbbs.....gtb/.hbbbs...gttbs/..hbbbhhhthbss/...hhbbbbbstt/....shbbbsst/......ssss',
 'Flask':'....tttt/....htts/....sdds/....ghbs/...ghhbbs/..ghh..hbs/.ghhh...hbs/hgghbbhhbsss/hghbbbbbbbss/hhbbbbbbbshs/hbbbbbbbsshs/.hbbbbbsshs/..shbbsssd/....ssss',
 'gauntlet': '...h..h..h/.ghtghhghhgt/hbshbshbshbs/hbshbshbshbs/hbshbshbshbs/ttttttttttts/hhhbbbbshhbs/hbbbbhbbttbs/.hbbbtbbbss/.hbbbbbbbs/.ttttttttt/.hbbbbbbbs/.ttttttttt',
 'fitted case':'..ghhhhhhhhhh/.hhbttbbbbtts/ghbbttbbbbtts/htttttttttttts/hhbbttbbbbttbs/hbbbttrrbbttbs/hbbbtNrdbbttbs/ttttttttttttts/hbhhttrrbbttbs/hbbbttrrbbttbs/hbbbtbbbbbbtbs/thbbtbbbbbbtbt/tttttttttttttt',
 'arched chest':'...gttttttt/..ghhbbbbbtt/.hhhtbbbbbtbt/hhbbtbbbbbtbbt/hbbbtbbbbbtbbt/httttthhtttttt/ssssstXXtsssss/htttttt ttttttt/hbbbtbddbbtbbs/hbbbtbbbbbtbbs/hbbbtbbbbbtbbs/httbtbbbbbtbtt/tttttttttttttt',
 'drawstring sack':'...gt..hh/...hbbhbbs/....hbbbs/...ttttttt/....ttttts/...ghbbbbs/..ghbbbbbsb/.ghhbbbbbbsb/.hhbbbbbbbbs/hhbbbbbbbbbbd/hbbbbbbbbbbbs/hbbbbbbbbbbss/.hbbbbbbbsss/..ttsssssst',
 'saddle':'..gttt/..hbs......ghh/...hs.....ghbs/..ghh....ghbs/.ghbbhhhhhbbs/ghbbbsbbbbbbs/hbtttbshhbbbst/hbs.bbhbbs..ts/ts..hbtbbs..s/s...hbtbs/....sttts/.....h.t/....ghtth/....t...t/....ttttt',
 'lantern':'....ghh/..ghh..ht/..ht....t/.ghhhhhhtt/ghbbbhbbbtt/ttttttttttt/.hXCHHHCXt/.hXHHNHXXt/.hXHNNNHXt/.hXHHHHXXt/.hXCCCCCXt/ttttttttttt/.hbbbbbbbt/ttttttttttt',
 'candle':'.....H/....CH/...CHHC/...HNHC/...CHC/....A/..ghbhbs/..hbhbbs/..hbhbbs/..hbbbbt/..hbbbbs/..hbbbbs/.ghbbbbst/htttttttt/.ttttttt',
 'key':'.......ghh/......ghbbt/.....gtt..h/.....thb..b/....hbsttbt/...hbs..st/..hbs/.hbst/hbst.t/ht.et/t..t',
 'skull key':'.......ghhh/......hhbbbt/.....ghbbbbb/.....hAdbdAd/.....bbbhbbs/....ttbdbdb/...hbs.bbb/..hbst/.hbs.t/hbstt/tt..t/t..t',
 'eyewear':'..ghb....ghb/.hhbbhhhhhbbbh/ghhttthhtttbbh/htZZbhhhZZbhht/hZBbhbttZBbbbt/htbbbs..hbbbst/.tttt....tttt',
 'lamp':'........ht/.......htt/......tthht/ghh..ghbbbbt/.hhbbhhhbbbstt/..hhbbbbbbsb..t/...hbbbbbbbttt/....sbbbbbsd/......htt/....ttttttt',
 'whistle':'..ghhttthhhht/.ghbbbbbbbbbs/ghbbttttttttt/hbssbbbs/hbdAdbbs/hbdddbbs/.hbbbss/..sttt',
 'wired device':'.D..X..W...G/.D..X..W...G/..D.X...W.G/..D.X...W.G/ghhhhhhhhtttt/hbbbbbbbsbbbt/hbbdddtdtddbt/hbbdWedGdGdbt/hbbdddtdtddbt/hbbbbbbbsbbbt/htttttttttttt',
 'stethoscope':'...ht....th/..gh......ht/..hb......bs/..hb......bs/...hb....bs/....hb..bs/.....httt/......ht/......ht...gh/......ht..gbbs/......ht..hths/......hbbbsts/.......ttt',
 'data chip':'.t.t.t.t.t.t/ghhbbbbbbbbb/httttttttttt/hbbttttttbbs/hbbt.dddtbbs/hbbtdNNdtbbs/hbbtddNdtbbs/hbbttttttbbs/hhhbbbbbbbbs/tttttttttttt/.t.t.t.t.t.t',
 'sheaf of straw':'.t.t..t..t.t/.t.b.bhs.h.t/.thbhbbtbb.t/..htbbbbbbt/..shbbbbbs/...shbbbs/....tttt/...shbbbs/..shbbbhbs/.hbbbbhbbbs/hhbbbbhbbbbt',
 'lock pick':'...........ghh/..........gh.b/..........hb/.........hb/........hb/.......hb/......hb/.....hb/....hb/...ht/..ht/.gtb/ghb/ts',
 'credit card':'ghhhhhhhhhhhht/hbbbbbbbbbbbbs/dddddddddddddd/rrrrrrrrrrrrrr/hbbbbbbbbbbbbs/hXXbbttbttbtts/hXXbbbbbbbbbbs/hhbbbshhhbbbst/tttttttttttttt',
 'marker':'..........tt/.........tht/........ghts/.......ghbs/......ghbs/.....ghbs/....ghbs/...ghbs/..ghbs/.ttts/hbs/te',
 'Canopy':'......gt/.....gtbh/...ghhhbbbs/.ghhbbhhbbbhs/ghhhbbhhbbbhhs/hbbshhbbsbbhbs/hs..ht..t..hss/.....ht/.....ht/.....ht/.....ht/...t.tt/..httt/...tt',
 'Fang':'..hgghhh/.ghhbbhhh/ghhbbbbbs/ghbbbbbbt/hbbbbbbbs/.sbbbbbs/..hhbbss/...hbbss/...hbbss/...hhbs/...hhbs/...hbs/...s',
 'Returning crescent':'....gthh/....hbbbh/...hhbbbbb/..ghbbbbbbb/..hbbbssbbbs/.ghbbss..bbs/.hhbbd....bs/ghbbs......s/hbbs/hbs/ht/t',
 'Rocket emblem':'........ghht/.......ghhht/......ghhbbs/.....ghhbbbs/....gtthbbs/...ghhttbs/..ghbbhtt/.ghbbbbs/.httbbs/ht.ttt/....t',
 'bell': '.....gt/....gttt/...ghhhbt/..ghhbbbst/..hhbbbbst/..hhbbbbst/.ghbbbbbsst/.hhbbbbbsst/hhhhhhhbbbbs/tttttttttttt/.....tt/.....td',
 'eyeball':'....OOOOO/..ONNNNNNNO/.ONNBBBBNNOO/ONNBBBBBBNNO/NNBBEZEBBNNO/NNBBEAAEBBNO/NNBBBEAEBNNO/ONNBBBBBNNOO/.ONNBBBNNOO/..OONNNOOP/...POOOOP',
 'pasta':'..XH.H.HH.X/..HXHXHXXHH/.XHYDDYHXXHH/XHHDDGDDHHXXH/ONNNNNNNNNNNO/POOOOOOOOOOOP/.PPOOOOOOOPP/..PPPPPPPPP/....PPPPP',
 'cream pie':'......NN/...NNOONON/.NONNNNONNNN/NNNONNNNNOONO/KKLLLKKLLLKKK/.KKKXKXKXKKK/..JKKKKKKKJ/...JJJJJJJ',
 'slime mold':'....KKK/...KLLKK.KK/..KOLLLKKLLK/.KLLKLKKKLKK/KKLKJKKKKKKKJ/KJKKKKJJKKKJJ/JJJKKKJJKJJJJ/.J.JJ...JJ..J',
 'sandwich':'.....OOOOO/...ONNNNONO/..ONOOONNOOK/.ONNONNNNOKKJ/KKKKKKKKKKKKJ/FGGFGGLGFGFFJ/YDDDDDDDDDDD/ONNNNNOOXOOK/KKKKKKKKKKJ/.JJJJJJJJJ',
 'meatball':'...KLLKKK/..KLXKKCKK/.KOKKCYKKKJ/.KLCKKKKKJJ/KKKKYKKKKKJ/KKJKKKJKKKJ/KKKKJKKKKJJ/.KJKKKKJJJ/..KJJJJJJ/...JJJJJ',
 'clove of garlic':'.....NO/.....OO/.....PO/....ONNO/...ONNNNO/..ONONNNOO/.NNNONNNONO/NNNONNNNONNO/NNNONNNNONNO/ONNONNNNONOO/.ONNONNONOO/..OOOOOOOP/....LLKL',
 'pear':'......J..FG/.....JF.GF/.....JFFF/....GGG/...GGHGF/...GHGGF/..GNGGGGF/.GNGGGGGGF/GNNGGGGGGF/GGGGGGGGGF/GGGGGGGGGF/FGGGGGGGFF/.FFGGGGFF/..FFFFFF',
 'watermelon':'.....DDDD/...DDDDDDDD/..DDADDADDAD/.DDDDDDDDDDD/.DADDDADDDAD/DDAADDDDADDDD/FODDDDDDDDDOF/FGONNNNNNNOGF/.FFGGFGFGGFF/...FFFFFFF',
 'gold piece':'....HXHHH/..HNHXXHHXX/.HNXKKKKXHXX/HNXKHXXHKXHKK/HNXXHHHHXXHXK/HXXHKXKXKXHXK/HXXKHHHHKXHXK/HXXKHXKHKXHXK/HXXKHHHHKXHXK/.HXKXXXXKXHX/..XHHHHHHXK/...XKKKKKK',
 'boulder':'.....ONQQQ/...OOQQQQQPP/..ONQQQQQQPPR/.OQQQQQQQPPPR/OQQQQQQPPQPPRR/OQQQQQQPPQRPRR/OQQQQQQQPRRQRR/PQPPPPQQPPRRRR/PPPPPQQPPRRPRR/RPPPPPPPRRRRRR/.RPPPPPRRRRPR/.RRPPPRRRRRRR/...RRRRRRRRR',
 'statue':'.....ONNQ/....ONQQR/....POPOQ/....OQOQP/.....QOPR/..OOOPPPQQP/.ONQQPQQPQQR/.OQQPRQQPQPR/.PQQRRQPOQPR/..RRQPOQQPR/...QPOQQPR/...OOPPQPPR/..OOOPPPPQQR/.ONNNNNOOOOQQR/.QQQQQQPPPPPRR',
 'strange object':'.....T/....TNT/...TNZBT/..TNZZBBT/.TNZZBBBES/TNZZZBBBBES/TZZBBBEEBES/.TBBBEETES/..TEEEETS/...TTTTS/....TTS/.....T',
 'splash of venom':'..h.....h/..b....ghb/g..b...hbs..gh/hb..s..hb..hs/.hb.bh.b..hs/..hbbhh.bb/..hghbbbbb..h./.ghhbbbhbbbss/hhbbbbhhhhbbbs/.ssbbbssssss/.h...ss..bs..h',
 'ice block':'..NZZZZZZZZP/.NZZBBZZZZBP/NZZZBZZZBBBP/NZZZBBZZBBBP/NZBBZZZZZZZP/NBBBZZZZZZZP/NBZZZZZZZZBP/NZZZZZZZZBBP/NZZZZZBBBBBP/NZZZZBBBBBBP/BBBBBBBBBBPP',
 'tail spikes':'........gh...b/..g....hh..hb/..h...hs..hb/..h..hs..hb/..h.hs..hb/.bhhbbhbb/.bhbbhbb/.hhbhbbs/ghhhbbs/hhbbss/hbbss/sss',
 'crossed bones':'..NN....NO/.NOO...OOO/..OOQQQQO/..ONNNNOQR/..NOOONNQR/.ONAOOAONQ/.ONAOOAONQ/..NOAAONR/..QOOOOQR/...OAOAO/..OOQQQOO/.OO.....ON/NOO.....ONN/.O.......O',
 'apple':'.......GF..G/....K.FGFGF/.....J.GFF/..LL.J..DD/.LCCDDDCDDY/LNLC DDDDDDDY/LNLDDDDDDDDY/DLDDDDDDDDYY/DDDDDDDDDDYY/YDDDDDDDDCYY/.YDDDDDYYYY/.YYDDDDYDY/..YYYY.YY',
 'carrot':'.......F..G..G/.......GG.GFGF/.......FGGFGF/.....LLCCFFFGG/....LCLCCKFF/...LCLLCCKKG/..LCCC KCCKK/..LCCCKKK/.LCCKKKK/LCLCCKK/CCCKK/CCKK/CK/J',
 'mushroom':'....XXKKK/..XLLOOXXXK/.KLOOXXKOOKK/KLXOOXKKKKKJJ/KXXKKKKOOKKKJ/JKKJJOOKJJJJJ/.JJOOOONOOJJ/....ONOOP/....ONOOP/...NOOOOOP/...OOOOOPP/....QQQQP',
 'bread':'.....LLXXKL/...LKXKLLKXK/..LKLXLKKLLKK/.LNLKXKLKKLKK/LXLKKLKKLKKKKJ/LKKKLKKKKKKKJJ/KKKKKKKKKJJJJ/.KJJJJJJJJJJ',
 'egg':'....NNNO/...NNNNOO/..NNNNNOOO/.NNNNNNNOO/.NNNNNNNOOO/NNNNNNNNNOOP/ONNNNNNNOOOP/ONNNNNNOOOOP/OONNNNOOOOPP/OOONNOOOOOPP/.OOOOOOOOPP/..OOOOPPPP/...PPPPPP',
 'food ration':'..OLLLLLLLKO/.OLLKKKKKKOJJ/LLJKKLKKKJLOJ/LLKKLLNNNLLKOJ/LJLLOOONOOOKKJ/LKKLOKKKJKKJKJ/LKKJJKLKKLLJKJ/LKJJJLLLOKKKKJ/KJJJKKKJJKJJJJ/JKKKKKJKKKKJJJ/.JJJJJJJJJJJJ',
 'lump of royal jelly':'....XHHX/..XHNNHHX/.XHNNHHHHX/.HNOHHHHHHX/XHHHHHHHHHXX/XHHHHHHHHXXX/HXHHHHHHXXKX/HXXXHHXXXXKX/XKXXKKXXKKKK/.K.KK..KK..K',
}

# A few implements share a hand position with a more common weapon. Their
# shape is specific to the physical object, independent of the relic title.
_IMPLEMENTS = {
 'rim wrench': 'gh..........gh/hbbs......ghbs/.hts......hts/..hbs....hbs/...hbs..hbs/....hbshbs/.....hths/.....htbs/....hbshbs/...hbs..hbs/..hbs....hbs/.hts......hts/ghbs......ghbs/hs..........hs',
 'tubing pliers': '.........ghhh/........ghh/........hb...g/........hs..hs/........hbhhbs/.......tttsss/..ghhhthet/...ssssttt/.....hh/.ghhhs/ghhss/hbs/hs',
 'tonfa': '............gh/...........ghb/..........ghbs/.........ghbs/........ghbs/.gh....ghbs/.htb..ghbs/..htbghbs/...hthbs/....hbs/...ghbs/..gths/.ghbs/ghbs/hbs/ts',
 'three piece rod': '..ghttth.hhtt/..t....ht...t/..t...ghb...t/ghb...hbs..ghb/hbs...hbs..hbs/hbs...hbs..hbs/hbs...hbs..hbs/hbs...hbs..hbs/hbs...hbs..hbs/htt...hbs..htt/hbs...htt..hbs/hbs...hbs..hbs/ttt...hbs..ttt/......hbs/......ttt',
 'rolling pin': '............gh/...........ghb/.........ghbt/........ghhbt/.......ghhbbbs/......ghhbbbs/.....ghhbbbs/....ghhbbbs/...ghhbbbs/..ghhbbbs/..thbbbs/..htbbs/.ghtss/ghb/ts',
 'stickshoe': '.......gt../.......hb...gt/.......hbbhhbst/.......hbbbbbbt/.......tttttttt/........ght/.......ghs/......ghs/.....ghs/....ghs/...ghs/..ghs/.ghs/ghs/ts',
 'crowbar': '........ghhh/.......gh..bs/.......hb...s/.......hb/.......hb/.......hb/......ghs/.....ghs/....ghs/...ghs/..ghs/.ghs/ghs/hsb/h.s',
 'double-bladed weapon': '............gh/..........ghhb/.........ghbbs/........ghbbs/.......ghbbs/.......htts/......hbt/.....hbt/....hts/...gtts/..ghbbs/.ghbbs/ghbbs/hbs',
 'riding crop': '..........ghh/.........gh.bs/.........h.bs/.........hbs/........hs/.......hs/......hs/.....hs/....hs/...ht/..ht/.ht/gt/ts',
}

# These take precedence over stale historical classifications. In particular
# "cornuthaum" used to take the catch-all tunic branch on some relics.
_FIX = {
 'weapon': (
    ('Halberd', r'halberd|bardiche|voulge|guisarme|bec de corbin|fauchard|stangoekse'),
    ('Lance', r'^partisan$|glaive|svaerdstav'),
    ('Fork', r'spetum|ranseur'),
    ('Arrow', r'^ya$'), ('Bow', r'^yumi$'),
    ('Crescent hook', r'(?:fire hook|ancus)$'),
    ('Staff', r'khakkhara|rolling pin|star rod'),
    ('Pick', r'tire iron'), ('Claw set', r'crow talons'),
    ('Wheel', r'chakram|diskos|breaking wheel'),
    ('Crescent sword', r'falchion|scimitar|tsurugi'),
    ('Dagger', r'parazonium|crow quill'),
    ('Broadsword', r'zanbato|greatsword'),
 ),
 'armor': (
    ('Foil cap', r'\btinfoil\b.*(?:cornuthaum|hat|cap)'), ('Conical hat', r'cornuthaum|\bcone$|\bdunce cap$'),
    ('Winged mantle', r'^wings?\b|yellow wing'),
    ('Long ears', r'bunny ear'), ('Headband', r'katyusha'),
    ('Visor', r'\bvisor$|grimace$'), ('Hat', r'skullcap|momhat'),
    ('Bracers', r'\bbracers\b'), ('Round shield', r'roundshield'),
    ('Draped cloak', r'cloak$|clockloak'),
    ('High heel', r'(?:beauties|peep-toes|skiers)$'), ('Tall boot', r'roller blade|walkers$'),
    ('Helmet', r'elm-et|hail-met|helm versus'),
    ('Trousers', r'\bshorts\b'), ('Mushroom', r'lucky mushroom'),
    ('Bodice', r'corset|bikini|tankini|\bbra\b|swimsuit'),
    ('Breastplate', r'ichcahuipilli'),
 ),
}

def _style(family, physical, form):
    for key, pattern in _FIX.get(family, ()):
        if re.search(pattern, physical):
            return key
    if form == 'Knobbed mace' and 'morning star' in physical:
        return 'Morning star'
    if form == 'Flared axe' and re.search('double|battle|danish', physical):
        return 'Twin axe'
    if form == 'Lance' and 'pike' in physical:
        return 'Pike'
    if form == 'horn' and 'unicorn' not in physical:
        return 'Hunting horn'
    if form == 'mining pick':
        return 'Pick'
    if form in ('bottle', 'phial'):
        return 'Flask'
    if form == 'large box':
        return 'fitted case'
    return form

def _symbol(name, old, n):
    for device, rx in _SIGNS:
        if re.search(rx, name):
            return device
    return old if old in _DEVICE else _CHOICE[n % len(_CHOICE)]

def _border(canvas):
    # Snapshot first so a one-pixel outline never grows into neighbouring rows.
    outline = set()
    for i, pixel in enumerate(canvas.p):
        if pixel == 'M':
            continue
        for j in (i-16,i+16,i-1,i+1):
            if 0 <= j < 256 and abs(j%16-i%16)<2 and canvas.p[j]=='M':
                outline.add(j)
    for i in outline:
        canvas.p[i]='A'

def _ink(name, inks, n, sign):
    primary = inks[0]
    h, shade, reflected = _RAMPS[primary]
    b = 'R' if primary=='A' else primary
    if primary == 'N':
        b, h, shade = 'O','N','P'
    elif primary == 'A':
        h, shade = 'P','A'
    elif primary == 'J':
        h, shade = 'K', 'R'
    elif primary == 'R':
        h, shade = 'Q','A'
    glint = {'J':'L','K':'O','F':'W','G':'H','Y':'L','D':'O','E':'Z','R':'Z','A':'Z'}.get(primary,'N')
    edging = 'XOQPZXK'[(n>>6)%7]
    if re.search(r'royal|lord|divine|sacred|archmagi|gilded|gold|wizard|noble', name):
        edging='X'
    if edging in (b,h,shade):
        edging='X' if 'X' not in (b,h,shade) else 'P'
    trim = inks[1] if len(inks)>1 else edging
    jewel = {'flame':'C','frost':'B','sun':'H','leaf':'G','moon':'W','heart':'U',
             'tear':'B','skull':'Y','thunder':'H','dragon':'D','cross':'D',
             'lotus':'U','eagle':'H','clock':'Z'}.get(sign,'BTUWDLG'[(n>>11)%7])
    if jewel==trim or jewel==b:
        jewel='D' if b!='D' and trim!='D' else 'B'
    if len(inks)>2:
        jewel=inks[2]
    return str.maketrans('bhgsdtrefli',
                         b+h+glint+shade+'A'+trim+('J' if trim in 'XHK' else 'R')+
                         jewel+reflected+reflected+trim)

def _carve(c, table, n, device, style, name, relic):
    stamp=lambda x,y,s: c.stamp(x,y,s.replace(' ','').translate(table))
    u,v,w,z = ((n>>i)&255 for i in (14,22,30,38))
    clasp = _CLASPS[v%len(_CLASPS)]
    crest = _DEVICE[device]
    def center(pattern,top=None):
        patterns=pattern.replace(' ','').split('/')
        x=(16-max(map(len,patterns)))//2
        y=(16-len(patterns))//2 if top is None else top
        stamp(x,y,pattern)
        return x,y
    def paired(x,y,pattern):
        bits=pattern.split('/')
        stamp(x,y,pattern)
        stamp(16-x-max(map(len,bits)),y,'/'.join(s[::-1] for s in bits))
    def stud(x,y):
        stamp(x,y,clasp)
    # Draw the advertised footwear even in the weapon class. Keep the
    # original public forms so these props still use the same grips.
    if style=='Footwear':
        if 'sneaker' in name:style='Sneaker'
        elif 'pump' in name:style='High heel'
        elif 'shoe' in name or 'mary jane' in name:style='Low shoe'
        elif 'geta' in name:style='Wooden geta'
        elif 'sandal' in name:style='Sandal'
        elif 'heel' in name:style='Heeled boot'
    if style in ('Sandal','Heeled boot','Tall boot','Low shoe') and 'sandal' in name:
        style='Strap heel' if re.search('heel|stiletto',name) else 'Sandal'
    if style in ('Tall boot','Heeled boot') and 'pumps' in name:style='High heel'
    if style=='Gloves' and 'boxing' in name:style='Boxing glove'
    if style in ('Hat','Conical hat') and name in ('wide conical hat','sedge hat'):
        center('......gh/.....ghbs/....ghbbbs/...ghbhbbbs/..ghbbhbbbsb/.ghbhbhbbbsbs/ghbbhbhbbbsbbs/tttttttttttttt/.ssssssssssss')
        stamp(6,6,('ht/.t','gh/hh','ht/.b','hh/.b')[u%4])
        return True
    if style=='Accessory' and name in ('bladed disks','wind and fire wheels'):
        disk='...g/..ghh..h/.ghbbhhs/ghb..hbs/.hb..bs/.hbbbst/t..hs/....s'
        stamp(0,1,disk)
        stamp(8,7,disk)
        stamp(6,6,('ht/.t','t./.ht','gh/.t','gh/.b')[u%4])
        return True
    if style=='sweet' and name=='black sweets':
        center('.....QQRR/Z...QRRRRA...Z/PH.QRNARRAA.HP/QQPRRRAAAARPPQ/PRRRAAARRRARRO/QR.RAAARRAA.RP/P...RAAAAA...Q/.....RRRA')
        return True
    if style in ('Broad mallet','Pick','Staff','Jointed rods','Coil'):
        key='rim wrench' if name=='tire iron' or 'rim wrench' in name else name
        if key in _IMPLEMENTS:
            center(_IMPLEMENTS[key])
            if key=='rim wrench':stamp(7,7,('tN/hb','gt/ts','ht/eh','bh/ht')[v%4])
            elif key=='three piece rod':stamp(7,6,'ttt/sss')
            elif key=='stickshoe':stamp(9,2,clasp)
            elif key=='tubing pliers':stamp(8,6,'ht/et')
            else:stamp(4,10,('ht/.t','h/.t','t./.t/..s','gt/.s')[w%4])
            return True
    if style in _BLADES:
        shape=style
        if 'broken' in name:shape='Chipped blade'
        elif 'split' in name:shape='Forked edge'
        elif 'saw' in name or 'chainsword' in name:shape='Saw'
        edge=_BLADES[shape]
        tip=13 if 'short' in name else 12 if style=='Dagger' else 14
        if style=='Broadsword' and any(s in name for s in ('two-hand','huge','coloss','great')):
            tip=15
        # Place the blade from the tang. Nicks remove the point but not
        # the grip. Name-specific metallurgy travels with the steel.
        tx=tip-max(map(len,edge.split('/')))+1
        if shape=='Chipped blade':tx=5
        ty=16-tx-len(edge.split('/'))
        stamp(tx,ty,edge)
        c.path('J',1,14,tx,15-tx)
        c.path('K',1,13,tx,14-tx)
        c.path('R',2,14,tx+1,15-tx)
        guard=tx-1
        if style=='Dagger' and 'knife' in name:
            stamp(guard-1,14-guard,'ht/.tt/..tt')
        else:
            stamp(guard-3,12-guard,_GUARDS[u%len(_GUARDS)])
        stamp(max(0,tx-6),12 if tx<7 else 11,_POMMELS[w%len(_POMMELS)])
        if shape=='Rapier':stamp(2,10,'...t/...t/...t/ttt')
        if relic or re.search('magic|rune|arcane|holy|etch|crystal',name):
            pattern=('.e/e.', '.t/e.', '.g/t.', '.e/h.', 't./.e', '.g/e.', '.t/g.')[z%7]
            i=max(tx+1,8+z%3) if tx<8 else tx
            stamp(i,15-i,pattern)
        if 'flower' in name:stamp(0,12,'.U./UXU/.U.')
        if 'serrated' in name or 'jagged' in name:stamp(8,5,'M/..M')
        return True
    if style in ('Arrow','Dart') and not re.search(r'needle|spike',name):
        # The feathers should flank the nock, clear of both the wrapping
        # and the arrowhead. Projectiles use a finer shaft than a spear.
        start=1 if style=='Arrow' else 2 if 'bolt' in name else 3
        c.path('h'.translate(table),start,14-start,11,3)
        c.path('b'.translate(table),start,15-start,11,4)
        x,y,head=_HEAD[style]
        stamp(x,y,head)
        stamp(9,5,('ht/.t','tt/.h','tb/.t','gh/.b','hh/.b')[v%5])
        if style=='Arrow':
            feathers=('..t/.tt/ttb/thbt/hbttt/.ttt', '..h/.hb/tbt/thbt/hbttt/.bbh',
                      '..t/.ht/hbt/thbs/hbttt/.tht', '..h/.tb/tbt/thbt/hbbth/.tth')
        else:
            feathers=('..t/.ht/thb/hbtt/.tt','..g/.hb/hhb/hbth/.bb',
                      '..t/.tb/tht/hbtt/.tb','..t/.bt/hht/hbth/.bh')
        stamp(start,10-start+(style=='Dart'),feathers[u%4])
        if style=='Arrow':
            stamp(1,8,'..t/.ht/htb')
            stamp(4,12,'ht/ttt/.th')
            if 'dark' in name:stamp(10,2,'..gh/.gh/gh')
        i=6+w%3
        stamp(i,14-i,('t/.s','g/.b','h/.t','t/.t','b/.h')[z%5])
        return True
    if style in _HEAD:
        x,y,head=_HEAD[style]
        short=style=='Dart' and 'bolt' not in name
        plain_shaft=style=='Staff' and re.search(r'pipe|bar|stick|pole|bamboo|wood|rod|queue|quarterstaff|bo staff',name)
        start=3 if short else 1
        end=1 if plain_shaft else 4
        c.path('h'.translate(table),start,14-start,14-end,end)
        c.path('b'.translate(table),start,15-start,15-end,end)
        c.path('s'.translate(table),start+1,15-start,16-end,end)
        if not plain_shaft:stamp(x,y,head)
        stamp(start-1,13-start,_POMMELS[u%8])
        i=start+1+w%3
        stamp(i,14-i,('h./.t/..r', 't./.h/..t', 'h./tt/..r','t../.t./.rt')[u%4])
        if plain_shaft:
            stamp(12,1,('ght/.tb','ght/.gh','ght/.hs','ght/.th','ght/.t')[z%5])
            stamp(9,5,('t/.t/..h','g/.h/..t','t/.s/..h','h/.t/..h','t/.t/..s')[v%5])
            if re.search(r'quarterstaff|bo staff',name):
                stamp(5,7,('..t/.t.t/t.t/.t','..g/.h.t/h.b/.t','...h/..h/.h.t/h.t/.t')[u%3])
        elif style in ('Staff','Knobbed mace','Broad mallet','Flared axe','Twin axe','Morning star','Crescent pole axe'):
            stud(9 if style not in ('Flared axe','Crescent pole axe','Twin axe') else 6,
                 3 if style not in ('Staff','Broad mallet') else 2)
        elif style not in ('Fork','Crescent hook','Brush','Pick'):
            stamp(10,3,('.g/he','t./.e','.e/b.', '.g/hs', '.e/h.', '.t/g.', '.t/hs')[v%7])
        if 'trout' in name:stamp(8,1,'..tt./t.bgh/tbbdb/t.bbt')
        if style in ('Flared axe','Twin axe','Crescent pole axe','Pick','Broad mallet'):
            stamp(8,3,'th/.t')
        if style=='Tapered club' and 'spik' in name:stamp(6,0,'..g...h/...h/..../.......h/......h')
        return True
    if style in _BODY:
        pattern=_BODY[style]
        if style=='Draped cloak' and not re.search('hood|shroud|cowl|vampir|dark|ghost|shadow',name) and (u%3):
            neckline=('....ghb...hbs/...ghhbdddbbs/...hbbtttttbs',
                      '....ghbbbbhs/...ghbsssbbbs/...hbbttettbs')[w%2]
            pattern=(neckline+'/..ghhbbttbbbs/..hbbshbbbhbbs/..hbbshbbbsbbs/'
                     '.ghbbshbbbsbss/.hbbshhbbbsbss/.hbbshbbbsbbbs/.hbsshbbbsbbbs/'
                     'ghbshhbbbsbbbbs/hbsshbbbsbhbbbs/hbsshbbbsbhbbbs/ttshbbbssbhttts/..ttbbttttt/....tt')
        if 'shield' in style and re.search(r'\b(?:small|tiny|buckler)\b',name):
            center('..ghhhbb/.ghbbbbbbs/hhbbbbbbbs/hbbbbbbbbs/hbbbbbbbbs/hbbbbbbbbs/.hbbbbbbs/..hbbbbs/...hbb s/....tt')
            stamp(5+(u&1),5+(v&1),crest)
            return True
        if style=='Trousers' and 'pants' not in name:pattern='/'.join(pattern.split('/')[:6])+'/tttt..tttt'
        x,y=center(pattern)
        if style in ('Helmet','Visored helmet'):
            if re.search(r'horn|viking|bull',name):
                paired(0,0,'N/O./NO/.OO/..PO')
            elif re.search(r'feather|wing',name):
                paired(0,0,'N/NO/NNP/.NNO/.ONN')
            elif re.search(r'plume|crest|spine|spire', name):
                stamp(5,0,'..eeee/.geee.e/ee.e/t')
            elif re.search(r'power|scuba|techn|mecha|hack|biker|space|visor', name):
                paired(0,5,'ht/hb/te/tt')
            elif u%3==1:
                paired(2,y+2,'g/.h/.t')
            if v%4==0:stamp(5,y,'ht..th/.h..h')
            if w%4==1:stamp(4,y+2,'g/h')
            stud(6+(w&1),y+2)
            if style=='Visored helmet':
                stamp(4,y+7,('ZZe...', 'eZddee','...ZZe','Ze..eZ')[z%4])
            else:
                if u%2:paired(3,y+9,'t/t/t')
                if z%3==1:stamp(7,y+7,'t/b/s/t')
            if 'broken' in name or 'ruin' in name:stamp(6,1,'MM/.M/..M')
        elif 'shield' in style:
            if style=='Dragonhide shield' and v%3:device='dragon'
            if u%3==0:paired(2,5,'h/b/t/b/b')
            if u%3==1:paired(2,5,'t/.t/../.t/t')
            if w%3==0:paired(2,4,'g/..t')
            if w%3==1:paired(3,9,'t/.t/..t')
            if z%2:stamp(6,10,'tttt/.hh')
            if ' and ' in name:
                for i,m in enumerate(c.p):
                    if m=='b'.translate(table) and i%16>=8:c.p[i]='t'.translate(table)
            stamp(5+v%2,5+w%2,_DEVICE[device])
            if 'white-handed' in name:stamp(5,5,'N.N.N/NNNNN/NNNNN/.NNN/.NNN')
            if 'red-eyed' in name:stamp(5,5,'.DDD/DNAND/.DDD')
        elif style=='Loose scales':
            stamp(6,2,clasp)
            stamp(2,8,('t.t','.h/h.','hh/.s','..t/.t','h./.t')[u%5])
            stamp(10,9,('t.t','.h/h.','hh/.s','..t/.t','h./.t')[w%5])
        elif style=='Trousers':
            stud(7,y)
            if 'victorian' in name:paired(1,y+4,'.Nh/NONO/.OON')
        else:
            if re.search(r'plate|spik|dragon|demon|power|horn|ribbed',name):
                paired(1,0,'t/hh/gbb/hbbb/tstt')
            elif re.search(r'fur|wool|fleece|winter|snow',name):
                paired(3,3,'.N/NO/ONN')
            if re.search(r'strip|banded|plaid',name):
                for j in range(5,13,3):
                    for i in range(2,14):
                        if c.p[16*j+i]!='M':stamp(i,j,'t')
            if style=='Tunic' and re.search(r'jacket|suit|sweater|coat|sleeved|uniform',name):
                paired(1,6,'hbs/hbs/hts/ttt')
            if style=='Draped cloak':
                if re.search(r'rag|rip|tear|tatter|torn',name):stamp(1,11,'M/..M/M.M..M...M/M.M..M.M.M/M.M..M.M.M')
                if u%3==1:paired(3,8,'t/t/t/.t')
                if v%3==1:paired(5,y+2,'h/.t')
                if w%3==1:paired(2,12,'gg/tb/tt')
                if w%3==2:paired(2,12,'..h/.h/h')
                stamp(5+(z&1),7+u%3,crest)
            else:
                if u%3==1:paired(1,3,'t/.t/..t')
                if w%3==1:paired(3,9,'t/.t/..t')
                if w%3==2:paired(4,10,'h/.h')
                if v%2:stamp(5,12,'tttett')
                stamp(5+(u&1),4+v%3,crest)
                if style=='Belted robe' or style=='Breastplate':stamp(6,10,'tttt/tddt/tttt')
        return True
    if style in _ACCESS:
        pattern=_ACCESS[style]
        if style in ('Gloves','Gauntlets','Mittens','Boxing glove','Winged mantle','Bracers'):
            margin=0 if style!='Bracers' else 1
            y=1 if style=='Gauntlets' else 1+u%3
            if style not in ('Winged mantle','Bracers'):
                pattern='/'.join(row.ljust(7,'.') for row in pattern.split('/'))
            paired(margin,y,pattern)
            if style!='Winged mantle':
                top=4 if style=='Bracers' else 5
                paired(margin+1,y+top+v%2,clasp)
                if w%3==0:paired(margin+1,y+3,'t.t')
                if z%3==1:paired(margin+1,y+7,'t/h')
                if style in ('Gloves','Gauntlets'):
                    paired(1,y+9+u%2,('tttt','btth','htth','h..t','thbt','tbht','bbtt','tbbt')[z%8])
                if re.search('fingerless|fingerling',name):paired(margin,y,'MMMMM/MMMMM/t.t.t')
                if re.search('hook|spike|claw',name):paired(margin,y-1,'.t.t/g.t.t')
            return True
        if style in ('Sandal','Wooden geta','Strap heel'):
            y=15-len(pattern.split('/'))
            center(pattern,y)
            if style=='Wooden geta':stamp(6,y,clasp)
            else:
                strap=('ttt/.et','thh/t.t','ht/et','ttt/.h','hee/.th','htt/.ht','ttt/.tt')[u%7]
                stamp(2,y,strap)
                if style=='Strap heel':
                    if 'block' in name:stamp(3,y+6,'ts/ts/ts/ts/ss')
                    stamp(10,y+6,('tt/.t','ht/.h','.t/.h','hh/bh')[w%4])
                else:
                    if 'wedge' in name or 'platform' in name:
                        stamp(1,12,'hbbbbbbbbbbbbs/hbbbbbbbbbbbbs/ssssssssssssss')
                    if 'steel' in name:stamp(11,10,'ZP/NPPR/ZPP')
                    if 'wing' in name:stamp(0,4,'N/NO/NNP/.NNN/.ONO')
                    stamp(7,12,('ht/..t','tt/.th','tb/.h','g/.h','ttt','htb/..h')[v%6])
                    stamp(2,13,('ht','tt','bs','ss','tbt','t.h')[w%6])
            return True
        if style in ('Tall boot','Heeled boot','Low shoe','Sneaker','High heel','Footwear'):
            rows=pattern.split('/')
            if 'low boot' in name or 'ankle boot' in name:
                rows=rows[:3]+rows[6:]
            elif style in ('Tall boot','Heeled boot') and not re.search('high|thigh|overknee|long|jackboot',name):
                rows=rows[:3]+rows[3+u%3:]
            y=15-len(rows)
            x,_=center('/'.join(rows),y)
            if style in ('Tall boot','Heeled boot','Footwear'):
                if re.search('fleece|fleec|fur|winter|snow|fluffy',name):stamp(1,y,'NONNNNOO/ONONNONO/.O.O.O')
                elif v%4==1:stamp(2,y+2,'t.ht/.hts')
                elif v%4==2:stamp(2,y+3,'tttttt')
                elif v%4==3:stamp(2,y+1,'ttttt/..ht')
                if re.search('zip',name):stamp(4,y+2,'h/t/h/t/h/t')
                stud(3+z%2,y+3+w%2)
                if re.search(r'wing|fly|heaven|angel|wind|feather',name):
                    stamp(0,6,'N/NO/NNP/.NNN/.ONO')
            if style=='Footwear' and 'spiked' in name:stamp(8,7,'t...h/h..h/..h/....t.../..t..h')
            if style=='Low shoe' and 'mary jane' in name:stamp(5,y,'t/tb/.t/.tb')
            if not re.search('heel|sandal|stiletto|pump',name):
                stamp(7,9,('ht/..ht','t./tt/.tt','tt/.tt/..tt','h/.h/..h',
                            'th/..th/....th', 'tt/..t/.tt', 'ttt/.h./..tt', 't./ttt')[u%8])
                if re.search('steel|metal|iron|chrome',name):stamp(11,11,'ZP/NPPR')
                elif w%4==1:stamp(10,11,'gg/..h')
                elif w%4==2:stamp(10,11,'t./.tt')
                elif w%4==3:stamp(10,11,'..g/.g')
                if re.search('roller',name):stamp(2,14,'P...P....P/QQ..QQ...QQ')
                elif z%3==0:stamp(2,13,'s.s.s.s.s.s')
                elif z%3==1:stamp(2,13,'t.tt..tt.tt')
            else:
                stud(8+v%3,9)
                if u%3==1:stamp(3,y,'t./.t/..t')
                if w%2:stamp(2,12,'t/t')
            return True
        x,y=center(pattern)
        if style=='Conical hat':
            if name.endswith('cornuthaum') or relic:
                stamp(6,5,clasp)
            stamp(6,10,'XHHX/HAAH/XHHX')
            if u%2:stamp(5,13,'hgggh')
        elif style=='Foil cap':
            stamp(5,10,'NZ/PZ')
        elif style=='Hat':
            stud(6,6)
            if 'nurse' in name:stamp(6,5,'.D/DDD/.D')
            if 'top hat' in name:stamp(4,1,'hhhhhhhh/hbbbbbbs/hbbbbbbs')
        elif style in ('Bodice','Crown','Headband','Visor','Long ears'):
            stud(7,8)
        return True
    if style in _FIXED:
        plate=_FIXED[style]
        if style=='Orb' and not re.search(r'impossibly|massive|bulky|giant|huge|spined|spiked',name):
            if re.search(r'really|quite|extremely|very',name):
                plate='.....htt/....ht..t/....ttttt/..ghhhbbbbs/.ghhhbbbbbbt/hghhbbbbbbbs/hhhbbbbbbbbb/hbbbbbbbbbbs/hbbbbbbbbsss/hbbbbbbbsshs/.hbbbbssshs/..ssbbbsss/....sssss'
            else:
                plate='....htt/...ht..t/...ttttt/..ghhbbbs/.ghhbbbbbs/hghbbbbbbt/hhbbbbbbbs/hbbbbbbbss/.hbbbbsshs/..ssbbsss/...sssss'
        x,y=center(plate)
        if style in ('Bow','Crossbow'):
            if u%2:paired_tip=('t./.h','g./.t')[z%2]
            else:paired_tip=('hh/.t','t./.t')[z%2]
            stamp(x+2,y+1,paired_tip)
            stamp(x+2,13,paired_tip)
            if re.search('spider|hydra|demon',name):
                stamp(x+4,1,'..ht/.h/t')
                stamp(x+4,12,'t/.h/..ht')
            stamp(x+(10 if style=='Crossbow' else 6),6,clasp)
        elif style=='Linked weight':
            stamp(10,8,('t./.e','tt/.h','.t/he','h./et','e./.h','.h/ht')[v%6])
            if u%3==0:stamp(4,8,'h/t')
            if 'triple' in name:
                stamp(0,1,'.h./ghb/hbs/.s')
                stamp(5,10,'t../ght/hbs/.s')
            if 'spike' in name or 'weighted' in name:stamp(8,6,'t.....t/..../..../..../t.....t')
        elif style=='Orb':
            if re.search(r'stone|brick|granite|concrete|mineral',name):stamp(5,5,'..s./.s/s.s/...s../....s')
            elif re.search('foam|liquid|glass|bubble',name):stamp(3,8,'h...bbs/.hhh...hhh')
            elif re.search('spik|spine',name):stamp(0,8,'ht............th')
            else:stamp(5+u%2,6+w%3,crest if relic else clasp)
            if re.search('spike|spined',name):
                stamp(0,8,'gt............tg/./././././.......s/.......s')
                paired(2,3,'g/.h/..h')
            stamp(7+(v%3),11,('ff./.f.', '.ff', '.f/f', 'hh/.h','h.h')[z%5])
            if v%3==1:stamp(7,y,'gh/..t')
            if v%3==2:stamp(5,y,'ht/.t')
        elif style=='Interlocked links':
            # Bevel each ring along its outside edge, preserving two holes.
            stamp(4,6,('...g/...gh/..gh/.ht/tt','...g/...gh/..th/.hb/ht',
                       '...t/...gh/..hh/.ts/tt','...h/...ht/..gh/.hs/ts')[u%4])
            stamp(1,11,('ht/bs','ht/.s','.h/tb','g/ht','th/bh','bh/tt','ht/ts')[v%7])
            stamp(12,2,('gt/ts','gs/bs','ht/ts','th/tb','hb/.t','hs/ht','ht/.t')[w%7])
            stamp(2,13,('h/.t','s/.t','gh/.t','th/.t','ht/.t')[z%5])
            if 'hostage' in name or 'shackle' in name:stamp(9,1,'.httth/hh...bs/ht...bs/tt...bs/.t...bs/..tttt')
            if 'spiked' in name:stamp(4,2,'....h/....hb/..gt/....h/..../..../..../.....st/.....h')
        elif style in ('Tasselled lash','Jointed rods','Coil','Sling'):
            if style=='Jointed rods':
                paired(2,y+5+u%4,'ttt/sss')
                paired(2,y+2,('ht/ts','hb/st','tt','t/s/g')[w%4])
            elif style=='Coil':
                stamp(1,12,clasp)
                stamp(2,5,('h/ht','b/h','t/b','g/h','h/h','h/b','bt/h','h/t')[u%8])
                stamp(11,3,('ht/.b','hb/.t','gt/.h','tb/.h','h/.h','t/.t','g/.h')[z%7])
            elif style=='Tasselled lash':stamp(4,8,clasp)
            else:stamp(6,9,clasp)
        elif style in ('Cartridge emblem','Fantasy sidearm','Fantasy longarm'):
            stamp(3+u%3,6+(v&1),('te/td','te','eh','.ht','..h/.tg','tt/.e','be/.h')[w%7])
        elif style in ('long beam','glow blade','double beam','double glow blade'):
            double='double' in style
            if double:stamp(6,6,clasp)
            else:stamp(3,10,clasp)
            j=(u%3)+(3 if double else 5)
            stamp(13-j,1+j,('.g/b.','gh/h.','h./.b','g./hh','.b/hb')[w%5])
        elif style in ('horn','Hunting horn'):
            if style=='horn':
                stamp(3,11,('ht/..s','t./.ht','gt/.th','tt/.ht','ht/.h','ht/..t','th/..t')[u%7])
                stamp(6,7,('ht/.t','gh/.t','hh/.t','ht/.h','tt/.h','tg/.t','bh/.t')[v%7])
                stamp(9,4,('ht/.t','gh/.t','hh/.t','ht/.h','tt/.h','tg/.t','bh/.t')[w%7])
                stamp(2,10,'hQP/..QQ')
                stamp(6,7,'hQP/..Q')
                stamp(9,4,'hQ/.P')
            else:stamp(4+u%3,8,clasp)
            if w%2 and style=='Hunting horn':stamp(1,3,'tt/..h')
        elif style=='flute':
            stamp(3,10,('th/.t','ht/.h','gh/.t','tt/.t','gt/.h','ht/.t','gh/.h')[u%7])
            stamp(10,2,('ht/.s','th/.t','gh/.t','tt/.h','gt/.t')[v%5])
            for i in range(5,12,2):stamp(i,14-i,'A')
        elif style=='can opener':
            stamp(7,6,('th/.t','ht/.h','gh/.t','tt/.t','gt/.h','ht/.t','gh/.h')[u%7])
            if 'laser' in name:stamp(12,5,'H/N/H')
        elif style=='iron hook':stamp(9,5,'ht/gb/hb')
        elif style=='secret key':stamp(7,8,'ht/hs')
        elif style=='laserxbow':stamp(8,6,clasp)
        elif style=='Hydrant':stamp(7,8,'Nt/ts')
        elif style in ('Star','Wheel','Spherical pickup'):
            stamp(6,6,clasp)
            if style=='Star':
                stamp(8,5,('tg','bb','.s','hh','tb','e.','b./.b')[w%7])
                if 'cubic' in name:paired(2,3,'tb/tb')
            if style=='Wheel':
                if u%3:paired(3,6,'t/t')
                if z%3:stamp(7,3,'g/t')
                if 'saw' in name:paired(1,2,'g/.g/././././././h')
        elif style in ('Claw set','Knuckle guard'):
            stamp(6,y+5,clasp)
            if w%3:paired(3,8,'th')
            if v%3:stamp(6,12,'tht')
            if 'knuckle' in name:stamp(3,6,('t.t.t.t','h...h..h','h.t....t')[z%3])
        elif style=='splash of venom':
            stamp(4+u%4,8+z%2,('gh/.h','g/.hg','sh/hh','hf/h','ghh/h','he/.s')[v%6])
        elif style=='crossed bones':
            if relic:stamp(6,3,clasp)
        elif style=='Canopy':
            stamp(5+u%2,3,clasp)
        elif style=='Rocket emblem':
            stamp(7,5,clasp)
            if 'torpedo' in name:stamp(2,8,'ht/tb')
            elif 'brick' in name:stamp(9,4,'sss/..s')
        elif style=='stethoscope':
            stamp(10,10,clasp)
        elif style=='whistle':
            stamp(7,5,('ht/..s', 'h./.tt', 'tg', 'th/..h','t.t/..t')[v%5])
        elif style=='Fang':
            if 'sharp' in name:stamp(9,1,'h/b/b')
            stamp(6,3,('.g/gh', '.h/h.', 'hg/.h','h.h/.g','g/.g','hg/g')[v%6])
        elif style=='Returning crescent':
            stamp(6,5,clasp)
            if 'bat' in name:stamp(7,1,'t....t/h..th/..bb')
        elif style=='glass orb':
            stamp(5+u%2,5+v%3,clasp if not relic else crest)
        elif style=='leash':
            stamp(2,3,clasp)
        elif style=='blindfold':
            stamp(5+u%3,7,clasp)
        elif style=='saddle':
            stamp(5+u%2,6+v%2,clasp)
            stamp(8,4,('htt','.tt','ht/.t','tt/.h','.h/t.')[w%5])
            stamp(3,3,('ht/t','bt/.t','ts/.h','hb/ts','t/.h')[z%5])
            if 'barding' in name:stamp(2,6,'tttt/hbtb/tbt/ts')
        elif style in ('arched chest','fitted case','drawstring sack','gauntlet'):
            stamp(5+u%2,6+v%3,crest if relic else clasp)
        elif style in ('skull key','key'):
            stamp(5,7,('ht/.t','t./.h','h./.t','h./.h')[u%4])
        return True
    return False

def _relight(p, n):
    """Re-sculpt an existing shape. Keep the veins, seeds, labels and cutouts
    of small illustrated provisions. Add a distinct light edge and a bevel."""
    out=list(p)
    for i,c in enumerate(p):
        if c in 'AM':continue
        x,y=i%16,i//16
        top=y<1 or p[i-16] in 'AM'
        left=x<1 or p[i-1] in 'AM'
        bottom=y==15 or p[i+16] in 'AM'
        right=x==15 or p[i+1] in 'AM'
        high, shade, refl=_RAMPS[c]
        if (top and left) and (x+y<13):out[i]='N' if c not in 'NYJDKS' else 'L' if c!='N' else 'N'
        elif (top or left) and x+y<12+(n%3):out[i]=high
        elif (bottom or right) and x+y>16 and not (top or left):out[i]=shade
        elif right and y>=7 and y<=9:out[i]=refl
    if ''.join(out)==p:
        # Small irregular pieces can have only a single light-facing point.
        top=min((i for i,c in enumerate(p) if c not in 'AM'),key=lambda i:i%16+i//16,default=None)
        if top is not None:out[top]='N' if p[top]!='N' else 'Z'
    return out

def _jewel(c, sign, table, seed):
    """Seat a relic's engraving on the stock, or float one *complete*
    ornament in the negative space. Never cut off half an emblem."""
    pattern=_DEVICE[sign].split('/')
    small=_CLASPS[(seed>>43)%len(_CLASPS)].split('/')
    for option in (pattern,small):
        w=max(map(len,option))
        h=len(option)
        left,top=15-w,15-h
        options=[(1,1),(left,1),(1,top),(left,top),
                 (0,0),(left+1,0),(0,top+1),(left+1,top+1)]
        positions=[]
        for x,y in options:
            coords=[(y+j)*16+x+i for j,row in enumerate(option) for i,s in enumerate(row) if s!='.']
            if all(c.p[i]=='M' for i in coords):
                positions.append((x,y))
        if positions:
            x,y=positions[(seed>>8)%len(positions)]
            c.stamp(x,y,'/'.join(option).translate(table))
            return True
    # No unoccupied corner on a full breastplate or an outspread wing.
    # Work the stone into a solid panel, without disturbing the silhouette.
    choices=[]
    for x,y in ((4,4),(5,7),(7,5),(6,6),(7,9),(3,6),(8,8),(6,10)):
        if all(c.p[16*(y+j)+x+i] not in 'MA' for i in range(3) for j in range(3)):
            choices.append((x,y))
    if choices:
        x,y=choices[(seed>>21)%len(choices)]
        c.stamp(x,y,'/'.join(small).translate(table))

def _legacy_stock(family, label, base, p, meta, form, emblem):
    """Recover a small illustrated item's exact outline before decoration.

    The original corner mark can touch the object. Only remove it when
    replaying the old drawing reproduces every source pixel, so straps,
    keys and loose pieces of the actual item survive.
    """
    from items import code, draw, repair
    from relics import _SIGNS as signs, _stamp
    sign=emblem.split(' ')[0]
    inks=list(meta['inks'])
    if not inks or sign not in signs:return None
    seed=code('\0'.join((family,base,label,'0')))
    for model in dict.fromkeys((base,form)):
        try:bare,_=draw(family,model,inks,seed)
        except (KeyError,ValueError,IndexError):continue
        for plate in (bare,repair(bare,inks)):
            if _stamp(plate,sign,seed,inks)==p:
                stock=Canvas()
                stock.p=list(plate)
                return stock

def paint(family,label,base,p,meta,kind,trial=0,in_hand=None):
    """Return the raster and its public grip/shape description."""
    if family not in FAMILIES:return None
    relic=kind=='artifact'
    physical=(base if relic and base else label).casefold()
    if relic and 'tinfoil' in label.casefold() and 'cornuthaum' in physical:
        physical='tinfoil '+physical
    form,_,emblem=meta['form'].partition(' / ')
    style=_style(family,physical,form)
    text=label.casefold() if relic else physical
    key='\0'.join((family,label,base if kind!='visible' else '',kind,str(trial)))
    seed=int.from_bytes(sha256(key.encode('utf8')).digest()[:8],'big')
    sign=_symbol(text,emblem.split(' ')[0],seed)
    requires=(color_words('artifact' if relic else family,label)
              if kind!='known' else list(meta['inks']) if meta.get('basis')=='label' else [])
    inks=requires or list(meta['inks']) or ['P']
    table=_ink(text,inks,seed,sign)
    c=Canvas()
    carved=_carve(c,table,seed,sign,style,physical,relic)
    if not carved:c.p=_relight(p,seed)
    stock=None
    if relic and not carved and in_hand is not None:
        stock=_legacy_stock(family,label,base,p,meta,form,emblem)
    if relic and carved:
        # Full faces already have a large, purpose-made engraving.
        if style not in _BODY or style in ('Helmet','Visored helmet','Loose scales','Trousers'):
            # Keep the unadorned silhouette for the held layer. A detached
            # heraldic device can share a black edge with the stock after
            # outlining and is then impossible to separate by flood fill.
            before=list(c.p)
            if _jewel(c,sign,table,seed) and in_hand is not None:
                stock=Canvas()
                stock.p=before
                _border(stock)
    if carved:_border(c)
    # Retain the relief under striped enamel. Keep the original highlight,
    # base and shadow roles even where a color band crosses a seam.
    if len(inks)>3:
        positions=[i for i,a in enumerate(c.p) if a not in 'MAN']
        highlight,shadow,trim='hst'.translate(table)
        for j,i in enumerate(positions):
            tone=inks[len(inks)*j//len(positions)]
            if c.p[i]==highlight:c.p[i]=_RAMPS[tone][0]
            elif c.p[i]==shadow:c.p[i]=_RAMPS[tone][1]
            elif c.p[i]==trim:c.p[i]='O' if tone!='H' else 'X'
            else:c.p[i]=tone
    # Keep named paints dominant over the polished diagonal of a blade.
    if style in _BLADES and requires:
        b,h='bh'.translate(table)
        body=requires[0]
        needed=19-c.p.count(body)
        for i,pigment in enumerate(c.p):
            if needed<=0:break
            x,y=i%16,i//16
            if x>=5 and x+y<=16 and pigment in (h,b) and pigment!=body:
                c.p[i]=body
                needed-=1
    out=c.tile()
    if requires and min(out.count(col) for col in requires)<2:
        from items import repair
        out=repair(out,requires)
    newform={'Foil cap':'Conical hat','Halberd':'Crescent pole axe',
             'Morning star':'Knobbed mace','Pike':'Lance','Twin axe':'Flared axe',
             'Hunting horn':'horn','Flask':form,'fitted case':form}.get(style,style)
    # Equipment slots use only the visible form to select their grip.
    if relic:newform+=' / '+sign+' emblem'
    if stock is not None:
        # Preserve the final enamels inside the stock, including named
        # colors, and restore the true contour wherever the emblem touched.
        copy=''.join(a if a in 'MA' else b for a,b in zip(stock.p,out))
        if copy!=out and copy.strip('M'):in_hand.append(copy)
    return out,newform
