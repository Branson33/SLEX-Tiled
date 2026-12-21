"""Build the portable trap and effect index from a compiled Workshop."""
import csv
import json
import re
import sys
from pathlib import Path

import effects
import trapart
from pigment import HEX, SWATCH


def read_tsv(path):
    with path.open(encoding='utf8', newline='') as source:
        yield from csv.DictReader(source, delimiter='\t')


def collect(workshop):
    art, fx = (json.loads((workshop / name).read_text(encoding='utf8'))
               for name in ('art.json', 'effects.json'))
    labels = {r['symbol']:r['name'] for r in read_tsv(Path(trapart.__file__).with_suffix('.tsv'))}
    labels['S_anti_magic_trap'] = 'anti-magic field'
    traps, notes = trapart.notes(), effects.notes()
    originals = trapart.drawings()
    originals.update(effects.drawings())
    sprites, records, field = {}, [], {}
    illustrated = (workshop / 'mural-summary.json').is_file()
    if illustrated:
        from mural_scene import hazard, effect
        for symbol, original in originals.items():
            paint = hazard if symbol in traps else effect
            originals[symbol] = paint(symbol.removeprefix('S_'), original)

    def add(category, name, note, ids, symbols=''):
        for t in ids:
            if not t or t in sprites:
                continue
            if 0 < t < len(art) and art[t] and len(art[t]) == 2:
                pixels = art[t][1]
                if isinstance(pixels, str) and re.fullmatch('[A-Z]{256}', pixels) and len(set(pixels)) > 1:
                    sprites[t] = pixels
        records.append(dict(group=category, name=name[:1].upper()+name[1:],
                            note=note, ids=ids, symbol=symbols))

    for row in read_tsv(workshop / 'catalog.tsv'):
        if row['kind'] not in ('trap','effect'):
            continue
        symbol = row['name']
        t = int(row['tile'] or '0')
        default = symbol.removeprefix('S_').replace('_', ' ')
        if symbol in effects.EXPLOSION or symbol in ['S_sw_'+s for s in effects.SWALLOW]:
            field[symbol] = t
            continue
        match = (0 < t < len(art) and art[t] and len(art[t]) == 2
                 and art[t][1] == originals.get(symbol))
        if row['kind'] == 'trap':
            note = traps.get(symbol, '') if match else ''
            if row['status'] == 'Legacy':
                note = ('Redrawn classic trap' if illustrated else 'Original artwork from the classic tile set')
            add('Traps',labels.get(symbol, default),note,[t],symbol)
        else:
            add('Effects',notes.get(symbol,default) if match else default,
                'Individual effect tile',[t],symbol)
    edges = ['S_sw_'+s for s in effects.SWALLOW]
    rim = [field.get(s, 0) for s in edges]
    add('Fields','Engulfment','Eight rim tiles leave the center open for the player',
        rim[:4]+[None]+rim[4:],' '.join(edges))
    for i, name in enumerate(effects.BLASTS):
        ids = fx['tileBlast'][9*i:9*i+9]
        add('Fields', name+' explosion','Nine tiles shown in their map positions', ids,
            ' '.join(effects.EXPLOSION) if not i else 'tileBlast')
    for t in fx['tileZap']:
        name, _, orientation = art[t][0].partition(' ray ')
        add('Rays',name+' ray · '+orientation,'One segment of the beam',[t],'tileZap')
    for i,t in enumerate(fx['tileWarn'],1):
        add('Alerts',art[t][0],f'{i} bright mark'+('s' if i != 1 else '')+' below the eye',[t],'tileWarn')
    for t in fx['tileMarker']:
        add('Alerts',art[t][0],'Map marker',[t],'tileMarker')
    return [records,sprites,HEX,SWATCH]


PAGE = r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Trap &amp; FX Guide · SLEX Tiled 1.3</title>
<style>
:root{color-scheme:dark;--ink:#efe9d6;--dim:#a6beb9;--mint:#94e7c8;--gold:#f1bf74;--rule:#304c4b;--bg:#0d191b;--card:#142626;--mono:ui-monospace,Consolas,monospace}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);background:var(--bg);font:15px/1.5 system-ui,sans-serif}
main{width:min(1390px,92vw);margin:auto;padding:26px 0 36px}
header,.intro,.bar,.meta{display:flex;align-items:center;justify-content:space-between;gap:12px}
header{border-bottom:1px solid var(--rule);padding-bottom:16px}
strong{font:bold 17px var(--mono);letter-spacing:.3em;color:var(--gold)}
small,.label{font:12px/1.5 var(--mono);letter-spacing:.09em;text-transform:uppercase;color:var(--mint)}
small{margin-left:12px;color:var(--dim)}
h1,h2,p{margin:0}h1,h2{font:normal clamp(38px,5vw,70px)/1.04 Georgia,serif;letter-spacing:-.045em}
h2{font-size:32px;letter-spacing:-.02em;margin:10px 0}
p,footer{color:var(--dim)}.intro{padding:28px 0 24px}.intro p{margin-top:12px}
canvas{display:block;image-rendering:pixelated;width:64px;height:64px}
#examples{display:flex;gap:8px}
#examples button{padding:0;overflow:hidden;line-height:0}
button,input,select{color:var(--ink);font:inherit;background:var(--card);border:1px solid var(--rule);padding:10px 13px;border-radius:5px;min-width:0}
button,select{cursor:pointer}
button:hover,select:hover{border-color:var(--mint);background:#1b3331}
:focus-visible{outline:2px solid var(--mint);outline-offset:2px}
.bar{gap:8px;flex-wrap:wrap;padding:15px 0;border-block:1px solid var(--rule)}
#query{flex:1 1 230px;background:#0b1415;color:var(--ink);min-width:145px}
input::placeholder{color:var(--dim)}
nav{display:flex;flex-wrap:wrap;gap:6px}
nav button{font:14px var(--mono);padding:12px}
nav button[aria-pressed=true]{color:#132022;background:var(--gold);border-color:var(--gold)}
.meta{padding:16px 0}#results{color:var(--dim);font:13px var(--mono)}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 304px;gap:26px;align-items:start}
#gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:8px}
#gallery button{font-size:14px;padding:15px 8px 10px;line-height:1.3;min-height:143px;display:flex;flex-direction:column;align-items:center;gap:11px;overflow-wrap:anywhere}
#gallery button[aria-pressed=true]{border-color:var(--gold);background:#242f28;color:var(--gold)}
#gallery canvas,#examples canvas{border-radius:2px}
#gallery .field,#examples canvas{width:96px;height:96px}
aside{position:sticky;top:14px;padding:19px;border:1px solid var(--rule);border-radius:6px;background:#102123;overflow-wrap:anywhere}
.stage{background:#0b1617;padding:19px 0;margin-bottom:16px;position:relative}
#big{width:192px;height:192px;margin:auto;max-width:100%;height:auto;aspect-ratio:1}
#symbol,#tile{font:12px/1.6 var(--mono);color:var(--dim);margin-top:8px}
#tile{color:var(--gold);margin-top:13px}
#swatches{margin-top:14px;display:flex;gap:4px;flex-wrap:wrap}
#swatches span{display:block;width:17px;height:17px;border-radius:3px;border:1px solid #ffffff20}
#reset{font:13px var(--mono);color:var(--gold);padding:6px 12px}
#empty{grid-column:1/-1;text-align:center;padding:50px 12px}
footer{border-top:1px solid var(--rule);margin-top:28px;padding-top:16px;font-size:13px}
#pages{display:flex;justify-content:center;gap:14px;align-items:center;margin:22px 0}
#pages button:disabled{opacity:.4;cursor:default}
[hidden],#pages[hidden]{display:none}
@media(max-width:895px){#examples button:nth-child(2){display:none}.layout{grid-template-columns:minmax(0,1fr) 239px;gap:14px}.stage{padding:4px}}
@media(max-width:690px){main{padding-top:16px}.intro{padding:20px 0}#examples{display:none}.bar{display:grid;grid-template-columns:1fr auto}nav{grid-column:1/-1;display:grid;grid-template-columns:repeat(3,1fr)}nav button{padding:9px 5px;font-size:13px}header>.label{font-size:10px}small{margin-left:3px}#query{width:100%}select{width:120px;font-size:13px;padding-inline:8px}.layout{display:flex;flex-direction:column}aside{order:-1;width:100%;display:grid;grid-template-columns:99px 1fr;gap:13px;z-index:2;top:0;padding:10px;align-items:center;border-color:#52766f}aside h2{font-size:22px;margin:3px 0}aside p{font-size:13px}#big{width:96px}#symbol,#tile{font-size:11px;line-height:1.35;margin-top:5px}#swatches{display:none}.stage{padding:0;margin:0}.items{width:100%}#gallery{grid-template-columns:repeat(auto-fill,minmax(97px,1fr));gap:5px}#gallery button{font-size:12px;padding-inline:4px;min-height:129px}#gallery .field{width:88px;height:88px}}
</style>
<main>
<header><div><strong>SLEX</strong><small>Tiled 1.3</small></div><div class="label">Field notes &nbsp; / &nbsp; 16 × 16</div></header>
<section class="intro"><div><h1>Trap &amp; FX Guide</h1><p>Choose a tile to see its details. Search by name, symbol, artwork or tile number.</p></div><div id="examples"></div></section>
<div class="bar"><nav id="filters" aria-label="Categories"></nav>
<input id="query" type="search" autocomplete="off" aria-label="Search traps and effects" placeholder="Search the guide…" maxlength="160">
<select id="order" aria-label="Display order"><option value="game">Game order</option><option value="name">A to Z</option><option value="id">Tile number</option></select></div>
<div class="meta"><span id="results" aria-live="polite"></span><button id="reset">Reset</button></div>
<div class="layout">
<section class="items"><div id="gallery"></div>
<div id="pages"><button id="prev">Previous</button><span class="label" id="position"></span><button id="next">Next</button></div></section>
<aside id="detail" aria-live="polite"><div class="stage"><canvas id="big"></canvas></div>
<div><div id="category" class="label"></div><h2 id="title"></h2><p id="note"></p><div id="tile"></div><div id="symbol"></div><div id="swatches"></div></div></aside>
</div>
<footer>This guide includes spoilers. Artwork descriptions explain the pictures. In-game effects can vary. A dash indicates unavailable art. Original tiles by Warwick Allison. See tile.doc and license with the game.</footer>
<noscript>Enable JavaScript to search this offline guide.</noscript>
</main>
<script>
'use strict';
const [all,art,palette,inks]=__PAYLOAD__;
const $=id=>document.getElementById(id);
let group='All',page=0,matches=[],selected=null;
const limit=48;
function paint(canvas,e){
 const n=e.ids.length===9?3:1;
 canvas.width=canvas.height=n*16;
 canvas.classList.toggle('field',n===3);
 const g=canvas.getContext('2d');
 g.fillStyle='#'+palette[12];g.fillRect(0,0,n*16,n*16);
 e.ids.forEach((id,i)=>{
   const p=art[id],x=i%n*16,y=Math.floor(i/n)*16;
   if(!p){if(id!==null){g.fillStyle='#ddd';g.fillRect(x+5,y+7,6,2)}return}
   for(let k=0;k<256;k++){g.fillStyle='#'+palette[p.charCodeAt(k)-65];g.fillRect(x+k%16,y+(k>>4),1,1)}
 });
}
function button(parent,e,action){
 const b=document.createElement('button'),c=document.createElement('canvas');
 b.type='button';b.title=e.name;b.setAttribute('aria-label',e.name);
 paint(c,e);b.append(c);b.onclick=action;parent.append(b);return b;
}
function show(e){
 selected=e;$('detail').hidden=!e;
 if(!e)return;
 paint($('big'),e);
 $('title').textContent=e.name;
 $('category').textContent=e.group+' / '+(e.ids.length===9?'3 × 3 cells':'16 × 16 pixels');
 $('note').textContent=e.note;
 $('symbol').textContent=e.symbol;
 const ids=e.ids.filter(i=>i!==null);
 $('tile').textContent=(ids.length===1?'Tile ':'Tiles ')+ids.map(id=>art[id]?id:'—').join(' · ');
 $('swatches').replaceChildren();
 const chars=new Set(ids.map(id=>art[id]||'').join('').replaceAll('M',''));
 for(const ch of chars){
  const index=ch.charCodeAt(0)-65,el=document.createElement('span');
  el.style.backgroundColor='#'+palette[index];el.title=inks[index]+' #'+palette[index];
  $('swatches').append(el);
 }
 for(const b of $('gallery').querySelectorAll('button'))b.setAttribute('aria-pressed',b.entry===e);
}
function render(pick=null){
 const start=page*limit,slice=matches.slice(start,start+limit),gallery=$('gallery');
 gallery.replaceChildren();
 $('results').textContent=matches.length?String(start+1)+'–'+(start+slice.length)+' of '+matches.length+(matches.length===1?' entry':' entries'):'No results';
 $('pages').hidden=matches.length<=limit;
 $('position').textContent=(page+1)+' / '+Math.ceil(matches.length/limit);
 $('prev').disabled=page===0;$('next').disabled=start+slice.length>=matches.length;
 if(!slice.length){
  const text=document.createElement('p');text.id='empty';text.textContent='Try another name or reset the filters.';gallery.append(text);
 }
 for(const e of slice){
  const b=button(gallery,e,()=>show(e));b.entry=e;b.append(document.createTextNode(e.name));
 }
 show(slice.includes(pick)?pick:slice[0]);
}
function refresh(pick=null){
 for(const b of $('filters').children)b.setAttribute('aria-pressed',b.textContent===group);
 const terms=$('query').value.toLowerCase().trim().split(/\s+/);
 matches=all.filter(e=>(group==='All'||e.group===group)&&terms.every(term=>
  /^#?[0-9]+$/.test(term)?e.ids.includes(Number(term.replace('#','')))||e.name.toLowerCase().split(' ').includes(term):
  [e.name,e.symbol,e.note,e.group].join(' ').toLowerCase().includes(term)));
 if($('order').value==='name') matches.sort((a,b)=>a.name.localeCompare(b.name,'en'));
 if($('order').value==='id') matches.sort((a,b)=>a.ids[0]-b.ids[0]);
 page=pick&&matches.includes(pick)?Math.floor(matches.indexOf(pick)/limit):0;render(pick);
}
for(const name of ['All','Traps','Effects','Fields','Rays','Alerts']){
 const b=document.createElement('button');b.textContent=name;
 b.onclick=()=>{group=name;refresh()};$('filters').append(b);
}
for(const name of ['Fiery explosion','Magical explosion','Frosty explosion']){
 const e=all.find(r=>r.name===name);
 if(e)button($('examples'),e,()=>{group=e.group;$('query').value='';refresh(e)});
}
$('query').oninput=()=>refresh();
$('order').onchange=()=>refresh(selected);
$('reset').onclick=()=>{group='All';$('query').value='';$('order').value='game';refresh()};
function turn(direction){
 page+=direction;render();$('results').scrollIntoView({block:'start'});
 const first=$('gallery').querySelector('button');if(first)first.focus({preventScroll:true});
}
$('prev').onclick=()=>turn(-1);$('next').onclick=()=>turn(1);
refresh();
</script></html>"""


def write(workshop, target):
    payload = json.dumps(collect(workshop),separators=(',',':')).replace('<','\\u003c')
    target.write_text(PAGE.replace('__PAYLOAD__',payload),encoding='utf8')


if __name__ == '__main__':
    write(Path(sys.argv[1]),Path(sys.argv[2]))
