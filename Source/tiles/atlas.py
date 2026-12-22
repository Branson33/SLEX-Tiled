"""Phase 6.0. Build in the game's include directory. All keys are independent of slot order."""
import json,hashlib,sys,re,collections,csv,os
from registry import Registry
from pathlib import Path
from recipes import build
from items import build_items
from terrain import terrain as environment,update_ice
from rooms import build_rooms
here=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def require(ok,msg):
 if not ok:raise ValueError(msg)
def unique_pairs(items):
 d={}
 for k,v in items:
  require(k not in d,'Duplicate JSON key '+k)
  d[k]=v
 return d
def read(p):return json.loads(p.read_text(),object_pairs_hook=unique_pairs)
def digest(data):return sha(json.dumps(data,ensure_ascii=True,sort_keys=True).encode())[:24]
def defs(root,f,pattern):
 return re.findall(r'^#define\s+('+pattern+r')\s+(\d+)\b',(root/'include'/f).read_bytes().decode('latin1'),re.M)
def symbol_list(root):
 counts=dict(defs(root,'rm.h','MAX[PTD]CHARS'))
 n,d,t=[int(counts[k]) for k in ('MAXPCHARS','MAXDCHARS','MAXTCHARS')]
 syms=defs(root,'rm.h','S_\\w+')[:n]
 require([int(i) for _,i in syms]==list(range(n)) and len(set(k for k,i in syms))==n,'Symbol order or names need review')
 return [(('dungeon' if i<d else 'trap' if i<d+t else 'effect'),i,key,'','map','','','','') for i,(key,_) in enumerate(syms)]
def load(root,tsv):
 classes={v:k[2:].lower() for k,v in defs(root,'monsym.h','S_[A-Z0-9_]+')}
 oc={v:k[:-6].lower() for k,v in defs(root,'objclass.h','[A-Z0-9_]+_CLASS')}
 rows=[]
 for line in tsv.read_bytes().decode('cp1252','replace').split('\n'):
  if not line:continue
  kind,idx,name,desc,c,*stats=line.split('\t')
  require(len(stats)==4 and kind in ('monster','object'),'Bad compiled row')
  rows.append((kind,int(idx),name,desc,(classes if kind=='monster' else oc)[c],*stats))
 for kind,f,key in [('monster','pm.h','NUMMONS'),('object','onames.h','NUM_OBJECTS')]:
  n=int(dict(defs(root,f,key))[key])
  require([r[1] for r in rows if r[0]==kind]==list(range(n)),kind+' index mismatch')
 return rows+symbol_list(root)
def key(r):return digest([r[0],r[4],r[3] or r[2]])
def fingerprint(r):return digest([r[0],r[4],r[2],r[3],*r[5:]])
def valid(p):
 require(isinstance(p,str) and re.fullmatch('[A-Z]{256}',p) and len(set(p))>1,'Expected nonblank 16x16 pixels, A-Z')
def pattern(p):
 remap={}
 return bytes(remap.setdefault(c,len(remap)) for c in p)
def legacy(root):
 cfg=read(here/'legacy.json');art=[['ASCII','']];look=collections.defaultdict(list)
 bounds=[(0,'illobj'),(1,'weapon'),(101,'armor'),(190,'ring'),(223,'amulet'),(237,'tool'),(298,'food'),(336,'potion'),(368,'scroll'),(395,'spbook'),(459,'wand'),(492,'coin'),(493,'gem'),(531,'rock'),(533,'ball'),(534,'chain'),(535,'venom')]
 for sheet in ['other','monsters','objects']:
  b=(root/'win/share'/(sheet+'.txt')).read_bytes().replace(b'\r\n',b'\n')
  require(sha(b)==cfg['hashes'][sheet],sheet+' legacy sheet changed. Review offsets and labels before rebinding.')
  for j,(label,body) in enumerate(re.findall(r'# tile \d+ \((.*)\)\s*\{([^}]+)\}',b.decode())):
   pix=''.join(body.split());require(re.fullmatch('[A-P]{256}',pix),'bad legacy sprite')
   if sheet=='monsters':look['monster','',label.casefold()].append(len(art))
   if sheet=='objects':
    family=next(cl for start,cl in reversed(bounds) if j>=start)
    look['object',family,label.split(' / ')[0].casefold()].append(len(art))
   art.append([label,pix])
 require(len(art)==1406,'Legacy count changed')
 return cfg['symbols'],art,look
def duplicates(art):
 groups={}
 for category,func in [('exact',lambda p:p),('palette',pattern)]:
  sets=collections.defaultdict(list)
  for i,(name,p) in enumerate(art[1:],1):sets[func(p)].append(i)
  groups[category]=[v for v in sets.values() if len(v)>1 and (category=='exact' or len({art[i][1] for i in v})>1)]
 return groups
def compile_rows(rows,legacy_data,edits,baseline,itemdata=None,registry=None):
 terrain,art,look=legacy_data
 groups=collections.defaultdict(list);names=collections.defaultdict(list)
 for r in rows:
  groups[key(r)].append(r)
  if r[0]=='monster':names[r[2].casefold()].append(r)
 signatures={k:digest(sorted(map(fingerprint,v))) for k,v in groups.items()}
 require(all(len(set((r[0],r[4],r[3] or r[2]) for r in v))==1 for v in groups.values()),'Key collision')
 snapshot={k:[signatures[k],sorted(r[1] for r in v),v[0][3] or v[0][2]] for k,v in groups.items()}
 update_ice(terrain,art,registry,signatures)
 delta={cat:[] for cat in ['new','retired','changed','moved']}
 if registry is not None:
  # Workshop decisions are carried forward only on an exact definition match.
  for k in groups:
   prev=registry.appearance(k,signatures[k])
   if prev and prev[0] in ('Reviewed','Blocked') and k not in edits:
    edits[k]=dict(signature=signatures[k],pixels=prev[1] or None)
 if baseline:
  for k in sorted(set(snapshot)|set(baseline)):
   if k not in snapshot:delta['retired'].append([k,baseline[k]])
   elif k not in baseline:delta['new'].append([k,snapshot[k]])
   elif baseline[k][0]!=signatures[k]:delta['changed'].append([k,baseline[k],snapshot[k]])
   elif baseline[k][1]!=snapshot[k][1]:delta['moved'].append([k,baseline[k][1],snapshot[k][1]])
 designs=build();designs.update({("map",k):v for k,v in environment().items()});seens={pattern(p) for n,p in art[1:]};ids={};mapping={}
 for (cl,name),pix in designs.items():
  valid(pix);require(pattern(pix) not in seens,'Duplicate or recolored recipe '+name)
  seens.add(pattern(pix));art.append([name,pix]);ids[cl,name]=len(art)-1
 require(isinstance(edits,dict) and set(edits)<=set(groups),'Unknown edit key')
 for k,v in groups.items():
  kind,idx,name,desc,cl,*_=v[0];tile=0;status='Missing'
  if kind in ('monster','dungeon') and (cl,name) in ids:
   tile=ids[cl,name];status='Terrain' if kind=='dungeon' else 'Recipe'
  elif kind in ('monster','object'):
   options=look.get((kind,cl if kind=='object' else '',(desc or name).casefold()),[])
   if kind=='monster' and len(names[name.casefold()])>1 and options:status='Ambiguous'
   elif len(options)==1:tile=options[0];status='Candidate'
   elif len(options)>1:status='Ambiguous'
  elif name in terrain:tile=terrain[name];status='Terrain' if name=='S_ice' else 'Legacy'
  changed=baseline and k in baseline and signatures[k]!=baseline[k][0]
  if registry is not None:
   old=registry.data['primary'].get(k)
   if old:changed=(old[0]!=signatures[k])
   if k in registry.data['pending'] and not old:changed=True
   if changed and registry.safe_shared(k,v,fingerprint):
    changed=False
    registry.events.append(['Shared appearance membership changed',cl,desc or name,k])
   if kind=='monster' and k not in baseline and not old and status=='Candidate':
    status='Missing';tile=0
  if changed:status='Changed';tile=0
  mapping[k]=(tile,status,len(v))
 index,stats=build_items(rows,art,mapping,key,edits,registry.frozen if registry else None)
 if registry:
  pix={p:i for i,(_,p) in enumerate(art) if i}
  for k,v in groups.items():
   if k in edits or v[0][0]=='object':continue
   prior=registry.appearance(k,signatures[k])
   if not prior:continue
   state,p=prior
   if state in ('Trap','Effect') and v[0][0] in ('trap','effect'):continue
   if state in ('Study','Fauna','People','Undead','Myth','Element','Oddity','Portrait','Special','Heritage') and v[0][0]=='monster':continue
   if mapping[k][0] and art[mapping[k][0]][1]==p:continue
   if p and p not in pix:
    pix[p]=len(art);art.append([v[0][3] or v[0][2],p])
   mapping[k]=(pix.get(p,0),state,len(v))
 if itemdata is not None:itemdata.update(index=index,stats=stats)
 if edits:seens.update(pattern(p) for _,p in art[1:])
 for k,v in groups.items():
  tile,status,_=mapping[k];name,desc=v[0][2:4]
  if k in edits:
   e=edits[k];require(isinstance(e,dict) and set(e)=={'signature','pixels'},'Invalid Workshop decision')
   require(e['signature']==signatures[k],'Stale decision for '+name)
   p=e['pixels']
   if p is None:tile=0;status='Blocked'
   else:
    valid(p)
    if not tile or art[tile][1]!=p:
     require(pattern(p) not in seens,'Duplicate or recolor rejected: '+name)
     seens.add(pattern(p));art.append([desc or name,p]);tile=len(art)-1
    status='Reviewed'
  mapping[k]=(tile,status,len(v))
 return mapping,signatures,snapshot,delta
def emit(root,tsv,dest,base,edits,registry=None):
 dest.mkdir(exist_ok=True,parents=True)
 rows=load(root,tsv);data=legacy(root);art=data[1]
 itemdata={}
 mapping,sigs,snapshot,delta=compile_rows(rows,data,edits,base,itemdata,registry)
 index=itemdata['index']
 # Apply the final override to each index separately, even for shared descriptions.
 for r in rows:
  if r[0]!='object':continue
  t,state,_=mapping[key(r)]
  meta=index[r[1]]
  if state!='Item':
   meta['known']=None
   meta['visible']=dict(meta['visible'],tile=t,basis=state,inks='',form=state)
   if t:
    from items import size
    p=art[t][1]
    meta['visible']['extent']=size(p)
    meta['visible']['inks']=''.join(c for c,_ in collections.Counter(p.replace('M','')).most_common(3))
    meta['visible'].pop('review',None)
 from relics import build_relics
 relicfile=tsv.with_name('artifacts.tsv')
 require(relicfile.is_file(),'Artifact export missing')
 relics=build_relics(rows,art,index,relicfile,registry.frozen if registry else None)
 (dest/"artifacts.json").write_text(json.dumps(relics))
 rooms,(rb,ra)=build_rooms(root,art)
 if registry:registry.apply_rooms(rooms,(rb,ra),art)
 (dest/"rooms.json").write_text(json.dumps(rooms,indent=2))
 from monster.collection import apply
 apply(rows,art,mapping,sigs,registry,key)
 from monster.prepare13 import assign
 assign(root,dest,rows,art,mapping,sigs,registry,key)
 # Keep every existing tile number stable. Resolve hazards by the symbol
 # from rm.h so upstream insertions cannot shift an adjacent picture.
 import trapart,effects
 specials={'trap':trapart.drawings(),'effect':effects.drawings()}
 by_symbol={}
 for r in rows:
  kind,slot,sym=r[:3]
  if kind not in ('trap','effect','dungeon'):continue
  k=key(r);t,state,shared=mapping[k]
  if kind in specials and state not in ('Blocked','Changed','Reviewed') and not t:
   image=specials[kind].get(sym)
   if image:
    valid(image)
    t=len(art);art.append([sym,image]);mapping[k]=(t,kind.title(),shared)
  by_symbol[sym]=t
 fx=effects.runtime(art,by_symbol)
 (dest/'effects.json').write_text(json.dumps(fx))
 summary=collections.defaultdict(collections.Counter)
 output=[];arrays=dict(tileTerrain=[],tileMon=[],tileObj=[],tileNamed=[],tileRelic=[a["tile"] for a in relics] or [0],relicType=[a["slot"] for a in relics] or [0],relicHue=[int(a.get("explicit",False)) for a in relics] or [0])
 arrays.update(fx)
 for r in rows:
  kind,i,n,d,c,*stats=r;k=key(r);t,state,shared=mapping[k]
  arr=arrays[{'monster':'tileMon','object':'tileObj'}.get(kind,'tileTerrain')]
  require(len(arr)==i and 0<=t<len(art),'Unexpected slot or sprite ID')
  arr.append(t);summary[kind][state]+=1
  if kind=='object':
   meta=index[i]
   arrays['tileNamed'].append(meta['known']['tile'] if meta['known'] else 0)
  output.append([kind,i,n,d,c,k,sigs[k],t,state,shared,*stats])
 header='kind slot name appearance family key signature tile status sharing size_or_material color level speed'.split()
 with (dest/'catalog.tsv').open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f,delimiter='\t');w.writerow(header);w.writerows(output)
 (dest/'items.json').write_text(json.dumps(index))
 # Capture the unmodified source before painting. This keeps all prior
 # protection checks in force for edits, source changes and frozen art.
 if registry:
  (dest/'art.json').write_text(json.dumps(art))
  registry.capture(dest,edits=edits)
  registry.save(dest/'underpainting.json.gz')
 from mural import Edition
 edition=Edition(art)
 edition.apply(rows,mapping,key,index,relics,rooms,fx)
 edition.save(dest)
 (dest/'items.json').write_text(json.dumps(index))
 (dest/'artifacts.json').write_text(json.dumps(relics))
 dup=duplicates(art)
 result=dict(items=itemdata['stats'],artifacts=sum(1 for a in relics if a["tile"]),slots=len(rows),keys=len(mapping),sprites=len(art)-1,distinct=len(set(p for n,p in art[1:])),summary=summary,duplicate_groups={k:len(v) for k,v in dup.items()},changes={k:len(v) for k,v in delta.items()})
 for file,value in [('snapshot',snapshot),('changes',delta),('duplicates',dup),('summary',result),('art',art)]:
  (dest/(file+'.json')).write_text(json.dumps(value,sort_keys=True,indent=2 if file=='summary' else None))
 if registry:
  display=Registry().capture(dest,seed=True,edits=edits)
  display.save(dest/'registry.json.gz')
  (dest/'preservation.json').write_text(json.dumps(dict(saved=registry.preserved,events=registry.events,stored_images=len(display.data['images']),layer='source'),indent=2))
  (dest/'decisions.json').write_text(json.dumps(edits,sort_keys=True))
 require(art[665][0]=='human' and art[1168][0]=='corpse','Special tile index changed')
 import grip
 with open('classic.h','w') as f:
  grip.emit(f,index,len(art),relics,edition.equipped)
  for name,values in arrays.items():
   print('static const int '+name+'[]={',file=f)
   for i in range(0,len(values),128):print(','.join(map(str,values[i:i+128]))+',',file=f)
   print('};',file=f)
  for label,values in [('roomBase',rb),('roomAccent',ra)]:
   print('static const int '+label+'[]={'+','.join(map(str,values))+'};',file=f)
  floor=next(i for kind,i,n,*_ in rows if kind=='dungeon' and n=='S_room')
  print('#define ROOM_FLOOR_ID',arrays['tileTerrain'][floor],file=f)
  print('#define TILED_ROOM_MAX',len(rb)-1,file=f)
  print('#define TILED_ROOM_COUNT',sum(bool(t) for t in rb),file=f)
  print('#define TILED_DUNGEON_COUNT',sum(1 for r in rows if r[0]=='dungeon'),file=f)
  for symbol in ['S_vwall','S_trwall','S_darkroom','S_corr','S_litcorr','S_upstair','S_dnstair']:
   print('#define TILED_'+symbol,next(i for kind,i,n,*_ in rows if kind=='dungeon' and n==symbol),file=f)
  print('#define HERO_TILE 665\n#define BODY_TILE (tileObj[CORPSE])',file=f)
 with open('art.h','w') as f:
  print('static const char artwork[][257]={"",',file=f)
  for _,p in art[1:]:print('"'+p+'",',file=f)
  print('};',file=f)
 template=here/'workshop.html'
 if template.exists():
  payload=json.dumps([output,art,dup,result],separators=(',',':')).replace('<','\\u003c')
  (dest/'SLEX-Workshop.html').write_text(template.read_text().replace('/*PAYLOAD*/',payload))
 print(json.dumps(result))
if __name__=='__main__':
 root=Path(sys.argv[1]);tsv=Path(sys.argv[2]) if len(sys.argv)>2 else here/'entities.tsv'
 prior=Path(os.environ.get('SLEX_PRIOR',here.parent/'Audit'))
 registry=Registry(prior,master=True)
 decisions=read(here/'decisions.json')
 if os.environ.get('SLEX_EDITS'):
  incoming=read(Path(os.environ['SLEX_EDITS']))
  require(isinstance(incoming,dict),'Invalid decisions file')
  decisions.update(incoming)
 emit(root,tsv,Path(sys.argv[3]) if len(sys.argv)>3 else Path('workshop'),registry.prior,decisions,registry)
