/* SLEX Tiled 1.5.0 desktop hub. Check for updates on opening. Play remains offline.
 * Link with crypt32, shell32, user32 and gdi32. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <shellapi.h>
#include <wincrypt.h>
#include <stdio.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>

#define TITLE L"SLEX Tiled 1.5.0"
#define COUNT(a) (sizeof(a)/sizeof((a)[0]))
#define ROOT_CAP 32768
#define WIDTH 780
#define HEIGHT 534
static WCHAR LOG[]=L"Update.log";
#define CURRENT L"Releases\\CURRENT"
#define PENDING L"Releases\\PENDING"
#define CHANNELFILE L"Releases\\CHANNEL"
#define BUNDLED_CHANNEL L"Games\\original\\SLEX\\Channel.txt"
#define WITHDRAWN L"Releases\\WITHDRAWN"
#define BASE_ID L"Games\\original\\SLEX\\BuildId.txt"
#define CLIENT L"Client\\Update.exe"
#define UPDATE_LOCK L"Releases\\update.lock"
#define COMMAND L"Update.exe "
#ifndef CLIENT_SHA256
#error Define CLIENT_SHA256 as the 64-character lowercase SHA-256 string of Client/Update.exe
#endif
#define BG RGB(11,13,32)
#define SLAB RGB(20,21,44)
#define LINE RGB(65,62,97)
#define INK RGB(235,242,237)
#define SOFT RGB(181,185,218)
#define MINT RGB(136,230,213)
#define GOLD RGB(248,201,119)
#define BAD RGB(255,158,146)

enum { PLAY=101, ONLINE, CHANNEL, ROLLBACK, VIEWLOG, RECOVER, STARTCHECK, CONFIRMED };
static const char client_hash[]=CLIENT_SHA256;
typedef char check_hash_len[(sizeof client_hash==65)?1:-1];
static WCHAR root[ROOT_CAP], application[ROOT_CAP], command[ROOT_CAP], cwd[ROOT_CAP];
static WCHAR hubdir[ROOT_CAP];
static int transferred,skipped_startup;
static HWND hub, view;
static HFONT small, normal, titlefont, mono, keyfont;
static HBRUSH paper;
static HICON hero;
static HANDLE worker, writer=INVALID_HANDLE_VALUE, pinned=INVALID_HANDLE_VALUE;
static WCHAR selected[42], build_label[60], state[96]=L"Ready to play";
static int busy, valid, blocked, trial, experimental=-2;
static int active_source=-1;
static WCHAR playing[42];
static COLORREF accent=MINT;
static LONGLONG last_size=-1;

/* Parse ASCII by byte count. A malformed, truncated or inaccessible pointer
 * is never treated as an instruction to start a different save group. */
static int parse_id(const char *data,size_t n,WCHAR *dest)
{
    size_t i;
    if(n && data[n-1]=='\n'){
        --n;
        if(n && data[n-1]=='\r')--n;
    }
    if(n==8 && !memcmp(data,"original",8)){
        wcscpy(dest,L"original");return 1;
    }
    if(n!=31)return 0;
    for(i=0;i<n;++i){
        unsigned char c=(unsigned char)data[i];
        if(i==8 || i==15 || i==24){
            if(c!='-')return 0;
        } else if(!(c>='0' && c<='9') && !(i>=16 && c>='a' && c<='f'))return 0;
        dest[i]=(WCHAR)c;
    }
    dest[n]=0;return 1;
}

static int smallfile(const WCHAR *path,char *buf,DWORD cap,DWORD *n)
{
    HANDLE h=CreateFileW(path,GENERIC_READ,FILE_SHARE_READ|FILE_SHARE_WRITE|
             FILE_SHARE_DELETE,NULL,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,NULL);
    int ok;
    if(h==INVALID_HANDLE_VALUE){
        DWORD e=GetLastError();
        return (e==ERROR_FILE_NOT_FOUND || e==ERROR_PATH_NOT_FOUND)?0:-1;
    }
    ok=ReadFile(h,buf,cap,n,NULL) && *n<cap;
    CloseHandle(h);return ok?1:-1;
}

static int active(WCHAR *id)
{
    char buf[48];DWORD n=0;
    int found=smallfile(CURRENT,buf,sizeof buf,&n);
    if(!found){wcscpy(id,L"original");return 1;}
    return found==1 && parse_id(buf,n,id);
}

static int game_path(const WCHAR *id)
{
    if(wcslen(root)+wcslen(id)+COUNT(L"Games\\\\SLEX\\SLEX Tiled.exe")>ROOT_CAP)
        return 0;
    wcscpy(cwd,root);wcscat(cwd,L"Games\\");wcscat(cwd,id);wcscat(cwd,L"\\SLEX");
    wcscpy(application,cwd);wcscat(application,L"\\SLEX Tiled.exe");return 1;
}

/* The selected update channel and the build Play opens are independent.
 * A tagged package may still be awaiting Stable approval. */
static int channel_file(const WCHAR *path, int absent)
{
    char data[40];DWORD n=0;
    int found=smallfile(path,data,sizeof data,&n);
    if(found<0)return -1;
    if(!found)return absent;
    if(n && data[n-1]=='\n'){
        --n;
        if(n && data[n-1]=='\r')--n;
    }
    if(n==6 && !memcmp(data,"stable",6))return 0;
    return n==12 && !memcmp(data,"experimental",12) ? 1 : -1;
}

static int channel(void)
{
    int preference=channel_file(CHANNELFILE,-2);
    return preference==-2?channel_file(BUNDLED_CHANNEL,0):preference;
}

/* Revision.txt is display metadata. Navigation always uses the separately
 * validated release ID, never text taken from a commit or a log. */
static void release_label(void)
{
    WCHAR revision[13], path[96];
    char data[48];DWORD i,n=0;
    int original=!wcscmp(selected,L"original");
    wcscpy(build_label,original?L"Original  /  1.3":selected);
    active_source=-1;
    if(!valid)return;
    swprintf(path,COUNT(path),L"Games\\%ls\\SLEX\\Channel.txt",selected);
    active_source=channel_file(path,-1);
    swprintf(path,COUNT(path),L"Games\\%ls\\SLEX\\Revision.txt",selected);
    if(smallfile(path,data,sizeof data,&n)!=1)return;
    if(n && data[n-1]=='\n'){
        --n;
        if(n && data[n-1]=='\r')--n;
    }
    if(n!=40)return;
    for(i=0;i<n;++i){
        if((data[i]<'0' || data[i]>'9') && (data[i]<'a' || data[i]>'f'))return;
        if(i<12)revision[i]=(WCHAR)data[i];
    }
    revision[12]=0;
    if(original)swprintf(build_label,COUNT(build_label),L"Original  /  %ls",revision);
    else swprintf(build_label,COUNT(build_label),L"%.4ls-%.2ls-%.2ls %.2ls:%.2ls UTC  /  %ls",
                  selected,selected+4,selected+6,selected+9,selected+11,revision);
}

/* A standalone download is "original" on disk but has a real release ID.
 * Reject cached withdrawals for both aliases, even when offline. */
static int recalled(const WCHAR *id)
{
    static char list[1024*1024+1];
    char base[48];DWORD n=0,used=0,i=0,start;
    WCHAR alias[42],row[42];int found;
    found=smallfile(WITHDRAWN,list,sizeof list,&n);
    if(!found || (found==1 && !n))return 0;
    if(found<0)return -1;
    /* Write-State always terminates its output, including an empty list. */
    if((n==1 && list[0]=='\n') || (n==2 && !memcmp(list,"\r\n",2)))return 0;
    wcscpy(alias,id);
    if(!wcscmp(id,L"original")){
        found=smallfile(BASE_ID,base,sizeof base,&used);
        if(found!=1 || !parse_id(base,used,alias))return -1;
    }
    while(i<n){
        start=i;
        while(i<n && list[i]!='\n')i++;
        if(i<n)i++;
        if(!parse_id(list+start,i-start,row))return -1;
        if(!wcscmp(id,row)||!wcscmp(alias,row))return 1;
    }
    return 0;
}

static int pending(const WCHAR *id)
{
    WCHAR record[42];char buf[48];DWORD n=0;
    return smallfile(PENDING,buf,sizeof buf,&n)==1 && parse_id(buf,n,record) &&
           !wcscmp(record,id);
}

/* Mark only the launch we observed. Hold the file with delete access to
 * avoid consuming a newer marker written by a different launcher. */
static void accepted(const WCHAR *id)
{
    WCHAR record[42];char buf[48];DWORD n=0;
    FILE_DISPOSITION_INFO remove={TRUE};
    HANDLE file=CreateFileW(PENDING,GENERIC_READ|DELETE,FILE_SHARE_READ,
                            NULL,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,NULL);
    if(file==INVALID_HANDLE_VALUE)return;
    if(ReadFile(file,buf,sizeof buf,&n,NULL)&&n<sizeof buf &&
       parse_id(buf,n,record) && !wcscmp(id,record))
        SetFileInformationByHandle(file,FileDispositionInfo,&remove,sizeof remove);
    CloseHandle(file);
}

static void controls(void)
{
    EnableWindow(GetDlgItem(hub,PLAY),!busy&&valid&&!blocked);
    EnableWindow(GetDlgItem(hub,ONLINE),!busy&&valid&&experimental>=0);
    EnableWindow(GetDlgItem(hub,CHANNEL),!busy);
    EnableWindow(GetDlgItem(hub,ROLLBACK),!busy);
}

static void refresh(void)
{
    WCHAR next[42]={0};int ok=active(next),ch=channel(),block=ok?recalled(next):0;
    if(!ok)wcscpy(next,L"Check Releases / CURRENT");
    if(valid!=ok || blocked!=block || experimental!=ch || wcscmp(next,selected)){
        wcscpy(selected,next);valid=ok;experimental=ch;blocked=block;release_label();
        SetWindowTextW(GetDlgItem(hub,CHANNEL),ch<0?L"Check channel":
                       ch?L"Channel: Experimental":L"Channel: Stable");
        controls();InvalidateRect(GetDlgItem(hub,CHANNEL),NULL,TRUE);
        InvalidateRect(hub,NULL,FALSE);
    }
}

static void status(const WCHAR *line,COLORREF color)
{
    swprintf(state,COUNT(state),L"%ls",line);accent=color;
    InvalidateRect(hub,NULL,FALSE);
}

static void failed(const WCHAR *line,DWORD code)
{
    WCHAR reason[768];
    swprintf(reason,COUNT(reason),L"%ls\r\n\r\nWindows code %lu.",line,(unsigned long)code);
    MessageBoxW(hub,reason,TITLE,MB_ICONERROR|MB_OK);
}

/* A channel choice is an offline preference. It must never start a game,
   require the updater, or change CURRENT. Keep the existing value until a
   complete replacement is durable and use the updater's own exclusion lock. */
static DWORD save_channel(int to_experimental)
{
    const char *value=to_experimental?"experimental\n":"stable\n";
    DWORD n=(DWORD)strlen(value),written=0,err=ERROR_SUCCESS,attempt,attrs;
    HANDLE dir,lock=INVALID_HANDLE_VALUE,temp=INVALID_HANDLE_VALUE;
    WCHAR path[96];
    BY_HANDLE_FILE_INFORMATION info;
    if(!CreateDirectoryW(L"Releases",NULL) && GetLastError()!=ERROR_ALREADY_EXISTS)
        return GetLastError();
    dir=CreateFileW(L"Releases",FILE_READ_ATTRIBUTES,FILE_SHARE_READ|FILE_SHARE_WRITE,NULL,
                   OPEN_EXISTING,FILE_FLAG_BACKUP_SEMANTICS|FILE_FLAG_OPEN_REPARSE_POINT,NULL);
    if(dir==INVALID_HANDLE_VALUE)return GetLastError();
    if(!GetFileInformationByHandle(dir,&info)){err=GetLastError();goto done;}
    if(!(info.dwFileAttributes&FILE_ATTRIBUTE_DIRECTORY) ||
       info.dwFileAttributes&FILE_ATTRIBUTE_REPARSE_POINT){err=ERROR_ACCESS_DENIED;goto done;}
    lock=CreateFileW(UPDATE_LOCK,GENERIC_WRITE,0,NULL,OPEN_ALWAYS,FILE_FLAG_OPEN_REPARSE_POINT,NULL);
    if(lock==INVALID_HANDLE_VALUE){err=GetLastError();goto done;}
    if(!GetFileInformationByHandle(lock,&info)){err=GetLastError();goto done;}
    if(info.dwFileAttributes&(FILE_ATTRIBUTE_DIRECTORY|FILE_ATTRIBUTE_REPARSE_POINT)){
        err=ERROR_ACCESS_DENIED;goto done;
    }
    attrs=GetFileAttributesW(CHANNELFILE);
    if(attrs==INVALID_FILE_ATTRIBUTES){
        err=GetLastError();
        if(err!=ERROR_FILE_NOT_FOUND)goto done;
        err=ERROR_SUCCESS;
    }else if(attrs&(FILE_ATTRIBUTE_DIRECTORY|FILE_ATTRIBUTE_REPARSE_POINT)){
        err=ERROR_ACCESS_DENIED;goto done;
    }
    for(attempt=0;attempt<32;attempt++){
        swprintf(path,COUNT(path),L"Releases\\.channel-%08lx-%lu.tmp",
                 (unsigned long)GetCurrentProcessId(),(unsigned long)attempt);
        temp=CreateFileW(path,GENERIC_WRITE,0,NULL,CREATE_NEW,FILE_ATTRIBUTE_NORMAL,NULL);
        if(temp!=INVALID_HANDLE_VALUE)break;
        if(GetLastError()!=ERROR_FILE_EXISTS)break;
    }
    if(temp==INVALID_HANDLE_VALUE){err=GetLastError();goto done;}
    if(!WriteFile(temp,value,n,&written,NULL))err=GetLastError();
    else if(written!=n)err=ERROR_WRITE_FAULT;
    else if(!FlushFileBuffers(temp))err=GetLastError();
    if(!CloseHandle(temp) && !err)err=GetLastError();
    if(!err && !MoveFileExW(path,CHANNELFILE,MOVEFILE_REPLACE_EXISTING|MOVEFILE_WRITE_THROUGH))
        err=GetLastError();
    if(err)DeleteFileW(path);
done:
    if(lock!=INVALID_HANDLE_VALUE)CloseHandle(lock);
    CloseHandle(dir);
    return err;
}

static void switch_channel(void)
{
    int target=experimental==0;
    DWORD err;
    if(target &&
       MessageBoxW(hub,L"Switch to Experimental?\n\nThis channel follows development commits and may contain bugs. Press Update after switching to install it. Each build keeps separate saves.",
           TITLE,MB_ICONWARNING|MB_YESNO|MB_DEFBUTTON2)!=IDYES)return;
    err=save_channel(target);
    refresh();
    if(err || experimental!=target){
        WCHAR note[384];
        if(!err)err=ERROR_READ_FAULT;
        status(L"Could not save the channel",BAD);
        swprintf(note,COUNT(note),
                 L"Windows code %lu. %ls\r\nYour active game and saves are unchanged.",
                 (unsigned long)err,err==ERROR_SHARING_VIOLATION?
                 L"Close any other updater, then try again.":
                 L"Check that the extracted SLEX Tiled folder is writable and Releases is a regular folder.");
        SetWindowTextW(view,note);
        return;
    }
    status(target?L"Experimental selected":L"Stable selected",MINT);
    SetWindowTextW(view,target?
        L"Experimental selected. Press Update to install the latest development build.\r\nPlay still opens your active build until you update.":
        L"Stable selected. Press Update to install the latest approved release.\r\nPlay still opens your active build until you update.");
}

/* Hold the verified native program read-only until the child exits. */
static HANDLE verified_client(void)
{
    static BYTE raw[24*1024*1024];
    static const char hex[]="0123456789abcdef";
    HANDLE file=CreateFileW(application,GENERIC_READ,FILE_SHARE_READ,NULL,
                            OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,NULL);
    BYTE digest[32];DWORD count=sizeof digest,n=0,i;
    LARGE_INTEGER size;
    if(file==INVALID_HANDLE_VALUE)return file;
    if(GetFileSizeEx(file,&size) && size.QuadPart>0 &&
       size.QuadPart<=(LONGLONG)sizeof raw &&
       ReadFile(file,raw,(DWORD)size.QuadPart,&n,NULL) && n==size.QuadPart &&
       CryptHashCertificate2(L"SHA256",0,NULL,raw,n,digest,&count) && count==32){
        for(i=0;i<count;i++){
            if(hex[digest[i]>>4]!=client_hash[i*2] ||
               hex[digest[i]&15]!=client_hash[i*2+1])break;
        }
        if(i==count)return file;
    }
    CloseHandle(file);return INVALID_HANDLE_VALUE;
}

static void viewlog(void)
{
    HANDLE h;LARGE_INTEGER length,skip;
    DWORD n=0,i;int pos=0;
    static char bytes[16384];
    static WCHAR decoded[16385], lines[32770];
    h=CreateFileW(LOG,GENERIC_READ,FILE_SHARE_READ|FILE_SHARE_WRITE|FILE_SHARE_DELETE,
                  NULL,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,NULL);
    if(h==INVALID_HANDLE_VALUE)return;
    if(!GetFileSizeEx(h,&length) || length.QuadPart==last_size)goto done;
    skip.QuadPart=length.QuadPart>(LONGLONG)sizeof bytes ?
                  length.QuadPart-(LONGLONG)sizeof bytes : 0;
    if(skip.QuadPart && !SetFilePointerEx(h,skip,NULL,FILE_BEGIN))goto done;
    if(!ReadFile(h,bytes,sizeof bytes,&n,NULL) || !n)goto done;
    last_size=length.QuadPart;
    if(skip.QuadPart){
        char *nl=memchr(bytes,'\n',n);
        if(nl && nl<bytes+n-1)pos=(int)(nl-bytes)+1;
    }
    /* Some Windows process errors are written as UTF-16LE. */
    if(!pos && n>=4 && ((bytes[1]==0 && bytes[3]==0) ||
                        ((BYTE)bytes[0]==255 && (BYTE)bytes[1]==254))){
        n/=2;memcpy(decoded,bytes,n*2);
    }else n=(DWORD)MultiByteToWideChar(CP_UTF8,0,bytes+pos,n-pos,decoded,COUNT(decoded)-1);
    pos=0;
    for(i=0;i<n;i++){
        WCHAR c=decoded[i];
        if(c=='\n'){ lines[pos++]='\r';lines[pos++]='\n'; }
        else if(c>=32 || c=='\t')lines[pos++]=c;
    }
    while(pos && (lines[pos-1]=='\r'||lines[pos-1]=='\n'))--pos;
    lines[pos]=0;
    skipped_startup=!wcscmp(lines,L"Offline mode. Startup checks skipped.");
    SetWindowTextW(view,lines);SendMessageW(view,EM_SETSEL,pos,pos);
    SendMessageW(view,EM_SCROLLCARET,0,0);
done:
    CloseHandle(h);
}

static void running(int kind,HANDLE process)
{
    busy=kind;worker=process;controls();
    if(kind==PLAY){
        status(L"Game running",MINT);ShowWindow(hub,SW_MINIMIZE);
    }else if(kind){
        EnableWindow(GetDlgItem(hub,VIEWLOG),TRUE);
        status((kind==ONLINE||kind==CONFIRMED||kind==STARTCHECK)?L"Checking for updates":
               kind==ROLLBACK?L"Restoring prior installation":L"Restoring after a failed launch",GOLD);
        SetWindowTextW(view,(kind==ONLINE||kind==CONFIRMED||kind==STARTCHECK)?L"Checking published SLEX Tiled builds ...":
                            kind==RECOVER?L"The new build closed with an error. Trying the previous game ...":
                            L"Checking local releases ...");
    }
}

static void play(void)
{
    STARTUPINFOW si={0};PROCESS_INFORMATION pi={0};
    const WCHAR *args=GetCommandLineW();
    refresh();
    if(busy || !valid || blocked)return;
    if(!game_path(selected) || !args || wcslen(args)>=COUNT(command)){
        failed(L"Use a shorter folder or command line.",ERROR_BAD_LENGTH);return;
    }
    wcscpy(playing,selected);
    trial=wcscmp(playing,L"original") && pending(playing);
    wcscpy(command,args);si.cb=sizeof si;
    if(!CreateProcessW(application,command,NULL,NULL,FALSE,0,NULL,cwd,&si,&pi)){
        failed(L"Cannot open the selected game. Extract the full ZIP together or choose Rollback to restore the previous version.",GetLastError());return;
    }
    AllowSetForegroundWindow(pi.dwProcessId);CloseHandle(pi.hThread);running(PLAY,pi.hProcess);
}

static void action(int kind)
{
    STARTUPINFOW si={0};PROCESS_INFORMATION pi={0};
    SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};
    DWORD e;
    refresh();
    if(busy)return;
    if(kind==ONLINE && (!valid||experimental<0))return;
    if(kind==RECOVER && (!valid || wcscmp(playing,selected) || !pending(playing)))return;
    if(kind==CHANNEL){switch_channel();return;}
    const WCHAR *bin=hubdir[0]?hubdir:root;
    if(wcslen(bin)+COUNT(CLIENT)>COUNT(application)){
        failed(L"Use a shorter installation path.",ERROR_BAD_PATHNAME);return;
    }
    wcscpy(application,bin);wcscat(application,CLIENT);
    wcscpy(command,COMMAND);
    switch(kind){
    case STARTCHECK:wcscat(command,hubdir[0]&&wcscmp(hubdir,root)?L"Child":L"Startup");break;
    case ONLINE:wcscat(command,L"Request");break;
    case CONFIRMED:wcscat(command,L"Update");break;
    case ROLLBACK:wcscat(command,L"Rollback");break;
    case RECOVER:wcscat(command,L"Recover ");wcscat(command,playing);break;
    default:return;
    }
    pinned=verified_client();
    if(pinned==INVALID_HANDLE_VALUE){
        MessageBoxW(hub,L"Client\\Update.exe is missing, unreadable or differs from this launcher. Extract a fresh copy of the complete release.",TITLE,MB_ICONERROR|MB_OK);
        return;
    }
    writer=CreateFileW(LOG,GENERIC_WRITE,FILE_SHARE_READ,&sa,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,NULL);
    if(writer==INVALID_HANDLE_VALUE){
        e=GetLastError();CloseHandle(pinned);pinned=INVALID_HANDLE_VALUE;
        failed(L"Cannot write the update log. Check for a second update window or extract the game to a writable folder.",e);return;
    }
    last_size=-1;skipped_startup=0;
    si.cb=sizeof si;si.dwFlags=STARTF_USESTDHANDLES;
    si.hStdOutput=si.hStdError=writer;
    si.hStdInput=CreateFileW(L"NUL",GENERIC_READ,FILE_SHARE_READ|FILE_SHARE_WRITE,&sa,OPEN_EXISTING,0,NULL);
    if(si.hStdInput==INVALID_HANDLE_VALUE ||
       !CreateProcessW(application,command,NULL,NULL,TRUE,CREATE_NO_WINDOW,NULL,root,&si,&pi)){
        e=GetLastError();
        if(si.hStdInput!=INVALID_HANDLE_VALUE)CloseHandle(si.hStdInput);
        CloseHandle(writer);writer=INVALID_HANDLE_VALUE;
        CloseHandle(pinned);pinned=INVALID_HANDLE_VALUE;
        status(L"Cannot start update client",BAD);
        SetWindowTextW(view,L"Windows could not start Client\\Update.exe. You can still select a channel and play offline.");
        failed(L"Could not start the SLEX updater.",e);return;
    }
    CloseHandle(si.hStdInput);CloseHandle(pi.hThread);
    running(kind,pi.hProcess);
}

static void poll(void)
{
    DWORD code=0;int prior=busy;WCHAR current[42];int havecode;
    if(!worker){refresh();return;}
    if(prior!=PLAY)viewlog();
    if(WaitForSingleObject(worker,0)==WAIT_TIMEOUT)return;
    havecode=GetExitCodeProcess(worker,&code);
    if(!havecode)code=1;
    CloseHandle(worker);worker=NULL;
    if(prior!=PLAY){
        CloseHandle(writer);writer=INVALID_HANDLE_VALUE;
        CloseHandle(pinned);pinned=INVALID_HANDLE_VALUE;
        viewlog();refresh();
        if(prior==STARTCHECK && code==42)transferred=1;
        else if((prior==STARTCHECK||prior==ONLINE) && code==43){
            status(L"Game in progress. Keeping this build",GOLD);
            if(prior==ONLINE && MessageBoxW(hub,
                L"Switch builds while a game is in progress?\n\nYour character stays in the current build. Use Rollback to return to it. Choose No to keep playing here.",
                TITLE,MB_YESNO|MB_ICONWARNING|MB_DEFBUTTON2)==IDYES){
                running(0,NULL);action(CONFIRMED);return;
            }
        }
        else if(prior==STARTCHECK && code && valid && !blocked)status(L"Check incomplete. Offline play available",GOLD);
        else if(code || !valid)status(L"Action stopped. Check the log below.",BAD);
        else if(prior==STARTCHECK && skipped_startup)status(L"Ready to play offline",MINT);
        else if(prior==ONLINE||prior==CONFIRMED||prior==STARTCHECK)status(L"Update check complete",MINT);
        else if(prior==RECOVER)status(L"Launch failed. Previous game restored",GOLD);
        else status(L"Previous game restored",MINT);
        if(last_size<1)SetWindowTextW(view,L"The updater returned no output. Check that both launcher files were extracted.");
    }else{
        ShowWindow(hub,SW_RESTORE);
        if(havecode && (code==1223 || code==0xc000013a))
            status(L"Launch cancelled",GOLD);
        else status(code?L"Game closed with an error":L"Ready to play",code?BAD:MINT);
        if(trial && havecode && active(current) && !wcscmp(current,playing)){
            if(!code)accepted(playing);
            else if(code!=1223 && code!=0xc000013a && pending(playing)){
                running(0,NULL);trial=0;action(RECOVER);return;
            }
        }
        trial=0;
    }
    running(0,NULL);
}

static int monitoring_trial(void)
{
    return busy==PLAY && trial;
}

static void show_log(void)
{
    INT_PTR result;
    if(wcslen(root)+COUNT(LOG)>COUNT(application))return;
    wcscpy(application,root);wcscat(application,LOG);
    result=(INT_PTR)ShellExecuteW(hub,L"open",application,NULL,root,SW_SHOWNORMAL);
    if(result<=32)failed(L"Cannot open the update log.",(DWORD)result);
}

/* A small top-down RGB DIB. The landscape is drawn once. Only the stars
 * and window lights are refreshed on subsequent frames. */
#define SKY_H 144
static unsigned int sky[SKY_H][WIDTH],night[SKY_H][WIDTH];

static int sat(int k){return k<0?0:k>255?255:k;}
static unsigned int colour(int r,int g,int b)
{
    return ((unsigned)sat(r)<<16)|((unsigned)sat(g)<<8)|(unsigned)sat(b);
}
static unsigned int blend(unsigned int a,unsigned int b,int t)
{
    int c=sat(t),d=255-c;
    return colour(((a>>16)*d+(b>>16)*c)/255,
                  (((a>>8)&255)*d+((b>>8)&255)*c)/255,
                  ((a&255)*d+(b&255)*c)/255);
}
static unsigned int dust(unsigned int a)
{
    a^=a>>16;a*=0x7feb352dU;a^=a>>15;a*=0x846ca68bU;return a^(a>>16);
}
static void point(int x,int y,unsigned int c,int opacity)
{
    if((unsigned)x<WIDTH && (unsigned)y<SKY_H)
        sky[y][x]=blend(sky[y][x],c,opacity);
}
static void glow(int x,int y,int r,unsigned int c,int opacity)
{
    int i,j;
    for(j=-r;j<=r;++j)for(i=-r;i<=r;++i){
        int a=r*r-i*i-j*j;
        if(a>0)point(x+i,y+j,c,opacity*a/(r*r));
    }
}
static void tower(int x,int y,int r,int roof)
{
    int i,j;
    for(j=y-roof;j<SKY_H;++j){
        int k=j<y?(j-y+roof)*(r+3)/roof:r;
        for(i=-k;i<=k;i++)
            point(x+i,j,i==-k?0x6b668d:i<0?0x282447:0x12132b,255);
        if(j==y||j==y+3)
            for(i=-r-2;i<=r+2;i++)point(x+i,j,0x090d1b,255);
    }
    for(j=y-roof-6;j<=y-roof;++j)point(x,j,0xf6d791,255);
    for(j=y+8;j<y+23;j+=9)
        for(i=-r+3;i<=r-3;i+=5){
            glow(x+i,j,4,0xf19952,72);
            point(x+i,j-1,0xffd698,245);point(x+i,j,0xffb356,255);
            point(x+i,j+1,0xff9037,240);
        }
}
static void landscape(void)
{
    int x,y,i,j,cx=WIDTH/2;
    for(x=0;x<WIDTH;++x){
        double wave=sin(x*.025)+.54*sin(x*.049+.6);
        double curtain=.8+.14*sin(.22*x)+.06*sin(.69*x);
        int mountain=101+(int)(12*sin(x*.027)+6*sin(x*.089)+3*sin(.25*x))+(int)(dust(x)%5);
        int peak=118+(int)(7*sin(.056*x)+3*sin(.13*x))+(int)(dust(x*19)%4);
        int v1=80+(int)(21*wave),v2=57+(int)(17*sin(.032*x+1.8));
        for(y=0;y<SKY_H;++y){
            int dx=x-cx,dy=y-48,dist=dx*dx+dy*dy;
            int d1=y-v1,d2=y-v2;
            unsigned int col=blend(0x0a0a20,0x6551ae,y*y/60);
            col=blend(col,0x39edcf,(int)((d1>0?149-d1*11:149+d1*2)*curtain));
            col=blend(col,0xb794fc,(int)((d2>0?123-d2*5:123+d2*3)*curtain));
            col=blend(col,0xc99af5,175-dist/44);
            if(dist>=43*43-35 && dist<=43*43+35)col=blend(col,0xffe4bb,182);
            if(dist<=33*33)col=blend(0xfff2c6,0xf7ab9e,(dy+34)*3);
            if(y>=mountain)col=0x333158;
            if(y>=peak)col=0x201e41;
            col=blend(col,0x0c0c20,(abs(dx)-59)*2);
            sky[y][x]=col;
        }
    }
    tower(cx,71,9,30);tower(cx-19,87,6,22);tower(cx+17,90,6,26);
    tower(cx+30,107,4,18);tower(cx-32,109,5,14);
    for(x=0;x<WIDTH;x++){
        int ridge=95+abs(x-cx)/2+(int)(dust(x)%5);
        int front=132+(int)(5*sin(x*.049)+4*sin(x*.081));
        if(front<ridge)ridge=front;
        for(y=ridge;y<SKY_H;++y)point(x,y,0x0b0d20,255);
        if(dust(x+903)%9==0 && abs(x-cx)>51){
            int h=7+(int)(dust(x+57)%18);
            for(j=0;j<=h;j++){
                int radius=(j+j%5)/5;
                for(i=-radius;i<=radius;i++)
                    point(x+i,ridge-h+j,0x0b0d20,255);
            }
        }
    }
    memcpy(night,sky,sizeof sky);
}
static void starlight(unsigned int ms)
{
    int i,k;
    memcpy(sky,night,sizeof sky);
    for(i=0;i<152;++i){
        unsigned int s=dust(i+8);
        int x=(int)(s%WIDTH),y=(int)((s>>12)%108);
        int pulse=(int)((ms/(12+s%15)+s)%360);
        if(pulse>180)pulse=360-pulse;
        if((y>24&&y<112&&(x<296||x>456))||(abs(x-WIDTH/2)<42&&y>12))continue;
        if(i%10==0){
            glow(x,y,5,0x97e6ff,pulse/2);
            for(k=-3;k<=3;k++){
                point(x,y+k,0xffdeb5,pulse-abs(k)*38);
                point(x+k,y,0xb8f6ff,pulse-abs(k)*50);
            }
        }
        point(x,y,0xfff8dc,pulse+35);
    }
    for(i=0;i<22;++i){
        unsigned int seed=dust(80+i);
        int age=(int)((ms/(47+i)+seed)%88);
        int x=WIDTH/2-111+(int)(seed%223)+(int)(6*sin(age*.075+i));
        int y=134-age;
        int brightness=age<44?age*5:(88-age)*5;
        glow(x,y,4,0xff9740,brightness/3);
        point(x,y,0xffe5a1,brightness);
    }
}

static BOOL animate;
static HFONT face(const WCHAR *name,int size,int weight)
{
    return CreateFontW(-size,0,0,0,weight,FALSE,FALSE,FALSE,DEFAULT_CHARSET,
         OUT_DEFAULT_PRECIS,CLIP_DEFAULT_PRECIS,CLEARTYPE_QUALITY,0,name);
}
static void box(HDC dc,int x,int y,int w,int h,COLORREF c)
{
    RECT r={x,y,x+w,y+h};
    SetDCBrushColor(dc,c);FillRect(dc,&r,(HBRUSH)GetStockObject(DC_BRUSH));
}
static void label(HDC dc,int x,int y,int w,int h,HFONT f,COLORREF color,const WCHAR *text,UINT align)
{
    RECT r={x,y,x+w,y+h};HGDIOBJ old=SelectObject(dc,f);
    SetTextColor(dc,color);SetBkMode(dc,TRANSPARENT);
    DrawTextW(dc,text,-1,&r,DT_NOPREFIX|DT_SINGLELINE|DT_VCENTER|DT_END_ELLIPSIS|align);
    SelectObject(dc,old);
}
static void lozenge(HDC dc,int x,int y,int radius,COLORREF col)
{
    int k;
    for(k=-radius;k<=radius;k++)
        box(dc,x-radius+abs(k),y+k,1+2*(radius-abs(k)),1,col);
}
static void rule(HDC dc,int x,int y,int w,COLORREF c)
{
    box(dc,x,y,w,1,c);
    lozenge(dc,x,y,2,c);lozenge(dc,x+w,y,2,c);
}
static void paint(HWND win)
{
    PAINTSTRUCT ps;BITMAPINFO bitmap={0};
    HDC dc=BeginPaint(win,&ps);
    if(ps.rcPaint.top<SKY_H){
        HDC frame=CreateCompatibleDC(dc);
        HBITMAP surface=frame?CreateCompatibleBitmap(dc,WIDTH,SKY_H):NULL;
        HGDIOBJ prior=surface?SelectObject(frame,surface):NULL;
        HDC dst=prior?frame:dc;
        bitmap.bmiHeader.biSize=sizeof(BITMAPINFOHEADER);
        bitmap.bmiHeader.biWidth=WIDTH;bitmap.bmiHeader.biHeight=-SKY_H;
        bitmap.bmiHeader.biPlanes=1;bitmap.bmiHeader.biBitCount=32;
        starlight(animate?(unsigned int)GetTickCount64():1000);
        SetDIBitsToDevice(dst,0,0,WIDTH,SKY_H,0,0,0,SKY_H,sky,&bitmap,DIB_RGB_COLORS);
        lozenge(dst,63,68,39,RGB(103,92,91));lozenge(dst,63,68,38,BG);
        lozenge(dst,63,68,33,RGB(72,71,105));
        lozenge(dst,63,68,32,RGB(35,37,67));
        if(hero)DrawIconEx(dst,42,47,hero,42,42,0,NULL,DI_NORMAL);
        label(dst,117,33,208,48,titlefont,RGB(255,238,195),L"SLEX Tiled",DT_LEFT);
        label(dst,119,82,201,24,mono,MINT,L"1.5.0   /   WINDOWS x64",DT_LEFT);
        label(dst,467,45,283,20,mono,GOLD,
              active_source==0?L"ACTIVE BUILD   /   OFFICIAL TAG":
              active_source==1?L"ACTIVE BUILD   /   EXPERIMENTAL":L"ACTIVE BUILD",DT_RIGHT);
        label(dst,452,69,298,28,mono,valid?INK:BAD,build_label,DT_RIGHT);
        if(prior){
            BitBlt(dc,0,0,WIDTH,SKY_H,frame,0,0,SRCCOPY);
            SelectObject(frame,prior);
        }
        if(surface)DeleteObject(surface);
        if(frame)DeleteDC(frame);
    }
    if(ps.rcPaint.bottom>SKY_H){
        box(dc,0,SKY_H,WIDTH,HEIGHT-SKY_H,BG);
        rule(dc,30,151,342,LINE);rule(dc,408,151,342,LINE);
        lozenge(dc,390,151,6,GOLD);lozenge(dc,390,151,4,BG);lozenge(dc,390,151,1,MINT);
        label(dc,30,221,351,23,small,SOFT,L"Launch the active build offline",DT_CENTER);
        label(dc,399,221,351,23,small,SOFT,L"Check the selected release channel",DT_CENTER);
        COLORREF statusink=valid&&!blocked?accent:BAD;
        lozenge(dc,36,270,5,statusink);
        label(dc,51,253,605,32,normal,statusink,
              !valid?L"Invalid selection. Check Releases / CURRENT.":
              blocked>0?L"Build withdrawn. Choose Update or Rollback.":
              blocked<0?L"Cannot read withdrawals. Check for updates.":state,DT_LEFT);
        if(busy && busy!=PLAY){
            int travel=(int)((GetTickCount64()/16)%200);
            if(travel>100)travel=200-travel;
            rule(dc,620,270,130,LINE);box(dc,620+travel,269,30,3,GOLD);
        }
        box(dc,30,293,720,119,LINE);box(dc,31,294,718,117,SLAB);
        box(dc,30,293,18,1,GOLD);box(dc,30,293,1,12,GOLD);
        box(dc,732,411,18,1,GOLD);box(dc,749,400,1,12,GOLD);
        label(dc,26,486,728,30,small,SOFT,
            experimental==1?L"Experimental follows development commits. Each build has its own saves.":
            experimental==0?L"Stable receives approved releases from official tags. Each build has its own saves.":
            L"Check the channel files before updating. You can still play offline.",DT_CENTER);
    }
    EndPaint(win,&ps);
}
static void button(DRAWITEMSTRUCT *item)
{
    WCHAR caption[64];HDC dc=item->hDC;RECT r=item->rcItem;
    int w=r.right,h=r.bottom,primary=item->CtlID==PLAY,updatebtn=item->CtlID==ONLINE;
    int disabled=item->itemState&ODS_DISABLED,pressed=item->itemState&ODS_SELECTED;
    int focus=item->itemState&ODS_FOCUS,k;
    COLORREF edge=disabled?LINE:primary?MINT:updatebtn?RGB(189,167,251):focus?GOLD:RGB(86,80,124);
    COLORREF text=disabled?RGB(145,144,170):primary&&!pressed?RGB(11,32,43):INK;
    GetWindowTextW(item->hwndItem,caption,COUNT(caption));
    box(dc,0,0,w,h,edge);
    for(k=1;k<h-1;k++){
        int shade=(h-k)*28/h;
        COLORREF c=disabled?SLAB:pressed?LINE:primary?RGB(94+shade,206+shade,190+shade):
            updatebtn?RGB(60+shade,44+shade,103+shade):RGB(26+shade/3,25+shade/3,50+shade/3);
        box(dc,1,k,w-2,1,c);
    }
    if(primary||updatebtn){
        COLORREF mark=disabled?LINE:primary&&!pressed?RGB(51,141,143):edge;
        rule(dc,21,h/2,43,mark);rule(dc,w-64,h/2,43,mark);
        lozenge(dc,72,h/2,3,mark);lozenge(dc,w-72,h/2,3,mark);
    }
    label(dc,0,pressed?1:0,w,h,primary||updatebtn?keyfont:normal,text,caption,DT_CENTER);
    if(focus){
        InflateRect(&r,-4,-4);DrawFocusRect(dc,&r);
    }
}
static HWND addbutton(int id,int x,int y,int w,int h,const WCHAR *text)
{
    return CreateWindowW(L"BUTTON",text,WS_VISIBLE|WS_CHILD|WS_TABSTOP|BS_OWNERDRAW,
          x,y,w,h,hub,(HMENU)(INT_PTR)id,GetModuleHandleW(NULL),NULL);
}
static LRESULT CALLBACK window(HWND win,UINT msg,WPARAM wp,LPARAM lp)
{
    switch(msg){
    case WM_CREATE:
        hub=win;
        addbutton(PLAY,30,168,351,50,L"Play");
        addbutton(ONLINE,399,168,351,50,L"Update");
        addbutton(CHANNEL,30,432,284,44,L"Channel: Stable");
        addbutton(ROLLBACK,330,432,202,44,L"Rollback");
        addbutton(VIEWLOG,548,432,202,44,L"View log");
        view=CreateWindowExW(0,L"EDIT",L"Play opens the active build. Pick a channel below and press Update to install its latest release.\r\n\r\nRollback returns to the previous game and its saves.",
                 WS_CHILD|WS_VISIBLE|WS_VSCROLL|ES_MULTILINE|ES_READONLY|ES_AUTOVSCROLL,
                 43,305,694,95,win,(HMENU)(INT_PTR)110,GetModuleHandleW(NULL),NULL);
        if(!view || !GetDlgItem(win,PLAY) || !GetDlgItem(win,ONLINE) ||
           !GetDlgItem(win,CHANNEL) || !GetDlgItem(win,ROLLBACK) || !GetDlgItem(win,VIEWLOG))return -1;
        SendMessageW(view,WM_SETFONT,(WPARAM)mono,TRUE);
        EnableWindow(GetDlgItem(win,VIEWLOG),GetFileAttributesW(LOG)!=INVALID_FILE_ATTRIBUTES);
        refresh();
        if(!SetTimer(win,1,400,NULL))return -1;
        landscape();
        if(!SystemParametersInfoW(SPI_GETCLIENTAREAANIMATION,0,&animate,0))animate=TRUE;
        if(animate&&!SetTimer(win,2,50,NULL))animate=FALSE;
        return 0;
    case WM_SETFOCUS:SetFocus(GetDlgItem(win,busy?VIEWLOG:valid&&!blocked?PLAY:ROLLBACK));return 0;
    case WM_ERASEBKGND:return 1;
    case WM_PAINT:paint(win);return 0;
    case WM_CTLCOLORSTATIC:case WM_CTLCOLOREDIT:
        SetBkColor((HDC)wp,SLAB);SetTextColor((HDC)wp,INK);return (LRESULT)paper;
    case WM_DRAWITEM:button((DRAWITEMSTRUCT*)lp);return TRUE;
    case WM_COMMAND:
        if(HIWORD(wp)!=BN_CLICKED)return 0;
        if(LOWORD(wp)==VIEWLOG)show_log();
        else if(!busy)switch(LOWORD(wp)){
            case PLAY:play();break;
            case ONLINE:case CHANNEL:case ROLLBACK:action(LOWORD(wp));break;
        }
        return 0;
    case WM_TIMER:
        if(wp==2){
            if(!IsIconic(win) && busy!=PLAY && GetActiveWindow()==win){
                RECT banner={0,0,WIDTH,SKY_H};
                InvalidateRect(win,&banner,FALSE);
            }
            return 0;
        }
        if(busy && busy!=PLAY){
            RECT area={613,259,756,278};
            InvalidateRect(win,&area,FALSE);
        }
        {
            int checking=busy==STARTCHECK;
            poll();
            if(transferred)DestroyWindow(win);
            else if(checking && !busy && valid && !blocked && GetActiveWindow()==win &&
                    (!GetFocus() || GetFocus()==win))
                SetFocus(GetDlgItem(win,PLAY));
        }
        return 0;
    case WM_CLOSE:
        if(monitoring_trial()){
            MessageBoxW(win,L"Close the game first so the launcher can check its first run and restore the previous build if needed.",TITLE,MB_OK|MB_ICONINFORMATION);
            return 0;
        }
        if(busy && busy!=PLAY){
            MessageBoxW(win,L"An update is running. Keep the launcher open until it finishes. You can minimize it.",TITLE,MB_OK|MB_ICONINFORMATION);
            return 0;
        }
        DestroyWindow(win);return 0;
    case WM_DESTROY:KillTimer(win,1);KillTimer(win,2);PostQuitMessage(0);return 0;
    }
    return DefWindowProcW(win,msg,wp,lp);
}

int WINAPI WinMain(HINSTANCE app,HINSTANCE previous,LPSTR args,int show)
{
    WNDCLASSW wc={0};MSG msg;WCHAR *sep;
    RECT r={0,0,WIDTH,HEIGHT};
    DWORD style=WS_OVERLAPPED|WS_CAPTION|WS_SYSMENU|WS_MINIMIZEBOX|WS_CLIPCHILDREN;
    DWORD n=GetModuleFileNameW(NULL,root,COUNT(root));
    (void)previous;(void)args;
    if(!n || n>=COUNT(root) || !(sep=wcsrchr(root,L'\\')))goto start_failed;
    sep[1]=0;
    wcscpy(hubdir,root);
    /* A verified side-by-side pair lives under Client\Hub-<build>-<digest>. */
    sep=wcsrchr(root,L'\\');
    if(sep && sep>root){
        *sep=0;
        WCHAR *leaf=wcsrchr(root,L'\\');
        if(leaf && !wcsncmp(leaf+1,L"Hub-",4) && leaf-root>=7 &&
           !wcsncmp(leaf-7,L"\\Client",7)) *(leaf-6)=0;
        else *sep=L'\\';
    }
    if(!SetCurrentDirectoryW(root))goto start_failed;
    hero=LoadIconW(app,MAKEINTRESOURCEW(101));
    small=face(L"Segoe UI",15,FW_NORMAL);normal=face(L"Segoe UI",17,FW_SEMIBOLD);
    titlefont=face(L"Palatino Linotype",38,FW_BOLD);keyfont=face(L"Segoe UI",21,FW_BOLD);
    mono=face(L"Consolas",15,FW_NORMAL);paper=CreateSolidBrush(SLAB);
    wc.hInstance=app;wc.lpfnWndProc=window;wc.lpszClassName=L"SlexTiledLauncher13";
    wc.hCursor=LoadCursorW(NULL,MAKEINTRESOURCEW(32512));wc.hIcon=hero;
    if(!RegisterClassW(&wc) || !AdjustWindowRect(&r,style,FALSE))goto start_failed;
    hub=CreateWindowW(wc.lpszClassName,TITLE,style,CW_USEDEFAULT,CW_USEDEFAULT,
          r.right-r.left,r.bottom-r.top,NULL,NULL,app,NULL);
    if(!hub)goto start_failed;
    ShowWindow(hub,show);UpdateWindow(hub);
    if(wcscmp(hubdir,root))wcscpy(LOG,L"Client.log");
    action(STARTCHECK);
    while(GetMessageW(&msg,NULL,0,0)>0){
        if(msg.message==WM_KEYDOWN && msg.wParam==VK_RETURN){
            HWND f=GetFocus();
            if(f && GetParent(f)==hub && f!=view && IsWindowEnabled(f) && !(msg.lParam&(1L<<30)))
                SendMessageW(f,BM_CLICK,0,0);
            continue;
        }
        if(msg.message==WM_KEYDOWN && msg.wParam==VK_TAB){
            HWND next=GetNextDlgTabItem(hub,GetFocus(),GetKeyState(VK_SHIFT)<0);
            if(next)SetFocus(next);
            continue;
        }
        TranslateMessage(&msg);DispatchMessageW(&msg);
    }
    if(worker)CloseHandle(worker);
    DeleteObject(small);DeleteObject(normal);DeleteObject(titlefont);DeleteObject(keyfont);
    DeleteObject(mono);DeleteObject(paper);return 0;
start_failed:
    MessageBoxW(NULL,L"Cannot open the launcher. Extract the entire ZIP to a short local folder.",TITLE,MB_ICONERROR|MB_OK);return 1;
}

