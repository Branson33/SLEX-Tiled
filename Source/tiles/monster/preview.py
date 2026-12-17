"""Create an exact-pixel contact sheet from a 6.8 release. Pillow is optional."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import sys,json,csv,gzip
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pigment import HEX

def make(root,outfile):
    palette=[bytes.fromhex(c) for c in HEX]
    ink='#fffae5';gold='#ffca71';mist='#b9d5c8';background='#0f302e';rule='#416764'
    page=Image.new('RGB',(1224,1130),background)
    draw=ImageDraw.Draw(page)
    art=json.load(open(root/'art.json',encoding='utf8'))
    entries={}
    with gzip.open(root/'monster-plans.jsonl.gz','rt') as f:
        for m in map(json.loads,f):
            if 'review68' in m:
                entries[m['name']]=(m['review68']['before'],art[m['tile']][1],m['review68']['decision'])
    def text(x,y,string,size,color=ink,face='DejaVuSans',align='mm'):
        font=ImageFont.truetype(face+'.ttf',size)
        draw.text((x,y),string,font=font,fill=color,anchor=align)
    def tile(x,y,p):
        t=Image.new('RGB',(16,16))
        t.putdata([tuple(palette[ord(c)-65])for c in p])
        page.paste(t.resize((112,112),Image.Resampling.NEAREST),(x-56,y))
    def line(y):
        draw.line((36,y,1188,y),fill=rule,width=1)
    mono='DejaVuSansMono-Bold'
    text(36,38,'S L E X    /    CLASSIC TILES',17,gold,mono,'lm')
    text(1188,38,'PHASE 6.8     ·     16 × 16',17,mist,mono,'rm')
    text(36,93,'Monster Field Guide',43,ink,'DejaVuSerif','lm')
    text(1188,94,'6.7   →   6.8',24,gold,mono,'rm')
    groups=[('Animals and insects',['police dog','kaleidoscope ant','terror fly','backwheel sculpin']),
            ('People and professions',['gnome researcher','burgundy giant','double image','magenta ogre']),
            ('Undead and demons',['sin image','rainbow zombie','corpse-candle','unbalanced vampire']),
            ('Original tile revisions',['fire ant','snow ant','tiger','winter wolf'])]
    for j,(title,names) in enumerate(groups):
        y=142+j*194
        line(y)
        text(36,y+25,title,19,mist,'DejaVuSans-Bold','lm')
        for i,name in enumerate(names):
            x=180+288*i
            before,after,decision=entries[name]
            assert before!=after and before and after
            tile(x-72,y+46,before);tile(x+72,y+46,after)
            text(x,y+102,'→',24,gold)
            text(x,y+176,name,18)
    y=918;line(y)
    text(36,y+26,'Special entries',20,mist,'DejaVuSans-Bold','lm')
    text(1188,y+26,'95 NEW DRAWINGS',16,gold,mono,'rm')
    for i,name in enumerate(['hilted polearm','slex save','winning ticket','archglorkum','16-bit subsystem','test dummy']):
        x=132+i*192
        before,after,decision=entries[name]
        assert not before and decision=='special'
        tile(x,y+52,after);text(x,y+186,name,17)
    page.save(outfile)
if __name__=='__main__':make(Path(sys.argv[1]),sys.argv[2])
