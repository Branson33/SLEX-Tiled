"""SLEX Tiled keyboard integration tests, run with Python 3 and GCC on POSIX.

python3 tiles/test_keyrelay.py [path/to/unpatched/tree] [--sanitize]

Use the bundled source archive by default. Apply the production keyboard
patches in a temporary directory, then compile the actual C keyboard handlers
and renderer relay together. Win32 layout translation and console I/O are
stand-ins. These tests do not require or simulate a live Windows desktop.
"""
import argparse
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HANDLERS = ('nhdefkey', 'nh340key', 'nhraykey')
FILES = ('sys/share/pcmain.c', 'src/cmd.c', 'src/decl.c', 'include/objclass.h',
         'sys/winnt/nttty.c') + tuple('sys/winnt/' + h + '.c' for h in HANDLERS)


def sources(tmp, tree):
    if tree:
        files = {name:(tree/name).read_bytes() for name in FILES}
    else:
        with zipfile.ZipFile(HERE.parent/'SLASHEM-Extended-master.zip') as archive:
            files = {name:archive.read(next(path for path in archive.namelist()
                                           if path.endswith('/'+name))) for name in FILES}
    for name, value in files.items():
        (tmp/name).parent.mkdir(parents=True, exist_ok=True)
        (tmp/name).write_bytes(value)
    subprocess.run([sys.executable, '-B', HERE.parent/'hooks.py'], cwd=tmp, check=True)
    return {name:(tmp/name).read_text('latin1') for name in files}


def bindings(files):
    """Include conditional bindings (wizard, suspend, QWERTZ, server etc.)."""
    source = re.sub(r'/\*.*?\*/', '', files['src/cmd.c'], flags=re.S)
    body = source.split('init_bind_list(void)\n{', 1)[1].split('\n}', 1)[0]
    symbols = dict(re.findall(r"^#define\s+(\w+_SYM)\s+('[^\n]+?')",
                              files['include/objclass.h'], re.M))
    rows = re.findall(r'bind_key\(\s*(.*?)\s*,\s*"([^"]+)"\s*\)', body)
    if not rows or len(rows) != body.count('bind_key('):
        raise ValueError('Review new key syntax in init_bind_list')
    keys = [symbols.get(key, key) for key,_ in rows]
    # Validate C constant syntax before using a source-derived expression.
    pattern = r"(?:[MC]\('(?:\\.|[^'\\])'\)|'(?:\\.|[^'\\])')"
    if any(not re.fullmatch(pattern, key) for key in keys):
        raise ValueError([key for key in keys if not re.fullmatch(pattern, key)])
    for command in ["(foo = readchar()) == 'n'", "foo >= '0' && foo <= '9'",
                    "multi = 10 * multi + foo - '0'"]:
        if command not in source:
            raise ValueError('Review count handling')
    if '"47896321><"' not in files['src/decl.c'] or '"hykulnjb><"' not in files['src/decl.c']:
        raise ValueError('Review keypad direction mapping')
    for mode in (0,1):
        if f'iflags.num_pad, {mode},' not in files['sys/winnt/nttty.c']:
            raise ValueError('Review CheckInput mode selection')
    return keys


MOCK = r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <ctype.h>
#define __declspec(x)
#define __stdcall
#define TRUE 1
#define FALSE 0
#define C(c) ((c)&31)
#define M(c) ((c)|128)
typedef unsigned char BYTE,uchar,boolean;
typedef unsigned short WORD,WCHAR;
typedef unsigned int UINT,DWORD;
typedef char CHAR;
typedef intptr_t LPARAM;
typedef int HANDLE;
typedef struct { int x,y; } coord;
typedef struct { int bKeyDown; WORD wRepeatCount,wVirtualKeyCode,wVirtualScanCode;
 union {WCHAR UnicodeChar;char AsciiChar;} uChar; DWORD dwControlKeyState; } KEY_EVENT_RECORD;
typedef struct { WORD EventType; union { KEY_EVENT_RECORD KeyEvent;
 struct {struct {short X,Y;} dwMousePosition; DWORD dwButtonState,dwEventFlags;} MouseEvent;} Event;
} INPUT_RECORD;
enum { KEY_EVENT=1,MOUSE_EVENT=2,MOUSEMASK=3,LEFTBUTTON=1,RIGHTBUTTON=2,CLICK_1=1,CLICK_2=2 };
enum { VK_SHIFT=16,VK_CONTROL,VK_MENU,VK_CAPITAL=20,VK_LEFT=37,VK_UP,VK_RIGHT,VK_DOWN,
 VK_LWIN=91,VK_RWIN,VK_NUMLOCK=144,VK_SCROLL,VK_LCONTROL=162,VK_RCONTROL,VK_LMENU,VK_RMENU };
enum { RIGHT_ALT_PRESSED=1,LEFT_ALT_PRESSED=2,RIGHT_CTRL_PRESSED=4,LEFT_CTRL_PRESSED=8,
 SHIFT_PRESSED=16,NUMLOCK_ON=32,SCROLLLOCK_ON=64,CAPSLOCK_ON=128,ENHANCED_KEY=256 };
#define MapVirtualKey(k,t) ((k)<128?(k):0)
#define GetVersion() 10
#define WaitForSingleObject(h,t) assert(end>start)
#define ReadConsole(...) abort()
#define WriteConsoleInput(...) abort()
#define ToAscii(...) (abort(),0)
#define GetNumberOfConsoleInputEvents(h,n) (*(n)=end-start,1)
static HANDLE in=123;
static BYTE physical[256];
static INPUT_RECORD queue[256], bogus_key;
static int start,end,error,blocked,short_write,no_keyboard,total;
static void slex_trace(const char *s){ assert(s && *s);error++; }
static int GetKeyboardState(BYTE *dest){memcpy(dest,physical,256);return !no_keyboard;}
static int WriteConsoleInputW(HANDLE h, INPUT_RECORD *r, DWORD n, DWORD *done){
 assert(h==in && n==2 && end+2<=256 && r[0].EventType==KEY_EVENT);
 assert(r[0].Event.KeyEvent.bKeyDown && !r[1].Event.KeyEvent.bKeyDown);
 assert(r[0].Event.KeyEvent.wRepeatCount==1 && r[1].Event.KeyEvent.wRepeatCount==1);
 assert(r[0].Event.KeyEvent.wVirtualKeyCode==r[1].Event.KeyEvent.wVirtualKeyCode);
 if(blocked)return 0;
 if(short_write){*done=1;return 1;}
 queue[end++]=r[0];queue[end++]=r[1];*done=n;return 1;
}
static int PeekConsoleInput(HANDLE h,INPUT_RECORD *r,DWORD n,DWORD *done){
 assert(h==in && n==1); *done=0;
 if(start<end){*r=queue[start];*done=1;}
 return 1;
}
static int ReadConsoleInput(HANDLE h,INPUT_RECORD *r,DWORD n,DWORD *done){
 PeekConsoleInput(h,r,n,done);assert(*done);start++;return 1;
}
static const char base[]="1234567890-=qwertyuiop[]\\asdfghjkl;'zxcvbnm,./` ";
static const char upper[]="!@#$%^&*()_+QWERTYUIOP{}|ASDFGHJKL:\"ZXCVBNM<>?~ ";
static const unsigned char vkeys[]="1234567890\xbd\xbb" "QWERTYUIOP\xdb\xdd\xdc"
 "ASDFGHJKL\xba\xde" "ZXCVBNM\xbc\xbe\xbf\xc0 ";
static int layout;
static int ToUnicode(UINT vk,WORD sc,BYTE *s,WCHAR *out,int size,UINT flags){
 int i,shift=!!(s[VK_SHIFT]&128);
 assert(size>=2 && !flags);
 if(layout==1 && (s[VK_MENU]&128) && (s[VK_CONTROL]&128)){
  if(vk=='Q'){out[0]='@';return 1;}
  if(vk=='7'){out[0]='{';return 1;}
 }
 if(layout==2){out[0]='^';return -1;}
 if(layout==3){out[0]='^';out[1]='.';return 2;}
 if(layout==4){out[0]=0x20ac;return 1;}
 if(layout==5){out[0]='z';return 1;}
 if((s[VK_MENU]&128)||(s[VK_CONTROL]&128))return 0;
 if((s[VK_CAPITAL]&1) && vk>='A' && vk<='Z')shift=!shift;
 for(i=0;vkeys[i];i++)if(vkeys[i]==vk){out[0]=shift?upper[i]:base[i];return 1;}
 if(vk==0x6a||vk==0x6f){out[0]=vk==0x6a?'*':'/';return 1;}
 return 0;
}
#include "keyrelay.h"
'''

TEST = r'''
#define SHIFT 1
#define CTRL 2
#define ALT 4
#define ALTGR 8
#define CAPS 16
#define NUM 32
#define RCTRL 64
#define RALT 128
static int mode,num,seen[256];
static void press(UINT vk, int mods, LPARAM lp){
 memset(physical,0,sizeof physical);
 if(mods&256)physical[VK_LWIN]=128;
 if(mods&512)physical[VK_RWIN]=128;
 if(mods&SHIFT)physical[VK_SHIFT]=128;
 if(mods&(CTRL|ALTGR))physical[VK_CONTROL]=physical[VK_LCONTROL]=128;
 if(mods&RCTRL)physical[VK_CONTROL]=physical[VK_RCONTROL]=128;
 if(mods&ALT)physical[VK_MENU]=physical[VK_LMENU]=128;
 if(mods&(ALTGR|RALT))physical[VK_MENU]=physical[VK_RMENU]=128;
 if(mods&CAPS)physical[VK_CAPITAL]=1;
 if(mods&NUM)physical[VK_NUMLOCK]=1;
 sendkey(vk,lp);
}
static void expect(int want){
 DWORD count=0;coord xy;
 int mod=0,got;
 assert(NHkbhit(in,&ir));
 iflags.num_pad=num;
 got=slex_key_direction(CheckInput(in,&ir,&count,num,mode,&mod,&xy));
 if(got!=want){
  fprintf(stderr,"Mode %d numpad %d VK %x scan %x expected %d got %d\n",
   mode,num,ir.Event.KeyEvent.wVirtualKeyCode,ir.Event.KeyEvent.wVirtualScanCode,want,got);
  abort();
 }
 assert(got>=0 && got<=255);seen[got]=1;total++;
}
static void drain(void){
 INPUT_RECORD ir;assert(!NHkbhit(in,&ir));assert(start==end);start=end=0;
}
static void one(UINT vk,int mods,LPARAM lp,int want){
 press(vk,mods,lp);expect(want);drain();
}
static void alphabet(void){
 int i,ch;
 assert(strlen(base)==strlen(upper) && strlen(base)==strlen((const char*)vkeys));
 for(i=0;vkeys[i];i++){
  one(vkeys[i],0,0,base[i]);
  one(vkeys[i],SHIFT,0,upper[i]);
 }
 for(ch=32;ch<=126;ch++)assert(seen[ch]);
 for(ch='A';ch<='Z';ch++){
  one(ch,CAPS,0,ch);one(ch,CAPS|SHIFT,0,ch+32);
  one(ch,CTRL,0,C(ch)==13?10:C(ch));one(ch,RCTRL,0,C(ch)==13?10:C(ch));
  if(mode || !RAY){
   one(ch,ALT,0,M(ch+32));one(ch,RALT,0,M(ch+32));
   one(ch,SHIFT|ALT,0,M(ch));
  }
 }
 if(mode || !RAY){
  one('2',ALT,0,M('2'));one(0xbf,ALT,0,M('?'));one(0xbf,ALT|SHIFT,0,M('?'));
 }
 one(27,0,0,27);one(13,0,0,10);one(13,0,1L<<24,10);
 one(9,0,0,9);one(8,0,0,8);one(0x6a,0,0,'*');one(0x6f,0,0,'/');
 for(ch=32;ch<=126;ch++)one(0xe7,0,(LPARAM)ch<<16,ch);
 for(ch='A';ch<='Z';ch++){
  press(ch,256|SHIFT,0);press(ch,512,0);press(ch,RCTRL|ALT,0);drain();
 }
 layout=1;one('7',RCTRL|ALT,0,'{');one('Q',ALTGR,0,'@');one('7',CTRL|ALT,0,'{');
 press('S',ALTGR,0);drain(); /* no mapping, never Meta+S */
 layout=0;press('Q',ALTGR,0);drain(); /* no unintended quit */
 layout=2;press(0xdd,0,0);drain();
 layout=3;press(0xbe,0,0);expect('^');expect('.');drain();
 layout=4;press('E',ALTGR,0);drain();
 layout=5;one('Y',0,0,'z');
 layout=0;
}
static void directions(void){
 static const BYTE navigation[]={36,38,33,109,37,12,39,107,35,40,34,45,46};
 static const BYTE physical_pad[]={103,104,105,109,100,101,102,107,97,98,99,96,110};
 static const char text[]="789-456+1230.";
 static const char vi[]="ykumhgl+bjni.";
 static const char shiftvi[]="YKU\020HGLPBJNI:";
 static const char ctrlvi[]="\031\013\025\020\010g\014\020\002\012\016\011:";
 int i,mod,lock,expected,key;
 for(i=0;i<13;i++)for(mod=0;mod<=2;mod++)for(lock=0;lock<=1;lock++){
  key=text[i];
  expected=(mod==1?shiftvi:mod==2?ctrlvi:vi)[i];
  if(num && isdigit(key) && (DEFAULT_KEYS || (key!='5' && key!='0')))
   expected=mod==1?M(key):key;
  if(!mode && RAY)expected=key;
  one(physical_pad[i],mod|lock*NUM,(LPARAM)(i+0x47)<<16,expected);
  one(navigation[i],mod|lock*NUM,(1L<<24)|((LPARAM)(i+0x47)<<16),expected);
  one(navigation[i],mod|lock*NUM,0,expected);
 }
}
static void sequences(void){
 const char *p;
 const char *script=num?"n223s,iI #adjust\n":"223s,iI #adjust\n";
 for(p=script;*p;p++){
  const char *q;
  if(*p=='\n')press(13,0,0);
  else if((q=strchr(base,*p)))press(vkeys[q-base],0,0);
  else {q=strchr(upper,*p);assert(q);press(vkeys[q-upper],SHIFT,0);}
 }
 for(p=script;*p;p++)expect(*p);
 drain();
 press('A',0,0);press('A',0,1L<<30);press('A',0,0);
 assert(end==4);expect('a');expect('a');drain();
 one('A',0,1L<<30,'a');
 press(16,0,0);press(VK_MENU,0,0);press(VK_CONTROL,0,0);
 press(0x71,0,0);press(0,0,0);press(300,0,0);drain();
}
int main(void){
 size_t j;
 for(mode=0;mode<=1;mode++)for(num=0;num<=1;num++){
  sdir="hykulnjb><";
  memset(seen,0,sizeof seen); alphabet();directions();sequences();
  sdir="hzkulnjb><";
  one('Y',0,0,'y');one('Z',0,0,'z');
  one(0x67,0,0,(num || (!mode && RAY))?'7':'z');
  if(!num && (mode || !RAY)){
   one(36,SHIFT,0,'Z');one(36,CTRL,0,C('z'));
  }
  if(mode || !RAY)for(j=0;j<sizeof(required)/sizeof(required[0]);j++){
   if(!seen[required[j]]){fprintf(stderr,"Untested binding %d\n",required[j]);return 2;}
  }
 }
 blocked=1;press('I',0,0);blocked=0;assert(error==1);
 short_write=1;press('I',0,0);short_write=0;assert(error==2);
 no_keyboard=1;press('I',0,0);no_keyboard=0;assert(error==3);
 drain();
 printf("%s passed %d delivered bytes\n",NAME,total);
 return 0;
}
'''


def run(tmp, files, flags):
    keys = bindings(files)
    print(f'Checking {len(keys)} bind_key calls including conditional bindings', flush=True)
    for handler in HANDLERS:
        dll = files[f'sys/winnt/{handler}.c']
        body = dll[dll.index('#define KEYPADLO'):dll.index('SourceWhere(buf)')]
        body = body[:body.rindex('int __declspec(dllexport) __stdcall')]
        tty = files['sys/winnt/nttty.c']
        helper = tty[tty.index('static int slex_key_direction'):tty.index('int\ntgetch()')]
        setup = ('static const char *sdir; static struct {int num_pad;} iflags;\n'
                 'static INPUT_RECORD ir;\n' + helper + f'#define NAME "{handler}"\n'
                 f'#define RAY {int(handler=="nhraykey")}\n'
                 f'#define DEFAULT_KEYS {int(handler=="nhdefkey")}\n'
                 'static const BYTE required[]={' + ','.join(keys) + '};\n')
        (tmp/'keys.c').write_text(MOCK + setup + body + TEST, encoding='latin1')
        subprocess.run(['gcc', '-std=gnu89', '-O1', *flags, '-I'+str(HERE),
                        'keys.c', '-o', 'keys'], check=True, cwd=tmp)
        subprocess.run([tmp/'keys'], check=True, cwd=tmp)
    print('PASS all keyboard handlers, command and prompt paths, keypad and NumLock, '
          'layout, modified keys, count and menu sequences, held keys and write failures.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tree', nargs='?', type=Path)
    parser.add_argument('--sanitize', action='store_true')
    args = parser.parse_args()
    flags = ['-fsanitize=address,undefined', '-fno-omit-frame-pointer',
             '-fno-sanitize-recover=all', '-no-pie'] if args.sanitize else []
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(tmp), sources(Path(tmp), args.tree), flags)
