"""Export a standalone controls reference from the bundled QA transcript."""
from pathlib import Path
import json,base64,re,sys
here=Path(__file__).resolve().parent
rows=[l.split('\t',2)[-1] for l in (here.parent/'Audit/Sheets.tsv').read_text('latin1').splitlines() if l.startswith('row\t')]
bindings=[]
for i,row in enumerate(rows):
    if row=='Command keys:':
        keys=[r.split('\t',1) for r in rows[i+1:rows.index('',i+1)]]
        bindings.append(keys)
a=next(i for i,r in enumerate(rows) if r.strip()=='Extended Commands List')
b=next(i for i,r in enumerate(rows) if 'Commands marked with a *' in r)
commands={}
for row in rows[a:b]:
    m=re.match(r'^\s*\*?\s*(\S+)\s+-\s+(.+)$',row)
    if m:
        key,desc=m.groups()
        commands['#'+key]=desc
    elif commands and row:commands['#'+key]+=' '+row.strip()
assert [len(x) for x in bindings]==[82,93] and len(commands)==96
for mode in bindings:
    assert all(desc+'.' in commands.values() for k,desc in mode)
desktop=[
 ('F2','Open or dismiss the controls card. Esc also closes the card.'),
 ('F3 / F4','Zoom out or in. The starting view uses 32-pixel tiles.'),
 ('F5','Fit the entire dungeon and recenter.'),
 ('F6','Cycle dungeon lighting for this session. Choose animated, still or off. Windows reduced motion skips animated lighting.'),
 ('F11','Toggle borderless fullscreen.'),
 ('Ctrl + Shift + arrows','Pan the map. Use F5 to reset.'),
 ('Wheel','Scroll long panels and messages, or zoom the map.'),
 ('Ctrl + Shift + PgUp / PgDn','Scroll five lines on the current page.'),
 ('Space','Continue at a More prompt.'),
 ('< / >','Page backward or forward in a selection menu.'),
 ('Esc','Open the system menu on your turn, or cancel a selection or quantity.'),
 ('i / v / d / p','In the Escape inventory submenu, list inventory, invoke, drop or dip.'),
 ('Shift + S','Save and quit from a normal turn. Confirm when prompted.'),
 ('Alt + F4','Show the force-close warning. Choose No and use Shift + S to keep your progress.')]
views=[
 ('combat','Combat','A long combat message wraps above the map.'),
 ('inventory','Inventory','Press i to view carried items. The game reveals each item according to your character’s knowledge.'),
 ('pickup','Pickup','Press , over a pile. Type a quantity before the item letter to take part of a stack, then confirm with Enter.'),
 ('main','System menu','Esc opens the main menu from a normal turn. Use the letters displayed beside each choice.'),
 ('help','Help','Press ? for the game’s help pages, including its live key list.'),
 ('options','Options','Press Shift + O to open options. Check number_pad when switching between movement layouts.'),
 ('roles','Creation','Use < and > to browse role pages. Press the displayed letter to choose.'),
 ('controls','Controls','Press F2 for quick help. Close the card with F2 or Esc.')]
shots=[[name,explanation,'data:image/png;base64,'+base64.b64encode((here/(key+'.png')).read_bytes()).decode(),key in {'combat','pickup','controls'}] for key,name,explanation in views]
data=json.dumps([shots,[desktop,bindings[1],bindings[0],list(commands.items())]],separators=(',',':')).replace('<','\\u003c')
target=Path(sys.argv[1])
target.write_text((here/'guide.html').read_text().replace('/*DATA*/',data))
