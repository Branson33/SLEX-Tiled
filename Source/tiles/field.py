"""Offline terrain sheet and controlled display samples from the release tables."""
from pathlib import Path
import csv,json,sys
from pigment import HEX
w=Path(sys.argv[1])
art=json.loads((w/'art.json').read_text(encoding='utf8'))
with (w/'catalog.tsv').open(encoding='utf8',newline='') as f:
 rows=[r for r in csv.DictReader(f,delimiter='\t') if r['kind']=='dungeon']
rooms=json.loads((w/'rooms.json').read_text(encoding='utf8'))
tiles={r['name'].removeprefix('S_'):int(r['tile'] or 0) for r in rows}
new=[r['name'].removeprefix('S_') for r in rows if r['status'] in ('Terrain','Generated','Reviewed')]
ids=set(tiles.values())|{j for r in rooms.values() for j in r.get('tiles',[])}
d=[tiles,{i:art[i][1] for i in ids if i and 0<i<len(art) and art[i]},rooms,HEX,new]
payload=json.dumps(d,separators=(',',':')).replace('<','\\u003c')
path=Path('SLEX-Dungeon-Atlas.html')
path.write_text('''<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>SLEX / Dungeon Atlas</title>
<style>*{box-sizing:border-box}body{background:#101617;color:#eee9da;margin:0 auto;width:min(1120px,94vw);font:15px system-ui;padding:35px 0}h1,h2{font:normal 38px Georgia;margin:12px 0}h2{font-size:26px}small{font:13px monospace;color:#8bd8bd;letter-spacing:1px}p{line-height:1.5;color:#b8cac6}select,button{cursor:pointer;background:#1a2628;color:#eee9da;border:1px solid #455b59;font:14px monospace;border-radius:4px;padding:10px;max-width:100%}button:hover{border-color:#f6cc7a}#gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:7px}canvas{image-rendering:pixelated;display:block}button canvas{width:80px;margin:4px auto 14px}button{overflow-wrap:anywhere;padding:12px 3px;font-size:12px}#room{width:100%}.layout{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:26px;border-block:1px solid #344846;margin:24px 0;padding:22px 0}#what{overflow-wrap:anywhere;color:#f0c87a}#note{font:14px/1.5 monospace}#note b{color:#f0c87a}#tools{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}.active{background:#eac780;color:#172122}#tools button{padding:9px 13px}@media(max-width:760px){.layout{grid-template-columns:minmax(0,1fr)}h1{font-size:32px}#gallery{grid-template-columns:repeat(3,1fr)}button{font-size:11px}}</style>
<small>SLEX &nbsp; / &nbsp; TILED 1.3 &nbsp; / &nbsp; CLASSIC 16 × 16</small>
<h1>Dungeon Atlas</h1><p><span id=counts></span></p>
<div class=layout><canvas id=room width=240 height=144></canvas><section><small>ROOM STUDY</small><h2 id=what></h2><select aria-label="Room" id=pick></select><p id=note></p><p>These are illustrative layouts using the compiled artwork. SLEX determines the actual room shape, contents and visibility.</p><small id=focus></small></section></div>
<h2>Terrain and furnishings</h2><p>Select a tile to place it at the center of the study. Change rooms to restore the sample. A dash marks missing artwork.</p>
<div id=tools></div><div id=gallery></div>
<p>Original tiles credited to Warwick Allison. See tile.doc and license in the accompanying game. This reference includes spoilers.</p><script>
const [tiles,art,rooms,pal,newTiles]=JSON.parse('''+json.dumps(payload)+''');
const $=s=>document.getElementById(s);
const styles=new Set(Object.values(rooms).filter(r=>!r.silent).map(r=>r.style));
$('counts').textContent=Object.keys(tiles).length+' dungeon symbols · '+Object.keys(rooms).length+' room and shop codes · '+styles.size+' shared architectural styles';
function draw(c,id,x=0,y=0){
 const ctx=c.getContext('2d'),p=art[id];x*=16;y*=16;
 if(!p||p.length!==256||!/^[A-Z]+$/.test(p)||p==='M'.repeat(256)){
  ctx.clearRect(x,y,16,16);ctx.fillStyle='#aac2bc';ctx.fillRect(x+4,y+7,8,2);return
 }
 for(let k=0;k<256;k++){ctx.fillStyle='#'+pal[p.charCodeAt(k)-65];ctx.fillRect(x+k%16,y+(k>>4),1,1)}
}
const samples={
MACHINEROOM:'tunnelwall stalactite crystalwater',SHOWERROOM:'bubbles raincloud bubbles',VOIDROOM:'nethermist nethermist nethermist',MIRASPA:'urinelake urinelake urinelake',RIVERROOM:'pool water pool',DIVERPARADISE:'watertunnel water watertunnel',CRYPTROOM:'gravewall cryptfloor grave',HAMLETROOM:'well wagon grassland',WIZARDSDORM:'carvedbed woodentable carvedbed',SLEEPINGROOM:'strawmattress strawmattress strawmattress',EMPTYDESERT:'sand shiftingsand sand',COOLINGCHAMBER:'snow ice snow',MEADOWROOM:'grassland grassland grassland',FUNGALMARSHROOM:'moorland moorland moorland',NUCLEARCHAMBER:'styxriver styxriver styxriver',MIXEDPOOL:'pool crystalwater pool',THE_AREA_ROOM:'room pentagram room',GREENCROSSROOM:'grassland pavedfloor grassland',CENTRALTEDIUM:'highway highway highway',HELLPIT:'lava lava lava',ARDUOUSMOUNTAIN:'mountain tunnelwall mountain',SWAMP:'pool moorland pool',LEVELFFROOM:'farmland highway grassland',COURT:'room throne room',TEMPLE:'room altar room',RUINEDCHURCH:'cryptfloor altar cryptfloor',MORGUE:'grave grave grave',LEVELSEVENTYROOM:'gravewall gravewall gravewall',RAMPAGEROOM:'rockwall rockwall rockwall',GIANTCOURT:'room throne room'};
let select=$('pick');for(let k of Object.keys(rooms).sort())select.add(new Option(k,k));if(Object.hasOwn(rooms,'MACHINEROOM'))select.value='MACHINEROOM';
if(!select.length){select.add(new Option('Terrain only',''));select.disabled=true}
function show(key){const k=select.value,r=rooms[k]||{style:'Terrain only',silent:true},c=$('room');$('what').textContent=r.silent?'Terrain only':r.style;$('note').textContent=(r.id==null?'':'Code '+r.id+' · ')+(r.silent?'No revealing floor design. Only terrain supplied by the game is shown.':'Inlays can appear on visible plain floor while inside, after an entrance message.');const pair=r.silent?[]:r.tiles||[],base=art[pair[0]]?pair[0]:tiles.room,accent=art[pair[1]]?pair[1]:base;
 for(let y=0;y<9;y++)for(let x=0;x<15;x++){let i=(x+2*y)%5===0?accent:base;if(y==0)i=x==0?tiles.tlcorn:x==14?tiles.trcorn:tiles.hwall;else if(y==8)i=x==0?tiles.blcorn:x==14?tiles.brcorn:tiles.hwall;else if(x==0||x==14)i=tiles.vwall;if(y==4&&x==14)i=tiles.vodoor;draw(c,i,x,y)}
 if(Object.hasOwn(samples,k))samples[k].split(' ').forEach((n,i)=>{if(n!='room'&&tiles[n])draw(c,tiles[n],3+i*4,4)});
 if(key)draw(c,tiles[key],7,4);$('focus').textContent=key?'CENTER / '+key.toUpperCase():'';
}
select.onchange=()=>show();show();
const groups={'All':null,'New artwork':newTiles,'Water and hazards':'pool ice lava water watertunnel crystalwater moorland urinelake shiftingsand styxriver nethermist stalactite bubbles raincloud','Furnishings':'altar grave throne sink toilet fountain well poisonedwell wagon burningwagon woodentable strawmattress pentagram carvedbed'};
for(let [label,names] of Object.entries(groups)){let b=document.createElement('button');b.textContent=label;$('tools').append(b);b.onclick=()=>{for(let el of $('tools').children)el.classList.toggle('active',el===b);$('gallery').replaceChildren();for(let n of (typeof names==='string'?names.split(' '):names||Object.keys(tiles))){if(!Object.hasOwn(tiles,n))continue;let e=document.createElement('button'),v=document.createElement('canvas');v.width=v.height=16;draw(v,tiles[n]);e.append(v,n);e.onclick=()=>{show(n);$('room').scrollIntoView({block:'center'})};$('gallery').append(e)}}}
$('tools').children[newTiles.length?1:0].click()</script>''',encoding='utf8')
