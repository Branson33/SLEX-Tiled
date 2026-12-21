"""Compile the 16x16 art pass after resolving identities and Workshop edits.

The locked source registry remains separate. All painting starts from those
pixels, never from a previously lit tile. Archived slots do not participate
in gameplay and keep their original artwork for historical comparisons.
"""
import gzip
import json
import re
from collections import Counter,defaultdict

import mural_scene as scene
from registry import sha
from pigment import color_words
from items import size,painted_inks,repair
from item_fallback import signature
from monster.audit import variants
from monster.silhouette import Index


def result(value,p):
    if value is None:return p,''
    if isinstance(value,tuple):q,label=value
    else:q,label=value,''
    if not isinstance(q,str) or not re.fullmatch('[A-Z]{256}',q) or not q.strip('M'):
        raise ValueError('Invalid 16x16 plate '+str(label))
    return q,label


def by_family(*artists):
    out={}
    for artist in artists:
        for f in sorted(artist.FAMILIES):
            if f in out:raise ValueError('Duplicate art rules for '+f)
            out[f]=artist
    return out


def masks(p):
    return tuple(v for v,_ in variants(p))


def model_key(r):
    return r[0],r[4],r[3] or r[2]


def relief(p,protect=''):
    # Diagonal highlights on convex surfaces and cool rim light along
    # exposed edges. Do not move the outline or erase named pigments.
    b=list(p)
    keep=Counter(p)
    dim=dict(N='Z',Z='P',P='R',Q='R',O='Q',X='K',D='Y',U='S',B='V',
             W='V',G='F',L='K',K='J',T='S',C='Y',H='X')
    for i,v in enumerate(p):
        if v=='M' or keep[v]<=(2 if v in protect else 1):continue
        x=i%16
        l=p[i-1] if x else 'M'
        r=p[i+1] if x<15 else 'M'
        up=p[i-16] if i>=16 else 'M'
        down=p[i+16] if i<240 else 'M'
        if v=='A' and up=='M' and l=='M' and r=='A' and down not in 'AM':
            c='R'
        elif up in 'AM' and (l in 'AM' or r==v and down==v):
            c=scene.GLINT.get(v,{'O':'N','Z':'N','G':'H'}.get(v,v))
        elif down in 'AM' and r!=v and up==v:c=dim.get(v,v)
        else:continue
        if c!=v:b[i]=c;keep[v]-=1
    return ''.join(b)


def moonlight(p):
    # On nearly black creatures, light a few connected runs along the
    # upper contour. Keep the outline, every pigment and the dark body.
    marks=sum(p.count(c) for c in 'BCGHILNOQTUWXZ')
    if marks>=8 or p.count('A')+p.count('R')<32:
        return p
    keep=Counter(p)
    ink=list(p)
    for i,c in enumerate(p):
        if c not in 'RP' or keep[c]<=2:continue
        if i>=16 and p[i-16] not in 'MA':continue
        if not (i%16 and p[i-1] in 'RP' or i%16<15 and p[i+1] in 'RP'):continue
        ink[i]='Z' if c=='P' else 'P'
        keep[c]-=1
        marks+=1
        if marks>=12:break
    return ''.join(ink)


class Edition:
    def __init__(self,art):
        self.art=art
        self.sources=[p for _,p in art]
        self.trace={}
        self.equipped={}
        self.counters=Counter()
        self.patterns={signature(p) for p in self.sources[1:]}

    def record(self,t,kind,design,q):
        p=self.sources[t]
        if t in self.trace:
            if self.art[t][1]!=q:raise ValueError('Inconsistent assignment for '+str(t))
            return
        if not re.fullmatch('[A-Z]{256}',q) or not q.strip('M'):
            raise ValueError('Malformed '+kind+' tile '+str(t))
        self.trace[t]=(kind,design,sha(p),sha(q))
        self.art[t][1]=q
        self.counters[kind,'changed' if p!=q else 'retained']+=1

    def monsters(self,records):
        import mural_folk,mural_myth,mural_strange,mural_wild
        painters=by_family(mural_folk,mural_myth,mural_strange,mural_wild)
        # Reserve every base outline, including unchanged Workshop drawings.
        # A proposed new pose must also be independent of all earlier new
        # poses. Order by durable identity, never by monster or sprite ID.
        index=Index(2*len(records)+sum(entry[0]=='workshop' for entry in self.trace.values()))
        for t,_,_ in records:index.add(t,masks(self.sources[t]))
        for t,(category,*_) in list(self.trace.items()):
            if category=='workshop' and self.art[t][1].strip('M'):
                index.add(t,masks(self.art[t][1]))
        import mural_portraits,mural_zoo,mural_legends,mural_rare,mural_people
        portraits={}
        for source in (mural_portraits,mural_zoo,mural_legends,mural_rare,mural_people):
            for identity,painting in source.PORTRAITS.items():
                if identity in portraits:raise ValueError('Two portraits for '+str(identity))
                portraits[identity]=painting
        def priority(entry):
            t,r,status=entry
            pair=r[4],r[2]
            unique=(pair in portraits or pair in mural_wild.PLATES or pair in mural_folk._PLATES or
                    (r[4],r[2].casefold()) in mural_myth._STUDIES)
            return not unique,status not in ('Candidate','Heritage','Study'),model_key(r)
        for t,r,status in sorted(records,key=priority):
            if t in self.trace:continue
            _,_,name,_,family,*stats=r
            p=self.sources[t]
            artist=painters.get(family)
            if not artist:
                self.record(t,'monster','unclassified',p)
                continue
            # The compiled host uses VIDEOSHADES, Windows uses normal black.
            stats[1]={"8":"0","0":"8"}.get(stats[1],stats[1])
            params=family,name,p,tuple(stats)
            chosen=None
            attempts=8 if artist in (mural_folk,mural_strange,mural_myth,mural_wild) else 1
            for trial in range(attempts):
                if (family,name) in portraits:value=portraits[family,name]
                elif artist is mural_strange:value=artist.paint(*params,status,trial)
                elif artist in (mural_folk,mural_myth,mural_wild):value=artist.paint(*params,trial)
                else:value=artist.paint(*params)
                q,label=result(value,p)
                if q==p:break
                if all((u=='M')==(v=='M') for u,v in zip(p,q)):
                    chosen=q,label or 'modeled light'
                    break
                shape=masks(q)
                if any(k!=t for k,score in index.scores(shape,920)):
                    if (family,name) in portraits:raise ValueError('Check silhouette of '+name)
                    self.counters['monster','rejected poses']+=1
                    continue
                index.add(t,shape)
                chosen=q,label or 'new pose'
                break
            if chosen is None:
                if artist in (mural_folk,mural_myth):q,label=result(artist.fallback(*params),p)
                else:q,label=relief(p),'modeled light'
                chosen=q,label
            individual=((family,name) in portraits or
                        (family,name) in mural_wild.PLATES and chosen[0]==mural_wild.PLATES[family,name][0] or
                        (family,name) in mural_folk._PLATES and chosen[1]==mural_folk._PLATES[family,name][0] or
                        (family,name.casefold()) in mural_myth._STUDIES and
                        chosen[1]==mural_myth._STUDIES[family,name.casefold()][0])
            label=('Individual · ' if individual else '')+chosen[1]
            self.record(t,'monster',label,chosen[0] if individual else moonlight(chosen[0]))

    def objects(self,bindings):
        import mural_treasure,mural_gear
        painters=by_family(mural_treasure,mural_gear)
        for t,(kind,f,label,base,meta) in sorted(bindings.items(),key=lambda a:a[1][:4]):
            if t in self.trace:continue
            p=self.sources[t]
            artist=painters.get(f)
            if not artist:
                self.record(t,kind,'unclassified',p)
                continue
            hues=(meta['inks'] if kind=='known' and meta['basis']=='label' else
                  color_words('artifact' if kind=='artifact' else f,label))
            chosen=None
            for trial in range(48):
                equipped=[]
                args=(f,label,base,p,meta,kind,trial)
                value=(artist.paint(*args,in_hand=equipped) if artist is mural_gear
                       else artist.paint(*args))
                q,desc=result(value,p)
                if q==p:break
                if any(q.count(c)<2 for c in hues):
                    q=repair(q,hues)
                    if any(q.count(c)<2 for c in hues):continue
                key=signature(q)
                if key in self.patterns:
                    self.counters[kind,'rejected patterns']+=1
                    continue
                chosen=q,desc
                if equipped:self.equipped[t]=equipped[0]
                break
            if chosen is None:
                q=relief(p,hues)
                if signature(q) in self.patterns:q=p
                chosen=q,''
            q,desc=chosen
            if desc:meta['form']=desc
            self.patterns.add(signature(q))
            meta['extent']=size(q)
            meta['inks']=painted_inks(q,hues or meta['inks'])
            self.record(t,kind,desc or 'modeled light',q)

    def apply(self,rows,mapping,key,items,relics,rooms,fx):
        monsters=[]
        objects={}
        bindings={}
        for r in rows:
            kind,i,name,desc,f=r[:5]
            t,status,_=mapping[key(r)]
            if kind=='object':objects[i]=(f,name or desc)
            if not t:continue
            if status=='Reviewed':
                self.record(t,'workshop','custom',self.sources[t])
                continue
            if kind=='monster':
                monsters.append((t,r,status))
            elif kind=='object':
                for layer,m in items[i].items():
                    if m and m['tile']:
                        choice=layer,f,m['label'],desc if layer=='known' else '',m
                        prev=bindings.get(m['tile'])
                        # A key may serve both an appearance and several
                        # identifications. The appearance always wins.
                        if not prev or (layer!='visible',choice[1:4])<(prev[0]!='visible',prev[1:4]):
                            bindings[m['tile']]=choice
            elif kind in ('dungeon','effect','trap'):
                s=name.removeprefix('S_')
                q={'dungeon':scene.terrain,'effect':scene.effect,'trap':scene.hazard}[kind](s,self.sources[t])
                self.record(t,kind,s,q)
        for a in relics[1:]:
            if not a['tile']:continue
            f,base=objects[a['slot']]
            bindings[a['tile']]=('artifact',f,a['label'],base,a)
        for room in rooms.values():
            for accent,t in enumerate(room['tiles']):
                if t not in self.trace:self.record(t,'room',room['style'],scene.floor(self.sources[t],accent))
        for arr in fx.values():
            for t in arr:
                if t and t not in self.trace:
                    name=self.art[t][0]
                    self.record(t,'effect',name,scene.effect(name,self.sources[t]))
        if 665 in self.trace or self.art[665][0]!='human':raise ValueError('Check hero binding')
        self.record(665,'hero','jade hood',scene.HERO)
        self.objects(bindings)
        # Reconcile every alias, including identified bags and ice boxes
        # whose visible tile belongs to a different physical record.
        for obj in items.values():
            for meta in obj.values():
                if not meta or meta['tile'] not in bindings:continue
                t=meta['tile']
                source=bindings[t][-1]
                if source is meta:continue
                meta['form']=source['form']
                q=self.art[t][1]
                meta['extent']=size(q)
                meta['inks']=painted_inks(q,meta['inks'])
        self.monsters(monsters)
        for t in range(1,len(self.art)):
            if t not in self.trace:self.record(t,'archive','historical reference',self.sources[t])

    def save(self,dest):
        (dest/'equipment.json').write_text(json.dumps(self.equipped,sort_keys=True))
        counts=defaultdict(dict)
        for (kind,action),n in sorted(self.counters.items()):counts[kind][action]=n
        (dest/'mural-summary.json').write_text(json.dumps(counts,indent=2)+'\n')
        with (dest/'mural.json.gz').open('wb') as out:
            with gzip.GzipFile(filename='',fileobj=out,mode='wb',mtime=0) as f:
                f.write(json.dumps([self.trace[i] for i in range(1,len(self.art))],
                                   separators=(',',':')).encode('ascii'))
        print('Sprite pass',dict(counts),flush=True)
