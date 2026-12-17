"""Replay the two original captures against their historical sprite tables."""
from pathlib import Path
from hashlib import sha256
from pigment import HEX
import struct,json,re
here=Path(__file__).resolve().parent
hashes=json.loads((here/'legacy.json').read_text(encoding='utf8'))['hashes']
sprites=[('', '')]
for f in ['other','monsters','objects']:
 sheet=Path('win/share/'+f+'.txt')
 if not sheet.exists():break
 data=sheet.read_bytes().replace(b'\r\n',b'\n')
 # Saved IDs are offsets into the concatenated sheets. Never display an
 # unrelated image after a sheet changes or disappears.
 if sha256(data).hexdigest()!=hashes[f]:break
 for n,p in re.findall(r'# tile \d+ \((.*)\)\s*\{([^}]+)\}',data.decode()):
  sprites.append((n,''.join(p.split())))
frames=[];art={}
capture_width=79  # fixed wire format of the two bundled recordings
for f in ('map1','map2'):
 d=struct.iter_unpack('<iiii',(here/f).read_bytes())
 cells=[(i%capture_width,i//capture_width,chr(ch),t,h,flags) for i,(ch,t,h,flags) in enumerate(d) if ch>32]
 frames.append(cells)
 for x,y,ch,t,h,flags in cells:
  if 0<t<len(sprites):art[t]=sprites[t]
x0,y0=[min((c[i] for frame in frames for c in frame),default=0) for i in (0,1)]
frames=[[(x-x0,y-y0,ch,t,h,flags) for x,y,ch,t,h,flags in frame] for frame in frames]
width,height=[1+max((c[i] for frame in frames for c in frame),default=0) for i in (0,1)]
data=json.dumps([frames,art,HEX,width,height],separators=(',',':')).replace('<','\\u003c')
Path('SLEX-Tile-Preview.html').write_text('''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SLEX • MapFox</title>
<style>*{box-sizing:border-box}body{margin:0;padding:5vh 5vw;background:#0c1216;color:#ecf0e7;font:16px system-ui}main{max-width:810px;margin:auto}small{font:700 12px monospace;letter-spacing:2px;color:#86dbbf}h1{font:normal clamp(27px,6vw,46px) Georgia;margin:14px 0}p{color:#b2c0c5;line-height:1.55}canvas{width:100%;height:auto;image-rendering:pixelated;display:block;background:#05080a}nav{display:flex;gap:7px;flex-wrap:wrap;margin:22px 0 12px}button{background:#18232a;border:1px solid #405356;color:#eef3e8;padding:10px 15px;font:600 14px system-ui;cursor:pointer;border-radius:5px}button[aria-pressed=true]{background:#efc77c;color:#111;border-color:#efc77c}button:last-child{margin-left:auto}#info{padding:13px;color:#f2cf89;background:#1b262a;font:14px monospace}footer{font:12px system-ui;color:#839699}</style>
<main><small>SLEX &nbsp; / &nbsp; TILED 1.3 &nbsp; / &nbsp; MAP REPLAY</small><h1>The Dungeons of Doom</h1><p>Level 1 · MapFox the Lubber &nbsp; / &nbsp; Captured in a live Phase 2 SLEX run</p>
<nav><button id=a>Turn 1</button><button id=b>Turn 2</button><button id=toggle>Show ASCII</button></nav>
<canvas id=c aria-label="Map replay"></canvas><div id=info></div><p>MapFox moves north on turn 2, revealing the stairs beneath him. Switch views to compare the same squares. Tap a tile to see its artwork label.</p><footer>Two recorded turns, cropped to the starting room. The preview uses the bundled 16 × 16 artwork credited to Warwick Allison. See tile.doc and license in the Windows package.</footer></main>
<script>
const [frames,art,pal,width,height]='''+data+''';
const $=id=>document.getElementById(id),c=$('c'),ctx=c.getContext('2d');
c.width=16*width;c.height=16*height;
let index=0,ascii=false;
function draw(){
 $('a').setAttribute('aria-pressed',index==0);$('b').setAttribute('aria-pressed',index==1);
 $('toggle').textContent=ascii?'Show tiles':'Show ASCII';ctx.clearRect(0,0,c.width,c.height);
 for(const [x,y,ch,id,h,f] of frames[index]){
  let i=x*16,j=y*16;
  if(ascii||!art[id]){
   ctx.font='bold 14px monospace';ctx.fillStyle=h?'#ffd278':'#d1e0ec';ctx.fillText(ch,i+4,j+13)
  }else for(let k=0;k<256;k++){
   ctx.fillStyle='#'+pal[art[id][1].charCodeAt(k)-65];ctx.fillRect(i+k%16,j+(k>>4),1,1)
  }
  if(h||f&8){ctx.strokeStyle=h?'#ffd278':'#86dbbf';ctx.strokeRect(i+.5,j+.5,15,15)}
 }
 $('info').textContent=index?'Turn 2   /   Stairs visible below the player':'Turn 1   /   Gold border marks the player'
}
$('a').onclick=()=>{index=0;draw()};$('b').onclick=()=>{index=1;draw()};$('toggle').onclick=()=>{ascii=!ascii;draw()};
c.onclick=e=>{
 const box=c.getBoundingClientRect(),col=Math.floor((e.clientX-box.left)*width/box.width),row=Math.floor((e.clientY-box.top)*height/box.height);
 const v=frames[index].find(([x,y])=>x===col&&y===row);
 $('info').textContent=v?v[2]+'   /   '+(!art[v[3]]?'ASCII':v[4]?'Player · human placeholder':art[v[3]][0]):'Empty square'
};
draw()</script>''',encoding='utf8')
