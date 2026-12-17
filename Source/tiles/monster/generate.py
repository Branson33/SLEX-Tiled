"""Historical drawing utilities. Check active 6.7 designs with
python3 -B tiles/monster/test_fauna.py Audit from the Source folder.
"""
from pathlib import Path
from collections import Counter
import csv, gzip, json, re, sys, importlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from monster import audit
from monster.silhouette import Index
from pigment import ANSI

MODULES={f:k for k,v in dict(chitin='ant xan',wolves='dog feline',claws='quadruped rodent',
           wings='bat spider',reptiles='lizard worm snake',water='eel flyfish').items() for f in v.split()}

def tint(p,m):
    """Keep the ANSI cue plus named hues. Use a contiguous diagonal band
    over the body for a spectrum, keeping the eyes and outer ink intact."""
    inks=list(dict.fromkeys(m['design']['inks']+[ANSI[m['color']]]))
    if all(c in p for c in inks):return p
    out=list(p)
    counts=Counter(p)
    base=inks[0]
    def cost(i):
        x,y=i%16,i//16
        return (out[i]=='A',out[i]!=base,abs(x+y-15),abs(x-8))
    inside=[i for i,c in enumerate(p) if c!='M' and 0<i%16<15 and 16<=i<240
                 and all(p[i+d]!='M' for d in (-16,-1,1,16))]
    if len(inks)>4:
        band=[i for i in inside if out[i] in inks or out[i] not in 'AN']
        if len(band)>=len(inks):
            band.sort(key=lambda i:(i%16*2+i//16,i%16))
            for j,i in enumerate(band):out[i]=inks[j*len(inks)//len(band)]
            counts=Counter(out)
    for c in inks:
        if counts[c]:continue
        def safe(i):return out[i]!='M' and counts[out[i]]>(out[i] in inks)
        options=[i for i in inside if safe(i) and out[i]!='A']
        if not options:options=[i for i in range(256) if safe(i)]
        if not options:raise ValueError('Not enough ink for '+m['name'])
        i=min(options,key=cost)
        counts[out[i]]-=1
        out[i]=c
        counts[c]+=1
    return ''.join(out)

def build(root,target,only=()):
    if (Path(__file__).with_name('portraits.json.gz')).exists():
        raise ValueError('Historical selector retired. Use the 6.7 test suite to reproduce active poses only.')
    art=json.loads((root/'art.json').read_text('utf8'))
    with (root/'catalog.tsv').open(encoding='utf8',newline='') as f:
        old=[r for r in csv.DictReader(f,delimiter='\t') if r['kind']=='monster' and int(r['tile']) and r['status'] not in ('Fauna','People','Undead')]
    with gzip.open(root/'monster-plans.jsonl.gz','rt') as src:
        todo=[m for m in map(json.loads,src) if m['phase']==1 and m['status'] in ('Missing','Ambiguous','Fauna')
              and (not only or MODULES[m['family']] in only)]
    if not only:assert len(todo)==7090 and len(old)==727
    index=Index(len(old)+len(todo))
    for r in old:index.add(r['name'],tuple(a for a,b in audit.variants(art[int(r['tile'])][1])))
    results={}
    tries=Counter()
    fail=[]
    for m in sorted(todo,key=lambda m:(m['form']['method']!='name',-m['frequency'],len(m['name']),m['key'])):
        draw=importlib.import_module('monster.'+MODULES[m['family']]).draw
        best=1001
        for attempt in range(160):
            p,note=draw(m,attempt)
            if not (re.fullmatch('[A-Z]{256}',p) and len(set(p))>=3 and 'M' in p and note.strip()):raise ValueError((m['name'],p,note))
            masks=tuple(a for a,b in audit.variants(p))
            score,peer=max(((s,k) for k,s in index.scores(masks,810)),default=(0,''))
            if score<best:
                best=score
                chosen=(attempt,p,note,masks,peer)
            if best<(835 if attempt<2 else 860 if attempt<7 else 880 if attempt<25 else 899 if attempt<65 else 920):break
        j,p,note,a,peer=chosen
        if best>=920:
            print('UNRESOLVED',m['family'],m['name'],best,peer,flush=True)
            fail.append(m['key'])
            continue
        p=tint(p,m)
        assert all(c in p for c in m['design']['inks']+[ANSI[m['color']]])
        assert m['key'] not in results and a[0].bit_count()>=12,(m['name'],p)
        results[m['key']]=dict(name=m['name'],family=m['family'],signature=m['signature'],traits_hash=m['traits_hash'],
                               attempt=j,pixels=p,note=note)
        index.add(m['name'],a)
        tries[j]+=1
        if len(results)%1000==0:print('Selected',len(results),'plates.',flush=True)
    print(len(results),'plates;',len(fail),'unresolved;',tries.most_common(8),'maximum attempt',max(tries))
    if fail:raise ValueError('Unresolved animal drawings')
    raw=json.dumps(results,separators=(',',':'),sort_keys=True,ensure_ascii=True).encode('ascii')
    target.write_bytes(gzip.compress(raw,mtime=0))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
