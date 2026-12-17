"""Read back every standalone guide card, including the deferred detail blocks."""
from pathlib import Path
import sys, base64, csv, gzip, hashlib, json, re
from guide import protect, load, require, audit

def validate(root):
    folder=root/'Workshop'
    data=(root/'SLEX/SLEX-Monster-Guide.html').read_text('utf8')
    js=re.findall(r'<script>(.*?)</script>',data,re.S)
    require(len(js)==1 and base64.b64encode(hashlib.sha256(js[0].encode()).digest()).decode() in data,'Guide script mismatch')
    def unpack(s):return json.loads(gzip.decompress(base64.b64decode(s,validate=True)))
    meta,bodies=re.findall(r'<script type="application/octet-stream" id="\w+">(.*?)</script>',data,re.S)
    meta=unpack(meta)
    bodies=bodies.splitlines()
    entries=meta['entries']
    art=load(folder/'art.json')
    stats=load(folder/'monster-audit.json')
    require(meta['summary']==stats and stats['total']==len(entries),'Stale field guide')
    hashes=json.loads(gzip.decompress((folder/'monster-index.json.gz').read_bytes()))
    checks=0
    occupied=0
    sample=None
    with gzip.open(folder/'monster-plans.jsonl.gz','rt',encoding='ascii') as src, (folder/'catalog.tsv').open(encoding='utf8',newline='') as catalog:
        keys=(r for r in csv.DictReader(catalog,delimiter='\t') if r['kind']=='monster')
        for b,section in enumerate(bodies):
            chunk=unpack(section)
            require(0<len(chunk)<=meta['chunk'] and checks==b*meta['chunk'],'Bad guide index')
            for m in chunk:
                i=checks
                require(json.loads(next(src))==m and i==m['slot'],'Plan drift')
                rec=next(keys)
                require(int(rec['slot'])==i and rec['family']==m['family'] and rec['name']==m['name'] and
                        rec['key']==m['key'] and rec['status']==m['status'] and int(rec['tile'])==m['tile'],'Stale guide entry')
                require(hashes[m['key']]==[m['traits_hash'],m['signature']],'Stale trait signature')
                require(entries[i][:10]==[m['name'],m['family'],m['symbol'],m['phase'],m['form']['shape'],
                         m['tile'],m['status'],m['tags'],m['color'],m['level']],'Search data mismatch')
                require(len(m['raw_flags'])==10 and len(m['attack_slots'])==len(m['attacks'])<=6,'Missing flags or attacks')
                require(m['design']['inks'] and len(m['design']['evidence'])==len(m['design']['details'])>0,'Incomplete design')
                for key in ('peer','pair','analogue','alternate'):
                    if key in m:require(0<=m[key]<len(entries) and m[key]!=i,'Invalid relationship')
                if m['tile']:
                    occupied+=1
                    require(art[m['tile']][1]==meta['art'][str(m['tile'])],'Mismatched pixels in guide')
                    if sample is None:sample=m
                if m['status'] in ('Study','Fauna','People','Undead','Myth','Element','Oddity','Portrait','Special','Heritage','Generated'):require(m['artist'] and not m.get('similar_art'),'New drawing needs silhouette review')
                checks+=1
        require(not next(src,None) and not next(keys,None),'Truncated guide')
    require(stats['illustrated']==occupied and checks==len(entries),'Incomplete guide')
    if sample:
        tamper=dict(sample,traits_hash='0'*24)
        try:protect([tamper],folder)
        except ValueError as e:require('behavior' in str(e),'Wrong failure mode for stale monster art')
        else:raise ValueError('Stale monster design accepted')
    print(f'PASS all {checks} guide records, slot mappings, saved trait hashes, attack and flag counts, stable references and {occupied} in-game drawings.')
    audit.test()
if __name__=='__main__':validate(Path(sys.argv[1]))
