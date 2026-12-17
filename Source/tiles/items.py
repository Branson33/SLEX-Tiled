"""Stable visible-slot item art. Icon generation is an offline build operation."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib,importlib,re,functools
from pigment import colors,color_words,SWATCH,HEX
from item_fallback import provisional,detailing,signature
modules={'weapon':'gear','chain':'gear','ball':'gear','armor':'equipment','scroll':'bindery','spbook':'bindery','amulet':'jewels','implant':'jewels','ring':'jewels','wand':'alchemy','gem':'alchemy','potion':'alchemy'}
def family_module(f):return modules.get(f,'supplies')
def draw(f,name,pa,seed):
 return importlib.import_module(family_module(f)).draw(f,name,list(pa),seed)
def code(s):return int.from_bytes(hashlib.sha256(s.encode('utf-8')).digest()[:8],'big')
def details(f,label):
 low=label.casefold()
 if f=='scroll':return 'inscription'
 if re.search(r'\b(giant|huge|jumbo|oversized|colossal|enormous|gigantic|massive|titanic)\b',low):return 'oversized'
 if re.search(r'\b(tiny|miniature|mini|small|little)\b',low):return 'small'
 if re.search(r'\b(large|broad|great|bulky|wide)\b',low):return 'large'
 return ''
def common(group,idx):
 vals=Counter(int(r[idx]) for r in group)
 # Do not let equal appearance names leak the hidden effect.
 return min(vals,key=lambda c:(-vals[c],c))
def repair(p,pa):
 # Integrate any missing accent into the interior, favoring neighboring
 # primary-colored pixels and protecting highlights, edges and negative space.
 if not pa:return p
 b=list(p);n=256-b.count('M')
 minimum=[min(10,max(3,n//4))]+[min(5,max(2,n//(3*len(pa))))]*(len(pa)-1)
 counts=Counter(b);keep=dict(zip(pa,minimum))
 for z,target in enumerate(pa):
  if counts[target]>=minimum[z]:continue
  cand=[]
  for i,c in enumerate(b):
   if c=='M' or c==target:continue
   x=i%16;y=i//16
   adj=[b[i+t] if 0<=i+t<256 and (i+t)//16==y+(1 if t==16 else -1 if t==-16 else 0) else 'M' for t in (-1,1,16,-16)]
   score=(4-adj.count('M'))*4+adj.count(target)*4-(c in 'AN')*4-abs(x-7)-abs(y-(6+z*2))
   cand.append((-score,i))
  for _,i in sorted(cand):
   c=b[i]
   if counts[c]<=keep.get(c,0):continue
   b[i]=target;counts[c]-=1;counts[target]+=1
   if counts[target]>=minimum[z]:break
 return ''.join(b)
def painted_inks(p,pa):
 # Some hand-drawn props have natural colors instead of their ANSI cue.
 # Report only pigments actually present in the final sprite.
 ink=''.join(c for c in pa if c in p)
 if not ink:
  tones=Counter(c for c in p if c not in 'MA')
  ink=tones.most_common(1)[0][0] if tones else 'A'
 return ink
def size(p):
 pts=[(i%16,i//16) for i,c in enumerate(p) if c!='M']
 return (*[max(axis)-min(axis)+1 for axis in zip(*pts)],len(pts))
def key_for(f,label):return f+'\0'+label
def describe(f,label,group):
 mat=common(group,5);src=common(group,6)
 pa,why=colors(f,label,src,mat)
 return pa,why,src,mat
def candidate(f,label,pa,why,trial):
 return _candidate(f,label,tuple(pa),why,trial)
@functools.lru_cache(maxsize=24000)
def _candidate(f,label,pa,why,trial):
 seed=code(key_for(f,label)+'\0'+str(trial))
 p,form=draw(f,label,pa,seed)
 if not isinstance(p,str) or not re.fullmatch('[A-Z]{256}',p) or not form or len(set(p))<2:raise ValueError((f,label,form,'bad pixels'))
 if why=='label':
  p=repair(p,pa)
  if not all(p.count(c)>=2 for c in pa):raise ValueError((label,f,pa,'missing color'))
 return p,form
def known_label(r):
 f,n,d=r[4],r[2],r[3]
 if not n or not d or n==d:return ''
 if f not in ('weapon','armor','tool','gem','venom'):return ''
 # Keep the underlying physical appearance when the true name is solely an effect.
 if f=='gem':
  if d=='gray' and (color_words(f,n) or 'stone' in n.lower()):return n
  return ''
 if f=='venom':return n if n in ('tail spikes','ice block') else ''
 if f=='tool':
  if any(t in n.casefold() for t in ('lightsaber','large box','lamp','key','candle','whistle','chest','sack','bag','instrument','horn','flute','drum','leash','harp','box')):return n
  return ''
 if f=='weapon':
  if color_words(f,n) or details(f,n):return n if re.search('sword|dagger|staff|arrow|spear|mace|blade|axe|pole|whip|bow|club|hammer|saber|lance|sickle|flail|bolt|shield|talon',n.lower()) else n+' '+d
  return ''
 if f=='armor' and (color_words(f,n) or details(f,n) or 'heels' in n.lower()):
  if 'dragon' in n.lower():return ''
  return n if re.search('shoe|boot|glove|helm|cloak|gauntlet|shirt|robe|armor|mail|shield|dress|hat|heel|coat|suit|cap|vest|jack',n.lower()) else n+' '+d
 return ''

# Supplies use a finite set of hand-drawn shapes. In a new release an
# unrecognized adjective may precede a familiar noun ("tarnished key").
_SUPPLIES={'food','tool','venom','coin','rock','illobj'}
_FAMILIES=set(modules)|_SUPPLIES
_RENDER_ERRORS=(ValueError,KeyError,IndexError)
def related_shape(f,label):
 if f not in _SUPPLIES:return ''
 from supplies import FOOD,TOOLS
 names=set(FOOD if f=='food' else TOOLS if f=='tool' else ())
 synonyms={'tool':{'sack':'bag','bag':'bag','key':'key','box':'wooden box','container':'wooden container',
                   'kit':'wooden box','chest':'chest','horn':'horn','pick':'pick-axe','pickaxe':'pick-axe',
                   'goggles':'night vision goggles','camera':'expensive camera','fist':'powerfist'},
           'rock':{'rock':'boulder'},'venom':{'venom':'splash of venom'},
           'coin':{'coin':'gold piece','piece':'gold piece'},
           'food':{'ration':'food ration','cake':'digestion cake','cookie':'fortune cookie','pie':'cream pie',
                   'peach':'white peach','potato':'baked sweet potato','leaf':'eucalyptus leaf'}}
 aliases=synonyms.get(f,{})
 head=label.casefold().split(' of ',1)[0].strip()
 for noun in sorted(names|set(aliases),key=lambda n:(-len(n),n)):
  if head==noun or head.endswith(' '+noun):return aliases.get(noun,noun)
 return ''

def frozen_art(frozen,kind,family,label,other=''):
 # The lookup key never contains a source slot or sprite index. Keep only
 # drawing data. In particular, a cached ID must never select a current row.
 if frozen is None:return None
 old=frozen(kind,family,label,other)
 if old is None:return None
 pixels=old['pixels']
 if not isinstance(pixels,str) or not re.fullmatch('[A-Z]{256}',pixels) or len(set(pixels))<2:
  raise ValueError(('Invalid frozen sprite',kind,family,label))
 keep=('form','inks','extent','review','explicit','appearance') if kind=='artifact' else ('form','inks','extent','review','basis','scale')
 return pixels,{k:old[k] for k in keep if k in old}

def _missing(label,reason):
 return dict(tile=0,label=label,basis='Missing',form='ASCII',inks='',extent=[],scale='',review=reason)

def _review(f,label,form):
 # The last branches of these renderers use a default sword and shirt.
 if (f=='weapon' and form=='Sword' and not re.search('sword|blade|saber|sabre|katana|scimitar|cutlass',label,re.I)
    or f=='armor' and form=='Tunic' and not re.search('tunic|shirt|vest|jacket|jersey|top|blouse|suit',label,re.I)):
  return 'Estimated shape from item family'
 return ''

def glove_alias(r):
 # The official 2.99 release and current master use different true names
 # for this one physical item. Never extend a rename to unrelated gloves
 # or to a changed material, color, appearance or item class.
 if r[2:] not in (('gauntlets','odd pair of gloves','armor','11','3','0','0'),
                  ('robust gauntlets','odd pair of gloves','armor','11','3','0','0')):
  return ''
 return 'robust gauntlets' if r[2]=='gauntlets' else 'gauntlets'

def build_items(rows,art,mapping,binding,edits,frozen=None):
 groups=defaultdict(list)
 for r in rows:
  if r[0]=='object':groups[binding(r)].append(r)
 initial=len(art)
 seen={};metadata={};assigned={};index={};reused=Counter()
 # Reserve all existing designs first, even if a new appearance sorts before
 # one. Then emit in the original ordering so unchanged builds are identical.
 saved={};reserved=set()
 patterns={signature(p) for _,p in art[1:]} if frozen else set()
 def reserve(key,kind,f,label,other=''):
  old=frozen_art(frozen,kind,f,label,other)
  if old:
   saved[key]=old
   reserved.add(old[0])
   patterns.add(signature(old[0]))
 ordered=sorted((r for r in rows if r[0]=='object'),key=lambda r:(r[4],r[2],r[3]))
 for k,g in groups.items():
  r=g[0]
  if (len(g)==1 and mapping[k][1]=='Changed' and glove_alias(r) and k not in edits
      and frozen and frozen('visible',r[4],r[3],'') and
      frozen('artifact',r[4],'Gauntlets of Slaying',glove_alias(r))):
   mapping[k]=(0,'Item',1)
  if mapping[k][1]!='Changed':reserve(('visible',k),'visible',r[4],r[3] or r[2])
 alts={}
 for r in ordered:
  k=binding(r);i=r[1]
  if k in edits or mapping[k][1]=='Changed':continue
  alt=known_label(r)
  if r[2] and r[3] and r[2]!=r[3]:
   reserve(('known',i),'known',r[4],r[2],r[3])
  if alt or ('known',i) in saved:alts[i]=alt or r[2]
 def assign(f,label,group,key):
  old=saved.get(key)
  if old:
   p,ans=old
   ans=dict(ans,label=label)
   cache=('saved',f,label,p)
  else:
   if not label.strip():return _missing(label,'Missing appearance and name')
   pa,why,src,mat=describe(f,label,group)
   if key[0]=='known' and f in ('armor','weapon','tool'):
    # Identifying an item does not discard its visible physical color.
    desc=group[0][3]
    if desc and (why!='label' or label.startswith('dark elven ') or label=='ice shield'):
     physical=color_words(f,desc)
     if physical:pa,why=physical,'label'
   cache=('new',f,label,tuple(pa))
  if cache in assigned:return assigned[cache]
  if not old:
   model=label
   review='Unrecognized source color' if why=='estimated' else ''
   # Never pass a future class into the supplies dictionary. A noun in a
   # different family must not select an unrelated object of the same name.
   estimated=f not in _FAMILIES
   if estimated:review='Unknown item class '+f
   for trial in range(64):
    seed=code(key_for(f,label)+'\0detail'+str(trial))
    if not estimated:
     try:p,form=candidate(f,model,pa,why,trial)
     except _RENDER_ERRORS:
      noun=related_shape(f,label)
      if noun and noun!=model:
       model=noun;review='Estimated shape from '+noun
       continue
      estimated=True
      review='Estimated shape from '+f+' class'
    if estimated:p,form=provisional(f,pa,seed)
    # Some fixed props have only one pose. Add a real surface detail if
    # that drawing already belongs to another appearance, never a recolor.
    if estimated or trial>=12:p=detailing(p,seed)
    if why=='label' and (estimated or trial>=12):
     p=repair(p,pa)
     if min(p.count(c) for c in pa)<2:continue
    # A physical candle, leash, etc. can look exactly the same once
    # identified. Do not carve an artificial mark to distinguish its effect.
    if key[0]=='known' and p==art[metadata[binding(group[0])]['tile']][1]:
     return None
    if p in seen or p in reserved:continue
    if frozen and signature(p) in patterns:continue
    break
   else:
    return _missing(label,'No distinct matching '+f+' design')
   if frozen is not None:review=review or _review(f,label,form)
   patterns.add(signature(p))
   ans=dict(form=form,label=label,inks=painted_inks(p,pa),basis=why,extent=size(p),scale=details(f,label))
   if review:ans['review']=review
  if p in seen:
   i=seen[p];reused[f]+=1
  else:
   i=len(art);art.append([label+' · '+f,p]);seen[p]=i
  ans['tile']=i
  assigned[cache]=ans
  return ans
 for k,g in sorted(groups.items()):
  r=g[0];f=r[4];label=r[3] or r[2]
  if mapping[k][1]=='Changed':
   mapping[k]=(0,'Changed',len(g))
   metadata[k]=_missing(label,'Appearance data changed')
   continue
  meta=assign(f,label,g,('visible',k))
  metadata[k]=meta
  mapping[k]=(meta['tile'],'Item' if meta['tile'] else 'Missing',len(g))
 for r in ordered:
  k=binding(r);i=r[1];m=metadata[k]
  special=assign(r[4],alts[i],[r],('known',i)) if i in alts and m['tile'] else None
  if special and special['tile']==m['tile']:special=None
  index[i]=dict(visible=m,known=special)
 return index,dict(visible_keys=len(groups),new_pixel_patterns=len(art)-initial,appearance_tiles=len({v['tile'] for v in metadata.values() if v['tile']}),known_alternates=sum(bool(m['known'] and m['known']['tile']) for m in index.values()),shared_identical=dict(reused))
