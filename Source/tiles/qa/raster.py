"""Rasterize representative layouts with production view.c on a POSIX host.

    python3 tiles/qa/raster.py /path/to/build/Workshop ./renders --size 1280x720

Needs gcc and Pillow. Compiles the renderer with the same console mocks as
test_panels.py, captures its drawing operations, and replays them with a
monospace substitute for Consolas. The game state and menu rows are fixtures,
not a live Windows session. No game code is launched or game data modified.
"""
from pathlib import Path
import argparse, ast, csv, subprocess, tempfile
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

TILES = Path(__file__).resolve().parents[1]
SCENES = ('combat', 'inventory', 'pickup', 'help', 'journal', 'controls', 'creation', 'ground', 'fit')

# Use RGB integers for all logged brush and DIB colors. Windows COLORREF's
# byte order differs from a top-down BI_RGB DIB. Normalize the former here.
GDI = r"""
#undef RGB
#undef SelectObject
#undef SetDCBrushColor
#undef FillRect
#undef FrameRect
#undef CreateFontW
#undef StretchDIBits
#define RGB(r,g,b) (((r)<<16)|((g)<<8)|(b))
#define SelectObject(dc,obj) select_asset(obj)
#define SetDCBrushColor(dc,c) brush=(c)
#define FillRect(dc,r,b) rect('F',r)
#define FrameRect(dc,r,b) rect('E',r)
#define CreateFontW(h,w,...) (65536+((w)<<8)-(h))
#define StretchDIBits(dc,x,y,w,h,s,t,u,v,bits,...) tile_draw(x,y,w,h,u,bits)
static int brush,face=65536+16;
static int select_asset(int id){
 int prior=face;if(id>=65536)face=id;return prior;
}
static void rect(int op,RECT *r){
 printf("%c %d %d %d %d %06x\n",op,r->left,r->top,r->right,r->bottom,brush);
}
static void tile_draw(int x,int y,int w,int h,int side,const DWORD *p){
 int i;
 assert(x>=0&&x+w<=bw&&y>=0&&y+h<=bh);
 printf("D %d %d %d %d ",x,y,w,h);
 for(i=0;i<side*side;i++)printf("%06x",p[i]);
 putchar('\n');
}
static void title(int x,int y,int advance){
 printf("T %d %d %d %d %06x ",x,y,advance?advance:((face>>8)&255),face&255,current_ink);
}
static void TextOutA(int dc,int x,int y,const char *s,int n){
 int i;title(x,y,0);for(i=0;i<n;i++)printf("%04x",(unsigned char)s[i]);putchar('\n');
}
static void ExtTextOutW(int dc,int x,int y,int f,void *r,WCHAR *s,int n,int *dx){
 int i;title(x,y,dx?dx[0]:0);for(i=0;i<n;i++)printf("%04x",s[i]);putchar('\n');
}
static void TextOutW(int dc,int x,int y,WCHAR *s,int n){ ExtTextOutW(dc,x,y,0,NULL,s,n,NULL); }
"""

# A compact dungeon with colored walls, a pet, two corridors, a fountain,
# stairs, enemies and equipment. Terrain slots are the engine's S_* values.
FIXTURE = r"""
static void put(int x,int y,int id,int ch,unsigned flag){
 assert(id>0&&id<sizeof artwork/sizeof *artwork && x>=0 && x<W && y>=0 && y<H);
 tile_cell(x,y,ch,id,id==HERO_TILE,flag);
 tty[(y+1)*cols+x].Char.UnicodeChar=ch;
}
static void room(int x1,int y1,int x2,int y2,int color){
 int x,y,t;
 for(y=y1;y<=y2;y++)for(x=x1;x<=x2;x++){
  if(y==y1)t=x==x1?3:x==x2?4:2;
  else if(y==y2)t=x==x1?5:x==x2?6:2;
  else t=x==x1||x==x2?1:24;
  put(x,y,tileTerrain[t],t==24?'.':'-',t==24?0:color<<16);
 }
}
static void line(int row,const char *s,int attrs){
 int x;
 for(x=0;s[x]&&x<cols;x++){
  tty[row*cols+x].Char.UnicodeChar=(unsigned char)s[x];
  tty[row*cols+x].Attributes=attrs;
 }
}
static void dungeon(void){
 int i;
 room(15,2,25,8,0);room(17,13,30,19,4);
 room(32,5,46,14,0);room(53,2,63,9,2);room(50,16,60,20,0);
 for(i=26;i<32;i++)put(i,7,tileTerrain[26],'#',0);
 for(i=9;i<13;i++)put(22,i,tileTerrain[26],'#',0);
 for(i=47;i<53;i++)put(i,7,tileTerrain[26],'#',0);
 for(i=10;i<16;i++)put(57,i,tileTerrain[26],'#',0);
 put(25,7,tileTerrain[16],'-',0);put(32,7,tileTerrain[16],'-',0);
 put(46,7,tileTerrain[16],'-',0);put(53,7,tileTerrain[18],'+',0);
 put(22,8,tileTerrain[17],'-',0);put(22,13,tileTerrain[19],'+',0);
 put(57,9,tileTerrain[17],'-',0);put(57,16,tileTerrain[19],'+',0);
 put(37,7,tileTerrain[28],'<',0);put(20,5,tileTerrain[29],'>',0);
 put(36,12,tileTerrain[37],'{',0);put(54,4,tileTerrain[32],'_',0);
 put(39,10,HERO_TILE,'@',0);put(38,11,DOG,'d',8);put(40,10,MODRON,'M',0);
 put(43,8,CHEST,'(',0);put(42,11,GOLDPIECE,'$',0);put(34,9,DAGGER,')',0);
 put(56,7,KOBOLD,'k',0);put(27,16,NEWT,':',0);put(24,17,APPLE,'%',0);
 put(59,6,SHIELD,'[',0);put(52,18,SPEAR,')',0);put(18,4,RATION,'%',0);
 line(22,"Valkyrie   St:18 Dx:13 Co:17 In:9 Wi:12 Ch:9   Neutral",15);
 line(23,"Dlvl:3    $:85   HP:31(34)   Pw:7(9)   AC:5   Exp:3   T:184",7);
 info.dwCursorPosition=(COORD){39,11};
 tile_joined("You kill the modron monodrone!  Your ring mail blocks the modron monodrone's attack.  Welcome to experience level 3.");
}
static void scenario(const char *name){
 int inventory_ids[]={0,SPEAR,DAGGER,0,SHIELD,0,RATION,APPLE,0,SCROLL};
 char *inventory_rows[]={"Weapons","a - a blessed +1 spear (weapon in hand) {12}","b - 5 uncursed +0 daggers {20}",
  "Armor","c - an uncursed +3 small shield (being worn) {12}","Comestibles","d - an uncursed food ration {0}",
  "e - an apple {2}","Scrolls","f - a scroll of healing {0}"};
 int pickup_ids[]={0,0,0,GOLDPIECE,0,DAGGER,SPEAR,0,RATION};
 char *pickup_rows[]={"Pick up what?","","Coins","a + 85 gold pieces {1}","Weapons","b # [3] 5 uncursed daggers {20}","c - a spear {12}","Comestibles","d - a food ration {0}"};
 char *help[]={
   "Select one item:","","a - Long description of the game and commands.",
   "b - List of game commands.","c - Concise history of Slash'EM.","d - Info on a character in the game display.",
   "e - Info on what a given key does.","f - List of game options.","g - Longer explanation of game options.",
   "h - Full list of keyboard commands.","i - List of extended commands.","j - The NetHack license.",
   ""};
 char *creation[]={
   "Pick a role for your character","","Scroll with the space bar or the > key, NOT the arrow keys!",
   " ","a - an Acid Mage","b - an Activistor",
   "c - an Aklyst","d - an Alltecher","e - an Altmer",
   "f - an Amazon","g - an Anachronist","h - an Anachronounbinder",
   "i - an Archeologist","j - an Artist","k - an Assassin",
   "l - an Astronaut","m - an Augurer","n - a Barbarian",
   "o - a Bard","p - a Binder","q - a Bleeder",
   "r - a Bloodseeker","s - a Bosmer","t - a Bully",
   "u - a Butt Lover","v - a Camperstriker","w - a Cartomancer",
   "x - a Caveman/Cavewoman","y - a Cellar Child"};
 char *journal[]={"Extended Commands List","","#adjust     Adjust inventory letters.","#chat       Talk to someone.","#conduct    List voluntary challenges.","#dip        Dip an object into something.","#enhance    Advance or check weapon skills.","#jump       Jump to a location.","#loot       Loot a box or bag.","#name       Name an item or type of object.","#pray       Pray to the gods."};
 char *ground[]={"!Things that are here:","!85 gold pieces {1}","!a spear {12}","!a food ration {0}"};
 int ground_ids[]={0,GOLDPIECE,SPEAR,RATION};
 if(!strcmp(name,"combat"))tile_equipment(QA_BOW,0,QA_BOW,0);
 if(strcmp(name,"creation")){dungeon();assert(sample());}
 if(!strcmp(name,"inventory"))tile_inventory(inventory_rows,inventory_ids,10,"(end)",1);
 else if(!strcmp(name,"pickup"))tile_pickup(pickup_rows,pickup_ids,9,"(end)   Count 3",1);
 else if(!strcmp(name,"ground")){tile_page(ground,4,"--More--");tile_page_icons(ground_ids,4);}
 else if(!strcmp(name,"help")){tile_menu(1);tile_sheet(3,help,NULL,13,"(end)",1);}
 else if(!strcmp(name,"journal")){tile_menu(1);tile_sheet(4,journal,NULL,11,"--More--",1);}
 else if(!strcmp(name,"creation")){tile_menu(1);tile_sheet(3,creation,NULL,29,"(1 of 7)",1);}
 else if(!strcmp(name,"controls"))guide=1;
 else if(!strcmp(name,"fit"))zoom=0;
 sample();
 paint(0,0);
}
int main(int argc,char **argv){
 int i,j;
 assert(argc==4);
 width=atoi(argv[1]);height=atoi(argv[2]);
 cols=80;rows=25;info.dwSize=(COORD){cols,rows};
 INIT_PALETTE
 scenario(argv[3]);return 0;
}
"""

def build(workshop, folder):
    tree=ast.parse((TILES/'test_panels.py').read_text())
    src={node.targets[0].id:ast.literal_eval(node.value) for node in tree.body
         if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
         and node.targets[0].id in ('mock','test')}
    mock=src['mock'].split('static void sprite(')[0]
    mock=mock[:mock.index('#define ROOM_FLOOR_ID 24')]+'#define SLEX_HELD_IMAGES\n#include "classic.h"\n'+mock[mock.index('#include "inlay.h"'):]
    mock=mock.replace('static const char artwork[32][257]={"","OPN"};', '#include "art.h"')
    read=src['test'].split('static void draw(')[0]
    v=(TILES/'view.c').read_text()
    body=v[v.index('#define W 79'):v.index('static void fullscreen(')]
    init=next(s for s in v.splitlines() if 'pix[i][j]=pal[artwork[i][j]' in s)
    names={'bow':'QA_BOW','gold piece':'GOLDPIECE','spear':'SPEAR','dagger':'DAGGER','small shield':'SHIELD',
           'apple':'APPLE','food ration':'RATION','little dog':'DOG','modron monodrone':'MODRON',
           'newt':'NEWT','kobold':'KOBOLD','chest':'CHEST','healing':'SCROLL'}
    defines={}
    with (workshop/'catalog.tsv').open(encoding='utf8',newline='') as file:
        for row in csv.DictReader(file,delimiter='\t'):
            name=row['name']
            if name in names and (name!='healing' or row['family']=='scroll'):
                defines.setdefault(names[name],int(row['tile']))
    if not set(names.values())<=set(defines):
        raise ValueError('Missing fixture sprites from generated catalog')
    ids=''.join(f'#define {k} {n}\n' for k,n in defines.items())
    script=folder/'paint.c'
    script.write_text(mock+GDI+body+read+ids+FIXTURE.replace('INIT_PALETTE',init))
    include=workshop.parent/'SLASHEM-Extended-master'/'include'
    exe=folder/'paint'
    subprocess.run(['gcc','-std=c11','-O0','-I'+str(TILES),'-I'+str(include),str(script),'-lm','-o',str(exe)],check=True)
    return exe

def replay(commands,width,height,font_path):
    canvas=Image.new('RGB',(max(704,width),max(461,height)))
    draw=ImageDraw.Draw(canvas)
    @lru_cache(None)
    def font(size):
        return ImageFont.truetype(font_path,size)
    for command in commands.splitlines():
        op,*args=command.split()
        if op=='D':
            x,y,w,h=map(int,args[:4])
            side=32 if len(args[4])==6144 else 16
            tile=Image.frombytes('RGB',(side,side),bytes.fromhex(args[4]))
            canvas.paste(tile.resize((w,h),Image.Resampling.NEAREST),(x,y))
        elif op in ('F','E'):
            x,y,right,bottom=map(int,args[:4])
            if right>x and bottom>y:
                ink='#'+args[4]
                draw.rectangle((x,y,right-1,bottom-1),fill=ink if op=='F' else None,outline=ink)
        elif op=='T' and len(args)>5:
            x,y,step,h=map(int,args[:4])
            step=step or max(1,round(h*0.51))
            size=max(1,min(round(h*.88),round(step/.6)))
            style=font(size)
            text=bytes.fromhex(args[5]).decode('utf-16-be')
            for i,ch in enumerate(text):
                if ch!=' ':
                    draw.text((x+step*i,y),ch,font=style,fill='#'+args[4])
        elif op!='T':
            raise ValueError(op)
    return canvas.resize((width,height),Image.Resampling.NEAREST)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('workshop',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--size',default='1280x720')
    p.add_argument('--font',default='DejaVuSansMono.ttf')
    p.add_argument('--scenes',nargs='+',choices=SCENES,default=SCENES)
    a=p.parse_args()
    w,h=map(int,a.size.lower().split('x'))
    if not (1<=w<=8192 and 1<=h<=8192):p.error('Choose a size between 1 and 8192 pixels on each axis')
    a.output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        exe=build(a.workshop.resolve(),Path(tmp))
        for scene in a.scenes:
            cmds=subprocess.check_output([str(exe),str(w),str(h),scene],text=True)
            dest=a.output/f'{scene}.png'
            replay(cmds,w,h,a.font).save(dest)
            print(dest)

if __name__=='__main__':
    main()
