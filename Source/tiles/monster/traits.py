"""Art direction from the compiled monster, separate from its species outline.

All proposals describe icon composition, never the monster's actual equipment
on a particular turn. No hashes, slot numbers, generated names or arbitrary
per-monster seeds influence geometry. The order of cues is significant.
"""
import re
from collections import Counter, defaultdict
from pathlib import Path

# Only literal positive tests of one or more PM symbols. Class-level kits,
# random object factories, ternary expressions and indirect helper effects
# are deliberately outside this conservative list of *possible* items.
_PM = r'(?:(?:ptr|mtmp\s*->\s*data)\s*==\s*&\s*mons\s*\[\s*PM_\w+\s*\]|mm\s*==\s*PM_\w+)'
_IS = re.compile(r'\bif\s*\(\s*('+_PM+r'(?:\s*\|\|\s*'+_PM+r')*)\s*\)\s*')
_GIVE = re.compile(r'\b(?:mongets\s*\(\s*mtmp\s*,\s*([A-Z][A-Z0-9_]*)\s*\)|'
                   r'm_initthrow\s*\(\s*mtmp\s*,\s*([A-Z][A-Z0-9_]*)\s*,|'
                   r'(?:\w*?saddle|otmp)\s*=\s*mksobj\s*\(\s*([A-Z][A-Z0-9_]*)\s*,)')
_COMMENTS = re.compile(r'''/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*' ''', re.S|re.X)

def gear(native):
    """Find species-specific gear leads in the two SLEX spawn functions.

    Returned strings are object symbols, not promised drops. Check the
    original branch for rarity and equipment conditions before drawing.
    """
    native=Path(native)
    def symbols(filename):
        text=(native/'include'/filename).read_text('latin1')
        return {s:int(v) for s,v in re.findall(r'^\s*#\s*define\s+(\w+)\s+(\d+)\b',text,re.M)}
    pm=symbols('pm.h')
    items=symbols('onames.h')
    src=(native/'src'/'makemon.c').read_text('latin1')
    found=defaultdict(list)
    for fn in ['m_initweap','m_initinv']:
        body=re.search(r'^'+fn+r'\s*\(mtmp\).*?^}',src,re.M|re.S)
        if not body:
            continue
        text=_COMMENTS.sub(' ',body[0])
        # Skip literal disabled examples. Conditional compilation and level,
        # RNG or monster checks can still prevent any of the remaining grants.
        text=re.sub(r'^\s*#\s*if\s+0\b.*?^\s*#\s*endif\b',' ',text,flags=re.M|re.S)
        braces={}
        stack=[]
        for i,c in enumerate(text):
            if c=='{':stack.append(i)
            if c=='}' and stack:braces[stack.pop()]=i
        for match in _IS.finditer(text):
            start=match.end()
            if text.startswith('{',start):
                if start not in braces:continue
                code=text[start+1:braces[start]]
            else:
                end=text.find(';',start)
                if end<0 or '{' in text[start:end] or '}' in text[start:end]:continue
                code=text[start:end]
            # A nested test of a different species could leak its item.
            if re.search(r'\bPM_\w+',code):continue
            names=[next(x for x in give if x) for give in _GIVE.findall(code)]
            for monster in re.findall(r'\bPM_\w+',match[1]):
                if monster not in pm:continue
                for token in names:
                    if token in items and token not in found[pm[monster]]:
                        found[pm[monster]].append(token)
    return dict(found)

# ANSI codes here are the Windows values. A host compiled with VIDEOSHADES
# swaps NO_COLOR and CLR_BLACK, so never use the host ordinal for this.
_BASE=('black','red','green','brown','blue','magenta','cyan','gray',None,
       'orange','bright green','yellow','bright blue','bright magenta','bright cyan','white')
# Match the 26 inks in the game's renderer. M is the floor key, never a pigment.
_SWATCH={
 'A':'black ebony onyx jet-black pitch-black',
 'B':'bright-blue sky-blue azure light-blue cerulean',
 'C':'orange orange-red copper coppery tangerine',
 'D':'red reddish scarlet vermilion vermillion ruby',
 'E':'blue navy cobalt indigo dark-blue deep-blue sapphire',
 'F':'green olive emerald jade dark-green forest-green',
 'G':'lime bright-green light-green lime-green chartreuse',
 'H':'yellow yellowish lemon goldenrod aureolin',
 'I':'magenta fuchsia bright-magenta',
 'J':'brown brownish umber dark-brown chestnut sepia',
 'K':'ochre ocher tan bronze russet tawny siena sienna',
 'L':'peach beige light-brown',
 'N':'white bright-white albino',
 'O':'ivory pearl off-white cream',
 'P':'steel-blue metallic mithril',
 'Q':'gray silver grey ashen platinum pale-gray pale-grey silvery',
 'R':'charcoal obsidian dark-gray dark-grey gunmetal anthrazite anthracite',
 'S':'purple deep-purple dark-purple',
 'T':'violet light-purple lilac lavender amethyst',
 'U':'pink rosy light-red',
 'V':'cyan teal',
 'W':'bright-cyan aquamarine turquoise mint-green',
 'X':'gold golden golden-yellow brass amber topaz gilded',
 'Y':'crimson maroon burgundy dark-red blood-red',
 'Z':'ice-blue pale-blue light-cyan',
}
_INK={w.replace('-',' '):k for k,s in _SWATCH.items() for w in s.split()}
_RAINBOW=('red','orange','yellow','green','blue','violet')
_POLY=re.compile(r'\b(?:rainbow(?:fly|tentacles)?|multi ?colou?re?d?|(?:multi|many) ?hued|'
                 r'iridescent|prismatic|polychrome|colou?rful|colou?r changing)\b')
_SCOPE={'eyed':'eyes','eyes':'eyes','haired':'hair','hair':'hair','handed':'hands','winged':'wings',
        'wings':'wings','teeth':'teeth','toothed':'teeth','tailed':'tail','striped':'stripes',
        'armour':'armor','armor':'armor','boots':'boots','sword':'sword','shirt':'shirt',
        'spotted':'spots','horned':'horns','beaked':'beak','skinned':'skin','fur':'fur'}
def _palette(m,words,flags,noeyes):
    c=m['color']
    base=_BASE[c] if 0<=c<len(_BASE) else None
    field,scoped=[],[]
    i=0
    while i<len(words):
        term=' '.join(words[i:i+2])
        if term in _INK:i+=2
        else:
            term=words[i]
            i+=1
            if term not in _INK:continue
        part=_SCOPE.get(words[i]) if i<len(words) else None
        hue=term.replace('grey','gray')
        if part:scoped.append((hue,part))
        elif hue not in field:field.append(hue)
    rainbow=bool(_POLY.search(' '.join(words)))
    varied='M4_MULTIHUED' in flags
    base_note='Game color '+(base or 'unspecified')
    colors=field or (['red'] if rainbow else [base or 'gray'])
    colors=colors+[hue for hue,part in scoped]
    note=[]
    if field:note.append('Named pigment'+('s' if len(field)>1 else '')+' first')
    for hue,part in scoped:
        if noeyes and part=='eyes':note.append('Use '+hue+' on a seam where eyes would be')
        else:note.append(hue.capitalize()+' on '+part)
    if rainbow or varied:
        colors.extend(_RAINBOW)
        note.append('Split a spectrum across two uneven bands' if rainbow else
                    'Use a broken spectral rim for shifting color')
    if 'silver' in colors or 'silvery' in colors:
        colors.append('white')
        note.append('Reserve white for metal glints')
    if colors[0]=='black' and len(colors)==1:
        colors.append('gray')
        note.append('Keep a thin lit edge against the dungeon')
    if 'M5_JONADAB' in flags and (field or scoped):
        note.append('Check the generated name before treating its words literally')
    note.append(base_note)
    colors=list(dict.fromkeys(colors))
    return dict(palette=colors,inks=list(dict.fromkeys(_INK[k] for k in colors)),
                color_note='. '.join(note)+'.')

# Let the effect affect geometry. Each symbol is a drawing suggestion, not
# an extra hazard, monster body part, newly spawned object or status badge.
_EFFECT={}
for line in """FIRE BURN FLAM|a forked flame with a thin inner tongue
LAVA|a molten seam feeding one heavy drop
COLD FRZE|a three-pronged frost barb
ICEB|a square ice facet with a white corner
ELEC|a bent lightning spur
MALK|a hooked electric fork
PLAS|a flare splitting into small arcs
ACID|a tapered acid drip over a pit
SLUD|an uneven sludge fringe
POIS DRST VENO|a hooked venom bead
DRDX DRCO STAT DFOO|a broken pair of ticks
MAGM|two tapered bolts
LITE|a needle star
SPC2|a jagged psychic ripple
SLEE|a drooping crescent
DREA|a crescent with a missing tip
DISN|a bite of missing pixels
VAPO|three loose evaporating dots
BLND|a short brilliant fan
STUN|a tilted diamond spark
SLOW|a weighted trailing hook
PLYS|two parallel clamp bars
DRLI NTHR|a reversed teardrop with a hollow center
DREN MANA|a draining ring with one gap
LEGS|a low cutting barb
STON|a hard angular stone facet
EDGE|a split stone blade
STCK|a taut strand ending in a drop
SGLD|a hooked gold fleck
SITM SEDU SSEX THIE|a curled snatching hook
TLPT ABDC DISP TPTO|a short offset echo
STTP|a floating hook and displaced fleck
RUST|a pitted edge shedding scales
CONF|a two-turn curl
DGST|a narrowing spiral
HEAL SANI|a four-way glint
WRAP|a closing loop
WERE|a crescent with twin chips
DRIN|a knot with a thin trailing thread
DISE PEST|a cluster of unequal blisters
DCAY WTHR|a ragged crumbling fringe
HALU|a crooked double spiral
DETH|a hollow blade crescent
FAMN|a sunken crescent with rib marks
SLIM LITT|a cluster of hanging slime globes
CALM|a low gentle arc
ENCH|a chipped star
POLY|two mismatched outlines
CORR|a rough eaten-away corner
TCKL|a short feathery curl
NGRA|a rubbed-out band of notches
GLIB|a slick curved highlight and slipping dot
DARK DIMN|a dark crescent eclipsing the rim
LUCK|a broken four-lobed mark
NUMB|a flat dull band of short strokes
FEAR|two sharp inward spikes
NPRO|a split chevron
THIR VAMP|a pointed drop with a white glint
FAKE|a broken echo of the contour
LETH AMNE|a fading track of square gaps
CNCL|a crossing slash over a small hollow
BANI|a cut-away crescent and stray fragment
WISD|a divided lozenge
SHRD DEST|a serrated edge shed in chips
WET|a hanging water bead
SUCK|an inward-facing funnel
UVUU|a single projecting spike
AXUS|a crossed flare and forked arc
CHKH|a rising row of teeth
HODS|a double mirror glint
CHRN|a twisted dark point
WEEP|a hollow tear
WEBS|a tiny net spanning two points
DEPR|a low heavy droop
WRAT|a split bolt
LAZY|a flat trailing ribbon
DRCH|a fractured diamond
NEXU|two offset portals
SOUN|nested sound arcs
GRAV|a deep inward fold
INER|a flattened trail of bars
TIME|a broken clock arc with one hand
SKIL TRAI|an interrupted staircase
NAST TRAP RUNS|a pair of snapping wedges
BADE RBAD MINA MIDI|an off-center burst of unequal spurs
ICUR CURS|a backward hooked crescent
VULN|a gap in a doubled rim
FUMB|two slipping shards
FREN|a jagged rush of short lines
NGEN|a sinking star
CHAO|a split asymmetrical spiral
INSA|a coil with broken ends
WGHT|a thick hanging block
ALIN|a tipped diagonal balance
SIN|a split dark curl
CONT|a spreading break in the outline
AGGR|a pair of warning rays
IDAM DAMA UNPR|a chipped corner with a missing step
ANTI|a cutout void rimmed with sparks
PAIN WNCE|two inward needle cuts
TECH TDRA|a gear notch with a missing tooth
MEMO|a page curl fading into gaps
NACU|a hooked loop with a notch
BLEE|a descending pair of teardrops
SHAN|a short sliding blade shape
SCOR|a broken tally
TERR|two offset floor-like blocks
FEMI|a bent circular flourish
LEVI|a rising pair of detached dots
MCRE|a slit through a rim
DEBU|a falling sequence of three squares
NIVE|two slopes meeting at a low point
BLAS|a cracked halo
DROP|a falling diamond chip
DEBT|a chain of two interlocking loops
INVE|a light-dark reversal across the center
SWAP|opposed hooked arrows
ILLU|a staggered mirror shape
RAGN|a split ridge rising from a lava crack
DATA|a deleted row of blocks
CLRC|a halo of three rays
SPEL CAST|a tiny hooked glyph
RBRE RNG PART|a forked fan of unequal length
SAMU|a suspended loop with a dark center
TREM|two displaced ticks
VOMT|a descending spray of droplets""".splitlines():
    keys,motif=line.split('|')
    for code in keys.split():_EFFECT['AD_'+code]=motif

# Composition changes from mobility or a signature attack. Do not derive
# anatomy from flight or from repeated bites, kicks, claws or tentacles.
_SIZE={0:'8–10 px',1:'10–12 px',2:'12–13 px',3:'13–14 px',4:'14–15 px',7:'15–16 px'}
def _pose(m,form,w,f,a):
    s=m['speed']
    still=s==0 or 'M3_NONMOVING' in f
    shape=form['shape']
    defensive=m['ac']<=0
    width=_SIZE.get(m['size'],'12–14 px')
    if w & {'giant','massive','oversized','enormous','huge'} and m['size']<=1:
        width='12 px' if not m['size'] else '13 px'
    if still:
        if 'M1_CLING' in f:pose='Hang from a flat top edge, tapering sharply below'
        elif 'M1_FLY' in f:pose='Suspend the mass in place above a clear lower edge'
        elif 'AT_RATH' in a:pose='Anchor the base and fan the upper rim outward'
        elif a & {'AT_BEAM','AT_SPIT','AT_BREA'}:pose='Plant a broad base and aim a raised point across the tile'
        elif 'M1_AMORPHOUS' in f:pose='Spread a low base with a swollen lobe to one side'
        elif 'M1_HIDE' in f:pose='Flatten against one edge with a single raised corner'
        else:pose='Set the weight on a flat base with an off-center high point'
    elif shape in {'turret','tower','wall','barrier','barricade'}:
        pose='Cant a high platform over a wide lower block' if s>=12 else 'Raise a thick square base under an offset upper block'
    elif shape in {'ghost','wraith','shadow'}:
        pose='Fold around a deep central gap' if s<=6 else 'Sweep a rising arc from a narrow trailing tip'
    elif 'M4_GRIDBUG' in f:pose='Face squarely along a grid axis with right-angled turns'
    elif 'M1_FLY' in f and not w & {'flightless','grounded'}:
        if 'M1_SWIM' in f:pose='Rise out of a curl on a steep diagonal'
        elif 'M1_UNSOLID' in f:pose='Float around a hollow core and sweep the trailing edge up'
        elif s>=18:pose='Dive on a steep diagonal and sweep the rear high'
        elif s<=6:pose='Hover with a level underside and an open gap below'
        else:pose='Lift the front edge and leave air under the body'
    elif 'M1_CLING' in f:pose='Brace against the upper corner, hanging down to one side'
    elif 'M1_SWIM' in f:
        if 'M1_SLITHY' in f:pose='Swim in a sideways S with an upturned leading curve'
        elif s>=15:pose='Stretch into a narrow forward surge with a high trailing corner'
        else:pose='Angle upward in profile with a curved wake along the base'
    elif 'M1_TUNNEL' in f:pose='Push the heavy front down into a rising arc of chips'
    elif 'M1_SLITHY' in f:pose='Pull one loop tight beneath a raised forward curve'
    elif 'M1_AMORPHOUS' in f:pose='Drag a stretched low lobe behind a high leading edge'
    elif 'M1_UNSOLID' in f:pose='Curve a broken contour around a tilted center'
    elif 'M6_FLEE' in f or m['sound']=='MS_FEARHARE':pose='Turn sharply away, weight thrown to the rear'
    elif 'M6_RANDWALK' in f:pose='Pitch sideways with an unbalanced kink at the center'
    elif 'M1_HIDE' in f or 'M1_CONCEAL' in f:pose='Compress the lower profile into an ambush crouch'
    elif 'AT_ENGL' in a:pose='Curl a broad leading edge around an open pocket'
    elif 'AT_HUGS' in a:pose='Lean over an opening with two closing arcs'
    elif 'AT_TRAM' in a:pose='Lead with the heaviest mass over a short stamped baseline'
    elif s>=24:pose='Extend in a long almost horizontal burst'
    elif s>=18:pose='Pitch far forward with the rear edge lifted'
    elif s>=15:pose='Lean into a stride with an open lower diagonal'
    elif s<=3:pose='Set the mass low with a short rising front'
    elif s<=9:pose='Gather the weight back over a wide low footprint'
    elif 'AT_MAGC' in a:pose='Turn three-quarters and open a high corner for spellwork'
    elif 'AT_WEAP' in a and 'M1_HUMANOID' in f:
        if 'M3_WAITFORU' in f:pose='Wait in profile with a high squared shoulder'
        elif 'M2_PEACEFUL' in f:pose='Turn three-quarters with the upper mass held back'
        elif defensive:pose='Brace in a compact guard behind an elevated near side'
        elif 'M2_STRONG' in f:pose='Pitch a broad shoulder forward over a triangular base'
        elif 'M2_STALK' in f:pose='Lean forward with one side drawn back to strike'
        elif 'M2_WANDER' in f:pose='Twist into a loose diagonal stride'
        else:pose='Turn sideways and leave room for a low diagonal strike'
    elif 'AT_WEAP' in a:pose='Angle across the tile leaving a clear fighting side'
    elif 'M2_STALK' in f:pose='Narrow the profile and stretch the leading edge forward'
    elif 'M2_WANDER' in f:pose='Turn at an oblique angle with a gently curved back'
    else:pose='Use a side view with the front mass raised one step'
    return pose+'. Aim for '+width+' overall.'

# Source-specific equipment takes priority over a role title. Never infer a
# sword from AT_WEAP or a suit of plate from good armor class alone.
_TOOLS=(
 ('rifle|musket|shotgun|kalashnikov|sniper|flintlock','a long straight stock and thin barrel'),
 ('submachine gun|machine gun','a boxy stock with a projecting magazine'),
 ('gun|pistol|blaster|revolver','a short barrel with a squared grip'),
 ('cannon|launcher','a heavy tube with a hollow muzzle'),
 ('crossbow|xbow','a crossbar over a short forward stock'),
 ('bow|bowman|archer|longbow','a curved bow against a straight string'),
 ('sling','two cords meeting at a low pouch'),
 ('sword|blade|katana|saber|sabre|rapier|scimitar|broadsword|shortsword|longsword','a tall blade with a short guard'),
 ('dagger|knife|dirk','a short pointed wedge over a narrow hilt'),
 ('trident|fork','a split tip on a narrow shaft'),
 ('spear|lance|javelin|pike|harpoon|polearm','a diamond point on a long shaft'),
 ('pickaxe|pick axe','a short curved pick on a diagonal haft'),
 ('axe|ax|hatchet|halberd|battleaxe','a broad blade flaring to one side'),
 ('mace|morning star|club|hammer','a heavy angular head on a slim shaft'),
 ('staff|quarterstaff|wand','a slim upright rod with a stepped tip'),
 ('whip|bullwhip','a narrow curling lash with a short handle'),
 ('shield|buckler','a boss on a broad rounded shield'),
 ('helm|helmet','a domed helm and low brow bar'),
 ('cloak|cape|robe','a falling cloth triangle with one trailing corner'),
 ('chain mail|ring mail|plate mail|armor|armour|armored|armoured|breastplate','overlapping plates with a cut between them'),
 ('saddle','a low curved saddle and short strap'),
 ('scythe|sickle','a crescent blade on a bent handle'),
 ('mask','a flat mask cut by a dark slit'),
 ('shuriken','a small four-pointed blade'),
)
_GEAR=[(re.compile(r'\b(?:'+keys+r')\b'),motif) for keys,motif in _TOOLS]

def _kit(m,name,free):
    for g in m.get('gear',[]):
        s=g.lower().replace('_',' ')
        if re.search(r'\b(?:bullet|bolt|shell|ammo|arrow|dart|grenade)s?\b',s):continue
        for rx,p in _GEAR:
            if rx.search(s):
                return ('makemon.c '+g,'Echo '+p+(' along the fighting side.' if free else ' along the body contour.'))
    if re.search(r'\b(?:sword tooth|mask off|armor piercing|archer fish|mail daemon|club racquet|hot plate)\b',name):return None
    if 'M5_JONADAB' in m['flags'] or m['family']=='trove':return None
    for rx,p in _GEAR:
        if hit:=rx.search(name):
            if hit[0]=='bow' and name.startswith('bow row'):continue
            return ('name · '+hit[0],'Work '+p+' into the profile.')
    return None

# The leading shape is part of the outline. Damage is a secondary cut,
# spur, or glint. AT_NONE can be an active passive effect in SLEX.
_ACTION={
 'AT_NONE':'Catch the contact edge on an uneven rim',
 'AT_CLAW':'Extend a pair of short raking hooks',
 'AT_BITE':'Open a triangular bite gap',
 'AT_KICK':'Swing the lower contour into a high kick',
 'AT_BUTT':'Thicken the brow into a forward ram',
 'AT_TUCH':'Reach forward with a narrow contact point',
 'AT_STNG':'Extend a single tapered sting',
 'AT_HUGS':'Leave a narrow space between closing hooks',
 'AT_SCRA':'Cut twin scratch marks at the leading edge',
 'AT_LASH':'Bend a thin tip back in a whipping arc',
 'AT_SPIT':'Separate a small spat droplet from the front',
 'AT_ENGL':'Curl a thick lip around a dark hollow',
 'AT_BREA':'Open the front into a flared breath fan',
 'AT_EXPL':'Split one side into a short bursting fan',
 'AT_BOOM':'Crack the outer rim around a bright core',
 'AT_GAZE':'Draw a large focused eye with one glint',
 'AT_TENT':'Extend a curled tentacle beyond the outline',
 'AT_TRAM':'Step down hard over a pair of impact chips',
 'AT_BEAM':'Send a short straight beam out from the high edge',
 'AT_RATH':'Project two unequal thorns from the edge',
 'AT_MULTIPLY':'Repeat the main shape in one small attached bud',
 'AT_WEAP':'Clear a diagonal for a possible weapon swing',
 'AT_MAGC':'Float a spell spark in the gap above the body',
}
_WEIGHT={
 'AT_BREA':12,'AT_TENT':11,'AT_GAZE':11,'AT_RATH':10,'AT_STNG':10,
 'AT_EXPL':9,'AT_BOOM':9,'AT_ENGL':8,'AT_MULTIPLY':12,'AT_BEAM':8,
 'AT_SPIT':8,'AT_LASH':6,'AT_BITE':5,'AT_BUTT':5,'AT_SCRA':4,'AT_TRAM':4,
 'AT_CLAW':3,'AT_HUGS':3,'AT_KICK':3,'AT_MAGC':2,'AT_WEAP':1
}
def _toothless(name):
    return bool(re.search(r'\b(?:toothless|teethless)\b',name,re.I))

def _attacks(m,flags,nohead,noeyes,free,shape):
    cues=[]
    seen=set()
    kinds=Counter(t for t,d,n,s in m['attacks'])
    for j,(kind,dmg,dice,sides) in enumerate(m['attacks']):
        if (kind,dmg) in seen:continue
        seen.add((kind,dmg))
        if kind=='AT_NONE' and dmg=='AD_PHYS' and not dice and not sides:continue
        act=_ACTION.get(kind,'Break the front edge into a striking point')
        if kind=='AT_GAZE' and (noeyes or nohead):
            act='Cut a narrow ray slit into the core'
        elif kind=='AT_BUTT' and nohead:
            act='Thicken the front contour into a blunt ram'
        elif kind=='AT_KICK' and 'M1_NOLIMBS' in flags:
            act='Mark a low impact arc below the body'
        elif kind=='AT_WEAP' and not free:
            act='Frame an angled impact glint at the outer edge'
        elif kind=='AT_BITE':
            if nohead:act='Notch a snapping seam into the body'
            elif shape in {'bird','raptor','duck','owl','raven','parrot','chicken','cockatrice','phoenix','penguin'}:
                act='Separate the beak tips with a narrow dark gap'
            elif shape in {'spider','drum spider','scorpion','tick'}:
                act='Curve the small front fangs toward each other'
            elif shape in {'mosquito','fly','firefly'}:
                act='Pull a fine feeding point away from the face'
            elif shape in {'ant','beetle','roach','termite','bee','wasp','grasshopper','mantis','centipede'}:
                act='Separate two hooked mandibles with a dark gap'
            elif 'M1_SLITHY' in flags:act='Mark an open bite with a single long fang'
            elif shape in {'hound','wolf','fox','jackal','hyena','cat','tiger','panther','lynx','lion','bat','weasel','badger','bear','horse','rodent','rat','mouse','pig'}:
                act='Cut a deep bite notch into the muzzle'
        elif kind=='AT_CLAW' and 'M1_NOLIMBS' in flags:
            act='Cut two sharp raking slits along the rim'
        elif kind=='AT_TUCH' and 'M1_AMORPHOUS' in flags:
            act='Stretch a single contact lobe away from the mass'
        elif kind=='AT_BREA' and nohead:
            act='Flare a breath vent on the body'
        motif=_EFFECT.get(dmg)
        if kind=='AT_MAGC' and motif:act='Leave a clear spell gap above the body'
        if kind=='AT_BITE' and _toothless(m['name']):
            act='Leave a smooth gap for a toothless bite'
        if motif:act+='. Add '+motif
        elif kinds[kind]>=2 and kind in {'AT_WEAP','AT_BITE','AT_CLAW','AT_SCRA','AT_KICK'}:
            act+=', with a second off-center slash for repeated strikes'
        elif kind in {'AT_WEAP','AT_BITE','AT_CLAW','AT_TUCH'} and dmg=='AD_PHYS':
            # Physical dice can suggest the width of the contact shape.
            # Never convert a dice count into an appendage count.
            if dice*sides>=24:act+='. Square off a heavy impact edge'
            elif dice*sides>=12:act+='. Set a deep notch behind the strike'
            elif dice*sides>=6:act+='. Taper the outer edge toward the strike'
            elif dice*sides and dice*sides<=2:act+='. Keep the accent to one pixel'
        cue=(act+'.',kind+' '+dmg)
        # Prefer a distinctive attack mode and specific visual effect. The
        # dice only break ties. In SLEX they often measure duration, not HP.
        score=_WEIGHT.get(kind,0)+int(bool(motif))*10+int(kinds[kind]>1)
        if dmg in {'AD_FIRE','AD_BURN','AD_FRZE','AD_COLD','AD_VENO','AD_ELEC','AD_LAVA',
                   'AD_STON','AD_SLIM','AD_ACID','AD_WEBS','AD_SOUN','AD_RUST'}:score+=4
        cues.append((-score,-dice*sides,j,kind,dmg,cue))
    cues.sort()
    if not cues:return []
    _,_,_,kind,dmg,first=cues[0]
    # Never ask for a second version of the same mark. Prefer another mode
    # or an elemental counterpoint over an extra generic weapon glint.
    other=next((q[-1] for q in cues[1:] if q[3]!=kind and q[4]!=dmg
                and q[3]!='AT_WEAP' and q[4] in _EFFECT),None)
    return [first]+([other] if other else [])

_DECOR=(
 ('striped stripes zebra banded','Cut alternating bands across the broadest plane.'),
 ('checkered chequered checkerboard','Step a small checker across the widest plane.'),
 ('spotted spotty speckled dotted dappled','Group two spots and one larger offset patch.'),
 ('starry starstudded','Inset a star and a separate pinpoint.'),
 ('thorn thorns thorned spiky spike spiked spikes spiny','Break the contour with unequal triangular spines.'),
 ('hairy shaggy furry fleecy','Cut a ragged fringe of alternating long and short tufts.'),
 ('glowing luminous luminescent radiant','Break the outline around a small radiant core.'),
 ('mottled mottling camouflage camouflaged','Interlock two ragged patches across the flank.'),
 ('warty blister blistered','Raise a cluster of round bumps along the contour.'),
 ('feathered plumed','Overlap two tapering feather fans.'),
 ('wrinkled folded','Use broken parallel lines at the deepest folds.'),
 ('translucent transparent glass glassy','Leave a hollow center between two glinting rims.'),
 ('crystal crystalline quartz diamond shard','Split the leading edge into two long facets.'),
 ('wood wooden bark','Run a knot and short grain cuts along the main axis.'),
 ('iron steel mithril metal metallic bronze silver platinum copper','Lock a lit bevel against a stepped dark edge.'),
 ('bone skeleton skeletal','Leave dark spaces between short pale struts.'),
 ('rock stone granite rocky','Break one squared facet with a branching chip.'),
 ('burning fiery fire flame flaming','Pull an uneven flame tongue up from the contour.'),
 ('icy frozen frost snow ice','Cut a small fork of rime along the upper edge.'),
 ('poisonous poison venom venomous','Hang a single swollen drop from a pointed bend.'),
 ('electric shock lightning volt','Split a short spark at a right angle.'),
 ('acidic acid corrosive','Etch two rounded pits beneath a dripping rim.'),
 ('bloated inflated swollen','Expand a single side into a stretched round bulge.'),
 ('tattered ragged decayed rotting rotten','Cut a loose notch and leave a dangling strip.'),
 ('crowned','Lift three uneven points from a narrow crown band.'),
 ('smoky fuming smoke','Extend a bent wisp above the rear edge.'),
 ('shiny sparkling glittering','Place a four-point glint at an angular break.'),
 ('blindfolded','Use a broad diagonal face band where the eyes would sit.'),
 ('clockwork steam mechanical robot robotic','Fit a toothed wheel into one angular joint.'),
 ('broken cracked fractured','Stagger the two sides of one zigzag fracture.'),
 ('hairless smooth','Use a continuous curve and a clean central plane.'),
)
_ROLE=(
 ('archer bowman','Draw a bow with a bent outer arc and a straight string.'),
 ('mage wizard sorcerer sorceress necromancer shaman','Tilt a split hem under a high folded mantle.'),
 ('nurse healer medic','Leave a contrasting cross seam in a squared cuff.'),
 ('captain commander lieutenant general sergeant','Cut a high collar with a stepped side chevron.'),
 ('knight paladin crusader','Raise a stiff shoulder line above a split tabard.'),
 ('priest priestess monk cleric abbot','Offset a plumb fold with a long draped sash.'),
 ('rogue assassin thief bandit','Turn a low cowl over a short triangular cape.'),
 ('bard musician','Fan narrow string marks across an oval inset.'),
 ('farmer peasant hunter ranger','Fold a broad projecting brim and a short field cape.'),
 ('king queen emperor empress','Center a tall pronged crest on a broad mantle.'),
 ('adventurer explorer tourist','Offset a bulging travel pack with a wide diagonal strap.'),
 ('barber','Use a short comb line beside a split blade motif.'),
 ('shopkeeper merchant trader seller broker','Fold a cloth apron over a broad side pouch.'),
 ('samurai shogun ronin','Lift two curved armor flanges over a divided skirt.'),
 ('watch watchman officer marshal','Set a square raised collar under a flat projecting brim.'),
 ('ninja sneak infiltrator','Wrap the lower face and let the tie sweep backward.'),
 ('barbarian berserker','Roughen one massive shoulder above a broad notched belt.'),
 ('valkyrie','Flare a divided mantle over a narrow plated waist.'),
 ('cultist cult worshipper','Hide the upper contour in a deep pointed cowl.'),
 ('druid herbalist','Cut a layered leaf-shaped hem into the robe.'),
 ('miner digger excavator','Project a lamp stud from a low round hard hat.'),
 ('gangster agent spy','Turn a high split coat collar under a tilted brim.'),
 ('lancer cavalry','Extend a narrow pennant behind a high shoulder.'),
 ('marine trooper shocktrooper enclave','Raise a squared shoulder pad with two narrow vent cuts.'),
 ('dancer acrobat','Open a wide diagonal between asymmetric tapering hems.'),
 ('student pupil graduate','Fold a square folio against the side of a short tunic.'),
 ('mechanic technician','Break the belt line with a rectangular tool pouch.'),
 ('survivor wanderer pilgrim traveler','Hang a tied bundle from a diagonal shoulder strap.'),
 ('athlete baseballer','Split a short jersey above a striped waistband.'),
 ('sailor fisherman','Fold a wide sailor collar across a short boxy jacket.'),
 ('pirate buccaneer','Tie two uneven ribbons below a folded brow band.'),
 ('chef cook baker','Stack a soft fluted cap above a stiff apron.'),
 ('witch warlock','Offset a tall folded hood above a jagged cloak.'),
 ('caveman cavewoman','Rag the edge of a short one-shoulder tunic.'),
 ('occult mindcrafter','Curve a high collar behind a centered headband.'),
 ('barb','Set a shaggy flap across one shoulder.'),
 ('fencer duelist swashbuckler','Extend a long pointed guard above a deep lunge.'),
 ('prisoner captive','Cross two heavy bands low on the tunic.'),
 ('preacher vicar friar','Draw a stiff narrow collar and a broad loose robe.'),
 ('rookie recruit cadet conscript initiate','Tuck a plain short tunic into a broad belt.'),
 ('leader nobleman noblewoman noble lord','Sweep a heavy mantle over one raised shoulder.'),
 ('archaeologist archeologist','Bend a broad brim over a square field satchel.'),
 ('croupier casino cartomancer cardshark','Fan small upright rectangles over a dark belt.'),
 ('scribe librarian scholar historian','Angle a narrow pen above an open page fold.'),
 ('boxer wrestler','Fold two heavy guard shapes up to the collar.'),
 ('chemist alchemist scientist physicist','Cut a square laboratory coat over a narrow hem.'),
 ('spellmaster spellcaster medium occultist','Split a tall peaked hood over a hooked mantle.'),
 ('woodsman lumberjack','Overlap a sawtooth collar above a blocky shirt.'),
 ('striker footballer','Lean a striped jersey over a short raised boot.'),
 ('binder','Wrap one side in interlocking bands and an offset clasp.'),
 ('beggar hobo','Drag a torn cloth corner below a gathered sleeve.'),
 ('footman legionnaire','Stagger two plain bands along the shoulder line.'),
 ('mercenary merc veteran','Cut two deep notches into a worn shoulder piece.'),
 ('messenger errand courier','Bounce a square side bag off one hip.'),
 ('traveller','Lift an uneven folded brim over a travel pack.'),
 ('plumber repair repairman','Drop a looped work belt below crossed straps.'),
 ('teacher tutor mentor','Use a flat collar and a narrow projecting folio.'),
 ('owner','Hang a rounded purse from a high gathered waist.'),
 ('doppelganger doppelgänger','Match two opposite folds with a slight offset.'),
 ('infantry military','Recess the face within a high squared collar.'),
 ('servant attendant','Crease a tidy folded tabard down the center.'),
 ('army soldier guard warrior fighter','Step a high shoulder into an angled belt line.'),
 ('smith blacksmith artisan','Give a heavy apron a square corner and angled tie.'),
)
# Color-named species are often close cousins with identical attacks. Give
# each line a recognizable, thematic silhouette even at one ink. A cue in
# this table is an interpretation of the name, not inferred damage.
_DRAGON={
 'gray grey':'Cut square gaps between blunt dorsal slabs.',
 'silver':'Step two mirror facets down the breast.',
 'shimmering':'Break a raised frill into shifting side lobes.',
 'red':'Sweep a flame-shaped crest back from the spine.',
 'white':'Fan long narrow flukes out from the tail.',
 'orange':'Curl the tail up into a half-open spiral.',
 'black':'Notch an angular void beneath a massive back arch.',
 'blue':'Split the tail tip like a fork of lightning.',
 'green':'Lay pointed leaf-shaped scales along the neck curve.',
 'yellow':'Break the back ridge into short hooked spurs.',
 'gold golden':'Raise a high sunburst collar of unequal points.',
 'brown':'Lift a heavy rectangular shoulder above a low tail.',
 'cyan':'Carve a double wave into the trailing edge.',
 'pink':'Lift a round scalloped frill behind the shoulder.',
 'purple':'Overhang the breast with a triangular mantle.',
 'mercurial':'Stretch one smooth crest into a downward taper.',
 'crystalline diamond':'Project one long prism above a short cluster.',
 'stone':'Build a kinked spine of overlapping stone wedges.',
 'copper':'Hook the tail around a hollow hammered disc.',
 'platinum':'Cross two sharp facets over a tall breastplate.',
 'brass':'Curl a broad horn-shaped plate above the shoulder.',
 'bronze':'Widen the breast into a bossed bronze shield shape.',
 'amethyst':'Raise three uneven crystal points behind the neck.',
 'sapphire':'Split a long crystal ridge down its center.',
 'ruby':'Build a slanted diamond into the chest plane.',
 'emerald':'Raise a stepped rectangular crest over a thin spine.',
 'rainbow multicolor hued':'Open the ridge into a layered folding fan.',
 'water':'Bend a finned spine into a breaking wave.',
 'psychic':'Leave a crescent gap inside a high arched frill.',
 'sleep':'Drape the neck into a relaxed reverse curve.',
 'blood':'Form a long teardrop at the end of the tail.',
 'rock':'Set an uneven boulder shape high on the back.',
 'storm':'Sweep a long ragged pennant off the spine.',
 'negative':'Cut one angular hole through a thick folded ridge.',
 'deep':'Hang two long channels down the rib cage.',
 'mystery':'Fold a tall crescent sail inward around a dark gap.',
 'heroic':'Raise the breast into a narrow shield point.',
 'sky':'Invert a crescent between two elongated dorsal tips.',
 'weather':'Cut three rolling cloud lobes into the back ridge.',
 'corona':'Fan unequal rays around a circular neck frill.',
 'cancel':'Cut a crossing slash through a raised square back plate.',
 'contro':'Hook two curved ridges toward one another.',
 'nope':'Keep a stark gap between two blunt dorsal blocks.',
 'feminism':'Build a looped frill above a short transverse bar.',
 'maidragon':'Fold a pleated triangle below a narrow collar.',
 'dark':'Extend a single blade-like crest over the trailing edge.',
 'plain':'Keep one low continuous curve above a boxy trunk.',
 'magic':'Separate a line of floating facets from the spine.',
 'evil':'Hook the breast ridge in toward the belly.',
 'domestic':'Soften the shoulder into a broad rounded dip.',
 'meanie':'Raise the shoulders into opposing spurs.',
 'glop':'Pool the tail into a rounded spreading tip.',
 'deepstate':'Shelter the side profile under a low folded mantle.',
 'celestial':'Separate a thin halo from a tall narrow crest.',
 'sea':'Flare a split caudal paddle behind a low finned back.',
 'glowing':'Split the central ridge to expose a bright channel.',
}
_EQUINE={
 'white':'Raise the mane in a clean forward wave.',
 'gray grey':'Braid the mane into a row of short squared steps.',
 'black':'Pull a long ragged mane past the shoulder.',
 'red':'Split the mane into two high tongues.',
 'green':'Comb the mane into overlapping leaf shapes.',
 'blue':'Bend the mane into a broad foaming curl.',
 'yellow':'Fan the mane into short uneven rays.',
 'chestnut brown':'Cut the mane short above a heavy arched neck.',
 'orange':'Pitch a triangular forelock over a lifted neck.',
 'purple':'Curve a broad collar around the neck.',
 'rainbow':'Raise the tail into a high fluted fan.',
}
_TROVE={
 'item':'uneven overlapping rectangles','cold chiller freeze blizzard':'a pronged ice wedge',
 'disintegration':'a hollow corner breaking into blocks','hallu confusion lsd':'an off-center spiral',
 'energy mana magic':'a tilted hollow star','health healing vitality hitpoint':'a broad cross',
 'stun numb':'a blunt radial burst','shock electro':'a forked spark','attractive':'two curved hooks',
 'smart intelligent expert':'a folded angular scroll','teleport controlled porting':'an offset double rim',
 'lucky':'a four-lobed rosette','sleep yawning':'a drooping crescent','dimming dim blind':'a half-shuttered disc',
 'fear fearful':'two inward spurs','glib glibbery':'a slick tilted drop','inviso hidden ethereal':'a gap in a broken silhouette',
 'scratch':'three gouges','speed':'a long swept hook','telepathic clairvoyant':'two nested arcs',
 'skillor techer techup':'a notched gear','stoning petro':'a split angular pebble',
 'sickness pestilent':'a blistered edge','lava flaming':'a forked plume','drill':'a stepped spiral tip',
 'power leveling bonus':'a rising chevron','boxer':'a squared knot','unsteady':'a shifted lid',
 'clamping':'two closing wedges','sliming':'a fringe of hanging drops','warp':'two offset halves',
 'happy':'a rising arc','charisma wonderful':'a barred diamond','corrosion':'a pitted edge',
 'tough':'a riveted plate','bear':'a pair of blunt claw marks','42':'a narrow stepped 4 against a blocky 2',
}
def _familial(m,shape,w,add):
    if shape in {'dragon','drake','pseudodragon','mantidragon'}:
        # Several line names span a dozen age brackets. Draw one stable
        # feature for that species and vary the span as the animal ages.
        if 'eyes' in w:w=w-{'blue','red'} if w.intersection({'black','white'}) else w
        for keys,p in _DRAGON.items():
            hit=next((k for k in keys.split() if k in w),None)
            if hit:add('line · '+hit,p);break
    elif shape in {'unicorn','horse','pony','nightmare','pegasus'}:
        for keys,p in _EQUINE.items():
            hit=next((k for k in keys.split() if k in w),None)
            if hit:add('line · '+hit,p);break
    elif m['family']=='trove':
        for keys,p in _TROVE.items():
            hit=next((k for k in keys.split() if k in w),None)
            if hit:add('trove · '+hit,'Mark the cache with '+p+'.');break
    elif m['family']=='ant' and shape=='ant':
        by_name={'slow ant':'Set the rear bead low and fold the feelers inward.',
                 'small ant':'Narrow the waist to one dark joining pixel.',
                 'grant':'Use a double-lobed abdomen with a pronounced center pinch.',
                 'ant':'Tilt the rear bead upward and splay the feelers.',
                 'giant fire ant':'Push a deep hot channel along the abdomen.',
                 'super soldier ant':'Set a short domed helmet above a ringed thorax.'}
        if m['name'] in by_name:add('ant · '+m['name'],by_name[m['name']])
    elif shape=='card' or (m['family']=='wallmonst' and 'of' in w and w.intersection({'clubs','diamonds','hearts','spades'})):
        rank=m['name'].lower().split(' of ')[0]
        pips={'ace':'one high pip','two':'opposite corners','three':'a diagonal trio','four':'a square of pips',
              'five':'a central pip and four corners','six':'paired columns of three','seven':'two columns with a high center pip',
              'eight':'four pips down each side','nine':'a 3 by 3 grid','ten':'two columns of four and two center pips',
              'jack':'a tilted feather','queen':'a fluted coronet','king':'a blunt square crown'}
        if rank in pips:add('rank · '+rank,'Arrange '+pips[rank]+' on the face.')
        for suit,p in [('clubs','three round lobes over a short stem'),('hearts','two lobes over a pointed lower wedge'),
                       ('spades','a sharp upper wedge over two lobes and a stem'),('diamonds','a narrow vertical lozenge')]:
            if suit in w:add('suit · '+suit,'Build the suit from '+p+'.')
    elif shape=='ghost':
        if 'spirit' in w:add('name · spirit','Lift a tuft of vapor from the upper curve.')
        if 'soul' in w:add('name · soul','Turn a loose ribbon into a suspended loop.')
    elif shape in {'coin heap','coin'}:
        if 'pile' in w:add('name · pile','Let a leaning outer coin break the stack.')
    elif shape in {'beam','laser','bulb','boomer','star','light','ray'}:
        if w.intersection({'red','fire','fiery'}):add('light · ember','Break the far edge into two curving tongues.')
        elif w.intersection({'blue','cyan'}):add('light · arc','Branch a thin crooked filament from the core.')
        elif w.intersection({'white','yellow'}):add('light · corona','Outline a ring of staggered short rays.')
        elif w.intersection({'black','dim'}):add('light · eclipse','Cut away an offset crescent at one edge.')
        elif w.intersection({'orange','brown'}):add('light · flare','Stack two tapered flares at an oblique angle.')
        elif w.intersection({'green','purple'}):add('light · pulse','Step the radiance into two uneven echo arcs.')

def _theme(m,form,words,f,free,nohead):
    name=' '.join(words)
    w=set(words)
    options=[]
    def add(key,p):options.append((p,key))
    if 'wingless' in w:add('name · wingless','Leave the side profile smooth and wingless.')
    elif 'winged' in w or 'wings' in w:
        if 'one winged' in name:add('name · one wing','Give the single wing a long asymmetrical sweep.')
        else:add('name · wings','Frame the upper mass with offset wing planes.')
    if 'hornless' in w:add('name · hornless','Keep the upper profile free of horns.')
    elif 'horned' in w and not nohead:
        add('name · horned','Lift two pointed feather tufts.' if 'owl' in w else 'Separate a curved horn ridge from the brow.')
    if m['family']=='ant' and m['name']=='wallworker ant':
        add('monmove.c · rock wall trail','Offset two masonry blocks behind the rear segment.')
    if m['family']=='trove':
        tr={'wand':'a thin rod with a squared cap','armor':'curved breastplates','scroll':'a tight spiral end',
            'spellbook':'a squared spine and leaf edges','ring':'a pair of hollow bands','gem':'cut diamond facets',
            'food':'a notched loaf shape','potion':'a narrow bottle neck and lip','amulet':'a pendant loop',
            'weapon':'crossed hilt lines','tool':'a hooked handle','unihorn':'a coiled tapered point',
            'implant':'a slotted plate'}
        for k,p in tr.items():
            if k in w:add('name · '+k,'Build the mass around '+p+'.')
    if m['family']=='fungus':
        if 'warp' in w:add('name · warp','Shift the upper and lower halves across a short gap.')
        if 'force' in w:add('name · force','Bend the rim around an open pressure arc.')
    if m['family']=='turret' and 'turret' in w:
        if 'mark' in w:
            ranks={'i':'low single plinth','ii':'split plinth','iii':'three-tier mount','iv':'tall forked mount','v':'deep V mount','vi':'double-stacked V mount'}
            for k,p in ranks.items():
                if k in w:add('name · mark '+k,'Center the turret on a '+p+'.')
    if m['family']=='wallmonst':
        layer=re.match(r'^([1234]) ([a-z]{1,2})([lmd]) (?:wall|barrier|cutoff|barricade)$',name)
        if layer:
            band={'l':'a thin raised lip','m':'a mid-height sill','d':'a deep undercut'}[layer[3]]
            mark={'1':'a square notch','2':'two tilted spurs','3':'a three-step crest','4':'two pairs of upright ribs'}[layer[1]]
            add('wall · '+layer[0],'Break '+band+' with '+mark+'.')
        if 'barricade' in w:add('name · barricade','Cross two heavy beams beneath a short upper rail.')
        if 'barrier' in w:add('name · barrier','Frame a deep opening with raised square piers.')
        if 'cutoff' in w:add('name · cutoff','Lock two interleaved blocks across a stepped seam.')
    if 'M5_JONADAB' not in f:_familial(m,form['shape'],w,add)
    kit=_kit(m,name,free)
    if kit:add(*kit)
    if 'M5_JONADAB' not in f:
        if form['shape'] in {'dragon','drake','pseudodragon','mantidragon'}:
            for stage,accent in [('very old','Fold the shoulders into a deep hump and lower the neck.'),
                                 ('young adult','Build a long lean trunk with one high shoulder.'),
                                 ('wimpy','Lower the neck over a narrow sunken breast.'),
                                 ('great','Spread the upper ridge across both top corners.'),
                                 ('master','Raise the neck in a commanding S-curve.')]:
                if name.startswith(stage+' '):add('stage · '+stage,accent); break
        for keys,p in _DECOR:
            if hit:=next((k for k in keys.split() if k in w),None):
                if hit=='blindfolded' and nohead:continue
                if hit in {'fire','ice','poison','acid','shock'} and any(
                     d in {'AD_FIRE','AD_COLD','AD_POIS','AD_DRST','AD_ACID','AD_ELEC'} for t,d,_,_ in m['attacks']):continue
                add('name · '+hit,p)
                break
        if free and 'M1_HUMANOID' in f and not nohead:
            for keys,p in _ROLE:
                if hit:=next((k for k in keys.split() if k in w),None):
                    if hit=='archer' and kit:continue
                    add('name · '+hit,p)
                    break
    return options

_FLAGS=(
 ('M3_PERMAMIMIC','Repeat a false hard edge on the revealed form only.'),
 ('M3_MIMIC','Hint at an unfolding disguise in the revealed outline.'),
 ('M4_SHAPESHIFT','Split the outer curve into two overlapping profiles.'),
 ('M4_GRIDBUG','Build the outer joints from linked right angles.'),
 ('M4_REFLECT','Leave a bright diagonal notch across a dark plane.'),
 ('M1_WALLWALK','Stagger the rear edge into separated slices.'),
 ('M1_TPORT','Leave a displaced echo of the trailing curve.'),
 ('M1_TUNNEL','Break the lower contour with two loose chips.'),
 ('M1_UNSOLID','Let the far edge dissolve into loose pixels.'),
 ('M1_AMORPHOUS','Pull the lower edge into an uneven scallop.'),
 ('M3_PETRIFIES','Turn a rounded tip into a chipped facet.'),
 ('M3_SLIME','Stretch a pair of webbed drops below the rim.'),
 ('M3_TELEPATHIC','Float two concentric ticks above the highest point.'),
 ('M1_METALLIVORE','Add a broken metal sliver at the feeding edge.'),
 ('M4_SHADE','Leave a dark hollow between two broken outlines.'),
 ('M2_PRINCE','Build a tall stepped ridge for the high rank.'),
 ('M2_LORD','Add a bold swept-back ridge as a rank motif.'),
 ('M2_UNDEAD','Fray the far edge and expose a light interior strut.'),
 ('M2_ROCKTHROW','Place a separated angular stone at the striking side.'),
 ('M1_THICK_HIDE','Overlap two heavy ridges across the outer plane.'),
 ('M1_REGEN','Set a smaller intact arc within a broken rim.'),
 ('M1_CONCEAL','Tuck the lightest mark inside the lower outline.'),
 ('M1_CLING','Flatten the upper edge with two hooked ends.'),
 ('M2_STRONG','Push the bulk forward into a thick blunt wedge.'),
 ('M1_SLITHY','Turn a short inner loop against the outer curve.'),
)
_SOUND={
 'MS_BONES':'Split the center with a pale joint and dark gap.',
 'MS_HISS':'Leave a low sibilant ripple beyond the leading edge.',
 'MS_ROAR':'Open a broad flaring arc with one echo beyond it.',
 'MS_SHRIEK':'Add a pair of sharp high vibrating lines.',
 'MS_SOUND':'Draw two nested waves along one flank.',
 'MS_BUZZ':'Interrupt the side contour with short vibration strokes.',
 'MS_CLOCK':'Use two unequal strokes meeting inside an arc.',
 'MS_SHOE':'Contrast the heel block with the raised toe.',
 'MS_CAR':'Cut a window slit and circular wheel notches.',
 'MS_PHOTO':'Use a square viewfinder and one flash glint.',
 'MS_BOT':'Inset a narrow grille along a hard corner.',
 'MS_BOSS':'Set one high asymmetric accent above a heavy central mass.',
 'MS_MISSING':'Interrupt an edge with offset square gaps.',
 'MS_RUSTLE':'Spread a fan of small opposing leaf marks.',
 'MS_SQEEK':'Use a short rising pair of ticks.',
 'MS_HOOT':'Leave a small hollow echo above the profile.',
}
def design(m,form):
    """Resolve a short, prioritized 16 by 16 drawing brief, with evidence."""
    words=re.findall(r'[a-z0-9]+',m['name'].casefold())
    w=set(words)
    f=set(m['flags'])
    a={t for t,_,_,_ in m['attacks']}
    nohead='M1_NOHEAD' in f or 'headless' in w
    noeyes='M1_NOEYES' in f or 'eyeless' in w
    free=(not f.intersection({'M1_NOHANDS','M1_NOLIMBS'}) and m['size']>0 and m['family']!='ant')
    result=_palette(m,words,f,noeyes)
    result['pose']=_pose(m,form,w,f,a)
    details=[]
    evidence=[]
    warnings=[]
    def add(pair):
        if pair and len(details)<4 and pair[0] not in details:
            details.append(pair[0])
            evidence.append(pair[1])
    if 'M5_RANDOMIZED' in f:
        warnings.append('Game initialization can reroll these traits. Keep the template flexible.')
    if 'AT_GAZE' in a and (nohead or noeyes):
        warnings.append('Gaze and anatomy conflict. Use a body slit or light pulse.')
    if 'M1_NOLIMBS' in f and ('AT_KICK' in a or 'AT_CLAW' in a):
        warnings.append('Limb attacks on a limbless body call for an impact shape.')
    if 'M1_FLY' in f and w.intersection({'grounded','flightless'}):
        warnings.append('Flight conflicts with the label. Check the movement before drawing.')
    if re.search(r'\b(?:nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|twenty|hundred|thousand|[1-9]\d+) [a-z]*(?:head|eye|hand|tail|tentacle|arm)', ' '.join(words)):
        warnings.append('At 16 px group repeated tips in tiers and check the count by hand.')
    if m['sound']=='MS_SPEEDBUG':warnings.append('Speed can change each turn.')
    if form['shape']=='special slot':
        result.update(pose='Retain the original special display pending an in-game check.',
                      details=['Confirm what this slot displays before drawing a body.'],
                      evidence=['special display family'],warnings=warnings)
        return result
    if m['sound']=='MS_SPOILER':warnings.append('Review the reveal conditions before using distinctive marks.')
    theme=_theme(m,form,words,f,free,nohead)
    attacks=_attacks(m,f,nohead,noeyes,free,form['shape'])
    # Limit the drawing brief to four marks. Explicit forms and the lead
    # attack get first choice. Inconsistent secondary cues stay in raw data.
    for cue in theme[:2]+attacks[:1]+theme[2:3]+attacks[1:]:add(cue)
    if m['sound']=='MS_SHOE':
        if 'M4_OPENTOE' in f:add(('Leave a clear gap through the toe.','M4_OPENTOE'))
        if 'M4_HIGHHEELED' in f:add(('Separate a raised heel with a deep open arch.','M4_HIGHHEELED'))
        if 'M4_TREADED' in f:add(('Notch the underside into stepped tread.','M4_TREADED'))
    elif free:
        for flag,p in [('M4_SNEAKERS','Notch the sole and add a bright diagonal lace.'),
                       ('M4_SANDALS','Cross two short strap lines on a flat sole.'),
                       ('M4_BLOCKHEELBOOTS','Use a square raised heel and a high cuff.'),
                       ('M4_PUMPS','Cut a narrow heel above an open arch.')]:
            if flag in f and flag not in evidence:add((p,flag));break
    if len(details)<3 and m['sound'] in _SOUND and 'M5_JONADAB' not in f:
        add((_SOUND[m['sound']],m['sound']))
    if len(details)<3 and not nohead and free and 'M1_HUMANOID' in f and 'M5_JONADAB' not in f:
        if 'M2_UNDEAD' in f:add(('Interrupt the far hem to expose a pale strut.','M2_UNDEAD'))
        if 'G_UNIQ' in m['generation']:add(('Break the symmetry with one raised collar corner.','G_UNIQ'))
        elif m['mr']>=70:add(('Place a ring-shaped clasp inside a high collar.','magic resistance'))
        elif m['ac']<=-5:add(('Offset a second protective plane behind the near shoulder.','armor class'))
        elif 'M2_COLLECT' in f:add(('Break the belt line with a folded pouch.','M2_COLLECT'))
        elif 'M2_MERC' in f:add(('Set a diagonal strap over a squared jacket.','M2_MERC'))
    if len(details)<2:
        # Resistance can shape passive texture but never imply an active blast.
        for code,p in [('MR_COLD','Incise narrow facets on the lit side.'),
                       ('MR_FIRE','Build a scalloped heat-shield texture.'),
                       ('MR_ACID','Seal the outside with a continuous double ridge.'),
                       ('MR_ELEC','Step an angular seam along one side.'),
                       ('MR_STONE','Pack short squared facets along the base.'),
                       ('MR_DISINT','Interlock two ribs at the rim.'),
                       ('MR_POISON','Mark the center with two unequal enclosed spots.'),
                       ('MR_SLEEP','Nest a shallow inner arc inside the broad side.')]:
            if code in m['resists']:
                add((p,code));break
    for flag,p in _FLAGS:
        if len(details)>=3:break
        if flag in f and flag not in evidence:add((p,flag))
    if not details:
        if m['weight']>=1000:add(('Use a thick lower edge and a heavy inset plane.','body weight'))
        elif m['weight']==0:add(('Set a broken interior highlight against a solid rim.','zero corpse weight'))
        elif m['ac']<=0:add(('Use two sharply overlapping planes at the broad end.','base armor class'))
        else:add(('Place the largest light patch off center and notch the opposing edge.','family composition'))
    result.update(details=details,evidence=evidence,warnings=warnings)
    return result
