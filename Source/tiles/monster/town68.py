"""Revised figure drawing for the ten People families.

Reusable facial and tool stencils are the same physical scale as edition
6.2. Roles, garments and actions use the current figure's own skeleton.
A sheet address, ordinal, old note or previously assigned image is never
an input to the drawing. Portraits belong to their separate fixed sheets.
"""
import re
from functools import lru_cache
from . import brutes, folk, people
from .paws import Canvas, colors, rng, ANSI

# Complete words and deliberate compounds. In particular 'researcher'
# isn't an archer, 'secretary' isn't a spy and 'elbow' isn't a weapon.
@lru_cache(maxsize=8192)
def terms(n):
    return frozenset(re.findall(r'[a-z0-9]+',n))
def text(m):
    return '' if 'M5_JONADAB' in m['flags'] else m['name'].casefold()

@lru_cache(maxsize=512)
def _rx(p):
    return re.compile(r'(?<![a-z0-9])(?:'+p+r')(?![a-z0-9])')
def match(n,table):
    return next((k for k,pat in table if _rx(pat.pattern if hasattr(pat,'pattern') else pat).search(n)),None)
def item(gear,table):
    # Compound enum names split at underscores. Preserve real compounds
    # and remove false matches such as AXE inside WAXED.
    return match(' '.join(gear).replace('_',' '),table)

JOBS=(
 ('crossbowman','crossbow|crossbowman|arbalest|arbalester'),
 ('scribe','secretary|librarian|research scholar|lecturer|magistrate|philosopher|archivist|historian'),
 ('alchemist','researcher|chemist|biologist|toxmixer|firepoisoner|scientist'),
 ('guardian','guardian|warlord|palace guard'),('healer','nurse|doctor|physician|medic'),
 ('monastic','abbotess|monastic|monk'),('cleric','priestess|archpriestess|archpriest|acolyte|acolyth|psycleric'),
 ('engineer','haxor|haxzor|repairman|armorsmith|programmer|splatterhacker|technician'),
 ('seafarer','fisherman|sailor|ferryman'),('adventurer','multiplayer|player|adventurer'),
 ('student','preschooler|schoolgirl|schoolboy|student|superschool'),
 ('musician','musician|guitarist|bard'),('pugilist','kickboxing|boxer|wrestler'),
 ('miner','goldminer|miner|digger'),('spellblade','battle.?mage|nightblade|bladewitch|spellsword'),
 ('wizard','(?:fire|acid|ice|storm|time|chrono|learn|war|arch)?mage|illusionist|sorcerer|sorceress|sorceror|sorcie|psyker|wizard|enchanter|enchantress|spellcaster'),
 ('summoner','necromancer|conjurer'),('smith','blacksmith|locksmith|shadowsmith'),
 ('rogue','thief|thieving|robber|murderer|superthief|stealerator'),('constable','policeman|policewoman|patrolman|dogcatcher'),
 ('seafarer','sea captain'),('gambler','cartomancer|cardplay'),('gunner','gunner|shooter|rifleman|marksman|sharpshooter|grenadier|bazooker'),
 ('knight','semiknight|knight'),('machine','holographic|cyborg|robot|astronaut'),
 ('trooper','(?:power|storm|para)?trooper|shocksoldier|soldier|cadet|officer|infantry'),
 ('fighter','blademaster|combatant|swordsman'),('guard','guardsman|pitchguard|guarder|redguard|vanguard'),
 ('server','innkeeper|bartender'),('caretaker','undertaker'),('young','teenager'),
 ('shinobi','(?:cyber|bamm|homo|pseudo)?ninja'),('raider','barbarian|caveman|cavewoman'),
 ('noble','nobleman|noblewoman|fearlord|regent'),('vendor','marketeer|shopkeeper|shopwright'),
 ('woodsman','woodcutter|sharpwoodsman|lumberjacks?'),('witch','witchcraft|witch'),
 ('reveller','drunkard|drunken'),('dancer','dancer|dancing|ballerina'),('singer','treesinger'),
 ('attendant','storeclerk'),('outlaw','gangster'),('traveller','traveler'),
 ('explorer','archeologist|archaeologist|searcher'),('survivor','wanderer|wandering'),
 ('prisoner','prisoner'),('cultist','occultist'),('wraith','phantom|spirit|ghost'),
 ('performer','topmodel|actress|actor'),('athlete','baseballer|footballer'))
TOOLS=(('arbalest','crossbow|crossbowman'),('vial','researcher|chemist|potion|alchemist'),
       ('pike','halberd|pikeman|polearm'),('blade','sword|swordsman|blade|swordfighter'),
       ('fist','boxer|boxeress|kickboxer'),('net','dogcatcher'),('cards','card|cards|poker'),
       ('slate','switch|smartphone|tablet'),('lute','guitar|guitarist|lute'),('shears','hairdresser|barber'),
       ('flower','flower girl'),('staff','staff|quarterstaff'),('bomb','explosive|grenade|grenadier'),
       ('stick','cue|billiard'),('rifle','gun|rifle|sniper'),('pistol','pistol'),('wand','wand'),
       ('sling','sling|slingshooter'),('dossier','secretary|scribe|author'),('pick','miner|goldminer|digger'),
       ('axe','axe|axeman|axewoman|lumberjack|woodcutter|firefighter'),('spear','spear|spearman'),
       ('whip','whip'),('hammer','hammer|smith|blacksmith'),('lamp','brass lantern|lamp|searcher'),('bow','archer|bow|bowman'))
FX=(('HCD','fire|flame|fireball|hell|ember|infernal|flaming|firemage|burning|wrathfire'),
    ('ZWB','ice|frost|snow|icy|icemage|frozen|winter|cold|iceblock'),
    ('NHB','lightning|electric|storm|shock|shocking|thunder'),
    ('GHF','acid|toxic|poison|venom'),('ZBE','sea|water|wave|aquatic'),
    ('ITS','dark|shadow|death'),('NHX','sun|light|holy|divine'))
def role(m,n,f,att):
    if f&{'M2_WERE','M4_HUMANWERE'}:return 'were'
    if n=='packing human':return 'adventurer'
    job=match(n,JOBS) or match(n,people.ROLES)
    if job:return job
    if m['form']['shape']=='elf' or terms(n)&{'elf','elven','drow','hedrow'}:return 'forest'
    if 'president' in terms(n):return 'attendant'
    if 'M2_LORD' in f and 'M2_PRINCE' not in f:
        # The rank bit also covers formidable combatants and senior
        # professionals. It alone does not justify a jeweled crown.
        f=f-{'M2_LORD'}
    return people.archetype(m,'',f,att)

def palette(m):
    b,s,h,a=colors(m)
    return {'A':'RAQ','R':'RAQ','J':'JAX','E':'EAB','N':'NPN','S':'SAT','F':'FVG','Q':'QRN'}.get(b,b+s+h)
def trimcoat(c,x,y,hip,coat,b,s,h,trim):
    # Keep a continuous band of cloth and place a recognizable seam.
    if coat in ('mail','plate','lamellar'):
        c.stamp(x-2,y,'PZXZQ/.PZP./..Y..',b+s+h)
        c.line(x-1,y+1,x+1,y+1,'P');c.dot(x,y+1,'N')
    elif coat in ('apron','field','striped'):
        c.line(x-1,y,x+1,y,'O')
        c.dot(x+1,y+1,'P' if coat=='field' else s)
        c.dot(x-1,y+1,'N' if coat!='striped' else 'R')
    elif coat in ('cassock','robe','mantle'):
        c.path(h,x-2,y,x,y+1,x+2,y)
        c.dot(x,y+1,trim)
    else:
        c.line(x+1,y,x-1,hip-1,'K' if coat=='jerkin' else trim)
        c.dot(x,y+1,h)

# Foot spread, rear foot lift, shoulder lean, free hand elevation.
POSES=((-4,3,1,-1,0),(-2,4,2,-1,2),(-3,2,0,0,-1),(-1,2,0,1,2),
       (-4,1,0,0,1),(-2,3,0,-1,3),(-3,3,2,-1,-2),(-1,3,1,0,0))
def human(m,j,n,w):
    r=rng(m,j+7860);c=Canvas()
    f=set(m['flags']);att=[a[0] for a in m['attacks']]
    job=role(m,n,f,att)
    b,s,h=palette(m)
    if m['sound']=='MS_CAR' and 'thief' not in w and n:return people.cargo(r,n,c,b,s,h)
    if n.endswith(' clam'):return people.draw(m,j+8700)
    if job=='were':
        # Retain the species-specific ears, coils, antennae and tail details.
        return people.draw(dict(m,name=n),j+7041)
    hats,coat,tools=people.JOBS[job]
    hat=r.choice(hats);handless=bool(f&{'M1_NOLIMBS','M1_NOHANDS'})
    g=' '.join(m['gear']).lower().replace('_',' ')
    tool=match(n,TOOLS)
    if w&{'secretary','researcher'}:
        supplied=match(g,(('pistol','pistol|flintlock'),('tome','scr growth|spellbook')))
        if supplied:tool=supplied
    if not tool and job in ('wanderer','fighter','trooper','guard','adventurer','forest','specialist'):
        tool=match(g,(('arbalest','crossbow'),('pick','pick axe|mattock'),('rifle','rifle|shotgun|bazooka|musket'),('pistol','pistol'),('blade','sword|longsword|rapier'),('knife','dagger|knife'),('saber','saber|katana|scimitar'),('spear','spear|javelin'),('bow','bow|longbow|yumi'),('staff','quarterstaff'),('sling','sling'),('axe','axe')))
    if not tool:tool='ray' if job=='specialist' else r.choice(tools)
    if tool=='club':tool='mace'
    if tool=='free' and 'AT_WEAP' in att:tool=r.choice(('blade','knife','mace'))
    if 'M1_NOHEAD' in f:hat='headless'
    elif 'flayer' in w:hat='antenna'
    elif 'fedora' in g:hat='brim'
    if handless:tool='free'
    if 'plate mail' in g:coat='plate'
    if 'robe' in g:coat='robe'
    if n=='double image' or w&{'doppelganger','mimicker'}:coat='mantle'
    glow=match(n,FX) or people.charge('',' '.join(a[1] for a in m['attacks']))
    a=colors(m)[3];trim=a if len(m['design']['inks'])>1 else ('X' if b not in 'HX' else 'N')
    bones='M2_UNDEAD' in f;fiend='M2_DEMON' in f
    elf='M2_ELF' in f or bool(w&{'drow','hedrow','elf','elven'})
    u,v='OQ' if bones else 'CY' if fiend else 'GV' if job=='alien' else 'PR' if w&{'drow','hedrow'} else r.choice(('LK','OK','LJ','KJ'))
    hair='QRN' if bones or 'old' in w else 'NQZ' if w&{'hedrow','drow'} else r.choice(('JKX','KJC','ARO','JKO','KXL','RYQ','RXJ'))
    small=m['size']<2 or job=='young'
    big=m['size']>2 or coat in ('plate','lamellar')
    run=m['speed']>=17 or job in ('shinobi','athlete','dancer','rogue')
    crouch=job in ('gunner','rogue','archer') and r.randrange(2)
    left,right,lift,lean,raise_by=r.choice(POSES[:2] if run else POSES)
    fly='M1_FLY' in f
    coil=bool(f&{'M1_NOLIMBS','M1_SLITHY'})
    kick=not coil and ('AT_KICK' in att or job in ('pugilist','dancer')) and r.randrange(3)!=0
    ey=5+int(small and r.randrange(2)) if small or crouch else 4
    ey+=int(run and r.randrange(2))
    sh=ey+3
    hip=min(11,sh+2+int(not small))
    x=r.choice((8,9,10));mid=x+lean;neck=mid-lean
    floor=13 if fly or small else 14
    # Rear layer, anchored before the rear elbow. Packs have a roll on top.
    if fly:
        c.path(s,x,sh+2,13,sh-2,14,1,14,sh,11,sh+2)
        for j0 in range(3):
            c.line(x+1,sh+1+j0,14,2+2*j0,h if not j0 else b)
    elif tool in ('bow','arbalest'):
        c.stamp(11,sh-4,'.O.N/.Q.P/.KJ./KXJ/KJ./KJ./J..')
    elif job in ('traveller','explorer','adventurer','student','miner','survivor') or 'pack' in w:
        c.stamp(min(x+2,11),sh-2,'LOLK/KJKK/XKKJ/KHXJ/KXKJ/KJKJ/.JJ.')
    elif job in ('scientist','engineer','machine','alchemist'):
        c.stamp(min(x+2,11),sh-2,'..Q./PRP./PZBP/PQRP/PBPR/.QR.')
    elif coat in ('mantle','robe','cassock','plate') or elf or run:
        end=r.randrange(12,15);fall=hip+r.choice((-3,-2,-1,0,1))
        for i in range(r.randrange(2,5)):
            c.line(mid,sh+i,end-i%2,min(14,fall+i),(h,b,b,s)[i])
    # Rear knee begins under the belt line. Leading foot receives the light.
    if coil:
        tail=r.choice((2,3,13,14));k=8 if tail>8 else 7
        for dy,z in enumerate((h,b,s)):
            c.path(z,x,hip,k,hip+1+dy,tail,12+dy,tail,11+dy)
    else:
        for far,dx,dy in [(1,right,lift),(0,left,0)]:
            xx=min(14,max(2,x+dx));yy=floor-dy
            knee=x+dx//2;ky=max(hip+1,yy-2)
            if not far and kick:xx,yy,knee,ky=3,r.choice((9,10,11)),x-2,hip+1
            c.path(s,x+far,hip,knee+1,ky,xx+far,yy)
            c.path(b if not far else 'Q' if bones else s,x+far,hip,knee,ky-1,xx,yy-1)
            c.line(xx-1,yy,xx+1,yy,'J' if coat=='hide' else 'R')
            c.dot(xx-1,yy-1,'P' if big else h)
    if 'M1_NOLIMBS' not in f:
        wx=14 if x==10 else r.choice((12,13,14));wy=sh+1-raise_by
        c.path(s,mid+1,sh,mid+3,sh+2,wx,wy)
        c.path(b,mid+2,sh,mid+3,sh+1,wx,wy)
        if not handless:
            c.dot(wx,wy,u)
            if 'secretary' in w:
                c.stamp(min(12,wx-1),wy-1,'NOO/XKO/NOO')
            elif 'researcher' in w and tool!='vial':
                c.stamp(min(12,wx-1),wy-3,'.P./.O./ZBW/WBB/.W.')
            elif 'shield' in g or job in ('guard','guardian','knight'):
                c.stamp(min(wx-2,11),wy-1,'.PPP/PZXQ/PXXQ/.PQ./..Q.',b+s+h)
            elif job in ('wizard','summoner','witch') and tool!='tome':
                c.stamp(min(wx-1,12),wy-3,'.Z./ZYZ/.X.',glow)
    # Tapered bodice, draped overskirt and hem. Keep cloak and knees distinct.
    wide=2 if big or not small and r.randrange(2) else 1
    for y in range(sh,hip+1):
        xc=round(mid+(x-mid)*(y-sh)/(hip-sh));ww=max(1,wide-(y>sh+1))
        c.line(xc-ww,y,xc+ww,y,b);c.dot(xc-ww,y,h);c.dot(xc+ww,y,s)
    trimcoat(c,mid,sh,hip,coat,b,s,h,trim)
    if coat in ('robe','mantle','cassock','apron','rags') and not coil:
        skirt=min(floor,hip+2 if coat=='apron' else 13+int(not fly))
        lo=x-r.randint(2,4);hi=min(14,x+r.randint(2,4))
        for i in range(lo,hi+1):
            c.line(x,hip,i,skirt,b if i<x else s)
        c.line(x-1,hip,lo,skirt,h);c.line(x,hip,x-1,skirt,trim if coat=='cassock' else h)
        if coat=='apron':c.stamp(x-1,hip+1,'OON/QOP')
    c.line(x-1,hip,x+1,hip,'R');c.dot(x,hip,trim)
    if hat=='headless':
        c.stamp(mid-2,sh-2,'P...P/.QAQ.')
    else:
        people.face(c,r,neck,ey,hat,b+s+h,bones,fiend,elf,n,f,job,'D' if bones or fiend else 'A',u+v,hair)
    hx=r.choice((2,3,4));hy=min(12,max(6,sh+r.randrange(-1,4)))
    if tool in ('bow','pistol','rifle','arbalest','ray'):hx,hy=4,sh+1
    if tool in people.SMALL:hy=max(hy,people.SMALL[tool].count('/')+2)
    if 'M1_NOLIMBS' not in f:
        elbow=mid-2;level=sh+r.choice((1,2,3))
        c.path(s,mid-1,sh,elbow,level,hx,hy)
        c.path(b,mid-2,sh,elbow,level-1,hx,hy-1)
        c.dot(elbow,level-1,h)
        if not handless:
            people.implement(c,r,tool,hx,hy,' '.join(t for t in ('fire','ice') if t in w),glow,trim+s+h)
            c.dot(hx,hy,u)
    if ('doppelganger' in w or n=='double image') and 'M1_NOHEAD' not in f:
        # A second profile behind the face suggests a slipping disguise.
        c.stamp(11,ey-2,'.ZXX/ZXXY/XQXY/.XY./..Y.',('PQN' if 'metal' in w else b+s+h))
        if 'M1_NOEYES' not in f:c.dot(14,ey,'A')
    if 'wheelchair' in w:
        c.oval(8,9,6,6,'Q','A');c.oval(9,10,4,4,'R','P');c.oval(4,12,3,3,'Q','A')
    c.outline()
    posture=('tapered lower body' if coil else 'high kick' if kick else 'bent knees' if crouch else 'running stride' if run else 'spread stance' if right-left>5 else 'planted feet')
    face='open collar' if hat=='headless' else 'eyeless face' if 'M1_NOEYES' in f else {'crosscap':'cross on the cap','lamp':'helmet lamp','toque':'white toque','hood':'hood','knot':'hair knot','point':'pointed hat','plume':'plumed helm','board':'mortarboard','visor':'visor','crown':'crown','tricorn':'folded hat','antenna':'antennae'}.get(hat,'')
    prop={'arbalest':'crossbow','blade':'sword','pike':'polearm','rod':'spell rod','mic':'microphone','free':'','stick':'walking stick','ray':'emitter','dossier':'rolled document'}.get(tool,tool)
    label={'young':'youngster','forest':'forest scout','specialist':'beam specialist','machine':'automaton','monastic':'monk'}.get(job,job)
    if 'doppelganger' in w:label='doppelganger with a second profile'
    if n=='double image':label='twin silhouette'
    if 'searcher' in w:label='searcher'
    if 'secretary' in w:label='secretary with a document'
    if 'researcher' in w:label='researcher with a sample vial' if tool!='vial' else 'researcher'
    title=('undead ' if bones else 'infernal ' if fiend else '')+('elven ' if elf else '')+label
    details=[title,posture,face,{'field':'field jacket','hide':'fur mantle','wrap':'belted gi','sash':'diagonal sash','plate':'plate armor','mail':'chain mail','striped':'striped tunic'}.get(coat,coat),prop]
    return c.tile(),', '.join(x for x in details if x).capitalize()+'.'

# Only the explicitly listed compounds below can borrow a generic tool.
# Examples of harmful suffixes in the older sheets include 'stinker'
# (tinker), 'spike' (pike), 'burgundy' (gun) and 'magenta' (mage).
MINEKIT=(('sabre','PLATINUM SABER|SABER|KATANA'),('maul','MORNING STAR|FLAIL|MACE'),
         ('bow','YUMI|YA|ELVEN BOW'),('staff','QUARTERSTAFF'),('hammer','HAMMER|MALLET'))
MANUAL=(('hammer','armorsmith|hammermaster|hammerhead'),('pick','geology|minecarver|minecraft|stonebreaker'),
        ('spade','shovelhobbit'),('sling','powerslinger|silverslinger|slingerer|spellslinger'),
        ('spear','halberdier|pikeman|spear(?:bear|fighter|lord|snipe|stopper|throw|man)'),
        ('axe','axelass|berserker|woodfaller'),('sabre','blademaster|saberman|spellsword'),
        ('dirk','knife|knifold|ringthief|stabber|stabhappy|unknifold'),('dart','blowdart|pinner|randarter'),
        ('bell','beller|spellbeller'),('rifle','flinterkobold|flintobbit|laserer|pewer|pewsounder'),
        ('staff','crancaster|firemage|flamemage|grabbercaster|pastamancer|powerwizard|sorcerer|sorceror|spellmaster|spellswinger|staffer|uberwizard|windmage'),
        ('bottle','alchemist|alcoholic|winer'),('book','schoolgirl|scrolled'),('bow','arrowhailer|crossbowman'),
        ('maul','clubbelgoblin|macebimmer'),('sceptre','druid'),('lute','orc-hestra'),('whip','hellwhip|lashercaster|whiplady'))

def mine(m,j,n,w):
    p=folk.Person(dict(m,name=n),j+7051)
    if not p.nohands:
        tool=match(n,MANUAL) or match(n,folk.TOOL)
        gear=item(m['gear'],MINEKIT) or item(m['gear'],folk.ITEMS)
        if 'researcher' in w:tool=gear or 'bottle'
        if 'stinker' in w:tool='bottle'
        if w&{'spike','spiker','deathspike','painspike','spikeflier'}:tool=gear or 'dart'
        if tool or gear:p.tool=tool or gear
        elif folk.choose(n,folk.TOOL):
            raw=p.n;p.n=''
            p.tool=folk.vocation(p)
            p.n=raw
        p.hat=folk.headgear(p)
        p.robe=(p.royal or p.tool in ('staff','sceptre','book') or p.kind=='flayer') and not p.coil
    note=folk.odd(p)
    if note:
        p.c.outline()
        return p.c.tile(),note
    c,r,g,b,s,h=p.c,p.r,p.kind,p.b,p.s,p.h
    u,y,x,t=p.neck,p.y,p.x,p.hip
    tag=''
    # Quivers point away from the active wrist. A short ground clearance
    # above the belt keeps metallic tools separate from the boots.
    folk.rear(p)
    if not p.nohands and not p.wings and not p.pack:
        if p.tool in ('bow','crossbow'):
            c.stamp(11,max(1,y-4),'O.P./Q.O./KXK./XKJ./KJ./J..');tag='fletched quiver'
        elif g=='dwarf' and not p.robe:
            c.stamp(min(11,x+2),y-1,'XHK/KJJ/HXK/.J.');tag='ore pouch'
        elif g in ('gnome','halfling') and p.tool in ('sabre','rifle','hammer','wrench','pick'):
            c.stamp(min(11,x+2),y-1,'LKK/KXJ/JJJ/KHK/KJJ');tag='latched kit'
    folk.stride(p)
    folk.arm(p,False)
    folk.torso(p)
    if not p.bones:
        if g=='orc' or p.armored:
            c.stamp(u-2,y,'PQ.XP/.RRP./..H..',b+s+h)
            if g=='orc' and not p.wings and not p.armless:
                c.stamp(min(12,u+2),y-2,'..O/.QP/PRR')
                tag=tag or 'spiked shoulder'
        elif g=='kobold':
            c.stamp(x-1,t-2,'Z.X/.ZY/XXY',b+s+h)
            if not p.coil and not p.headless and not p.wings:
                c.path(h,x+2,t-2,12,t-2,14,t-4)
                c.path(s,x+2,t-1,12,t-1,14,t-3)
                tag=tag or 'swept scales'
        elif g in ('dwarf','gnome','halfling','traveller','goblin'):
            c.line(u+1,y,x-1,t-1,'K' if b!='K' else 'J')
            c.dot(x,t-1,'H');c.dot(x+1,t-1,'J')
            if g=='goblin' and not p.coil:
                c.stamp(x+1,t,'XKX/.K./.J.',b+s+h)
                tag=tag or 'dagged sash'
        elif g=='flayer' and not p.coil:
            c.path(p.fx,x+1,t-1,x+3,12,x+2,13)
            c.path(p.fy,x,t-1,x+2,12,x+1,13)
            tag=tag or 'split stole'
    folk.arm(p,True)
    folk.face(p)
    if g in ('orc','goblin','gnoll') and not p.headless and not p.bones and not p.tiny:
        c.dot(p.head-2,p.chin-1,'O')
        if g=='orc':c.dot(p.head+1,p.chin-1,'N')
    folk.weapon(p)
    if 'stinker' in w and p.tool=='bottle':
        x,yy=p.left
        c.path('V',x,max(1,yy-5),x+1,max(1,yy-6),x,max(1,yy-7))
        tag='curl of vapour'
    pose='Coiled' if p.coil else p.pose.capitalize()
    parts=[pose+' '+g]
    if p.headless:parts.append('open collar with an energy plume')
    elif p.hat not in ('bald','alien','machine','sentai','pixie','doll','flayer'):
        parts.append({'point':'pointed cap','tall':'tall cap','high':'high cap','curl':'crooked cap','rivet':'riveted helm','hermit':'folded brim','lily':'lily pad','lamp':'helmet lamp','crest':'crested helm','tassel':'tasseled cap','sailor':'naval cap','band':'headband'}.get(p.hat,p.hat))
    if p.tool and not p.nohands:parts.append({'spark':'spell light','fist':'guarded fist','claw':'hooked claw'}.get(p.tool,p.tool))
    if tag:parts.append(tag)
    if p.shield and not p.nohands:parts.append('shield')
    elif p.pack:parts.append('pack')
    if p.blind and not p.headless:parts.append('no visible eyes')
    c.outline()
    return c.tile(),', '.join(parts)+'.'

HEAVY=(('flask','chemist|chemistry|alchemist'),('claw','grabmastogre|punching|hugger'),
       ('bolt','electric|magician'),('rifle','gunner|gunwierdo|laserhorde|lasersmash|shotgun|shottytroll'),
       ('bow','bowman|bowwierdo|crossbowwierdo'),('spear','spearlord|spearman'),
       ('club','clubbelogre'),('wand','archmage|priestess|spellwarp|staffer|sachem'),
       ('bag','chipseller|thiever|thieving'),('axe','berserker|battleaxe'))
ELEMENT_WORDS=('fire flame lava volcanic burning inferno hot hell magma wrathfire',
               'ice frost cold cool snow hail blizzard freezing icy iceblock',
               'shock lightning thunder storm electric shocking electrical',
               'noxious acid poison toxic atomic nuclear plague radioactive sick',
               'aqua water sea bay river wave swim bubble splash drown flood',
               'mist fog dust smoke cloud air steam spirit spectral nebulous',
               'night shadow death dark nether oblivion dread chaos',
               'tree wood leaf forest swamp timber grass',
               'stone petro rock granite flint earth steel mountain metal')
def element(w,dam):
    return (next((v for v,n in zip(brutes.ELEMENTS,ELEMENT_WORDS) if w.intersection(n.split())),None)
            or next((v for v in brutes.ELEMENTS if dam.intersection(v[1].split())),None))

class Heavy(brutes.Plate):
    def choose_tool(self):
        if self.flags&{'M1_NOLIMBS','M1_NOHANDS'}:return None
        if self.n=='atlas':return 'world'
        if {'M1_TUNNEL','M1_NEEDPICK'}<=self.flags:return 'pick'
        g=item(self.m['gear'],(('bow','YUMI|YA|CROSSBOW'),('blade','SABER|KATANA'),('spear','NANO POLE|POLEARM'),('rifle','FLINTLOCK|SHOTGUN'))) or item(self.m['gear'],brutes.GEAR)
        tool=match(self.n,HEAVY) or match(self.n,brutes.TOOLS) or g
        if tool:return tool
        if 'ballerina' in terms(self.n):return 'fist'
        if self.role=='person' and 'girl' in terms(self.n):return 'blade' if 'AT_WEAP' in self.a else 'fist'
        if 'huge' in terms(self.n) and self.role=='ogre':return 'club' if 'AT_WEAP' in self.a else 'fist'
        old_name=self.n;old_gear=self.gear
        self.n=self.gear=''
        key=super().choose_tool()
        self.n=old_name;self.gear=old_gear
        return key
    def legs(self,x,y):
        if 'ballerina' in terms(self.n) and not self.flags&{'M1_NOLIMBS','M1_SLITHY'}:
            c=self.c
            c.line(x+1,y-1,x+1,14,self.b)
            c.line(x+2,y,x+2,14,self.s)
            c.dot(x+1,14,'O')
            c.path(self.b,x,y-1,x-3,11,x-6,9)
            c.path(self.h,x-1,y-1,x-3,10,x-6,8)
            c.dot(x-6,8,'O')
            self.notes.append('One leg held above a pointed foot')
        else:super().legs(x,y)
    def coat(self,x,y):
        super().coat(x,y)
        c=self.c;u=self.flags;w=terms(self.n);r=self.r
        t=self.role
        b,s,h=self.b,self.s,self.h
        if self.dead:return
        if t=='troll':
            # Contour spines are set behind the hunched neck.
            a=min(11,x+3)
            if not self.fly:
                c.stamp(a,y-3,r.choice(('..Z./.X../ZX.Z/YXYX','...Z/.ZX./.XX./ZYXY','..Z./..X./.X../XXZX')),b+s+h)
                self.notes.append('Ridge along the hump')
            c.path(h,x+2,y+2,x+1,y+3,x+2,y+4)
        elif t=='ogre':
            c.path(h,x-2,y+2,x-1,y+3,x+1,y+3)
            c.stamp(x-1,y+4,'XHX/RJR');c.dot(x+2,y+4,'K')
            if self.armored:c.line(x+1,y+2,x+3,y+3,'Q')
            else:c.stamp(x+2,y+2,'KO./.OK')
            self.notes.append('Square brass buckle')
        elif t=='giant':
            c.stamp(x-1,y+1,'LJ./.JK/..K');c.dot(x,y+2,'X')
            if self.armored or self.size>=4:
                c.stamp(x+2,y-1,r.choice(('.PQ./PQRR/.QQR','P..O/XPPQ/PRR.', 'O.O./.PQ./PPRR')),b+s+h)
                self.notes.append('Raised shoulder plate')
            elif 'M2_ROCKTHROW' in u:
                c.stamp(x+2,y+1,'QPO/.QR/RR.');self.notes.append('Stone clasp')
        elif t=='kop':
            rank=2 if w&{'kaptain','lieutenant','kchief','kommissioner'} else 1
            for k in range(rank):
                c.path('X',x+1,y+1+k*2,x+2,y+2+k*2,x+3,y+1+k*2)
            c.stamp(x-2,y+2,'XX/HX')
            self.notes.append('Gold chevron trim')
        elif t=='tech':
            c.stamp(x-2,y+3,'PRKXP/JRRJJ/.Q.P.')
            if not self.fly:
                c.stamp(min(12,x+3),y-2,'P../.P./RQR/BNO/PRR')
                self.notes.append('Side gauge and tool loops')
        else:
            c.path(h,x+2,y+1,x,y+2,x-1,y+3)
            c.dot(x,y+2,'X')
    def face(self,x,y):
        super().face(x,y)
        if 'M1_NOHEAD' in self.flags or self.multi>1 or self.bull or self.dead:return
        if self.role=='troll':
            self.c.path(self.h,x-2,y-1,x-4,y,x-3,y+1)
        elif self.role=='ogre':
            self.c.dot(x-2,y+1,'O');self.c.dot(x+1,y+1,'O')
        elif self.role=='tech' and 'M1_NOEYES' not in self.flags and 'Goggles' in self.notes:
            self.c.stamp(x-2,y-2,'ZPAPZ')
    def draw_body(self):
        self.elem=element(terms(self.n),self.dam)
        if self.elem is None and 'AD_ICEB' in self.dam:self.elem=brutes.ELEMENTS[1]
        self.tone=self.elem[2] if self.elem else self.b+self.h
        super().draw_body()

def draw(m,j):
    n=text(m);w=terms(n);family=m['family']
    if family=='human':return human(m,j,n,w)
    if family in ('humanoid','kobold','gnome','orc'):return mine(m,j,n,w)
    if family not in ('giant','kop','troll','quantmech','ogre'):raise ValueError(family)
    q=Heavy(m,j+7401)
    if not q.oddity():q.draw_body()
    return q.finish()

REGAL={'king','queen','deepking','duke','regent','emperor','monarch','crown','crowned','prince','princess','pharaoh','overlord','ruler','chief','kchief','chieftain','chieftan','warchief','matron','noble','lord','royal','duchess','baron','empress','countess','sultan','majesty','fearlord','nobleman','noblewoman'}
def penalty(m,p,note):
    """Visible contradictions and legibility costs, independent of edition."""
    n=text(m);w=terms(n);f=set(m['flags']);a=terms(note.lower());family=m['family']
    err=0
    if ('crown' in a or 'circlet' in a and 'gold' in a or 'gold points' in note.lower()) and not ('M2_PRINCE' in f or w&REGAL or 'master of' in n):
        err+=55
    if 'M1_NOHEAD' in f and a&{'helmet','crown','circlet','goggles','visor','hat','plume'} and 'collar' not in a:err+=55
    if f&{'M1_NOHANDS','M1_NOLIMBS'} and a&{'dirk','crossbow','sabre','saber','axe','spear','fist','staff','sword','sceptre','dagger','wrench','rifle','mace','pistol','shield'} and not ('badge' in a or 'hull' in a):err+=55
    if f&{'M1_NOLIMBS','M1_SLITHY'} and a&{'kicking','kick','boots','kneeling','marching','feet'}:err+=45
    if w&{'researcher','searcher'} and a&{'archer','bow'} and not w&{'archer','bow'}:err+=69
    if 'stinker' in w and 'wrench'in a:err+=62
    if 'burgundy' in w and 'rifle'in a and not w&{'gun','rifle'}:err+=70
    if 'magenta' in w and 'staff' in a and not w&{'staff','mage'}:err+=70
    if 'doppelganger' in w and 'outlaw' in a:err+=67
    if 'secretary' in w and 'agent' in a:err+=67
    if 'image' in w and 'wizard' in a:err+=55
    if 'president' in w and 'villager' in a:err+=50
    if w&{'spike','spiker','deathspike','painspike','spikeflier'} and 'spear' in a:err+=53
    if 'ballerina' in w and 'boulder' in a:err+=61
    if family=='ogre' and 'huge' in w and 'hooked fingertips' in note.lower() and not w&{'grab','hug','claw'}:err+=54
    if 'elbow' in w and 'bow' in a and not (w&{'bow','archer'} or item(m['gear'],(('bow','YUMI|YA|BOW|ARROW'),))):err+=65
    if 'rime' in a and not w.intersection(ELEMENT_WORDS[1].split()) and not any(q[1] in ('AD_COLD','AD_FRZE','AD_ICEB') for q in m['attacks']):err+=60
    if 'M5_JONADAB' in f and 'elven' in a and 'M2_ELF' not in f:err+=55
    # A readable figure needs both material and an internal light source.
    # Black and white silhouettes remain possible on the slate background.
    ink=256-p.count('M')
    if ink-p.count('A')<27:err+=7
    if p.count('A')*2>ink:err+=4
    if len(set(p))<5:err+=2
    if not a.intersection({'globe','wagon','car','vehicle','sephirah','shell','sphere','clock','valves','generator','hull'}):
        if 'M1_NOHEAD' not in f and p[:80].count('M')>74:err+=4
        if not f&{'M1_FLY','M1_NOLIMBS','M1_SLITHY'} and p[192:].count('M')>59:err+=4
    return min(100,err)
