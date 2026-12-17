"""Test the 1.3 hub without running downloaded software or a Windows VM.

python3 Source/test_launcher.py 'SLEX Tiled.exe' [--sanitize]
GCC executes the production path, channel, withdrawal, process, progress and refresh
functions with substitute operating system calls. Optionally inspect a linked PE.
"""
import argparse,hashlib
from pathlib import Path
import struct
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent

HEADER=r'''
#include <stdio.h>
#include <stdint.h>
#include <wchar.h>
#include <string.h>
#include <stdlib.h>
#include <assert.h>
#define CLIENT_SHA256 "0000000000000000000000000000000000000000000000000000000000000000"
#define GetDlgItem(a,b) (b)
typedef struct {int DeleteFile;} FILE_DISPOSITION_INFO;
enum { DELETE=4,FileDispositionInfo=13 };
typedef wchar_t WCHAR;
typedef unsigned long DWORD;
typedef unsigned int UINT;
typedef unsigned char BYTE;
typedef int HICON,HFONT,HBRUSH,HWND,COLORREF,INT_PTR;
typedef int *HANDLE;
typedef long long LONGLONG;
typedef struct {LONGLONG QuadPart;} LARGE_INTEGER;
typedef struct {DWORD size;void *unused;int inherit;} SECURITY_ATTRIBUTES;
typedef struct {DWORD cb,dwFlags;HANDLE hStdInput,hStdOutput,hStdError;} STARTUPINFOW;
typedef struct {HANDLE hProcess,hThread;int dwProcessId;} PROCESS_INFORMATION;
#define INVALID_HANDLE_VALUE ((int*)-1)
#define TRUE 1
#define FALSE 0
#define RGB(a,b,c) a
enum { GENERIC_READ=1,GENERIC_WRITE=2, FILE_SHARE_READ=1,FILE_SHARE_WRITE=2,
    FILE_SHARE_DELETE=4, FILE_ATTRIBUTE_NORMAL, OPEN_EXISTING, CREATE_ALWAYS,
    CREATE_NEW, FILE_BEGIN, ERROR_FILE_NOT_FOUND=2,ERROR_PATH_NOT_FOUND,
    ERROR_BAD_LENGTH,ERROR_BAD_PATHNAME,IDYES=6,MB_ICONERROR=1,MB_OK=2,
    MB_ICONWARNING=4,MB_YESNO=8,MB_DEFBUTTON2=16, CP_UTF8=65001,EM_SETSEL,
    EM_SCROLLCARET, CREATE_NO_WINDOW=0x8000000,STARTF_USESTDHANDLES=0x100,
    SW_SHOWNORMAL,SW_MINIMIZE,SW_RESTORE, WAIT_TIMEOUT=258 };
#define InvalidateRect(...)
#define EnableWindow(...)
#define SendMessageW(...)
#define AllowSetForegroundWindow(...)
#define ShowWindow(...)
#define GetCommandLineW() L"\"C:\\Game & Ω\\SLEX Tiled.exe\" -u \"Player One\""
static int files[20],deny,reply,consents,alerts,online,starts,collision,problem,wait,result;
#define ID "20261217-080749-b7a8d895-bd1aba"
static char *pointer,*trialfile,*withdrawals,*baseid,*chan,*basechan,*instchan,sha[64],output[32768];
static int corrupt,invalidquery;
static wchar_t nextcmd[128];
#define ID2 "20261218-080749-b7a8d895-bd1aba"
static WCHAR captured[32780],openedpath[32768];
static const char *content;static size_t indexpos;
static DWORD GetLastError(void){return deny?5:ERROR_FILE_NOT_FOUND;}
static int MessageBoxW(HWND w,const WCHAR *text,const WCHAR *title,int flags){
 if(flags&MB_YESNO){assert(flags&MB_DEFBUTTON2);consents++;return reply;}
 alerts++;return 0;
}
static HANDLE CreateFileW(const WCHAR *path,DWORD access,DWORD share,
    SECURITY_ATTRIBUTES *sa,int style,int flags,void *unused){
 indexpos=0;
 if(!wcscmp(path,L"Releases\\CURRENT"))content=deny?NULL:pointer;
 else if(wcsstr(path,L"\\Revision.txt"))content=sha;
 else if(!wcscmp(path,L"Releases\\PENDING"))content=trialfile;
 else if(!wcscmp(path,L"Releases\\WITHDRAWN"))content=withdrawals;
 else if(!wcscmp(path,L"Games\\original\\SLEX\\BuildId.txt"))content=baseid;
 else if(!wcscmp(path,L"Releases\\CHANNEL"))content=chan;
 else if(!wcscmp(path,L"Games\\original\\SLEX\\Channel.txt"))content=basechan;
 else if(wcsstr(path,L"\\Channel.txt"))content=instchan;
 else if(!wcscmp(path,L"Client\\Update.ps1")){
  assert(access==GENERIC_READ&&share==FILE_SHARE_READ&&style==OPEN_EXISTING);
  content="client";
 }else if(!wcscmp(path,L"NUL")){
  assert(sa->inherit);return files+3;
 }else if(!wcscmp(path,L"Update.log")){
  if(access==GENERIC_WRITE){
   assert(sa->inherit && style==CREATE_ALWAYS && share==FILE_SHARE_READ);
   if(collision)return INVALID_HANDLE_VALUE;
   output[0]=0;return files+4;
  }
  assert(share&FILE_SHARE_WRITE);content=output;
 }else abort();
 return content?files+1:INVALID_HANDLE_VALUE;
}
static int ReadFile(HANDLE f,void *buf,DWORD n,DWORD *used,void *o){
 size_t m=strlen(content)-indexpos;if(m>n)m=n;
 assert(f==files+1);memcpy(buf,content+indexpos,m);*used=m;return 1;
}
static int SetFileInformationByHandle(HANDLE f,int k,FILE_DISPOSITION_INFO *d,DWORD n){
 assert(f==files+1 && content==trialfile && k==FileDispositionInfo && d->DeleteFile);
 trialfile=NULL;return 1;
}
static int CryptHashCertificate2(const WCHAR *alg,int flags,void *unused,BYTE *buf,DWORD n,BYTE *out,DWORD *used){
 assert(!wcscmp(alg,L"SHA256")&&n==6&&!memcmp(buf,"client",6)&&*used==32);
 memset(out,0,32);out[31]=(BYTE)corrupt;return 1;
}
static int SetFilePointerEx(HANDLE f,LARGE_INTEGER p,void *o,int which){
 assert(f==files+1);indexpos=p.QuadPart;return 1;
}
static int GetFileSizeEx(HANDLE f,LARGE_INTEGER *p){
 assert(f==files+1);p->QuadPart=strlen(content);return 1;
}
static void CloseHandle(HANDLE h){assert(h>=files&&h<files+20);++*h;}
static unsigned int GetSystemDirectoryW(WCHAR *buf,DWORD n){
 wcscpy(buf,L"C:\\Windows\\System32");return wcslen(buf);
}
static int CreateProcessW(const WCHAR *exe,WCHAR *cmd,void *a,void *b,
     int inherit,DWORD flags,void *env,const WCHAR *dir,STARTUPINFOW *s,PROCESS_INFORMATION *p){
 assert(s->cb==sizeof *s);
 if(inherit){
  ++online;
  assert(!wcscmp(exe,L"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe"));
  const WCHAR *stub=L"powershell.exe -NoProfile -NonInteractive -ExecutionPolicy RemoteSigned -File .\\Client\\Update.ps1 -Action ";
  assert(!wcsncmp(cmd,stub,wcslen(stub)) && !wcscmp(cmd+wcslen(stub),nextcmd));
  assert(!wcscmp(dir,L"C:\\Game & Ω\\"));
  assert(flags==CREATE_NO_WINDOW && s->dwFlags==STARTF_USESTDHANDLES);
  assert(s->hStdInput==files+3&&s->hStdOutput==files+4&&s->hStdError==files+4);
 }else{
  ++starts;
  assert(!flags && !wcscmp(cmd,GetCommandLineW()));
  if(!pointer)assert(!wcscmp(dir,L"C:\\Game & Ω\\Games\\original\\SLEX"));
  else assert(!wcscmp(dir,L"C:\\Game & Ω\\Games\\20261217-080749-b7a8d895-bd1aba\\SLEX"));
  assert(!wcsncmp(exe,dir,wcslen(dir))&&!wcscmp(exe+wcslen(dir),L"\\SLEX Tiled.exe"));
 }
 if(problem)return 0;
 cmd[0]=0;p->hProcess=files+5;p->hThread=files+6;return 1;
}
static int MultiByteToWideChar(int cp,int flags,const char *text,int n,WCHAR *dest,int max){
 assert(cp==CP_UTF8&&max>=n);for(int i=0;i<n;++i)dest[i]=text[i];return n;
}
static int ShellExecuteW(HWND w,const WCHAR *action,const WCHAR *f,void *a,const WCHAR *d,int mode){
 wcscpy(openedpath,f);return 33;
}
static void GetWindowTextW(HWND w,WCHAR *out,int n){wcsncpy(out,captured,n-1);out[n-1]=0;}
static void SetWindowTextW(HWND w,const WCHAR *s){if(w==0)wcscpy(captured,s);}
static int WaitForSingleObject(HANDLE f,int n){assert(f==files+5&&!n);return wait;}
static int GetExitCodeProcess(HANDLE f,DWORD *code){assert(f==files+5);*code=result;return !invalidquery;}
'''

CASES=r'''
int main(void){
 WCHAR id[42];
 char damaged[]=ID;
 wcscpy(root,L"C:\\Game & Ω\\");
 strcpy(sha,"13efc660e71721074e77677bb09cd9dacef52611\n");
 assert(parse_id("original\r\n",10,id));
 assert(parse_id(ID,31,id));
 assert(!parse_id("original\0",9,id));
 assert(!parse_id("original\n.",10,id));
 assert(!parse_id(ID "\n\n",33,id));
 for(int i=0;i<31;++i){
  char saved=damaged[i];
  for(int c=0;c<256;c++){
   damaged[i]=(char)c;
   int ok=(i==8||i==15||i==24)?c=='-':(c>='0'&&c<='9')||(i>15&&c>='a'&&c<='f');
   assert(parse_id(damaged,31,id)==ok);
  }
  damaged[i]=saved;
 }
 assert(channel()==0);
 basechan="stable\n";assert(channel()==0);
 basechan="experimental\r\n";assert(channel()==1);
 chan="stable\n";assert(channel()==0);
 chan="stable\n\n";assert(channel()<0);
 chan=NULL;basechan="unknown";assert(channel()<0);
 basechan="experimental\n";instchan="stable\n";
 refresh();assert(valid&&!blocked&&!wcscmp(build_label,L"Original  /  13efc660e717"));
 assert(experimental==1&&active_source==1);
 play();play();action(ONLINE);assert(busy==PLAY&&starts==1&&!online&&!consents);
 poll();assert(!busy);
 deny=1;play();action(ONLINE);assert(!valid&&!busy&&starts==1&&!consents);deny=0;
 pointer="../other";play();assert(!valid&&starts==1);
 pointer=ID "\r\n";play();assert(starts==2&&valid&&experimental==1&&active_source==0);
 assert(!wcscmp(build_label,L"2026-12-17 08:07 UTC  /  13efc660e717"));poll();
 wcscpy(nextcmd,L"Update");action(ONLINE);assert(online==1 && busy==ONLINE);
 action(ONLINE);play();assert(online==1&&starts==2);
 strcpy(output,"Checking release\n13efc660e717  New art\n");wait=WAIT_TIMEOUT;poll();
 assert(busy==ONLINE&&!wcscmp(captured,L"Checking release\r\n13efc660e717  New art"));
 memset(output,'c',30000);strcpy(output+30000,"\nLast 1\nLast 2\n");wait=0;
 pointer=NULL;poll();assert(!busy&&!wcscmp(selected,L"original")&&!wcscmp(captured,L"Last 1\r\nLast 2"));
 collision=1;action(ONLINE);assert(!busy&&online==1&&alerts==1);collision=0;
 problem=1;action(ONLINE);assert(!busy&&alerts==2&&online==2);problem=0;
 corrupt=1;action(ONLINE);assert(!busy&&alerts==3&&online==2);corrupt=0;
 result=1;action(ONLINE);strcpy(output,"No network\n");poll();
 assert(!busy&&accent==BAD&&online==3&&!wcscmp(captured,L"No network"));
 result=0;action(ONLINE);pointer=ID;strcpy(output,"Ready\n");poll();
 assert(!busy&&accent==MINT&&online==4&&!wcscmp(selected,L"20261217-080749-b7a8d895-bd1aba"));
 assert(files[3]==4 && files[4]==4 && files[5]==5 && files[6]==5);
 show_log();assert(!wcscmp(openedpath,L"C:\\Game & Ω\\Update.log"));

 /* Official package defaults to Stable. Opt in, return, reject malformed. */
 basechan="stable\n";
 wcscpy(nextcmd,L"Channel");action(CHANNEL);assert(consents==1&&!busy&&online==4);
 reply=IDYES;action(CHANNEL);assert(consents==2&&busy==CHANNEL);
 chan="experimental\r\n";poll();assert(experimental==1&&!busy);
 action(CHANNEL);assert(consents==2&&busy==CHANNEL);
 chan="stable\n";poll();assert(experimental==0&&!busy);
 chan="EXPLOIT";action(ONLINE);assert(!busy&&experimental<0);
 chan=NULL;wcscpy(nextcmd,L"Rollback");action(ROLLBACK);assert(busy==ROLLBACK);
 pointer=NULL;poll();assert(!busy);
 withdrawals="\n";refresh();assert(!blocked);
 withdrawals="\r\n";refresh();assert(!blocked);
 /* Explicit withdrawal applies to the real ID of a bundled download. */
 baseid=ID "\n";withdrawals=ID2 "\n" ID "\r\n";play();assert(!busy&&blocked==1);
 pointer=ID;play();assert(!busy&&blocked==1);
 withdrawals="damaged";play();assert(!busy&&blocked==-1);
 pointer=NULL;withdrawals=ID2 "\n";play();assert(busy==PLAY&&!blocked);poll();
 withdrawals="original";play();assert(!busy&&blocked==1);
 wcscpy(nextcmd,L"Update");action(ONLINE);assert(busy==ONLINE);withdrawals="";poll();
 result=1;action(ONLINE);strcpy(output,"PSSecurityException\r\n");poll();
 assert(!busy&&wcsstr(state,L"policy blocked"));
 /* Only same-ID first-run failures trigger a recovery. */
 pointer=ID;trialfile=ID2;result=77;play();poll();assert(!busy&&trialfile);
 trialfile=NULL;play();poll();assert(!busy);
 trialfile=ID;play();trialfile=ID2;poll();assert(!busy&&trialfile);
 trialfile=ID;play();pointer=ID2;poll();assert(!busy&&trialfile);
 pointer=ID;trialfile=ID;result=1223;play();poll();assert(!busy&&trialfile);
 result=1;invalidquery=1;play();poll();assert(!busy&&trialfile);invalidquery=0;
 result=0;play();poll();assert(!busy&&!trialfile);
 result=5;play();poll();assert(!busy);
 trialfile=ID "\n";wcscpy(nextcmd,L"Recover -FailedId 20261217-080749-b7a8d895-bd1aba");
 play();poll();assert(busy==RECOVER);
 result=0;pointer=NULL;trialfile=NULL;poll();assert(!busy&&valid&&!blocked&&!wcscmp(selected,L"original"));
 printf("PASS native launcher mock. 7936 ID byte cases, offline Play, channels, cached withdrawals, rollback, first-launch recovery, script digest gate, exclusive logs and hidden PowerShell process.\n");
}
'''

def mock(sanitize):
    source=(HERE/'launcher.c').read_text()
    with tempfile.TemporaryDirectory() as tmp:
        c=Path(tmp)/'mock.c'; exe=Path(tmp)/'hub'
        c.write_text(HEADER+source[source.index('#define TITLE'):source.index('static HFONT face(')]+CASES)
        extra=['-no-pie','-fsanitize=address,undefined','-fno-sanitize-recover=all'] if sanitize else []
        subprocess.run(['gcc','-std=c11','-O1',*extra,str(c),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)

def verify(path):
    data=path.read_bytes()
    pos=struct.unpack_from('<I',data,60)[0]
    assert data[pos:pos+4]==b'PE\0\0'
    assert struct.unpack_from('<H',data,pos+4)[0]==0x8664
    assert struct.unpack_from('<H',data,pos+24+68)[0]==2
    for term in ['SLEX Tiled 1.3','-NoProfile -NonInteractive -ExecutionPolicy RemoteSigned',
                 'Play','Update','Rollback','Update.log','Releases\\CURRENT','Channel: Stable',
                 'Channel: Experimental','Client\\Update.ps1','SLEX Tiled.exe','Revision.txt',
                 'Recover -FailedId','Releases\\WITHDRAWN','BuildId.txt','Channel.txt',
                 'ACTIVE BUILD   /   EXPERIMENTAL','ACTIVE BUILD   /   OFFICIAL TAG']:
        assert term.encode('utf-16le') in data,term
    for name in [b'.rsrc',b'CreateProcessW',b'GetSystemDirectoryW',b'ShellExecuteW',b'DrawIconEx',b'CryptHashCertificate2']:
        assert name in data,name
    client=HERE.parent/'Client'/'Update.ps1'
    assert hashlib.sha256(client.read_bytes()).hexdigest().encode('ascii') in data,'client digest mismatch'
    assert 'wsl.exe'.encode('utf-16le') not in data
    print('PASS launcher x64 GUI subsystem, icon, update arguments, labels and imports.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('hub',type=Path,nargs='?')
    parser.add_argument('--sanitize',action='store_true')
    args=parser.parse_args()
    mock(args.sanitize)
    if args.hub:verify(args.hub)
