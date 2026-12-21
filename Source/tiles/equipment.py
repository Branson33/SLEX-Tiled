"""16 by 16 clothing and armor. Draw only from the displayed label."""
import re
from terrain import Canvas

# light glint and shadow for each principal color
SHADES=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ',
 'RQ ZV HX CY BP GV HF NX US KA XJ NK PP OZ NP ZR OR QA TA UI NU WF ZV HO DA NB'.split()))
SIGILS=(
 '.t../txtt/.t../.t..', '.tt./txxt/.tt.', 't..t/.tt./.tt./t..t',
 't.t.t/.txt./..t..', '..t../.txt./tx.xt/.txt./..t..', 'tttt/t..t/t..t/tttt',
 '.x./xtx/.x.', 'txxt/.tt./.tt./txxt', '...t/..tx/.tx./tx..',
 't.../xt../.xt./..xt', '.tt./t..t/.tt./.tt./t..t',
 'tx.tx/.t.t./..t..', 'xtxtx/.ttt./..t..', 't.t/txt/t.t', '..x./.tx./tttt/.tx./..x.',
 't...t/xt.tx/.txt./..t..','tt..t/.txt./t..tt', 'x.t.t/txt.x/.txt.',
 'xttt/t..t/t.t./xttt','...t/t.tx/.tt./t.tx/...t')
def draw(family,label,colors,seed):
 s=label.casefold()
 w=s.split()[-1]
 # Functional suffixes after a known equipment name don't change its outline.
 if ' of ' in s:
  head=s.split(' of ',1)[0].split()[-1]
  if head in ('boots','helmet','helm','gauntlets','cloak','robe','shoes','shield','gloves','hat','cornuthaum','armor','mail','cap','stilettos','heels','sandals','jacket','coat','suit','dress','shirt'):w=head
 if w=='wheels':w='disks'
 def has(*words):return any(x in s for x in words)
 c=colors[0]
 hi,lo=SHADES[c]
 trim=colors[1] if len(colors)>1 else ('X' if has('gold','ornament','elegant','runed','expensive','victorian','filigree','royal','priest','gem','prince','beautiful','noble') else 'O' if has('fleec','fur','fluffy','frost','snow','winter','cotton') else 'P' if has('steel','metal','plate','mecha','alloy','iron','chrome','mithril','quicksilver','silver') else [hi,lo,'O','K','P','X','R','Z'][seed%8])
 if trim==c:trim=hi
 accent=colors[2] if len(colors)>2 else ('G' if has('uran','radioactiv','contamin','power') else 'B' if has('icy','ice','magic','crystal') else ['N','C','W','X','B','D','U','L'][(seed>>3)%8])
 if accent in [trim,c]:accent='N' if 'N' not in [trim,c] else 'A'
 ink='A' if c!='A' else 'R'
 # Structural choices (faceting, seams, openings, fastening and length).
 v=(seed>>7)&15;u=(seed>>11)&15;r=(seed>>15)&15;q=(seed>>19)&15
 big=has('giant','large','huge','titanic','heavy','massive','very hard','power ','voluminous','tall ','wide ','super heavy','thigh','overknee')
 small=has('little','small','miniature','tiny','child','skinny','narrow','light ','wafer-thin') and not has('light blue')
 t=Canvas('.')
 D=t.dot;B=t.box;L=t.path
 def st(x,y,pat,fl=False):
  if fl:pat='/'.join(row[::-1] for row in pat.split('/'))
  t.stamp(x,y,pat.translate(str.maketrans('bhltxa',c+hi+lo+trim+accent+ink)))
 def pair(x,y,pt):
  st(x,y,pt);st(16-x-max(map(len,pt.split('/'))),y,pt,True)
 def span(y,lft,rgt):
  B(lft,y,rgt-lft+1,1,c)
  if lft<rgt:D(lft,y,hi);D(rgt,y,lo)
 def stripe(y,lft,rgt):
  B(lft,y,rgt-lft+1,1,trim);D(lft,y,hi);D(rgt,y,lo)
 def motif(cx,cy):
  pat=SIGILS[(seed>>24)%len(SIGILS)]
  for keys,stamp in (
   (('red-eyed',),'..D../.DDD./DDADD/.DDD./..D..'),
   (('white-hand',),'N.N.N/NNNNN/NNNNN/.NNN./.NNN.'),
   (('ruby','gem','diamond','crystal'),'.tt./txht/.tt./.tt./.t..'),
   (('heaven','angel','winged'),'tt.tt/.txt./..t..'),
   (('christ','nurse','holy','priest','heretic','pope'),'.D./DDD/.D./.D.'),
   (('flower','hawaii','floral','nature','vegetation','grass','leaf','jungle','tree'),'.tt./txtt/.t../.FG./GF..'),
   (('skull','death','vampir','necrom','evil','demon','satan','hell','grim','spooky'),'.OOO./OOOOO/OAOAO/.OOO./.O.O.'),
   (('star','celestial','radiant','heavenly','dazzl','shining','lustrous'),'..N../.tNt./NNNNN/.tNt./..N..'),
   (('moon','lunar'),'.ttt/th../th../th../.ttt'),
   (('sun','corona','glow'),'x.t.x/.txt./txNxt/.txt./x.t.x'),
   (('dragon','lizard'),'t...t/tt.tt/.txt./.tat./..t..'),
   (('falcon','eagle','bird'),'.txx./.txxt/ttt../.t...'),
   (('spider','cobweb'),'t.t.t/.txt./ttatt/.txt./t.t.t'),
   (('peace',),'..t../..t../.ttt./t.t.t'),
   (('storm','electric','shock','tesla','lightning','flash'), '..H./.H../HHHH/..H./.H..'),
   (('fire','hot','burn','volcanic'), '..D./.CD./DCHC/CNHD/.CC.'),
   (('ice','snow','cold','icy','frost'),'N.N.N/.ZNZ./NNNNN/.ZNZ./N.N.N'),
   (('dice','game','chess','gambl','checker','rng'), 'ttttt/tatt t/ttatt/tttat/ttttt'.replace(' ','')),
   (('bull','horned'),'t...t/.ttt./.axa./..t..'),
   (('arcane','run','magic','myster','mystery'),'.txt./t..xt/..xt./.t.../.x...')):
   if has(*keys):pat=stamp;break
  st(cx-max(map(len,pat.split('/')))//2,cy-len(pat.split('/'))//2,pat)
 def textile(lft,top,right,end):
  style='plain'
  for key,terms in [('stripe',('strip','banded','ribbed','splint')),('mesh',('mesh','net','chain','mail','woven','wrapping','lamellar')),('dot',('dotted','studded','polka','rivet','pattern','spotted')),('rag',('camou','camo','rag','rott','moth','ripp','dirty','mud','torn','fray','rust','worn','old ','poor','second-hand','broke','weather','ruin')),('glint',('crystal','transparent','quick','glass','shiny','polish','mirror','shimmer','gem')),('wing',('leaf','feather','fish','shell','flight','quilt'))]:
   if has(*terms):style=key;break
  for y in range(top,end+1):
   for x in range(lft,right+1):
    if t.p[16*y+x]!=c:continue
    if style=='stripe' and (y+(x//4 if r%2 else 0))%3==0:D(x,y,trim)
    if style=='mesh' and (x+y*2)%4==0:D(x,y,hi if y%2 else lo)
    if style=='dot' and y%3==1 and x%3==u%3:D(x,y,trim)
    if style=='rag' and ((x+y//2+q)*(x//3+5*y+u))%11<3:D(x,y,['F','K','R'][y%3] if has('camo') else lo)
    if style=='glint' and (x+y)%7==3:D(x,y,hi)
    if style=='wing' and (x+abs(y-8))%4==1:D(x,y,lo)
 def scales(x,y,w,num):
  for j in range(num):
   for i in range(x+(j%2),x+w-1,3):st(i,y+2*j,'hb/ll')
 if w in ('shield','buckler','organoshield','shieldboat','tarrier','rapirapi','sign'):
  roundel=w=='buckler' or has('round','bull','humming','moon','disk') or not has('tower','pavise','shieldboat','dragon') and v%5==0
  tower=has('tower','pavise','shutter')
  dragon='dragon' in s
  shape='Round shield' if roundel else 'Tower shield' if tower else 'Dragonhide shield' if dragon else 'Kite shield'
  if w=='sign':shape='Posted sign';st(6,9,'KKK/JKJ/JKJ/JKJ/JKJ/JKJ')
  h=10 if small or w=='buckler' else 14 if big or tower else (11+u%3)
  radius=4 if small or w=='buckler' else 7 if big or tower else 5+r%2
  for j in range(h):
   a=radius
   if roundel:a=max(2,round(radius*(1-((j-(h-1)/2)/(h/2))**2)**.5))
   elif tower:a-=int(j in (0,h-1))
   elif j>h//2:a=max(1,round(radius*(h-j)/(h-h//2)))
   elif j==0:a-=(v%3)
   y=(16-h)//2+j;span(y,8-a,7+a)
   if a>2:
    D(9-a,y,trim);D(6+a,y,lo)
    if len(colors)>1 and has(' and '):B(8,y,a-1,1,trim)
   if j==0 or j==h-1:stripe(y,8-a,7+a)
  if dragon:
   pair(2+r%2,1,'.h/.b/bb')
   scales(5,4,6,3)
   if v%2:pair(3,6,'l/hl/.l')
  elif not has(' and '):textile(4,3,11,10)
  if has('broken'):L('M',10,1,8,5,10,6,7,10)
  if q%3==0 or tower:stripe(4,4,11)
  motif(7+u%2,7+q%2)
 elif w=='scales':
  shape='Loose scales'
  for k,(x,y) in enumerate([(1+u%2,2+v%2),(8,1+r%3),(4+q%3,7)]):
   st(x,y,['.aaaa./ahhbba/ahbbbl/abbbbl/.lbbl/..ll','.aaaaa/ahbbbl/ahbbbl/.hbbll/.bbll/..ll./..l','..aaa/.ahbbl/ahbbbl/hbbbbb/lbbbll/.lbll./..ll'][((seed>>(3*k+4))%3)])
   if (u+k)%2:st(x+2,y+1,'h/h/t')
 elif w in ('helmet','helm','mask','pot','basinet','headpiece','coif','antenna','insectoid','mecha-irazu','bowl','bowel','disk'):
  shape='Helmet'
  if w in ('pot','bowl','bowel','disk'):
   shape='Bowl' if w!='disk' else 'Disc'
   for j,a in enumerate([6,6,6,5,5,4,3]):span(5+j,8-a,7+a)
   stripe(5,1,14)
   if w=='disk':
    st(2,3,'...hhhhhh../.hhbbbbbbhl/hbbbhhhbbbbl/bbbhbbbhbbbl/bbhbaaabhbbl/bbhbaaabhbbl/bbbhbbbhbbbl/hbbbhhhbbbbl/.hbbbbbbbbll/...llllll')
   elif 'fish' in s:st(4,7,'..CC..C/.CNCC.C/CACCCC')
   else:st(4,7,'.hh/hh')
  elif w=='antenna':
   shape='Antenna';st(3,9,'..bbbbbb/.hbbbbbbt/hbbbbbbbbt/bbbbbbbbbb')
   L(c,7,9,4,3);L(c,9,9,12,3);pair(2,1,'tt/tb')
  elif w=='mask':
   shape='Face mask'
   st(1,4,'..bbbbbbbbbb/.baaaabbaaaab/bahhhabbahhhab/bahaaabbahaabb/.baaaabbaaaab/..bbbbbbbbbb/..bbllllllbb/...bbbbbbbb/....llllll')
   if 'gas' in s:st(5,9,'.tttt/tllllt/tltllt/.tttt')
  else:
   y=4 if has('horn','viking','plumed','wing','crested','spined','bull','cone','spired') else (1+u%3)
   a=6 if big else 4 if small else (5+q%2)
   for j in range(8):
    rr=a-([3,2,1,0][j] if j<4 else 0)
    span(y+j,8-rr,7+rr)
   if has('plume','crest','spined','cone','spire'):st(5,0,'..tttt/.thhhhx/ttht..x/t.h.t/t..tt')
   if has('horn','viking','bull'):pair(0,1,'O/O./OL/.OL/.OOO/..OO')
   if has('wing','feather'):pair(0,1,'N/NN/NON/.NON/.NNNN/..OO')
   if has('radio','mechan','space','hacker','techni','nano','power','scuba'):
    pair(1,5,'tt/tx/tb/tt');st(1,2,'x/h/h')
   if has('spider'):pair(0,2,'..a/.a./a.a/a.a/.a./a.a/a.a')
   stripe(y+5,7-a,8+a)
   if r%2:D(7,y+2,hi);D(7,y+3,hi)
   if has('gem','etched','precious','run','tribal','shaped','engrav','radiant') or v%4==1:motif(8,y+3)
   elif v%4==2:st(7,y,'t/t/t/t/t/t')
   else:textile(3,y+1,12,y+4)
   if has('space','biker','goggle','driver','scuba','power','futur','radi','visor','complete') or q%4==1:
    shape='Visored helmet'
    st(3,7,'.aaaaaaaa./ahhlllllla/.ahhlllla./.bbbbbbbb/.lbtbtbbl./..llllll')
   else:
    for j in range(y+6,12+v%3):pair(8-a,j,'hb' if u%2 else 'hbl')
    B(8-a+2,y+6,2*a-4,2,'A')
    if v%3 or has('nasal','steel'):st(7,y+5,'th/bb/bl/bb/ll')
    if u%4==0:stripe(12,4,11)
   if has('broken','ruined','dented'):st(6,y,'MMM/.M/.MM/..M')
 elif w=='cornuthaum':
  # Identified wizard hats. A plain "conical hat" keeps the shared
  # unidentified design below, regardless of what it really is.
  shape='Conical hat'
  if c in 'QP' and 'N' in colors:
   # A peaked metal hat with alternating light and dark folds.
   st(2,1,'......N/.....NZ/.....NZP/....NZbP/....ZNbPP/...NZbPbP/...ZbNPbPR/..NZbZPbPR/..ZbZPPbPPR/.NZbZPNPbPR/.ZbZPNPPbPPR/NZZNbZZNPPbP/.PPbZPPbZPR')
  else:
   # A bent tip, narrow band, gold buckle and broad upturned brim.
   st(3,1,'......hhh/....hhbbbl/...hbbll.l/...hbbbl/..hbNbbb/..hNbNbb/..hbNbbbl/.hbbbbbbbl',bool(v&1))
   st(3,9,'hllHHHHlll/hXXHAAHXXl/hllHXXHlll')
   st(1,12,'.hhbbbbbbbbbl./hhbbbbbbbbbbbl/.llllllllllll')
   D(5 if v&1 else 10,8,accent)
 elif w in ('hat','fedora','toque','cap','crown','hood','bandana','shemagh'):
  shape='Hat'
  if w=='crown' or has('pope'):
   shape='Crown';st(1,4,'x.....xx.....x/bb.x.bbbb.x.bb/.bbbbhbbbbbbb/.tbbbbbbbbbbt/..bbxxbbxxbb/..tbbbbbbbbt/..lllllltlll')
  elif has('conical'):
   shape='Conical hat'
   for y in range(1,12):
    a=1+y//(2 if 'wide' in s else 3);span(y,8-a,7+a)
   stripe(10,4,11);span(12,1,14);D(8,7,accent)
  else:
   y0=1 if 'top' in s else 6 if 'cap' in s else 4
   for y in range(y0,10):span(y,4 if y==y0 else 3,11 if y==y0 else 12)
   stripe(9,3,12);span(10,1,14);span(11,2,13)
   if has('nurse'):st(6,5,'.D/DDD/.D')
   elif has('straw'):textile(3,4,11,9);stripe(6,4,11)
   elif has('toque','kitchen'):pair(2,2,'.bbbb./bbbbbb/bbbbbb/.bbbb')
   elif w in ('hood','bandana','shemagh'):st(3,10,'abb.....ba/.h......lb/..b....l/.b......b')
   else:st(4,5+u%2,'hh/h')
 elif w in ('gloves','gauntlets','fingerlings','mittens'):
  shape='Gauntlets' if 'gauntlet' in s else 'Mittens' if 'mitten' in s else 'Gloves'
  for hand in range(2):
   left=1+8*hand;top=1+(0 if big else (v+hand)%3)
   def X(x):return left+(6-x if hand else x)
   for j in range(5):
    reach=[3,4,5,4,3][j]+int(j==q%5)
    if has('fingerless','fingerling'):reach=2-j%2
    if has('boxing','mitten'):reach=4+(0<j<4)
    for k in range(reach):
     D(X(j),top+5-k,c if k<reach-1 else hi)
     if k==3 and j%2 and not has('mitten','boxing'):D(X(j),top+5-k,lo)
   for y in range(top+5,top+9):
    for j in range(5):D(X(j),y,lo if j==0 else c)
   for j in range(3):D(X(5),top+5+j,c);D(X(6),top+4+j,hi if j==0 else c)
   if q%3==1 or has('hook','spike'):D(X(6),top+3,trim)
   for y in range(top+9,15):
    for j in range(5):
     if j>0 or y>=13 or big:D(X(j),y,trim if y==top+9 or (r%3==1 and y==13) else c)
   if has('gem','rune','runic','flower','princess','christ','vampir','ice','gambl','occult','heaven','demon','volcan','graffiti'):motif(left+2+2*hand,top+6)
   elif u%3==0:st(left+1+2*hand,top+6,'ttt/.x.')
   elif u%3==1:st(left+1+2*hand,top+6,'h.t/.h./.tx')
   else:st(left+1+2*hand,top+6,'h./.h')
   if has('slit','moth','laced'):st(left+2+2*hand,top+7,'aa/.a')
   if has('boxing'):st(left+hand*2,top+2,'.bbb./bbbbb/bbbbb')
   if has('rocket'):st(left+1+2*hand,13,'DDD/CHC/.H')
 elif w in ('boots','shoes','sneakers','heels','sandals','pumps','stilettos','footwear','slippers','jackboots','overknees','a-heels','fleecies','mocassins','missys','flipflops','janes','trotteurs','ballerinas','brogues','opankes','socks','loafers','sand-als','wedges','clogs','espadrilles'):
  shoe=w in ('shoes','sneakers','footwear','slippers','mocassins','janes','trotteurs','ballerinas','brogues','opankes','loafers','clogs','espadrilles','wedges','missys','pumps','heels','stilettos','a-heels')
  sandal=w in ('sandals','flipflops','sand-als','socks')
  heel=has('heel','stiletto','pump')
  shape='Heeled boot' if heel and not shoe else 'High heel' if heel else 'Sandal' if sandal else 'Sneaker' if w=='sneakers' else 'Low shoe' if shoe else 'Tall boot'
  top=1 if big or 'jackboot' in s else 8 if shoe else 7 if sandal or small or has('ankle') else (2+v%4)
  if heel and shoe:top=6
  base=11 if has('platform','plateau','thick','tread','roller','atsuzoko') else 12+q%2
  sole=3 if heel else 1 if has('flat','barefoot') else 2
  left=2 if not small else 3;right=left+4+u%2
  if not sandal:
   for y in range(top,base+1):
    span(y,left,right+max(0,(y-base+3)*2))
   if w=='sneakers':
    B(4,top+1,4,1,lo);stripe(base,2,12)
   if w=='clogs':st(5,top,'MMMM/..M')
   if has('acorn','ballerina','loafer','slipper'):B(2,top,6,1,'M')
   if not shoe:
    stripe(top,left-1,right+1);stripe(top+1,left,right)
    if has('fluffy','fur','winter','cudd','snow','fleec'):st(left-1,top,'OONNNOO/NONONON/.O.O.O')
    if has('zip'):L(trim,left+2,top+2,left+2,base-1)
    elif has('buckle','velcro','block'):st(left,top+3,'ttaat/tatat/ttaat')
    elif u%3==1:textile(left,top,right,base)
    elif r%3==1:st(left+1,top+2,'.tt/txt/.tt')
    elif q%3==2:stripe(top+3,left,right)
   else:
    y=top+1 if not heel else top
    if heel:st(left+1,y,'MMMMMM/MMMMMM/bMMMMM/bbMMMM')
    elif w!='sneakers':B(left+1,y-1,3,1,'A')
   if not heel and (v%2 or w=='sneakers' or has('combat','hiking','laced','sneaker')):
    for j in range(3):B(right+j-1,base-3+j,3,1,trim)
   if has('wing','rocket','heaven','turbo'):st(0,base-6,'N/NO/NNN/.NON/..O')
   if has('steel toed','hammer','ski','claw'):st(10,base-2,'.OO/OPOP/POPPP')
  else:
   B(2,top,2,base-top,c);L(c,3,top,10,base-1)
   if has('roman','ankle','strap','velcro'):stripe(top,1,5)
   if u%2 or 'roman' in s:L(trim,3,base,7,top+1)
   if 'socks' in s:B(4,top-4,3,7,'O')
  span(base,2,13);stripe(base+1,2,13)
  if heel and not has('wedge','platform'):
   for j in range(4):B(2,base-2+j,6-j,1,'M')
   B(2,base-3,1 if 'stiletto' in s else 2,6,c)
   L(c,2,base-4,4,base-4,9,base);B(9,base,5,1,c)
   if 'filigreed' in s:st(8,base-3,'t.t/.t./txx')
  else:
   if sole==2 and base<13:B(2,base+2,12,1,lo)
   if 'roller' in s:st(3,13,'tt..tt..tt/tt..tt..tt')
   elif has('platform','thick-soled','wedge','plateau','atsuzoko'):B(2,base+2,12,2,c)
   elif has('tread','combat','hiking'):st(2,base+1,'bb.bb.bb.bb')
  if has('ornament','ball heel','beautiful','flag','wing','arcane','fire','buckle','vampir','christmas','flower','volcanic','chess','moon'):motif(5,base-3)
  elif q%4==0:D(4,base-1,accent)
 elif w in ('plate','armor','mail','mithril-coat','vest'):
  dragon='dragon' in s
  shape='Dragon scale mail' if dragon else 'Chain mail' if has('chain','mesh','ring') else 'Breastplate'
  shoulder=1 if big or dragon else 3 if small else 1+q%2
  for j in range(12):
   width=5 if j<5 else 4 if j<10 else 4+(v%2)
   span(2+j,8-width,7+width)
  for j in range(4):
   left=shoulder+int(j==0);pair(left,2+j,'hbbl' if j!=2 else 'httl')
  if dragon or has('scale','lamellar'):scales(4,5,8,4)
  else:textile(3,3,12,12)
  if dragon:
   pair(5,9+q%2,['t..','tl./.h','..t/.h','t.t'][u%4])
  if dragon or has('spike','blade','hell','crest','gothic','evil'):pair(1,0,'h./bh/bbh')
  if has('power','clockwork','titan','mechan'):pair(1,1,'.ttt/txbb/tbbl/tttt')
  st(5,2,'a....a/.aaaa./..tt')
  if r%2 or has('plate','full'):L(hi,7+u%2,5,7+u%2,11)
  if q%4 or has('power','dragon','gem','troll','crest'):motif(7+v%2,7+r%2)
  else:pair(4,6,'h/hh/.hh')
  stripe(11+u%2,4,11);st(7,11+u%2,'xx/ll')
  if not small:pair(3,13,'hlb/.h')
 elif s=='telescope':
  shape='Telescope';st(1,1,'..........bbb/.........bhhb/.......ttbhhb/......ttbbbh/.....bbbh../....bbbh.../..ttbh/...ht./.bbb/bbb/ab')
 elif w in ('wings','sign','rings','anemone','pot','towel','towelette','roll','string','disks'):
  shape='Accessory'
  if w=='wings':
   pair(0,1,'...bb/..bhb/.bhbb/bhhbb/bhbbbl/bhbbbbl/bhbbbhb/hbbbhbb/bbbhbbbl/bblbbb/blbbl/b.bl/..b')
  elif w=='anemone':
   for j in range(5):st(1+3*j,1+(j%3),'.h/h/hb/.b/.b/.b/bb/bbl/ll')
   st(2,10,'bbbbbbbbbbbb/lbbbbbbbbbbb/.llllllllll')
  elif w=='string':
   L(c,1,12,2,8,4,4,7,3,9,5,8,8,5,9,4,6,6,4,9,4,12,8,14,10)
   L(hi,6,10,8,9,10,6)
  elif w=='disks':
   for x,y in [(1,1),(7,7)]:
    st(x,y,'...t/..tbb/tbbbbt/.bhabbbt/tbbaab./.tbbbbt/..bbt/...t')
  elif w in ('rings',):
   for x,y in [(1,3),(6,1),(6,7)]:st(x,y,'.bbbbb/bh...bl/hl...lb/b....ll/bl...bl/.bbbbb')
  elif w=='roll':st(2,2,'.hhhhhhhhh/hhbbbbbbbh/hbaaaaabbh/.hhhhhhhhhl/.bbbbbbbbbl/.bbbbbbbbbl/.bbbbbbbbbl/.bbbbbbbbbl/.bbbbbbbbbl/..lllllllll/........bbl/........bbl')
  else:st(3,2,'hhhhhhhhhh/hbbbbbbbbl/hbbbbbbbbl/hbbbbbbbbl/tttttttttt/llllllllll/hbbbbbbbbl/hbbbbbbbbl/hbbbbbbbbl/tttttttttt/blblblblbl')
 elif w=='waistcloth':
  shape='Sash'
  stripe(3,1,14);span(4,1,14);span(5,2,13)
  st(3,4,'.ttt/ttxth/.tthh/..hbl/..hbbl/..hbbbll/...hbblll/...hbbll/....hbl/.....l')
 elif w in ('skort','jort','pants','underwear','bloomer'):
  shape='Trousers'
  for j in range(5):span(3+j,3,12)
  stripe(3,3,12)
  for j in range(3 if w!='pants' else 7):pair(3,8+j,'hbbl')
  pair(3,5,'tt/.tt')
  if 'victorian' in s:pair(2,9,'hbbhh/ONONO/.O.O')
  if w=='jort':pair(2,10,'ttttt')
  if w=='skort':stripe(8,3,12);span(9,2,13)
 else:
  cloak=w in ('cloak','buckloak','cape','pall','mantle','cope','copes','burnoose','shroud','hide','skin','stole','fleece','fur','wrap','wrapping','rag','mantelet')
  robe=w in ('robe','woodrobe','gown','dress','gaberdine','coat','overcoat','vestiary','apron','toga')
  shape='Draped cloak' if cloak else 'Belted robe' if robe else 'Tunic'
  ytop=2+int(small);end=14 if robe or cloak else 12
  if big:ytop=1
  if cloak:
   for y in range(ytop,end+1):
    a=3+((y-ytop)*(4 if big or v%3 else 3))//(end-ytop);span(y,8-a,7+a)
   if has('hood','cowl','shadow','shroud','ghost') or u%3==0:
    st(5,1,'..hh/.hbbbl/hbaabl/ballal/labbal/.ltll')
   else:st(5,ytop,'httttl/tttttt')
   for j in range(3):
    x=4+j*3
    L(lo,x,7+r%3,x-1+j,13)
   if q%3==0:pair(2,11,'.t/t/t')
   if has('ripped','tattered','ratty','rag','frayed','withered'):st(2,12,'...M......M/.M.M...M..M/.M.M.M.M.MM')
   elif q%2:stripe(13,3,12)
   if v%2:pair(3,5,'th/.th/..t')
   textile(2,5,13,13)
   motif(7+q%2,6+u%3)
  else:
   for y in range(ytop,end+1):
    a=4 if y<9 or not robe else 4+(y-8)//(2+(r%2));span(y,8-a,7+a)
   sleeve=7 if robe or has('long','jacket','coat','suit') else 4
   if not has('apron','tank','bra','corset','toga'):
    for j in range(sleeve):
     pair(1+int(j==0)+int(small),ytop+j,'hbbl' if j!=sleeve-1 else 'tttl')
   textile(2,4,13,end)
   st(5,ytop,'l....l/.aaaa/..tt')
   if robe or has('coat','jacket','suit'):
    if v%2:st(5,ytop+2,'t...t/.t.t/..t')
    stripe(8,4,11)
    st(7+q%2,8,'xx/.t/.t')
    if u%2:pair(3,10,'..l/.l/.l/l')
    if q%3==0:stripe(end-1,3,12)
   if robe:motif(7+r%2,5+int(big))
   else:motif(7+v%2,7)
 if len(colors)==2 and ' and ' in s and w=='shield':
  # Preserve the heraldic split down the middle while keeping a silver rim.
  for i,p in enumerate(t.p):
   x=i%16
   if p in colors and (x<6 or x>9 or abs((i//16)-7)>2):
    t.p[i]=colors[int(x>=8)]
 if has('rainbow','prismatic') and len(colors)>=4:
  ys=[i//16 for i,p in enumerate(t.p) if p in (c,trim,hi)]
  for i,p in enumerate(t.p):
   if p in (c,trim,hi):
    t.p[i]=colors[min(len(colors)-1,((i//16-min(ys))*len(colors))//(max(ys)-min(ys)+1))]
 # silhouette outline against the NetHack gray-green backing
 def edge(i):
  x=i%16
  return [p for p in (i-16,i+16,i-1 if x else -1,i+1 if x<15 else -1) if 0<=p<256]
 for i,p in enumerate(t.p):
  if p=='.' and any(t.p[j] not in '.M?' for j in edge(i)):t.p[i]='?'
 # Keep generated details within the silhouette. Preserve named colors in bands.
 for i,p in enumerate(t.p):
  if p=='.':t.p[i]='M'
  elif p=='?':t.p[i]='A'
 for j,col in enumerate(colors):
  need=(10 if j==0 else 5)-t.p.count(col)
  if need>0:
   options=[i for i,p in enumerate(t.p) if p not in colors and p not in 'AM']
   options.sort(key=lambda i:(abs(i//16-(9-2*(j%3))),abs(i%16-7)))
   for i in options[:need]:t.p[i]=col
 return t.tile(),shape
