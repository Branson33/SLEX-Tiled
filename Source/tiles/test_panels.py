"""Exercise the renderer against recording Win32 stand-ins on a POSIX host.

python3 test_panels.py [--sanitize]
When tracing prevents LeakSanitizer startup, run with ASAN_OPTIONS=detect_leaks=0.
The harness compiles the production snapshot, drawing and message dispatch
code. The console/GUI APIs are mocks, so this does not test a real desktop.
"""
from pathlib import Path
import subprocess,sys,tempfile
here=Path(__file__).resolve().parent
v=(here/'view.c').read_text()
mock=r'''
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define min(a,b) ((a)<(b)?(a):(b))
#define max(a,b) ((a)>(b)?(a):(b))
#define ROOM_FLOOR_ID 24
#define HERO_TILE 25
static const int tileBlast[63]={[4]=30,[4*9+4]=31};
#define TILED_S_darkroom 25
#define TILED_S_corr 26
#define TILED_S_litcorr 27
static const int tileTerrain[28]={[TILED_S_darkroom]=27,[TILED_S_corr]=28,[TILED_S_litcorr]=29};
static const char artwork[32][257]={[1]="OPN",
 [24]={[119]='P',[134]='P',[135]='P'},[27]={[119]='M',[134]='M',[135]='M'},
 [28]={[0]='P',[16*6+10]='P',[255]='P'},
 [29]={[0]='P',[16*6+10]='O',[255]='P'}};
static const unsigned char heroGrip[32]={0};
#define SLEX_HELD(t) artwork[(t)]
#include "inlay.h"
typedef unsigned char BYTE;
typedef unsigned short WORD,WCHAR;
typedef unsigned int UINT,DWORD;
typedef int HDC,HWND,COLORREF,HFONT,HBITMAP,HANDLE,SRWLOCK,BITMAPINFO;
typedef intptr_t LPARAM,LRESULT;
typedef uintptr_t WPARAM;
typedef struct {int left,top,right,bottom;} RECT;
typedef struct {short X,Y;} COORD;
typedef struct {short Left,Top,Right,Bottom;} SMALL_RECT;
typedef struct {struct {WCHAR UnicodeChar;} Char;WORD Attributes;} CHAR_INFO;
typedef struct {COORD dwSize,dwCursorPosition;} CONSOLE_SCREEN_BUFFER_INFO;
typedef struct {int size;} WINDOWPLACEMENT;
typedef struct {int size;RECT rcMonitor;} MONITORINFO;
typedef struct {int x,y;} POINT;
typedef struct {POINT ptMinTrackSize;} MINMAXINFO;
typedef int PAINTSTRUCT;
typedef struct {int bKeyDown,wRepeatCount;WORD wVirtualKeyCode,wVirtualScanCode;
 DWORD dwControlKeyState;union {WCHAR UnicodeChar;}uChar;} KEY_EVENT_RECORD;
typedef struct {int EventType;struct {KEY_EVENT_RECORD KeyEvent;} Event;} INPUT_RECORD;
enum {WM_ERASEBKGND=1,WM_TIMER,WM_SIZE,WM_PAINT,WM_GETMINMAXINFO,WM_MOUSEWHEEL,WM_SYSKEYDOWN,WM_KEYDOWN,WM_DESTROY,WM_CLOSE,WM_KILLFOCUS};
static int closes;void tile_close_request(HWND w){closes++;}
enum {VK_SHIFT=16,VK_CONTROL,VK_MENU,VK_CAPITAL,VK_NUMLOCK,VK_SCROLL,VK_LWIN,VK_RWIN,
 VK_LCONTROL,VK_RCONTROL,VK_LMENU,VK_RMENU,VK_LEFT=37,VK_UP,VK_RIGHT,VK_DOWN,VK_F2=113,VK_F3,VK_F4,VK_F5,VK_F6,VK_F11=122};
enum {SHIFT_PRESSED=1,RIGHT_CTRL_PRESSED=2,LEFT_CTRL_PRESSED=4,RIGHT_ALT_PRESSED=8,LEFT_ALT_PRESSED=16,
 CAPSLOCK_ON=32,NUMLOCK_ON=64,SCROLLLOCK_ON=128,ENHANCED_KEY=256};
#define KEY_EVENT 1
#define CALLBACK
#define TRUE 1
#define FALSE 0
#define WHEEL_DELTA 120
#define GET_WHEEL_DELTA_WPARAM(w) ((short)((w)>>16))
#define SRWLOCK_INIT 0
#define AcquireSRWLockShared(p) assert(!(*(p))++)
#define ReleaseSRWLockShared(p) assert(--(*(p))==0)
#define AcquireSRWLockExclusive(p) AcquireSRWLockShared(p)
#define ReleaseSRWLockExclusive(p) ReleaseSRWLockShared(p)
#define RGB(r,g,b) (r)
#define CreateCompatibleDC(...) 1
#define CreateCompatibleBitmap(d,w,h) ((bw=(w)),(bh=(h)),2)
#define SelectObject(...) 3
#define SetBkMode(...)
#define SetStretchBltMode(...)
#define SetTextColor(d,c) current_ink=(c)
#define DrawTextW(...) fallback++
#define DeleteObject(...)
#define DeleteDC(...)
#define BitBlt(...)
#define StretchBlt(...) scaled++
static int probe_bar,blocks,brush,block_ink[6];
static RECT block_rect[6];
#define SetDCBrushColor(dc,c) (brush=(c))
static void record_fill(RECT *r){
 if(probe_bar&&r->top==7){
  assert(blocks<6);
  block_rect[blocks]=*r;block_ink[blocks++]=brush;
 }
}
#define FillRect(dc,r,b) record_fill(r)
static int edges;
#define FrameRect(...) edges++
#define CreateFontW(...) 1
#define StretchDIBits(dc,x,y,n,...) sprite(x,y,n)
#define GetWindowPlacement(...) 1
#define GetMonitorInfo(...) 1
#define SetWindowLongPtr(...)
#define SetWindowPos(...)
#define SetWindowPlacement(...)
#define IsIconic(...) 0
#define InvalidateRect(...) invalidated++
#define BeginPaint(...) 1
#define EndPaint(...)
#define DefWindowProcW(...) 72
#define PostQuitMessage(...)
#define GetConsoleOutputCP() 437
#define GetKeyState(v) ((keys[v]&128)?0x8000:0)

#define GetNumberOfConsoleInputEvents(h,p) (*(p)=pending,1)
#define ToUnicode(vk,sc,k,b,n,z) (b[0]=vk,1)
static BYTE keys[256];
static int keyboard_ok=1,invalidated,pending,keystrokes,errors;
static int GetKeyboardState(BYTE *data){memcpy(data,keys,256);return keyboard_ok;}
static INPUT_RECORD lastkeys[2];
static void slex_trace(const char *s){errors++;}
static int WriteConsoleInputW(int h,const INPUT_RECORD *rec,int n,DWORD *num){
 assert(n==2);memcpy(lastkeys,rec,sizeof lastkeys);keystrokes++;*num=n;return 1;
}
static int MultiByteToWideChar(UINT cp,int flags,const char *c,int n,WCHAR *w,int cap){
 *w=(unsigned char)*c+256;return 1;
}
static int generic_title,pick_title,inv_title,current_ink,selected,headers;
static int width,height,bw,bh,icons,sprites,ground,tiled,mode_text,lastY,scaled,fallback;
static int minrow,maxrow,corrupt,change_midread;
static CHAR_INFO tty[255*255];
static CONSOLE_SCREEN_BUFFER_INFO info;
static char content[160000];
static int content_size;
static int GetClientRect(HWND w,RECT *r){r->right=width;r->bottom=height;return 1;}
static int GetConsoleScreenBufferInfo(int h,CONSOLE_SCREEN_BUFFER_INFO *b){*b=info;return 1;}
static int ReadConsoleOutputW(int h,CHAR_INFO *dest,COORD chunk,COORD origin,SMALL_RECT *area);
static void sprite(int x,int y,int n){
 assert(x>=0&&x+n<=bw&&y>=39&&y+n<=bh-31);
 if((ground||inv_title)&&x>=bw-min(bw*3/5,max(375,min(660,bw*2/5)))){
  assert(n==16);icons++;return;
 }
 if(ground||inv_title)assert(x+n<=bw-min(bw*3/5,max(375,min(660,bw*2/5))));
 else if(generic_title)assert(x+n<=bw-min(bw*3/5,max(410,min(850,bw/2))));
 else assert(y>=lastY);
 sprites++;
}
static void TextOutA(int dc,int x,int y,const char*s,int len){
 if(!strcmp(s,"GROUND"))ground++;
 if(!strcmp(s,"MENU")||!strcmp(s,"JOURNAL"))generic_title++;
 if(!strcmp(s,"INVENTORY"))inv_title++;
 if(!strcmp(s,"PICK UP")){inv_title++;pick_title++;}
 if(!strcmp(s,"TILED  1.6"))tiled++;
 assert(strcmp(s,"CONSOLE")&&strcmp(s,"ASCII")); if(!strcmp(s,"ADVENTURER"))mode_text++;
}
static void TextOutW(int dc,int x,int y,WCHAR *s,int len){
 assert(x>=0&&x<bw&&y>=39&&y<bh-31);
 if(mode_text){minrow=min(minrow,*s);maxrow=max(maxrow,*s);}
}
static void ExtTextOutW(int dc,int x,int y,int f,void *r,WCHAR *s,int len,int *dx){
 int i;
 assert(x>=0&&x+len*dx[0]<=bw&&y+dx[0]*2<=bh-31);
 assert(content_size+len<sizeof content);
 if(current_ink==127)selected++;if(current_ink==240)headers++;
 for(i=0;i<len;i++)content[content_size++]=s[i];
 content[content_size]=0;lastY=y+dx[0]*2;
}
'''
test=r'''
static int ReadConsoleOutputW(int h,CHAR_INFO *dest,COORD chunk,COORD origin,SMALL_RECT *area){
 int j;
 assert(!gate);
 for(j=0;j<chunk.Y;j++)
  memcpy(dest+j*chunk.X,tty+(area->Top+j)*info.dwSize.X,chunk.X*sizeof *tty);
 if(corrupt)area->Bottom--;
 if(change_midread){change_midread=0;tile_cell(0,0,'!',3,0,0);}
 return 1;
}
static void draw(void){
 generic_title=pick_title=inv_title=selected=headers=icons=sprites=ground=tiled=lastY=mode_text=scaled=fallback=content_size=0;
 minrow=65535;maxrow=0;content[0]=0;paint(0,0);
}
static void render(int panel){
 draw();assert(tiled==1&&sprites>0&&ground==panel);
 if(!zoom)assert(sprites==W*H);
}
static void buffers(void){
 static Panels p;
 static Span parts[TEXTCAP];
 static char huge[PILECAP+4];
 char *lines[]={"",NULL,"!item",huge};
 int len,i;
 memset(huge,'a',sizeof huge-1);
 joined(&p,"abc\ndef");note(&p,0,1,'D');assert(!strcmp(p.top,"abc\nDef")&&p.last==1);
 note(&p,INT_MAX,1,'X');note(&p,0,INT_MAX,'x');assert(!strcmp(p.top,"abc\nDef"));
 joined(&p,huge);note(&p,0,255,'?');assert(p.used==TEXTCAP-1&&p.top[0]=='a'&&p.last==0);
 joined(&p,NULL);note(&p,TEXTCAP-3,0,'1');note(&p,INT_MAX,1,'2');
 assert(strlen(p.top)==TEXTCAP-2);
 len=wrap("alpha   \n\n beta",5,parts,10);assert(len==3&&parts[1].len==0&&parts[2].len==5);
 assert(!wrap("abc",0,parts,10));assert(wrap("abcdefg",1,parts,2)==2);
 pagecopy(&p,lines,4,huge);assert(p.lines==4&&strlen(p.items)==PILECAP-1);
 assert(!strncmp(p.items,"\n\nitem\n",7)&&strlen(p.prompt)==255);
 pagecopy(&p,NULL,12,NULL);assert(p.lines==0);pagecopy(&p,NULL,0,NULL);assert(!p.open);
 /* Exercise every possible byte-sized cursor row, including bad writes. */
 for(i=0;i<50000;i++){
  int x=(int)(rand()%300)-2,y=(int)(rand()%259)-1;
  note(&p,x,y,'x');
  assert(p.used>=0&&p.used<TEXTCAP&&p.last>=0&&p.last<PANELROWS&&!p.top[p.used]);
 }
}
static void layouts(void){
 int sizes[][2]={{704,461},{800,600},{1280,720},{1920,1080},{3440,1440}};
 char *list[]={"!Things that are here:","!a dagger {4}","!a food ration {0}"};
 char *many[120];int i,j,k;
 nc=80;nr=25;
 for(i=0;i<120;i++)many[i]="!a very long item description with adjectives and several details that must wrap END";
 for(i=0;i<5;i++)for(zoom=0;zoom<=6;zoom++){
 width=sizes[i][0];height=sizes[i][1];
 for(j=0;j<H;j++)for(k=0;k<W;k++){
 frame[j][k]=(Cell){20,'.',j==10&&k==39,0};screen[(1+j)*nc+k].Char.UnicodeChar='.';
 }
 {
 const char *combat[]={
 "You kill the modron monodrone!  Your ring mail blocks the modron monodrone's attack.",
 "You kill the modron monodrone!  Welcome to experience level 3.  The modron monodrone misses.",
 "You hit the monster.  You hit the monster.  You hit the monster.  You kill it!--More--"};
 int t;
 for(t=0;t<3;t++){
  for(k=0;k<80;k++)screen[k].Char.UnicodeChar=combat[t][k];
  joined(&shown,combat[t]);render(0);
  assert(strstr(content,t==0?"attack.":t==1?"misses.":"--More--"));
  for(k=0,j=0;combat[t][k];k++)if(combat[t][k]!=' '){
   while(content[j]==' ')j++;
   assert(content[j++]==combat[t][k]);
  }
 }
 for(k=79;k<=512;k++){
  char text[530];memset(text,'b',k);text[k-1]='!';text[k]=0;
  joined(&shown,text);render(0);
  assert(strlen(content)==k&&content[k-1]=='!');
 }
 }
 note(&shown,-1,0,0);
 for(j=0;j<3;j++)for(k=0;k<78;k++)note(&shown,k,j,'a'+j);
 for(k=0;k<8;k++)note(&shown,k,3,"--More--"[k]);
 screen[nc+79].Char.UnicodeChar='z';
 render(0);assert(strlen(content)==242&&strstr(content,"--More--"));
 for(j=4;j<60;j++)for(k=0;k<78;k++)note(&shown,k,j,'x');
 note(&shown,0,60,'Z');render(0);assert(limit>0);scroll=limit;render(0);assert(strchr(content,'Z'));
 note(&shown,-1,0,0);memset(screen,0,sizeof screen);
 pagecopy(&shown,list,3,"--More--");shown.icons[1]=5;shown.icons[2]=9;scroll=0;render(1);assert(icons==2);
 assert(strstr(content,"Things that are here:")&&strstr(content,"food ration"));
 pagecopy(&shown,many,120,"--More--");render(1);assert(limit>0);
 scroll=limit;render(1);assert(!strcmp(content+strlen(content)-3,"END"));
 pagecopy(&shown,NULL,0,NULL);assert(!shown.open);
 }
}
#define WHEEL(n) proc(0,WM_MOUSEWHEEL,(WPARAM)(unsigned short)(n)<<16,0)
static void snapshots(void){
 static int overlay[W*H];char *lines[]={"!here","!test"};int ids[]={-1,7,9};
 int i;
 zoom=0;cols=80;rows=25;width=704;height=461;
 info.dwSize=(COORD){80,25};
 tile_reset();tile_menu(-1);tile_menu(1);tile_menu(1);tile_menu(-1);
 assert(sample()&&menus&&menu_depth==1);assert(!sample());
 tile_menu(-1);tile_cell(0,0,200,1,0,0);tty[80].Char.UnicodeChar=456;
 assert(sample()&&!menus);draw();assert(sprites==1);
 tty[80].Char.UnicodeChar='?';assert(sample());draw();assert(sprites==1&&!fallback&&!mode_text);
 corrupt=1;tty[80].Char.UnicodeChar=123;assert(!sample()&&screen[80].Char.UnicodeChar=='?');
 corrupt=0;change_midread=1;assert(!sample());assert(sample()&&frame[0][0].id==3);
 tile_cell(-1,0,0,4,0,0);tile_cell(W,H,0,5,0,0);tile_cell(0,0,'!',24,0,0);
 tty[80].Char.UnicodeChar='!';overlay[0]=10;tile_ground(overlay);
 assert(sample()&&frame[0][0].id==10);tile_ground(overlay);assert(!sample());
 overlay[0]=0;tile_ground(overlay);assert(sample()&&frame[0][0].id==24);
 tile_page(lines,2,"--More--");tile_page_icons(ids,3);
 assert(sample()&&shown.open&&shown.icons[0]==0&&shown.icons[1]==7);
 draw();assert(sprites==1&&icons==1);
 tile_page(NULL,0,NULL);tile_letter(0,0,'A');assert(sample()&&!shown.open);
 scroll=9;tile_joined("Page two");assert(sample()&&!scroll);
 tile_reset();assert(sample()&&!frame[0][0].id&&!maptext[0][0].Char.UnicodeChar);
 draw();assert(!mode_text&&!sprites); /* A reset within play is never a text screen. */
 world=0; /* new launcher, before the first map */
 cols=rows=255;info.dwSize=(COORD){255,255};info.dwCursorPosition=(COORD){254,254};
 memset(tty,0,sizeof tty);
 for(i=0;i<255;i++)tty[i*255+254].Char.UnicodeChar=100+i;
 assert(sample());draw();assert(mode_text&&maxrow==354&&limit>0);
 WHEEL(120*100);draw();assert(minrow==100&&console_scroll==0);
 WHEEL(-120*100);draw();assert(maxrow==354);
 width=360;height=200;draw();assert(scaled==1);
 width=0;draw();assert(!scaled);
 width=704;height=461;info.dwSize=(COORD){1,1};assert(sample());draw();assert(mode_text);
 assert(gate==0);
 for(i=1;i<=16;i++)assert(shaded((Cell){1,0,0,(unsigned)i<<16}));
}
static void inventories(void){
 int sizes[][2]={{704,461},{800,600},{1280,720},{1920,1080},{3440,1440},{400,270}};
 int i,j,k,prior,after,ids[60]={0,4,9,-1,INT_MAX};
 char marker[]="a - the blessed long sword (weapon in hand)";
 char *rows1[]={"Weapons",marker,"b # a very long long long long wand that has many adjectives and extra modifiers which must stay visible END","c - unknown","d + selected"};
 char *longrows[60],*groundrows[100],*empty[1]={NULL};
 static char large[2048];
 char caption[]="(1 of 2)";
 for(i=0;i<100;i++)groundrows[i]="!ground item";
 memset(large,'g',2047);large[2047]=0;
 for(i=0;i<60;i++){
  longrows[i]="k - this is a long item description with adjectives and several details that must wrap END";
  if(i>=5)ids[i]=i%30+1;
 }
 cols=80;rows=25;info.dwSize=(COORD){80,25};info.dwCursorPosition=(COORD){0,0};
 memset(tty,0,sizeof tty);
 for(j=0;j<H;j++)for(k=0;k<W;k++){
  tile_cell(k,j,'.',2,k==39&&j==10,0);
  tty[(j+1)*80+k].Char.UnicodeChar='.';
 }
 tile_letter(-1,0,0);assert(sample());
 for(i=0;i<6;i++)for(zoom=0;zoom<=6;zoom++){
  width=sizes[i][0];height=sizes[i][1];
  tile_page(groundrows,100,"--More--");assert(sample());draw();assert(ground&&limit>0);
  WHEEL(-120);draw();prior=scroll;assert(prior==3);
  tile_inventory(NULL,NULL,-1,NULL,0);
  /* The console may be erased or contain a full-width menu. */
  memset(tty,0,80*25*sizeof(*tty));tty[159].Char.UnicodeChar='?';
  assert(sample());draw();assert(inv_title&&sprites&&!ground&&!mode_text&&!scroll);
  marker[2]='-';caption[1]='1';
  tile_inventory(rows1,ids,5,caption,0);
  /* Game buffers can be reused immediately after publication. */
  marker[2]='+';caption[1]='2';ids[1]=0;
  assert(sample());draw();
  assert(inv_title&&sprites&&icons==2&&headers>=2&&selected>=2&&!mode_text);
  assert(strstr(content,"a - the blessed")&&strstr(content,"b # a very")&&strstr(content,"END")&&strstr(content,"(1 of 2)"));
  assert(!shown.icons[3]&&!shown.icons[4]);
  if(!zoom)assert(sprites==W*H);
  ids[1]=4;
  tile_inventory(rows1,ids,5,caption,0);assert(sample());draw();
  assert(strstr(content,"a + the blessed")&&selected>=3);
  tile_inventory(longrows,ids,60,"(2 of 2)",1);assert(sample());draw();assert(limit>0);
  WHEEL(-240);draw();after=scroll;assert(after==6);
  longrows[5]="k + another long item description with adjectives and several details that must wrap END";
  tile_inventory(longrows,ids,60,"(2 of 2)",1);assert(sample());draw();assert(after==scroll);
  WHEEL(-120*100);draw();assert(scroll==limit&&strstr(content,"END(2 of 2)"));
  tile_menu(1);assert(sample());draw();assert(!mode_text&&inv_title&&sprites);
  tile_menu(-1);assert(sample());draw();assert(inv_title&&!mode_text&&scroll==limit);
  tile_inventory(rows1,ids,5,"(1 of 2)",0);assert(sample());draw();assert(scroll==0);
  tile_inventory(empty,NULL,0,"(end)",0);assert(sample());draw();assert(inv_title&&strstr(content,"(end)")&&!icons);
  tile_inventory(NULL,NULL,0,NULL,0);assert(sample());draw();
  assert(!inv_title&&ground&&scroll==prior&&strstr(content,"ground item"));
  {
   char p1[]="a - 5 arrows",p2[]="b + an ether saw {35}";
   char *pick[]={"Pick up what?",p1,p2};
   int art[]={0,11,12};
   tile_pickup(NULL,NULL,-1,NULL,0);assert(sample());draw();
   assert(pick_title&&!mode_text&&sprites&&!ground);
   tile_pickup(pick,art,3,"(1 of 2)",1);
   p1[2]='+';art[1]=0;
   assert(sample());draw();
   assert(pick_title&&tiled&&!mode_text&&sprites&&icons==2);
   assert(strstr(content,"a - 5 arrows")&&strstr(content,"b + an ether saw {35}"));
   assert(selected&&strstr(content,"(1 of 2)"));
   pick[1]="a # [2] 5 arrows";art[1]=11;
   tile_pickup(pick,art,3,"(1 of 2)   Count 2",1);assert(sample());draw();
   assert(pick_title&&strstr(content,"a # [2] 5 arrows")&&strstr(content,"Count 2"));
   tile_pickup(longrows,ids,52,"(2 of 2)",2);assert(sample());draw();assert(limit>0&&!scroll);
   WHEEL(-240);draw();after=scroll;assert(after==6);
   tile_pickup(longrows,ids,52,"(2 of 2)",2);assert(sample());draw();assert(after==scroll);
   tile_menu(1);assert(sample());draw();assert(!mode_text&&pick_title&&sprites);
   tile_menu(-1);assert(sample());draw();assert(pick_title&&!mode_text);
   tile_pickup(pick,art,3,"(1 of 2)",1);assert(sample());draw();assert(!scroll);
   proc(0,WM_KEYDOWN,VK_F2,0);draw();assert(guide&&!mode_text&&pick_title&&sprites);
   proc(0,WM_KEYDOWN,27,0);draw();assert(!guide&&pick_title&&!mode_text);
   tile_pickup(NULL,NULL,0,NULL,0);assert(sample());draw();
   assert(!pick_title&&ground&&scroll==prior&&!mode_text);
  }
  tile_page(NULL,0,NULL);tty[159].Char.UnicodeChar=0;assert(sample()&&!shown.open);
 }
 for(j=0;j<52;j++)longrows[j]=large;
 tile_inventory(longrows,NULL,52,"(end)",0);assert(sample());draw();assert(limit>0&&shown.lines==52&&!icons);
 assert(strlen(shown.items)==52*2048);
 WHEEL(-120*100);draw();assert(scroll>0);
 tile_inventory(NULL,NULL,0,NULL,0);assert(sample()&&!shown.open&&!gate);
}
static void sheets_check(void){
 char *m[]={"Which option?","a + fruit","b - disclosure"};
 char *t[64];int i;
 for(i=0;i<64;i++)t[i]=i==63?"LAST ROW":"Long help entry";
 width=704;height=461;zoom=0;
 tile_menu(1);tile_sheet(3,NULL,NULL,-1,NULL,0);
 tile_sheet(3,m,NULL,3,"(end)",1);assert(sample());draw();
 assert(sprites==W*H&&selected&&strstr(content,"a + fruit")&&!mode_text);
 tile_menu(1);tile_sheet(4,NULL,NULL,-1,NULL,0);tile_sheet(4,t,NULL,64,"--More--",1);
 assert(sample());draw();assert(limit>0&&sprites&&!mode_text&&strstr(content,"Long help"));
 WHEEL(-12000);draw();assert(scroll==limit&&strstr(content,"LAST ROW"));
 tile_inventory(NULL,NULL,-1,NULL,0);tile_inventory(m,NULL,3,"(end)",1);assert(sample());draw();assert(inv_title);
 tile_pickup(NULL,NULL,-1,NULL,0);tile_pickup(m,NULL,3,"(end)",1);assert(sample());draw();assert(pick_title);
 tile_pickup(NULL,NULL,0,NULL,0);assert(sample());draw();assert(inv_title&&!pick_title);
 tile_inventory(NULL,NULL,0,NULL,0);assert(sample());draw();assert(scroll==limit&&strstr(content,"LAST ROW"));
 tile_sheet(4,NULL,NULL,0,NULL,0);tile_menu(-1);assert(sample());draw();assert(strstr(content,"fruit"));
 tile_sheet(3,NULL,NULL,0,NULL,0);tile_menu(-1);assert(sample());draw();
 assert(sprites==W*H&&!sheet_count&&!menu_depth&&!shown.open);
 tile_cell(0,0,' ',4,0,0);tile_cell(1,0,' ',0,0,0);tile_cell(2,0,'?',0,0,0);
 assert(sample());draw();/* One empty space, one missing appearance with a rescue icon. */
 assert(sprites==W*H-1&&!mode_text&&!fallback);
 {
  DWORD ref[256];unsigned char kind[]="!)/=$?k#";int m,n;
  for(m=0;kind[m];m++){
   memcpy(ref,rescue_icon(kind[m],6),sizeof ref);
   for(n=m+1;kind[n];n++)assert(memcmp(ref,rescue_icon(kind[n],6),sizeof ref));
   assert(!memcmp(ref,rescue_icon(kind[m],6),sizeof ref));
  }
  for(m=0;m<256;m++)for(n=0;n<=17;n++){
   const DWORD *out=rescue_icon(m,n);
   assert(out[0]==pal[12]&&out[255]==pal[12]);
  }
 }
 for(i=0;i<40;i++)tile_sheet(4,NULL,NULL,-1,NULL,0);
 assert(sample());draw();assert(sprites&&!mode_text);
 for(i=0;i<40;i++)tile_sheet(4,NULL,NULL,0,NULL,0);
 assert(sample()&&!sheet_count&&!shown.open);
 proc(0,WM_CLOSE,0,0);assert(closes==1);
}
static void targeting(void){
 int x,y;
 memset(&shown,0,sizeof shown);memset(frame,0,sizeof frame);
 memset(maptext,0,sizeof maptext);world=1;menus=0;ox=oy=0;
 width=704;height=461;zoom=6;frame[10][39]=(Cell){1,64,1,0};
 for(y=1;y<=H;y++)for(x=0;x<W;x++){
  cur=(COORD){x,y};edges=0;draw();
  assert(edges>=1);
  if(x==0||x==W-1||y==1||y==H)assert(sprites==0);
 }
 ox=1;edges=0;draw();assert(sprites==1&&edges==1);
 ox=0;cur=(COORD){0,0};draw();assert(sprites==1);
}
static void controls(void){
 long repeat=1L<<30;
 int i;
 zoom=2;limit=0;console_scroll=-1;
 proc(0,WM_KEYDOWN,VK_F2,0);assert(guide);
 proc(0,WM_KEYDOWN,'A',0);proc(0,WM_KEYDOWN,27,0);
 proc(0,WM_KEYDOWN,27,repeat);proc(0,WM_KEYDOWN,'A',repeat);
 assert(!guide&&!keystrokes);
 proc(0,WM_KEYDOWN,27,0);assert(keystrokes==1);keystrokes=0;
 WHEEL(90);proc(0,WM_KILLFOCUS,0,0);assert(!wheel_rest);
 WHEEL(30);WHEEL(60);assert(zoom==2);WHEEL(30);assert(zoom==3);
 WHEEL(360);assert(zoom==6);WHEEL(-1200);assert(zoom==1);
 limit=40;scroll=2;WHEEL(-240);assert(scroll==8&&zoom==1);WHEEL(480);assert(scroll==0);
 keys[VK_CONTROL]=keys[VK_SHIFT]=128;
 for(i=0;i<50;i++)proc(0,WM_KEYDOWN,VK_RIGHT,0);
 proc(0,WM_KEYDOWN,0x22,0);
 keys[VK_SHIFT]=0;
 proc(0,WM_KEYDOWN,VK_RIGHT,repeat);
 proc(0,WM_KEYDOWN,0x22,repeat);
 keys[VK_SHIFT]=128;
 assert(ox==W&&keystrokes==0);proc(0,WM_KEYDOWN,VK_F5,0);assert(ox==0&&zoom==0);
 proc(0,WM_KEYDOWN,VK_F2,0);proc(0,WM_KEYDOWN,VK_F2,repeat);assert(guide);proc(0,WM_KEYDOWN,VK_F2,0);assert(!guide);
 proc(0,WM_KEYDOWN,VK_F11,0);proc(0,WM_KEYDOWN,VK_F11,repeat);assert(full);
 assert(proc(0,WM_SYSKEYDOWN,VK_F4,1L<<29)==72);
 proc(0,WM_KEYDOWN,VK_CONTROL,0);assert(!keystrokes);
 keys[VK_CONTROL]=0;keys[VK_SHIFT]=128;keys[VK_RMENU]=128;keys[VK_RCONTROL]=128;
 pending=1;proc(0,WM_KEYDOWN,'S',repeat);assert(!keystrokes);
 proc(0,WM_KEYDOWN,'S',31L<<16);proc(0,WM_KEYDOWN,'S',31L<<16);
 assert(keystrokes==2&&lastkeys[0].Event.KeyEvent.bKeyDown&&!lastkeys[1].Event.KeyEvent.bKeyDown);
 assert(lastkeys[0].Event.KeyEvent.wVirtualScanCode==31);
 assert(lastkeys[0].Event.KeyEvent.dwControlKeyState==SHIFT_PRESSED);
 pending=0;proc(0,WM_KEYDOWN,VK_UP,repeat|(1L<<24)|(72L<<16));assert(keystrokes==3);
 assert(lastkeys[0].Event.KeyEvent.dwControlKeyState&ENHANCED_KEY);
 keyboard_ok=0;proc(0,WM_KEYDOWN,'Q',0);assert(errors==1&&keystrokes==3);
}
static void bow_check(void){
 char bow[256],original[256],player[256],result[1024];
 memset(player,'M',256);
 /* Existing bow tile with a pale string and a wooden limb. */
 memcpy(bow,"MAKKAAAMMMMMMMMMMAJJKKKAAMMMMMMMMAOAJJJKKAMMMMMMMAOAAAAJJKAMMMMMMAOAMMMAAJKAMMMMMAOAMMMMMAJKAAMMMAOAMMMMMMAJOJAMMAOAMMMMMMAJOJAMMAOAMMMMMMAJOJAMMAOAMMMMMAJJOJAMMAOAMMMMMAKAAAMMMAOAMMMAAJKAMMMMMAOAAAAJJKAMMMMMMAOAJJKKKAMMMMMMMAKKKKAAAMMMMMMMMMAAAAMMMMMMMMMM",256);
 memcpy(original,bow,256);
 compose(result,player,bow,GRIP_BOW,NULL,0);
 assert(memcmp(original,bow,256)==0);
 assert(result[20*32+8]=='L');
 int string_pixel=0,wood_pixel=0;
 for(int x=1;x<12;x++){
  if(result[17*32+x]=='O'&&x>=7&&x<=9)string_pixel++;
  if(result[17*32+x]=='J'&&x<7)wood_pixel++;
 }
 assert(string_pixel&&wood_pixel);
}
/* Use production publication, sampling and drawing. All creatures share a
   name so that a card which tracks a row, name or cell cannot pass as an ID. */
static void wound_checks(void){
 int widths[]={68,121,211,384};
 probe_bar=1;
 for(int i=0;i<4;i++)for(int h=5;h<=12;h+=7)for(int band=-1;band<=7;band++){
  int w=widths[i],end=11;
  blocks=0;wound_bar(0,11,7,w,h,band,ROSE);
  if(band<1||band>6){assert(!blocks);continue;}
  assert(blocks==6);
  for(int j=0;j<6;j++){
   RECT r=block_rect[j];
   assert(r.left==(j?end+(h>6?4:2):11)&&r.right>r.left&&r.bottom==7+h);
   assert((block_ink[j]==ROSE)==(j<band));
   end=r.right;
  }
  assert(end==11+w);
 }
 probe_bar=0;
 puts("PASS hidden bars and six discrete wound sections on rows and cards");
}
static void arcana_checks(void){
 static OracleState state;
 int i,x,y,k,seen[ORACLE_MAX]={0};
 int sizes[][2]={{704,461},{800,600},{1280,720},{1920,1080},{3440,1440},{400,270}};
 int last;
 unsigned long focus;
 {
  char b[24];
  strength_text(b,sizeof b,18);assert(!strcmp(b,"18"));
  strength_text(b,sizeof b,19);assert(!strcmp(b,"18/01"));
  strength_text(b,sizeof b,117);assert(!strcmp(b,"18/99"));
  strength_text(b,sizeof b,118);assert(!strcmp(b,"18/**"));
  strength_text(b,sizeof b,119);assert(!strcmp(b,"19"));
  strength_text(b,sizeof b,125);assert(!strcmp(b,"25"));
 }
 assert(fraction(121,-1,5)==0&&fraction(121,0,0)==0&&fraction(121,7,0)==0);
 assert(fraction(121,INT_MAX-1,INT_MAX)==120&&fraction(121,INT_MAX,2)==121);
 assert(fraction(121,1,INT_MAX)==1&&fraction(120,19,30)==76);
 memset(tty,0,sizeof tty);memset(keys,0,sizeof keys);memset(consumed_key,0,sizeof consumed_key);
 keyboard_ok=1;keystrokes=guide=pending=ox=oy=zoom=0;
 width=1920;height=1080;world=1;cols=80;rows=25;
 info.dwSize=(COORD){80,25};info.dwCursorPosition=(COORD){0,0};
 tile_reset();tile_joined("");tile_cell(W/2,H/2,'@',HERO_TILE,1,0);
 state.valid=1;state.hp=37;state.maxhp=83;state.mp=9;state.maxmp=51;
 state.turn=257;state.level=7;state.ac=-4;state.depth=14;state.gold=500L;
 strcpy(state.name,"Athena");
 for(y=0;y<H;y++)for(x=0;x<W;x++)if(x!=W/2||y!=H/2){
  i=state.count++;
  OracleMonster *m=&state.monsters[i];
  m->x=x;m->y=y;m->uid=10000UL+i;m->tile=1+i%20;m->wounds=(i+4)%7;
  m->level=6;m->ac=3;m->speed=12;m->mr=10;m->attitude=i%3;
  strcpy(m->name,"hound");strcpy(m->species,"hell hound");
  strcpy(m->traits,"Fast, warm-blooded");strcpy(m->defenses,"Fire");
  m->attack_count=2;strcpy(m->attacks[0],"Bite  3d6");strcpy(m->attacks[1],"Breath  3d6");
  tile_cell(x,y,'d',m->tile,0,0);tty[(y+1)*80+x].Char.UnicodeChar='d';
 }
 tile_oracle(&state);
 /* A game-side buffer may be changed immediately on return. */
 state.hp=1;state.mp=0;state.monsters[0].wounds=1;
 assert(sample());draw();
 assert(!gate&&oracle.hp==37&&oracle.mp==9&&oracle.monsters[0].wounds==4);
 assert(best_count==W*H-1&&best_count==state.count&&best_rows>0&&best_start==0);
 for(i=0;i<best_count;i++){
  k=best_ids[i];assert(k>=0&&k<state.count&&!seen[k]++);
 }
 /* Malformed publication sizes never overwrite the previous frame. */
 tile_oracle(NULL);state.count=-1;tile_oracle(&state);
 state.count=ORACLE_MAX+1;tile_oracle(&state);state.count=W*H-1;
 assert(!sample()&&oracle.hp==37&&oracle.count==state.count);
 x=best_x+32;y=best_y+best_row/2;
 assert(x>0&&x<width&&y>0&&y<height&&best_rows<best_count);
 /* Wheel input over the roster scrolls only that surface. */
 astral_wheel(x,y,-1);draw();assert(best_start>0&&!zoom&&!scroll);
 astral_wheel(x,y,-4096);draw();assert(best_start+best_rows==best_count);
 last=best_ids[best_count-1];focus=oracle.monsters[last].uid;
 astral_click(x,y+(best_rows-1)*best_row);draw();
 assert(selected_uid==focus&&!keystrokes);
 proc(0,WM_KEYDOWN,27,0);proc(0,WM_KEYDOWN,27,1L<<30);draw();
 assert(!selected_uid&&!keystrokes);
 astral_wheel(x,y,4096);draw();assert(best_start==0);
 /* Selecting a tile opens its own ID, even if its row was off screen.
    Closing the card, or showing the hero, consumes no gameplay input. */
 assert(astral_click(lens_x+lens_n/2,lens_y+lens_n/2));draw();
 assert(selected_uid==oracle.monsters[0].uid);
 assert(astral_click(card_x+card_w-20,card_y+18));draw();assert(!selected_uid);
 assert(astral_click(lens_x+W/2*lens_n,lens_y+H/2*lens_n));draw();
 assert(hero_open&&!selected_uid&&!keystrokes);
 proc(0,WM_KEYDOWN,27,0);draw();assert(!hero_open&&!keystrokes);
 assert(!astral_click(30,hud_y+hud_h)&&!hero_open);
 assert(astral_click(32,hud_y+23));draw();assert(hero_open&&!selected_uid);
 proc(0,WM_KEYDOWN,27,0);draw();assert(!hero_open&&!keystrokes);
 /* Nearby targets remain visible at high zoom. Panning must change
    membership and remove the old selection, without touching the hero. */
 zoom=6;draw();assert(best_count>0&&best_count<state.count);
 for(i=0;i<best_count;i++)assert(oracle.monsters[best_ids[i]].x>0);
 focus=oracle.monsters[best_ids[best_start]].uid;
 astral_click(best_x+32,best_y+best_row/2);draw();assert(selected_uid==focus);
 keys[VK_SHIFT]=keys[VK_CONTROL]=128;
 for(i=0;i<22;i++)proc(0,WM_KEYDOWN,VK_LEFT,0);
 keys[VK_SHIFT]=keys[VK_CONTROL]=0;
 draw();assert(!selected_uid&&best_count>0&&!keystrokes);
 for(i=0;i<best_count;i++)assert(oracle.monsters[best_ids[i]].x<W/2);
 proc(0,WM_KEYDOWN,VK_F5,0);draw();assert(!ox&&!oy&&!zoom&&best_count==state.count);
 /* Delete one target, leave stale data for a different tile and keep a
    third target with the same name. No stale card or previous row survives. */
 state.count=3;
 state.monsters[1].uid=0;
 tile_cell(2,0,'.',ROOM_FLOOR_ID,0,0);
 tile_oracle(&state);assert(sample());draw();
 assert(best_count==1&&best_ids[0]==0&&!best_start&&oracle.hp==1&&!oracle.mp);
 astral_click(best_x+32,best_y+best_row/2);draw();
 assert(selected_uid==state.monsters[0].uid);
 state.monsters[0].uid+=50000;state.monsters[0].wounds=0;
 tile_oracle(&state);assert(sample());draw();assert(best_count==1&&!selected_uid);
 /* Exercise long names, full attack lists, extreme values, unusual HP
    and energy capacities, polymorph, snapping and high DPI layouts. */
 state.count=1;state.polymorphed=1;state.maxmp=0;state.maxhp=INT_MAX;state.hp=INT_MAX-1;
 state.monsters[0].attack_count=8;
 memset(state.monsters[0].name,'N',sizeof(state.monsters[0].name)-1);
 for(i=0;i<8;i++)memset(state.monsters[0].attacks[i],'A',sizeof(state.monsters[0].attacks[i])-1);
 tile_oracle(&state);assert(sample());
 for(i=0;i<(int)(sizeof sizes/sizeof *sizes);i++){
  width=sizes[i][0];height=sizes[i][1];draw();
  assert(best_count==1&&best_rows>0&&best_row>0);
  astral_click(best_x+32,best_y+best_row/2);draw();
  assert(selected_uid==state.monsters[0].uid);
  if(width<=800){
   assert(card_max>0&&card_skip==0);
   assert(astral_wheel(card_x+24,card_y+52,-4096));draw();
   assert(card_skip==card_max&&!best_start&&!zoom);
   assert(astral_wheel(card_x+24,card_y+52,4096));draw();assert(!card_skip);
  }
  proc(0,WM_KEYDOWN,27,0);draw();assert(!selected_uid&&!keystrokes);
 }
 /* Conditions occupy the 2nd and occasionally later rows of WinTTY. */
 {
  const char *line="Dlvl:14 $500 HP37(83) Pw9(51) AC-4 Exp7 T257 Blind";
  char effects[256];
  memset(status,0,sizeof status);
  for(i=0;line[i];i++)status[1][i].Char.UnicodeChar=line[i];
  for(i=0;i<6;i++)status[2][i].Char.UnicodeChar="Hungry"[i];
  oracle_effects(effects,sizeof effects);
  assert(strstr(effects,"Blind")&&strstr(effects,"Hungry")&&!strstr(effects,"T257"));
 }
 /* Even a legal full-length snapshot can contain off-map sentinels. */
 state.monsters[0].x=-1;state.monsters[1].x=W;state.monsters[2].y=H;
 state.monsters[1].uid=10001;state.count=3;
 tile_oracle(&state);assert(sample());draw();assert(!best_count&&!selected_uid);
 state.valid=0;state.count=0;tile_oracle(&state);tile_reset();
 assert(sample());draw();assert(!oracle.valid&&!best_count&&!selected_uid&&!gate);
 puts("PASS creature visibility, full-map list, scroll, click, Escape, stale identity, pan, six HUD sizes and player snapshots");
}

static void corridor_checks(void){
 const int dot=16*6+10;
 int t,i,s,changed,rose;
 DWORD first[256];
 const DWORD *src,*pixels;
 Cell *a=&frame[0][0];
 memset(frame,0,sizeof frame);memset(&oracle,0,sizeof oracle);
 oracle.valid=1;light_mode=LIGHT_FULL;quiet_motion=0;
 frame[0][1]=(Cell){3,'.',0,0};
 oracle.light[0][1]=(OracleLight){3,FX_FLOOR};
 for(s=TILED_S_corr;s<=TILED_S_litcorr;s++){
  int tile=tileTerrain[s];
  *a=(Cell){tile,'#',0,2u<<16};
  oracle.light[0][0]=(OracleLight){tile,FX_FLOOR};
  for(i=0;i<256;i++)pix[tile][i]=pal['M'-'A'];
  src=shaded(*a);assert(src[dot]==0xff0000);
  prepare_light(16,0);memcpy(first,lit_tile(0,0,src),sizeof first);
  changed=rose=0;
  for(t=0;t<128;t++){
   prepare_light(16,t*50u);pixels=lit_tile(0,0,src);
   assert((pixels[dot]>>16)==255&&pixels[dot]!=src[dot]);
   assert((pixels[dot-1]>>16)>(src[dot-1]>>16));
   if(s==TILED_S_litcorr)assert(pixels[0]==src[0]&&pixels[255]==src[255]);
   else assert(pixels[0]!=src[0]&&pixels[255]!=src[255]);
   if(pixels[dot]!=first[dot])changed=1;
   if(pixels[dot-64]!=src[dot-64])rose=1;
   assert(lit_tile(1,0,src)==src);
  }
  assert(changed&&rose);
  prepare_light(16,6400);assert(!memcmp(first,lit_tile(0,0,src),sizeof first));
  a->flags=15u<<16;src=shaded(*a);
  assert((lit_tile(0,0,src)[dot]&255)==255);
  light_mode=LIGHT_STILL;prepare_light(32,0);memcpy(first,lit_tile(0,0,src),sizeof first);
  prepare_light(32,1750);assert(!memcmp(first,lit_tile(0,0,src),sizeof first));
  assert(first[dot]!=src[dot]&&first[dot-64]==src[dot-64]);
  light_mode=LIGHT_OFF;prepare_light(32,0);assert(lit_tile(0,0,src)==src);
  light_mode=LIGHT_FULL;prepare_light(15,0);assert(lit_tile(0,0,src)==src);
  a->flags=1u<<16;prepare_light(32,0);assert(!light_active);
  a->flags=0;oracle.light[0][0].kind=FX_NONE;prepare_light(32,0);assert(!light_active);
  oracle.light[0][0]=(OracleLight){ROOM_FLOOR_ID,FX_FLOOR};prepare_light(32,0);assert(!light_active);
 }
 puts("PASS corridor flecks, per-cell tint, tile edges, visibility, zoom and lighting modes");
}

static void floor_checks(void){
 static OracleState s;
 int i,t,id,drift;
 DWORD plain[256],first[256];
 const DWORD *p;
 memset(frame,0,sizeof frame);memset(&oracle,0,sizeof oracle);
 oracle.valid=1;light_mode=LIGHT_FULL;quiet_motion=0;
 for(i=0;i<256;i++)plain[i]=pal[12];
 for(id=24;id<=27;id+=3){
  frame[0][0].id=id;oracle.light[0][0]=(OracleLight){id,FX_FLOOR};
  prepare_light(32,0);memcpy(first,lit_tile(0,0,plain),sizeof first);
  assert(first[135]!=plain[135]&&first[134]!=plain[134]&&first[0]==plain[0]);
  drift=0;
  for(t=0;t<128;t++){
   prepare_light(32,t*50u);p=lit_tile(0,0,plain);
   if(p[135]!=first[135]&&p[135-6*16]!=plain[135-6*16])drift++;
  }
  assert(drift);
  quiet_motion=1;prepare_light(32,80);memcpy(first,lit_tile(0,0,plain),sizeof first);
  prepare_light(32,1234);assert(!memcmp(first,lit_tile(0,0,plain),sizeof first));
  quiet_motion=0;
 }
 /* Fountain with floor north and northeast. First place a cloud to
    the east, then a visible object, then a wall and an unknown cell. */
 memset(frame,0,sizeof frame);memset(&oracle,0,sizeof oracle);oracle.valid=1;
 for(i=1;i<=3;i++)for(t=0;t<=1;t++){
  frame[t][i].id=3;oracle.light[t][i]=(OracleLight){3,FX_FLOOR};
 }
 oracle.light[1][1].kind=FX_FOUNTAIN;
 prepare_light(32,0);assert(field[0][2].node[1][1].b>0&&field[1][3].lit);
 oracle.light[1][2].kind=FX_NONE;oracle.backdrop[1][2]=3;
 prepare_light(32,0);assert(field[0][2].node[1][1].b>0&&field[1][3].lit);
 plain[1]=0xbb6f51;plain[2]=0;
 p=lit_tile(2,1,plain);assert(p[0]!=plain[0]&&p[1]!=plain[1]&&p[2]==0);
 oracle.backdrop[1][2]=4;prepare_light(32,0);
 assert(!field[0][2].lit&&!field[1][3].lit);
 oracle.light[1][2].kind=FX_WALL;prepare_light(32,0);
 assert(!field[0][2].lit&&!field[1][3].lit);
 /* A remembered item leaves neither its silhouette nor its marker.
    A new object in the same square must defeat the stale snapshot. */
 tile_reset();s.valid=1;
 tile_cell(0,0,'$',3,0,8);s.remembered_item[0][0]=3;
 s.light[0][0]=(OracleLight){ROOM_FLOOR_ID,FX_FLOOR};tile_oracle(&s);
 assert(sample()&&frame[0][0].id==ROOM_FLOOR_ID&&!frame[0][0].flags&&frame[0][0].ch==' ');
 prepare_light(32,0);assert(field[0][0].fleck);
 tile_cell(0,0,'?',4,0,0);assert(sample()&&frame[0][0].id==4);
 prepare_light(32,0);assert(!light_active);
 tile_reset();assert(sample()&&!oracle.remembered_item[0][0]);
 puts("PASS room and dark floor flicker, motes, fountain diagonals, item reflections and map memory");
}

static void cover_checks(void){
 static OracleState s;
 int overlay[W*H]={0};
 tile_reset();tile_joined("");s.valid=1;
 width=1920;height=1080;ox=oy=zoom=0;
 info.dwCursorPosition=(COORD){18,9};
 tile_cell(0,0,'$',3,0,8);tile_cell(1,0,'$',3,0,0);
 tile_equipment(1,2,1,0);
 s.cover_tile=3;tile_oracle(&s);assert(sample());
 assert(frame[0][0].hero&&frame[0][0].id==HERO_TILE&&frame[0][0].ch=='@');
 assert(!frame[0][0].flags&&cells[0][0].flags==8&&!cells[0][0].hero);
 assert(frame_gear.weapon==1&&frame_gear.shield==2);
 /* The console and its distant look cursor remain completely unchanged. */
 s.cover_x=1;tile_oracle(&s);assert(sample());
 assert(frame[0][0].id==3&&!frame[0][0].hero&&frame[0][0].flags==8);
 assert(frame[0][1].hero&&frame[0][1].id==HERO_TILE);
 tile_equipment(0,0,0,0);assert(sample());draw();
 assert(px==1&&py==0&&hero_target(lens_x+lens_n+1,lens_y+1));
 /* A native hero arriving before its snapshot must not create a double. */
 tile_cell(2,0,'@',HERO_TILE,1,0);assert(sample());
 assert(!frame[0][1].hero&&frame[0][2].hero);
 tile_cell(2,0,'.',ROOM_FLOOR_ID,0,0);
 tile_cell(1,0,'?',4,0,0);assert(sample());
 assert(frame[0][1].id==4&&!frame[0][1].hero);
 s.cover_tile=4;tile_oracle(&s);assert(sample()&&frame[0][1].hero);
 /* Pick up the item, then walk off the patterned floor. */
 tile_cell(1,0,'.',ROOM_FLOOR_ID,0,0);overlay[1]=5;tile_ground(overlay);
 s.cover_tile=ROOM_FLOOR_ID;tile_oracle(&s);assert(sample()&&frame[0][1].hero);
 tile_cell(W-1,H-1,'<',6,0,0);
 s.cover_tile=6;s.cover_x=W-1;s.cover_y=H-1;tile_oracle(&s);assert(sample());
 assert(frame[0][1].id==5&&!frame[0][1].hero&&frame[H-1][W-1].hero);
 s.valid=0;tile_oracle(&s);assert(sample()&&frame[H-1][W-1].id==6);
 s.valid=1;s.cover_x=-1;tile_oracle(&s);assert(sample()&&!frame[H-1][W-1].hero);
 s.cover_x=W-1;tile_oracle(&s);assert(sample()&&frame[H-1][W-1].hero);
 overlay[1]=0;tile_ground(overlay);tile_reset();
 assert(sample()&&!oracle.cover_tile&&!frame[H-1][W-1].id);
 puts("PASS hero over unchanged items, equipment, inspection, redraws, pickup, inlays and reset");
}
static void sight_checks(void){
 static OracleState s;
 int overlay[W*H]={0},i;
 DWORD src[256]={0xc8c8c8,0xff0000,0},first[256];
 const DWORD *p;
 unsigned start=UINT_MAX-99u;
 tile_reset();light_mode=LIGHT_FULL;quiet_motion=0;s.valid=1;
 /* A plain feature, even without an active light. Keep the same glyph
    across the visibility change and roll over the millisecond clock. */
 tile_cell(1,0,'#',3,0,0);s.terrain_sight[0][1]=3;
 tile_oracle(&s);assert(sample());prepare_light(8,start-100);
 assert(!light_active&&!sight_fading&&lit_tile(1,0,src)==src);
 s.terrain_sight[0][1]=-3;tile_oracle(&s);assert(sample());
 for(i=0;i<=4;i++){
  prepare_light(8,start+50u*i);p=lit_tile(1,0,src);
  assert(p[0]==(DWORD)(200-15*i)*0x010101u&&p[2]==0);
  assert(sight_fading==(i<4));
 }
 assert((p[1]>>16)<179 && (p[1]&255)>0 && (p[1]&255)==((p[1]>>8)&255));
 s.terrain_sight[0][1]=3;tile_oracle(&s);assert(sample());
 prepare_light(16,200);prepare_light(48,300);assert(lit_tile(1,0,src)[0]==0xaaaaaa);
 s.terrain_sight[0][1]=-3;tile_oracle(&s);assert(sample());
 prepare_light(48,300);assert(lit_tile(1,0,src)[0]==0xaaaaaa);
 prepare_light(48,400);assert(!sight_fading&&lit_tile(1,0,src)[0]==0x8c8c8c);
 s.terrain_sight[0][1]=3;tile_oracle(&s);assert(sample());
 prepare_light(32,400);prepare_light(32,600);assert(!sight_fading&&lit_tile(1,0,src)==src);
 /* Another map, same coordinates. Start dim and grade the inlay. */
 tile_reset();overlay[1]=4;tile_ground(overlay);
 tile_cell(1,0,'.',ROOM_FLOOR_ID,0,0);s.terrain_sight[0][1]=-ROOM_FLOOR_ID;
 s.light[0][1]=(OracleLight){ROOM_FLOOR_ID,FX_FLOOR};
 tile_oracle(&s);assert(sample()&&frame[0][1].id==4);
 prepare_light(32,601);assert(!sight_fading&&lit_tile(1,0,src)[0]==0x8c8c8c);
 overlay[1]=0;tile_ground(overlay);assert(sample());
 prepare_light(32,650);memcpy(first,lit_tile(1,0,src),sizeof first);
 assert(first[0]==0x8c8c8c&&first[135]>0);
 for(i=1;i<128;i++){
  prepare_light(32,650u+50u*i);
  if(first[135]!=lit_tile(1,0,src)[135])break;
 }
 assert(i<128);
 /* Neither an invalid snapshot nor a newly published sprite inherits
    the previous shade. Re-enabling lighting starts at the current state. */
 tile_cell(1,0,'?',5,0,0);assert(sample());prepare_light(32,7000);
 assert(!oracle.terrain_sight[0][1]&&lit_tile(1,0,src)==src);
 tile_cell(1,0,'$',5,0,8);s.terrain_sight[0][1]=0;s.backdrop[0][1]=5;
 tile_oracle(&s);assert(sample());prepare_light(32,7020);
 s.backdrop[0][1]=0;s.remembered_item[0][1]=5;s.terrain_sight[0][1]=-ROOM_FLOOR_ID;
 tile_oracle(&s);assert(sample());prepare_light(32,7040);
 assert(frame[0][1].id==ROOM_FLOOR_ID&&frame[0][1].ch==' '&&!frame[0][1].flags);
 assert(sight_fading&&lit_tile(1,0,src)[0]==src[0]);
 quiet_motion=1;prepare_light(32,0);assert(!sight_fading&&lit_tile(1,0,src)[0]==0x8c8c8c);
 quiet_motion=0;light_mode=LIGHT_OFF;prepare_light(32,7050);assert(lit_tile(1,0,src)==src);
 light_mode=LIGHT_STILL;prepare_light(32,7060);assert(lit_tile(1,0,src)[0]==0x8c8c8c);
 light_mode=LIGHT_FULL;
 /* No ghosted monster, even when it comes back during a fade. */
 s.remembered_item[0][1]=0;s.count=1;s.monsters[0].uid=12;
 s.monsters[0].x=1;s.monsters[0].tile=5;s.terrain_sight[0][1]=0;
 tile_cell(1,0,'d',5,0,8);tile_oracle(&s);assert(sample());prepare_light(32,7070);
 assert(!sight_fading&&lit_tile(1,0,src)==src);
 s.count=0;s.terrain_sight[0][1]=-ROOM_FLOOR_ID;
 tile_cell(1,0,'.',ROOM_FLOOR_ID,0,0);tile_oracle(&s);assert(sample());prepare_light(32,7080);
 assert(!oracle.count&&sight_fading&&frame[0][1].id==ROOM_FLOOR_ID);
 prepare_light(32,7180);assert(lit_tile(1,0,src)[0]==0xaaaaaa);
 s.count=1;s.terrain_sight[0][1]=0;tile_cell(1,0,'d',5,0,8);
 tile_oracle(&s);assert(sample());prepare_light(32,7190);assert(!sight_fading&&lit_tile(1,0,src)==src);
 s.valid=0;s.count=0;tile_oracle(&s);assert(sample());
 prepare_light(32,7200);assert(!sight_fading&&lit_tile(1,0,src)==src);
 tile_reset();assert(sample());
 puts("PASS explored terrain, 200 ms fade, clock wrap, reversal, map reset, inlays, motes and immediate item removal");
}

static void lighting_checks(void){
 static OracleState s;
 DWORD ground[256],first[256],gear[1024],hero_before[1024];
 int i,x,y,k,t,changed;
 const DWORD *pixels;
 const int sizes[]={1,8,15,16,32,48,64,80,96};
 light_mode=LIGHT_FULL;quiet_motion=guide=keystrokes=0;
 proc(0,WM_KEYDOWN,VK_F6,0);proc(0,WM_KEYDOWN,VK_F6,1L<<30);
 assert(light_setting()==LIGHT_STILL&&!keystrokes);
 proc(0,WM_KEYDOWN,VK_F6,0);assert(light_setting()==LIGHT_OFF);
 proc(0,WM_KEYDOWN,VK_F6,0);assert(light_setting()==LIGHT_FULL);
 proc(0,WM_KEYDOWN,VK_F2,0);proc(0,WM_KEYDOWN,VK_F6,0);
 assert(guide&&light_setting()==LIGHT_FULL);proc(0,WM_KEYDOWN,27,0);
 quiet_motion=1;assert(light_setting()==LIGHT_STILL);
 proc(0,WM_KEYDOWN,VK_F6,0);assert(light_setting()==LIGHT_OFF);
 proc(0,WM_KEYDOWN,VK_F6,0);assert(light_setting()==LIGHT_STILL&&!keystrokes);
 quiet_motion=0;
 /* Publish, sample and validate the generated terrain ID before any inlay. */
 tile_reset();s.valid=1;
 tile_cell(0,0,'~',1,0,0);s.light[0][0]=(OracleLight){1,FX_LAVA};
 tile_cell(1,0,'.',2,0,0);s.light[0][1]=(OracleLight){2,FX_FLOOR};
 tile_oracle(&s);assert(sample());prepare_light(32,100);assert(field[0][1].lit);
 tile_cell(0,0,'?',3,0,0);assert(sample());prepare_light(32,150);assert(!light_active);
 tile_reset();assert(sample());prepare_light(32,200);assert(!light_active&&!oracle.valid);
 for(i=0;i<256;i++)ground[i]=pal['M'-'A'];
 for(i=0;i<1024;i++)gear[i]=(i%2)?0xd4c7ba:ground[0];
 memcpy(hero_before,gear,sizeof gear);
 oracle.valid=1;
 for(y=0;y<H;y++)for(x=0;x<W;x++){
  frame[y][x]=(Cell){1,'.',0,0};oracle.light[y][x]=(OracleLight){1,FX_FLOOR};
 }
 oracle.light[3][4].kind=FX_PORTAL;
 for(y=0;y<H;y++)oracle.light[y][5].kind=FX_WALL;
 prepare_light(32,0);
 assert(field[3][5].lit&&!field[3][6].lit);
 assert(lit_tile(6,3,ground)==ground);
 oracle.light[2][4].kind=FX_NONE;prepare_light(32,0);
 assert(!clear_ray(4,3,3,2)&&!field[2][4].lit);
 mote(4,3,7,-5,0xffffff,255);assert(!field[2][4].count);
 assert(lit_tile(4,2,ground)==ground);
 /* Preserve actors and equipped artwork, including during a flame burst. */
 px=4;py=4;frame[py][px]=(Cell){HERO_TILE,'@',1,0};
 oracle.light[py][px]=(OracleLight){0,0};
 oracle.light[3][4].kind=FX_FLAME;
 oracle.light[3][3]=(OracleLight){0,0};oracle.backdrop[3][3]=1;
 ground[2]=0x91c6de;
 for(t=0;t<64;t++){
  prepare_light(32,t*50u);
  assert(!field[py][px].count&&!field[3][3].count);
  assert(lit_tile(3,3,ground)[2]!=0x91c6de&&ground[2]==0x91c6de);
  pixels=lit_equipment(px,py,gear);
  for(i=1;i<1024;i+=2)assert(pixels[i]==gear[i]);
  assert(pixels[0]!=gear[0]&&!memcmp(gear,hero_before,sizeof gear));
 }
 oracle.light[3][4].kind=FX_FLOOR;
 /* No ambient hero glow. Extinguishing a tool removes its light even
    if an adjacent passage keeps the animation timer running. */
 prepare_light(32,0);assert(!light_active&&lit_equipment(px,py,gear)==gear);
 frame[4][3].id=oracle.light[4][3].tile=tileTerrain[TILED_S_corr];
 oracle.lit_tool=1;prepare_light(32,50);
 assert(field[4][3].fleck&&field[4][3].node[1][1].r>0&&field[py][px].lit);
 oracle.lit_tool=0;prepare_light(32,100);
 assert(light_active&&field[4][3].fleck&&!field[4][3].lit&&!field[py][px].lit);
 assert(lit_equipment(px,py,gear)==gear);
 puts("PASS hero glow requires a lit tool and clears on extinguishing");
 memset(&oracle,0,sizeof oracle);oracle.valid=1;
 prepare_light(32,0);assert(!light_active&&lit_equipment(px,py,gear)==gear);
 memset(frame,0,sizeof frame);
 for(y=0;y<H;y++)for(x=0;x<W;x++){
  frame[y][x].id=1;oracle.light[y][x]=(OracleLight){1,FX_FLOOR};
 }
 for(k=FX_LAVA;k<FX_COUNT;k++){
  oracle.light[0][0].kind=oracle.light[H-1][W-1].kind=k;
  oracle.light[0][W-1].kind=oracle.light[H-1][0].kind=k;
  prepare_light(32,0);memcpy(first,lit_tile(0,0,ground),sizeof first);
  changed=0;
  for(t=0;t<128;t++){
   prepare_light(32,50u*t);
   pixels=lit_tile(0,0,ground);
   if(memcmp(first,pixels,sizeof first))changed=1;
   for(i=0;i<256;i++)assert(pixels[i]<=0xffffff);
  }
  assert(changed);
  prepare_light(32,6400);assert(!memcmp(first,lit_tile(0,0,ground),sizeof first));
  quiet_motion=1;prepare_light(32,1);memcpy(first,lit_tile(0,0,ground),sizeof first);
  prepare_light(32,UINT_MAX);assert(!field[0][0].count&&!memcmp(first,lit_tile(0,0,ground),sizeof first));
  quiet_motion=0;
  light_mode=LIGHT_OFF;prepare_light(32,999);assert(lit_tile(0,0,ground)==ground);
  light_mode=LIGHT_FULL;
 }
 for(y=0;y<H;y++)for(x=0;x<W;x++)oracle.light[y][x].kind=FX_LAVA+(x+y)%(FX_COUNT-FX_LAVA);
 for(i=0;i<(int)(sizeof sizes/sizeof *sizes);i++){
  prepare_light(sizes[i],UINT_MAX-i);
  for(y=0;y<H;y++)for(x=0;x<W;x++){
   assert(sizes[i]>=16||!field[y][x].count);
   assert(lit_tile(x,y,ground)[0]<=0xffffff);
  }
 }
 puts("PASS lighting, all materials, motion, occlusion, stale and hidden sources, 32px equipment, F6 and crowded maps");
}

static void contact_checks(void){
 DWORD matte=pal['M'-'A'],src[256],gear[1024],before[1024],actor[256];
 const DWORD *p;
 int i,toe=13*16+4;
 memset(frame,0,sizeof frame);memset(&oracle,0,sizeof oracle);
 oracle.valid=1;light_mode=LIGHT_FULL;quiet_motion=0;
 px=py=0;frame[0][0]=(Cell){HERO_TILE,'@',1,0};
 frame[0][1]=(Cell){5,'d',0,0};oracle.count=1;
 oracle.monsters[0].uid=1;oracle.monsters[0].x=1;oracle.monsters[0].tile=5;
 frame[0][2]=(Cell){6,'$',0,0};oracle.backdrop[0][2]=6;
 for(i=0;i<256;i++)src[i]=matte;
 prepare_light(32,0);assert(lit_tile(0,0,src)==src);
 src[toe]=0;src[toe-1]=0xffb692;
 memcpy(actor,lit_tile(0,0,src),sizeof actor);
 assert(actor[toe+16]<matte&&actor[toe+16]<actor[toe+32]);
 for(i=0;i<256;i++)if(src[i]!=matte||i/16<12||i%16>=8)assert(actor[i]==src[i]);
 assert(!memcmp(actor,lit_tile(1,0,src),sizeof actor));
 p=lit_tile(2,0,src);assert(p[toe+16]<matte&&p[toe]==src[toe]);
 for(i=0;i<1024;i++)gear[i]=src[i/64*16+i%32/2];
 gear[9*32+17]=0xffcc42;memcpy(before,gear,sizeof gear);
 p=lit_equipment(0,0,gear);
 for(i=0;i<1024;i++)assert(p[i]==(gear[i]==matte?actor[i/64*16+i%32/2]:gear[i]));
 assert(!memcmp(gear,before,sizeof gear));
 light_mode=LIGHT_STILL;prepare_light(48,321);assert(!memcmp(actor,lit_tile(0,0,src),sizeof actor));
 light_mode=LIGHT_OFF;prepare_light(48,321);assert(lit_tile(0,0,src)==src&&lit_equipment(0,0,gear)==gear);
 light_mode=LIGHT_FULL;oracle.count=0;oracle.backdrop[0][2]=0;prepare_light(32,345);
 assert(lit_tile(1,0,src)==src&&lit_tile(2,0,src)==src);
 oracle.valid=0;prepare_light(32,367);assert(lit_tile(0,0,src)==src&&lit_equipment(0,0,gear)==gear);
 puts("PASS contact shadows on actor, gear and item matte, still mode and immediate removal");
}

static void impact_checks(void){
 OracleMonster *m=oracle.monsters;
 Impact *hit=&impacts[10][40],*self=&impacts[10][39];
 int n;
 reset_impacts();memset(frame,0,sizeof frame);memset(&oracle,0,sizeof oracle);
 memset(&shown,0,sizeof shown);guide=menus=quiet_motion=0;light_mode=LIGHT_FULL;
 px=39;py=10;frame[py][px]=(Cell){HERO_TILE,'@',1,0};
 frame[10][40]=(Cell){1,'g',0,0};
 oracle.valid=1;oracle.hp=15;oracle.count=1;
 m->x=40;m->y=10;m->tile=1;m->uid=7;strcpy(m->name,"goblin");
 prepare_impacts(UINT_MAX-60);assert(!impact_active);
 joined(&shown,"You miss the goblin.");prepare_impacts(UINT_MAX-55);assert(!impact_active);
 joined(&shown,"You hit the goblin!");prepare_impacts(UINT_MAX-50);
 assert(impact_active&&hit->kind==IMPACT_STEEL&&hit->dx==1&&!hit->dy);
 joined(&shown,"You hit the goblin!  The goblin misses.");
 prepare_impacts(45);assert(hit->born==UINT_MAX-50);
 for(n=1;n<=96;n++)draw_impacts(0,40,10,0,0,n);
 prepare_impacts(IMPACT_MS);assert(!impact_active);
 /* Never resolve an unnamed, off-screen or ambiguous target. */
 joined(&shown,"You hit it.");prepare_impacts(300);assert(!impact_active);
 oracle.count=2;m[1]=*m;m[1].uid=9;m[1].x=38;frame[10][38]=frame[10][40];
 joined(&shown,"You hit the goblin!");prepare_impacts(310);assert(!impact_active);
 oracle.count=1;frame[10][40].id=2;
 joined(&shown,"The magic missile hits the goblin.");prepare_impacts(320);assert(!impact_active);
 frame[10][40].id=1;prepare_impacts(330);assert(!impact_active);
 joined(&shown,"The magic missile hits the goblin!");prepare_impacts(340);
 assert(hit->kind==IMPACT_MAGIC&&!hit->dx&&!hit->dy);draw_impacts(0,40,10,0,0,32);
 m->uid++;prepare_impacts(350);assert(!impact_active);
 m->wounds=5;prepare_impacts(360);assert(!impact_active);
 m->wounds=0;prepare_impacts(370);assert(!impact_active);
 m->wounds=5;prepare_impacts(380);m->wounds=4;prepare_impacts(390);
 assert(hit->kind==IMPACT_STEEL&&!hit->dx&&!hit->dy);
 oracle.count=0;prepare_impacts(400);assert(!impact_active);
 oracle.hp--;prepare_impacts(410);assert(self->kind==IMPACT_STEEL&&!self->dx&&!self->dy);
 frame[10][39].hero=0;prepare_impacts(420);assert(!impact_active);
 frame[10][40].id=tileBlast[4*9+4];prepare_impacts(430);assert(hit->kind==IMPACT_MAGIC);
 prepare_impacts(440);assert(hit->born==430);
 frame[10][40].id=0;prepare_impacts(450);assert(!impact_active);
 for(n=0;n<6;n++){
  frame[10][40].id=tileBlast[4];prepare_impacts(500);assert(impact_active);
  switch(n){
  case 0:quiet_motion=1;break;
  case 1:light_mode=LIGHT_STILL;break;
  case 2:light_mode=LIGHT_OFF;break;
  case 3:oracle.valid=0;break;
  case 4:shown.open=1;break;
  default:reset_impacts();break;
  }
  prepare_impacts(510);assert(!impact_active);
  quiet_motion=shown.open=0;light_mode=LIGHT_FULL;oracle.valid=1;
  prepare_impacts(520);assert(!impact_active);
  frame[10][40].id=0;prepare_impacts(530);
 }
 reset_impacts();
 puts("PASS directional contact, spells, public injury bands, ambiguity, expiry, identity changes and reduced motion");
}

static void surface_checks(void){
 DWORD src[256],out[256],a[256],b[256];
 const DWORD *pixels;
 int i,t,x,y,drift=0,kind;
 LightPatch wall={0};
 memset(frame,0,sizeof frame);memset(&oracle,0,sizeof oracle);
 oracle.valid=1;quiet_motion=0;light_mode=LIGHT_FULL;
 /* Only the shared edge between two matching displayed tiles dissolves.
    Unknown neighbors and stale tile identities keep their own borders. */
 for(y=0;y<2;y++)for(x=0;x<2;x++){
  frame[y][x].id=3;oracle.light[y][x]=(OracleLight){3,FX_WATER};
 }
 prepare_light(32,0);
 assert(banks(0,0,FX_WATER)==(BANK_N|BANK_W));
 assert(banks(1,1,FX_WATER)==(BANK_S|BANK_E));
 assert(!at_bank(15,8,banks(0,0,FX_WATER)));
 frame[0][1].id=5;prepare_light(32,0);
 assert(at_bank(15,8,banks(0,0,FX_WATER))&&!field[0][1].kind);
 /* A directional light grazes only the facing edges of the brick.
    Test both axes, reverse the light and keep the black joints. */
 for(i=0;i<256;i++)src[i]=(i%16&&i/16&&i%16<15&&i/16<15)?0x404050:0;
 for(i=0;i<4;i++){
  int dx=i==0?1:i==1?-1:0,dy=i==2?1:i==3?-1:0;
  int near=8*16+8,far=near;
  memset(&wall,0,sizeof wall);
  wall.node[1+dy][1+dx].b=178;
  for(t=0;t<256;t++)out[t]=src[t]?0x6388cd:0;
  wall_light(&wall,src,out);
  near+=dx>0?6:dx<0?-7:dy>0?96:-112;
  far-=dx>0?7:dx<0?-6:dy>0?112:-96;
  assert(out[near]>out[8*16+8]&&out[far]<out[8*16+8]);
  for(t=0;t<256;t++)if(!src[t])assert(!out[t]);
 }
 /* A dry fountain stone and a crystal stay solid. Liquid, ice and
    reflected dust animate only where published. */
 assert(fountain_pixel(0,0,3,12,8)==0);
 assert(fountain_pixel(0x999999,0xff0000,2,13,15)==0x999999);
 assert(current_pixel(0xffffff,0x00b6ff,5,8,4,0)==0xffffff);
 for(i=0;i<256;i++)src[i]=pal['M'-'A'];
 memset(&oracle,0,sizeof oracle);oracle.valid=1;
 for(y=0;y<5;y++)for(x=0;x<5;x++){
  frame[y][x].id=3;oracle.light[y][x]=(OracleLight){3,FX_FLOOR};
 }
 oracle.light[2][2].kind=FX_FOUNTAIN;
 for(t=0;t<128;t++){
  prepare_light(32,50u*t);
  for(y=0;y<5;y++)for(x=0;x<5;x++)if(x!=2||y!=2){
   LightPatch *q=&field[y][x];
   if(q->count)assert(q->lit&&q->kind==FX_FLOOR);
   drift+=q->count;
  }
 }
 assert(drift>0);
 for(kind=FX_LAVA;kind<=FX_ICE;kind++){
  oracle.light[2][2].kind=kind;
  light_mode=LIGHT_STILL;prepare_light(48,100);
  memcpy(a,lit_tile(2,2,src),sizeof a);
  prepare_light(48,725);assert(!memcmp(a,lit_tile(2,2,src),sizeof a));
  for(y=0;y<5;y++)for(x=0;x<5;x++)assert(!field[y][x].count);
  light_mode=LIGHT_FULL;prepare_light(16,0);memcpy(a,lit_tile(2,2,src),sizeof a);
  prepare_light(96,0);memcpy(b,lit_tile(2,2,src),sizeof b);
  assert(!memcmp(a,b,sizeof a));
  for(t=0;t<128;t++){
   prepare_light(32,50u*t);pixels=lit_tile(2,2,src);
   for(i=0;i<256;i++)assert(pixels[i]<=0xffffff);
  }
 }
 puts("PASS connecting banks, animated liquids, frost, fountain stone, dust, four wall directions and zoom consistency");
}

int main(void){
 bow_check();
 set_codepage(437);buffers();layouts();snapshots();inventories();sheets_check();targeting();controls();wound_checks();arcana_checks();lighting_checks();corridor_checks();floor_checks();
 cover_checks();sight_checks();contact_checks();impact_checks();surface_checks();
 puts("PASS: 1,659 target positions, help auto-repeat, 35 size / zoom combinations, combat lengths 79–512, prompts, ground icons, 42 inventory and 42 pickup layouts, selection, nested menus, fit, scrolling, 255-row console, partial reads, stale cells, key queue, 50,000 cursor writes");
}
'''
with tempfile.TemporaryDirectory() as d:
 f=Path(d)/'test.c'
 f.write_text(mock+v[v.index('#define W 79'):v.index('static void window_failure')]+test)
 extra=['-fsanitize=address,undefined','-fno-sanitize-recover=all','-no-pie','-g'] if '--sanitize' in sys.argv else []
 subprocess.run(['gcc','-std=c11','-O1',*extra,'-I'+str(here),str(f),'-lm','-o',d+'/test'],check=True)
 subprocess.run([d+'/test'],check=True)

