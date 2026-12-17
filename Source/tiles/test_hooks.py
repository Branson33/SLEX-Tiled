"""Test the six tile injection sites without touching the supplied sources.

python3 test_hooks.py [path/to/fresh/game/tree]
The default uses the bundled source ZIP. When gcc is installed a standalone
fixture checks the menu snapshots without starting the game.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

here = Path(__file__).resolve().parent
anchors = {
    'src/pickup.c': b'end_menu(win, qstr);\n\tn = select_menu(win, how, pick_list);',
    'win/tty/wintty.c': b'mapglyph(glyph, &ch, &color, &special, x, y);',
    'win/tty/topl.c': b'g_putch((int)*str++);',
    'src/invent.c': b'putstr(tmpwin, 0, doname(otmp));',
    'src/hack.c': b'if (*u.ushops_entered)\n\t    u_entered_shop(u.ushops_entered);',
    'src/display.c': b'return objnum_to_glyph(levl[x][y].mem_obj - 1);',
}

fixture = r'''
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXWIN 20
#define BUFSZ 2048
#define QBUFSZ 2048
#define MAX_GLYPH 22
#define GLYPH_OBJ_OFF 1
#define OBJ_FLOOR 1
#define OBJ_INVENT 2
#define CORPSE 3
#define UninformationXtra 0
#define glyph_is_object(g) ((g)>0)
#define glyph_is_body(g) ((g)==4)
#define isok(x,y) ((x)==1 && (y)==1)
struct obj {
 int otyp,dknown,oinvis,oinvisreal,where,ox,oy,invlet;
 struct obj *nobj,*nexthere;
} *invent;
struct { struct obj *objects[2][2]; } level;
struct { int ux,uy; } u={1,1};
struct { int gameover; } program_state;
struct WinDesc { char **data; };
typedef struct item {
 struct item *next;
 union { void *a_void; struct obj *a_obj; char a_char; } identifier;
 int glyph,selected,selector;
 long count;
 char *str;
} tty_menu_item;
static int checks,hidden;
static int zone_obscured(void){checks++;return hidden;}
static int tile_choice(int glyph,int hero){assert(!hero);return glyph;}
static int tile_identified(int base,struct obj *obj,int t){assert(obj->otyp==t);return base+100;}
#include "inventory.h"
static int kind,n,icon,page,depth;
static char row[BUFSZ+48],footer[QBUFSZ+48];
void tile_joined(const char *text){strcpy(row,text);}
void tile_sheet(int k,char **lines,int *ids,int count,const char *prompt,int p){
 kind=k;n=count;page=p;
 if(count<=0){
  assert(!lines && !ids);
  depth+=(count<0?1:-1);
  assert(depth>=0);
  return;
 }
 icon=ids?ids[0]:0;
 assert(lines && lines[0]);
 if(count==3)assert(!strcmp(lines[1],"") && !strcmp(lines[2],"Final"));
 strcpy(row,lines[0]);strcpy(footer,prompt?prompt:"");
}
void tile_inventory(char **a,int *b,int c,const char *d,int e){tile_sheet(1,a,b,c,d,e);}
void tile_pickup(char **a,int *b,int c,const char *d,int e){tile_sheet(2,a,b,c,d,e);}
int main(void){
 char name[]="An unusually long original label",second[]="Other window";
 char *data[]={NULL,"\001  Indented",NULL,"\002Final"};
 struct WinDesc text={data};
 struct obj held={1,1,0,0,OBJ_INVENT,0,0,'x',NULL,NULL};
 struct obj floor={1,1,0,0,OBJ_FLOOR,1,1,0,NULL,NULL};
 tty_menu_item a={0},b={0};
 int i;
 sheet_progress("Saving:");sheet_progress(".");sheet_progress(".");
 assert(!strcmp(row,"Saving:.."));
 sheet_progress("Restoring:");sheet_progress(".");
 assert(!strcmp(row,"Restoring:."));
 sheet_raw(1,"Initial");sheet_raw(2,"Warning");
 sheet_warnings(2,"Hit <Enter> to continue.");
 assert(n==2 && kind==4 && !strcmp(row,"Initial"));
 for(i=1;i<=INV_ROWS+1;i++)sheet_raw(i,i==2?"Second":"Other");
 sheet_warnings(INV_ROWS+1,"Continue");
 assert(n==INV_ROWS && !strcmp(row,"Second"));
 sheet_raw(1,"New batch");sheet_warnings(1,"Continue");
 assert(n==1 && !strcmp(row,"New batch"));
 a.identifier.a_char='x';a.selector='x';a.glyph=2;a.str=name;
 b.identifier.a_obj=&floor;b.selector='p';b.glyph=2;b.str=second;
 invent=&held;level.objects[1][1]=&floor;
 inv_save(1,&a);inv_save(2,&b);
 name[2]=second[2]=0;
 inv_publish(1,&a,NULL,"(2 of 3)",2,1,12L);
 assert(kind==3 && !checks && !icon && page==2 && n==1);
 assert(!strcmp(row,"x - An unusually long original label"));
 assert(!strcmp(footer,"(2 of 3)   Count 12"));
 a.selected=1;a.count=-1L;
 inv_publish(1,&a,NULL,"(end)",1,0,0L);
 assert(!strncmp(row,"x + ",4));
 a.count=42L;
 inv_publish(1,&a,NULL,"(end)",1,0,0L);
 assert(!strncmp(row,"x # [42] ",9));
 inv_publish(1,NULL,NULL,"(end)",1,0,0L);
 assert(n==1 && !row[0] && !icon);
 sheet_text(3,&text,1,3,"--More--");
 assert(kind==4 && page==1 && !strcmp(row,"  Indented") && !strcmp(footer,"--More--"));
 sheet_text(3,&text,3,1,"next");
 assert(page==2 && !strcmp(row,"Final"));
 sheet_release(3);
 sheet_text(3,&text,0,0,"empty");
 assert(page==1 && n==1 && !row[0]);
 tile_inventory_id(1);inv_top.active=1;inv_notify(NULL,NULL,-1,NULL,0);
 tile_pickup_id(2);tile_pickup_id(-1); /* child cancelled before display */
 assert(inv_top.active==1 && depth==1);
 tile_pickup_id(2);inv_top.active=2;inv_notify(NULL,NULL,-1,NULL,0);
 inv_publish(2,&b,NULL,"(end)",1,0,0L);
 assert(kind==2 && depth==2 && icon==102 && !strcmp(row,"p - Other window"));
 hidden=1;
 inv_publish(2,&b,NULL,"(end)",1,0,0L);
 assert(!icon);
 hidden=0;
 tile_pickup_id(-1);sheet_release(2);
 inv_publish(1,&a,NULL,"(end)",1,0,0L);
 assert(kind==1 && depth==1 && icon==102 && !strcmp(row,"x # [42] An unusually long original label"));
 tile_inventory_id(-1);sheet_release(1);
 assert(!depth && !inv_depth && inv_top.active==-1 && !strcmp(inv_label(1,&a),"An"));
 return 0;
}
'''

def invoke(root, expected=None):
    # Exercise the same checks under optimized Python, without assert.
    before = {f:(root/f).read_bytes() for f in anchors}
    result = subprocess.run([sys.executable, '-O', str(here/'hook.py')],
                            cwd=root, text=True, capture_output=True)
    after = {f:(root/f).read_bytes() for f in anchors}
    if expected:
        if not result.returncode or expected not in result.stderr:
            raise RuntimeError(f'Expected hook rejection for {expected}\n{result.stderr}')
        if before != after:
            raise RuntimeError('A rejected tree was partially patched')
    elif result.returncode:
        raise RuntimeError(result.stderr)
    elif any(data.count(b'/* SLEX tile hooks */')!=1 for data in after.values()):
        raise RuntimeError('Expected exactly one complete installation')
    return after

def test(inputs):
    originals = {f:data.replace(b'\r\n',b'\n') for f,data in inputs.items()}
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        for path,data in originals.items():
            (root/path).parent.mkdir(parents=True,exist_ok=True)
            (root/path).write_bytes(data)
        interactive=[
            ('src/pickup.c', b'traverse_how|AUTOSELECT_SINGLE'),
            ('src/pickup.c', b'putstr(tmpwin, 0, doname(otmp));'),
            ('win/tty/wintty.c', b'dmore(cw, resp);'),
            ('win/tty/wintty.c', b'xwaitforspace(resp);'),
            ('win/tty/wintty.c', b'dmore(cw, quitchars);'),
            ('win/tty/wintty.c', b'process_menu_window(window, cw);'),
            ('win/tty/wintty.c', b'free_window_info(cw, FALSE);'),
            ('win/tty/wintty.c', b'free_window_info(cw, TRUE);'),
            ('win/tty/wintty.c', b'wins[i] = 0;'),
            ('win/tty/wintty.c', b'if(ttyDisplay) ttyDisplay->rawprint++;'),
            ('win/tty/wintty.c', b'getret();'),
            ('win/tty/wintty.c', b'if(cw->offx == 10 || cw->maxrow >= (int) ttyDisplay->rows) {'),
            ('win/tty/wintty.c', b'curr->str[strlen(curr->str) - (len - ttyDisplay->cols)] = 0;'),
            ('src/invent.c', b'n = select_menu(win, want_reply ? PICK_ONE : PICK_NONE, &selected);'),
        ]
        for path,anchor in list(anchors.items())+interactive:
            data = originals[path]
            if anchor not in data:
                raise RuntimeError(f'Obsolete test anchor for {path}')
            for defect in (b'/* upstream changed */', anchor+anchor):
                (root/path).write_bytes(data.replace(anchor,defect))
                invoke(root, path)
            (root/path).write_bytes(data)
        normal = invoke(root)
        tty = normal['win/tty/wintty.c']
        for token,count in [(b'tile_menu(1);',2),(b'tile_menu(-1);',2),
                            (b'tile_sheet(sheet_kind,NULL,NULL,-1,NULL,0);',1),
                            (b'tile_sheet(sheet_kind,NULL,NULL,0,NULL,0);',1),
                            (b'tile_sheet(SHEET_TEXT,NULL,NULL,-1,NULL,0);',1),
                            (b'tile_sheet(SHEET_TEXT,NULL,NULL,0,NULL,0);',1),
                            (b'sheet_progress(str);',1),
                            (b'inv_publish(window,page_start',2),
                            (b'sheet_text(window,cw,i-n,n,',2),
                            (b'sheet_release(window);',2)]:
            if tty.count(token)!=count:
                raise RuntimeError(f'Incorrect number of menu callbacks for {token!r}')
        invoke(root,'already has tile hooks')
        for path,data in originals.items():
            (root/path).write_bytes(data.replace(b'\n',b'\r\n'))
        crlf = invoke(root)
        if any(crlf[f]!=normal[f].replace(b'\n',b'\r\n') for f in normal):
            raise RuntimeError('Line ending mismatch')
        if shutil.which('gcc'):
            program = root/'test-menu'
            subprocess.run(['gcc','-std=c11','-Wall','-Wextra','-Werror','-I',str(here),
                            '-x','c','-','-o',str(program)],input=fixture,text=True,check=True)
            subprocess.run([str(program)],check=True)
            print('PASS streamed text, warnings, save/restore progress, empty pages, counts, clipped labels, nested selectors and hidden items.')
    print('PASS six hook files, menu callbacks, missing and duplicate anchors, repeat refusal, unchanged rejected trees, LF and CRLF.')

if __name__=='__main__':
    if len(sys.argv)>1:
        test({f:(Path(sys.argv[1])/f).read_bytes() for f in anchors})
    else:
        with zipfile.ZipFile(here.parent/'SLASHEM-Extended-master.zip') as z:
            test({f:z.read(next(n for n in z.namelist() if n.endswith('/'+f))) for f in anchors})
