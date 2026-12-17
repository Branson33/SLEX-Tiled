"""The @ family. A small articulated figure, facing left into the action.
Visible job symbols occupy the hand or the crown. Equipment from the source
is a design cue and does not signal a particular roll in the inventory.
The two feet and hands can change anchors without changing the profession.
"""
import re
from .paws import Canvas, colors, rng, ANSI

# Role, head silhouettes, tailoring, visible tools. Specific jobs precede
# broader descriptions so that a literal miner has a pick, even if he can cast.
JOBS={}
def job(group,heads,coat,tools):
    JOBS[group]=heads.split(),coat,tools.split()
job('archer','feather hood band','jerkin','bow')
job('crossbowman','kettle visor hood','mail','arbalest')
job('gunner','beret helm patrol','field','rifle')
job('trooper','visor helm kettle beret','field','blade spear rifle')
job('guard','helm kettle plume','mail','spear pike blade')
job('knight','plume visor great','plate','blade lance')
job('rider','feather great helm','plate','lance')
job('samurai','kabuto knot','lamellar','saber')
job('raider','horn band wild','hide','axe mace')
job('fighter','helm band wild kettle','mail','blade club axe')
job('pugilist','knot band crop','wrap','fist')
job('shinobi','cowl band','sash','saber knife star')
job('rogue','hood cowl scarf','sash','knife purse')
job('constable','patrol','field','baton cuffs')
job('agent','brim crop beret','field','pistol dossier')
job('pirate','tricorn scarf','sash','saber pistol')
job('seafarer','patrol tricorn scarf','striped','hook oar')
job('outlaw','brim band','jerkin','pistol knife')
job('prisoner','crop bald','striped','chain')
job('wizard','point hood circlet','robe','wand rod tome')
job('witch','point','robe','broom rod')
job('druid','horn feather hood','hide','branch')
job('cleric','mitre cowl bald','cassock','crook cross tome')
job('cultist','cowl hood','robe','candle knife rod')
job('monastic','bald band knot','cassock','staff fist')
job('noble','crown circlet','mantle','sceptre fan')
job('scribe','board glasses bun','robe','tome dossier')
job('student','braid board crop tail','tunic','tome')
job('healer','crosscap','apron','vial bag')
job('alchemist','glasses wild bald','apron','vial')
job('engineer','goggles glasses','field','wrench slate')
job('machine','visor dome','plate','ray wrench')
job('alien','antenna dome','plate','ray')
job('miner','lamp','field','pick')
job('smith','band bald crop','apron','hammer')
job('woodsman','feather brim band','hide','axe')
job('gardener','brim scarf','apron','spade fork')
job('caretaker','scarf bun','apron','broom')
job('cook','toque','apron','pan')
job('server','tail bun scarf','apron','mug tray')
job('reveller','wild brim scarf','tunic','mug')
job('vendor','turban brim scarf','jerkin','purse bag')
job('gambler','brim crop tail','jerkin','cards')
job('attendant','bun crop knot','tunic','dossier')
job('traveller','brim scarf feather','jerkin','stick torch')
job('explorer','brim','field','whip pick')
job('adventurer','feather band hood kettle','jerkin','blade torch staff')
job('survivor','wild scarf hood','hide','stick torch')
job('musician','feather beret wild','sash','lute')
job('singer','tail braid wild','tunic','mic')
job('dancer','tail braid bun feather','sash','fan ribbon')
job('athlete','band helm','striped','ball')
job('were','wild hood band','hide','claw')
job('forest','feather braid circlet','jerkin','saber wand bow')
job('villager','crop tail scarf wild bun brim','tunic','free basket stick')
job('young','crop tail braid scarf','tunic','free ball flower')
job('performer','braid tail bun wild','sash','fan flower')
job('specialist','crop tail band wild scarf','jerkin','free')
job('wanderer','hood scarf bun crop brim braid tail wild','tunic','free stick')
job('spellblade','circlet cowl visor','mantle','blade rod')
job('guardian','plume great helm','plate','pike mace')
job('beast','wild horn','hide','claw')
job('summoner','hood point','robe','orb tome')
job('wraith','hood cowl','rags','claw flame')
# Match tokens before decoration. Generated descriptions use phase, flags,
# sounds and attacks, without mining arbitrary words for an occupation.
ROLES=tuple((k,re.compile(e)) for k,e in (
 ('healer',r'nurse|healer|doctor|medic|physician|surgeon|dentist|midwife'),
 ('archer',r'archer|bowman|longbow|\branger|huntsman|hunter'),
 ('rider',r'\blanc[eir]|joust|caval|horseman|horsewoman|jockey|mounted'),
 ('samurai',r'samurai|ronin|shogun|daimyo|katana'),
 ('shinobi',r'nin[jz]|shinobi|kunoichi'),
 ('pugilist',r'boxer|pugilist|kung|karate|martial|wrestl|kickbox|brawler'),
 ('raider',r'barb|berserk|viking|norse|cavem|cavew|paleolith|vandal|marauder'),
 ('gunner',r'sniper|marksman|gunner|gunman|bazook|shoot|bulletator|rifle|commando|marine'),
 ('knight',r'knight|paladin|chevalier|templar|crusader|valkyrie|champion'),
 ('constable',r'police|constable|cop\b|sheriff|detective|arrest'),
 ('agent',r'\bagent|\bspy\b|f\.b\.i|service|secret|bureau|investigator'),
 ('guard',r'guard|watch(?:man|er| leader| captain| woman)|phalanx|sentry|sentinel|sentinal|hoplite'),
 ('trooper',r'soldier|troop|merc(?:enary|enaries|\b)|lieutenant|major|army|corporal|sergeant|recruit|enclave (?:troop|officer|private|lookout|sergeant|recruit)|general\b|veteran|brigade|colonel'),
 ('druid',r'druid|shaman|totem|naturalist|tree (?:man|keeper)|green wizard'),
 ('witch',r'\bwitch|crone|hag\b'),
 ('summoner',r'summon|diablist|demonologist|necromanc|conjur'),
 ('cleric',r'priest|friar|vicar|pope|pontiff|acolyt|preacher|cleric|clergy|pastor|bishop|saint\b|chaplain|pilgrim|rabbi'),
 ('cultist',r'cultist|occult|zealot|fanatic|heretic|sacrif|ritual|coven|acolyte|warlock'),
 ('monastic',r'monk|abbot|yogi|meditat|swami|monastic|\bnun\b'),
 ('spellblade',r'battle.?mage|spacewars|jedi|sith|pada?wan|spellblade|magic warrior'),
 ('wizard',r'\bmage|wizard|spell|witcher|sorc|caster|mag[ie]|psychic|telepath|imager|illusion|elementalist|apprentice|psyk|empath|thaumaturg|enchant'),
 ('alchemist',r'scientist|biolog|alchemy|alchemist|chemist|tox|fluidator|experiment|poisoner|potion|research'),
 ('engineer',r'engineer|machinist|repair|mechanic|geek|hacker|hax|programmer|software|coder|cracker|technician|comput|plumber|mechanist|physicist'),
 ('machine',r'cyborg|zyborg|robot|android|dr[o]id|mech[a ]|\bbot\b|astronaut|holograph|automaton'),
 ('alien',r'alien|martian|extraterrestrial|flayer|xen[o]morph'),
 ('miner',r'miner|mining|digger|prospect|quarry'),
 ('smith',r'smith|mas[o]n|carpenter|builder|armorer|workman'),
 ('woodsman',r'lumber|woodcut|axeman|axewoman|woodsman|axe warrior'),
 ('gardener',r'garden|farmer|peasant|harvest|grass mower|rancher|landscap'),
 ('caretaker',r'janitor|mop\b|sweep|maid\b|cleaner|caretaker|servant'),
 ('cook',r'chef|cook|baker|butcher'),
 ('server',r'bartend|barman|barwoman|barmaid|innkeep|waiter|waitress|tavern|brewer|hostess'),
 ('reveller',r'drunk|booze|alcohol|reveller|\blush\b|wine'),
 ('vendor',r'trader|dealer|sell|shop|merchant|peddler|market|vendor|banker|broker|millionaire|usurer|auctioneer'),
 ('gambler',r'card|gambl|casino|poker|dice|croupier'),
 ('student',r'student|school|graduate|pupil|undergrad'),
 ('scribe',r'scholar|teacher|professor|principal|philosoph|historian|scribe|librar|author|writer|lectur|sage|mathematic|academic'),
 ('prisoner',r'prison|convict|inmate|fugitive|captive'),
 ('pirate',r'pirate|vampirate|buccan|corsair|privateer|swashbuckl'),
 ('seafarer',r'sailor|ship|navy|captain|seafar|fisher|seaman'),
 ('outlaw',r'outlaw|biker|thug|cowboy|cowgirl|gang|mobster|mafia|bandit'),
 ('rogue',r'thie|sneak|rogue|crook|cutpurse|pickpocket|burglar|assassin|murder|criminal|filch|bandito|st[e]aler|robber|brigand|mugger|scoundrel'),
 ('musician',r'bard|guitar|music|lute|fiddler|minstrel|troubadour'),
 ('singer',r'sing(?:er|ing)|idol|vocalist|rapper'),
 ('dancer',r'danc|gymnast|acrobat|geisha|artiste|ballet'),
 ('athlete',r'athlet|\bsport|football|baseball|soccer|quarterback|basketball|goalie|cheerleader'),
 ('explorer',r'arch[ae]+olog|explorer|treasure hunter'),
 ('traveller',r'travel|tourist|hiker|camper|traveller|porter|backpack'),
 ('survivor',r'survivor|hobo|bum\b|homeless|beggar|wander|hermit|refugee|outcast|leper|wretch'),
 ('attendant',r'messenger|courier|errand|butler|attendant|postman|mail|clerk|employee|secretary'),
 ('noble',r'noble|lord|prince|princess|royal|\bking\b|queen|emperor|empress|duke|duchess|countess|sultan|majesty|baron|monarch'),
 ('guardian',r'guardian|gaardien|protector|enforcer|warlord|overseer|commander|battlemaster'),
 ('fighter',r'fighter|warrior|sword|combat|gladiator|slayer|battler|armsman|axer|duelist|blade|smasher'),
 ('adventurer',r'adventur|player|beginner|newbie|noob|trainee|hero'),
 ('young',r'little (?:boy|girl)|\bkid\b|child|juvenile|\bbaby\b|youngster|\bteen'),
 ('performer',r'perform|model|fashion|prostit|courtesan|escort|harlo[t]|actress|actor|glamour|hussy|showgirl|fancy|entertain'),
 ('villager',r'villag|inhabitant|shopper|commoner|citizen|gentleman|town|resident|local|regular human|civilian|street'),
 ('beast',r'beast|wolfman|catgirl|cat lady|feral|bearman|fox girl'),
 ('wraith',r'ghost|spectr|shade|zombie|spirit|skeleton|phantom|ghoul|wraith')
))
# First match denotes one readable carried object in a single cell.
KIT=(
 ('arbalest','crossbow'),('bow','bow|yumi'),('pick','pick_axe|mattock'),
 ('saber','katana|wakizashi|scimitar|saber'),('lance','lance'),
 ('pike','voulge|glaive|polearm|halberd'),('axe','axe'),('spade','shovel'),
 ('spear','javelin|spear|trident'),('blade','sword|rapier'),
 ('mace','mace|morning_star|flail|hammer'),('staff','quarterstaff'),
 ('rifle','rifle|submachine|kalash|assault|shotgun|musket|bazooka'),
 ('pistol','pistol|flintlock|revolver'),('knife','knife|dagger|stiletto$'),
 ('whip','bullwhip|rubber_hose'),('fist','brass_knuckles'),('sling','sling'),
 ('torch','lantern|torch'),('vial','pot_'),('tome','spellbook|scr_'),('wand','wan_'))
def archetype(m,n,f,attacks):
    if 'M2_WERE' in f or 'M4_HUMANWERE' in f:return 'were'
    if 'M5_JONADAB' not in f:
        if n=='packing human':return 'adventurer'
        if 'cartomancer' in n:return 'gambler'
        if 'football' in n:return 'athlete'
        if 'dogcatcher' in n:return 'constable'
        if 'grenad' in n:return 'gunner'
        if 'astronaut' in n:return 'machine'
        if re.search(r'agent of|double agent|special agent',n):return 'agent'
        if re.search(r'f[iy]re mage|\bmage\b|electric mage|poison mage|acid mage',n):return 'wizard'
        for name,rx in ROLES:
            if rx.search(n):return name
    if 'M2_ELF' in f or re.search(r'\belf\b|elven|drow',n):return 'forest'
    if 'M2_PRINCE' in f or 'M2_LORD' in f:return 'noble'
    if 'M2_MERC' in f:return 'trooper'
    k={'MS_NURSE':'healer','MS_SELL':'vendor','MS_CASINO':'gambler','MS_ARREST':'constable',
       'MS_GUARDIAN':'guardian','MS_SING':'singer','MS_ENCLAVE':'trooper',
       'MS_REPAIR':'engineer','MS_HCALIEN':'alien','MS_WHORE':'performer','MS_COMBAT':'fighter'}.get(m['sound'])
    if k:return k
    if 'AT_MAGC' in attacks:return 'wizard'
    if 'AT_BEAM' in attacks:return 'specialist'
    if 'AT_WEAP' in attacks and ('M2_STRONG' in f and attacks.count('AT_WEAP')>1):return 'fighter'
    if 'M2_UNDEAD' in f:return 'wraith'
    if 'AT_CLAW' in attacks and 'AT_WEAP' not in attacks:return 'beast'
    return 'wanderer'

def charge(n,att):
    for words,dmg,pal in (
        ('poison|acid|venom','DRST|ACID|DRCO','GHF'),('ice\\b|cold|frost|snow|winter','COLD','ZWB'),
        ('fire|flame|hell|ember|pyro','FIRE','HCD'),('lightning|shock|electr','ELEC','NHB'),
        ('blood|vamp|drain','DRLI','UDY'),('dark|shadow|death','DARK|DRIN','ITS'),
        ('water|sea |aquatic','WATR','ZBE'),('holy|light |sun |divine','BLND|LITE','NHX')):
        if re.search(words,n) or re.search('AD_('+dmg+')',att):return pal
    return 'NWT'

# Five columns of face with headgear allowed to extend beyond the temple.
# Pattern bottom meets the forehead. X, Y, Z are local, shadow, highlight.
HATS={
 'plume':'.DDC../..DX../.ZXPY./ZXXPPY',
 'visor':'.ZPPY/ZPXXP/PPPPR',
 'great':'..Z../.PPPY/ZPPPY/XPXPX',
 'helm':'.ZPP./ZXXPP/PPPPR',
 'kettle':'..ZXPP./.ZPXXXP/ZPPPPPP',
 'kabuto':'X..H..X/.KZXXK./..XHX../.XXPXX.',
 'board':'..XXX../XXXXXXY/.YYY..X',
 'mitre':'..H../.NXN./NNHNO/XXXXX',
 'crosscap':'.NDN./NDDDN/NNDNO',
 'toque':'.NN.NN/NNNNNO/.NNNO./.NNNO.',
 'horn':'O.....O/K..Z..K/.KXXXK./.ZXXXY.',
 'crown':'H..H..H/.HXHXH./.XODXX.',
 'circlet':'HXDXH',
 'band':'ZXXXY',
 'goggles':'XXXXY/ZNAZN',
 'antenna':'B....B/.V..V./.XXXY.',
 'patrol':'.XXXXY/.ZXHXY/AAAA..',
 'brim':'..ZXXY./..YYYY./ZXXXXXYY',
 'scarf':'.ZXX./XXXYX/XXXXX',
 'tricorn':'...XX.../X.XXXX.X/.XXXXXY./..XOHX..',
 'feather':'.....O/..Z.XH/.ZXHX./XXXYY.',
 'beret':'..ZXYY/XXHHXY',
 'point':'...XX.../..ZXXY../.XXXXY../ZXXXXXYY',
 'hood':'.ZXX./ZXXXY/XX..Y',
 'cowl':'..XXY./.ZXXYY/XXXXYY',
 'lamp':'.ZXXY./HHXXXY/HXXXXY',
 'turban':'.ZXHXY/ZXZZXX/XXXXXY',
 'dome':'.NNZ./NZBBP/PBBBP',
}
def face(c,r,x,y,hat,outfit,dead,demon,elf,n,f,jobkey,eye,skin,hair):
    b,s,h=outfit
    u,v=skin
    # A short fringe visible under the hat. The cheek facing left catches light.
    c.box(x-2,y-1,5,3,u)
    c.line(x+2,y-1,x+2,y+1,v)
    c.box(x-1,y+2,3,1,v)
    c.dot(x-1,y+2,u)
    if 'M1_NOEYES' not in f:
        c.dot(x-2,y,eye);c.dot(x+1,y,eye)
        if u in 'PK':c.dot(x,y,'O')
    if dead:
        c.box(x-1,y+1,2,1,'R')
        c.dot(x,y+2,'A')
    if elf:
        c.path(v,x+2,y+1,x+4,y-1)
        c.dot(x+3,y,u)
    if demon:
        c.line(x-2,y-1,x-3,y-3,'K')
        c.line(x+2,y-1,x+3,y-3,'O')
    if jobkey in ('were','beast'):
        if re.search('wolf|jackal|panther|cat|rabbit|fox|tiger|rat|dog|bat|bear',n):
            c.stamp(x-2,y-3,'X...X/XZ.ZX/XXXXX',b+s+h)
            hat='band'
        if 'snake' in n or 'eel' in n:c.path('G',x-1,y+2,x-3,y+3,x-4,y+2)
        if any(t in n for t in ('ant','spider','bee','bug')):
            c.path(h,x+1,y-1,x+3,y-3,x+4,y-3)
            c.path(s,x-1,y-1,x-3,y-3,x-4,y-3)
    if hat not in ('bald','dome','visor','great','cowl'):
        c.stamp(x-2,y-2,'.ZXX./ZXXYY/....Y',hair)
    if hat in HATS:
        pat=HATS[hat]
        w=max(map(len,pat.split('/')))
        if hat=='point' and r.random()<.4:pat='..X...../..XXY.../.ZXXXY../XXXXXXYY'
        c.stamp(x-w//2,max(0,y-1-pat.count('/')),pat,b+s+h)
    if hat in ('visor','great','dome'):
        if 'M1_NOEYES' not in f:c.line(x-2,y,x+1,y,'A' if hat!='dome' else 'E')
        if hat=='great':c.stamp(x-2,y+1,'QPQPQ/.PQP.')
        if hat=='dome':c.stamp(x-2,y+1,'BZBBP/.PPP.')
        if hat=='visor':c.stamp(x-2,y+1,'.PPP./.RPR.')
    elif hat in ('cowl','hood') or jobkey=='shinobi':
        c.line(x+2,y-1,x+2,y+2,s)
        c.line(x-2,y-1,x-2,y+1,b)
        if hat=='cowl' or jobkey=='shinobi':
            c.stamp(x-2,y+1,'ZXXXY/.YXY.',b+s+h)
            if 'M1_NOEYES' not in f:c.line(x-1,y,x+1,y,'A');c.dot(x-1,y,'H')
    elif hat=='tail':
        c.oval(x+2,y-3,r.choice([2,3]),3,hair[0])
        c.path(hair[1],x+3,y-2,x+4,y,x+r.choice((3,5)),y+r.choice((1,2)))
        c.dot(x+2,y-1,h)
    elif hat=='knot' or hat=='bun':
        c.oval(x+r.choice((-1,0,1)),y-3,3,2,hair[0]);c.dot(x,y-2,h)
    elif hat=='braid':
        for i in range(r.randrange(4,7)):c.box(x+2+i%2,y-1+i,2,1,hair[i%2])
    elif hat=='wild':
        for dx in (-2,0,2):c.line(x+dx,y-1,x+dx+r.choice((-1,0,1)),y-r.choice((2,3)),hair[0])
    elif hat=='glasses' and 'M1_NOEYES' not in f:c.stamp(x-2,y,'ZPAPZ')
    elif hat=='scarf':
        c.path(b,x+2,y-1,x+3,y-1,x+4,y+r.choice((-2,0)),x+5,y-1)
    elif hat=='bald':
        c.box(x-1,y-2,3,1,u);c.dot(x-1,y-2,'O')
    if jobkey=='wraith' and 'M1_NOEYES' not in f:c.line(x-2,y,x+1,y,'A');c.dot(x-1,y,eye)
    if re.search(r'beard|elderly|\bold\b|elder |grandfather',n) and not dead:
        c.stamp(x-2,y+1,'O..O./.OQQ./..O..')
    if 'flayer' in n:
        for dx in (-2,0,2):c.path(b,x+dx,y+1,x+dx,y+2,x+dx-1,y+3)

# Compact badges and hand items sit around the off-hand action point.
SMALL={
 'net':'..OOO./.O.P.O/.O.P.O/.OPPP./..J.../..J...',
 'bomb':'...D/..K./.RRR/NRAR/.RRR',
 'shears':'Z..Z/.PP./.XR./K..K',
 'fist':'RXX/ZXX/.YY','flower':'.U./UHU/.G./.F.',
 'bag':'.AA./JXXK/KHHK/JJJJ','purse':'.J./.X./HXK/KXJ',
 'vial':'.O./.N./ZBZ/WBZ/.V.',
 'basket':'..JJ./.J..J/XXXXX/KHKHK/.JJJ.',
 'dossier':'OON/.JN/OOO','cards':'NO.N/NDNN/ONAN/.OO.',
 'tome':'YOOX/YNNX/YQOX/YNNX/YYY.',
 'ball':'.HH./CLCC/CCCK/.KK.',
 'mug':'NNN./XKKO/XKJO/KJJ.',
 'lamp':'..J./.OX./ZHHX/.XK.',
 'cuffs':'PPP/P.P/PPP/.R./PPP/P.P/PPP',
 'tray':'.O.N./.D.C./PZPPP',
 'slate':'PPP/PBB/PPP/RRR','mic':'..R./.QQ./.RR./.A../.A..',
 'star':'..P./P.P./.PZP/.P../.P..',
 'fan':'..NN./.UXUH/UUHU./.XX../.K...',
 'baton':'..Q/..R/.R./.R./R..','orb':'.ZX./ZXXY/XXYY/.YY.',
 'flame':'..Z/Z.X/ZXZ/XXY/.Y.',
 'wrench':'P.Z/P.P/.P./.P./.Q.',
 'cross':'.X./XXX/.H./.X./.X.',
 'candle':'.H./.C./.N./.O./XXX',
 'torch':'.H./.HC/HDY/KK./J..',
 'pan':'QQQ/QRR/RRR/.Q./.Q.',
 'lute':'...J/...J/..H./.XK./XAQK/XXXK/.KK.',
 'claw':'O.O.O/.JKJ./..J..',
 'pistol':'RRRRR/..QR./...K.',
 'ray':'.Z.../BPPPP/...R.',
 'sling':'K..J/K..J/.JJ./.J..',
}
def implement(c,r,k,x,y,n,element,trim):
    if k=='free':return
    if k in SMALL:
        pat=SMALL[k]
        w=max(len(row) for row in pat.split('/'))
        x0=max(0,x-(w-1 if k in ('pistol','ray') else w//2))
        y0=y-pat.count('/')+r.randrange(2)
        c.stamp(x0,y0,pat,element[1:]+element[0] if k in ('orb','flame') else trim)
    elif k in ('rifle','arbalest'):
        tip=max(0,x-4)
        level=y-r.randrange(1,3)
        c.path('R',x+2,y,tip+2,level,tip,level)
        c.line(tip,level-1,tip+2,level-1,'Q')
        if k=='arbalest':c.path('K',tip+3,level-3,tip+1,level,tip+3,level+3)
        else:c.box(tip+2,level-2,2,1,'A')
    elif k=='bow':
        top=max(0,y-r.choice((4,5,6)))
        bottom=min(15,y+r.choice((3,4,5)))
        c.path('O',x+1,top,x+1,bottom)
        c.path('K',x+1,top,x-1,top+2,x-1,bottom-2,x+1,bottom)
        c.path('H',x+1,top,x-1,top+2)
        c.line(max(0,x-3),y,x+2,y,'Q');c.dot(max(0,x-3),y,'N')
    elif k in ('saber','knife','blade'):
        length=(r.randrange(4,8) if k!='knife' else r.randrange(2,4))
        top=max(0,y-length);lx=x-r.randrange(1,4)
        c.line(x+1,y+1,x-1,y-2,'K')
        c.line(x-2,y-1,x+1,y-2,'X')
        c.line(x,y-2,max(0,lx),top,'P')
        c.line(x-1,y-2,max(0,lx-1),top,element[0] if 'fire' in n or 'ice' in n else 'N')
        if k=='saber':c.dot(lx,top-1,'N')
        if k=='blade':c.line(x,y-2,max(1,lx),top+1,'Z')
    elif k in ('ribbon','whip','chain'):
        c.path('K' if k=='whip' else 'Q' if k=='chain' else trim[0],x,y,x-2,y-1,x-3,y+1,x-2,y+3,x-3,y+5)
        if k=='chain':c.oval(x-3,y+4,3,3,'R')
    elif k=='broom':
        c.line(x,y+3,x-1,y-5,'J')
        c.stamp(x-2,min(11,y+2),'.X../.KK./KXKX/HKKX')
    else:
        tx=max(1,x+r.choice((-2,-1,0,0,1)))
        ty=max(1,y-r.randrange(4,8) if k in ('lance','spear','pike','staff','crook','oar','stick','branch','fork','rod') else y-r.randrange(3,6))
        c.path('K',tx,ty,x,y,x+(1 if tx<x else 0),y+r.choice((1,2,3,4)))
        ends={
         'stick':'..J/.J.', 'lance':'.N./ZPP/.P./XXX', 'pike':'.Z./.PZ/QPP/.P.',
         'spear':'.Z./.P./.Q.', 'crook':'XXX/H.X/..K', 'staff':'..O/.J./.J.',
         'spade':'PPP/NPP/.Q.', 'fork':'P.P/P.P/PPP',
         'hammer':'QPPQ/QRRR', 'pick':'.PP./QNPP/P..P',
         'axe':'PN../PPPK/PQ../Q...', 'mace':'.P./NZP/.Q.', 'sceptre':'.X./XHX/.X.',
         'branch':'G..F/.FF./.J..','rod':'.Z./ZXZ/YXY/.Y.', 'wand':'.Z./XZX/.Y.',
         'hook':'P.P/.PP/..Q', 'oar':'KK/JJ/KJ'}
        pat=ends[k]
        c.stamp(tx-1,max(0,ty-1),pat,element[1:]+element[0])

def cargo(r,n,c,b,s,h):
    # One short hood, enclosed cargo bed or turret and two axles.
    l=r.choice((1,2));y=r.choice((6,7,8,9));length=r.choice((12,13,14))
    t='panza' in n
    right=min(14,l+length-1)
    c.box(l,y,right-l+1,4,b);c.line(l,y,right,y,h)
    roof=r.choice((2,3,4))
    if t:
        c.box(l+4,y-roof,6,roof,b);c.line(1,y-roof,7,y-roof,s)
        c.line(l+4,y-roof+1,l+8,y-roof+1,h)
    else:
        c.box(l+3,y-roof,4 if n=='pickup' else right-l-2,roof,s)
        c.box(l+3,y-roof,3,roof,'B');c.line(l+3,y-roof,l+5,y-roof,'Z')
        c.dot(l,y+1,'H')
        if 'swat' in n:c.box(8,y-roof-1,4,1,'D')
    for x in (l+1,right-3):
        c.oval(x,y+2,3,4,'A');c.dot(x+1,y+3,'Q')
    if t:c.line(l+2,y+5,right-2,y+5,'R')
    c.outline();return c.tile(),'Armored transport with a low chassis and '+('turret.' if t else 'cab.')

def draw(m,attempt):
    c=Canvas()
    r=rng(m,attempt)
    f=set(m['flags']);n=m['name'].casefold()
    attacks=[a[0] for a in m['attacks']]
    effect=charge(n,' '.join(a[1] for a in m['attacks']))
    gear=' '.join(m['gear']).lower()
    jobkey=archetype(m,n,f,attacks)
    basic,shade,light,extra=colors(m)
    b,s,h=basic,shade,light
    if b=='A':b,s,h='RAQ'
    if b=='J':s='A';h='X'
    if b=='F':s='R';h='G'
    if b=='Q':s='R';h='N'
    if b=='N':s='P';h='N'
    if b=='E':s='A';h='B'
    if m['sound']=='MS_CAR' and 'thief' not in n and 'M5_JONADAB' not in f:
        return cargo(r,n,c,b,s,h)
    if n.endswith(' clam'):
        # Bivalves, seen from the side with one valve hinged open.
        x=r.choice((2,3,4));y=r.choice((5,6,7,8));w=16-2*x
        stop=14-x
        c.oval(x-1,y+1,w+2,r.choice((4,5,6)),b,s)
        c.line(x-1,y+2,stop+1,y+2,h)
        c.line(x-1,y+3,stop,y+3,s)
        height=r.randrange(2,6)
        for dx in range(w):
            top=y+1-round(dx*height/w)
            for j in range(1+min(dx,2,w-dx-1)):c.dot(x+dx,top-j,h if j==0 else b)
        c.oval(stop-3,y,3,3,'N','O')
        c.outline();return c.tile(),'Two mottled shell valves open around a pale pearl.'
    hats,coat,tools=JOBS[jobkey]
    hat=r.choice(hats);tool=r.choice(tools)
    undead='M2_UNDEAD' in f
    fiend='M2_DEMON' in f
    elf='M2_ELF' in f or bool(re.search(r'drow|\belf\b|elven',n))
    if jobkey=='specialist':tool='ray'
    if jobkey=='wanderer' and 'AT_WEAP' in attacks:tool=r.choice(('knife','club','stick','blade','free'))
    for k,expr in KIT:
        if re.search(expr,gear):tool=k;break
    if 'fedora' in gear:hat='brim'
    if 'helmet' in gear and hat not in ('visor','plume'):hat='helm'
    if 'sword' in n:tool='blade'
    if tool=='club':tool='mace'
    if 'smartphone' in n:tool='slate'
    if 'switch' in n:tool='slate'
    if 'dogcatcher' in n:tool='net'
    if 'card' in n and 'postcard' not in n:tool='cards'
    if 'boxer' in n:tool='fist'
    if 'guitar' in n:tool='lute'
    if 'cue' in n or 'billiard' in n:tool='stick'
    if 'staff' in n and not re.search('casino|employee',n):tool='staff'
    if 'explosiv' in n or 'grenad' in n:tool='bomb'
    if 'bandag' in n:tool='bag'
    if 'sunglass' in n or 'geek' in n:hat='glasses'
    if re.search('barber|hairdress',n):tool='shears'
    if 'flayer' in n:hat='antenna'
    if 'brass lantern' in n:tool='lamp'
    if 'flower girl' in n:tool='flower'
    if 'sling' in n:tool='sling'
    if 'lamp' in n and 'miner' not in n:tool='lamp'
    if 'wand' in n and not 'wander' in n:tool='wand'
    if 'hammer' in n:tool='hammer'
    if 'whip' in n:tool='whip'
    if re.search(r'\bgun\b',n):tool='rifle'
    if ('M1_NOHANDS' in f or 'M1_NOLIMBS' in f):tool='free'
    if 'M1_NOHEAD' in f:hat='headless'
    if 'plate_mail' in gear:coat='plate'
    if 'robe' in gear:coat='robe'
    if 'M1_NOLIMBS' in f:coat='rags'
    fly='M1_FLY' in f
    little=m['size']<2 or jobkey=='young' or bool(re.search('child |little girl|little boy|baby ',n))
    bulky=m['size']>2 or coat in ('plate','lamellar')
    hair=r.choice(('JKX','KJC','ARO','RAQ','XYH','QPN','YJC','KOX'))
    if 'old ' in n or undead:hair='QRN'
    if 'drow' in n:hair='NQZ'
    u,v=r.choice(('LK','LK','LK','OK','LJ','KJ'))
    if undead:u,v='OQ'
    elif fiend:u,v='CY'
    elif jobkey=='alien':u,v='GV'
    elif 'drow' in n:u,v='PR'
    eye='A' if not undead and not fiend else 'D'
    trim='X' if b not in 'XH' else 'D'
    if len(m['design']['inks'])>1 and extra!=s:trim=extra
    sash=trim+s+h
    # Choose lead foot from attack type, speed and reach. The trailing knee
    # and waist counterbalance the upper body rather than staying vertical.
    kick=('AT_KICK' in attacks and r.random()<.44) or (jobkey in ('pugilist','dancer') and r.random()<.52)
    run=m['speed']>15 or jobkey in ('rogue','shinobi','dancer','athlete','rider') or r.random()<.26
    low=run or (r.random()<.20 and not little)
    ey=r.choice((5,6)) if little or low else r.choice((3,4,4,5))
    if hat in ('point','toque','mitre','horn','plume'):ey=max(4,ey)
    if bulky and not low:ey=3
    sh=ey+3; hip=min(11,sh+3)
    x=r.choice((7,8,8,9))
    if tool in ('bow','rifle','arbalest'):x=max(x,8)
    mid=x+r.choice((0,1,1) if run else (-1,0,0,0,1))
    hipx=min(10,mid+r.choice((0,1) if low else (-1,0,1)))
    hem=13 if fly or little else 14
    if fly:
        c.path(s,mid+1,sh,13,sh-2,14,r.randrange(1,sh-2),14,sh+2,mid+1,hip)
        for j in range(3):c.line(14,sh-3+j,mid+1,sh+j,h if j==0 else b)
    elif (coat in ('plate','mantle','sash','robe','rags') or elf) and r.random()<.62:
        edge=r.randrange(11,16)
        for j in range(r.choice((2,3,4,5))):
            c.line(mid+1,sh+j,edge-(j%2),min(14,hip+j-2),s if j%2 else b)
    if 'M1_NOLIMBS' in f or 'M1_SLITHY' in f:
        end=r.choice((2,3,4,11,12,13))
        c.path(s,hipx,hip,hipx+1,hip+2,end,14,end+r.choice((-1,1)),12)
        c.path(b,hipx,hip,hipx+1,hip+1,end,13)
    else:
        # Feet and knees. Outer line gives the two legs different depths.
        back=min(14,hipx+r.randrange(1,6 if run or kick else 5))
        front=max(2,hipx-r.randrange(1,6 if run else 4))
        ty=hem-r.choice((0,1,2) if run else (0,0,1))
        c.path('R',hipx+1,hip,hipx+1,hip+1,back,ty)
        c.path(s,hipx,hip,hipx,hip+1,back-1,ty)
        c.box(back-1,ty,2,1,'K' if coat=='hide' else 'R')
        if kick:
            front=r.choice((2,3,4))
            ty=r.choice((sh,sh+1,hip))
            c.path(s,hipx,hip+1,hipx-2,hip+1,front,ty)
            c.path(b,hipx,hip,hipx-2,hip,front,ty-1)
            c.box(front-1,ty-2,2,2,'R')
        else:
            knee=front-r.choice((0,0,1))
            c.path(s,hipx,hip,knee+1,hip+1,front+1,hem)
            c.path(b,hipx-1,hip,knee,hip+1,front,hem)
            c.line(front-1,hem,front+1,hem,'R')
            c.dot(front,hem-1,'P' if coat=='plate' else 'J')
    # Far arm can guard, trail, wave or reach for the pack.
    xx=min(14,mid+r.randrange(3,7)); yy=min(13,sh+r.choice((-2,-1,0,1,2,3,4)))
    if 'M1_NOLIMBS' not in f:
        c.path(s,mid+1,sh,mid+3,sh+2,xx,yy)
        c.line(mid+1,sh-1,mid+3,sh+1,b)
        if 'M1_NOHANDS' not in f:c.dot(xx,yy,u)
    if tool=='bow':
        c.stamp(mid+2,sh-3,'..O/.O./KJ./KJ./KJ.')
    elif jobkey in ('traveller','adventurer','explorer','student','survivor','miner') and 'M1_NOLIMBS' not in f:
        c.stamp(mid+2,sh-1,'XKJ/KXJ/KJJ/KKJ/.JJ')
    elif ('shield' in gear or jobkey in ('guard','knight','guardian')) and 'M1_NOHANDS' not in f:
        c.stamp(min(xx-2,11),yy-2,'PPPP/PXZY/PZXY/.PP.',b+s+h)
    # Torso, crossed straps, separate skirt or coat-tails.
    w=2 if bulky or (not little and r.random()<.55) else 1
    for j in range(hip-sh+1):
        center=round(mid+(hipx-mid)*j/(hip-sh))
        width=max(1,w-int(j>1))
        c.line(center-width,sh+j,center+width,sh+j,b)
        c.dot(center+width,sh+j,s)
        c.dot(center-width,sh+j,h)
    c.line(mid-1,sh,mid+1,sh,trim)
    c.line(hipx-1,hip,hipx+1,hip,'R')
    c.dot(hipx,hip,trim)
    if coat in ('robe','mantle','rags','cassock','apron') and 'M1_SLITHY' not in f:
        bot=r.choice((12,13,14)) if coat!='apron' else 12
        left=max(2,hipx-r.randrange(1,5));right=min(14,hipx+r.randrange(1,5))
        for j in range(left,right+1):
            step=int(coat=='rags')*r.randrange(0,3)
            c.line(hipx,hip,j,bot-step,b if j<=hipx else s)
        c.line(hipx-1,hip,left,bot,h)
        if coat=='cassock':c.line(hipx,hip,hipx-1,bot,trim)
        if coat=='apron':c.box(hipx-1,hip,2,2,'O')
    if coat in ('mail','plate','lamellar'):
        c.line(mid-1,sh+1,mid+1,sh+1,'P')
        c.dot(mid,sh+1,h)
        c.dot(mid+1,sh,'N')
        c.line(mid-2,sh-1,mid-1,sh-1,'P')
        if coat=='lamellar':c.line(hipx-2,hip,hipx+2,hip,s)
    elif coat in ('sash','jerkin','wrap','field'):
        c.line(mid+1,sh,hipx-1,hip-1,trim if coat!='jerkin' else 'K')
    elif coat=='striped':
        c.line(mid-1,sh+1,mid+1,sh+1,'R')
        c.line(hipx-1,hip,hipx+2,hip,'N')
    elif coat=='hide':
        c.line(mid-w,sh,mid+w,sh,'K')
        c.dot(mid-1,sh+1,'O');c.dot(mid+1,sh+1,'O')
    if hat!='headless':
        face(c,r,x,ey,hat,b+s+h,undead,fiend,elf,n,f,jobkey,eye,u+v,hair)
    else:
        c.line(mid-2,sh-1,mid+2,sh-1,trim)
        c.line(mid-1,sh-2,mid+1,sh-2,s)
    # Near elbow bends toward the handle, leaving the face readable.
    hand=r.randrange(2,min(6,mid-1))
    reach=r.randrange(-2,4)
    if tool in ('bow','rifle','arbalest'):hand=4
    if tool in ('rifle','arbalest','bow','pistol','lute','fist'):reach=1
    hand_y=min(12,sh+reach)
    # Leave a clear vertical lane between the prop and the eye line.
    # Broad tools need a wider lane than the sword or a walking staff.
    if tool in SMALL:
        cols=max(len(row) for row in SMALL[tool].split('/'))
        hand=min(hand,max(2,x-3-cols//2))
        hand_y=max(1+SMALL[tool].count('/'),hand_y)
    elif tool in ('pike','mace','pick','axe','lance','fork','spear','crook','rod','sceptre','branch','wand'):
        hand=min(hand,x-4)
    elif tool in ('blade','knife','saber'):
        hand=min(hand,x-3)
    if 'M1_NOLIMBS' not in f:
        ex=mid-3;ey2=min(12,sh+r.choice((1,2,3)))
        c.path(s,mid-1,sh,ex,ey2,hand,hand_y)
        c.path(b,mid-2,sh-1,ex,ey2-1,hand,hand_y-1)
        c.dot(ex,ey2-1,h)
        if 'M1_NOHANDS' not in f:
            implement(c,r,tool,hand,hand_y,n,effect,sash)
            c.dot(hand,hand_y,u)
            if tool in ('lance','spear','saber','blade','pike'):c.dot(hand,hand_y+1,'K')
    if jobkey=='were':
        # The human guise keeps upright posture. Echo the species in the
        # outer garment and the ornament attached at the back of the belt.
        if re.search('rat|monkey|panther|tiger|jackal|fox|wolf',n):
            end=r.choice((12,13,14))
            c.path(b,hipx+1,hip,end,hip+1,end,hip-1,end-1,hip-2)
            if re.search('fox|jackal|wolf',n):
                c.line(end-1,hip-1,end-1,hip+1,s)
                c.dot(end,hip-2,'N')
            if 'rat' in n:
                c.line(end-1,hip+1,end,hip,'L')
                c.oval(x+1,ey-3,2,2,'K')
            if 'tiger' in n:
                c.dot(end,hip,'A')
                c.line(mid,sh+1,mid+1,sh+1,'A')
        elif 'spider' in n:
            for j in range(3):c.path(s,mid+2,sh+j,13,sh-1+j*2,14,sh+j*2)
        elif 'snake' in n or 'eel' in n:
            c.path(b,hipx,hip+1,12,13,14,12,13,11,12,11)
            c.dot(13,12,h)
        elif re.search('boar|muma[k]|phant|cow|horse',n):
            c.path('O',x-2,ey+1,x-3,ey+2,x-4,ey+1)
    if 'wheelchair' in n:
        c.oval(7,9,6,6,'Q','A')
        c.oval(8,10,4,4,'R','P')
        c.oval(4,12,3,3,'Q','A')
    c.outline()
    role={'were':'shapeshifter in human form','forest':'scout','young':'youngster','machine':'automaton','beast':'feral fighter','specialist':'beam specialist','monastic':'monk'}.get(jobkey,jobkey)
    title=('Undead ' if undead else 'Infernal ' if fiend else '')+('elven ' if elf else '')+role
    feature={'free':'an open stance','fist':'a raised guard','bag':'a handbag','flame':'a flame','dossier':'a rolled document','stick':'a walking stick','arbalest':'a crossbow','pike':'a polearm','ray':'an emitter','cards':'a fan of cards','ball':'a ball','claw':'a three-pointed clasp','mic':'a microphone','shears':'a pair of shears','cuffs':'a pair of cuffs'}.get(tool,('an ' if tool[0] in 'aeiou' else 'a ')+tool)
    if 'M1_NOLIMBS' in f:feature='a tapering hem'
    elif 'M1_NOHANDS' in f:feature='sleeves without hands'
    outfit={'apron':'apron','field':'field jacket','rags':'ragged cloak','hide':'fur mantle','mail':'mail shirt','plate':'plate armor','lamellar':'lamellar armor','striped':'striped shirt','sash':'crossed sash','wrap':'belted gi'}.get(coat,coat)
    outfit=('an ' if outfit=='apron' else 'a ')+outfit if outfit!='plate armor' else outfit
    finishes={
        'lamp':'A lamp sits on the hard hat.', 'crosscap':'A red cross marks the cap.',
        'plume':'A red plume sweeps over the helmet.', 'feather':'A quill rises from the cap.',
        'toque':'The tall white toque clears the collar.', 'visor':'A horizontal slit divides the visor.',
        'point':'The tip of the hat bends above a wide brim.', 'kettle':'The iron brim shadows the brow.',
        'tricorn':'A folded hat frames the face.', 'turban':'The head wrap has a central jewel.',
        'headless':'A high collar frames the missing head.', 'dome':'A blue faceplate catches the light.',
        'crown':'Gold points rise above the brow.', 'mitre':'A gold stripe divides the mitre.'}
    action=finishes.get(hat,'')
    if kick and 'M1_NOLIMBS' not in f and 'M1_SLITHY' not in f:action='The forward leg is raised to kick.'
    if 'M2_WERE' in f:action='The human guise keeps its upright outline.'
    if undead and hat not in ('headless','visor','great','dome'):action='Pale bone and a dark jaw mark the undead form.'
    if 'M1_NOLIMBS' in f:action='The garment has no projecting arms.'
    if 'M1_NOEYES' in f:action='The face has no visible eyes.' if hat!='headless' else finishes[hat]
    return c.tile(),(title[0].upper()+title[1:]+' with '+outfit+' and '+feature+'. '+action).strip()
