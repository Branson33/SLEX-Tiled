"""Shared architectural details, with explicit bindings to SLEX room codes."""
from terrain import Canvas
import re
# A small inlay on the floor, never a separate item.
patterns={
'Royal parquet':('J','K','..H/H.H.H/HHHHH/.KKK','COURT GIANTCOURT'),
'Marsh reeds':('M','F','...G/G.G/.GF.G/..FF','SWAMP MIRASPA FUNGALMARSHROOM'),
'Treasury':('M','K','.HHH/HKKKH/HKHKH/.HHH','VAULT LEPREHALL COINHALL ROBBERCAVE'),
'Honeycomb':('J','K','.HHH/H...H/H...H/.HHH','BEEHIVE MIGOHIVE'),
'Burial slabs':('M','A','.PP./POOP/POMP/PPPP','MORGUE CRYPTROOM LEVELSEVENTYROOM'),
'Chevron':('M','A','P...P/.P.P/..P/P...P/.P.P/..P','BARRACKS DOOMEDBARRACKS ARMORY WEAPONCHAMBER ENCLAVEROOM'),
'Paw prints':('M','J','L.L.L/...../.LLL/LLLLL/.LLL','ZOO REALZOO MENAGERIE EXHIBITROOM'),
'Oracle mosaic':('P','M','..N/.N.N/N.B.N/.N.N/..N','DELPHI ILLUSIONROOM'),
'Sanctuary':('P','O','..H/..H/HHHHH/..H/..H','TEMPLE ANGELHALL RELIGIONCENTER RUINEDCHURCH'),
'Dragon scales':('J','D','CC.CC/CC.CC/.C.C/..C','DRAGONLAIR'),
'Market boards':('J','K','LLLLL/K..K./LLLLL/..K.K/LLLLL','BADFOODSHOP HAMLETROOM CHANGINGROOM'),
'Woven straw':('M','K','L..L./.LL.L/KLLK./L..LK/.LK.L','COCKNEST EMPTYNEST SLEEPINGROOM'),
'Burrows':('K','J','...AA/A..AA/AA/...A/..AA','ANTHOLE VERMINROOM'),
'Embers':('A','J','...D/.D.C/.CDC/DCHD/.DC','LEMUREPIT HELLPIT EVILROOM'),
'Mycelium':('M','F','..GG/.GGGG/GGGGG/..O/.OOO','FUNGUSFARM'),
'Infirmary':('P','O','.DD/.DD/DDDD/.DD/.DD','CLINIC GREENCROSSROOM SANITATIONCENTRAL'),
'Fractures':('M','A','..A./.A../..AA/.A../A...','TERRORHALL TROUBLEZONE TENSHALL XTENSHALL RAMPAGEROOM BLOCKEDROOM'),
'Four winds':('M','P','..B/N.B/.BBBN/..B.N/..B','ELEMHALL CHAOSROOM'),
'Mirage':('M','P','PPPPP/P...P/P.P.P/P..PP/PPP','MIMICHALL INSIDEROOM RARITYROOM'),
'Garden leaves':('F','M','...G/..GGG/.G.G/G.G/..F','NYMPHHALL MEADOWROOM'),
'Gossamer':('M','A','P.P.P/.PPP/PPPPP/.PPP/P.P.P','SPIDERHALL'),
'Mountain stone':('M','J','..P./.P.P/.P.PP/PO..P','TROLLHALL ARDUOUSMOUNTAIN'),
'Guild tiles':('M','P','O..O/.OO./.OO./O..O','HUMANHALL PLAYERCENTRAL FEMINISMROOM REGULARKROOM'),
'Riveted plates':('M','A','.PPP/PN.NP/P...P/PN.NP/.PPP','GOLEMHALL MACHINEROOM'),
'Binary':('A','F','G.GGG/G.G.G/G.G.G/G.GGG','DOUGROOM VARIANTROOM'),
'Grating':('M','A','APAPA/PPPPP/APAPA/PPPPP/APAPA','TRAPROOM PRISONCHAMBER KOPSTATION'),
'Waterline':('P','M','.BB.BB/B..B/....../.BB.BB/B..B','POOLROOM RIVERROOM DIVERPARADISE MIXEDPOOL'),
'Star field':('A','E','..P/..N/PNNNP/..N/..P','GRUEROOM VOIDROOM'),
'Pedestals':('M','P','OOOOO/.P.P/.P.P/OOOOO','STATUEROOM NASTYCENTRAL'),
'Frost':('P','B','N.N.N/.NNN/NNNNN/.NNN/N.N.N','COOLINGCHAMBER'),
'Obsidian':('A','M','..D/.D.D/D.C.D/.D.D/..D','BOSSROOM THE_AREA_ROOM QUESTORROOM'),
'Dice':('M','F','HHHHH/HFHHH/HHFHH/HHHFH/HHHHH','RNGCENTER CASINOROOM GAMECORNER'),
'Arcane knots':('M','E','I..II/.II.I/.I.I./I.II./II..I','WIZARDSDORM'),
'Dunes':('K','J','...LL/.LL/LL.LL/..L','EMPTYDESERT'),
'Contaminated':('A','F','G...G/GG.GG/..H/.GGG/.GGG','NUCLEARCHAMBER'),
'Linen':('J','L','..O.O/.O.O./O.O.O/.O.O./O.O','CURSEDMUMMYROOM'),
'Road markings':('M','A','H...H/H...H/..O../H...H/H...H','LEVELFFROOM CENTRALTEDIUM'),
'Ceramic':('P','B','NNN.N/N...N/N.N.N/N...N/N.NNN','SHOWERROOM'),
'Labyrinth':('M','P','OOOOO/O...O/O.OOO/O..../OOOOO','FULLROOM LETTERSALADROOM'),
'Arena':('M','J','.DDD/D...D/OOAOO/O...O/.OOO','POKEMONROOM'),
'Quest tiles':('M','P','P...P/.O.O/..H/.P.P/P...P','QUESTTEMPROOMA QUESTTEMPROOMB QUESTTEMPROOMC QUESTTEMPROOMD QUESTTEMPROOME'),
'Shop checker':('K','J','LL..LL/LL..LL/..LL/..LL/LL..LL/LL..LL','SHOPBASE ARMORSHOP SCROLLSHOP POTIONSHOP WEAPONSHOP FOODSHOP RINGSHOP WANDSHOP TOOLSHOP PETSHOP TINSHOP BOOKSHOP USELESSSHOP GUNSHOP BANGSHOP AMMOSHOP LITENSHOP BOULDSHOP ROCKSSHOP WIERDSHOP ZORKSHOP HEALTHFOODSHOP FASTFOODSHOP RANDOMSHOP CANDLESHOP BLACKSHOP')}
silent=set('VAULT MIMICHALL TRAPROOM EMPTYNEST POOLROOM STATUEROOM NASTYCENTRAL LEVELSEVENTYROOM CHAOSROOM LETTERSALADROOM FULLROOM RAMPAGEROOM MIXEDPOOL BLOCKEDROOM QUESTTEMPROOMA QUESTTEMPROOMB QUESTTEMPROOMC QUESTTEMPROOMD QUESTTEMPROOME'.split())
def build_rooms(root,art):
 h=(root/'include/mkroom.h').read_text(encoding='latin1')
 # Evaluate integer constants and simple aliases, never arbitrary C.
 h=re.sub(r'/\*.*?\*/','',h,flags=re.S)
 matches=list(re.finditer(r'^#define[ \t]+(\w+)[ \t]+([^\n]+)$',h,re.M))
 names=[m.group(1) for m in matches]
 codes=matches[names.index('COURT'):names.index('MAXRTYPE')+1]
 raw={m.group(1):m.group(2).strip() for m in codes}
 if len(raw)!=len(codes):raise ValueError('Conflicting room codes')
 def val(k,trail=()):
  if k not in raw or k in trail:raise ValueError('Review room reference '+k)
  expr=re.sub(r'[ \t()]','',raw[k])
  if not re.fullmatch(r'\w+(?:\+\d+)?',expr):raise ValueError('Review room definition '+k)
  n,_,extra=expr.partition('+')
  return (int(n) if n.isdigit() else val(n,trail+(k,)))+int(extra or 0)
 high=val('MAXRTYPE')
 if not 2<=high<=4096:raise ValueError('Unexpected maximum room type')
 out={};cache={};tables=[[0]*(high+1) for _ in range(2)]
 for name,(base,trim,stamp,types) in patterns.items():
  ids=[]
  for accent in (() if set(types.split())<=silent else (False,True)):
   a=Canvas(base)
   a.box(0,0,16,1,trim);a.box(0,8,16,1,trim)
   a.box(0,0,1,8,trim);a.box(8,8,1,8,trim)
   if accent:a.stamp(5,4,stamp)
   else:a.box(7,6,2,2,'P' if base!='P' else 'O')
   if a.tile() not in cache:
    cache[a.tile()]=len(art)
    art.append([name+(' inlay' if accent else ' paving'),a.tile()])
   ids.append(cache[a.tile()])
  for k in types.split():
   if k not in raw:continue
   i=val(k)
   if k in out or not 2<=i<=high:raise ValueError('Invalid room mapping '+k)
   out[k]=dict(id=i,style=name if k not in silent else 'Terrain only',tiles=ids if k not in silent else [],silent=k in silent)
   if k not in silent:
    for t,j in zip(tables,ids):t[i]=j
 for k in sorted(set(raw)-set(out)-{'RANDOMROOM','UNIQUESHOP','MAXRTYPE'}):
  code=val(k)
  if not 2<=code<=high:raise ValueError('Unrecognized room constant '+k)
  out[k]=dict(id=code,style='Terrain only',tiles=[],silent=True,review='New room. Keep normal floor until reviewed.')
 ids={v['id'] for v in out.values()}
 if len(ids)!=len(out) or max(ids,default=0)!=high or ('RANDOMROOM' in raw and val('RANDOMROOM') in ids):
  raise ValueError('Conflicting or unrecognized room numbers')
 return out,tables
