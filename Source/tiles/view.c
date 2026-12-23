/* SLEX Tiled 1.6. Only the game thread looks at game data. Published
   map cells stay separate from the private text and input buffer. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <process.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "art.h"
#define SLEX_HELD_IMAGES
#include "classic.h"
#include "inlay.h"
extern void slex_trace(const char *);
#define W 79
#define H 21
#define CW 255
#define CH 255
#define GOLD RGB(240,194,110)
#define MINT RGB(127,212,190)
#define INK RGB(8,11,23)
typedef struct {int id,ch,hero;unsigned flags;} Cell;
static Cell cells[H][W],frame[H][W];
static SRWLOCK gate=SRWLOCK_INIT;
/* Everything shared with the game thread is protected by gate. The GUI
   never holds the lock across console I/O or while painting. */
static unsigned revision,map_generation,menu_depth;
#include <stddef.h>
#include "oracle.h"
static OracleState pending_oracle,oracle;
static size_t oracle_size(int count){
 return offsetof(OracleState,monsters)+(size_t)count*sizeof(OracleMonster);
}
void tile_oracle(const OracleState *s){
 size_t len;
 if(!s||s->count<0||s->count>ORACLE_MAX)return;
 len=oracle_size(s->count);
 AcquireSRWLockExclusive(&gate);
 if(memcmp(&pending_oracle,s,len)){
  memcpy(&pending_oracle,s,len);
  revision++;
 }
 ReleaseSRWLockExclusive(&gate);
}
static void reset_orbit(void);
static void reset_sight(void);
static void reset_impacts(void);
static int menus;
static int inlays[W*H];
void tile_ground(const int *next){
 AcquireSRWLockExclusive(&gate);
 if(memcmp(next,inlays,sizeof inlays)){
  memcpy(inlays,next,sizeof inlays);revision++;
 }
 ReleaseSRWLockExclusive(&gate);
}
#include "panels.h"
/* A new selector can run inside another one. Keep each snapshot, including
   its own page and scroll state. No pointers into game storage survive. */
enum { ITEMS_CARRIED=1, ITEMS_PICKUP=2, MENU_PAGE=3, TEXT_PAGE=4, SHEET_MAX=32 };
static Panels live,shown,sheets[SHEET_MAX];
static unsigned sheet_count,sheet_stamp,display_depth;
static int guide,world;
/* Keys consumed by the card must stay consumed through auto-repeat.
   A fresh down event clears the latch even after a lost key-up. */
static BYTE consumed_key[256];
extern void tile_close_request(HWND);
static int scroll,limit,console_scroll=-1,wheel_rest,fit_step=1;
static CHAR_INFO maptext[H][W],status[4][CW];
void tile_letter(int x,int y,int c){
 AcquireSRWLockExclusive(&gate);note(&live,x,y,c);revision++;ReleaseSRWLockExclusive(&gate);
}
void tile_joined(const char *text){
 AcquireSRWLockExclusive(&gate);joined(&live,text);revision++;ReleaseSRWLockExclusive(&gate);
}
void tile_page(char **lines,int n,const char *prompt){
 AcquireSRWLockExclusive(&gate);pagecopy(&live,lines,n,prompt);revision++;ReleaseSRWLockExclusive(&gate);
}
void tile_page_icons(int *ids,int n){
 int k;
 AcquireSRWLockExclusive(&gate);
 for(k=0;ids && k<n && k<live.lines;k++)
  live.icons[k]=ids[k]>0 && ids[k]<(int)(sizeof artwork/sizeof artwork[0])?ids[k]:0;
 revision++;
 ReleaseSRWLockExclusive(&gate);
}
static void tile_selector(int kind,char **lines,int *ids,int n,const char *prompt,int page){
 AcquireSRWLockExclusive(&gate);
 if(!lines && !n){
  if(sheet_count)sheet_count--;
 }else{
  int push=n<0||!sheet_count||(sheet_count<=SHEET_MAX&&sheets[sheet_count-1].inventory!=kind);
  if(push)sheet_count++;
  if(sheet_count<=SHEET_MAX){
   Panels *p=&sheets[sheet_count-1];
   int changed=push||page!=p->page;
   inventorycopy(p,lines,ids,n,prompt,page,(int)(sizeof artwork/sizeof artwork[0]));
   p->inventory=kind;
   if(changed)p->serial=++sheet_stamp;
  }
 }
 revision++;
 ReleaseSRWLockExclusive(&gate);
}
void tile_sheet(int kind,char **lines,int *ids,int n,const char *prompt,int page){
 tile_selector(kind,lines,ids,n,prompt,page);
}
void tile_inventory(char **lines,int *ids,int n,const char *prompt,int page){
 tile_selector(ITEMS_CARRIED,lines,ids,n,prompt,page);
}
void tile_pickup(char **lines,int *ids,int n,const char *prompt,int page){
 tile_selector(ITEMS_PICKUP,lines,ids,n,prompt,page);
}
static int cols,rows,nc,nr,zoom=2,full,ox,oy,px=39,py=10;
static HANDLE out,in;
static CHAR_INFO screen[CH*CW],temp[CH*CW];
static COORD cur;
static WINDOWPLACEMENT placement={sizeof(WINDOWPLACEMENT)};
static BITMAPINFO bmi,gear_bitmap;
static DWORD pix[sizeof artwork/sizeof artwork[0]][256];
static const DWORD pal[]={0x000000,0x00b6ff,0xff6c00,0xff0000,0x0000ff,0x009100,0x6cff00,0xffff00,0xff00ff,0x914700,0xb64700,0xffb691,0x476c6c,0xffffff,0xdadab6,0x6c91b6,0x999999,0x494955,0x542078,0x9850ee,0xfc79ae,0x007674,0x35ebca,0xe7ab28,0x941b34,0xbaf5ff};
static const COLORREF ansi[]={RGB(0,0,0),RGB(82,117,221),RGB(38,170,91),RGB(31,173,173),RGB(212,65,61),RGB(175,91,190),RGB(200,151,66),RGB(204,211,213),RGB(122,137,148),RGB(112,151,255),RGB(81,235,133),RGB(105,238,249),RGB(255,100,88),RGB(243,123,255),RGB(255,221,89),RGB(255,255,255)};
#include "rescue.h"
#include "held.h"
typedef struct {int weapon,shield,base,both;} HeldPair;
static HeldPair pending_gear,frame_gear;
void tile_equipment(int w,int s,int base,int both){
 int count=(int)(sizeof artwork/sizeof artwork[0]);
 if(w<0||w>=count)w=0;
 if(s<0||s>=count)s=0;
 if(base<0||base>=count)base=0;
 AcquireSRWLockExclusive(&gate);
 if(pending_gear.weapon!=w||pending_gear.shield!=s||pending_gear.base!=base||pending_gear.both!=both){
  pending_gear=(HeldPair){w,s,base,both};revision++;
 }
 ReleaseSRWLockExclusive(&gate);
}
static const DWORD *equipped(void){
 static DWORD result[1024];
 static HeldPair cache={-1,-1,-1,-1};
 int w=frame_gear.weapon,s=frame_gear.shield,b=frame_gear.base;
 if(cache.weapon!=w||cache.shield!=s||cache.base!=b||cache.both!=frame_gear.both){
  char layer[1024];int i;
  int kind=heroGrip[w]?heroGrip[w]:heroGrip[b];
  if(!kind)kind=GRIP_TOOL;
  if(frame_gear.both && !s)kind|=GRIP_TWO;
  compose(layer,artwork[HERO_TILE],w?SLEX_HELD(w):NULL,w?kind:0,
          s?SLEX_HELD(s):NULL,s?(heroGrip[s]==GRIP_BUCKLER?GRIP_BUCKLER:GRIP_SHIELD):0);
  for(i=0;i<1024;i++)result[i]=pal[layer[i]-'A'];
  cache=frame_gear;
 }
 return result;
}

void tile_cell(int x,int y,int ch,int id,int hero,unsigned flags){
 if((unsigned)x>=W||(unsigned)y>=H)return;
 AcquireSRWLockExclusive(&gate);
 cells[y][x]=(Cell){id,ch&255,hero,flags};revision++;
 ReleaseSRWLockExclusive(&gate);
}
void tile_reset(void){
 AcquireSRWLockExclusive(&gate);
 memset(&pending_oracle,0,offsetof(OracleState,monsters));memset(cells,0,sizeof cells);map_generation++;revision++;
 ReleaseSRWLockExclusive(&gate);
}
void tile_menu(int delta){
 AcquireSRWLockExclusive(&gate);
 if(delta>0)menu_depth++;
 else if(delta<0&&menu_depth)menu_depth--;
 revision++;
 ReleaseSRWLockExclusive(&gate);
}
static int clamp(int a,int lo,int hi){return max(lo,min(a,hi));}
static void fill(HDC dc,int x,int y,int w,int h,COLORREF col){
 RECT r={x,y,x+w,y+h};SetDCBrushColor(dc,col);FillRect(dc,&r,GetStockObject(DC_BRUSH));
}
static void edge(HDC dc,int x,int y,int n,COLORREF col){
 RECT r={x,y,x+n,y+n};SetDCBrushColor(dc,col);FrameRect(dc,&r,GetStockObject(DC_BRUSH));
}
static HFONT font(int w,int h){return CreateFontW(-h,w,0,0,FW_NORMAL,0,0,0,DEFAULT_CHARSET,0,0,CLEARTYPE_QUALITY,FIXED_PITCH,L"Consolas");}
static void label(HDC dc,int x,int y,COLORREF col,const char *s){SetTextColor(dc,col);TextOutA(dc,x,y,s,(int)strlen(s));}
/* The console port writes bytes using the current output code page.
   Matching every high byte against every Unicode character can leave a
   previous tile visible over text or an updated map cell. */
static WCHAR display_char[256];
static UINT console_cp;
static void set_codepage(UINT cp){
 int i;
 if(cp==console_cp&&display_char[1])return;
 console_cp=cp;
 for(i=0;i<256;i++){
  char c=(char)i;
  if(i<128||!MultiByteToWideChar(cp,0,&c,1,&display_char[i],1))
   display_char[i]=(WCHAR)i;
 }
}
static int sample(void){
 static unsigned prev,generation,saved_serial[SHEET_MAX+1];
 static int saved_scroll[SHEET_MAX+1];
 unsigned depth;
 const Panels *next;
 unsigned stamp;
 int changed,row,x,y,has_hero=0;
 CONSOLE_SCREEN_BUFFER_INFO b;COORD size,zero={0,0};SMALL_RECT area;
 AcquireSRWLockShared(&gate);stamp=revision;ReleaseSRWLockShared(&gate);
 if(!GetConsoleScreenBufferInfo(out,&b))return 0;
 size.X=min(cols,b.dwSize.X);size.Y=min(rows,b.dwSize.Y);
 if(size.X<1||size.Y<1)return 0;
 for(row=0;row<size.Y;row+=16){
  COORD chunk={size.X,min(16,size.Y-row)};
  area=(SMALL_RECT){0,row,size.X-1,row+chunk.Y-1};
  /* A resize can produce a successful but partial read. Never combine
     leftover characters in temp with the current console page. */
  if(!ReadConsoleOutputW(out,temp+row*size.X,chunk,zero,&area)||
     area.Left!=0||area.Top!=row||area.Right!=chunk.X-1||
     area.Bottom!=row+chunk.Y-1)return 0;
 }
 changed=nc!=size.X||nr!=size.Y||cur.X!=b.dwCursorPosition.X||
         cur.Y!=b.dwCursorPosition.Y||memcmp(temp,screen,size.X*size.Y*sizeof(CHAR_INFO));
 if(!changed&&prev==stamp)return 0;
 AcquireSRWLockShared(&gate);
 if(stamp!=revision){ReleaseSRWLockShared(&gate);return 0;}
 if(generation!=map_generation){
  generation=map_generation;reset_orbit();reset_sight();reset_impacts();px=W/2;py=H/2;
  memset(maptext,0,sizeof maptext);memset(status,0,sizeof status);
 }
 memcpy(&oracle,&pending_oracle,oracle_size(pending_oracle.count));
 memcpy(frame,cells,sizeof frame);frame_gear=pending_gear;
 for(y=0;y<H;y++)for(x=0;x<W;x++){
  Cell *dest=&frame[y][x];
  /* Check the published base terrain before adding a room-floor pattern. */
  OracleLight *lit=&oracle.light[y][x];
  int old=oracle.remembered_item[y][x];
  int *sight=&oracle.terrain_sight[y][x];
  if(dest->hero)has_hero=1;
  if(old>0){
   /* Only substitute the covered floor in this sampled frame. Discard
      stale flags and the item's fallback character along with its art. */
   if(oracle.valid&&!dest->hero&&old==dest->id)
    *dest=(Cell){lit->kind==FX_FLOOR?lit->tile:0,' ',0,0};
   else {lit->kind=FX_NONE;*sight=0;}
  }
  if(lit->tile!=dest->id||dest->hero)lit->kind=FX_NONE;
  if(dest->hero||dest->id<=0||(*sight!=dest->id&&*sight!=-dest->id))*sight=0;
  dest->id=apply_inlay(dest->id,inlays[y*W+x]);
  if(*sight)*sight=dest->id<=0?0:(*sight<0?-dest->id:dest->id);
  if(lit->kind==FX_FLOOR)lit->tile=dest->id;
 }
 /* Only change the sampled copy. Walking off an item need not trigger
    another tty write. A newer native hero or changed tile wins. */
 x=oracle.cover_x;y=oracle.cover_y;
 if(!has_hero&&oracle.valid&&oracle.cover_tile>0&&(unsigned)x<W&&(unsigned)y<H&&
    cells[y][x].id==oracle.cover_tile&&!oracle.remembered_item[y][x])
  frame[y][x]=(Cell){HERO_TILE,'@',1,0};
 depth=min(sheet_count,SHEET_MAX);
 next=depth?&sheets[depth-1]:&live;
 if(depth!=display_depth||shown.inventory!=next->inventory||shown.serial!=next->serial||
    (!next->open&&strcmp(shown.top,next->top))){
  saved_scroll[display_depth]=scroll;saved_serial[display_depth]=shown.serial;
  scroll=next->open&&saved_serial[depth]==next->serial?saved_scroll[depth]:0;
  limit=0;wheel_rest=0;
 }
 if(changed || display_depth!=depth)console_scroll=-1;
 display_depth=depth;menus=menu_depth>0;shown=*next;
 ReleaseSRWLockShared(&gate);
 nc=size.X;nr=size.Y;cur=b.dwCursorPosition;prev=stamp;
 memcpy(screen,temp,nc*nr*sizeof(CHAR_INFO));
 set_codepage(GetConsoleOutputCP());
 if(!menus&&!shown.open){
  for(y=shown.last;y<H && y+1<nr;y++)for(x=0;x<W && x<nc;x++){
   CHAR_INFO v=screen[(y+1)*nc+x];
   if(v.Char.UnicodeChar==display_char[frame[y][x].ch])maptext[y][x]=v;
   else maptext[y][x].Attributes=0;
  }
  for(y=0;y<4 && y+22<nr;y++)if(y+22>shown.last)
   memcpy(status[y],screen+(22+y)*nc,nc*sizeof(CHAR_INFO));
 }
 return 1;
}
static void textrow(HDC dc,int row,int x,int y,int cw,int rh,int len,int cursor){
 int i;
 if(row<0||row>=nr)return;
 for(i=0;i<min(len,nc);i++){
 CHAR_INFO a=(!cursor && row>=22 && row<26)?status[row-22][i]:screen[row*nc+i];int bg=(a.Attributes>>4)&15,fg=a.Attributes&15;
 if(bg)fill(dc,x+i*cw,y,cw,rh,ansi[bg]);
 if(a.Char.UnicodeChar>32){SetTextColor(dc,ansi[fg]);TextOutW(dc,x+i*cw,y,&a.Char.UnicodeChar,1);}
 if(cursor&&cur.X==i&&cur.Y==row)fill(dc,x+i*cw,y+rh-2,cw,2,GOLD);
 }
}
static const DWORD *shaded(Cell a){
 static const int tint[16]={0,3,5,10,4,8,15,12,12,2,6,7,1,8,1,13};
 static DWORD buf[256];int t=(int)(a.flags>>16),k;
 if(t<1||t>16||t==8||t==9||t==16)return pix[a.id];
 for(k=0;k<256;k++){
  char c=artwork[a.id][k];
  buf[k]=(c=='P'||c=='O'||(t==14&&c=='N'))?pal[tint[t-1]]:pix[a.id][k];
  if(t==1&&c=='O')buf[k]=pal[12];
 }
 return buf;
}
/* Force fixed advances, even when Windows substitutes a different font.
   Use the same byte-to-Unicode table as the visible TTY glyphs. */
static void runtext(HDC dc,int x,int y,const char *s,Span part,COLORREF color,int step){
 WCHAR chars[256];int dx[256],i;
 if(part.len<=0||part.len>256)return;
 for(i=0;i<part.len;i++){
  chars[i]=display_char[(unsigned char)s[part.pos+i]];dx[i]=step;
 }
 SetTextColor(dc,color);
 ExtTextOutW(dc,x,y,0,NULL,chars,part.len,dx);
}
#include "arcana.h"
#include "radiance.h"
#include "impact.h"
static void controls_card(HDC dc,int w,int h){
 static const char *keys[]={"Arrows / keypad","i    ,    :","?    #    O","Shift + S","Esc / Space","Wheel","F3 / F4 / F5","F6","Ctrl Shift arrows","F11","F2 / Esc","Click"};
 const char *action[]={"Move. Keypad corners move diagonally.","Inventory, pick up, look here","Help, extended commands, options","Save at a normal turn","Cancel or continue a page","Scroll long text or zoom the map","Smaller, larger or fit and recenter",quiet_motion?"Lighting (still / off)":"Lighting (animated / still / off)","Pan the map","Toggle fullscreen","Return from this card","Inspect HUD, creature row or map tile"};
 int row,x=(w-606)/2,y=(h-362)/2;
 fill(dc,x-2,y-2,610,366,RGB(133,108,168));
 veil(dc,x,y,606,362,RGB(32,29,60),NIGHT);corners(dc,x,y,606,362,14,MOON);
 label(dc,x+24,y+21,GOLD,"S L E X   /   CONTROLS");
 fill(dc,x+24,y+54,558,1,RGB(53,84,86));
 for(row=0;row<(int)(sizeof keys/sizeof *keys);row++){
  label(dc,x+24,y+63+row*24,MINT,keys[row]);
  label(dc,x+202,y+63+row*24,RGB(228,235,229),action[row]);
 }
}
static void paint(HWND win,HDC target){
 static Span messages[TEXTCAP],items[PILECAP];
 int hero_visible=0,panel=shown.open,mapw,offset=0,pane=0,focus=-1,hud=0,rail=0;
 RECT r;int w,h,x,y,i,j,n,sx,sy,mw,mh,tw,th,welcome,count=0,tail=25,used=80,top=39,bottom=31;
 HDC dc;HBITMAP bmp,oldbmp;HFONT bar,base,body;char caption[176];
 limit=0;
 if(!GetClientRect(win,&r)||r.right<=0||r.bottom<=0)return;
 /* A snapped window or small monitor can bypass the tracking minimum.
    Scale a complete backing surface instead of drawing outside the client. */
 w=max(704,r.right);h=max(461,r.bottom);
 dc=CreateCompatibleDC(target);if(!dc)return;
 bmp=CreateCompatibleBitmap(target,w,h);
 if(!bmp){DeleteDC(dc);return;}
 oldbmp=SelectObject(dc,bmp);
 if(!oldbmp){DeleteObject(bmp);DeleteDC(dc);return;}
 skytime=quiet_motion?0:moon_time();
 sight_fading=impact_active=0;
 best_width=best_count=hud_w=0;
 fill(dc,0,0,w,h,INK);night_sky(dc,w,h);SetBkMode(dc,TRANSPARENT);SetStretchBltMode(dc,COLORONCOLOR);
 bar=font(0,16);base=SelectObject(dc,bar);
 for(j=0;j<H;j++)for(i=0;i<W;i++){
  Cell a=frame[j][i];if(a.id>0||a.ch>32)count++;
  if(a.hero){px=i;py=j;hero_visible=1;}
 }
 /* Once a dungeon exists, an empty transition, a stray cursor or a
    text window can never select a terminal view of the playing field. */
 if(count)world=1;
 welcome=!world&&!panel;
 for(j=0;j<nr;j++)for(i=0;i<nc;i++)if(screen[j*nc+i].Char.UnicodeChar>32){
  used=max(used,i+1);tail=max(tail,j+1);
 }
 crown(dc,w);
 astral_font(dc,16,0,90,38,21,2,MOON,"S L E X",0);
 label(dc,106,10,MINT,"TILED  1.6");
 if(oracle.valid&&world){
  snprintf(caption,sizeof caption,"DEPTH  %d",oracle.depth);
  astral_font(dc,207,0,93,38,13,1,AMETHYST,caption,0);
 }
 if(!nr)label(dc,20,66,GOLD,"Preparing the dungeon...");
 else if(welcome){
  int available,first;
  label(dc,w-190,10,MINT,"ADVENTURER");
  if(cur.Y>=0&&cur.Y<nr)tail=max(tail,cur.Y+1);
  if(cur.X>=0&&cur.X<nc)used=max(used,cur.X+1);
  tail=min(tail,nr);th=clamp((h-top-bottom-10)/tail,10,24);
  tw=clamp(min((w-14)/used,th/2),1,13);
  available=min(tail,(h-top-bottom-10)/th);
  limit=tail-available;
  if(console_scroll<0)console_scroll=cur.Y-available+1;
  first=console_scroll=clamp(console_scroll,0,limit);
  if(limit){
   snprintf(caption,sizeof caption,"Wheel: rows %d-%d / %d",first+1,first+available,tail);
   fill(dc,w-202,2,197,34,DUSK);astral_font(dc,w-202,0,188,38,13,1,GOLD,caption,2);
  }
  fill(dc,max(0,(w-used*tw)/2-14),top,used*tw+28,h-top-bottom,RGB(15,19,36));
  body=font(tw,min(th-1,tw*2));SelectObject(dc,body);
  for(j=0;j<available;j++)textrow(dc,first+j,(w-used*tw)/2,top+5+j*th,tw,th,used,1);
  SelectObject(dc,bar);DeleteObject(body);
 }else{
  int lines=min(4,max(3,tail-22)),start,end,statusw=w;
  int msgw=clamp((w-28)/95,7,11),msgheight=msgw*2+2;
  int msgcount=wrap(shown.top,min(95,(w-28)/msgw),messages,TEXTCAP);
  int visible,useBuffer=msgcount>0;
  console_scroll=-1;
  /* Keep the console's colors and cursor when it contains the whole line. */
  if(msgcount==1&&!shown.last&&shown.used<min(79,nc)){
   for(i=0;i<shown.used;i++)if(display_char[(unsigned char)shown.top[i]]!=screen[i].Char.UnicodeChar)break;
   if(i==shown.used)useBuffer=0;
  }
  hud=oracle.valid&&world?(h<570?82:96):0;
  if(hud&&!panel)rail=clamp(w/5,186,300);
  if(panel){
   int panel_bottom=bottom,pw,ph,amount,available,row=0;
   Span prompt[256];
   int prompt_rows=0,prompt_space;
   pane=min(w*3/5,max(375,min(660,w*2/5)));
   if(shown.inventory>=MENU_PAGE)pane=min(w*3/5,max(410,min(850,w/2)));
   if(!world)pane=min(w-24,924);
   /* Keep 80 columns readable beside a panel. In a narrow window
      place the status below both surfaces instead of shrinking the font. */
   if(hud){
    panel_bottom+=hud;
    /* Keep the roster beside the inventory whenever there is still
       room for a usable dungeon viewport. */
    if(w-pane>=580)rail=clamp(w/5,186,300);
   }
   else if(world){
    if(w-pane>=584)statusw=w-pane;
    else panel_bottom+=12+lines*clamp(min((w-24)*2/80,(h-115)/(lines+6)),10,22);
   }
   offset=world?w-pane-rail:(w-pane)/2;
   pw=clamp((pane-32)/52,7,10);ph=pw*2+2;
   amount=wrap(shown.items,(pane-56)/pw,items,PILECAP);
   if(shown.inventory)prompt_rows=wrap(shown.prompt,(pane-30)/pw,prompt,256);
   prompt_rows=min(prompt_rows,max(1,(h-top-panel_bottom-88)/ph));
   prompt_space=(max(1,prompt_rows)+(shown.inventory==ITEMS_PICKUP))*ph+22;
   available=max(1,(h-top-panel_bottom-44-prompt_space)/ph);
   limit=max(0,amount-available);scroll=clamp(scroll,0,limit);
   fill(dc,offset,top,pane,h-top-panel_bottom,RGB(18,22,43));
   fill(dc,offset,top,1,h-top-panel_bottom,RGB(85,85,130));
   veil(dc,offset+1,top,pane-2,35,RGB(36,35,65),DUSK);
   fill(dc,offset+10,top+35,pane-20,1,AURORA);
   if(!limit)wing(dc,offset+pane-50,top+17,24,AMETHYST);
   label(dc,offset+15,top+11,GOLD,shown.inventory==TEXT_PAGE?"JOURNAL":shown.inventory==MENU_PAGE?"MENU":shown.inventory==ITEMS_PICKUP?"PICK UP":shown.inventory?"INVENTORY":"GROUND");
   if(limit){
    char range[64];
    snprintf(range,sizeof range,"Wheel: %d-%d / %d",scroll+1,scroll+available,amount);
    label(dc,offset+120,top+11,MINT,range);
   }
   body=font(pw,ph-2);SelectObject(dc,body);
   for(j=0;j<available&&j+scroll<amount;j++){
    int yy=top+41+j*ph,pos=items[j+scroll].pos;
    int id,at;
    COLORREF ink=RGB(235,240,234);
    while(row+1<shown.lines&&shown.linepos[row+1]<=pos)row++;
    at=shown.linepos[row];id=shown.icons[row];
    if(shown.inventory&&shown.inventory!=TEXT_PAGE){
     const char *s=shown.items+at;
     if(*s&&*s!='\n'&&s[1]==' '&&(s[2]=='+'||s[2]=='#')){
      fill(dc,offset+6,yy-1,pane-12,ph,RGB(34,65,77));
      ink=MINT;
     }else if(!id&&!(*s&&*s!='\n'&&s[1]==' '&&s[2]=='-'))ink=GOLD;
    }
    if(at==pos&&id>0&&id<(int)(sizeof pix/sizeof pix[0]))
     StretchDIBits(dc,offset+14,yy,16,16,0,0,16,16,pix[id],&bmi,DIB_RGB_COLORS,SRCCOPY);
    runtext(dc,offset+38,yy,shown.items,items[j+scroll],ink,pw);
   }
   if(shown.inventory){
    fill(dc,offset+14,h-panel_bottom-prompt_space,pane-28,1,RGB(85,85,130));
    for(j=0;j<prompt_rows;j++)
     runtext(dc,offset+15,h-panel_bottom-prompt_space+10+j*ph,shown.prompt,prompt[j],GOLD,pw);
    if(shown.inventory==ITEMS_PICKUP)
     label(dc,offset+15,h-panel_bottom-11-ph,MINT,"Enter take   Esc cancel");
   }
   SelectObject(dc,bar);DeleteObject(body);
   if(!shown.inventory)label(dc,offset+15,h-panel_bottom-31,GOLD,shown.prompt);
  }
  if(panel&&!world)goto footer;
  mapw=w-pane-rail;
  th=clamp(min((statusw-24)*2/80,(h-115)/(lines+6)),10,22);
  tw=max(1,min((statusw-24)/80,th/2));
  end=h-bottom-(hud?hud:12+lines*th);
  start=top+36;
  if(panel)start=top+4;
  else if(useBuffer){
   /* Retain space for the largest manual zoom even on a full page. */
   visible=min(msgcount,max(1,(end-top-14-(rail?128:100))/msgheight));
   limit=max(0,msgcount-visible);scroll=clamp(scroll,0,limit);
   start=top+14+visible*msgheight;
   if(limit){
    char hint[96];snprintf(hint,sizeof hint,"%d-%d / %d",scroll+1,scroll+visible,msgcount);
    label(dc,w-130,10,GOLD,hint);
   }
   body=font(msgw,msgheight-2);SelectObject(dc,body);
   for(j=0;j<visible;j++)runtext(dc,14,top+6+j*msgheight,shown.top,messages[scroll+j],RGB(230,237,237),msgw);
   SelectObject(dc,bar);DeleteObject(body);
  }else{
   int step=clamp((w-28)/used,2,11);
   body=font(step,min(22,step*2));SelectObject(dc,body);
   textrow(dc,0,14,top+7,step,22,used,1);
   SelectObject(dc,bar);DeleteObject(body);
  }
  if(hud){
   hud_y=end;hud_w=w;hud_h=hud;
   vitals(dc,w,end,hud);
  }else{
  body=font(tw,min(th-1,tw*2));SelectObject(dc,body);
  for(j=0;j<lines;j++)textrow(dc,j+22,12,end+7+th*j,tw,th,80,0);
  SelectObject(dc,bar);DeleteObject(body);
  fill(dc,12,end,statusw-24,1,RGB(48,70,75));
  }
  /* Fit after reserving space for status, messages and ground items.
     F5 can shrink below native size on a narrow display. */
  n=clamp(min((mapw-12)/W,(end-start-4)/H),1,96);
  fit_step=n/16;
  if(zoom)n=16*zoom;
  else if(fit_step)n=16*fit_step;
  snprintf(caption,sizeof caption,"%d x %d    %s",n,n,zoom?"MANUAL":"AUTO");
  if(!limit)label(dc,w-184,10,HAZE,caption);
  mw=clamp((mapw-12)/n,1,W);mh=clamp((end-start-4)/n,1,H);
  sx=clamp(px+ox-mw/2,0,W-mw);sy=clamp(py+oy-mh/2,0,H-mh);
  /* Keep a distant look/target cursor visible at manual zoom. Only
     move the axes that need it. Explicit panning takes priority. */
  if(hero_visible && !menus && !panel && !ox && !oy &&
     cur.X>=0 && cur.X<W && cur.Y>shown.last && cur.Y<=H){
   sx=clamp(sx,cur.X-mw+1,cur.X);
   sy=clamp(sy,cur.Y-mh,cur.Y-1);
  }
  if(rail){
   lens_x=(mapw-mw*n)/2;lens_y=start+(end-start-mh*n)/2;
   lens_n=n;lens_sx=sx;lens_sy=sy;lens_mw=mw;lens_mh=mh;
   best_x=w-rail+2;best_width=rail-10;
   focus=match_view(sx,sy,mw,mh);
   linebox(dc,5,start,mapw-10,end-start-2,AURORA);
   corners(dc,5,start,mapw-10,end-start-2,11,MOON);
  }else {selected_uid=0;if(!hud)hero_open=0;}
  body=font(0,max(n-2,1));SelectObject(dc,body);
  prepare_light(n,skytime);
  prepare_impacts(skytime);
  for(j=sy;j<sy+mh;j++)for(i=sx;i<sx+mw;i++){
   Cell a=frame[j][i];int covered=menus||panel||j<shown.last;
   int bg=oracle.remembered_item[j][i]?0:(maptext[j][i].Attributes>>4)&15;
   x=(mapw-mw*n)/2+(i-sx)*n;y=start+(end-start-mh*n)/2+(j-sy)*n;
   if(a.id>0&&a.id<(int)(sizeof pix/sizeof pix[0])){
    if(a.hero&&a.id==HERO_TILE&&(frame_gear.weapon||frame_gear.shield)){
     StretchDIBits(dc,x,y,n,n,0,0,32,32,lit_equipment(i,j,equipped()),&gear_bitmap,DIB_RGB_COLORS,SRCCOPY);
    }else StretchDIBits(dc,x,y,n,n,0,0,16,16,lit_tile(i,j,shaded(a)),&bmi,DIB_RGB_COLORS,SRCCOPY);
   }else if(a.ch>32){
    const DWORD *fallback_pixels=rescue_icon((unsigned)a.ch,a.flags>>16);
    StretchDIBits(dc,x,y,n,n,0,0,16,16,fallback_pixels,&bmi,DIB_RGB_COLORS,SRCCOPY);
   }else{
    if(!covered&&cur.X==i&&cur.Y==j+1&&n>2)edge(dc,x+1,y+1,n-2,MINT);
    continue;
   }
   if(impact_active)draw_impacts(dc,i,j,x,y,n);
   if(a.hero){
    edge(dc,x,y,n,GOLD);
    if(n>=16)corners(dc,x,y,n,n,min(10,n/3),blend_star(MOON,PEARL,abs((int)((skytime/5)%510)-255)));
   }
   else if(bg)edge(dc,x,y,n,ansi[bg]);
   else if(a.flags&8)edge(dc,x,y,n,MINT);
   if(!covered&&cur.X==i&&cur.Y==j+1&&!a.hero&&n>2)edge(dc,x+1,y+1,n-2,RGB(255,255,255));
  }
  SelectObject(dc,bar);DeleteObject(body);
  if(rail)compendium(dc,w,start,end-2,focus);
  if(hud&&(focus>=0||hero_open))creature_card(dc,top+6,end-6,focus,w-rail);
 }
footer:
 fill(dc,0,h-bottom,w,bottom,RGB(13,17,34));
 fill(dc,0,h-bottom,w,1,AURORA);
 if(guide)strcpy(caption,"F2 or Esc    Return to game");
 else snprintf(caption,sizeof caption,w<950?
  "F2 Help   F3/F4 Zoom   F5 Fit   F6 Lighting (%s)   F11 Fullscreen   Click to inspect":
  "F2 Controls    F3/F4 Zoom    F5 Fit    F6 Lighting (%s)    F11 Fullscreen    Ctrl Shift Arrows Pan    Wheel Scroll    Click to inspect",
  light_setting()==LIGHT_OFF?"off":light_setting()==LIGHT_STILL?"still":"animated");
 astral_font(dc,10,h-bottom,w-20,bottom,w<920?12:14,1,HAZE,caption,1);
 if(guide)controls_card(dc,w,h);
 SelectObject(dc,base);DeleteObject(bar);
 if(w==r.right&&h==r.bottom)BitBlt(target,0,0,w,h,dc,0,0,SRCCOPY);
 else StretchBlt(target,0,0,r.right,r.bottom,dc,0,0,w,h,SRCCOPY);
 SelectObject(dc,oldbmp);DeleteObject(bmp);DeleteDC(dc);
}
static void fullscreen(HWND win){
 MONITORINFO mi={sizeof mi};
 if(!full){
 if(!GetWindowPlacement(win,&placement)||!GetMonitorInfo(MonitorFromWindow(win,MONITOR_DEFAULTTONEAREST),&mi))return;
 SetWindowLongPtr(win,GWL_STYLE,WS_POPUP|WS_VISIBLE);
 SetWindowPos(win,HWND_TOP,mi.rcMonitor.left,mi.rcMonitor.top,mi.rcMonitor.right-mi.rcMonitor.left,mi.rcMonitor.bottom-mi.rcMonitor.top,SWP_FRAMECHANGED);
 }else{
 SetWindowLongPtr(win,GWL_STYLE,WS_OVERLAPPEDWINDOW|WS_VISIBLE);
 SetWindowPlacement(win,&placement);SetWindowPos(win,NULL,0,0,0,0,SWP_NOSIZE|SWP_NOMOVE|SWP_NOZORDER|SWP_FRAMECHANGED);
 }full=!full;
}
#include "keyrelay.h"
static void adjust_zoom(int delta){
 int start=zoom?zoom:fit_step;
 if(!start&&delta<0)return;
 zoom=clamp(start+delta,1,6);
}
#ifdef _WIN32
static POINT ui_point(HWND win,LPARAM lp,int wheel){
 RECT r={0};POINT pt={(short)LOWORD(lp),(short)HIWORD(lp)};
 if(wheel)ScreenToClient(win,&pt);
 if(GetClientRect(win,&r)&&r.right>0&&r.bottom>0){
  pt.x=MulDiv(pt.x,max(704,r.right),r.right);
  pt.y=MulDiv(pt.y,max(461,r.bottom),r.bottom);
 }
 return pt;
}
static void motion_preference(void){
 BOOL animations=TRUE;
 quiet_motion=SystemParametersInfoW(SPI_GETCLIENTAREAANIMATION,0,&animations,0)&&!animations;
}
#endif
static LRESULT CALLBACK proc(HWND win,UINT msg,WPARAM wp,LPARAM lp){
 switch(msg){
 case WM_ERASEBKGND:return 1;
 case WM_SIZE:InvalidateRect(win,NULL,FALSE);return 0;
#ifdef _WIN32
 case WM_CREATE:case WM_SETTINGCHANGE:motion_preference();InvalidateRect(win,NULL,FALSE);break;
 case WM_LBUTTONDOWN:{
  POINT pt=ui_point(win,lp,0);
  astral_click(pt.x,pt.y);InvalidateRect(win,NULL,FALSE);return 0;
 }
 case WM_MOUSELEAVE:best_hover=-1;InvalidateRect(win,NULL,FALSE);return 0;
 case WM_MOUSEMOVE:{
  POINT pt=ui_point(win,lp,0);
  int next=(guide||on_card(pt.x,pt.y))?-1:row_target(pt.x,pt.y);
  if(next!=best_hover){
   TRACKMOUSEEVENT tr={sizeof tr,TME_LEAVE,win,0};
   TrackMouseEvent(&tr);best_hover=next;InvalidateRect(win,NULL,FALSE);
  }
  if(!guide&&(next>=0||on_card(pt.x,pt.y)||hero_target(pt.x,pt.y)))
   SetCursor(LoadCursorW(NULL,MAKEINTRESOURCEW(32649)));
  return 0;
 }
#endif
 case WM_TIMER:
 if(!IsIconic(win)){
  int redraw=sample();
#ifdef _WIN32
  static DWORD last;
  DWORD now=GetTickCount();
  if(!quiet_motion&&(sight_fading||impact_active||
     (GetForegroundWindow()==win&&now-last>=(light_active&&light_setting()==LIGHT_FULL?50u:100u)))){
   redraw=1;last=now;
  }
#endif
  if(redraw)InvalidateRect(win,NULL,FALSE);
 }
 return 0;
 case WM_PAINT:{PAINTSTRUCT ps;HDC dc=BeginPaint(win,&ps);if(dc)paint(win,dc);EndPaint(win,&ps);return 0;}
 case WM_GETMINMAXINFO:((MINMAXINFO*)lp)->ptMinTrackSize=(POINT){720,500};return 0;
 case WM_KILLFOCUS:wheel_rest=0;break;
 case WM_MOUSEWHEEL:{
  int steps;
  if(guide)return 0;
  wheel_rest+=GET_WHEEL_DELTA_WPARAM(wp);
  steps=wheel_rest/WHEEL_DELTA;wheel_rest%=WHEEL_DELTA;
  if(!steps)return 0;
#ifdef _WIN32
  {
   POINT pt=ui_point(win,lp,1);
   if(astral_wheel(pt.x,pt.y,steps)){InvalidateRect(win,NULL,FALSE);return 0;}
  }
#endif
  if(limit){
   int *pos=console_scroll>=0?&console_scroll:&scroll;
   *pos=clamp(*pos-steps*3,0,limit);
  }else if(console_scroll<0&&!shown.open)adjust_zoom(steps);
  InvalidateRect(win,NULL,FALSE);return 0;
 }
 case WM_SYSKEYDOWN:case WM_KEYDOWN:
 if((wp==VK_F4||wp==32)&&(lp&(1L<<29)))return DefWindowProcW(win,msg,wp,lp);
 if(wp<256){
  if(!(lp&(1L<<30)))consumed_key[wp]=0;
  if(consumed_key[wp])return 0;
  if(guide && wp!=VK_F11)consumed_key[wp]=1;
 }
 if((wp==VK_F2||wp==VK_F6||wp==VK_F11)&&(lp&(1L<<30)))return 0;
 if(!guide&&(hero_open||selected_uid)&&wp==27){
  consumed_key[27]=1;hero_open=selected_uid=0;InvalidateRect(win,NULL,FALSE);return 0;
 }
 if(wp==VK_F2||(guide&&wp==27)){guide=!guide;best_hover=-1;wheel_rest=0;}
 else if(guide&&wp!=VK_F11)return 0;
 else if(wp==VK_F6)cycle_light();
 else if(wp==VK_F11)fullscreen(win);
 else if(wp==VK_F5){ox=oy=zoom=wheel_rest=0;}
 else if(wp==VK_F3||wp==VK_F4)adjust_zoom(wp==VK_F4?1:-1);
 else if((GetKeyState(VK_CONTROL)&GetKeyState(VK_SHIFT)&0x8000)&&(wp==0x21||wp==0x22)){
  int *pos=console_scroll>=0?&console_scroll:&scroll;
  consumed_key[wp]=1;
  *pos=clamp(*pos+(wp==0x21?-5:5),0,limit);
 }
 else if((GetKeyState(VK_CONTROL)&GetKeyState(VK_SHIFT)&0x8000)&&wp>=VK_LEFT&&wp<=VK_DOWN){consumed_key[wp]=1;ox=clamp(ox+4*((wp==VK_RIGHT)-(wp==VK_LEFT)),-W,W);oy=clamp(oy+3*((wp==VK_DOWN)-(wp==VK_UP)),-H,H);}
 else {
  if((hero_open||selected_uid)&&wp!=VK_CONTROL&&wp!=VK_SHIFT&&wp!=VK_MENU){
   hero_open=selected_uid=0;InvalidateRect(win,NULL,FALSE);
  }
  sendkey((UINT)wp,lp);return 0;
 }
 InvalidateRect(win,NULL,FALSE);return 0;
 case WM_CLOSE:tile_close_request(win);return 0;
 case WM_DESTROY:PostQuitMessage(0);return 0;
 }
 return DefWindowProcW(win,msg,wp,lp);
}
static void window_failure(const char *reason){
 slex_trace(reason);
 MessageBoxA(NULL,reason,"SLEX Tiled 1.6",MB_ICONERROR|MB_OK);
 ExitProcess(2);
}
static unsigned __stdcall run(void *unused){
 WNDCLASSW wc={0};MSG msg;HWND win;int i,j;
 for(i=1;i<(int)(sizeof artwork/sizeof artwork[0]);i++)for(j=0;j<256;j++)pix[i][j]=pal[artwork[i][j]-'A'];
 gear_bitmap.bmiHeader=(BITMAPINFOHEADER){sizeof(BITMAPINFOHEADER),32,-32,1,32,BI_RGB};
 bmi.bmiHeader=(BITMAPINFOHEADER){sizeof(BITMAPINFOHEADER),16,-16,1,32,BI_RGB};
 wc.lpfnWndProc=proc;wc.hInstance=GetModuleHandle(NULL);wc.hIcon=LoadIconW(wc.hInstance,MAKEINTRESOURCEW(101));wc.hCursor=LoadCursor(NULL,IDC_ARROW);wc.lpszClassName=L"SlexTiled10";
 if(!RegisterClassW(&wc)){window_failure("tile window registration failed");return 1;}
#ifdef SLEX_V50
 #define SLEX_WINDOW_TITLE L"SLEX Tiled 1.6   /   5.0 save compatibility"
#else
 #define SLEX_WINDOW_TITLE L"SLEX Tiled 1.6"
#endif
 win=CreateWindowW(wc.lpszClassName,SLEX_WINDOW_TITLE,WS_OVERLAPPEDWINDOW,CW_USEDEFAULT,CW_USEDEFAULT,1320,780,NULL,NULL,wc.hInstance,NULL);
 if(!win){window_failure("tile window creation failed");return 1;}
 if(!SetTimer(win,1,16,NULL)){window_failure("tile refresh timer unavailable");DestroyWindow(win);return 1;}
 sample();ShowWindow(win,SW_SHOWMAXIMIZED);slex_trace("tile window ready");
 while(GetMessageW(&msg,NULL,0,0)>0)DispatchMessageW(&msg);
 window_failure("The game window closed unexpectedly.");
 return 0;
}
void tile_start(int width,int height){
 uintptr_t t;
 cols=clamp(width,80,CW);rows=clamp(height,25,CH);
 in=GetStdHandle(STD_INPUT_HANDLE);out=GetStdHandle(STD_OUTPUT_HANDLE);
 SetProcessDPIAware();t=_beginthreadex(NULL,0,run,NULL,0,NULL);
 if(t)CloseHandle((HANDLE)t);else window_failure("tile thread unavailable");
}

