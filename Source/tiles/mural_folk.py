"""Sixteen-pixel inhabitants of the mines, cities and southern wilderness.

Coordinates are on the native grid. Every figure has separate near and far
anchors. Lower-case ink symbols are ramps for the material, skin and hair.
Capital letters are literal palette entries. The original pose notes carry
visual cues that aren't always recoverable from a name (e.g. a shapeshifter,
a vehicle, a person in an animal family, an unusual arm or head count).
"""
import gzip
import hashlib
import json
import random
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

from monster import traits
from monster.paws import Canvas
from pigment import ANSI

FAMILIES = frozenset((
    'human', 'humanoid', 'orc', 'kobold', 'gnome', 'giant', 'gremlin', 'troll',
    'nymph', 'kop', 'leprechaun', 'quantmech', 'ogre', 'centaur', 'golem', 'zouthern'
))

# Form shadows, local colors and small light-catching planes. Use a lifted
# middle value for near-black subjects so the face survives a dark floor.
_RAMP = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', (
    'ARP','EBZ','KCH','YDC','SEB','VFG','FGH','XHN','SIU','JKX','JKL',
    'KLO','MMP','PZN','QON','RPZ','RQN','ARP','RST','STU','YUL','RVW',
    'VWZ','KXH','RYU','PZN'
)))
_HAIR = ('AJK','JKX','ARN','JCO','JKL','RXH','RQO','RQP','ARC','ARK')
_GEM = ('ZNW','XHN','UTI','GWH','CHX','BTZ')
_RESERVED = {
    'boot goblin', 'goblin smith', 'kniver', 'firework cart', 'clockwork dood',
    'clockwork soldier', 'cardboard golem', 'kop pie', 'dualwield human',
    'human thief', 'one-legged centaur'
}


@lru_cache(maxsize=1)
def _briefs():
    out = {}
    for pack in ('portraits', 'reviews', 'ordinary'):
        path = Path(__file__).with_name('monster') / (pack + '.json.gz')
        with gzip.open(path, 'rt', encoding='ascii') as f:
            for v in json.load(f).values():
                if v['family'] in FAMILIES:
                    out[v['family'],v['name']] = (v['note'].casefold(), pack, v['phase'])
    return out


def _inks(name,p,stats):
    idx = int(stats[1])
    if not 0 <= idx < len(ANSI):
        idx = 7
    flags = {'M4_MULTIHUED'} if all(c in p for c in 'DCHEFT') else set()
    design = traits._palette({'color':idx}, re.findall('[a-z0-9]+',name), flags, False)
    return ''.join(dict.fromkeys(design['inks'] + [ANSI[idx]]))


def _finish(p,inks):
    # Limit spectrum to the sash / side of the torso. Don't trade an eye,
    # the black contour or an existing named color for a glint.
    counts = Counter(p)
    if all(counts[c] for c in inks):
        return p
    out = list(p)
    points = [i for i in range(17,239) if i%16 not in (0,15)
              and p[i] not in 'MA' and all(p[i+j]!='M' for j in (-16,16,1,-1))]
    points.sort(key=lambda i: (i//16<7, abs(i//16-9) + abs(i%16-8 + (i//16-9))*.7,
                                p[i] in 'NZ',i))
    it = iter(points)
    for c in inks:
        if counts[c]:
            continue
        for i in it:
            if p[i] in inks and counts[p[i]]<2:
                continue
            counts[p[i]] -= 1
            out[i] = c
            counts[c] += 1
            break
    return ''.join(out)


def fallback(family,name,p,stats):
    """Sculpt an existing pose in place when no substitute is appropriate.

    Cut a cool line of reflected light along the trailing ankle and put
    the strongest highlights on upward-facing planes. Retain the shape,
    individual attributes, eyes and each of the original hues.
    """
    if family not in FAMILIES:
        return None
    out = list(p)
    counts = Counter(p)
    for i in range(17,239):
        if i%16 in (0,15) or p[i] in 'MA' or counts[p[i]]<2:
            continue
        v = p[i]
        shade,_,lit = _RAMP[v]
        if p[i-16] in 'AM' and p[i-1]!=v and (p[i+1]==v or p[i+16]==v):
            out[i] = lit
        elif p[i+16] in 'AM' and p[i+1]!=v and p[i-16]==v and p[i-1]==v:
            out[i] = shade
        elif p[i+1]=='A' and p[i+2]=='M' and p[i+16]==v and p[i-1]==v:
            out[i] = lit
        if out[i]!=v:
            counts[v] -= 1
    # Draw the terminator in indigo or bronze on the ink side of the rim.
    for i in range(16,240):
        if i%16 in (0,15) or p[i]!='A' or counts['A']<2:
            continue
        if p[i-1]=='M' and p[i+1] not in 'MA' and p[i+16]=='A' and p[i-16] in 'MA':
            out[i] = 'P' if p[i+1] in 'VRPESTWAB' else 'R'
            counts['A'] -= 1
        elif i>=160 and p[i+1]=='M' and p[i-1] not in 'MA' and p[i-16]=='A':
            out[i] = 'R'
            counts['A'] -= 1
    if out == list(p):
        for i in range(16,240):
            if p[i]=='A' and p[i-16]=='M' and p[i+16]!='M' and counts['A']>1:
                out[i] = 'R'
                break
    if out == list(p):
        # Open-line sketches without a dark contour can still catch light
        # on an existing diagonal without acquiring a new silhouette.
        for i in range(17,239):
            if p[i] not in 'MANZ' and counts[p[i]]>1 and p[i-16]=='M':
                out[i] = _RAMP[p[i]][2]
                break
    return _finish(''.join(out),_inks(name.casefold(),p,stats)), 'Original pose, modeled light'


# x bearing, y bearing relative to eye. Keep the catchlight off the
# outline. Short foreheads leave space for a second layer of headwear.
_FACE = {
    'human':(-2,-2,'.wvvv./vttuuv/tAuAuv/usuuu./.AssA.'),
    'elf':(-2,-2,'.wvvv./vttuvv..t/tAuAuvtu/usuusuv/.Assvv.'),
    'dwarf':(-2,-2,'.NPPQ./PPXPRR/uAuAuq/ttusvq/wvvuqq/.vwvvq/.vvq.'),
    'flayer':(-2,-3,'.UTTT./UTTTTS/TTSSSS/AHASHA/UTATAT/IAUTAI/TATASI/.TS.AI'),
    'cat':(-3,-3,'l.....l/lblllbl/ldllbdd/bHAbAHd/.OAKOO./NOJAOON/A.OOO.A'),
    'alien':(-3,-3,'..lllb./.lllllb/llbbbbd/lZAbAZd/.AAbAAd/..lbbd./...R..'),
    'bat':(-3,-3,'l.....l/bl...bl/bdlllbd/.AHbHA./.lULUb./.ONOOb./..ddd..'),
    'horse':(-3,-3,'..t..t./..ttuuv/...uuuv/..tAuvv/.ttuuvv/tuuuuv./AsusA..'),
    'rhino':(-4,-3,'......P.P/N...ZPPQ./ON.PPPQRR/.NZPAQPQR/..PPPPQQR/.RARQQRR./..AAAAR..'),
    'rat':(-4,-3,'....ll.ll/....lUlUl/...llbbbb/..lbAbbdd/.OObbddd./UOOOA.../.NN.....'),
    'serpent':(-4,-3,'....lllb./...llbbbd/..llbbbdd/..bAHAbbd/llbbbbddd/sNNAAAdd./U....d..'),
    'hound':(-4,-3,'...b...b/..llb.bb/..llbbbb/..lAHAbd./Atulbbbd/.ONAAAd./..OO...'),
    'hare':(-3,-5,'..l..l./.lUblUb/.lubllb/..llbbd/..lAbbd/tlllbbd/.AOObd./..NN...'),
    'tuber':(-3,-4,'...G.G./..GFV../.XKXKK./XlXXbKJ/KAAXAbJ/KXKXbJJ/.JJJJJ.'),
    'ape':(-3,-3,'..KKKK./.KKJJJJ/LKAuAUK/.KttuKJ/.tuusuJ/.uAAAs./..uuu..'),
    'gnoll':(-3,-3,'..w...w/..vv.vq/.wwvvuq/.tAAuvv/Asusuq./.NNuuq./..usv.'),
    'goblin':(-4,-2,'...ttt./t.tuuusq.t/uutAuAusuu/.suutsuss./..NAAOu.../...Ass.'),
    'orc':(-3,-2,'..ttuuu./t.uuuss.t/suAHuAHus/.suutuus./.NOAAAOu./..AssAs.'),
    'kobold':(-4,-3,'....O..O/....tuu/..tttuus./.tuAHAuss/AuutussA./.ONAOus../...AAA..'),
    'gnome':(-2,-1,'tttuss./tAuAuqL/LLLsOOQ/NOANOQ./.OQOQ../..O..'),
    'giant':(-3,-2,'..vwwvq/.tttuuv/.AuAuuv/ttuusu./suAAOus/.AAAAR.'),
    'ogre':(-3,-2,'.ttuu./ttuuss./uAuAutu/tusuOus/OAAAYNs/.AAAAR.'),
    'troll':(-3,-3,'....w..w/..wwwvv/.tttuuss.t/.AHAHAuus./tuusuusA./u.NANOs../..AAAAR.'),
    'bull':(-4,-3,'N.......N/ON.ttt.NO/.OuuuuuO./..AHuAH../.ttttuus./.uAuAuus./..NuuNs.'),
    'gremlin':(-4,-2,'t..ttt..t/tuutuuuut/.AHAuAHA./..uusuA../..NANAN../...Ass...'),
    'nymph':(-2,-3,'..wvvv../.wwvvvq./vttuuvvq/tAuAuvvqw/utusuvvv./.AssA.qvv'),
    'leprechaun':(-2,-1,'Ltttus./uAuAusL/ttusCKK/XCCCKK./.XCK../..K.'),
    'spectacles':(-3,-2,'..wvvu./.vtuuuv/ANBAZBA/.PusPu./..uus..'),
    'helmet':(-3,-3,'..ZZP./.ZPPPR./ZPQZQPR/RAHAHAR/.PRARR./.OPQP..'),
    'machine':(-3,-3,'..PQP../.ZZPPPR/.PRRARR/.ABWWAB/.PRRRR./..QAR..'),
    'clockwork':(-3,-3,'..XHX../.ZblbPR/PbXXXbd/RAWHWAR/.QPARP./..KXK..'),
    'skull':(-2,-2,'.OOQ./NOOOQ/ARARQ/OAOOQ/.NAN.'),
    'dead':(-2,-2,'.QRvv./OQORR./ASQASv/OAQQR./.NAR..'),
    'frog':(-3,-2,'.tt.tt./tNAtANu/ttuuttus/sAAAAAs/.tuuss.'),
    'hood':(-3,-3,'...lb./..lbbd./.bAAAbd/.dHAHAd/.bdAAd./..lbd..'),
    'sentai':(-3,-3,'..llbb./.lbbbbb/.AAPPAA/.ZAAAAQ/..NZP../..dd...'),
    'halfling':(-2,-2,'wvwwvq/vutuvu/tAuAuL/utuuus/.sss..'),
    'child':(-2,-2,'.wvv./vttuv/uAuAu/tuusu/.uus.')
}

_HAT = {
    'swept':(-2,-3,'..wvvqv/.wvvuq./v...vq.'),
    'crest':(-2,-4,'..llbb/.lb..d/QZZPP./PPXQPR'),
    'feather':(-3,-4,'.....Z./....ZP./..lbbd./lllbXbdb'),
    'turban':(-3,-3,'..lll./.lbbbd./bbXlbdd'),
    'point':(-4,-5,'......lbb/.....lb../....llbd./...XHKXdd/llbbbbbbbd'),
    'gnome':(-3,-5,'.....l../....lb../...lbbd./..llbbbd/lbXbbbbdd'),
    'bent':(-4,-5,'...ll../..l.bbd/...lbbbd/..llbbbb/.bbbXdddd'),
    'visor':(-3,-3,'..lbbl./.lbXbbd/bdXXddd'),
    'cap':(-4,-3,'..llbbbb/..lbHXbd/XXbbXddd'),
    'brim':(-4,-3,'...llbb./..lbXKbd/llbbbbbbb'),
    'band':(-2,-3,'..wvv./vwvvvq./llbbbddbb'),
    'bun':(-2,-4,'....wvv/..wwvvq/.wvvuq./v...vq.'),
    'leaf':(-2,-4,'...l.l/..lbbl./.wwvvvq/.v..XOU'),
    'mohawk':(-2,-4,'...lb.l/..lbbd./.lbddd.'),
    'sallet':(-3,-3,'..ZPPP./.ZPPRPR/NZPPXRR'),
    'plume':(-3,-4,'..llbbd./.NPP.lb./ZQXZPP./PPQZPRR'),
    'samurai':(-3,-4,'...b.../X.lbb.X/XbbXbbX/.XXHXX.'),
    'crown':(-2,-4,'X.H.X/HXXXH/XXWXK'),
    'bandana':(-2,-3,'..llbb./.lbbbdb/llbddddbd'),
    'tophat':(-3,-5,'.llbbbd/.lbbbdd/.lbbbdd/.AKXKAA/llbbbbbbb'),
    'doctor':(-2,-3,'.NDNO/NDDDN/NNDNNO'),
    'toque':(-3,-4,'.NN.NNO/NNNNNNO/.NNOOO./.NNOOQ.'),
    'lamp':(-3,-3,'..lbb./.lbbbd./bHNXbbb'),
    'beanie':(-3,-4,'...O./..lbbl./.lbbbbb/.lbdXld'),
    'antenna':(-2,-4,'B....B/.P..P./.PQPP.'),
    'pad':(-3,-3,'.FGF.GF./VGFWWGFF')
}

# Head of an implement centered on the shaft. Positive height means
# a long staff runs through the closed hand to the ground.
_TOOLS = {
    'blade':(-1,'..Z/.NP/.ZP/.ZP/.PQ/XHX',0),
    'sabre':(-2,'N/Z/.Z/.ZP/..ZP/.XHX',0),
    'knife':(-1,'..N/.NP/.P./KXK',0),
    'spear':(-1,'.Z/NZP/.P./.X./.K.',1),
    'trident':(-1,'XHX/XXX/.X.',1),
    'axe':(-2,'N..P/ZNXX/ZPKR/P.K.',0),
    'hammer':(-2,'NZZX/PPXR/..K./..J.',0),
    'pick':(-2,'.NPP./ZPKRP/P.K.R/..K..',0),
    'maul':(-1,'.O./XPX/PPQ/.J.',0),
    'staff':(-1,'.x./xNy/.z./.X./.K.',1),
    'rod':(-1,'.x./xNy/.K.',0),
    'torch':(-1,'..H/.CC/CHC/DXY/.K.',0),
    'book':(-1,'N.N/NON/OOO/XKX',0),
    'lamp':(-1,'.X./XHX/XNX/.K.',0),
    'scroll':(-1,'.OO/NXQ/OXO/OP.',0),
    'purse':(-1,'XKX/.J./KXK/XHJ/.K.',0),
    'cross':(-1,'.N./NXN/.X./.K.',1),
    'potion':(-1,'.K./.Z./Zxy/xyy/.z.',0),
    'wrench':(-1,'N.P/ZZP/.P./.P.',0),
    'baton':(-1,'.P./.Q./.R./.R.',0),
    'lens':(-1,'.X./XZX/XBX/.X.',0),
    'pistol':(-2,'NZZZ/QPPR/..J.',0),
    'rifle':(-2,'P../ZP./.ZP/.PJ/..K',0),
    'flower':(-1,'.U./UHU/.UF/GF.',0),
    'star':(-1,'.x./xNy/.z.',0),
    'claw':(-2,'O..N/NO.O/utu./.su.',0),
    'bone':(-1,'O.N/OOO/.O./.Q.',0),
    'club':(-1,'XXK/XKJ/XKJ/.K.',0),
    'lute':(-1,'.K./.X./.K./XXX/XAK/.K.',0),
    'pan':(-1,'.QP/ZQP/QPR/.R.',0),
    'chain':(-1,'PRP/RAR/PRP/.R.',0),
    'stick':(-1,'.X./.K.',1),
    'fan':(-2,'N.l.l/NlllO/lXbOb/.XbX./..X..',0),
    'bomb':(-2,'..CH./.JA../.QRR./PXRAR/.RAR.',0),
    'bell':(-1,'.X./.K./XHK/XKK/.X.',0),
    'whip':(-2,'.XX./K..X/J..K/...K/..K.',0),
    'dart':(-2,'N.../.P../..X./.D.D',0)
}

# The first explicit noun wins. The original notes are also consulted
# so a named weapon in a kit outranks the profession's usual prop.
_TOOL_WORDS = (
    ('trident','trident'), ('cross','cross|priestess|priest|cleric'),
    ('bow','bow|archer|longbow|bowman|hunter|ranger'), ('sabre','sabre|saber|samurai|cutlass'),
    ('pick','pick|miner|digger|pickaxe'), ('hammer','hammer|smith|blacksmith'),
    ('axe','axe|axeman|woodcutter|barbarian|berserker|viking'), ('maul','maul|mace|macer'),
    ('knife','knife|thief|dagger|dirk|cutpurse|rogue|assassin'),
    ('rifle','rifle|rifleman|sniper|gunner|gunman|marksman|sharpshooter|crossbow|arbalest|shooter|musket|shotgun|ak-47'),
    ('pistol','gun|pistol'), ('wrench','wrench|mechanic|engineer|tinker'),
    ('spear','spear|pikeman|sentry|pike|lance|spearman|polearm'),
    ('blade','blade|knight|sword|swordsman|paladin|duelist|fighter|swordfighter|warrior|guard|soldier'),
    ('potion','flask|potion|bottle|vial|chemist|scientist|alchemist|healer|nurse|doctor'),
    ('torch','torch|candle'),('lamp','lamp'),('purse','purse|coins|merchant|shopkeeper'),
    ('staff','staff|sceptre|scepter|mage|sorceress|sorcerer|wizard|summoner|warlock|witch|wizardry|shaman|magician'),
    ('rod','rod|wand'), ('book','book|tome|folio|teacher|scribe|scholar|librarian'),
    ('pan','pan|chef|cook'), ('lute','lute|musician|bard|guitar'), ('baton','baton'),
    ('lens','detective|magnifying'),('flower','flower'),('club','club'),('bone','bone club'),
    ('chain','prisoner|convict|chain'),('stick','stick'),('scroll','scroll'),('claw','claw|claws|fingertips'),
    ('star','arc|magic|orb|spark|sparkles|spell light'), ('bomb','bomb'), ('whip','whip'),
    ('bell','bell'), ('dart','dart|blowdart'), ('fan','fan')
)


@lru_cache(maxsize=512)
def _noun(exp):
    return re.compile(r'\b(?:'+exp+r')\b')


def _choose(n,table):
    return next((v for v,exp in table if _noun(exp).search(n)),None)


class _Scene(Canvas):
    def __init__(self, base, r, skin='KLO', hair=None, gem=None):
        super().__init__()
        self.r = r
        self.inks = dict(zip('dblsutqvwxyz', _RAMP[base]+skin+
                             (hair or r.choice(_HAIR))+(gem or r.choice(_GEM))))

    def draw(self,x,y,rows):
        for j,row in enumerate(rows.split('/')):
            for i,c in enumerate(row):
                if c!='.':
                    self.dot(x+i,y+j,self.inks.get(c,c))

    def design(self,x,y,table,key):
        if key in table:
            dx,dy,rows = table[key]
            self.draw(x+dx,y+dy,rows)

    def finish(self,inks):
        self.outline()
        return _finish(self.tile(),inks)


# Expose the material in one continuous patch, with a seam or clasp.
_TORSO = {
    'mail':(-2,'ZPblP/PlZbd/.PPRd/KKXJR'),
    'coat':(-2,'lOObd/.lPbd/.bXbd/.dXdd'),
    'plate':(-3,'lZPPPZb/.NPPQR./.bZPdR./.RXXJR.'),
    'surcoat':(-2,'lOlOb/lONOd/.XNbd/JKXJR'),
    'cassock':(-2,'OlNQd/bOXOd/.bObd/.bObd'),
    'field':(-2,'lblOd/.lObd/.Obbd/KXXXJ'),
    'sash':(-2,'lblbX/lbOXb/.OXbd/.KXKR'),
    'cloak':(-2,'Llblb/bXlbd/.lbbd/.bbbd'),
    'robe':(-2,'OlblO/bObOd/.bXbd/.bbbd'),
    'shirt':(-2,'lltb./bbubd/.bbbd/.KXKJ'),
    'tunic':(-2,'blXlb/lbbbd/.blbd/KJXJR'),
    'apron':(-2,'lOObb/lNONd/.OOQd/KJXJK'),
    'lab':(-2,'NlZON/ONbNO/ORbOQ/OOXOR'),
    'rag':(-2,'lKuu./tuKus/.uuKs/XKQJJ'),
    'kop':(-2,'lONbX/lbXPX/lbXbd/.RXRR'),
    'engineer':(-2,'lKOXb/lOXbd/ONKbd/KQXJK'),
    'nymph':(-2,'tlul./.lXb./.bld./.blb.'),
    'goblin':(-2,'ltKKb/buKKs/.buKd/KXKJ.'),
    'giant':(-3,'ttKttut/uubKuus/tuubKus/.AJXHRA'),
    'ogre':(-3,'.uKKtu./.tttuus/tttusss/ARXHKRA'),
    'troll':(-3,'.tttvvq/tuuuKus/uutKuss/.RXKAR.'),
    'ribs':(-2,'lNOOQ/lARAd/.NOOQ/.RARd'),
    'machine':(-2,'ZPXPZ/PWAWP/.PBPQ/RPPPR'),
    'clockwork':(-2,'lXXlb/bXAXb/.XXXd/RbPbR'),
    'gi':(-2,'NlbON/ONObQ/.ObbQ/AAXAA'),
}

# Stances. X offsets are relative to the waist. Toe heights are measured
# from the ground. The far leg is one value darker than the leading one.
_POSE = {
    'rest':((-1,1,0),(-2,2,0),(-2,1,0),(-1,2,0)),
    'stride':((-3,4,1),(-4,2,0),(-4,3,2),(-2,4,0),(-3,1,0)),
    'leap':((-3,3,2),(-2,4,2),(-3,2,1),(-1,4,2)),
    'bend':((-3,3,0),(-4,1,1),(-1,2,1),(-2,3,1),(-2,1,1)),
    'kick':((-5,2,3),(-4,1,4),(-5,1,2)),
    'march':((-2,3,0),(-3,2,0),(-2,4,1),(-3,1,1)),
    'float':((-2,2,1),(0,3,1),(-1,3,2),(-3,1,1)),
}


def _pose(r,n):
    if 'kick' in n:
        return 'kick'
    if 'swept wing' in n or 'winged' in n or 'swept feather' in n or n.startswith('flying '):
        return 'float'
    if 'kneeling' in n or 'crouch' in n:
        return 'bend'
    if 'strid' in n or 'rush' in n:
        return 'stride'
    if 'bounding' in n or 'leap' in n:
        return 'leap'
    return r.choice(('rest','march','rest','stride','bend','leap'))


def _legs(c,x,hip,floor,pose,kind):
    r = c.r
    l,h,t = r.choice(_POSE[pose])
    heavy = kind in ('giant','ogre','troll','machine')
    for far,dx in ((True,h),(False,l)):
        toe = min(13,max(2,x+dx))
        lift = t if far==(pose!='kick') else 0
        y = floor-lift
        knee = x+dx//2
        if not far and pose in ('bend','kick','march'):
            knee -= 1
        ky = max(hip+1, y-2) if pose!='kick' or far else min(hip+1,y)
        for offset,tone in ((1,'R'),(0,'d' if far else 'b')):
            c.path(c.inks.get(tone,tone), x+int(far)+offset,hip,knee+offset,ky,toe+offset,y-1)
        if heavy:
            c.line(knee-1,ky,toe-1,y, c.inks['d' if far else 'u'])
            c.draw(toe-1,y-1,'usR/QRRA' if far else 'tuus/OOQR')
        elif kind in ('gremlin','goblin','kobold','gnoll'):
            c.draw(toe-1,y-1,'.us/OOd')
        elif kind=='nymph':
            c.draw(toe-1,y-1,'.lu/bbd')
        elif kind=='kop' or kind=='leprechaun':
            c.draw(toe-1,y-1,'.XR/PRR')
        elif pose=='kick' and not far:
            c.draw(toe-1,y-1,'.lP/ORR')
        else:
            c.draw(toe-1,y-1,'.KR/JJR' if far else r.choice(('.KR/XJR','.PR/QQR','.XR/KJR')))


def _mantle(c,x,y,n,tool,coat,kind,pose):
    r = c.r
    if ('gargoyle' in n or kind=='bat' or kind=='gremlin' and pose=='float'):
        # A tall outer joint and a scalloped flight membrane leave a
        # notch between the top of the head and the bat wing.
        wing = r.choice((
            '....ll/...lbR/..lbR./..lbd./.lbdb./.lbdbd/lbdbd./bdbd../bb.d..',
            '...ll./..lbbl/.lbR.d/.lbb../lbdbb./lbdbdb/bdbbd./bdbd../bd....',
            '.....l/....lb/...lbd/..lbb./.lbdb./.lbbdb/lbdbd./bbd.../bd....'
        ))
        c.draw(10,0 if 'clipped' not in n else 3,wing)
    elif kind=='nymph' and pose=='float':
        c.draw(10,r.choice((0,1)),r.choice((
            '....NZ/...NWP/..NZP./.NZWP./.ZWP../NZP.../ZW..../PWWZ../..PZW./...PZP',
            '...NZ./..NWWZ/.NWZP./.ZWPP./ZWP.../WP..../PWZ.../.PZW../...NZ.',
            '.....N/....NZ/...NZP/..ZWWP/..WZP./.ZWP../ZWP.../ZPWZ../..PZWZ/....P.'
        )))
    elif pose=='float' or 'fairy' in n or 'wings' in n:
        wing = r.choice((
            '.....l/....ll/...llb/..lblb/.llbdb/lbld.b/bld..d/bb..../d.....',
            '...ll./..lbbb/.lb..d/.bb..d/llb..b/lbbd.b/bddd../b.d...',
            '....N/...NZ/..NZP/.NZP./ZZPPZ/PZPP./bbd..'
        ))
        c.draw(15-max(map(len,wing.split('/'))),max(1,y-6),wing)
    elif tool=='bow':
        c.draw(min(11,x+2),y-3,'..ZO/.OQ./.Q.K/KKX./XKJ/KKJ/JJ.')
    elif 'pack' in n or 'tourist' in n or tool in ('wrench','pick'):
        c.draw(min(11,x+2),y-r.choice((1,2)),r.choice((
            '.XXK/XLXK/KKJJ/KXXX/KKXJ/KJJJ',
            '.ZO./QQPR/PRXQ/PRXQ/QRPQ/.RR.',
            '.XJK/XKXJ/KKXJ/KJJJ')) )
    elif kind in ('kobold','serpent','rat'):
        c.draw(x+1,y+1,r.choice((
            '....t/....u/...tu/...us/..us./uus../ss...',
            '.....t/....tu/.tttus/uuuss./sss...',
            '....t/....u/....s/.ttus/uuss.')))
    elif kind in ('nymph','elf') and r.randrange(3):
        c.draw(x+2,y-2,r.choice(('wv../vvqw/.vvv/.qvq/..qv/..v./.w..',
                                   'wv../vqw./.vv./.v../.vvw/..vv/...q','vvw./vvvq/vvv./qvw./.vvv/..vq')))
    elif kind=='troll':
        c.draw(x+1,y-r.choice((1,2,3)),r.choice((
            '.tttu/ttuus/ttuus/uuuss/uuus./uss..',
            '....t/.tttu/ttuu./uus../uu...',
            't.t../.tus./tuuus/uuuss/uus..')))
    elif coat in ('plate','cloak','robe','cassock') or pose in ('stride','leap'):
        c.draw(x+1,y,r.choice(('bb.../blb../lblb./bblbb/bd.bb/dd..b/d....',
                               'bb../blb./blbb/bbbl/bddb/bd.d/dd../d...',
                               'bb.../blb../lblbb/lbbbl/bddbb/dd.../d....')))


def _rear(c,x,y,kind,tool,n,bulky):
    r = c.r
    ex,ey = min(13,x+3+int(bulky)),y+r.choice((1,2))
    hx = min(14,x+r.choice((3,4,5,6)))
    hy = y+r.choice((-2,-1,0,1,2,3))
    if kind=='troll':
        hy = min(y+r.choice((-2,-1,1,2,3,4)),12)
    c.path(c.inks['d'],x+1,y+1,ex,ey+1,hx,hy+1)
    c.path(c.inks['b'],x+1,y,ex,ey,hx,hy)
    if bulky:
        c.draw(ex-1,ey-1,'tus/uss/sd.')
    if tool=='fist':
        c.draw(min(12,hx-1),hy-2,'ttt/utu/.AA/.lb')
    elif ('shield' in n or 'knight' in n or 'guard' in n) and kind not in ('troll','giant','ogre'):
        c.draw(min(11,hx-1),min(hy-1,10),r.choice((
            'NZZP/ZbXP/PXbP/.PP./..R.',
            '.ZZ./ZllP/PbXP/.bd./.PR.',
            '.ZO./PbbQ/POXP/PdbQ/.PP.')))
    elif kind=='kop' and 'salute' in n:
        c.draw(x+2,y-2,'tt./.us/.lb')
    elif kind in ('gremlin','troll'):
        c.draw(min(12,hx-1),hy,'uus/tuu/OOO')
    elif 'coin' in n or kind=='leprechaun':
        c.draw(min(12,hx-1),hy,'.us/KXK/XHX/.K.')
    elif tool=='staff' and r.randrange(3)==0:
        c.draw(min(12,hx-1),hy-2,'.x./xNy/.z./tu.')
    elif 'dualwield' in n:
        c.draw(hx-1,hy-4,'..N/.NP/.P./XHX/.us')
    else:
        c.draw(hx-1,hy,r.choice(('tu/.s','us','tu/us')))


def _weapon(c,x,y,tool,kind,pose):
    r = c.r
    if tool=='rifle':
        # Carry the muzzle forward at shoulder height. A vertical
        # barrel was indistinguishable from a short sword.
        hy = min(10,y+r.choice((1,2)))
        hx = min(5,x-2)
        c.path(c.inks['d'],x+1,y+1,hx,hy+1,3,hy)
        c.draw(0,hy-2,r.choice((
            '....PP../P.ZZAAQP/RPPRQKJJ/...uA.J.',
            '...ZZP../ZPZARQPP/RRRPAKJJ/..utA.K.',
            '..P..Q../PPZZZPQP/RRRPAKJJ/..utu.J.'
        )))
        c.draw(max(3,x-3),hy,'.tu/us.')
        return
    if tool=='fist':
        hx,hy = r.choice((1,2,3)),y+r.choice((-1,0,1))
    elif tool=='bow':
        hx,hy = 1 if x<=8 else r.choice((1,2)),min(y+2,10)
    else:
        wide = kind in ('troll','gremlin','kobold','goblin','orc','bull','giant','ogre','cat','bat','alien','hound','serpent')
        hx = max(2,min(x-(6 if wide else 5),r.choice((2,3,3,4))))
        hy = min(11,max(5,y+r.choice((-1,0,1,1,2,3))))
    if tool in ('blade','sabre','lute'):
        hy = max(7,hy)
    if kind=='troll' and tool=='claw':
        hy = min(y+r.choice((0,2,3,4)),12)
    elbow = (x-2, min(11,max(hy,y+1)))
    c.path(c.inks['d'],x-1,y+1,*elbow,hx,hy+1)
    c.path(c.inks['b'],x-1,y,elbow[0]-1,elbow[1]-1,hx,hy)
    c.draw(x-3,y,'lb/bd' if kind not in ('giant','ogre','troll') else 'tu/uu/us')
    if tool=='fist':
        c.draw(hx-1,hy-1,'.tt/ttu/usA/.lb')
        return
    if tool and tool!='bow':
        c.draw(hx+1,hy-2,'A/A')
    if tool=='bow':
        c.draw(hx-1,hy-4,'...X/..KP/.X.P/.K.P/X..P/.K.P/.X.P/..KP/...K')
        c.draw(0,hy-1,'.N.../NZXXX/.P...')
    elif tool in _TOOLS:
        dx,s,long = _TOOLS[tool]
        top = hy-s.count('/')-1
        if long:
            top = max(1,top-r.randrange(0,4))
            bottom = r.choice((12,13,14))
            c.line(hx,top+1,hx,bottom,r.choice(('J','K','Q')))
            c.dot(hx,bottom,'X')
        elif tool in ('blade','axe','sabre','hammer','club','pick','trident','knife','baton'):
            c.draw(hx,hy+1,'J/X')
        c.draw(hx+dx,top,s)
    if kind=='gremlin' and not tool:
        c.draw(hx-1,hy-1,'O.O/tuu/.s.')
    elif tool=='star':
        c.draw(hx-1,hy,'tuu')
    else:
        c.draw(hx,hy,'tu/sA')


def _headwear(kind,n,coat,r):
    if kind not in ('human','kop','elf','gnome','leprechaun','spectacles','orc',
                    'giant','troll','ogre','halfling','nymph','machine','skull','dead','dwarf'):
        return ''
    if 'king' in n.split() or re.search(r'\b(queen|empress|emperor|crown|coronet|royal|duke|prince|princess)\b',n):
        return 'crown'
    if kind=='kop':
        return r.choice(('cap','visor','cap','brim')) if 'detective' not in n else 'brim'
    if kind=='leprechaun':
        return 'tophat'
    if kind=='gnome':
        return r.choice(('gnome','bent'))
    if kind=='machine':
        return r.choice(('antenna','',''))
    if kind=='spectacles':
        return r.choice(('','lamp','band',''))
    if re.search(r'\b(priest|priestess|monk|prisoner|abbot|cleric|barbarian)\b',n):
        return ''
    if kind=='nymph':
        return r.choice(('leaf','',''))
    if 'samurai' in n:
        return 'samurai'
    if 'nurse' in n or 'healer' in n or 'doctor' in n:
        return 'doctor'
    if 'wizard' in n or 'witch' in n or 'mage' in n.split() or 'sorcer' in n:
        return 'point'
    if re.search(r'\b(cook|baker|chef)\b',n):
        return 'toque'
    if 'bard' in n or 'archer' in n:
        return 'feather'
    if 'lamp' in n or 'miner' in n:
        return 'lamp'
    if 'knight' in n or 'plume' in n or 'guard' in n:
        return r.choice(('plume','sallet','crest'))
    if kind in ('ogre','troll','giant','dwarf'):
        return r.choice(('band','mohawk','','','','')) if kind!='dwarf' else ''
    if kind=='orc':
        return r.choice(('sallet','band','mohawk','sallet',''))
    if 'brim' in n or 'tourist' in n or 'outlaw' in n:
        return 'brim'
    if re.search(r'\b(young|baby|little|child|boy|girl|kid)\b',n):
        return r.choice(('swept','bun','beanie',''))
    if coat in ('mail','plate'):
        return r.choice(('plume','crest','band','sallet','swept','bandana'))
    return r.choice(('bun','band','swept','brim','bandana','feather','turban','',''))


def _person(r,f,n,note,ink,size):
    t = n+' '+note
    corpse = (n not in ('undead slayer','non-undead slayer') and
              any(x in t for x in ('skeleton','undead','zombie','exposed skull','bone-white','bone highlights')))
    sparring = 'pugilist' in note or re.search(r'\b(boxer|boxing|taekwondo|martial|karate|kung[- ]fu|kickboxing)\b',n)
    dancing = 'dancer' in n.split()
    if corpse:
        kind = 'skull' if 'skull' in t or 'skeleton' in t else 'dead'
    elif f=='gnome' and 'clockwork' in n:
        kind = 'clockwork'
    elif 'minotaur' in n or 'broad muzzle' in note or _noun('bull').search(note):
        kind = 'bull'
    elif 'flayer' in t or 'illithid' in t:
        kind = 'flayer'
    elif n=='super ape':
        kind = 'ape'
    elif n=='hare-man':
        kind = 'hare'
    elif f=='human' and n.endswith(' potato'):
        kind = 'tuber'
    elif 'gnoll' in t or 'bugbear' in t or 'flind' in n or 'angular muzzle' in note:
        kind = 'gnoll'
    elif re.search(r'\b(?:deep(?:er|est)? one|kuo toa|frog|frogman|kappa|bullywug)\b',t):
        kind = 'frog'
    elif _noun('cat').search(note):
        kind = 'cat'
    elif _noun('alien').search(note) or n in ('alien','elona alien','battle alien'):
        kind = 'alien'
    elif (f=='humanoid' and _noun('kobold').search(note)) or 'snakeman' in n:
        kind = 'serpent'
    elif n in ('man-bat','horse man','rhino ruffian','minor rat-man','wolf robber'):
        kind = {'man-bat':'bat','horse man':'horse','rhino ruffian':'rhino',
                'minor rat-man':'rat','wolf robber':'hound'}[n]
    elif 'dwarf' in t or 'dwarven' in t or 'duergar' in t:
        kind = 'dwarf'
    elif 'halfling' in t or 'hobbit' in t:
        kind = 'halfling'
    elif 'goblin' in t or 'gobblin' in n:
        kind = 'goblin'
    elif 'sentai' in t:
        kind = 'sentai'
    elif re.search(r'\b(automata|automaton|android|machine|robot|clockwork|cyborg|riveted hull)\b',t):
        kind = 'machine'
    elif sparring:
        kind = 'hood' if 'assassin' in n else 'human'
    elif f=='quantmech':
        kind = 'spectacles'
    elif f=='human' or f=='humanoid':
        if re.search(r'\b(drow|hedrow|elf|elven|woodelf|elflord)\b',t):
            kind = 'elf'
        elif re.search(r'\b(rogue|ninja|assassin|thief|hooded|hood|spy|shinobi)\b',t):
            kind = 'hood'
        elif re.search(r'\b(knight|paladin|armored|samurai|guard|templar)\b',t):
            kind = 'helmet'
        elif re.search(r'\b(alchemist|scientist|engineer|goggles|researcher)\b',t):
            kind = 'spectacles'
        else:
            kind = 'human'
    elif f in ('giant','ogre','troll') and 'shaggy mane' in note:
        kind = 'bull'
    else:
        kind = f
    bulky = f in ('giant','ogre','troll')
    if corpse:
        coat = 'ribs'
    elif sparring:
        coat = 'gi'
    elif bulky or f in ('kop','nymph'):
        coat = f
    elif kind in ('goblin','machine','clockwork'):
        coat = kind
    elif f=='quantmech':
        coat = 'engineer'
    elif kind=='helmet':
        coat = 'plate'
    elif kind=='hood':
        coat = 'cloak'
    elif kind=='spectacles':
        coat = 'lab'
    else:
        coat = _choose(t,(('cassock','cleric|priest|priestess|cassock|monk|abbot|nuns?'),
                          ('robe','robe|wizard|mage|witch|sorcerer|summoner|shaman|sorceress'),
                          ('apron','smith|baker|cook|blacksmith|apron|healer|nurse|doctor'),
                          ('plate','armor|armour|plate|knight|paladin|guard|helm'),
                          ('sash','sash|performer|bandit|pirate|dancer|rogue|martial|bard'),
                          ('mail','fighter|mail|samurai|warrior|soldier|adventurer'),
                          ('field','engineer|field|woodsman|trooper|tourist|traveller'),
                          ('rag','tattered|raider|beggar|barbarian|feral|hobo|survivor')))
        coat = coat or r.choice(('shirt','tunic','coat','field','sash'))
    tool = _choose(n,_TOOL_WORDS) or _choose(note,_TOOL_WORDS)
    if sparring:
        tool = 'fist'
    elif dancing:
        tool = 'fan'
    elif tool=='blade' and ('rifle' in note or 'trooper' in n and 'clockwork' in n):
        tool = 'rifle'
    elif tool=='blade' and ('polearm' in note or 'spear' in note) and not _noun('blade|sword').search(n):
        tool = 'spear'
    elif kind=='clockwork' and 'claw' in n:
        tool = 'claw'
    elif 'guarded fist' in note and not _choose(n,_TOOL_WORDS):
        tool = 'fist'
    if not tool:
        tool = r.choice({
            'orc':('axe','blade','maul','spear','bow'),
            'kobold':('knife','spear','maul','bow','club'),
            'goblin':('knife','club','purse','spear'),
            'gremlin':('claw',None,None),
            'ogre':('club','maul','axe','bone'),
            'giant':('club','hammer','maul','axe','spear'),
            'troll':('claw','club','bone'),
            'kop':('baton','book','lens'),
            'nymph':('star','flower',None,None),
            'gnome':('pick','hammer','spear','potion','wrench'),
            'dwarf':('pick','axe','hammer'),
            'leprechaun':('stick',None,'purse'),
            'hood':('knife','purse','sabre'),
            'machine':('wrench','pistol'),
            'clockwork':('wrench','hammer','rifle'),
            'spectacles':('wrench','potion'),
            'helmet':('blade','spear'),
            'elf':('bow','staff','sabre'),
            'flayer':('star','staff',None)
        }.get(kind,('stick','torch','scroll',None,None)))
    hat = _headwear(kind,t,coat,r)
    if kind=='helmet':
        hat = 'samurai' if 'samurai' in t else r.choice(('plume','crest','','sallet'))
    if f=='kop' and kind in ('skull','dead'):
        hat = 'cap'
    if sparring:
        hat = 'band' if kind=='human' else ''
    if 'without a crown' in n:
        hat = 'swept'
    if kind=='frog' and 'lily pad' in note:
        hat = 'pad'
    if kind=='clockwork':
        hat = r.choice(('antenna','lamp',''))
    hair = r.choice(_HAIR)
    if kind in ('orc','goblin','frog'):
        skin = r.choice(('VFG','VFG','VWG','FGH'))
    elif kind in ('kobold','gnoll','giant','troll','ogre','gremlin','bull'):
        skin = {'A':'ARQ','D':'YCL','H':'KXH','C':'KCL','Y':'YDU','B':'VBZ',
                'E':'PBZ','I':'STU','J':'KXL','N':'PZO','Q':'RPO','V':'VGW',
                'F':'VFG'}.get(ink[0],_RAMP[ink[0]])
    elif kind in ('machine','sentai','clockwork'):
        skin = 'RPZ'
    elif kind in ('skull','dead'):
        skin = 'RQO'
    elif 'drow' in t:
        skin,hair = 'SRP','PZN'
    else:
        skin = r.choice(('KLO','JLO','KLO','JLO','LON'))
    if kind=='nymph':
        hair = _RAMP[ink[0]]
    if 'old' in n.split() or 'elderly' in n:
        hair = 'RQN'
    gem = _choose(n,(('HCY','fire|flame|lava|burning|hell'),
                     ('ZBW','ice|cold|winter|snow|frost|water'),
                     ('NXH','lightning|electric|light|storm|spark'),
                     ('GWF','poison|acid|toxic')))
    c = _Scene(ink[0],r,skin,hair,gem)
    pose = _pose(r,t)
    if (kind=='nymph' and re.search('faerie|fairy|pixie',n)) or kind=='bat':
        pose = 'float'
    if sparring:
        pose = 'kick' if 'boxer' not in n else r.choice(('stride','rest','march'))
    small = size<2 or kind in ('gnome','halfling','leprechaun','gremlin','goblin','kobold','hare')
    ey = max(5 if hat in ('gnome','bent','tophat','point') else 4,
             (5 if small else 4) + int(pose=='bend') + r.randrange(2))
    ey = min(6,ey)
    if bulky:
        ey = max(5 if hat=='point' else 4,4+int(f=='troll')+int(pose=='bend'))
    x = r.choice((8,9)) if bulky else r.choice((7,8,9,10))
    if kind in ('goblin','kobold','gnoll','gremlin','orc') or hat in ('point','bent','cap'):
        x = max(8,x)
    if kind in ('kobold','goblin','serpent','hound','rat','rhino','orc'):
        x = max(9,x)
    if kind in ('nymph','gremlin','bat') and (pose=='float' or 'gargoyle' in n):
        x = 7 if kind=='nymph' else 8
    mx = min(10,max(6,x+r.choice((-1,0,0,1)))) if not bulky else x+int(f=='troll')
    mid = max(6,min(10,mx+r.choice((-1,0,0,1))))
    sy = min(8,ey+2)
    hip = sy+3
    floor = 13 if pose=='float' else 14
    _mantle(c,mx,sy,t,tool,coat,kind,pose)
    _legs(c,mid,hip,floor,pose,kind)
    _rear(c,mx,sy,kind,tool,t,bulky)
    if coat in ('robe','cloak','cassock','nymph'):
        c.draw(mid-3,hip,r.choice((
            '..blb../.lblbb./lblbbdd/lb.dd.d',
            '.bbb.../.lblbd./.lbblbd/bd.bbdd',
            '..blb../.lbblb./bllbbdd/.b..bd.'
        )))
    dx,s = _TORSO[coat]
    c.draw(mx+dx,sy,s)
    _weapon(c,mx,sy,tool,kind,pose)
    if f=='nymph' and pose!='float' and r.randrange(3):
        c.draw(x+2,ey+1,r.choice(('wv../vvqw/.vvv/..vv/...q','vw../.vw./..v./.vv./..qw',
                                 'wv../vvqw/.v../.q..','wv./.vq/vq.')))
    c.design(x,ey,_FACE,'human' if kind=='kop' else kind)
    if 'doppelganger' in n:
        c.draw(x+1,ey-2,'PQ./QPQ/AZQ/PP./RA.')
    if 'horned' in t or 'viking' in t or 'barbarian' in n:
        c.draw(x-3,ey-3,'O.....O/NO...ON')
    c.design(x,ey,_HAT,hat)
    if f=='nymph' and not hat and r.randrange(3)==0:
        c.draw(x+1,ey-3,'.l./lXl/.G.')
    elif kind in ('giant','ogre','troll') and r.randrange(3)==0:
        c.draw(x+2,ey+2,r.choice(('N.P/QPQ/.R.','lO./lbd/ddd','.X./XKX/.J.')))
    elif kind=='kobold' and r.randrange(3)==0:
        c.draw(x+2,ey-2,r.choice(('..O/NO./.b.','..l/ldd/.bd','.Z./lbd/.d.')))
    if kind=='clockwork':
        c.draw(mx+2,sy+1,'.X./XAX/.X.')
    return c.finish(ink), ', '.join(s for s in (kind,hat,coat,tool,pose) if s)


def _drider(r,n,ink):
    c = _Scene(ink[0],r,'SRP','PZN')
    # A rounded, suspended abdomen and four pairs of angular legs.
    for side in (-1,1):
        for j in range(4):
            knee = 8+side*(3+j)
            rise = r.choice((7,8,9,10))
            c.path(c.inks['b' if j%2 else 'd'],8,11,knee,rise,
                   knee+side*(j%2),r.choice((12,13,14)))
            c.dot(knee,rise,c.inks['l'])
    c.draw(4,8,'..lllbb../.lblblbb./bbRlXRbbd/bbdRXRbbd/.bdAAAdd./..ddddd..')
    c.draw(6,5,'llbbd/bXblb/.KXK.')
    c.draw(10,4,r.choice(('..x./.xNy/..z./ub..','..N./.ZP./XHX./usb.','...N/..ZN/.QP./usb.')))
    _weapon(c,8,6,'blade' if n=='drider' else 'staff','elf','rest')
    c.design(8,3,_FACE,'elf')
    return c.finish(ink), 'Drider, silver hair and jointed spider legs'


# The withers, forehoof, rear hock and tip of the tail are separate
# controls. Keep a clear arch under the belly, even in a full gallop.
def _centaur(r,n,note,ink):
    if 'drider' in n.split():
        return _drider(r,n,ink)
    t = n+' '+note
    bones = 'undead' in t or 'skeleton' in t or 'bone-white' in t
    skin = 'RQO' if bones else r.choice(('KLO','JLO','JKL'))
    c = _Scene(ink[0],r,skin)
    x = r.choice((5,6,7))
    y = r.choice((8,8,9))
    end = max(x+6,r.choice((11,12,13)))
    # Hair of the tail is often darker than the horse's coat.
    tail = r.choice((
        '....w/.wwv./wvq../vqq..',
        '..wv./.wwvq/wvv.v/vq..q',
        'wvv./vvvq/.vvq/..vq/...v',
        'wv./vvv/..v/..q/.v./.q.',
        'wvv../.wvq./..wvq/...vv',
        '..w./.wq./wq../v...'
    ))
    c.draw(min(end-1,15-max(map(len,tail.split('/')))),y-r.randrange(1,4),tail)
    if 'wing' in t or 'flying' in t:
        c.draw(x+2,y-6,'.....N/....NZ/...NZP/..NZP./.NZPZ./ZPPZ../PP....')
    for j,dx in enumerate((x+1,end-2,x-1,end)):
        near = j>=2
        front = not j%2
        lift = r.choice((1,2)) if not near else (r.choice((0,1)) if front else 0)
        toe = min(14,max(2,dx+r.choice((-2,-1,0,1)) if front else dx+r.choice((-1,0,1,2))))
        toe = min(toe,x+1) if front else max(toe,end-2)
        if near:
            toe = min(toe,x-1) if front else max(toe,end)
        knee = max(2,dx-1 if front else dx+r.choice((0,1)))
        c.path(c.inks['b' if near else 'd'],dx,y+2,knee,11,toe,13-lift)
        c.dot(knee,11,c.inks['l' if near else 'b'])
        c.draw(toe-1,13-lift,'.b/OR' if near else '.d/PR')
    for j in range(x-1,end+1):
        c.draw(j,y,'l/b/b/d' if j in (x-1,x,end-1,end) else 'l/b/d')
    c.draw(end-2,y-1,'.lb/llb/bbd/.d.')
    c.draw(x,y,'llld/bbbd/dXdd')
    c.draw(x+1,y-1,'.XX/.bX/.K./.X.')
    c.draw(x+2,y+2,'dd')
    if 'leocentaur' in n:
        c.draw(end,y+1,'vv/wv/q.')
    # High, bent rear arm over the saddle. Wrist clears the mane.
    c.draw(x+1,y-3,r.choice(('bb./.lb/.us','lb.t/.bbu','llb/.d./.us','...u/.lbu/bb..')))
    c.draw(x-2,y-3,r.choice(('lZPb/lbbd/.XK.','llXb/blXd/.JK.','lOXb/bXbd/KXJ.')))
    ey = y-5
    tool = _choose(n,_TOOL_WORDS) or r.choice(('bow','blade','spear','sabre','axe','trident'))
    _weapon(c,x,y-2,tool,'centaur','march')
    if bones:
        c.draw(x-2,ey-2,'.OO./NOOQ/ARAR/OAOQ/.NA.')
    elif 'minocentaur' in n:
        c.draw(x-3,ey-2,'O..v..O/.NtttN./.AHuHA./.tuutu./.uAuAu.')
    else:
        c.draw(x-2,ey-2,r.choice((
          '.wvq/vtuv/tAuuv/.usvq',
          '.ZPQ/PXRQ/tAuuv/.us.v',
          '..wvq/.vvtuv/.uAusv/..us.v'
        )))
    if any(v in n.split() for v in ('king','queen','lord','prince','chief')):
        c.draw(x-2,ey-3,'X.H.X/XXZXX')
    else:
        c.draw(x,ey-3,r.choice(('..ll/bbl.','...w/qvvv','..N/PZ.','.../..v','..b./blb./..bd')))
    return c.finish(ink), 'Centaur, split hooves and raised '+tool


_SHELLS = {
    'metal': ('ZPZlPPb/PRbbbdP/.bXyXb./.dPXPd./..PRP..',
              'llZPXlb/blZQbbd/RPbblPR/.QZPQd./.RddQR.'),
    'stone': ('ltll.bb/lbdlblb/bdddblb/.lblbd./.ddd.d.',
              'l.lllbb/lblbdlb/bbdblbb/.dbbbd./..dd.d.'),
    'jewel': ('..N.l../.Zllbb./ZblXbll/.bdxbd./..bdb..',
              'l..N..l/blNZllb/dlbZlbd/.dlbbd./..dbd..'),
    'wood':  ('llbllbl/blbdbbl/bdbblbd/.dbdlb./.ddbd..',
              'blb.blb/lblbbdb/bKXJXXJ/dbblbbd/.dbd.b.'),
    'flesh': ('.tuluu./uuAuQl./buRuuu./.uQsuus/.sussu.',
              '.tuubs./uuuQus./buuuuRu/.usuQus/..uss..'),
    'rags':  ('lll.bll/blObblb/dbbObbd/.llblbd/bd.bb.d',
              'lllbblb/.bXllb./.JbXJb./bbJbdbb/d.db..d'),
    'paper': ('.NZZPP./NZPZPZP/PZPPZPQ/.PQPQR./.b.d.b.',
              '.Nllbl./Nlblbld/.blbdbd/lbldbbd/.d.db..')
}


def _construct(r,n,note,ink):
    shell = _choose(n,(
        ('jewel', 'ruby|diamond|ice|sapphire|emerald|amber|quartz|amethyst|crystal|glass|obsidian|gem|pearl'),
        ('stone','stone|rock|marble|granite|clay|salt|sand|gravel|statue|concrete|lava|mud'),
        ('wood','wood|wooden|teak|bamboo|timber|oak|tree|straw|hay|scarecrow|rope'),
        ('rags','cloth|leather|sack|hide|silk|jeans|rags|rag|cotton|wool'),
        ('paper','paper|paperback|book|card|scroll|parchment|origami'),
        ('flesh','flesh|fleshy|muscle|meat|brain|skin|blood|wax'),
        ('metal','gold|iron|silver|copper|titanium|bronze|steel|tin|brass|android|machine|robot|plate|aluminium|aluminum')))
    shell = shell or r.choice(('metal','stone','metal','jewel','stone','wood'))
    skin = {'A':'ARQ','D':'YCL','H':'KXH','C':'KCL','Y':'YDU','B':'VBZ',
                'E':'PBZ','I':'STU','J':'KXL','N':'PZO','Q':'RPO','V':'VGW',
                'F':'VFG'}.get(ink[0],_RAMP[ink[0]])
    c = _Scene(ink[0],r,skin)
    x = r.choice((6,7,8,9))
    y = r.choice((5,6,7))
    # Bearing under the central plate. An extended stride needs a shin
    # between knee and sole. Far boot is polished only along the top.
    for side in (1,-1):
        step = r.choice((2,3,4))
        foot = x+side*step
        lift = r.choice((0,0,1,2)) if side==1 else 0
        knee = x+side*r.choice((1,2))
        c.path('R',x+side,y+3,knee,11,foot,13-lift)
        c.path(c.inks['b'],x+side+1,y+3,knee+1,11,foot+1,13-lift)
        c.draw(knee-1,10,'lbb/bbd/.d.')
        c.draw(foot-2,12-lift,r.choice((
            '..lb/.lbb/lbbd','..l./llbd/bddd','.lb./.bbd/PPPR','..b./.lbd/lb.d')))
    for side in (1,-1):
        sx = x+3*side
        ex = min(13,max(2,x+r.choice((5,6))*side))
        sy = y+r.choice((-1,0,1))
        lift = r.choice((-4,-2,1,2,3,4,5))
        hy = max(2,min(12,y+lift))
        hx = min(13,max(2,ex+r.choice((0,side))))
        c.path(c.inks['d'],sx,y+1,ex,y+2,hx,hy+1)
        c.path(c.inks['b'],sx,sy,ex,sy+1,hx,hy)
        c.draw(sx-1,sy-1,r.choice(('llb/lbd/bbd','l.l/lbb/bbd','.ll/bbd/dd.','.l./llb/bbd')))
        if shell=='jewel':
            c.draw(sx-1,sy-2,'.N./NlZ/lbb')
        c.draw(hx-1,hy-1,r.choice(('.lb/lbb/dbd','llb/bbd/dd.','l.b/bbb/.d.', 'lb./blb/dbd')))
    c.draw(x-3,y,r.choice(_SHELLS[shell]))
    # Dark seams keep the shoulder, forearm and boot distinct even
    # in the near-monochrome stone and polished metal variants.
    c.draw(x-3,y+1,'d.....d/Ab...bA/..ddd../.dAAAd.')
    if shell=='flesh':
        c.draw(x-1,y+1,'AYD/YDR')
    elif shell=='stone':
        c.draw(x-1,y+1,r.choice(('bRA/.x./R.d','bAb/.xb/.AR','ARA/.x./.dA')))
    else:
        c.draw(x-1,y+1,r.choice(('RXR/XyX/.R.','PyR/.z./.R.','XyX/ARA','.N./byd/.z.')))
    if shell=='wood':
        c.draw(x-3,y-5,r.choice(('..X...K/.XKKXXX/XXKJXKX','J....J./K..X.K./.K.KKJ.','.l..l../.b.bl.b/..bldb.')))
    elif shell=='metal':
        c.draw(x-2,y-5,r.choice(('..b../.lbd./llbbd','....y/...P./..P..','l..P./b.ZP./d.P..','...../.PX../.PR..')))
    elif shell=='jewel':
        c.draw(x-2,y-5,r.choice(('..N../.Zl.N/.lbZ.','...N./.N.Z./.llbZ','.N.../.Z.N./lllbb')))
    elif shell=='stone':
        c.draw(x-2,y-5,r.choice(('..l../.blb./lb.b.', '...l./...b./..lb.', '...../.l.../.bbb.')))
    head = {
        'wood': ('lbbbl/AHAHA/bddbd/AKAKA', 'llbbl/lbbbd/AHAHA/AbdbA'),
        'flesh': ('tttuu/sRuut/AYAYA/ANANA', 'tuttu/tAuAu/uussu/ANANA'),
        'jewel':('.Zll./NlNbb/AxAxA/AdbdA', '.ZN../Zlllb/AHAHA/AdbdA'),
        'paper':('NPPZZ/AYAYA/PPdPP/AdPdA', 'NllbN/llblb/AxAxA/AbbdA'),
        'rags':('llbbb/AxAxA/lbdlb/AdAdA', '.llb./lbblb/AHAHA/AbdbA'),
        'metal':('ZPblP/bRRRb/AWWWA/APQPA', '.ZPP./Plbbb/AHAHA/AbdRA'),
        'stone':('.llb./lblbb/AxAxA/AbdbA', '.lb.b/lbblb/AHAHA/AdbbA')
    }
    c.draw(x-3,y-3,'d.....d/d.....d/d.....d/.lAbAl.')
    c.draw(x-2,y-4,r.choice(head[shell]))
    return c.finish(ink), 'Golem, articulated '+shell+' shell'


# Several constructs actually are the items in their names. Draw these
# with their own contours, avoiding the shoulders of a walking statue.
_LIVING = {
    'dagger':'.........N/........NZ/.......NZP/......NZP./.....NZP../..X.NZP.../...XPP..../...KX...../..JK.X..../.JK...X.../XK........',
    'scimitar':'..........Z/..........P/.........ZP/.........NP/........NZP/.......NZP./....X.NZP../.....XZP.../.....KX..../....KJ.X.../...KJ..X.../..XK.......',
    'katana':'...........N/..........ZP/.........ZP./........ZP../.......ZP.../......ZP..../...K.ZP...../....XP....../...RXK....../..KR..K...../.RK........./X...........',
    'scythe':'....KKX...../..KXKJPOZZ../.K.K..QPZZN./J.K....PPZZN/..K......PZN/..J.......PZ/..K......../..K......../..J......../..K......../..J......../..K......../..X........',
    'axe':'..N......N../.NZP.X..ZN../.ZPXXKXZPP../.PRR.K..PP../..P..K...P../.....K....../.....J....../.....K....../.....J....../.....K....../.....K....../.....X......',
    'hatchet':'.....OOO.../...NOPPPQ../..KKXPPPR../..K..PPR.../..K...R..../..J......../..K......../.K........./.J........./X..........',
    'hammer':'..lZPPPPb.../.NZZPPPPbd../.ZPPXHXbbd../.PPRbXbbdd../..RRKJRRd.../....KJ....../....XK....../....KJ....../....KJ....../....XK....../....KJ....../....XK......',
    'staff':'......ll./.....lblb/.....lbbd/....dXXd./....bd.../....bd.../...bd..../...bd..../..bd...../..bd...../.bd....../.bd....../bd.......',
    'torch':'....H..C/..C.X.CH/..CHXCC./.CHNXHC./.DHXHCD./..DDDY../..XKKJ../...XK.../...KJ.../...KJ.../...KJ.../...XJ...',
    'iron bar':'.........ZP/........ZZR/.......ZZR./......ZZR../.....ZZR.../....ZZR..../...ZZR...../..ZZR....../.ZZR......./ZPR......../PR.........',
    'hourglass':'lXXXXXXXXb/.KZZZZPPK./.KXHHXPPK./..PXXXP.../...PXP..../....X...../....P...../...PXP..../..PPXXP.../.KZZXXPPK./.KXXXXXPK./bKKKKKKKKd',
    'bottle':'...ZPP.../...bZP.../...ZbP.../..NZbPP../.ZbZZPbd./Nbl.bbbbd/Zb..dddbd/Pb....bbd/Pbbllblbd/RPbbbbbdd/.RPPPPP..',
    'can':'.ZPPPPQ./ZPRRAQPP/PZZPPPRR/Pbllbbbd/PBlbbbdd/Pbllbbbd/PbXHXbbd/Pbllbbbd/Pbbbbbdd/PZPPPPQR/.RRRRRR.',
    'ring':'....lbb..../..llXXKlb../.lXK..JXKb./lXK.....JKb/XK.......JK/XK.......JK/XK.......JK/.XK.....JK./..KXKKKKK../....JJJ....',
    'shield':'....XHX..../.ZZPXXPPPQ./ZllbbXbbbdP/ZlbbbXbbbdP/ZlbbbXbbbdP/ZXXXXHXXXXP/.PbbbXbbbd./..PbbXbbd../...PbXbd.../....PXd..../.....R.....',
    'helmet':'...lllbb.../..lNZPbbl../.lZZPPbbbd./.NPPPbbbdd./lbbXXHXXbbd/dRAAAXAAARd/bPAWAXAWAPb/.PP..X..PP./.PR.....RP./.R.......R.',
    'grenade':'.....ZPPPR/....PA...R/...RXPR.../..RlbbbR../.lbRbRbbd./.RRRRRRRR./.lbRbRbbd./.RRRRRRRR./.bbRbRbdd./..dbbbdd../...ddd....',
    'chain':'..PPZP...../.P...P...../.Z..QP...../.P.PQP...../..PP.Q...../...Q.PP..../...PP.PP.../....PPP.P../......P.P../.....PP.Z../.....P.PQ../.....QPP...',
    'teapot':'.....X....../...llbbb.../..PZZPPPd.../NZ.llbbbdPP./.ZlZbbbbd..P/.PlZbXXbbd.P/..PbXHHXbd.P/..Pb..bbbdb./...Pbbbbbd../....Pbbbd...',
    'wig':'...lllbl.../..lbblbbb../.lblblbbbd./.lblbbdbbd./lbbl...bbbd/lbb.....bbd/bbd.....bdb/bd......ddd/d.......d.d',
    'boots':'..llb..llb../..lbb..lbb../..bXd..bXd../..bbd..bbd../..bXd..bXd../..bbd..bbd../.lbbd.lbbd../lbbbdlbbbd../.RRR..RRR...',
    'trolley':'...QQQQQQQQQ./..QbbbbbbbbQ./.PQQQQQQQPQQQ/ZlllllllllPP./.PbbXbbXbbdd./.Pbblbbbbbdd./..PRRRRRRRR../..ARA...ARA../..APA...APA../...A.....A...',
    'truck':'.....llbbbbbbb/..ll.bbbbbbblb/.lZP.bbbbbbblb/.ZBP.bbbbbbblb/lZBP.bbbbbbblb/lbbbbbbbbbbbbb/HdddRRRRRRRRRD/RPAARRRRRAAAPR/..APRA...APRA./...AA.....AA..',
    'boat':'......b...../.....Nb...../....NZb..N../...NZZb.NZ../..NZPPb.ZP../.ZZPPPb.PP../......b...../XKXKKKKXKKKJ/.bbbbbdbbdd./..bbbbdddd../...RRRRR....',
    'tank':'.......X...../.....llbbb.../..NZZPbbbbd../......bdd..../..llbbbbbbbd./.lbbXbbbXbbbd/bbbbbbbbbbbbd/.RRRRRRRRRRR./.APAPAPAPAPA./..AAAAAAAAA..',
    'plane':'.......l...../......Zb...../......Zb...../.....ZWBb..../.....PbRb..../...ZPbblbP.../.ZZPbbbbbbP../ZPPbbXbbXbPPP/RRRRbbbbbRRRR/.....bbb...../....PbRbb..../...PPbRbbP...',
    'portrait':'XKXKXKXKXKX/KRbbbbbbbRJ/Xb..OQ...bK/Kb.OOQO..bJ/Xb.OAOA..bK/Kb.OOOQ..bJ/Xb..OA...bK/Kb.RPQP..bJ/XbPPQQQPPbK/KRbbbbbbbRJ/XKXKXKXKXKX',
    'box':'..XKKKKKKX../.XllbbbbbdK./KllbbbbbbbdJ/XKKKKKKKKKKJ/KbbblXbbbbdJ/XXXKXAXKXXXK/KbbblKbbbbdJ/KbbbbbbbbbdJ/XKKKKKKKKKKJ',
    'eye':'...RbbbR.../..POOlbld../.NObbbbbbd./NOObbAbbbbd/NOObbAbbbbd/.QObbAbbbd./..QObbbbb../...RbbbR...',
    'mop':'.........K./........K../.......K.../......K..../.....K...../....K....../..KXX....../..QOQQ...../.ObbbQ..../Obbbdbdb../bdbdbdbd../b.b.b.d...',
    'horn':'...l....l../..lb...lbb./.llb..lbbd./.lbb.lbbd../.lbblbbd.../..lbbbdd.../...ddd.....',
    'lectern':'..NNO...ONN../.NOOOQNOOOO./NOOOQOOOOOOQ/KKKKKXKKKKKK/....bbbd..../.....bb...../.....bb...../.....bb...../....lbbd..../..llbbbbdd..',
    'head':'...llbblb.../..llbbbbbb../.llbbbbbbbd./.bbRAAbRAAd./.bdNXAbNXAd./.lbbbbbbddd./..bdAAAbdd../..bbONOdbd../...ddddd....',
    'arm':'..O..O.O.O../..t..t.t.t../..u..t.u.u../..u.uu.u.u../..utuuuusb../..tttuuusb.t/...tuuuusut./...uuuuuub../....bblbd.../....llbbd.../....lbbbd...',
    'legs':'..llbbbblbb../..lbblbbdbb../..bbbd..bbbd./..bbd....bbd./.bbd.....bbd./.bld....bbd../.bd.....bbd../lbb....llbb../bbd....bbbd../RRR....RRRR..',
    'soot':'...b...l.../..bbbbllb../.bblddbbbb./blbbbbbbbdb/bbNbbNbbbbd/dbbbbbbbddd/.dbAAAbbbd./..dddbddd../.d.dd..dd..',
    'hot plate':'...ZPQQQQZP.../.ZPDRRDRRDQQ./PDCXCCCCXCDQP/PCXRRRRRRXCRP/PDCCCCCCCCDRP/.PPPPPPPPPPQ./.RbbbbbdYbbd./..RRRRRRRRR..',
}
_LIVING_WORDS = (
    ('dagger','dagger'),('scimitar','scimitar|hellblade'),('katana','katana'),
    ('scythe','scythe'), ('axe','axe'), ('hatchet','hatchet'), ('hammer','hammer|steelhammer'),
    ('staff','stick|wummstick|festivus pole'), ('torch','torch'), ('iron bar','iron bar'),
    ('hourglass','hourglass'), ('bottle','bottle'), ('can','can'), ('ring','ring'),
    ('shield','shield'), ('helmet','helmet'), ('grenade','hand grenade'), ('chain','chains?'),
    ('teapot','teapot'), ('wig','wig|hairpiece'), ('boots','boots'), ('trolley','mine trolley'),
    ('truck','truck|castor transport'), ('boat','boat|ship'), ('tank','tank'), ('plane','plane|starfighter|space transport'),
    ('portrait','portrait'), ('box','box'), ('eye','eye of the unknown god'), ('mop','mop'),
    ('horn','horn'), ('lectern','lecturn'), ('head','head of the unknown god'),
    ('arm','animated limb'), ('legs','legs of the unknown god'), ('soot','sootball'), ('hot plate','hot plate')
)


def _animated(r,n,ink,form,attempt):
    c = _Scene(ink[0],r)
    rows = _LIVING[form]
    x = (16-max(map(len,rows.split('/'))))//2
    y = (15-rows.count('/'))//2
    c.draw(x,y,rows)
    if form=='ring':
        if 'broken' in n:
            c.draw(x+7,y,'MMMM/MMMM/.MMM')
        elif 'toy' in n:
            c.draw(x+3,y-1,'.UIU./UTHIU/.USU.')
    elif form=='boots':
        if 'long' in n:
            c.draw(x+2,y-2,'bbd..bbd/XKK..XKK')
        elif 'moldy' in n:
            c.draw(x+5,y-2,'.F..G./GF.GFG/.F.FF.')
        else:
            c.draw(x+5,y,'l../b../.b./..b')
    elif form=='bottle' and 'empty' not in n:
        c.draw(x+3,y+2,'M.R/.R./..R/.R.')
        if 'chipped' in n:
            c.draw(x+2,y,'MM/MM')
            c.draw(x+1,y+9,'MMM')
    elif form=='can':
        if 'collapsed' in n:
            c.draw(x,y+3,'MP....PM/MMR..RMM/MQ....QM')
        elif 'corrosed' in n:
            c.draw(x,y-1,'..G.F./F.GFF./.FV.FF')
    elif form in ('plane','boat','truck','trolley'):
        if 'space' in n or 'star' in n:
            c.draw(x+2,y+8,'b...H...b/.X.HC..X./.C.C...C.')
            if 'star' in n:
                c.draw(x,y+3,'P../ZP./ZbP')
        elif 'junk' in n or 'castor' in n:
            c.draw(10,y-2,'b../.bb/bbb')
        elif 'clashing' in n:
            c.draw(8,y-3,'H..H./.CC.H/CHCHC')
    if attempt or form not in ('box','helmet','hot plate','legs','arm','head','chain','portrait',
                                'ring','can','bottle','plane','trolley','truck','boat','boots'):
        # An arc of enchantment, clear of the center of the implement.
        glints = [(u,v) for u in (2,3,12,13) for v in (2,3,11,12,13)
                  if all(c.get(u+i,v+j)=='M' for i in (-1,0,1) for j in (-1,0,1))]
        if glints and (attempt or form not in ('grenade','eye','horn')):
            dx,dy = r.choice(glints)
            c.draw(dx-1,dy-1,r.choice(('.x./xNy/.z.','.l./lNl/.l.','..N/.Z./P..')))
    return c.finish(ink), 'Animated '+form


# Separate studies for the Australian species, which previously shared
# the high haunches and long tail of the kangaroo in several early rooms.
_SOUTH = {
    'camel':(
        '..l.b......../.llbb......../lbAbd......../ttubd..l....b/..ubd.llb..lb/..ublblbbllbb/..ubbbbdbbbbb/...ubbbbdbbbd/...dsddddbsd./...b.b...b.bd/...b.d...b..b/..s.dd...s..d/.JA....JJA.AJ',
        '...lb........./..llb......l../.lbAd.....lbl./tuubd....lblbb/.ssbb.lllbbbdb/...lbblbbbbbdb/...ubbbdbbbbd./....sbdddssd../...bd...db.b../..b..d..b.b.../.s.d....b.d.../JA....KJ..JJ..'),
    'llama':(
        '..l..b....../..lb.b....../.llbbb....../.lAbbd....../tuuubd....../.suubd.....l/..ttbdd.lbbl/..ttulllbbbd/..utbbbbbdbd/...ubbbbbbbd/...dbddbd.bd/...b.b..d.b./..J..J.J..J.'),
    'giraffe':(
        '...J.K......../...XlXb......./.lblAb......../tuuubb......../..s.KlK......./....lbb......./....JKl......./.....lblblb.../.....lKblKKb../.....KbbKbbbd./.....bKbbKbb.b/.....b.b..b.KJ/....b..b..b.b./...J..J..J.J..'),
    'sauropod':(
        '.llb........../lAbbd........./tubbd........./...bb........./...bb........./...lb.lll...../...lblbbblb.../...ubbblbbbl../....ubbdbbbbll/....dbbdddd.b./....b.b..b.b../...dd.d..ddd..'),
    'ceratops':(
        '.....l......../..N.llb......./..ONltlb....../...OOlbblll.../N.lbuldbbbbb../.NlAbddbdbbbl./ltubuddbbbbddl/tuuubdbbbddd../.ssd.bbd..bd../....b.bb..b.d./...dd.d..dd.dd'),
    'tyrant':(
        '...lllb......./.llbbblb....../lbbAAbbd....../tubbbbbd....../.NNANAbd....../..ssuubbd....l/.....lbbbd..lb/..OOlubbblblb./...sbubbbdbd../.....dbbbb..../.....b..dbd.../....b....bd.../...OOb..OOd...'),
    'spined lizard':(
        '...llb......../.llAbd.Z....../lbbbbdZP....../.OAOubbdZ...../..suubbbP...../....lubbdZ..../.OObtlbbdP..../..suubbbdZ...l/....ubbbdb..lb/...bbdbbbblbb./...bd.ubbddd../...bd..bd...../..OOd.OOd.....'),
    'duck':(
        '...llbb...../..llAbbd..../XXXbbbbd..../.KXtuub...../...tuub..ll./...ttblbbblb/..ttbblbbbbl/..uubbbbbbd./...ssdddd.../....X..K..../..XXK.XK....',
        '....lbb....../...lbbbd..../.XXlAbbd..../XXKttub...../....ttb....b/....tulbbllb/...tubblbbbd/...utbbbbbdd/....ddddd.../....X..K..../...XX.KK....'),
    'rooster':(
        '...DD.D......../..CDDDD......../..lllbb.....lb./.XlAbbd....b..l/XXKbbb..llbb.../..DDubbbbdb.ll./..DYublbbblb.../...ttbdlbbb..../...utbbbbb...../....ssddd....../.....X..K....../....XX.KK......'),
    'fish':(
        '.....lb..../....lbbl.../..llbbbl..l/.lAbbbbl.lb/lbbbbbdbbd./.NONuutb.lb/..ssuub...b/.....d.....'),
    'wasp':(
        '...ZZ..ZP..../..NZP.ZWP..../...ZPPPP...../..lAbblAbAb../.ttulbbAbAbdd/..ss.d.b.d.../....d..b..d..'),
    'flower':(
        '....PZ.PZ..../....ZNZNZ..../..ZZNNZNNZ.../.PZNZXXXNZP../..ZZNHXHZZ.../...PZNZNZ..../....ZPFPZ..../..G...F..GF../..FG..F.GFV../...VFGFFV..../.....FF....../.....V.......'),
    'octopus':(
        '.....lll....../....lbbbl...../...llbbbbd..../...lbbbbbd..../.b.bNAANAb..b./.b..ubbbd..b../.lbbbbbdbbdd../...bb.b.bb...b/.lb.b.b..bb..d/b.b.b.b...bbb./.b..l..bb...../.....bb.......'),
    'marsupial devil':(
        '...l.l......../..lblbb....../..bAbbblll.../lbbbbNbblbb..b/.ONbbNNbbbbbb./..dubbNNbbbd../...bd.db.bbd../..dd....d..bd.'),
    'armed bear':(
        '..bl..lb...../..bbllbbl..../.lbAbbAblb.../.bbbuuubbdd../..buAAubbd.../..dbuubbbbl../ZPZPPRQbbbb../RRPJRKJuubbd./..J..tubbbbd./....buubbbd../...bbdbdbb.../...bdb..dbb../..OOdd..OOdb.'),
    'echidna':(
        '....O...N..O.../....bl.Ol.lb.O./..O.lbblbllbb../..lbllblbblbOO./.tlbblblblbbb../.tAubbblbbdbb../tuuuubddbbddd../us.sssddddd..../....s....s...../...OO...OO.....',
        '....O.O.O...O../...lb.lbbl.Ol../...blblbbllbb../.ttllbbllbblbO./.uAuubblblbb./tusuuddblbbbd../s..ussdddbdd.../...u..s...s..../..OO.OO..OO....'),
    'wombat':(
        '..lb...b....../..bb.llbbllb../.llblbbbbblbb./.lAbblbbbbbdbb/Attuubbbbbddbd/Ruuusbbdddddd./.suuubbbddbd../..ub.s..db.b../..us.s..db.d../.sdd.s..dd.d..',
        '..bb...b....../..llbbbblbb.../.llblbblbbblb./.bAblllbbbbbbb/RRtuubbbbbbbbd/Rsuusbbdddddbd/.suuubbddbddb./..ubd.s..bd.b./.sdd.ss..dd.d.'),
    'koala':(
        '.llb....llb./lOOlbbbbZObb/lOlblblbbQbb/bbllblbbbdbd/.blAblAbbdb./..bOOARObb../..OORRAOOd../...OOAOOdd../.llbOOObbu./.bbbOOObbb./.ddbOOObdd./.bdbbObbbd./..dd...dd..',
        '.llb...llb./lOQbbblbOQb/bOlbllblbQd/dbblbbbbdb./..lAblAbbb./..OOAROOdb./..OORROOdd./...OOAObdb./.llbOOObub./bbdbOOubdb./.dbOOOdbbd./..bbddbdd../..dd..dd...'),
    'platypus':(
        '....lb......./..llllb..lb../..bAbblblbbb./.XKbbbbbbbbbb/XXKKtuubbbdbd/KJ..suusddbd./....b..b..bd./...XX..X.XX..',
        '....llb......./..llblblbbb.../..lAbblbbbbl../.XXbbblbbbbbb./XKKKbtbbbdbbd./KJ..uutdddbd../....ssb...bd../....XX..XX...'),
    'goose':(
        '...llb...... /..lbAbb...../XXKbbbb...../.K.bl......./...bl......./...bl....l../...bl..llbl./...llblbbblb/...lbblbbbdd/...dllllbd../....dbddd.../.....K.K..../....XXKX....'),
    'lemming':(
        '...ll..ll../..llblllbl./..lbAbbbblb/.ttublbbbdb/Ktuusbdbbdb/.suuddddbd./..u...u..../..s..ss....',
        '...bb..lb../..lbbblbllb/.lbAbbbbbld/.ttubbbdbbd/Ktuusbdbbd./.suudd.db../..u..u..b../.ss..s..s..'),
    'potato':(
        '...llb.bb./..ltbbdbb./.llblbbbd./.lblbbbdbb/lbAbAbbbbd/ttbbbbbdbb/ubbddbbbd./.sbbdbbd../..ss..s...'),
    'zebra':(
        '..O.O......../.NAON......./.OANAR....../NANANARAON../RARNAONANAR./..ANANANANRA/..RNRNANNARN/..ARARARAARA/..N.N...A.N./..A.A...N.A./.AN.R..AN.R.')
}


# One-off cutouts. The miners' lantern is kept away from the beard,
# the troll's stone has a split fault, and the kop's truncheon has a
# separate bent wrist. Leave air between the legs and each accessory.
_PLATES = {
    ('gremlin','erotic green pants'): (
        'Flying green trousers with a golden buckle',
        """
        .Z...........Z
        .NZ.........ZN
        ..ZZFllFFllZZ
        ...PKXXKXXdP
        ....FlGGFFV
        ....FlGFFFV
        ...GlGF.FFV
        ...GlF..FFV
        ..GlF....FFV
        ..GFV....GlF
        ..XKV.....XKV
        """
    ),
    ('humanoid','camera van'): (
        'Box camera on a mast above a glazed panel van',
        """
        ......PQQR
        .....ZWAARR
        ......PPPR
        .......R
        ....lllllllbb
        ...ZBbbZPPbbdd
        ..ZWBbZPPPbbdd
        .NZZPbbbbbblld
        lbblbbbRRRbbbd
        HXbbbdXAAAbbYD
        PPRRRRRRRRRRRQ
        ..ARA.....ARA
        ..APA.....APA
        ...A.......A
        """
    ),
    ('kop','Kop'): (
        'Patrol cap, bent elbow, turned-out boots and a truncheon',
        """
        .......llllb
        ......llXHbbd
        .....llbXXbbb
        .....RRRRRRR
        ..P...LOLOKL
        ..P...ALALKK
        ..Q...LKLKJ
        ..R..llAAbbb
        ..LlllbXblHXb
        ..KbR.bXbdXlb
        ..R...lXbbdL
        ......RXRRd
        ......bb.bb
        .....bR..dR
        ....PRR..RRP
        """
    ),
    ('kop','Keystone Kop'): (
        'Bobby helmet and brass badge, running salute',
        """
        .......lll
        ......lbHXb
        .....llbXXbd
        ....RRRRRRRR
        .P...OLLOLK..O
        .Q...ALALKK.LK
        .R...LLKKJ.bl
        .R...bbAbblb
        .LOllblXbXd
        .Kddd.bXbd..QR
        .R....KXRbbdR
        .....bb..bdR
        ....bR
        ...lR
        ..PRR
        """
    ),
    ('kop','Undead Kop'): (
        'Skull under a peaked cap, exposed ribs and a bone hand',
        """
        .......llbbbb
        ..O...lbXHbbbd
        ..Q..dRRRRRRR
        ..R...NOOOOQ
        ..R...AROAQQ
        ..R...OQAOOQ
        ..NO...NANQ
        ..QRblOAAObbd
        .....lNOONlXb
        .....bARARbbd
        .....bOOOObNO
        .....dKXKRd.O
        ......Q..PR
        .....PQ..RP
        ....RRQ..RRR
        """
    ),
    ('human','blacksmith'): (
        'Forging hammer and glowing iron on an anvil',
        """
        ........wwvq
        .NZZP..wvvvqq
        .PPPR..tutuuv
        ...K...AuAuuv
        ...J...uussuv
        ...tu..vwwvq
        ...usbbOONOlb
        .....bdONOObt
        .......OOOQ.u
        .H.....KXKJ
        ..CCHCCKbbd
        .NZZZZPdb.b
        ..RPPP..R.d
        ...RRR..K.J
        ..PRRRPJR.JJR
        """
    ),
    ('human','cook'): (
        'Fluted toque, apron ties and a copper pan',
        """
        ........N.NO
        ......NONNNNO
        ......NNNNOOO
        .......NOOOQ
        .......uAuAuv
        .......tuusu
        ..CH...uuus
        .JXXXK.llOONbl
        ..KKJJtuONOOlb
        ......usONOO.u
        .......KXXRJ
        .......OOOOb
        .......b..b
        ......bR..bR
        .....JJR.JJR
        """
    ),
    ('giant','stone giant'): (
        'Slate behemoth carrying a split granite boulder',
        """
        ........wwvvv
        .......vttttuv
        .......uAuAuuv
        ...OQQ.tuuusuu
        ..ONQRP.sAAOus
        .NOQRPQAttuuu
        .OQQRPQtuuKttu
        .QRPPRRuuuuKtu
        ..RQQR.usuuKbu
        ...tttu.bbbdus
        ...uss.KRXXRKO
        ......ttu.tuu
        .....ttu..usu
        .....uu...uus
        ....OOQR..OOQR
        """
    ),
    ('human','bard'): (
        'Swept feather, gold sash and a lute across the body',
        """
        ............N
        ........ll.NP
        .......llbZb
        .....llbXbbb
        ......vtuuvv
        ......tAuAuv
        ......uusuuv
        .XK..lbAssblb
        ..KJtublXllbd
        ...KXKJXXbtu
        ....XXXKJus
        ....XOXXKRb
        .....KKJ..d
        ......bR..dR
        .....KJR..JJR
        """
    ),
    ('human','wizard'): (
        'Crooked midnight cap, high gorget and a floating crystal',
        """
        ..........lll
        .........ll.b
        ...Z....llb
        ..ZWZ..llbbd
        ...B..bXHXbbd
        ..XKXllbbbbbbd
        ...J..tAuAuv
        ...K..uusuuv
        ...J..wvvvq
        ...tuOObXbOlb
        ...Jd.lbXbbdt
        ...K..bXbbbd
        ...J.lXbbblbd
        ...J.blbbbdbd
        ...Xbd.KR..dbd
        """
    ),
}


def _plate(rows,ink,r):
    c = _Scene(ink[0],r,'KLO','PQN' if ink[0] not in 'NZOQ' else 'JKX')
    c.draw(0,0,'/'.join(rows.split()))
    return c.finish(ink)


def _wild_marks(c,x,y,n,species):
    r = c.r
    if species=='camel':
        if 'evasive' in n:
            c.draw(7,y+3,'..X../.KXKK/..X..')
        elif n=='kemel':
            c.draw(6,y+2,'..b./.lb./lbbd')
            c.draw(12,y+6,'bb./.b./.db')
    elif species=='giraffe':
        if n.startswith('domo'):
            c.draw(10,y+4,'..l./.llb/lbbd')
        elif n.startswith('elo'):
            c.draw(11,y+4,'...J/..K./.K../K...')
    elif species=='ceratops':
        if n=='driceradops':
            c.draw(6,y-3,'l..l./bl.bl/bblbb/bdbdd')
        elif 'buff' in n:
            c.draw(10,y-1,'.lb./lbbd/bbbd')
    elif species=='spined lizard' and 'space' in n:
        c.draw(10,1,'....N/...NZ/..NZP/.NZP./ZPP../PP...')
    elif species=='tyrant' and 'breaker' in n:
        c.draw(8,1,'..O../.NO../NO..O/..NO.')
    elif species=='marsupial devil':
        c.draw(10,y-1,r.choice(('.lb/lbd/.bd','.b./.lb/lbd','..b/lb./bd.')))
        c.draw(r.randrange(6,9),y+6,'.b/bd')
    elif species=='lemming':
        # Step, burrow, clamber and jump. The hill clans carry a local
        # landmark on the crest, the alpine forms carry a rim of ice.
        c.draw(x+r.choice((2,4,6,7)),y-1,r.choice(('lb/ub','l../bb.','..l/.lb','ll./.bl')))
        c.draw(x+r.choice((3,4,5)),y+5,r.choice(('..b./.bs./.u../us..',
                                                  'llu./.sbb/..s./..ss',
                                                  'l.b./bt.b/s..s')))
        c.draw(x+8,y+r.choice((1,2,3)),r.choice(('..l/.b./b..','..b/..l/.b./b..','b../.bb/..d','l./b./bd')))
        if 'shaman' in n:
            c.draw(x+1,y-4,'.Z./BWB/.K./.J.')
        elif 'ice' in n or 'polar' in n:
            c.draw(x+3,y-2,'N..Z/ZPPN/.ZP.')
        elif 'super' in n or 'aviator' in n:
            c.draw(x+5,y-2,'....Z/..NZN/.NZP./ZP...')
        elif 'volcano' in n or 'infernal' in n:
            c.draw(x+4,y-3,'..C./.CHC/CHYD/.DY.')
        elif 'aquatic' in n:
            c.draw(x+1,y+7,'WZWB..BW/WB..ZW..')
        elif 'peak' in n or 'mountain' in n:
            c.draw(x+5,y-3,'..Z./.QP./.RPP/PRRR')
        elif 'cyber' in n:
            c.draw(x+3,y-3,'W./P./PR/.P')
        elif 'desert' in n:
            c.draw(x+1,y-2,'..XO./.XOXK/XXKKK')
        elif 'master' in n:
            c.draw(x+3,y-2,'X.H.X/XXWXX')
        elif 'bungee' in n:
            c.draw(x+8,y-6,'...K/...K/..K./..K./.K../.K../K.../K...')
    elif species=='platypus':
        c.draw(x+r.choice((6,8)),y-1,r.choice(('.lb/lbd','..b/.lb','..b./lbbd')))
        if 'magic' in n:
            c.draw(x+2,y-4,'.x./xNy/.z.')
        elif 'group' in n:
            c.draw(7,y-3,'..lb./..Abd/XKbb.')
        elif 'teeth' in n:
            c.draw(x,y+5,'ONO')
        elif 'duck' in n:
            c.draw(x+2,y-2,'...l/.lb./llb.')
        elif 'play' in n:
            c.draw(x,y-3,'.U./UUN/.U.')
    elif species=='echidna':
        c.draw(x+r.choice((4,6,8)),y-1,r.choice(('O...O/lb.l.','..O../.ll.O','O.O../b.l..')))
        if 'insane' in n:
            c.draw(x+2,y-2,'O...N.O/.l..b.l/.b..bb.')
    elif species=='wombat':
        if 'turbo' in n:
            c.draw(10,y-2,'....O/..ZO./.OP../PP...')
        elif 'giant' in n:
            c.draw(6,y-2,'.lbbb./llbbbd/lbbdd.')
        elif 'sportal' in n:
            c.draw(8,y-2,'.x./xNy/.z.')
        elif 'capybara' in n:
            c.draw(x+3,y-1,'.lb/bbd')
            c.draw(x,y+6,'tuu./uuss')
    elif species=='potato':
        c.draw(x+7,y+3,r.choice(('..u/.u./u..','u../.uu','..u/.u./.u./u..')))
        c.draw(x,y+3,r.choice(('..u/.u./u..','u./.u','u../.u./.u./..u')))
        if 'venom' in n:
            c.draw(x+2,y-3,'..G/G.F/.GF')
        elif 'undead' in n:
            c.draw(x+1,y+3,'OQQOQ/ARQAR/ONOQN')
        elif 'stolen' in n:
            c.draw(x-1,y+5,'XKX/KXK/XHJ')
        elif 'injured' in n:
            c.draw(x+5,y,'NONN/.NO./.NOO')
    elif species=='goose' and 'evasive' in n:
        c.draw(x+6,y+4,'...N/..ZN/.NZP/ZPP.')
    elif species=='zebra':
        if 'woods' in n:
            c.draw(12,y+1,'..N/.A./.N./A..')
        elif 'striped' in n:
            c.draw(x+3,y-1,'..N/NAN/.NA/.NA')
            c.draw(12,y+3,'N.A/AN./N..')


def _southern(r,n,ink,species,attempt=0):
    skin = 'KLO' if ink[0] in 'JKXCO' else 'QON'
    c = _Scene(ink[0],r,skin)
    if species in _SOUTH:
        cuts = _SOUTH[species]
        a = (cuts if isinstance(cuts,str) else r.choice(cuts)).replace(' ','')
        h = len(a.split('/'))
        x = 1 if species in ('platypus','wombat','echidna','zebra') else (16-max(map(len,a.split('/'))))//2
        y = min(14-h+1,8)
        if species=='platypus':
            c.draw(10,y+r.choice((0,1,2)),r.choice(('..lb./.llbd/lbbd./bbd..','...ll/..lbb/.lbbd/bbd..','..ll./.lbbb/lbbbd/bdd..')))
        c.draw(x,y,a)
        _wild_marks(c,x,y,n,species)
        if species=='koala':
            c.draw(r.choice((1,12)),2,r.choice(('.G./F.F/.J./.J./.J./.J./.K./.K./.J./.J./.J./.J./.J.',
                                                     '..F/GF./.K./.K./.K./.J./.K./.K./.K./.J./.J./.J./.J.')))
        if species=='potato':
            c.draw(x+2,y-2,r.choice(('F..G/GFF./.Gb.','.G./.F./FbF','..G./F.G./.Fb.')))
        # Additional poses for species sharing the same body plan. A
        # resting animal can perch, graze, splash or raise its tail.
        if attempt:
            if species=='potato':
                c.draw(r.choice((2,4,7,9)),0,r.choice((
                    'G..G./.G.FG/..FG./..F../..F..',
                    '....G/..GFG/G.FF./.GF../..F..',
                    '..G../..F../G.F.G/.GFF./..F..')))
            elif species in ('camel','giraffe','llama','marsupial devil','ceratops'):
                c.draw(11,r.choice((2,3,4,5)),r.choice((
                    '..lb/.lb./lbd./bd../d...', '.l../.b../.bl./.dbl/bd..',
                    '...b/..bb/..b./.bl./bd../d...')))
            elif species in ('goose','duck','platypus'):
                c.draw(r.choice((1,2,7,8)),r.choice((12,13)),
                       r.choice(('.Z.WZ../WBB..W.','Z...W./.ZBW..','W.W.Z../BW.B..Z')))
            elif species in ('echidna','wombat','koala','lemming'):
                # Different angles on the branch and the supporting paw.
                left = r.randrange(2)
                sx = 1 if left else 14
                tip = r.randrange(2,9)
                c.path('J',sx,tip+2,sx,r.randrange(11,14),r.randrange(5,11),14)
                c.draw(sx-1,tip,r.choice(('..G/FG./.F.','G../.FG/.F.','.G./F.G/.F.')))
                c.draw(sx if left else sx-3,10,r.choice(('Oubb/.udd','bbuO/ddu.')))
    else:
        # Wallabies and kangaroos have outsized hind feet, sloping
        # shoulders and a trailing balance tail, even on the wing.
        x = r.choice((4,5,6,7))
        ey = r.choice((4,5,6))
        y = ey+3
        end = r.choice((11,12,13,14))
        ty = r.choice((7,8,9,10,11,12,13,14))
        bend = r.choice((10,11,12,13))
        c.path(c.inks['d'],x+2,y+2,10,bend,end,ty)
        c.path(c.inks['b'],x+2,y+1,11,bend,end,ty)
        if 'wing' in n:
            c.draw(x+2,y-4,'...N/..NZ/.NZP/NZP./PP..')
        for dx in (3,1):
            toe = x+r.choice((-2,-1,0,1))+dx
            lift = r.choice((0,1,2)) if dx==3 else 0
            heel = min(13,toe+r.choice((2,3,4)))
            c.path(c.inks['d'],x+dx,11,heel,14-lift,toe,14-lift)
            c.line(toe,14-lift,heel-1,14-lift,c.inks['b'])
        c.draw(x-1,y-1,r.choice((
            '.lb.../tllb../ttllb./uutlbb/.ubbbd/.sbbdd/..dd..',
            '.lb.../tllbb./ttblbb/uutbbb/.ubbbd/.sbbd./.sdd..')))
        c.draw(x-2,ey-3,r.choice((
            '..l.b/..b.b/.llbb/lAbb./tuub./.uu..',
            '..l..b/..llb./.llbb./.Aubb./tuub../.us...',
            '..b.l/..bbl/.lllb/bAub./ttuu./.s...')))
        c.draw(x-3,y,r.choice(('..lb/.lb./b...','..lb/.bbl/..b.','..ll/.bb./.b../s...')))
        if r.randrange(2):
            c.draw(x-3,ey+r.choice((0,1,2)),r.choice(('....b/.bbb./b....','..b/..b/.b.','u../.b./..b')))
        if 'boxing' in n:
            c.draw(x-4,y-1,'CDD/DDY/.Y.')
        elif 'pack' in n:
            c.draw(x+2,y-2,'XKK/KXK/JXJ')
        elif 'fire' in n:
            c.draw(end-2,ty-3,'..C/.HC/CHY/.D.')
    return c.finish(ink), 'Southern wildlife, '+species


_KEEP = re.compile(
    r'\b(?:headless|eyeless|armless|handless|limbless|coiled|shapeshifter|serpent|'
    r'tires?|wheels?|bonnet|sephirah|sephiroth|pendant|tentacles|fins|winglet|boot|shoe|'
    r'coat hanger|slipper|sandal|car|hood ornament|treads?|waterline|'
    r'one-eyed|ettin|two heads?|three heads?|three-headed|two-headed|'
    r'four arms|three arms|tail fins?|shark|boulder|globe|clams?|perched|'
    r'glazed cab|low chassis|tracked carriage|rotor, cockpit|smokestacks|shop clock|'
    r'crawling palm|double crossbars|beveled block|paired textile shapes|'
    r'tiny display|gnarly trunk|small winged creature|rounded stone|polished sphere|'
    r'crossed particle paths|laced ball|lumpy tuber|a hooked beak|single rounded mass|'
    r'no projecting arms)\b')


def paint(family,name,p,stats,attempt=0):
    if family not in FAMILIES:
        return None
    if attempt>=5:
        return fallback(family,name,p,stats)
    n = name.casefold()
    note,pack,phase = _briefs().get((family,name),('','',0))
    if (family,name) in _PLATES and attempt==0:
        label,rows = _PLATES[family,name]
        return _plate(rows,_inks(n,p,stats),random.Random(name)),label
    if (pack=='portraits' or phase==6 or n in _RESERVED or _KEEP.search(n+' '+note)):
        return fallback(family,name,p,stats)
    seed = ('folk\0'+family+'\0'+name+'\0'+str(attempt)).encode('utf8')
    r = random.Random(int.from_bytes(hashlib.sha256(seed).digest()[:12],'big'))
    ink = _inks(n,p,stats)
    if family=='golem':
        if 'golem' not in n and 'segmented breastplate' in note:
            form = _choose(n,_LIVING_WORDS)
            if form:
                return _animated(r,n,ink,form,attempt)
        if 'golem' in n or 'segmented breastplate' in note:
            return _construct(r,n,note,ink)
        return fallback(family,name,p,stats)
    if family=='centaur':
        if 'centaur' in n or 'split hooves' in note:
            return _centaur(r,n,note,ink)
        return fallback(family,name,p,stats)
    if family=='zouthern':
        # This class contains people as well as marsupials. Their exact
        # occupations take precedence over the default pouch and tail.
        if _noun('(?:vanessa|ylva|zanan) .+|(?:advanced |armed )?shocktrooper|mercenary(?: archer| warrior| wizard)?|'
                 'farmer|traveler|renton suffering wizard|battle alien|elona alien|wookie|(?:small )?bulletator z|'
                 '(?:fast )?zuubie|bannik|leshy|(?:omnipresent |fuxor )?zouthy').fullmatch(n):
            brief = _choose(n,(('armored trooper, rifle','soldier|armed|shocktrooper|bulletator'),
                               ('wide brim, field jacket, trident','farmer'),
                               ('shaggy gnoll, bow','wookie'),
                               ('traveller, pack, walking stick','traveler'),
                               ('zombie, claw','zuubie'),
                               ('guard, mail shirt, blade','zouthy')))
            if n=='mercenary':
                brief = 'guard, mail shirt, blade'
            return _person(r,'human',n,brief or '',ink,int(stats[0]))
        species = _choose(n,(('echidna','weekchidna|echidna|egg.laying mammal'),
                             ('koala','koala|drop bear|canopy bear'),
                             ('platypus','platypus|playtypus|greentypus'),
                             ('wombat','wombat|capybara'),
                             ('camel','camel|kemel'), ('llama','llama'),
                             ('giraffe','(?:elo)?giraffe'),
                             ('sauropod','brontosaurus'),
                             ('ceratops','elotriceratops|elobuffceratops|driceradops'),
                             ('tyrant','elotyrannosaurus|tyrannobreaker'),
                             ('spined lizard','zilla'),
                             ('duck','psyduck|golduck'), ('rooster','chookatrice'),
                             ('fish','piranah'), ('octopus','kraken'), ('wasp','ziller'),
                             ('flower','zinc flower'), ('armed bear','bear with a gun'),
                             ('marsupial devil','(?:desert|ozmanian|real taz) devil'),
                             ('zebra','zebra'),('goose','goose'),
                             ('potato','potato'),('kangaroo','kangaroo|kanga|wallaroo|wallaby|macropod')))
        if not species and 'long hind feet' in note and not re.search(
                r'\b(?:camel|llama|giraffe|eel|chookatrice|brontosaurus|tyrannobreaker|duck|horse)\b',n):
            species = 'kangaroo'
        if species:
            return _southern(r,n,ink,species,attempt)
        return fallback(family,name,p,stats)
    if family=='leprechaun' and 'lemming' in n:
        return _southern(r,n,ink,'lemming',attempt)
    if family=='gnome' and phase==5 and ('clockwork' not in n or 'factory' in n):
        return fallback(family,name,p,stats)
    return _person(r,family,n,note,ink,int(stats[0]))
