"""Compare two SLEX Workshop builds and write a standalone sprite report."""
from pathlib import Path
from collections import Counter, defaultdict
import base64, csv, hashlib, json, sys
from tiles.pigment import HEX

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def dump(data):
    return json.dumps(data,ensure_ascii=True,separators=(',',':'))

def catalog(folder):
    """One record per appearance key. Preserve actual member names and slots."""
    index=read(folder/'items.json')
    arrivals=read(folder/'arrival-art.json') if (folder/'arrival-art.json').exists() else {}
    records={}
    objects={}
    with (folder/'catalog.tsv').open(encoding='utf8',newline='') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            k=r['key']
            slot=int(r['slot'])
            label=r['appearance'] or r['name']
            if k not in records:
                records[k]=dict(kind=r['kind'],family=r['family'],name=label,
                    slots=[],signature=r['signature'],status=r['status'],
                    tiles=[int(r['tile'])] if int(r['tile']) else [],notes=[],review=[],
                    traits=tuple(r[t] for t in ['size_or_material','color','level','speed']))
            rec=records[k]
            rec['slots'].append(slot)
            if r['kind']=='monster' and k in arrivals:
                arrival=arrivals[k]
                if arrival['reason']:rec['review'].append(arrival['reason'])
                elif arrival['note']:rec['notes'].append('Generated · '+arrival['note'])
            if r['kind']=='object':
                objects[slot]=(r['family'],r['name'] or label,label)
                meta=index[str(slot)]
                if len(rec['slots'])==1:
                    obj=meta['visible']
                    if obj.get('form'):rec['notes'].append(obj['form'])
                    if obj.get('review'):rec['review'].append(obj['review'])
                known=meta.get('known') or {}
                if known.get('review'):
                    rec['review'].append('Identified '+r['name']+' · '+known['review'])
                if known.get('tile'):rec['tiles'].append(known['tile'])
                if r['name'] and r['name']!=label:
                    rec['notes'].append('#%d %s%s'%(slot,r['name'],' · tile '+str(known['tile']) if known.get('tile') else ''))
    artifacts=read(folder/'artifacts.json')
    names=Counter(a['label'] for a in artifacts if a['id'])
    for a in artifacts:
        if not a['id']:continue
        f,base,appearance=objects.get(a['slot'],('','Unknown base',''))
        label=a['label']
        # A base slot can move independently of the artifact.
        k='artifact/'+label
        if names[label]>1:k+='/'+dump([f,base])
        if k in records:k+='/'+str(a['id'])
        records[k]=dict(kind='artifact',family=f,name=label,slots=[a['id']],
            signature=(f,base,appearance,a.get('form')),status='Artifact' if a['tile'] else 'Base only',
            tiles=[a['tile']] if a['tile'] else [],notes=[base+' · object #'+str(a['slot']),a.get('form','')],
            review=[a['review']] if a.get('review') else [])
    for name,room in read(folder/'rooms.json').items():
        silent=room.get('silent',False)
        records['room/'+name]=dict(kind='room',family=room['style'],name=name,slots=[room['id']],
            signature=(room['style'],silent),status='Terrain only' if silent else 'Room',
            tiles=[i for i in room['tiles'] if i],notes=[],
            review=[room['review']] if room.get('review') else [])
    return records

def rename_pairs(before,after):
    # Only suggest one-to-one spelling changes with the same class, slot
    # and non-name traits. Never transfer mappings based on these hints.
    def candidates(data,other):
        m=defaultdict(list)
        for k in data.keys()-other.keys():
            r=data[k]
            if len(r['slots'])==1 and 'traits' in r:
                m[r['kind'],r['family'],r['slots'][0],r['traits']].append(k)
        return m
    old,new=candidates(before,after),candidates(after,before)
    pairs={}
    for match in old.keys()&new.keys():
        if len(old[match])!=1 or len(new[match])!=1:continue
        a,b=old[match][0],new[match][0]
        left,right=before[a]['name'],after[b]['name']
        if not left or not right or left==right:continue
        def norm(s):return ''.join(c for c in s.casefold() if c.isalnum())
        x,y=norm(left),norm(right)
        if not x or not y:continue
        if x!=y:
            if min(len(x),len(y))<7 or abs(len(x)-len(y))>1:continue
            if len(x)>len(y):x,y=y,x
            if len(x)==len(y):
                if sum(i!=j for i,j in zip(x,y))!=1:continue
            else:
                pos=next((i for i,c in enumerate(x) if c!=y[i]),len(x))
                if x[pos:]!=y[pos+1:]:continue
        pairs[b]=a
    return pairs

def compare(prior,current,manifest):
    before,after=catalog(prior),catalog(current)
    oldart=read(prior/'art.json')
    art=read(current/'art.json')
    oldpixels={p for _,p in oldart[1:]}
    added={p for _,p in art[1:]}-oldpixels
    delta=read(current/'changes.json')
    changes={row[0]:group for group in ['new','retired','changed','moved'] for row in delta[group]}
    preserve=read(current/'preservation.json') if (current/'preservation.json').exists() else {}
    summary=read(current/'summary.json')
    counts={k:len(delta[k]) for k in ['new','retired','changed','moved']}
    for suffix in ('artifacts','rooms'):
        for category in ('added','changed','retired','moved','missing','new_missing'):
            counts[category+'_'+suffix]=0
    pairs=rename_pairs(before,after)
    counts.update(slots=summary['slots'],visible_keys=summary['keys'],sprites=summary['sprites'],
        new_sprites=len(added),possible_renames=len(pairs),missing=0,new_missing=0,
        missing_slots=0,review_only=0,review=0,artifacts=0,rooms=0,shared=0,redrawn=0)
    rows=[]
    previous={}
    def pixels(images,ids):
        return [images[i][1] for i in ids]
    for key in list(after)+sorted(before.keys()-after.keys()):
        old,cur=before.get(key),after.get(key)
        r=cur or old
        kind=r['kind']
        suffix='_'+kind+'s' if kind in ('artifact','room') else ''
        first=pixels(oldart,old['tiles']) if old else []
        last=pixels(art,cur['tiles']) if cur else []
        flags=[]
        if suffix:
            if cur:counts[kind+'s']+=1
            if not old:change='new'
            elif not cur:change='retired'
            elif old['signature']!=cur['signature'] or first!=last:change='changed'
            elif old['slots']!=cur['slots']:change='moved'
            else:change=''
            if change:counts[('added' if change=='new' else change)+suffix]+=1
        else:change=changes.get(key,'')
        if change:flags.append(change)
        note=' · '.join(s for s in r['notes'] if s)
        reason=' · '.join(dict.fromkeys(r['review']))
        if cur and len(cur['slots'])>1:
            counts['shared']+=1
            flags.append('shared')
        if old and cur and change=='changed' and not suffix:
            details=[]
            for field,a,b in zip(('Material' if kind=='object' else 'Size','Color','Level','Speed'),old['traits'],cur['traits']):
                if a!=b:details.append(field+' '+a+' → '+b)
            if old['notes']!=cur['notes']:
                details.append('Previously '+(' · '.join(old['notes']) or old['name']))
            note=' · '.join(t for t in [note]+details if t)
        if old and cur and first!=last:
            counts['redrawn']+=1
            flags.append('art')
        if cur and any(p in added for p in last):flags.append('sprite')
        if cur and not last and cur['status']!='Terrain only':
            counts['missing'+suffix]+=1
            if not suffix:counts['missing_slots']+=len(cur['slots'])
            flags.append('missing')
            if not old or first or old['status']=='Terrain only':
                flags.append('gap')
                counts['new_missing'+suffix]+=1
            else:flags.append('backlog')
        if key in pairs:
            flags.append('rename')
            reason='Possible rename from '+before[pairs[key]]['name']+'. '+reason
        if cur and (reason or r['status'] in ('Changed','Ambiguous')):
            flags.append('review')
            counts['review']+=1
            if last:
                flags.append('check')
                counts['review_only']+=1
        prev=[]
        if first and (not cur or first!=last):
            prev=old['tiles']
            previous.update(zip(prev,first))
        rows.append([kind,r['family'],r['name'],cur['slots'] if cur else [],
            old['slots'] if old and (not cur or cur['slots']!=old['slots']) else [],
            flags,r['status'],cur['tiles'] if cur else [],prev,note,reason,key])
    counts['backlog']=counts['missing']-counts['new_missing']
    priority=('new','changed','retired','art','check','moved')
    rows.sort(key=lambda r:(next((i for i,k in enumerate(priority) if k in r[5]),len(priority)),not r[7]))
    report=dict(schema=1,counts=counts,manifest=manifest,preservation=preserve,
        columns='kind family label slots prior_slots flags status tiles prior_tiles description review key'.split(),
        rows=rows,possible_renames=pairs,summary=summary)
    return report,dict(art=[p for _,p in art],previous=previous,palette=HEX)

def main(prior,current,manifest,out):
    report,images=compare(prior,current,read(manifest))
    out.mkdir(exist_ok=True,parents=True)
    (out/'report.json').write_text(dump(report)+'\n',encoding='utf8')
    payload=dump(dict(**report,**images)).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    script_hash=base64.b64encode(hashlib.sha256(SCRIPT.encode()).digest()).decode()
    html=PAGE.replace('HASH',script_hash)+'<script type="application/json" id="data">'+payload+'</script><script>'+SCRIPT+'</script></body></html>'
    (out/'Report.html').write_bytes(html.encode('utf8'))
    print(dump(report['counts']))
    return report['counts']

PAGE="""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'sha256-HASH'; base-uri 'none'; form-action 'none'">
<title>SLEX · Update report</title><style>
:root{color-scheme:dark;--teal:#14292a;--line:#315052;--ink:#ebe8d8;--dim:#acc4bf;--mint:#94e6cb;--gold:#efbc6a;--mono:ui-monospace,Consolas,monospace}
*{box-sizing:border-box}body{margin:auto;max-width:1450px;padding:22px 4% 52px;font:15px/1.45 system-ui,sans-serif;color:var(--ink);background:#0d191b;overflow-wrap:anywhere}
header,.flex,nav,.hero,.samples{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header,.hero,.flex{justify-content:space-between}header{border-bottom:1px solid var(--line);padding-bottom:14px}
b,summary{color:var(--gold)}header b{font:bold 16px var(--mono);letter-spacing:.28em}
small,.num,header,footer,pre{font:12px/1.5 var(--mono);color:var(--dim)}small{color:var(--mint);letter-spacing:.05em;text-transform:uppercase}
.hero{padding:26px 0}.samples{gap:5px}.samples canvas{width:60px}
h1,h2{font:normal clamp(40px,5vw,62px)/1.12 Georgia,serif;letter-spacing:-.04em;margin:0 0 8px}h2{font-size:29px}
p,pre{margin:6px 0;color:var(--dim)}pre{white-space:pre-wrap}details{margin:12px 0}summary{cursor:pointer}
button,input,select{border:1px solid var(--line);border-radius:4px;color:inherit;padding:10px 12px;background:var(--teal);font:inherit;min-width:0;max-width:100%}
button,select{cursor:pointer}button:hover,button[aria-pressed=true]{border-color:var(--gold);background:#233837}
button:disabled{opacity:.45;cursor:default}:focus-visible{outline:2px solid var(--mint);outline-offset:2px}
#stats{display:grid;grid-template-columns:repeat(6,1fr);gap:6px}#stats button{text-align:left;color:var(--dim);font-size:13px}strong{display:block;color:var(--ink);font:26px var(--mono);margin-bottom:5px}
nav{border-block:1px solid var(--line);padding:16px 0;margin:18px 0 10px}input{flex:1;min-width:185px}input::placeholder{color:var(--dim)}#paging button{padding:4px 13px}
.layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(245px,29%);gap:18px;margin-top:12px;align-items:start}
#cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:7px}
#cards button{display:grid;grid-template-columns:48px minmax(0,1fr);gap:12px;text-align:left;align-items:center;min-height:90px}
#cards span{display:block}canvas{image-rendering:pixelated;width:48px;display:block}.empty{font:12px var(--mono);color:var(--gold)}
aside{position:sticky;top:10px;max-height:calc(100vh - 20px);overflow:auto;padding:18px;background:var(--teal);border-top:3px solid var(--gold)}
aside canvas{width:112px;max-width:100%;margin:8px 0}figure{margin:3px 0}figcaption{font:12px var(--mono);color:var(--dim)}
section,footer{padding-top:15px;margin-top:18px;border-top:1px solid var(--line)}
@media(max-width:850px){#stats{grid-template-columns:repeat(3,1fr)}.layout{grid-template-columns:1fr}aside{position:static;grid-row:1;max-height:300px}#cards{grid-template-columns:repeat(auto-fit,minmax(155px,1fr))}#cards button{display:block}#cards canvas{margin-bottom:8px}.samples canvas{width:40px}}
</style></head><body>
<header><b>SLEX</b>TILED 1.3 &nbsp; / &nbsp; 16 × 16 <span id="version"></span></header>
<div class="hero"><div><h1>Update report</h1><p id="intro"></p></div><div id="samples" class="samples"></div></div>
<div id="stats"></div><p id="overview"></p>
<details><summary>How the counts work</summary><p>Totals group identical appearances within each family. One shared picture can cover several slots. A move changes the slot while the definition stays the same. A new gap is a new appearance without a tile or a previously drawn appearance that lost its tile. The backlog includes older gaps and ambiguous matches.</p>
<p>Artifact and room totals are separate. Silent rooms use terrain alone. A review flag can mark a drawn item, a missing design or an uncertain match. Possible renames require a near-identical spelling and matching family, slot and traits. They never transfer artwork.</p></details>
<nav><select id="filter" aria-label="Change"></select><select id="kind" aria-label="Category"></select><input id="q" type="search" placeholder="Search names, families or #slot" aria-label="Search"><button id="clear">Reset</button></nav>
<div class="flex" id="paging"><span class="num" id="count" aria-live="polite"></span><div><button id="prev">Previous</button> <button id="next">Next</button></div></div>
<div class="layout"><div id="cards"></div><aside id="info"></aside></div>
<section><h2>Build details</h2><div id="build"></div></section>
<footer>Offline report · Contains spoilers. Original NetHack tiles credited to Warwick Allison. See tile.doc and license in the game folder.</footer>
"""
SCRIPT=r"""
'use strict';
const $=id=>document.getElementById(id),num=n=>n.toLocaleString('en-US');
const d=JSON.parse($('data').textContent),c=d.counts,m=d.manifest;
function el(tag,text,cls){const e=document.createElement(tag);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e}
function picture(n,prior=false){
 const p=(prior?d.previous:d.art)[n];
 if(!p)return el('span','Marker','empty');
 const cv=el('canvas');cv.width=cv.height=16;cv.setAttribute('aria-label','Tile '+n);
 const ctx=cv.getContext('2d');
 for(let i=0;i<256;i++){ctx.fillStyle='#'+d.palette[p.charCodeAt(i)-65];ctx.fillRect(i%16,i>>4,1,1)}
 return cv
}
const labels={updates:'All updates',new:'New',changed:'Changed',retired:'Retired',moved:'Moved',art:'Updated artwork',sprite:'New artwork',rename:'Possible rename',gap:'New gaps',backlog:'Existing backlog',missing:'All missing',review:'All review flags',check:'Drawn for review',shared:'Shared appearances',covered:'Drawn',all:'Entire catalog'};
const primary=r=>r[0]!=='artifact'&&r[0]!=='room';
const show=(r,f)=>f==='all'||(f==='updates'?r[5].some(s=>['new','changed','retired','moved','art'].includes(s)):f==='covered'?r[7].length:r[5].includes(f));
const filters=$('filter'),kind=$('kind'),query=$('q'),pageSize=24;
for(const [v,t] of Object.entries(labels))filters.add(new Option(t,v));
kind.add(new Option('All categories','all'));kind.add(new Option('Main catalog','main'));
for(const k of [...new Set(d.rows.map(r=>r[0]))].sort())kind.add(new Option(k[0].toUpperCase()+k.slice(1),k));
const first=d.rows.some(r=>show(r,'updates'))?'updates':'covered';
filters.value=first;
$('version').textContent=[m.tag,m.id].filter(Boolean).join('  /  ');
$('intro').textContent=num(c.slots)+' slots · '+num(c.visible_keys)+' appearances · '+num(c.new_sprites)+' new pixel designs';
function quantity(n,title){return num(n)+' '+title+(n===1?'':'s')}
$('overview').textContent=num(c.backlog)+' earlier gaps remain. '+quantity(c.added_artifacts,'new artifact')+' · '+quantity(c.added_rooms,'new room')+' · '+quantity(c.review_only,'drawn design')+' flagged for review.';
const samples=new Set();
for(const flag of ['sprite','new','covered'])for(const r of d.rows){
 if(samples.size>=5)break;
 if(show(r,flag)&&r[7].length&&!samples.has(r[7][0])){
  const cv=picture(r[7][0]);cv.title=r[2];$('samples').append(cv);samples.add(r[7][0])
 }
}
let matches=[],page=0;
for(const [caption,key,f] of [['New','new','new'],['Changed','changed','changed'],['Moved','moved','moved'],['Retired','retired','retired'],['New gaps','new_missing','gap'],['Missing','missing','missing']]){
 const b=el('button',caption);b.prepend(el('strong',num(c[key])));b.dataset.filter=f;
 b.onclick=()=>{filters.value=f;kind.value='main';query.value='';search()};$('stats').append(b)
}
function slots(ids){return ids.map(x=>'#'+x).join(', ')}
const captions={gap:'New gap',backlog:'Backlog',check:'Review design',shared:'Shared',review:'Needs review'};
function description(r){return r[5].filter(t=>t!=='missing'&&!(t==='review'&&r[5].includes('check'))).map(t=>captions[t]||labels[t]).join(' · ')||r[6]}
function inspect(r,b){
 const a=$('info');a.replaceChildren();a.scrollTop=0;
 for(const t of $('cards').children)t.setAttribute('aria-pressed',String(t===b));
 a.append(el('small',r[0]+' / '+r[1]),el('h2',r[2]||'Unnamed'),el('b',description(r)));
 if(r[10])a.append(el('p',r[10]));
 const gallery=el('div',null,'samples');
 for(const prior of [false,true])for(const id of r[prior?8:7]){
  const fig=el('figure');fig.append(picture(id,prior),el('figcaption',(prior?'Before ':'Tile ')+id));gallery.append(fig)
 }
 a.append(gallery);if(r[6]!==description(r))a.append(el('p',r[6]));
 if(r[3].length)a.append(el('p','Current '+slots(r[3]),'num'));
 if(r[4].length)a.append(el('p','Previous '+slots(r[4]),'num'));
 if(r[9])a.append(el('p',r[9]));
 a.append(el('p',r[11],'num'))
}
function render(){
 const start=page*pageSize,end=Math.min(start+pageSize,matches.length);
 $('cards').replaceChildren();$('info').replaceChildren();
 $('count').textContent=matches.length?num(start+1)+'–'+num(end)+' of '+num(matches.length):'No matches';
 $('prev').disabled=page===0;$('next').disabled=end===matches.length;
 for(const r of matches.slice(start,end)){
  const b=el('button'),s=el('div'),ids=r[3].length?r[3]:r[4];
  s.append(el('small',(r[0]==='object'?r[1]:r[0])+' #'+ids[0]),el('span',r[2]||'Unnamed'),el('span',description(r),'num'));
  b.append(r[7].length?picture(r[7][0]):r[8].length?picture(r[8][0],true):el('span',r[6]==='Terrain only'?'Floor':r[0]==='artifact'?'Base':'Marker','empty'),s);
  b.onclick=()=>{inspect(r,b);if(innerWidth<=850)$('info').scrollIntoView({block:'nearest'})};
  $('cards').append(b);if(!b.previousElementSibling)inspect(r,b);else b.setAttribute('aria-pressed','false')
 }
 if(!end)$('info').append(el('p','Try another category or reset the filters.'))
}
function search(){
 page=0;const term=query.value.trim().toLowerCase(),k=kind.value,f=filters.value;
 const slot=/^#\d+$/.test(term)?Number(term.slice(1)):null;
 for(const b of $('stats').children)b.setAttribute('aria-pressed',String(k==='main'&&b.dataset.filter===f));
 matches=d.rows.filter(r=>(k==='all'||k===r[0]||(k==='main'&&primary(r)))&&show(r,f)&&(!term||(slot!==null?r[3].includes(slot)||r[4].includes(slot):[r[1],r[2],r[6],r[9],r[10],r[11]].join(' ').toLowerCase().includes(term))));
 render()
}
filters.onchange=kind.onchange=query.oninput=search;
$('prev').onclick=()=>{page--;render()};$('next').onclick=()=>{page++;render()};
$('clear').onclick=()=>{kind.value='all';filters.value='all';query.value='';search()};
function detail(title,lines){
 const t=el('details');t.append(el('summary',title),el('pre',lines.join('\n')||'None'));$('build').append(t)
}
detail('Source revision',['Build  '+m.id,'Parent  '+m.parent,'Revision  '+m.revision,'Tree  '+m.tree,'Source  '+(m.upstream_tag||m.track||'bundled'),'Save group  '+m.tag]);
const files=Object.entries(m.files||{}).flatMap(([k,v])=>v.map(s=>k+'  '+s));
detail('Source files · '+num(files.length),files);
detail('Checks · '+num(m.tests.length),m.tests);
detail('Preserved artwork',Object.entries(d.preservation.saved||{}).map(([k,v])=>k+'  '+num(v)));
detail('Review events',(d.preservation.events||[]).map(a=>a.join(' · ')));
detail('All counts',Object.entries(c).map(([k,v])=>k.replaceAll('_',' ')+'  '+num(v)));
search()
"""
if __name__=='__main__':
    if len(sys.argv)!=5:raise SystemExit('Usage: report.py PRIOR_DIR NEW_DIR MANIFEST_JSON OUT_DIR')
    main(*map(Path,sys.argv[1:]))
