"""Versioned, content-addressed source sprites, independent of game and atlas ordinals."""
import csv, gzip, hashlib, json, re
from collections import Counter,defaultdict
from pathlib import Path

def check(ok,msg):
    if not ok:raise ValueError(msg)

def encode(data):
    return json.dumps(data,sort_keys=True,ensure_ascii=True,separators=(',',':'))

def sha(s):return hashlib.sha256(s.encode('ascii')).hexdigest()

def sprite(kind,family,label,other=''):
    return encode([kind,family,label,other])

def read(path):return json.loads(path.read_text(encoding='utf-8'))

def table(path):
    with path.open(newline='',encoding='utf8') as f:
        yield from csv.DictReader(f,delimiter='\t')

def ident(r):
    return r['appearance'] or r['name']

def new_state():
    return dict(schema=1,primary={},images={},details={},rooms={},members={},pending={})

class Registry:
    def __init__(self,folder=None,master=False):
        self.data=new_state()
        self.prior={}
        self.events=[]
        self.shared=set()
        self.preserved=Counter()
        self.parent=Path(folder) if folder else None
        if folder:
            p=self.parent/'registry.json.gz'
            plates=self.parent/'underpainting.json.gz'
            if master:
                if (self.parent/'mural-summary.json').exists() and not plates.exists():
                    raise ValueError('Missing source plates for previously illustrated atlas')
                if plates.exists():p=plates
            if p.exists():
                with gzip.open(p,'rt',encoding='ascii') as f:self.data=json.load(f)
                check(self.data['schema']==1,'Unsupported registry version')
                for code,pixels in self.data['images'].items():
                    check(re.fullmatch('[A-Z]{256}',pixels) and sha(pixels)==code,'Damaged sprite registry')
            else:
                self.capture(self.parent,seed=True)
            self.prior=read(self.parent/'snapshot.json')
    def save(self,path):
        with path.open('wb') as target:
            with gzip.GzipFile(filename='',fileobj=target,mode='wb',mtime=0,compresslevel=5) as out:
                out.write(encode(self.data).encode('ascii'))
    def pixels(self,h):
        return self.data['images'][h] if h else ''
    def frozen(self,kind,family,label,other=''):
        entry=self.data['details'].get(sprite(kind,family,label,other))
        if entry:return dict(entry[1],pixels=self.pixels(entry[0]))
    def appearance(self,key,signature):
        value=self.data['primary'].get(key)
        if value and (signature==value[0] or key in self.shared):
            return value[1],self.pixels(value[2])
    def safe_shared(self,k,rows,fingerprint):
        # Adding another kind of gray stone must not unbind every existing
        # gray stone. Never renew a manual decision on a changed signature.
        prev=self.data['primary'].get(k)
        if not prev or prev[1]!='Item' or not rows[0][3] or rows[0][0]!='object':return False
        old=Counter(self.data['members'].get(k,[]));new=Counter(fingerprint(r) for r in rows)
        if not old or not (old<=new or new<=old) or old==new:return False
        self.shared.add(k)
        return True
    def capture(self,path,seed=False,edits=None):
        edits=edits or {}
        d=self.data
        art=read(path/'art.json')
        items=read(path/'items.json')
        objects={}
        cache={}
        def intern(tile):
            if not tile:return ''
            if tile not in cache:
                check(0<tile<len(art),'Invalid artwork reference')
                p=art[tile][1]
                check(re.fullmatch('[A-Z]{256}',p),'Invalid saved artwork')
                code=sha(p)
                d['images'][code]=p
                cache[tile]=code
            return cache[tile]
        seen=set()
        def record(k,value,layer,extra=None):
            if not value or not value['tile']:return
            code=intern(value['tile'])
            old=d['details'].get(k)
            if old:
                if old[0]!=code:
                    if layer=='artifact' and extra and old[1].get('appearance')!=extra['appearance']:
                        self.events.append(['Artifact base appearance changed',value['label']])
                    else:raise ValueError('Locked sprite changed unexpectedly: '+k)
                elif not seed:self.preserved[layer]+=1
            fields={k:v for k,v in value.items() if k not in ('id','tile','slot','pixels')}
            fields.update(extra or {})
            d['details'][k]=[code,fields]
        members=defaultdict(list)
        for r in table(path/'catalog.tsv'):
            k,signature,state=r['key'],r['signature'],r['status']
            kind,f,label=r['kind'],r['family'],ident(r)
            code=intern(int(r['tile']))
            if kind=='object':
                i=int(r['slot']);objects[i]=r
                if state=='Item':
                    a=items[str(i)]
                    if k not in seen:record(sprite('visible',f,label),a['visible'],'visible')
                    record(sprite('known',f,r['name'],label),a.get('known'),'known')
                    if r['appearance']:
                        values=[kind,f,r['name'],r['appearance']]+[r[t] for t in ['size_or_material','color','level','speed']]
                        members[k].append(hashlib.sha256(json.dumps(values,ensure_ascii=True,sort_keys=True).encode()).hexdigest()[:24])
            if k in seen:continue
            seen.add(k)
            old=d['primary'].get(k)
            if state=='Changed':
                d['pending'][k]=signature
                self.events.append(['Changed definition needs review',kind,label,k])
                continue
            d['pending'].pop(k,None)
            if old and old[0]==signature and k not in edits:
                check(old[2]==code,'Primary artwork drift: '+label)
                if code and not seed:self.preserved[kind]+=1
            if code or state=='Blocked':d['primary'][k]=[signature,state,code]
        d['members'].update(members)
        for a in read(path/'artifacts.json')[1:]:
            r=objects.get(a['slot'])
            if r and a['tile']:
                record(sprite('artifact',r['family'],a['label'],r['name'] or r['appearance']),a,'artifact',{'appearance':ident(r)})
        for key,room in read(path/'rooms.json').items():
            images=[intern(x) for x in room['tiles']]
            if key in d['rooms']:
                check(images==d['rooms'][key], 'Room design changed unexpectedly: '+key)
                if images and not seed:self.preserved['room']+=1
            d['rooms'][key]=images
        return self
    def apply_rooms(self,rooms,tables,art):
        lookup={p:i for i,(_,p) in enumerate(art) if i}
        for key,room in rooms.items():
            old=self.data['rooms'].get(key)
            if not old:continue
            check(len(old)==len(room['tiles']),'Room visibility changed: '+key)
            for j,h in enumerate(old):
                p=self.pixels(h)
                if p not in lookup:
                    lookup[p]=len(art);art.append([key,p])
                tables[j][room['id']]=room['tiles'][j]=lookup[p]
