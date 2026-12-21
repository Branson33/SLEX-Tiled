"""Test the 1.5.0 hub without running downloaded software or a Windows VM.

python3 Source/test_launcher.py 'SLEX Tiled.exe' [--client Client/Update.exe] [--sanitize]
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
#include <math.h>
typedef int BOOL;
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
typedef struct {DWORD dwFileAttributes;} BY_HANDLE_FILE_INFORMATION;
#define INVALID_FILE_ATTRIBUTES ((DWORD)-1)
enum { ERROR_SUCCESS=0,ERROR_READ_FAULT=30,ERROR_WRITE_FAULT=29,ERROR_ALREADY_EXISTS=183,
 ERROR_FILE_EXISTS=80,ERROR_ACCESS_DENIED=5,ERROR_SHARING_VIOLATION=32,
 FILE_READ_ATTRIBUTES=128, FILE_ATTRIBUTE_REPARSE_POINT=1024, FILE_ATTRIBUTE_DIRECTORY=16,
 FILE_FLAG_BACKUP_SEMANTICS=32,FILE_FLAG_OPEN_REPARSE_POINT=64, OPEN_ALWAYS=33,
 MOVEFILE_REPLACE_EXISTING=1,MOVEFILE_WRITE_THROUGH=8 };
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
static int files[20],deny,reply,consents,alerts,online,starts,collision,problem,wait;
static DWORD result;
#define ID "20261217-080749-b7a8d895-bd1aba"
static char *pointer,*trialfile,*withdrawals,*baseid,*chan,*basechan,*instchan,sha[64],output[32768];
static int corrupt,invalidquery;
static wchar_t nextcmd[128];
#define ID2 "20261218-080749-b7a8d895-bd1aba"
static WCHAR captured[32780],openedpath[32768];
static const char *content;static size_t indexpos;
static int lock_taken,stage_exists,folder_link,channel_link,save_fail,client_reads,stage_flushed;
static DWORD file_error;
static char preference[32],new_value[32];
static WCHAR button_text[100];
static DWORD GetLastError(void){return deny?5:file_error?file_error:ERROR_FILE_NOT_FOUND;}
static DWORD GetCurrentProcessId(void){return 1234;}
static int CreateDirectoryW(const WCHAR* name,void*p){
 assert(!wcscmp(name,L"Releases"));
 file_error=save_fail==1?ERROR_ACCESS_DENIED:ERROR_ALREADY_EXISTS;
 return 0;
}
static DWORD GetFileAttributesW(const WCHAR* name){
 assert(!wcscmp(name,L"Releases\\CHANNEL"));
 file_error=ERROR_FILE_NOT_FOUND;
 return channel_link?FILE_ATTRIBUTE_REPARSE_POINT:chan?FILE_ATTRIBUTE_NORMAL:INVALID_FILE_ATTRIBUTES;
}
static int GetFileInformationByHandle(HANDLE h,BY_HANDLE_FILE_INFORMATION *out){
 assert(h==files+8||h==files+9);
 out->dwFileAttributes=h==files+8?FILE_ATTRIBUTE_DIRECTORY|(folder_link?FILE_ATTRIBUTE_REPARSE_POINT:0):FILE_ATTRIBUTE_NORMAL;
 return 1;
}
static int WriteFile(HANDLE file,const void *data,DWORD n,DWORD *written,void *unused){
 assert(file==files+10 && stage_exists && lock_taken && n<sizeof new_value);
 memcpy(new_value,data,n);new_value[n]=0;*written=n-(save_fail==3);
 file_error=ERROR_WRITE_FAULT;return save_fail!=2;
}
static int FlushFileBuffers(HANDLE file){
 assert(file==files+10 && stage_exists && lock_taken);
 file_error=ERROR_WRITE_FAULT;stage_flushed=1;return save_fail!=4;
}
static int MoveFileExW(const WCHAR*from,const WCHAR*to,DWORD flags){
 assert(lock_taken && stage_exists && stage_flushed);
 assert(!wcscmp(to,L"Releases\\CHANNEL") && wcsstr(from,L"Releases\\.channel-"));
 assert(flags==(MOVEFILE_REPLACE_EXISTING|MOVEFILE_WRITE_THROUGH));
 if(save_fail==5){file_error=ERROR_WRITE_FAULT;return 0;}
 strcpy(preference,new_value);chan=preference;stage_exists=0;return 1;
}
static int DeleteFileW(const WCHAR*path){
 assert(stage_exists && lock_taken && wcsstr(path,L"Releases\\.channel-"));
 stage_exists=0;return 1;
}
static int MessageBoxW(HWND w,const WCHAR *text,const WCHAR *title,int flags){
 if(flags&MB_YESNO){assert(flags&MB_DEFBUTTON2);consents++;return reply;}
 alerts++;return 0;
}
static HANDLE CreateFileW(const WCHAR *path,DWORD access,DWORD share,
    SECURITY_ATTRIBUTES *sa,int style,int flags,void *unused){
 indexpos=0;file_error=0;
 if(!wcscmp(path,L"Releases")){
  assert(access==FILE_READ_ATTRIBUTES && style==OPEN_EXISTING && flags==(FILE_FLAG_BACKUP_SEMANTICS|FILE_FLAG_OPEN_REPARSE_POINT));return files+8;
 }else if(!wcscmp(path,L"Releases\\update.lock")){
  assert(!share && access==GENERIC_WRITE && style==OPEN_ALWAYS && flags==FILE_FLAG_OPEN_REPARSE_POINT);
  if(lock_taken){file_error=ERROR_SHARING_VIOLATION;return INVALID_HANDLE_VALUE;}
  lock_taken=1;return files+9;
 }else if(wcsstr(path,L"Releases\\.channel-")){
  assert(lock_taken && !stage_exists && !share && access==GENERIC_WRITE && style==CREATE_NEW);
  if(save_fail==6){file_error=ERROR_ACCESS_DENIED;return INVALID_HANDLE_VALUE;}
  if(save_fail==7){file_error=ERROR_FILE_EXISTS;return INVALID_HANDLE_VALUE;}
  stage_exists=1;stage_flushed=0;return files+10;
 }else if(!wcscmp(path,L"Releases\\CURRENT"))content=deny?NULL:pointer;
 else if(wcsstr(path,L"\\Revision.txt"))content=sha;
 else if(!wcscmp(path,L"Releases\\PENDING"))content=trialfile;
 else if(!wcscmp(path,L"Releases\\WITHDRAWN"))content=withdrawals;
 else if(!wcscmp(path,L"Games\\original\\SLEX\\BuildId.txt"))content=baseid;
 else if(!wcscmp(path,L"Releases\\CHANNEL"))content=chan;
 else if(!wcscmp(path,L"Games\\original\\SLEX\\Channel.txt"))content=basechan;
 else if(wcsstr(path,L"\\Channel.txt"))content=instchan;
 else if(!wcscmp(path,L"C:\\Game & Ω\\Client\\Update.exe")){
  client_reads++;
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
static int CloseHandle(HANDLE h){
 assert(h>=files&&h<files+20);++*h;
 if(h==files+9){assert(lock_taken);lock_taken=0;}
 return 1;
}
static int CreateProcessW(const WCHAR *exe,WCHAR *cmd,void *a,void *b,
     int inherit,DWORD flags,void *env,const WCHAR *dir,STARTUPINFOW *s,PROCESS_INFORMATION *p){
 assert(s->cb==sizeof *s);
 if(inherit){
  ++online;
  assert(!wcscmp(exe,L"C:\\Game & Ω\\Client\\Update.exe"));
  const WCHAR *stub=L"Update.exe ";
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
static void SetWindowTextW(HWND w,const WCHAR *s){if(w==0)wcscpy(captured,s);else if(w==103)wcscpy(button_text,s);}
static int WaitForSingleObject(HANDLE f,int n){assert(f==files+5&&!n);return wait;}
static int GetExitCodeProcess(HANDLE f,DWORD *code){assert(f==files+5);*code=result;return !invalidquery;}
'''

CASES=r'''
int main(void){
 landscape();
 assert(sky[30][WIDTH/2]!=sky[30][0]);
 starlight(0);assert(memcmp(sky,night,sizeof sky));
 static unsigned int first[SKY_H][WIDTH];
 memcpy(first,sky,sizeof first);
 starlight(5000);assert(memcmp(first,sky,sizeof sky));
 starlight(0xffffffffU);starlight(0);
 assert(!memcmp(first,sky,sizeof sky));
 printf("PASS launcher landscape, motion, tick wrap and repeatability.\n");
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
 wcscpy(nextcmd,L"Request");action(ONLINE);assert(online==1 && busy==ONLINE);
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
 {
  int before=client_reads;
  corrupt=1; /* Choosing a channel must not call or even need a helper. */
  action(CHANNEL);assert(consents==1&&!busy&&online==4&&experimental==0&&!chan);
  reply=IDYES;action(CHANNEL);assert(consents==2&&!busy&&experimental==1);
  assert(!strcmp(chan,"experimental\n")&&!wcscmp(button_text,L"Channel: Experimental"));
  assert(wcsstr(captured,L"Press Update")&&accent==MINT);
  assert(!wcscmp(selected,L"20261217-080749-b7a8d895-bd1aba")&&active_source==0);
  assert(!lock_taken&&!stage_exists);
  action(CHANNEL);assert(consents==2&&!busy&&experimental==0);
  assert(!strcmp(chan,"stable\n")&&!wcscmp(button_text,L"Channel: Stable"));
  lock_taken=1;action(CHANNEL);assert(lock_taken&&accent==BAD&&wcsstr(captured,L"Close any other updater"));
  assert(!experimental&&!stage_exists);lock_taken=0;
  folder_link=1;action(CHANNEL);assert(accent==BAD&&!experimental&&!lock_taken);folder_link=0;
  channel_link=1;action(CHANNEL);assert(accent==BAD&&!experimental&&!lock_taken);channel_link=0;
  for(save_fail=1;save_fail<=7;save_fail++){
   action(CHANNEL);assert(accent==BAD&&!lock_taken&&!stage_exists&&!experimental&&!busy);
   assert(!strcmp(chan,"stable\n")&&!wcscmp(button_text,L"Channel: Stable"));
  }
  save_fail=0;corrupt=0;assert(online==4&&before==client_reads);
 }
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
 wcscpy(nextcmd,L"Request");action(ONLINE);assert(busy==ONLINE);withdrawals="";poll();
 result=1;action(ONLINE);strcpy(output,"Update failed\r\n");poll();
 assert(!busy&&accent==BAD&&wcsstr(state,L"Action stopped"));
 wcscpy(nextcmd,L"Startup");action(STARTCHECK);assert(busy==STARTCHECK);result=42;poll();assert(transferred&&!busy);transferred=0;
 result=0;action(STARTCHECK);strcpy(output,"Offline mode. Startup checks skipped.\r\n");poll();
 assert(!busy && !wcscmp(state,L"Ready to play offline"));
 action(STARTCHECK);strcpy(output,"No updates available.\n");poll();
 assert(!busy && !wcscmp(state,L"Update check complete"));
 { int before=consents;
   result=43;action(STARTCHECK);poll();assert(!busy&&accent==GOLD&&consents==before);
   reply=0;wcscpy(nextcmd,L"Request");action(ONLINE);poll();assert(!busy&&consents==before+1);
   reply=IDYES;action(ONLINE);wcscpy(nextcmd,L"Update");poll();assert(busy==CONFIRMED);
   result=0;poll();assert(!busy);
 }
 /* Only same-ID first-run failures trigger a recovery. */
 pointer=ID;trialfile=ID2;result=77;play();poll();assert(!busy&&trialfile);
 trialfile=NULL;play();assert(!monitoring_trial());poll();assert(!busy);
 trialfile=ID;play();trialfile=ID2;poll();assert(!busy&&trialfile);
 trialfile=ID;play();pointer=ID2;poll();assert(!busy&&trialfile);
 pointer=ID;trialfile=ID;result=1223;play();poll();assert(!busy&&trialfile&&accent==GOLD);
 result=0xc000013a;play();poll();assert(!busy&&trialfile&&accent==GOLD);
 result=1;invalidquery=1;play();poll();assert(!busy&&trialfile);invalidquery=0;
 result=0;play();assert(monitoring_trial());poll();assert(!busy&&!trialfile&&!monitoring_trial());
 result=5;play();poll();assert(!busy);
 trialfile=ID "\n";wcscpy(nextcmd,L"Recover 20261217-080749-b7a8d895-bd1aba");
 play();poll();assert(busy==RECOVER&&!monitoring_trial());
 result=0;pointer=NULL;trialfile=NULL;poll();assert(!busy&&valid&&!blocked&&!wcscmp(selected,L"original"));assert(wcsstr(state,L"Launch failed"));
 printf("PASS native launcher mock. 7936 ID byte cases, offline Play, channels, cached withdrawals, rollback, first-launch recovery, pinned native updater, exclusive logs, atomic offline channel changes and error recovery.\n");
}
'''

def mock(sanitize):
    source=(HERE/'launcher.c').read_text()
    with tempfile.TemporaryDirectory() as tmp:
        c=Path(tmp)/'mock.c'; exe=Path(tmp)/'hub'
        c.write_text(HEADER+source[source.index('#define TITLE'):source.index('static HFONT face(')]+CASES)
        extra=['-no-pie','-fsanitize=address,undefined','-fno-sanitize-recover=all'] if sanitize else []
        subprocess.run(['gcc','-std=c11','-O1',*extra,str(c),'-lm','-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)

def verify(path,client):
    data=path.read_bytes()
    pos=struct.unpack_from('<I',data,60)[0]
    assert data[pos:pos+4]==b'PE\0\0'
    assert struct.unpack_from('<H',data,pos+4)[0]==0x8664
    assert struct.unpack_from('<H',data,pos+24+68)[0]==2
    for term in ['SLEX Tiled 1.5.0','Update.exe ',
                 'Play','Update','Rollback','Update.log','Releases\\CURRENT','Channel: Stable',
                 'Channel: Experimental','Client\\Update.exe','SLEX Tiled.exe','Revision.txt',
                 'Recover ','Releases\\WITHDRAWN','BuildId.txt','Channel.txt',
                 'ACTIVE BUILD   /   EXPERIMENTAL','ACTIVE BUILD   /   OFFICIAL TAG']:
        assert term.encode('utf-16le') in data,term
    for name in [b'.rsrc',b'CreateProcessW',b'MoveFileExW',b'FlushFileBuffers',b'ShellExecuteW',b'DrawIconEx',b'CryptHashCertificate2']:
        assert name in data,name
    if client is None:client=path.parent/'Client'/'Update.exe'
    assert 0<client.stat().st_size<=24*1024**2
    for script in ['powershell','executionpolicy','update.ps1','cmd.exe']:
        assert script not in data.decode('utf-16le','ignore').lower(),script
        assert script.encode('ascii') not in data.lower(),script
    assert hashlib.sha256(client.read_bytes()).hexdigest().encode('ascii') in data,'client digest mismatch'
    assert 'wsl.exe'.encode('utf-16le') not in data
    print('PASS launcher x64 GUI subsystem, icon, update arguments, labels and imports.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('hub',type=Path,nargs='?')
    parser.add_argument('--client',type=Path)
    parser.add_argument('--sanitize',action='store_true')
    args=parser.parse_args()
    mock(args.sanitize)
    if args.hub:verify(args.hub,args.client)

