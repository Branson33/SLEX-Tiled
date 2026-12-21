"""Sixteen-pixel designs for the enchanter, scribe and lapidary.

The only inputs to a visible design are its appearance and surface pigment.
No object ID, spell name, adjacent table entry or discovery state is consulted.
All coordinates are native pixels.  Templates use . for air, lowercase for
material ramps, and capitals for the fixed inks in pigment.py.
"""
from hashlib import blake2s
import re

from pigment import color_words
from jewels import _CUTS, _CODES

FAMILIES = {'ring', 'amulet', 'implant', 'wand', 'potion', 'scroll', 'spbook', 'gem'}

# Shadow, local colour, reflected light, specular. Small ramps keep the
# silhouette readable against both pale floor tiles and very dark corridors.
_LIGHT = {
    'A':'RAPZ', 'B':'EBZN', 'C':'YCXH', 'D':'YDCU', 'E':'SEBZ',
    'F':'VFGW', 'G':'FGHN', 'H':'XHON', 'I':'SIUN',
    'J':'RJKO', 'K':'JKXL', 'L':'KLON', 'N':'PNZN', 'O':'QOLN',
    'P':'RPZN', 'Q':'RQON', 'R':'ARQP', 'S':'ASTU', 'T':'STUN',
    'U':'TULN', 'V':'RVWZ', 'W':'VWZN', 'X':'KXHN', 'Y':'AYDU',
    'Z':'PZNN'
}
_METALS = ('JXON','RPZN','JXHN','APWZ','RQLN','YKLO')
_ROSETTES = {
    'star':('..a../..a../aabaa/.aaa./a...a', 'star stars starry sky stellar starlight starlit astral cosmic holy saintly blessed celestial shining bright glowing'),
    'comet':('...aa/..aaa/..aa./.a.../a....','speed fast urgent acceleration fleet quick quickening turbo swift sprint nimble brisk'),
    'heart':('.a.a./abaaa/aaaaa/.aaa./..a..','love heart blood life lively health heal vital vigor remedy healing regeneration recovery affectionate amorous adorable healthstone'),
    'wave':('.aaa./a...a/a.aa./a..../.aaaa','ocean wave sea whirl pool water river marine wet rain wetness flowing sailor'),
    'drop':('..a../..a../.aaa./abaaa/.aaa.','thirst thirsting dehydration dehydrating bleeding tear scarlet drop liquid waterdrop watery tears wine wet'),
    'moon':('..aaa/.aa../aa.../.aa../..aaa','night nightfall moon lunate lunar crescent dream dreams sleep sleepstone dark dusk midnight evening shadows sandman darkness darkmode'),
    'sun':('a.a.a/.aaa./.aba./.aaa./a.a.a','radiance radiant blinding sun light day dawn clear sunny lighted illumination glare beam flash'),
    'snow':('a.a.a/.aaa./aabaa/.aaa./a.a.a','snow frost glacial winter freezing hibernal boreal ice icy frozen polar snowflake cold chilled cool'),
    'flame':('..a../..aa./.aaa./aabaa/.aba.','fire fiery inferno flame flames flaming burn burning heat hot coal ember smoldering infernal hell volcano volcanic lava'),
    'bolt':('..aa./.aa../aaaaa/..aa./.a...','electric power powered thunder storm lightning electricity shock arcing crackling crackle energy energizing discharge spark sparks explosion exploding'),
    'tree':('..a../.aaa./..a../aaaaa/..a..','trees tree forest pine fir wilderness jungle wood woods growth'),
    'leaf':('...aa/.aaab/.aaba/.aba./a....','flower green plant herb leaf tea vine garden branch herbal creeping clover'),
    'skull':('.aaa./aaaaa/ababa/.aaa./.a.a.','death lethal dead deadly bone skull horror undead poison killer ghost ghostly cursed curse pestilent plague dying killer doom'),
    'shield':('aaaaa/abbaa/abbaa/.aaa./..a..','guard shield warrior armor armored defence defense ward warded protection protect protective resistance resisting fortified shell stalwart'),
    'sword':('....a/...a./a.a../.a.../a.a..','sword swords blade edged sharp attack melee slayer knife martial aggressive fight fighting damage striking'),
    'bow':('aaaa./...aa/..a.a/.a..a/a...a','bow arrow shot shooting archery ranged accuracy precision'),
    'eye':('...../.aaa./a.b.a/.aaa./.....','eye eyes sight saw see seen look visible seeing invisible vision visionary allseeing omniscient detection detect seer eyelet'),
    'key':('.aa../a..a./.aa../..aa./..aaa','key lock locked unlocking unlocking treasure secret hidden security stealth door'),
    'voice':('..a../.aa.b/aaa.b/.aa.b/..a..','audio sound sounds resounding voice music loud screaming speaking cry yelling shouting wailing calling noise echo echoing resonant'),
    'note':('..aaa/..a.a/..a.a/aaa.a/aa.aa','musical singing tone notes song bard musician'),
    'rain':('.aa../aaaaa/...../.a.a./a.a..','rainy weather atmosphere clouds fog mist stormy cloud cloudy overcast foggy'),
    'cross':('..a../..a../aaaaa/..a../..a..','cross positive cure plus healing prayer sacred divine christian health hospital'),
    'trefoil':('aa.aa/.a.a./..b../.aaa./.aaa.','radiation atomic nuclear radioactive fallout contamination toxic noxious infectious decay'),
    'warning':('..a../..a../..a../...../..b..','error lag warning alarm glitch bug confusion dizzy danger panic trouble failure ominous crash'),
    'loop':('...../.a.a./a.a.a/.a.a./.....','infinity infinite everlasting unending unlimited eternal continuous perpetual eternity endless'),
    'clock':('.aaa./a.a.a/a.baa/a...a/.aaa.','clock time age delayed timing delay duration turn minute tomorrow watch'),
    'gear':('.a.a./aabaa/.b.b./aabaa/.a.a.','gear geared clockwork mechanical mechanism metal steel machine gadget technical tech automatic device'),
    'helm':('.aaa./aaaaa/a.a.a/a.a.a/..a..','helmet guard knight champion helm soldier hero combat'),
    'sketch':('..aaa/.a..a/a.a.a/a.aa./a....','magic wizard magical spell wizardry rune runed arcane mana manastone charm sorcery occult mystic spellcaster'),
    'arrow':('..a../.aaa./a.a.a/..a../..a..','north up upper ascension raised'),
    'spiral':('aaaaa/a...a/a.a.a/a.aaa/aa...','chaos chaoscradle spiral swirling swirly crooked twisted swirl distorted'),
    'wing':('...aa/.aaa./aaaaa/aaa../a....','wing wings air sky feather flight fly flying flying airborne aerial wind speed'),
    'blade':('....a/...aa/..aa./.aa../a....','weapon sword blades blade deadly lethality'),
    'mountain':('..a../.aba./.a.a./a...a/aaaaa','mountain peak cave volcanic mountainous rocky rock rockstone'),
    'paw':('a.a.a/a.a.a/..a../.aaa./.aaa.','dog animal beast pet pets canine feline cat wolf tiger feral vulpine'),
    'crown':('a.a.a/aa.aa/aaaaa/...../aaaaa','royal king queen emperor prince princess crown supreme noble regal throne boss lord mistress god goddess'),
    'scale':('..a../aaaaa/a.a.a/b.a.b/.aaa.','balance justice trade merchant bargaining weight load loadstone burden heavy burdened'),
    'rays':('.a.a./a...a/..b../a...a/.a.a.','focus lightness focus precise target bullseye aim exact direct direction'),
    'cards':('aaaaa/a.a.a/aa.aa/a.a.a/aaaaa','cards book knowledge mind mnemonic intelligence memory tablet scroll information learning'),
    'root':('..a../a.a.a/.aaa./..a../.a.a.','root strength strong power forceful muscular might mighty brutal tireless athletic'),
    'gem':('.aaa./a.b.a/.aba./..a../.....','rich money gold rich jewel wealth prize valuable gems riches treasure'),
    'luck':('.a.a./aabaa/.aaa./aabaa/.a.a.','lucky luck luckstone chance favor fortune fortunate clover'),
    'fang':('aaaaa/.a.aa/.aaa./.aa../.a...','fang bite teeth tooth dragon wyrm reptilian serpent snake viper'),
    'bug':('a...a/.aaa./aabaa/.aaa./a.a.a','insect spider ant scorpion beetle bug'),
    'castle':('a.a.a/aaaaa/.aaa./.aba./aabaa','fortress dungeon room kingdom castle tower city fort stronghold walls'),
    'path':('..aaa/..a../.aa../.a.../aa...','ground map stairs road room floor level dungeon path passage stonewall maze terrain'),
    'battery':('..a../aaaaa/a.b.a/abbba/aaaaa','battery charge charged charging power energy'),
    'dice':('aaaaa/aa..a/a.a.a/a..aa/aaaaa','dice gambling game chance luck dice'),
    'flag':('aaaa./a.baa/aaaa./a..../a....','flag victory winning victory triumphant win leader'),
    'bird':('a...a/aa.aa/.aaa./..b../..a..','dove bird eagle hawk flying wings peace'),
    'tide':('..a../.a.a./a...a/..a../.a.a.','speed wave boost acceleration victory'),
    'atom':('a...a/.a.a./..b../.a.a./a...a','crossed weapon swords crossfire deflect'),
    'sign':('..a../.a.a./.aba./.a.a./..a..','seal sign symbol signet shield band glyph'),
    'check':('a.a.a/.a.a./a.a.a/.a.a./a.a.a','checkerboard plaid checked checkered chess'),
    'grid':('.a.a./aaaaa/.a.a./aaaaa/.a.a.','grid lattice woven line number counting square'),
    'hook':('..aa./...a./...a./a..a./.aa..','fishing hook hooked curve'),
    'hourglass':('aaaaa/.a.a./..b../.aaa./aaaaa','time hourglass timeless quickslow stasis sand clock'),
    'question':('.aaa./....a/..aa./...../..a..','question quiz mystery mysterious unknown doubt unidentify confusion')
}
# Additional runes for identified SLEX stones and the machine implants.
_ROSETTES.update({
    'mouse':('.aaa./a.aba/aaaaa/a...a/.aaa.','mouse click pointer'),
    'portrait':('aaaaa/a.b.a/a...a/abbba/aaaaa','portrait image picture display'),
    'pack':('.aaa./a...a/aaaaa/a.b.a/aaaaa','pack bag inventory carried sack'),
    'speaker':('..a.a/.a.a./aa.../.a.a./..a.a','deaf deafness quiet mute muteness silence silent'),
    'chain':('...aa/..a.a/.aba./a.a../aa...','chain binding link bound'),
    'book':('aa.aa/a.a.a/a.a.a/a.a.a/aa.aa','codex tome grimoire book pages script scroll'),
    'glove':('.a.a./.aaaa/aaaaa/.aaaa/..aa.','hand arm fist glove'),
    'anvil':('aaaaa/.aaa./..a../.aaa./aaaaa','forge forging smith repair whetstone hardening'),
    'apple':('..a.a/.aba./aaaaa/aaaaa/.a.a.','food apple hunger nutrition fruit starving starvation eater'),
    'trap':('a.a.a/a...a/a...a/.aaa./..a..','trap traps snare trapped'),
    'tower':('a.a.a/aaaaa/.aaa./.a.a./.a.a.','tower bossfight defence dungeon'),
    'sparks':('..a.a/a.ba./.aaa./a.ba./..a.a','burst blast destruction explosion explode'),
    'mirror':('.aaa./a..ba/a.ba./.aaa./..a..','mirror reflective reflection'),
    'North Star':('..a../.aba./aabaa/.aba./..a..','starlightstone quasar'),
    'hour':('aaaaa/.aba./..a../.a.a./aaaaa','cooldown'),
    'axe':('..a../..aaa/b.aaa/.abb./a.aa.','axe hatchet chops chopping chop'),
    'luck knot':('a.a.a/.aba./ab.ba/.aba./a.a.a','luckstone'),
    'banner':('aaaaa/abbaa/aaaaa/aa.aa/a...a','flag banner heraldry'),
    'wand':('.a.a./..b../.a.a./.a.../a....','incantation wand staff device'),
    'steps':('....a/...aa/..aa./.aa../aa...','stair steps stairway ladder'),
    'turn':('.aa.a/a..aa/a.aaa/a..../.aaa.','rotation clockwise turn'),
    'return':('a.aa./aa..a/aaa.a/....a/.aaa.','counterclockwise return undo'),
    'pause':('aa.aa/aa.aa/aa.aa/aa.aa/aa.aa','pause interruption stop'),
    'swap':('...a./aaaaa/...../aaaaa/.a...','swap exchange shuffling switch'),
    'pawn':('..a../.aaa./..a../.aaa./aaaaa','pawn chess bishop'),
    'coin':('.aaa./a.a.a/ababa/a.a.a/.aaa.','bank merchant coins money trade'),
    'door':('aaaaa/a.aaa/a.aba/a.aaa/a...a','door doorning'),
    'ward':('.aaa./a.b.a/abbba/.aba./..a..','sacred holy priest'),
    'reticle':('.aaa./a.a.a/ab.ba/a.a.a/.aaa.','gun target laser aiming'),
    'pathfinder':('...aa/..aba/.aba./aba../aa...','directional explorer exploring'),
    'music':('..aaa/..a.a/..a.a/aaa.a/aa.aa','musical treble'),
    'flask':('.aaa./..a../.a.a./abbba/aaaaa','potion chemistry boiling flask'),
    'shielding':('aaaaa/a...a/ab.ba/.aba./..a..','impervious protected defence'),
    'hour hand':('.aaa./a.a.a/a.aaa/a...a/.aaa.','timer hour'),
    'ribbon':('.aaa./a...a/.aaa./.a.a./a...a','seal insignia ribbon medal rank'),
    'meteor':('..aaa/.a.a./aba../aa.../a....','sky meteor celestial'),
    'blade tip':('....a/...aa/..a.a/.a.a./aaa..','spear lance dagger'),
    'scales':('..a../aaaaa/a.a.a/b.a.b/.aaa.','law judgment justice'),
})
_WORDS = {}
for _icon, (_, _terms) in _ROSETTES.items():
    for _word in _terms.split():
        _WORDS.setdefault(_word, _icon)
_ICONS = tuple(_ROSETTES)

def _symbol(label, h):
    words = re.findall('[a-z]+', label)
    return next((_WORDS[w] for w in words if w in _WORDS), _ICONS[h % len(_ICONS)])


class _Tile:
    def __init__(self, hues, seed, relic):
        self.hue = hues[0]
        self.hues = hues
        self.h = seed
        self.relic = relic
        self.base = _LIGHT[self.hue]
        self.metal = 'JXHN' if relic else _METALS[seed[3] % len(_METALS)]
        self.ink = 'A' if self.hue in 'BCGHILNOPQUWXZ' else 'N'
        self.face = ['M'] * 256

    def put(self, x, y, c):
        if 0 <= x < 16 and 0 <= y < 16:
            self.face[x+16*y] = c

    def stamp(self, x, y, rows, colors=''):
        if isinstance(rows, str):
            rows = rows.split('/')
        for j, row in enumerate(rows, y):
            for i, c in enumerate(row, x):
                if c!='.':
                    self.put(i, j, colors[ord(c)-97] if c.islower() else c)

    def seal(self, x, y, sigil, ink=None):
        self.stamp(x, y, _ROSETTES[sigil][0], ink or
                   (self.ink+('Y' if self.ink=='A' else 'X')))

    def inlay(self, x, y, w, height):
        # Colour a single material before adding lettering, metalwork or
        # an emblem. Filtering the entire finished icon hid those details.
        if len(self.hues)<3:
            return
        surface=[i+16*j for j in range(y,y+height) for i in range(x,x+w)
                 if self.face[i+16*j] in self.base[:3]]
        surface.sort(key=lambda i:(i%16+i//16,i))
        for j,i in enumerate(surface):
            self.face[i]=self.hues[j*len(self.hues)//len(surface)]

    def finish(self):
        # One shared contour after assembling every layer. Keep slots in
        # bands, chain links and forked terminals open.
        p = self.face
        for i, c in enumerate(tuple(p)):
            if c=='M':
                continue
            x, y = i%16, i//16
            for j in (i-1 if x else i, i+1 if x<15 else i, i-16 if y else i, i+16 if y<15 else i):
                if p[j]=='M':
                    p[j]='A'
        return ''.join(p)


# The visible gems are a deliberately small set of shared clues. Keep the
# cuts distinct even when the source defines two different blues.
_CUTS_GEM = {
 'white': '...ZZNNPP/..ZNZZNZPP/.ZNZNNNZZPP/ZPZPPZPPZPBP/.PZPPZZPPPZ/..PZPZZPPZ/...PPZZPP/....PZZP/.....ZP',
 'blue': '....NNZZ/...NZBBBE/..NZBBESEE/.ZZBEEESSE/..BEEESSSS/...BEESSSE/....BEESB/.....BZB',
 'violet':'.....N/....NTT/...NUTTS/..NUTTSTS/.UTTTSTTTS/NTTTSTTTSS/.TTSTTTSS/..STTTSU/...STTU/....TU/.....T',
 'pink':'..UU....UU/.UNNU..UULU/UNLUUUUUUUST/ULUUUUUUUUST/UUUUUUUUSTTT/.UUUUUTTSTT/..UUUTTTST/...UUTTST/....UUTU/.....UT',
 'red':'...XUUCDDD/..UNNCDDDDY/.UUXCDDYDDY/CCCDDYYYYYY/DDDDYDDDDYC/.DDDYYYYYC/..DDYYYYC/...DYYYC/....DYC/.....C',
 'dark blue':'...BEEEB/..BZBBESE/.BNEEESSEE/BNBEESSEES/ZBEEESSSES/BEEESSSSSS/.EESSSSSE/..ESSSEE/...EEEB',
 'orange':'...XLNXX/..XNHXCCK/.XHHXXCCCK/HXXCCKKKCK/XCCCKCCCKK/.CCCKCCKK/..CKKKKK/...KKCX',
 'black':'....PR/..PPQQRR/.QNQRRRAA/QPRAAARRAA/PRAAAARAAR/RAAAAARARR/.RAAARRAQ/..RAARRP/....RP',
 'green':'....GGN/..GGNNGW/.GWGGGFFG/.NGFFFFVFV/GWFFFFFVVF/GFFGGFVVVF/.VFVVVVVG/..VFVFFG/...VFFG',
 'radiant':'.....N/....NHG/...NHGGW/..NHGGWFG/.HGGGWFGFG/NHGGWFGFFGH/.HGWFGFFGH/..GWFFFGH/...WFFGH/....FGH/.....H',
 'yellow':'...NHXHXX/..NHHXHHXK/.NHHXHHHXKK/HHHXXXXXKKKK/.XKHHHHXXKK/..KXHHXXKK/...KXXXKK/....KXKK/.....XK',
 'yellowish brown':'..HHHHXXXX/.NHXXKKKKKJ/HXJJJJJJJKJ/XKJKKKKJJKJ/XKJKKKKJJKJ/XKJKKKKJJKJ/KKJJJJJJJXJ/.KKXXXXXXJ/..JJJJJJJ',
 'cyan':'...ZNNZZ/..ZNNZZWW/.ZWWZWWWVV/ZWVVWWVVWVV/.VVWWWWVVV/..VWWWWVV/...VWZVV/....VZV/.....W',
 'teal':'......NZ/....ZZWWV/..ZZWWVVV/.NWWVVVVR/.WVVVVVVR/WVVWVVVRR/WVWWVVRR/VWVVVVR/.VVRR',
 'gray':'....OOQQ/...NOQQQQR/..OQQQQQRRR/.OQQQQQQRRR/PQQQQQQRRRR/PQQQQRRRRR/.QPRRRRRR/..PRRRRP',
 'rock':'......OOQQ/...OOOQQQRR/..OQQPQQRRR/.QQPQQQRRRR/..RRRPRRRR/.....RRRR'
}
_STONES = (
    '....dccc/...dcccccc/..dccbbbbba/.ccbbbbbbbb/.cbbbbbbbbba/cbbbbbbbbbaa/cbabbbbbbbaa/bbbbbbbbbaa/abbbbbbaaaa/.aaaaaaa',
    '...cddccc/..dccbbbbc/.dcbbbbbbbaa/.cbbbbbbbbbba/.cbbbbbbbbbaa/.bbbbbbbbbaa/bbbbbbbbbba/bcbbbbbbbaa/bbbbbbbbaaa/abbbbaaaaa/..aaaaa',
    '......ddcc/....dccbbca/..dccbbbbbaa/.dcbbbbbbbaa/.cbbbbbbbbbba/cbbbbbbbbbaaa/cbbbbbbbbbaaa/bbbbbbbbbaaa/abbbbbbbbaa/..baaaaaaa/....aaa',
    '..ddcccccc/.dccbbbbbba/dcbbbbbbbbba/cbbbbbbbbbba/cbbbbbbbbbba/bbbbbbbbbbba/abbbbbbbbbaa/.bbbbbbbbba/.abbbbbbbaa/..aabbbbbaa/.....aaaaaa',
    '...cccc/..dcccccca/.dcbbbbbbaa/dcbbbbbbbbba/cbbbbbbbbbaa/cbbbbbbbbbaa/cbbbbbbbbbaa/bbbbbbbbbbaa/babbbbbbbaa/.bbbbaaaaa/..aaaaa',
    '......cccc/...ddcbcca/..dccbbbbba/.dcbbbbbbbaa/.cbbbbbbbba/cbbbbbbbbbaa/cbbbbbbbbbaa/bbbbbbbbbaaa/abbbbbabbaaa/.bbbaaaaaa/..aaa'
)
_BRILLIANTS=(
    '..ddcccccc/.dcccddccca/dcaaacccaaa/.baacbbbaa/..babbbaa/...babaa/....baa/.....a',
    '....ddd/...dcbbc/..dcbbcba/.dcbbccbaa/dcbbbcbaaaa/.cbbacbaaa/..cbacbaa/...baaba/....baa/.....a',
    '...ddcccc/..dcbbbcca/.dcbddcbbba/dccccccccbaa/.baabbbbaaa/..baabbaaa/...baabaa/....baaa/.....aa',
    '...ddcccc/..dcbbcbba/.dcbabbabaa/dcbabccbabaa/.cbabccbaaa/..cbabbaba/...bbabaa/....abaa/.....aa'
)
_MINERALS={
    'steel slug':'.......dcc/......dcbba/.....dccbba/....dccbbaa/...dccbbaa/..ddcbbaa/.dcccbaa/cbaabaa/cbbbaa/.aaa',
    'junk metal':'....d../...dba...dc/..dcbba.dba/.dcaaba.cba/.ba..aa/cba...aaabc/aa.dcccbbaa/..cbbbbba/..baaabaaa/....aaa',
    'pointy shell':'........d/.......db/......dcb/.....dcba/....dcaab/...ddccbaa/..dccbbaaa/.dccaaaab/dccbbbbaa/cbbabbaa/..aaaaa',
    'flint':'.........d/.......dcb/.....dccba/...dccccaa/..dcbbcbaa/.dcbbbbaa/dcbbbaaba/bbbbaaaba/.aaaaaba',
    'fragment':'.......dc/.....dccb/..dcccaba/.dcbbbaaba/cabcbbbaaa/bbabbbaba/.bbbaaaa/..aaa',
    'nugget':'....ddcc/...dccbbc/.dccbbcbbca/dcbbcbbbaaa/cbbbcbbbbba/bbbabbbbaa/.bbbaaaba/..aa..aa',
    'chunk':'....ddcc...c/...dccbbc.dba/..dcbbbaaabaa/.dcabbbbbbba/dcbbbbbbbaaa/cbbbbbaabba/abbbbaaaaa/.aaaaa',
}
_CUT_STONE = (
    '....dcc/..ddccbb/.dccccbba/dcbbbbbaa/cbbbbbaaa/bbbbaaaab/.baaaabb/..aabb',
    '..ccccccc/.dccccccba/dcbbbbbbaa/.cbbbbbaaa/..cbbbaaa/...cbaaa/....baa/.....a',
    '...ddccc/..dccbbba/.dcbcbbaa/dcbbcbbaaa/cbbbcbbbaa/cbbbcbbbaa/abbbcbbaa/.abbcbaa/..aba/..a',
    '..ddcccccc/.dcccccccba/dcbbbbbbbba/.abbbbbbbaa/..abbbbbaa/...abbbaa/....abaa/.....aa',
    '.ddccccccc/dcbbbbbbba/dcbaaaabba/cbbabcabba/cbbabbabba/cbbaaaabba/cbbbbbbbba/.aaaaaaaa',
    '...dcccc/..dccbbba/.dccccbbba/dccbbbbbbaa/cbbbbbbbaaa/cbbbbbaaaab/.baaaaaabb/..abbbaaa/...baaaa',
    '..ddccc/.ddcccbc/dccbbbbaa/ccbcbbbaa/cbbbcbbaa/cbbbbbbaa/.bbaaaab/..bbaab/...bbb',
    '....dccc/..ddccaba/.dcbbbaba/cbbbbbbaa/.bbaabbbaa/..aabbbbba/...aaabba',
    '....dcc/..dcbba/.dcbbbaa/dcbbbbbaa/cbbbbbbba/cbbbabbbc/.bbabbba/..bbbbc/...aaa',
    '..dccdccc/.dcccbbba/dccbbbbbaa/cbbaaabbba/caabbbbaaa/.abbbbbaa/..bbbbaa/...aaaa',
    '...cdccc/..cdcbbba/.dbbbcbba/cbbbabbbaa/bbbaabbbba/bbaabbbbaa/.aabbbbaa/..bbaaba',
    '.....dc/....dccba/...dcbbca/..dcbbbca/.dcbbacba/dcbbaabaa/cabbaaab/.bbaaa/..aa'
)

def _gleam(a, x, y, tint='ZN'):
    a.stamp(x, y, '.a./aba/.a.', tint)

_ENGRAVING = {
    'luck knot':'luckstone|good fortune|lucky',
    'heart':'healthstone|life saving|longing|mommy|delight|blood loss',
    'sketch':'manastone|spell loss|disenchantment|spell memory|antimagic|miscasting|magic',
    'shielding':'stone of magic resistance|stone of vulnerability|stone of permanence|nonintrinsical|proofloss',
    'moon':'sleepstone|no-light|darkmode|darkhance|elm street',
    'scale':'loadstone|gravation|mean burden|too heavy|weight|carrcap',
    'glove':'touchstone|free hand bug|butterfinger|autopickup|training|anti training',
    'mouse':'right mouse button|autopilot|option',
    'portrait':'display loss|greyout|grayout|gray center|flicker strip',
    'sparks':'auto destruct|blast|container kaboom|destruction|stone of misfiring|antimatter',
    'cards':'memory loss|menu bug|captcha|top line|stone of intrinsic loss|uninformation|automore|infofuck',
    'pack':'inventory loss|inventory size|left inventory|trash|dustbin|filtering',
    'comet':'speedbug|monster speed|fluctuating speed|fast forward|hyper blue|turbodull',
    'book':'superscroller|engraving|bigscript|un-knowledge|book|rememberance|message suppression',
    'question':'unidentify|unlucky|quiz|real lie|choiceless|shrouded identity|pokelie|unfindable',
    'drop':'stone of thirst|dehydrating|gushlush|metabolic|dropbug|dropless|dropcurse',
    'pause':'stone of fainting|lag|interruption|latency|simeout',
    'skull':'stone of cursing|nastycurse|autocurse|evil variant|curseuse|permacurse|blesscurse|nasty|horror|evil patch|killer room|homicide|satan',
    'speaker':'deafness|muteness|disconnect|uncalled',
    'voice':'sound effect|wakeup call|rang call|chatter|monnoise|stuck announcement',
    'music':'sane treble|quaversal',
    'pawn':'bishop|rebel|egostone',
    'spiral':'confusion|rot thirteen|mojibake|chaos terrain|chaoscradle|long screwup|screw|deformatting',
    'grid':'status|statcrease|low stat|stat decay|caps|underlaid',
    'steps':'stairstrap|highlevel|level|antilevel|scaling',
    'eye':'farlook|inviso|un-invis|weak sight|detectation|non-seeing|paranoia',
    'return':'respawn|escape past|counterclockwise|frequentation spawn|recurring spell loss',
    'apple':'starvation|cut nutrition|eater|mulch',
    'swap':'directional swap|changing directive|appearance shuffling|antiswitch|colorshift|miscolor',
    'key':'stealer|steal degrade|covetous|lootcut',
    'warning':'stone of complete fuckup|bad effect|amnesia|unskilled|failure|bad part|completely bad part|really bad|costly failure|nopeskill|skill loss',
    'coin':'bank|highscore|deprovement',
    'path':'map|entire level|dangerous terrain|soiltype',
    'gear':'technique|tech loss|techout|artificial|initialization|tron',
    'wand':'magic device|goldspell|reddam|redinc',
    'trap':'trap creation|trap knowledge|multitrapping|trapwarp',
    'pathfinder':'item-teleporting|giant explorer|stone of no return|have-a-pin',
    'hourglass':'turn limit|time use|spell cooldown',
    'paw':'pethate|pet lashout|petstarve|petscrew|pet ai|wereform|monster glyph',
    'trefoil':'covid|fallout|rotten|weakness',
    'sword':'melee prefix|secret attack|unfair attack|maximum damage|bossfight|stone of hate',
    'arrow':'highscore|feeler gauge|damage meter|elongated',
    'crown':'ubergod|bossgod|too-good-go',
    'check':'checkerboard',
    'bow':'monster multishot|inaccuracy',
    'dice':'exploding dice|stone of difficulty|hard mode',
    'cross':'antiprayer|nonsacred|stone of no return',
    'turn':'clockwise|wrapover',
    'root':'exercise|force|strong',
    'North Star':'starlit sky|starlightstone|quasar',
    'anvil':'whetstone',
}
_GLYPHS={label:key for key,group in _ENGRAVING.items() for label in group.split('|')}


def _jewel(a, name, sigil):
    h = a.h
    clue=a.stock or name
    if clue.endswith(' stone'):
        clue=clue[:-6]
    sigil=_GLYPHS.get(clue,sigil)
    # Distinct physical marks when the clue describes a particular object.
    dedicated = {'free hand bug':'bug', 'recurring spell loss':'loop',
                 'screw':'gear','soiltype':'mountain','unlucky':'dice',
                 'verisiert':'ribbon','stone of permanence':'loop',
                 'magic device':'wand','sane treble':'note'}
    sigil=dedicated.get(clue,sigil)
    if a.relic:
        sigil={'thats derp':'question','trash it!':'pack','wikked neighborhood':'castle',
               'nixbringing':'pause','little flask of perfume':'flask'}.get(name,sigil)
    if name in _CUTS_GEM and not a.relic:
        m = _CUTS_GEM[name]
        rows = m.split('/')
        width = max(map(len, rows))
        a.stamp((16-width)//2, (16-len(rows))//2, rows)
        if name not in ('gray', 'rock'):
            _gleam(a,12,1,'ON')
        return 'Rough stone' if name in ('gray','rock') else 'Faceted gem'
    if 'bone fragment' in name or a.stock=='bone fragment':
        a.stamp(2,2,'........OO/.......NONO/.......NOOOQ/......NOQOO/.....NOQ/....NOQ/...NOQ/.ONOOQ/NOQOQ/OOQOQ/.QOO')
        if a.relic:
            if 'heart' in name:
                a.stamp(6,5,'.DU.UD./DNUDDDD/UDDDDDY/.DDDDY./..DDY../...Y...')
            else:
                a.stamp(5,6,'XX./.HX/.JX')
        return 'Bone fragment'
    ore=next((s for s in _MINERALS if clue.endswith(s)),'')
    if clue.endswith(('clump','unrefined mithril')):
        ore='chunk'
    if ore:
        a.stamp(1+h[0]%2,2+h[1]%2,_MINERALS[ore],a.base)
        a.inlay(1,2,14,12)
        return 'Rough '+ore
    mineral=a.relic and not ('stone' in a.stock or a.stock in ('rock','loadboulder','sling ammo'))
    if mineral or (not a.relic and re.search(r'\b(?:metal|glass|rough|gem|jewel|crystal|ruby|diamond|opal|emerald|sapphire|topaz|pearl)\b',name)):
        cut=_CUT_STONE[h[4]%len(_CUT_STONE)]
        if 'diamond' in clue or 'brilliant' in clue:cut=_BRILLIANTS[h[0]%len(_BRILLIANTS)]
        elif 'crystal' in clue or 'shard' in name:cut=_CUT_STONE[2]
        elif 'jade' in clue or 'emerald' in clue:cut=_CUT_STONE[4]
        elif 'pearl' in clue or 'agate' in clue:cut=_CUT_STONE[5]
        elif 'opal' in clue or 'amber' in clue:cut=_CUT_STONE[6]
        a.stamp(2+h[3]%2, 3+h[5]%2, cut, a.base)
        a.inlay(2,3,13,11)
        _gleam(a, 1+h[6]%3, 1+h[7]%3)
        # Engrave a little rosette into the flat face of a named jewel.
        if a.relic and h[12]%4:
            a.stamp(6,6,('..d/.dc','dc./.d.','d.d/.d.','.d./d.d','dd./..d',
                         '.d./dbd/.d.', 'b.d/.d./d..','d../.d./..d')[h[9]%8],a.base)
    else:
        stone = _STONES[h[0]%len(_STONES)]
        x,y = 2-(h[1]&1),2+(h[2]&1)
        a.stamp(x, y, stone, a.base)
        a.inlay(x,y,13,11)
        # The glyph is inlaid into the face, not cut into its outside rim.
        dark = a.hue in 'AESJRVSYTF'
        stud = 'N' if dark else 'A'
        enamel = ('WHUOZ' if dark else 'SEYJV')[h[4]%5]
        a.seal(x+3+(h[5]&1),y+3, sigil, stud+enamel)
        a.stamp(x+2, y+8, ('a..a','a.a','..aa','aa..a','a.a.a','.aa.a','a...aa')[h[6]%7], a.base)
        return 'Engraved stone with '+sigil
    # Small named inclusions remain inside the jewel's polished table.
    if name=='little flask of perfume':
        a.stamp(6,6,'.d./aba/bcb',a.base)
    return 'Cut mineral'

# Illuminated initials, in a three-pixel calligrapher's hand.
_INITIALS = {
    'A':'2/5/7/5/5', 'B':'6/5/6/5/6', 'C':'3/4/4/4/3',
    'D':'6/5/5/5/6', 'E':'7/4/6/4/7', 'F':'7/4/6/4/4',
    'G':'3/4/5/5/3', 'H':'5/5/7/5/5', 'I':'7/2/2/2/7',
    'J':'7/1/1/5/2', 'K':'5/5/6/5/5', 'L':'4/4/4/4/7',
    'M':'5/7/7/5/5', 'N':'6/5/5/5/5', 'O':'2/5/5/5/2',
    'P':'6/5/6/4/4', 'Q':'2/5/5/3/1', 'R':'6/5/6/5/5',
    'S':'3/4/2/1/6', 'T':'7/2/2/2/2', 'U':'5/5/5/5/7',
    'V':'5/5/5/5/2', 'W':'5/5/7/7/5', 'X':'5/5/2/5/5',
    'Y':'5/5/2/2/2', 'Z':'7/1/2/4/7',
    '0':'7/5/5/5/7', '1':'2/6/2/2/7', '2':'6/1/2/4/7',
    '3':'6/1/2/1/6', '4':'5/5/7/1/1', '5':'7/4/6/1/6',
    '6':'3/4/7/5/7', '7':'7/1/2/2/2', '8':'7/5/7/5/7',
    '9':'7/5/7/1/6', '?':'6/1/2/0/2'
}
# Parchment rollers. The dark notch at one end is the hollow axle. Some
# have metal collars, some a waxen border or a turned-under edge.
_CURLS = (
    '.NNNNNNNNNNNO./ONLLLLLLLLLJAO/.KJJJJJJJJJJK.',
    '.dONNNNNNNNNd./cbKOOOOOOOOKbc/.aJJKKKKKKJJa.',
    '.bdNNNNNNNNdb./dAbLOOOOOOLbAd/.aaJKKKKKKJaa.',
    '.ONNNNNNNNNdb/ONLOOOOOOOLbAc/.KKKJJJJJJJaa.',
    '.dbNNNNNNNNNO./dAbOOOOOOOLJAO/.aaKKKKKKKJJK.',
    '.cONNNNNNNNdc./dAOLLLLLLLObAd/.aKKJJJJJJJaa.'
)
_STROKES = ('aa.aa','aaa.a','a.aa.','aa.a.','aaaa.','a.aaa','aaaaa','a.a.a',
            '.aa.a','a..aa','.aaa.','..aaa','aaa..','a.a..','aa...','...aa')

def _capital(a,x,y,char,color):
    for j, bits in enumerate(_INITIALS[char].split('/')):
        for i in range(3):
            if int(bits)&(4>>i):
                a.put(x+i,y+j,color)


def _scroll(a, name, sigil):
    h = a.h
    blank = name in ('unlabeled','blank','blank paper','unlabelled')
    stamped = name in ('stamped','sealed')
    # A paired roller, a pointed hanging writ, a folded lower corner,
    # an illuminated border, a leather-bound roll or a ragged fragment.
    style = 0 if blank or stamped else 4 if a.relic else h[0]%6
    lean = (-1,0,0,1)[h[14]%4] if style in (0,4) else 0
    for y in range(3,13):
        offset = lean if y < 5 else -lean if y > 10 else 0
        edge=('NOOOOOOOOOL','LNNNNNNNNNQ','NOOOOOOOOOK',
              'LOOOOOOOOOL','ONNNNNNNNNO','LOOOOOOOOOK')[style]
        a.stamp(3+offset,y,edge if y<11 else 'OLLLLLLLLLK')
    # Center each axle by its own width. Never sever the last cap.
    def curl(row,choice,skew,reverse):
        curls=_CURLS[choice%len(_CURLS)].split('/')
        width=max(map(len,curls))
        pos=max(1,min(15-width,(16-width)//2+skew))
        a.stamp(pos,row,[r[::-1] for r in curls[::-1]] if reverse else curls,a.base)
    curl(1,h[1],lean,False)
    if style in (0,3,4):
        curl(12,h[2],-lean,True)
    elif style==1:
        a.stamp(3,12,'KONNNNNNNOK/.KLOOOOOLK/...KLLLK')
    elif style==2:
        a.stamp(3,12,'NOOOOOOLLNQ/LOOOOOQLNQ/KLLLLLQQ')
    elif style==5:
        a.stamp(3,12,'OLOOOOLOOOO/L.OOLL.KLOO/K..KK..K.KK')
    if style==3:
        for y in (4,6,8,10):
            a.put(3,y,a.base[1])
            a.put(13,y,a.base[1])
    if stamped:
        a.stamp(5,5,'.YYYY./YUDDDY/YDXDDY/YDDCDY/.YDDY./.D..Y./Y...D.')
        return 'Stamped scroll with wax seal'
    if not blank:
        # Actual visible initials only. Remaining lines echo word lengths,
        # with a shorter last line and a closing flourish on long scrolls.
        initial = next((c for c in name.upper() if c in _INITIALS),'?')
        rubric = a.hue if a.hue in 'AYRJKESVF' else ('Y','S','J','V')[h[4]%4]
        _capital(a,4,5,initial,rubric)
        words = name.split() or ['']
        if style==4:
            # A short incantation gets a matching miniature. No hidden
            # effect is consulted, even if the inscription is nonsensical.
            a.seal(8,5,sigil,('JY','YJ','SV','RJ')[h[8]%4])
        elif style==1:
            other=next((c for c in words[-1].upper()[1:] if c in _INITIALS),'?')
            if len(words)>1:
                other=next((c for c in words[-1].upper() if c in _INITIALS),other)
            _capital(a,9,5,other,('J','R','Y')[h[8]%3])
            a.put(7,9,'K')
        else:
            for j in range(3):
                stroke = h[5+j]+len(words[j%len(words)])
                a.stamp(8,5+2*j,_STROKES[stroke%len(_STROKES)],('J','R','K')[h[8]%3])
        if len(name)>9:
            a.stamp(4,11, ('JJ.JJJ','JKJJ..J','JJ.JJ','JJJ.J..J','J..JJ','J.JJ.JJ')[h[9]%6])
    # Dyed silk or a wax seal, independent from the inscription ink.
    side = h[10]&1
    if a.relic or h[11]%4==0:
        # Start below both illuminated initials and leave the roller exposed.
        sx = 11 if side else 1
        a.stamp(sx,10,'.aa./adba/abba/.bb./a..a',a.base)
    else:
        sx = max(2,min(12,(11 if side else 3)-lean))
        a.stamp(sx,11,('ca/ba/ba/b.','cc/ba/ab/.a','.a/cb/ba/ab','ca/ab/.b')[h[12]%4],a.base)
    return 'Blank parchment roll' if blank else 'Illuminated scroll with '+initial+' initial'


# Books are shown at a slight angle. The page block and the two covers
# are separate layers so a silk bookmark can pass between them.
_SPINES = (
    'cb/ba/da/ba/ba/ba/ba/ba/ca/ba/',
    'ca/ba/bb/ca/aa/ba/ba/ca/aa/ba/',
    'cb/ca/ba/ba/ba/ca/ba/ba/ba/ba/',
    'ba/ca/ba/da/ba/ba/ba/da/ba/ca/',
    'cb/aa/ca/ba/ba/ba/ba/ba/ca/aa/'
)
_CORNERS = ('dc/c.','cb/bb','cd/b.','dd/.b','d./.b','c./ba','dc/bc')
# A small set of marks for literal, visible book covers. Keep these out
# of the fallback rosette pool used by unrelated items.
_COVER_MARKS={
    'circle': '.aaa./a...a/a...a/a...a/.aaa.',
    'oval': '..a../.a.a./.a.a./.a.a./..a..',
    'square': 'aaaaa/a...a/a...a/a...a/aaaaa',
    'octagonal': '.aaa./aa.aa/a.b.a/aa.aa/.aaa.',
    'human': '..a../aaaaa/..a../.a.a./a...a',
    'horn': '....a/...aa/..aba/.aaa./aa...',
    'tombstone': '.aaa./aa.aa/a...a/aa.aa/aaaaa',
    'whistle': '...a./..a.a/.aa../aa.aa/.aa..',
    'fist': '.a.a./aaaaa/ababa/.aaaa/.aaa.',
    'fractal': '..a../.a.a./a...a/aa.aa/aaaaa',
    'snake': '.aaaa/aa.../.aaa./...aa/aaaa.',
    'stick': '....a/...a./..a../.a.../a....',
    'octopoid': '.aaa./ababa/.aaa./a.a.a/a.a.a',
    'eye and triangle': '..a../.a.a./.aba./a...a/aaaaa',
    'jewel': '.aaa./ababa/.aaa./..a../.....',
    'bone': '...a./..aaa/..a../aaa../.a...',
    'feather': '...aa/..aba/.aba./.aa../a....',
}
_COVER_SIGILS={'arrow':'arrow','arm':'glove','hand':'glove','palm':'glove',
               'water drop':'drop','canine':'paw','dove':'bird','eagle':'bird',
               'dragon':'fang','pyramid':'mountain','wing':'wing','bird':'bird'}

def _book(a, name, sigil):
    h = a.h
    thick = any(word in name for word in ('thick','heavy','many-paged','bulky','giant','tome','fat','oversized'))
    narrow = any(word in name for word in ('slim','thin','pocket','tiny','miniature'))
    x=3 if narrow else 1 if thick else 1+(h[0]&1)
    w=10 if narrow else 13 if thick else 12
    # A rounded spine wraps around the page block. The darker lower cover
    # should show beneath even a slim volume, distinct from a paper roll.
    a.stamp(x,11,['ca'+'N'*(w-3)+'O','ba'+'O'*(w-3)+'Q',
                  'ba'+'O'*(w-3)+'Q' if thick else 'aa'+'a'*(w-2),
                  '.a'+'a'*(w-2) if thick else '.'],a.base)
    for i in (3,5,7):
        if h[1]&(1<<i):
            a.put(x+i,12,'L')
    place = x+3+h[2]%(w-5)
    if a.relic or h[3]&3:
        ribbon = ('YDU','STU','JXH','VWG','EBZ','YDX')[h[4]%6]
        a.stamp(place,11,'cb/ba/ba/b.',ribbon)
    for j in range(1,11):
        row = '.'+'c'*(w-1) if j==1 else 'a'*w if j==10 else 'c'+'b'*(w-2)+'a'
        a.stamp(x,j,row,a.base)
    a.inlay(x+2,1,w-3,9)
    a.stamp(x,2,_SPINES[h[5]%len(_SPINES)],a.metal)
    for y in ((3,9),(2,6,10),(2,10),(3,4,8,9))[h[6]%4]:
        a.stamp(x,y,'cb',a.base)
    for y in range(2,11):
        a.put(x+1,y,'R' if a.hue!='R' else 'A')
    corner = _CORNERS[h[7]%len(_CORNERS)]
    for tx,ty,dx,dy in ((x+2,1,1,1),(x+w-1,1,-1,1),(x+2,10,1,-1),(x+w-1,10,-1,-1)):
        for j,row in enumerate(corner.split('/')):
            for i,c in enumerate(row):
                if c!='.':
                    a.put(tx+dx*i,ty+dy*j,a.metal[ord(c)-97])
    if h[8]&1 or a.relic:
        a.stamp(x+w-1,5,'ca/db/ba',a.metal)
    if name in ('blank paper','unlabeled','blank','unmarked','plain','plain white'):
        return 'Unmarked spellbook'
    cx=x+(w-3)//2
    if h[9]&1 and not narrow:
        a.stamp(cx-1,3,'ccccccc/c.....c/c.....c/c.....c/c.....c/c.....c/aaaaaaa',a.base)
    if a.relic:
        a.stamp(cx-1,3,'..cdc../.b...b./b.....b/b.....b/b.....b/.b...b./..aba..',a.metal)
    cover=name.removesuffix('-patterned').replace('-',' ')
    if 'studded' in name or name=='jewel-encrusted':
        cover='jewel'
        for i in (x+2,x+w-2):
            a.stamp(i,3,'d/././././d',a.metal)
    if cover in _COVER_MARKS:
        a.stamp(cx,4,_COVER_MARKS[cover],a.ink+('X' if a.ink=='N' else 'Y'))
        return 'Illuminated codex with '+cover+' emblem'
    sigil=_COVER_SIGILS.get(cover,sigil)
    a.seal(cx,4,sigil)
    return 'Illuminated codex with '+sigil+' emblem'


# A flat die, squarish packages, a shield with a V-shaped heel, hexagonal
# and round casings. The terminal patterns are routed to live edges.
_BOARDS = {
 'ceramic':'cccccccccc/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/aaaaaaaaaa',
 'octagonal':'..cccccc/.cddbbbba/cdbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/.baaaaaaa/..aaaaaa',
 'hexagonal':'...cccc/..cdbbba/.cdbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/.bbbbbbba/..baaaaa/...aaaa',
 'diamond':'....cc/...cdda/..cdbbba/.cdbbbbba/cbbbbbbbba/cbbbbbbbba/.bbbbbbba/..bbbaaa/...baaa/....aa',
 'shield':'.cccccccc/cdbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/.bbbbbbba/..bbbaaa/...baaa/....aa',
 'circle':'...cccc/.ccdbbbba/.cdbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/.bbbbbbba/.bbaaaaaa/...aaaa',
 'cradle':'.cccccccc/cdbbbbbbba/cdbbbbbbba/.bbbbbbba/.bbbbbbba/.bbbbbbba/.bbbbbbba/cbbbbbbbba/cbbbbbbbba/.aaaaaaaa',
 'card':'ccccccc/cbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/cbbbbbbbba/aaaaaaaaaa',
 'socket':'ccc....ccc/cdbcccccba/cbbbbbbbba/.bbbbbbba/.bbbbbbba/.bbbbbbba/.bbbbbbba/cbbbbbbbba/cbaaaaaaba/aaa....aaa',
 'slab':'.cccccccc/.cdbbbbba/.cdbbbbba/.cbbbbbba/.cbbbbbba/.cbbbbbba/.cbbbbbba/.cbbbbbba/.cbbbbbba/.aaaaaaaa',
 'bar':'.ccccccccccc/.cdbbbbbbbba/.cbbbbbbbbba/.cbbbbbbbbba/.cbbbbbbbbba/.cbbbbbbbbba/.cbbbbbbbbba/.cbbbbbbbbba/.cbbbbbbbbba/.aaaaaaaaaaa'
}
_EDGE = ((2,4,6),(2,4,7),(2,5,7),(2,4,6,8),(1,3,5,7),(3,5,7),(1,4,6,8),(2,7))
def _implant(a, name, sigil):
    h=a.h
    form=tuple(_BOARDS)[h[0]%len(_BOARDS)]
    if 'eight-sided' in name or 'octagonal' in name:form='octagonal'
    elif 'hex' in name:form='hexagonal'
    elif name in ('burly','giant','fortified','thick','dense','heavy'):form='bar'
    elif name in ('compact','thin','folded','tiny','diminutive','slender','narrow'):form='slab'
    elif name in ('round','circular','spherical'):form='circle'
    elif name in ('shield','shielded'):form='shield'
    elif name in ('square','boxy'):form='ceramic'
    elif name=='diamond':form='diamond'
    metal = a.metal if a.relic else ('RPZN','JXON','RQON','APWZ')[h[1]%4]
    # Opposing pins share a pitch. Insert them before the case to keep
    # traces connected when a sloped corner cuts through a contact.
    for axis in range(2):
        pins=_EDGE[h[axis+2]%len(_EDGE)]
        if form in ('diamond','hexagonal','shield','circle','socket') and (1 in pins or 8 in pins):
            pins=(2,4,6) if 1 in pins else (3,5,7)
        for t in pins:
            for side in range(2):
                for i in range(1,7):
                    x,y = (15-i if side else i),3+t
                    if axis:
                        x,y=y,x
                    a.put(x,y,metal[3 if i==1 else 2 if i==2 else 1])
    a.stamp(2 if form=='bar' else 3,3,_BOARDS[form],a.base)
    a.inlay(3,3,10,10)
    # Bright ceramic insulator or dark substrate, with a printed symbol.
    x = 5+(h[4]&1)
    y = 5+(h[5]&1)
    if form=='shield':
        y=5
    face = 'A' if a.ink=='A' else 'R' if a.hue not in 'RASP' else 'A'
    if h[6]%4==0:
        face = 'N'
    # Isolate the printed die from the ceramic and the wire bonds. Keep
    # the margin away from the four sloping corners of the smaller cases.
    if form in ('diamond','slab','bar','hexagonal'):
        for j in range(5):
            a.stamp(x,y+j,face*5)
    else:
        a.stamp(x-1,y-1,'.aaaaa./aaaaaaa/aaaaaaa/aaaaaaa/aaaaaaa/aaaaaaa/.aaaaa.',face)
    if face=='N':
        ink='AY' if a.ink=='A' else a.hue+'A'
    else:
        ink=(a.base[2] if a.base[2] not in 'RKQ' else 'Z')+'N'
    a.seal(x,y,sigil,ink)
    for i in (0,1):
        sx,sy=x-1+i*6, y-1+i*6
        a.put(sx,sy,metal[3-i])
        if h[7]&(1<<i):
            a.put(sx+(1-2*i),sy,metal[2-i])
        if h[8]&(1<<i):
            a.put(sx,sy+(1-2*i),metal[2-i])
    return form.capitalize()+' implant with '+sigil+' die'

# Height profiles from blow moulds, from the neck down to the foot. Values
# are half-widths. Two clear pixels around the heel leave space for a rim.
_FLASKS={
    'round flask':'2345666653', 'champagne':'2234444443',
    'bell flask':'2223456665', 'perfume':'3334666664',
    'decanter':'2455544455', 'ink bottle':'2223666665',
    'cut glass':'3456666543', 'ampoule':'2233333332',
    'retort':'2223455543', 'jar':'3455555554',
    'square bottle':'2456666665', 'bitter flask':'2224444432',
    'apothecary':'2344444554', 'teardrop':'2234566654',
    'poppy bottle':'2345666544', 'carboy':'2455555553',
    'twisted vial':'3433444443', 'alembic':'2233445566',
    'gourd':'3443456653', 'faceted vial':'2345444554',
    'heart flask':'2356665543', 'chalice':'2235665544'
}
_CORKS=(
    'LXKJ/LKKJ', 'OXLJ/JLKJ', 'dcca/cbba', 'cddc/abba',
    'LKKK/OLJJ', 'dcbc/abcA','dcca/cbba', 'QQRQ/RPRR'
)
_LEAVES=('flower','berry','peppermint','stevia','lily','mate','lily','laurel',
 'nettle','wood','herb','lavender','mint','anise','hibiscus','iris','thyme',
 'rosemary','basil','marigold','jasmine','fragrant','oolong','tea','grape',
 'plant','amaryllis','vine','elder','tree','seed','leaf','cherry','anise',
 'raspberry','blossom','asparagus','dandelion','oleander','acai','carnation')
def _vial(a, name, sigil):
    h=a.h
    form=tuple(_FLASKS)[h[0]%len(_FLASKS)]
    herbs=any(w in name for w in _LEAVES)
    foam=any(w in name for w in ('fizzy','effervescent','bubble','bubbly','foam','froth','sizzle','sizzling','sparkling','soapy','simmer','cellular'))
    steam=any(w in name for w in ('hot','smok','smell','pungent','vapor','boiling','fuming','steamy','gaseous'))
    if any(w in name for w in ('serum','vaccine','antihistamine','medical')):form='ampoule'
    elif any(w in name for w in ('perfume','fragrant','sweet','glam')):form='perfume'
    elif any(w in name for w in ('inky','ink','viscous','tar','ketchup','thick','syrup')):form='ink bottle'
    elif any(w in name for w in ('liquor','wine','whisky','whiskey','booze','grog','moonshine')):form='decanter'
    elif any(w in name for w in ('voluminous','large','full','purple-red','rainbow','color-changing')):form='square bottle'
    elif 'alchemical' in name or 'chemical' in name:form='alembic'
    elif any(w in name for w in ('honey','nectar','coffee','soup','yoghurt','mayonnaise')):form='jar'
    elif 'love' in name or 'heart' in name:form='heart flask'
    elif herbs:form=('teardrop','bitter flask','poppy bottle','apothecary','gourd','bell flask')[h[2]%6]
    profile=_FLASKS[form]
    # The body is transparent above the prescribed fill line. Keep actual
    # mixed pigments on both sides of the meniscus, including dark fluids.
    level = 7 if len(a.hues)>1 else 7+h[1]%3
    glass = ('RPZN','RVWZ','RQON','RPZN')[h[7]%4]
    for j,t in enumerate(profile):
        y = 5+j
        extent = int(t)
        lo,hi = 8-extent,7+extent
        for x in range(lo, hi+1):
            n = (x-lo)*len(a.hues)//(2*extent)
            if len(a.hues)>1 and (h[4]&1 or len(a.hues)>2):
                n = max(0, min(len(a.hues)-1, (y-level)*len(a.hues)//(15-level)))
            shade,b,ref,lit = _LIGHT[a.hues[n]]
            if y<level:
                c=glass[0] if x>=hi-1 else glass[1]
                if x==lo+1:c=glass[3]
            elif y==14:
                c=shade if x>lo+1 else ref
            elif y==level:
                c=ref if len(a.hues)==1 and x<hi-1 else b
            elif x==lo+1 and j<7:c='N' if j<6 else lit
            elif x==hi-1 and y>=level+2:c=shade
            elif (x<lo+3 and y==13) or (x==hi-2 and y==12):c=ref
            else:c=b
            if x==lo:c=glass[2] if y<level else glass[1]
            elif x==hi:c=glass[1] if y<level else glass[0]
            a.put(x, y, c)
    if form=='jar':
        a.stamp(4,2,'cdcccbbc/dbbbbbba/aabbbbaa',a.metal)
    else:
        a.stamp(6,1,_CORKS[h[3]%len(_CORKS)],a.metal)
        a.stamp(5,3,('dcccbb/baabba','cdccca/aacbba','ccdcbb/abbbba','ddcbaa/bcbbba')[h[5]%4],glass)
    if form=='heart flask':a.stamp(7,7,'RP')
    if foam:
        a.stamp(9,level-2,'N..Z/.Z./..N')
        a.stamp(2,1,'.ZN./Z..P/.PP./...Z')
    elif steam:
        a.stamp(1,1,'..P./.P../..Q./...Z/..P.')
    elif herbs:
        a.stamp(9,1,'...GG/..GGF/G.FF./.FF../.J.../J....')
    elif any(w in name for w in ('shining','gloss','brilliant','star','glowing','radiant','sparkly','magical','luminescent','fluorescent','sparkle','gleaming')):
        _gleam(a,1,2,'ZN')
        _gleam(a,12,5,'ON')
    elif h[6]%4==0 or form in ('gourd','apothecary'):
        a.stamp(5,4,'dcccba/....bb/.....a',a.metal)
    if 'swirl' in name or 'turbulent' in name or 'glitch' in name:
        a.stamp(6,9,'cccc/.aac/.ccc',a.base)
    elif 'plaid' in name or 'polka' in name or 'mottled' in name:
        a.stamp(6,9,'a.c./.b.c/a.c./.b.c',a.base)
    elif 'purple-red' not in name:
        bubble = ('...d/.c../..c.', '....c/..c.', '..c./...d/..c.', '...c/..d./....c',
                  '..c./...c', '....c/..d./.c..', '...d/....c/..d.', '..d./.c../...c')[h[8]%8]
        if form not in ('ampoule','bitter flask'):
            a.stamp(6,level+1,bubble,a.base)
    return form.capitalize()+(' with herbal sprig' if herbs else ' with foam' if foam else '')


# Shaft offsets record a bent, carved or straight stave. Heads are drawn
# around a socket with its lower left corner on the working end of the rod.
_SHAFTS = {
 'straight':(0,0,0,0,0,0,0,0,0,0), 'bent':(0,0,0,-1,-1,-2,-2,-1,0,0),
 'crooked':(0,0,0,1,1,0,-1,-1,0,0), 'swept':(0,0,1,1,2,2,2,1,0,0),
 'coiled':(0,0,-1,-1,0,1,1,0,0,0), 'cranked':(0,0,0,-1,-1,0,1,1,0,0),
 'bowed':(0,0,0,1,1,2,1,1,0,0), 'knotted':(0,0,0,1,0,-1,0,1,0,0)
}
_FINIALS={
 'orb': '...ccc./..dcdba/.dcbbba/.cbbbaa/.bbaaa./..aa...',
 'gem': '.....d./....dcb/...dcba/..dbba./...aa..',
 'teardrop': '.....dc/...cdbb/..dcbba/.dcbbba/.cbbba./..aaa..',
 'split': '..d..../..c..../..b..../..ba.../.cbba../.baaccc/a......',
 'fork': '.d....d/.c...c./.b..c../.b.c.../.bba.../.abcbbc/a......',
 'wax': '....d./...dcba/..dcba./..aba../..ba...',
 'cross': '..d..db/..dcba./...baa./.cbbca./.ba..c.',
 'star': '...d.../...c.../dccdccb/.bcdbb./..bbb../.ba.ab./.a...a.',
 'comet': '....dcc/...dcba/..dcbaa/.cba.../ba..a../..a....',
 'feather': '....dcc/..dccab/.d.cabc/.ccabb./.cabb../.ab.b../a......',
 'bell': '.....d./...ccc./..cbbba/.dbbbaa/..caaa./...aa../....b..',
 'skull': '..dddd./.dbbbbc/.bAbbAb/.bbbbba/..abab./..aba..',
 'flower': '...dc../d..cb.c/cbbabbc/.badab./.cbabbc/.b.cb.b/...a...',
 'leaf': '....ccd/..dccab/.dccabb/dccabba/cbabbba/.bbbaa./..aa...',
 'lens': '..dccb./.d...ba/c.MMM.a/c.MMM.a/b.MMM.a/.ba.aa./..aaa..',
 'hook': '..dccb./.dc..ba/.b...ba/....ca./..aba../.aba...',
 'cap': '....cb./...ccba/..ccbba/..abba./...aa..',
 'arrow': '.dccccc/..dcccb/...dcbb/..dcbaa/.dcba.a/.ba...a',
 'flame': '....d../...d..c/..dc.dc/..dcdcb/.cdccba/.dbbaa./..aa...',
 'hex': '..dccb./.dc..ba/cb....a/cb....a/bb....a/.ba..aa/..aaaa.',
 'sun': 'd..c..d/.c...c./..dcb../d.cbbaa/..bba../.a...a./a..a..a',
 'thorn': '......d/.....c./..c.b../..cb.../.bbba../.a....a',
 'crescent': '...dccc/..dc.../.dc..../.cb..../.bba.../..bba.a/...bba.',
 'cube': '...dcc./.ddccba/.ccbaaa/.cbbbaa/.cbbaa./..aba..',
 'obelisk': '.....dc/....dcb/...dccb/..dcbb./.dcaa../..a....',
 'crown': '.d....d/.c...cb/.cc.bba/.bcbbbc/..bbbaa/...baa./....a..',
 'wing': '....cdc/..dcdb./..cccca/.dcbb../.cbbba./.aa....',
 'rune': '...dc../..dc.bc/.b...ba/.b.c.a./..bbba./..a..ba/......a',
 'wedge': '.....dc/....dca/...dcba/..dcbba/.dcbbba/..aaa..',
 'spade': '.....dc/....dcb/..dcbba/.dcbba./.bbaa../...ba..',
 'winged orb':'....cd./.d.cdb./.cdbba./.bbbac./.ca.bcc/..a....'
}
_SPECIAL_ENDS={
    'vajra tower':('tower','c..d..c/cccbccb/.cbbba./.cbAba./.cbAba./.cbbba./bbbaaaa'),
    'vajra blade':('blade','......d/....dcc/...dcca/..dcca./.dccaa./.cbaa../.aa....'),
    'vajra rope':('loop','..dccb./.d...ba/.c..ba./.b.ba../.bba.../.aba.../a..bbaa'),
    'phoenix feather':('plume','..H...H/..HC.HX/.HXCXXD/.XCHXDD/X.XCDY./.XDDY.D/XYYY.Y.')
}
_ENDS=(
 ('hook','hooked hook crook'), ('lens','hollow holed ring toroidal circular lens perforated eye'),
 ('split','split two-headed bipartite y-shaped'), ('fork','forked pronged fourked'),
 ('arrow','arrow dart pointed directional needle'), ('flower','flower blooming blossom blooming floral'),
 ('leaf','leaf branch ivy holly mistletoe willow'), ('flame','fire flame flaming burn torch volcanic'),
 ('feather','quill feather feathered'), ('star','star celestial radiant shining starfish'),
 ('skull','skull death dead doom'), ('thorn','thorn blackthorn hawthorn spiked barbed sharp'),
 ('sun','sun solar sunny radiating'), ('bell','chime ringing belled sound music acoustic'),
 ('wing','flapping wing wind windy finned'), ('crescent','moon night dreaming'),
 ('obelisk','prism crystal gem faceted quartz glass'), ('wax','bone wax slender'),
 ('crown','royal queen king regal lord'), ('wedge','wedged wedge'),
 ('cross','crossed christian holy healing'), ('hex','hexagonal octogonal octagonal dodecagonal'),
 ('cube','cubic cube square tetragonal quadratic'), ('rune','elven runed carved inscribed etched'),
 ('gem','gemstone jeweled gem jewelled'), ('orb','vajra orb spherical round knobbed'),
 ('cap','capped cap flathead'), ('comet','sky starburst space')
)

def _wand(a, name, sigil):
    words=set(re.findall('[a-z]+',name))
    h=a.h
    if a.hue=='A':
        # A cold reflected stripe keeps ebony distinct from the contour.
        a.base='RAZN'
    elif a.hue=='J':
        a.base='RJXO'
    shape=next((key for key,terms in _ENDS if words.intersection(terms.split())),tuple(_FINIALS)[h[1]%len(_FINIALS)])
    shape,head=_SPECIAL_ENDS.get(name,(shape,_FINIALS[shape]))
    hand='straight' if h[2]&1 else tuple(_SHAFTS)[h[0]%len(_SHAFTS)]
    if 'bent' in words:hand='bent'
    elif words & {'twisted','corkscrew','coil','coiled','serpentine','spiral','spiraling','writhing','curling'}:hand='coiled'
    elif words & {'knotted','gnarled','deformed','irregular','crooked','distorted','warped','knobby'}:hand='knotted'
    elif words & {'curved','arched','bowed','crescent','swinging','swept'}:hand='bowed'
    elif words & {'straight','horizontal','vertical','diagonal','long','symmetric','bamboo'}:hand='straight'
    thin=bool(words & {'thin','slender','slim','wire','wiry','lightweight','needle'})
    short=bool(words & {'tiny','short','small','stubby','microscopic','nanoscale'})
    stout=bool(words & {'stout','stoutwood','heavy','thick','clunky','fat','bulky'})
    vertical='vertical' in words
    horizontal='horizontal' in words
    start=3 if short else 0
    for i,offset in enumerate(_SHAFTS[hand]):
        if i<start:
            continue
        x,y=(7,14-i) if vertical else (1+i,7) if horizontal else (2+i,13-i+offset)
        ramp=a.metal if i in ((1,6),(2,7),(1,5,7),(3,7),(2,6),(1,3,6),(2,5),(3,5,7))[h[3]%8] else a.base
        if len(a.hues)>2:
            ramp=_LIGHT[a.hues[min(len(a.hues)-1,i*len(a.hues)//7)]]
        shade,main,ref,light=ramp
        for k,c in enumerate((ref,main,shade) if not thin else (ref,main)):
            a.put(x+k-1 if vertical else x,y if vertical else y+k-1,c)
        if stout:
            a.put(x+2,y,shade)
        if i==start or i==start+1:
            a.put(x+1,min(y+1,14),shade)
    if not vertical and not horizontal:
        px,py=max(1,1+start),min(12,12-start)
        a.stamp(px,py,('..c/.ba/bb.','..b/.cb/cba','..c/cba/ba.','.cb/db./ab.','..a/.cb/.a.')[h[5]%5],a.metal)
        if 'long' in words:
            a.stamp(1,12,'.ca/cba/ba.',a.base)
        if 'double' in words:
            a.stamp(1,9,'..dc/.dccb/dcbbba/cbbbaa/bbbaa/.aaa',a.base)
        # Seat the ferrule on the actual curve. A floating crosspiece
        # on a straight shaft used to make these read as small swords.
        if not short:
            collar=('dc./cba/.ba','db./cba/.aa','cc./bdb/.aa','cd./bca/.ba')[h[7]%4]
            a.stamp(7,6+_SHAFTS[hand][6],collar,a.metal)
        if hand=='coiled':
            a.stamp(4,9,'.c./.ba/..a',a.metal)
        if 'bamboo' in words:
            a.stamp(3,10,'dc./cba/.ba',a.base)
            a.stamp(10,8,'...d/..cb/.cba/ba',a.base)
    if vertical:
        a.stamp(6,4,'cba/cba/cba',a.base)
    elif horizontal:
        a.stamp(8,6,'ccc/bbb/aaa',a.base)
    else:
        a.stamp(9,5,'..c/.ba/ba.',a.base)
    metal=a.base if len(a.hues)>1 or h[9]&3 else a.metal
    if horizontal:
        a.stamp(9,4,'...dcc/..cb../.ba.../ba..../.ba.../..cb../...bcc',metal)
        a.stamp(6,6,'cd/bb/aa',a.metal)
        shape='split'
    else:
        a.stamp(4 if vertical else 8,1,head,metal)
        if vertical:
            a.stamp(6,7,'cba/dba',a.metal)
    if 'triclinic' in words:
        a.stamp(8,1,'...ccc./..cbbbc/.cbaab./.cbbab./cbbaa../baa....',a.base)
    elif 'trigonal' in words:
        a.stamp(8,1,'.....d./....cc./...dbc./..dcba./.dccba./aaaaaa.',a.base)
    if words.intersection({'gleaming','glowing','sparkle','glittering','shining','magical','electric','luminous','sparkling'}) or a.relic:
        _gleam(a,1+h[8]%3,1+h[11]%3)
    return hand.capitalize()+' wand with '+shape

# A pendant in two parts. All cords terminate at the same bail above the
# stone. Retain the old jewellery vocabulary for unusual literal shapes.
_CHAINS = (
    'db.../aba../.dba./..aba/....b',
    'c..../dc.../.ba../..dba/....b',
    'cb.../.db../..cb./...db/....a',
    'd..../ba.../.cd../..bcb/....d',
    'db.../bab../.dcbc/..aaa/....b',
    'b..../cd.../.aba./..cb./...db',
    'c..../bba../..db./...ca/....b',
    'dba../abcb./..ab./...db/....a',
    'db.../cdb../.cdb./..cdb/...ca',
    'c..../db.../.cc../..ab./...cd'
)
_PENDANTS = {
    'star':'....d/...dcb/...ccb/dccccbbba/..bcbba/..cbbba/.cba.ba./.ba...ba/.a.....a',
    'skull':'..ddccc/.dcbbbbb/dcbbbbbbb/cAAbbAAba/bAAbbAAba/.bbbAbbba/..bbbbba/..a.b.a',
    'scarab':'...dcb/..dcaaa/c.dccba.b/.cbabbbb/.ccabbaa/bcbabbbba/.bbabbaa/c.baba.ba/a..aba..a',
    'leaf':'....dcccc/...dcccba/..dccbcba/.dccbcbba/dccbcbbba/cbbcbbba/cbcbbba/bcbbaa/a.a',
    'eye':'....d/...ccb/..cbabb/.cbAAbba/dcbANbbaa/.bbAAbba/..bbaaa/...baa/....a',
    'heart':'.cd..ccc/dcbbcbbaa/cbbbbbbba/cbbbbbbba/.bbbbbba/..bbbba/...bba/....a',
    'crescent':'...dcccb/..dcba.../.dcba..../ccbba..../cbba...../cbba...../.cbaa..../..bbaaa../...bbbbba',
    'tooth':'.ddccccc/dcbbbbbaa/cbbbbbbba/.cbbbbbaa/..cbbbaa/...cbba/...cba/...ba/..a',
    'gear':'...ccc/.c.cbba.c/dcbbbbbbb/cbb...bba/cbb...bba/cbb...bba/bbbbbbbba/.b.bba..a/...aaa',
    'cube':'....d/..dcccb/dcccbbbba/cccccbaaa/bbbbaaaaa/bbbbaaaaa/bbbbaaaaa/..bbaaa/....a',
    'lock':'...ccc/..c...a/..c...a/.dcccccb/.cbbbbba/.cbbAbba/.bbbAbba/.bbbAbba/.aaaaaaa',
    'shield':'dcccccccb/cdbbbbbaa/cbbbbbbba/cbbbbbbba/cbbbbbbba/.bbbbbaa/.bbbbbaa/..bbaaa/....a',
    'cloud':'...dcbb/..dcbbba/.ccbbbbbb/dcbbbbbaa/.aaaaaaa',
    'cross':'...dcb/...ccb/dcccccbbb/cbbbbbbba/aaabbaaaa/...cba/...cba/...cba/...aba',
    'wings':'d.......d/cdc...cdc/cbbb.bbbc/bbcdbccba/.abbcbba./..ababa../....a',
    'mushroom':'...cdc/..cbbba/.cNbbNba/cbbNbbbba/bbbaaaaba/...cba/...cba/..ccbaa',
    'teardrop':'....d/...dcb/..dccba/..cbbba/.cbbbbba/dcbbbbbba/cbbbbbbaa/.bbbaaaa/..aabaa',
    'diamond':'....d/...dcb/..dccba/.dccbbba/dcccbbaaa/.cccbbaa/..cbcaa/...bba/....a',
    'turtle':'....cc.../d..cbb..d/.cbbbbba./..babbba./.cbbaaba./.bbbaaab./ba..a..aa/a...a...a',
    'trident':'d..dcb..d/c..cba..b/b..cba..a/bbbbbbbba/.aabaabaa/...cba/...cba/...cba/...aba',
    'scallop':'..dc.dc/.dcbdcbba/dcbcbcbba/cbabababa/cbabababa/.cababa/..caba/...ba./..cbaa',
    'conch':'.....dcc/....dbca/...dcaba/..dccaba/.dccabab/dccbbabba/cbbbacbaa/.baabbaa/...aaa',
    'scale':'..dcccb/.dccbbbba/dccbbbaaa/cbbbaabca/caaabcbba/.ccbbbaa/..cbbaa/...baa/....a',
    'pencil':'....A/...OLO/...cba/...cba/...cba/...cba/...PZP/...UUU/...UUT',
    'lipstick':'.....U/....UD/...UDD/...DDY/..dcccc/..cbbba/..cbbba/..bbbba/..aaaaa',
    'test tube':'.dcbbbba/..P..P/..P..P/..P..P/..Pcca/..Pdba/..Pbba/..Pbaa/...aa',
    'racecar':'...dccc/..dZP.Pa/.cZZP.Pba/dccccbbba/cNbbbbbbb/bARAbbARa/.RQR..RQR/..A....A',
    'pan':'..dcccc/.dcaaaaa/dcaaaaaba/cbaaaaaba/cbaaaaaba/.cbbbbba/..aaaaaab/.......ba/.......ba',
    'drumstick':'....dcc/..dccbba/..cdbbbba/.ccbbbbaa/.cbbbaaa/..baaa/.OO/NON/.O',
    'doll':'...dccc/..dcLbba/..LALALa/...LLL/dccbbbbaa/..cbbba/.cbbbbba/...L.L/..aa.aa',
    'unicorn':'.....H..d/....HX.cc/..dcXccba/.dcbbAbba/.cbbbbaaa/dcbbbaa.a/cAbba...a/.aaa....a',
    'wheel':'..dcccc/.c..b..a/cb..b..ba/c.b.b.b.a/bbbbdbbbb/b.b.b.b.a/bb..b..ba/.b..b..a/..baaaa',
    'die':'dccccccca/cbbbbbbba/cbAbbbAba/cbbbbbbba/cbbbAbbba/cbbbbbbba/cbAbbbAba/cbbbbbbba/aaaaaaaaa',
    'bird':'....dccc/...dcbbba/...cbAbba/..dcbbbaX/.dcccba/.cbbaba/cbbbaa/ba.a/...aa',
    'key':'...dcc/..c...a/..b...a/...bba/....ba/....babb/....ba/....babb/....aaaa',
    'link':'...dcc/..dcXba/.dc..aba/cb...bbba/cba...aba/.cba...ba/..cba.ba/...cbaa/....aa',
    'tusk':'.....dcc/.....cba/....dcba/....cbaa/...dcbba/..dcbba/.dcbba/dcbaa/caa'
}
_LINKS = {name:shape for shape, terms in _CODES for name in terms.split()}
_LINKS.update({
    'tubular':'tubular','lariat':'torus','tusk':'tusk','fungoid':'mushroom',
    'test tube':'test tube','white wings':'wings','chicken drumstick':'drumstick',
    'pencil':'pencil','lipstick':'lipstick','clockwork':'gear','dice':'die',
    'doll':'doll','unicorn':'unicorn','wheel':'wheel','huge gold chain':'link',
    'cuddly':'heart','cloud seven':'cloud','question mark':'question',
    'sunburst':'star','starstone':'star','stardust':'star','dragon scale':'scale',
    'amulet of yendor':'octagon','key of air':'key','infinite looped':'infinity',
    'vesica piscis':'eye','cranium':'skull','wide conical':'triangle','pique':'diamond',
    'spiked':'star','shell':'scallop','scallop-shell':'scallop','sea shell':'conch','obelisk':'rod',
    'pentagonal':'pentagon','triangle':'triangle','circle':'round',
    'skull':'skull','heart-shaped':'heart','moon':'crescent','moon-shaped':'crescent',
    'starburst':'star','water-drop':'teardrop','amulet of life saving':'heart'
})

def _pendant(a, name, sigil):
    h=a.h
    shape=_LINKS.get(name)
    if not shape:
        for w in re.findall('[a-z]+',name):
            if w in ('skull','tooth','wings','star','moon','clover','heart','crescent','crown','tree','shell','leaf','eye','sword','diamond','cross','key','lock','star'):
                shape={'moon':'crescent','shell':'shield','crown':'shield','tree':'leaf','sword':'diamond'}.get(w,w)
                break
    common=('oval','round','hexagon','square','octagon','decagon','pentagon','rectangle')
    if not shape:
        shape=common[h[1]%len(common)]
    cx=3+(h[0]&1)
    cy=5
    chain=_CHAINS[h[2]%len(_CHAINS)] if name!='huge gold chain' else _CHAINS[8]
    for j,row in enumerate(chain.split('/')):
        for i,c in enumerate(row):
            if c!='.':
                a.put(1+i,1+j,a.metal[ord(c)-97])
                a.put(14-i,1+j,a.metal[ord(c)-97])
    a.stamp(5,4,'cdbbac/.dbba.',a.metal)
    if name in ('tiny','miniature','nano','baby ring'):
        a.stamp(5,6,'..ca./.dcba/cbbaa/.baa./..a..',a.base)
        return 'Chain with miniature pendant'
    if shape in _PENDANTS:
        a.stamp(cx,cy,_PENDANTS[shape],a.base)
    else:
        rows=_CUTS[shape].split('/')
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c!='#':continue
                n=1
                if i==8 or row[i+1:i+2]!='#' or j==len(rows)-1 or rows[j+1][i]!='#':n=0
                elif i==0 or row[i-1]!='#' or j==0 or rows[j-1][i]!='#':n=3 if i<4 else 2
                elif i+j<5:n=2
                a.put(cx+i,cy+j,a.base[n])
    a.inlay(cx,cy,9,9)
    if shape in common:
        if name in ('positively charged','negatively charged','neutrally charged'):
            line={'positively charged':'..a../..a../aaaaa/..a../..a..',
                  'negatively charged':'...../...../aaaaa',
                  'neutrally charged':'.aaa./a...a/a...a/a...a/.aaa.'}[name]
            a.stamp(cx+2,cy+2,line,a.ink)
        else:
            a.seal(cx+2,cy+2,sigil)
        if h[3]%2:
            a.stamp(cx+2,cy+1,'cdcbc',a.metal)
        if h[4]&1:
            a.stamp(cx+2,cy+7,'bcbcb',a.metal)
    elif shape in ('feline','dog','bull'):
        a.stamp(cx+2,cy+3,'a...a/..U..',a.ink)
    elif shape=='turtle':
        a.put(cx+5,cy+1,a.ink)
    elif shape=='tubular':
        a.stamp(cx+2,cy+2,'ccccb/c...b/c...b/c...b',a.base)
    if 'crack' in name or 'shattering' in name:
        a.stamp(cx+3,cy,'..A/.A/A/.A/..A/.A/A')
    if name in ('radiant','sparkling','prismatic','glaring','gleaming','sunburst','radiating','stardust'):
        _gleam(a,1,6)
        _gleam(a,12,10)
    return 'Chain with '+shape+' pendant'


# Bands are built around a real opening rather than an elliptical solid.
_BANDS = (
    '....cccccc/...dcbbbbaa/..dca....aba/.dca......aba/dca........ba/cba........baa/cba........baa/cba........baa/.cba......baa/..bba....baa/...bbbbbbba/....aaaaaa',
    '.....cccc/..ddccccccba/.dcaaaaaaaaba/dca........bba/cba........baa/cba........baa/cba........baa/.bba......baa/..bba....baa/...bbbbbbba/....abbbba/.....aaaa',
    '....cccccc/...dccccccb/..dca....aba/.dca......aba/.cba......baa/.cba......baa/.cba......baa/.cba......baa/..bba....baa/...bbbbbbba/....aaaaaa',
    '....cccccc/..ddccccccba/.dcaa....aaba/cba........bba/cba........baa/cba........baa/cba........baa/.cba......baa/..bbbbbbbbaa/...abbbbbba/....aaaaaa'
)
_WIRE = '....ccccc/..dc.....ca/.dc.......ba/.c.........b/cb.........ba/cb.........ba/.b.........a/.ba.......aa/..bba...aaa/....bbbaa'
_HEAVY = '...dccccccc/..dccbbbbbba/.dcbaaaaaaaba/dcba......abba/cbba......abaa/cbba......abaa/cbba......abaa/.bbaa....abaa/..bbbaaaabaa/...bbbbbbba/....aaaaaa'
_SETTINGS = {
    'cabochon':'..dccc/.dcdcba/dcbbbbaa/cbbbbbaa/.bbbaaa/..aaaa',
    'emerald':'dccccccb/dcbbbbba/cbbbbbaa/cbbbbbaa/bbbbbbaa/aaaaaaaa',
    'sapphire':'..dcccb/.dcbbbaa/cbbbbbaa/cbbbbbaa/.bbbbaa/..aaaa',
    'heart':'.dc..cc/dcbccbbb/cbbbbbba/.bbbbba/..bbba/...aa',
    'diamond':'..dccc/.dcbbba/dcccbbba/.cbbaaa/..bbaa/...aa',
    'marquise':'...dc/..dcba/.dcbbba/dcbbbbba/.bbbbba/..bbaa/...aa',
    'eye':'...dc/..dcbc/.cbAbbba/dbbANbba/.bbAbba/..baaa/...aa',
    'triangle':'...dc/..dccc/..cbbb/.cbbbba/.bbbbba/bbbbaaaa',
    'signet':'.dccccb/dcaaaaab/cabaaaba/cabababa/caaaaaab/.baaaaa',
    'pearl':'...dd/..dcdc/.dcbbba/.cbbbba/..bbaa/...aa',
    'shard':'.....dc/....dcb/..dccba/.dccbba/.bbbbaa/..baaa',
    'rose':'..dc.c/.dcbbba/dcbccaba/cbabbbba/.caaba./..baaa.',
    'crescent':'..dcccc/.dcb.../.cb..../.cbb.../..bbbaa/...aaaa',
    'star':'...dc/...cb/dccbbbbb/.cbcbaa/..baba/.ba..ba',
    'snake':'..dcccb/.dcabbba/dNcabANa/.cbabba/..bbaa/...D.D',
    'scarab':'...dc/c.dcbb.b/.ccabba./.bbabba./b.baba.a/...aa',
    'drop':'...dc/..dcbc/.dcbbba/.cbbbba/.bbbbba/..aaaa'
}
def _ring(a, name, sigil):
    h=a.h
    plain=name in ('plain','promise','wedding','marriage','one','rubber','everyday','common','cheap','shiny')
    thin=name in ('thin','wire','nano','very light','weightless','fragile')
    bulky=name in ('heavy','weighty','grindstone','bulbous','stout','rock solid','thick','indestructible')
    double=name in ('double','connected','dual','intertwined')
    shape=tuple(_SETTINGS)[h[0]%10]
    for key, suffixes in (('star',('star','sunstone')),('diamond',('diamond','engagement')),
                          ('signet',('signet','cameo','embossed','intaglio','seal')),
                          ('pearl',('pearl','opal')), ('eye',('eye',)), ('rose',('rose','flower')),
                          ('scarab',('scarab',)), ('emerald',('emerald','jade')), ('crescent',('moon','crescent')),
                          ('heart',('heart','feminine','romantic','love','cuddle')),
                          ('triangle',('spiky','spikard','sharp-edged','cut')), ('shard',('shard',)),
                          ('snake',('serpent','snake')), ('drop',('drop','water','wet'))):
        if any(word in name for word in suffixes):
            shape=key
            break
    shape={'impervious system':'signet','palmia pride':'rose',
           "the ring of p'hul":'eye','the ring of the schwartz':'star',
           'nickel':'cabochon','off-color':'drop','patina':'emerald'}.get(name,shape)
    metal = a.base if plain or thin or h[1]%3==0 or name in ('gold','silver','steel','brass','bronze','copper','platinum','mithril','titanium','iron','wooden') else a.metal
    # A black gem can retain its local colour while the polished shank
    # catches a reflected highlight, including along the lower rim.
    if metal[1] in 'AR':
        metal='RQZN'
    elif metal[1]=='J':
        metal='RJXO'
    band=_WIRE if thin else _HEAVY if bulky else _BANDS[h[2]%len(_BANDS)]
    y=2+(h[0]&1) if plain or thin else 3+(12-len(band.split('/')))
    if double:
        # Two linked hoops with a clear crossing, one in front at the
        # top and the other at the bottom.
        wire='..dcccc/.dc...ba/dc.....ba/cb.....ba/cb.....ba/.ba...aa/..bbbaa'
        a.stamp(1,2,wire,metal)
        a.stamp(6,7,wire,a.base)
        a.stamp(6,7,'.ba/aa.',metal)
        if name in ('dual','connected'):
            a.stamp(2,2,'.dd/da.',a.metal)
        if name in ('double','dual'):
            _gleam(a,11,2)
        return 'Linked double band'
    a.stamp(1,y,band,metal)
    if not (plain or thin):
        a.stamp(4,4,'cb....cb/ba....ba',a.metal)
        a.stamp(4,1,_SETTINGS[shape],a.base)
        a.inlay(4,1,8,6)
        if shape in ('cabochon','emerald','sapphire','marquise'):
            a.stamp(6,3,('aa.a','a..a/.aa','aaaa','a.a./.a.a','.aa./a..a','a..a/aaaa','a.a/..a','..a/.a')[h[3]%8],a.ink)
        if h[5]&1 or name in ('runed','engraved','twisted','ridged','braided','mesh','golden runed','woven','milled','knotted'):
            for i in (1,2,3):
                if h[4]&(1<<i):
                    a.put(2,6+i,a.base[2])
                    a.put(13,6+i,a.base[1])
        if h[6]&1:
            a.stamp(6,13,'cbbc',a.metal)
        if name in ('branching','thorny','forking','pronged'):
            a.stamp(1,1,'G.G/.F./..F/..F')
        elif h[7]%3==0 or name in ('shining','sparkling','dazzling','light-catching','gleamy','glittery'):
            _gleam(a,12,2)
        return 'Ring with '+shape+' setting'
    if name=='common':
        a.stamp(3,5,'db/c.',metal)
    elif name=='everyday':
        a.stamp(6,y+9,'baab/.cc.',metal)
    elif name=='nano':
        a.face[:]=['M']*256
        a.stamp(3,4,'...cccc/.dda..ab./ca......b/c.......ba/b.......ba/.ba....aa/..bbaaaa',metal)
    elif name=='weightless':
        a.stamp(10,2,'...Z/..ZP/.ZP./PP..',metal)
    elif name=='fragile':
        a.stamp(10,y+1,'.aa../.Mb../..Ma./..c.a',metal)
    elif name=='wire':
        a.stamp(2,y+4,'c./da/.ca',metal)
    elif name=='very light':
        a.stamp(3,y+1,'ccd/.aa',metal)
    if name=='shiny' or name=='marriage':
        _gleam(a,12,1)
    if name in ('wedding','promise','one'):
        a.stamp(6,y+9,'bccb/.ba.',a.metal)
    return ('Thin' if thin else 'Plain')+' band'


_PAINT = {'amulet':_pendant, 'ring':_ring, 'implant':_implant, 'wand':_wand,
          'potion':_vial, 'gem':_jewel, 'spbook':_book, 'scroll':_scroll}

def _enamel(p,hues):
    # A small inlay can still be partly hidden by a clasp or inscription.
    if any(p.count(c)<2 for c in hues):
        from items import repair
        p=repair(p,list(hues))
    return p


def paint(family, label, base, p, meta, kind, trial=0):
    if family not in FAMILIES:
        return None
    # The source art remains available to the caller for comparisons and
    # manual overrides. Never sample it here. Repeated passes must agree.
    name=' '.join(label.casefold().split())
    relic=kind=='artifact'
    hues=''.join(color_words('artifact' if relic else family,label)) or meta.get('inks') or 'P'
    hues=''.join(dict.fromkeys(c for c in hues if c in _LIGHT)) or 'P'
    key=(family, label, base if kind!='visible' else '',kind,str(trial))
    h=blake2s('\0'.join(key).encode('utf8'),digest_size=16).digest()
    a=_Tile(hues,h,relic)
    a.stock=base.casefold() if relic else ''
    sigil=_symbol(name,h[13])
    form=_PAINT[family](a,name,sigil)
    if relic:
        # Matching four-point facets are a recognisable artifact hallmark.
        # Choose a clear corner so no part of the drawing is overwritten.
        for x,y in ((12,1),(1,1),(12,12),(1,12),(1,5),(12,5)):
            if all(a.face[i+16*j]=='M' for i in range(x,x+3) for j in range(y,y+3)):
                _gleam(a,x,y,'XN')
                break
    pix=_enamel(a.finish(),hues)
    return pix, form+(' / gilt artifact' if relic else '')
