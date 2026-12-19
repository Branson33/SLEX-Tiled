/* SLEX Tiled 1.4.3 desktop hub. Check for updates on opening. Play remains offline.
 * Link with crypt32, shell32, user32 and gdi32. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <shellapi.h>
#include <wincrypt.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

#define TITLE L"SLEX Tiled 1.4.3"
#define COUNT(a) (sizeof(a)/sizeof((a)[0]))
#define ROOT_CAP 32768
#define WIDTH 704
#define HEIGHT 484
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
#define BG RGB(10,18,22)
#define SLAB RGB(20,33,38)
#define LINE RGB(52,76,82)
#define INK RGB(235,242,237)
#define SOFT RGB(173,194,197)
#define MINT RGB(134,223,194)
#define GOLD RGB(248,201,119)
#define BAD RGB(255,158,146)

enum { PLAY=101, ONLINE, CHANNEL, ROLLBACK, VIEWLOG, RECOVER, STARTCHECK, CONFIRMED };
static const char client_hash[]=CLIENT_SHA256;
typedef char check_hash_len[(sizeof client_hash==65)?1:-1];
static WCHAR root[ROOT_CAP], application[ROOT_CAP], command[ROOT_CAP], cwd[ROOT_CAP];
static WCHAR hubdir[ROOT_CAP];
static int transferred;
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
    last_size=-1;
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
static void paint(HWND win)
{
    PAINTSTRUCT ps;
    HDC dc=BeginPaint(win,&ps);
    box(dc,0,0,WIDTH,HEIGHT,BG);box(dc,0,0,WIDTH,90,SLAB);
    box(dc,0,89,WIDTH,1,LINE);
    if(hero)DrawIconEx(dc,26,21,hero,48,48,0,NULL,DI_NORMAL);
    label(dc,89,14,260,39,titlefont,INK,L"SLEX Tiled",DT_LEFT);
    label(dc,91,53,275,22,mono,GOLD,L"1.4.3   /   WINDOWS x64",DT_LEFT);
    label(dc,336,17,341,20,mono,SOFT,
          active_source==0?L"ACTIVE BUILD   /   OFFICIAL TAG":
          active_source==1?L"ACTIVE BUILD   /   EXPERIMENTAL":L"ACTIVE BUILD",DT_RIGHT);
    label(dc,327,40,350,28,mono,valid?MINT:BAD,build_label,DT_RIGHT);
    label(dc,26,164,350,25,small,SOFT,L"Play the selected build offline",DT_LEFT);
    label(dc,381,164,297,25,small,SOFT,L"Check the selected release channel",DT_RIGHT);
    box(dc,26,206,652,1,LINE);
    label(dc,26,217,510,32,normal,valid&&!blocked?accent:BAD,
          !valid?L"Invalid selection. Check Releases / CURRENT.":
          blocked>0?L"Build withdrawn. Choose Update or Rollback.":
          blocked<0?L"Cannot read withdrawals. Check for updates.":state,DT_LEFT);
    if(busy && busy!=PLAY){
        int travel=(int)((GetTickCount64()/16)%200);
        if(travel>100)travel=200-travel;
        box(dc,542,231,136,3,LINE);box(dc,542+travel,231,36,3,GOLD);
    }
    box(dc,26,257,652,115,LINE);box(dc,27,258,650,113,SLAB);
    label(dc,26,439,652,31,small,SOFT,
      experimental==1?L"Experimental follows development commits. Each build has its own saves.":
      experimental==0?L"Stable receives approved releases from official tags. Each build has its own saves.":
      L"Check the channel files before updating. You can still play offline.",DT_LEFT);
    EndPaint(win,&ps);
}
static void button(DRAWITEMSTRUCT *item)
{
    WCHAR caption[64];HDC dc=item->hDC;
    RECT r=item->rcItem;
    int w=r.right,h=r.bottom,primary=item->CtlID==PLAY,updatebtn=item->CtlID==ONLINE;
    int disabled=item->itemState&ODS_DISABLED,pressed=item->itemState&ODS_SELECTED;
    COLORREF field=disabled?SLAB:pressed?LINE:primary?MINT:updatebtn?GOLD:SLAB;
    COLORREF text=disabled?RGB(104,126,127):pressed?INK:primary||updatebtn?BG:INK;
    GetWindowTextW(item->hwndItem,caption,COUNT(caption));
    box(dc,0,0,w,h,LINE);box(dc,1,1,w-2,h-2,field);
    label(dc,0,pressed?1:0,w,h,primary||updatebtn?keyfont:normal,text,caption,DT_CENTER);
    if(item->itemState&ODS_FOCUS){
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
        addbutton(PLAY,26,111,318,49,L"Play");
        addbutton(ONLINE,360,111,318,49,L"Update");
        addbutton(CHANNEL,26,390,264,42,L"Channel: Stable");
        addbutton(ROLLBACK,302,390,187,42,L"Rollback");
        addbutton(VIEWLOG,501,390,177,42,L"View log");
        view=CreateWindowExW(0,L"EDIT",L"Play opens the active build. Pick a channel below and press Update to install its latest release.\r\n\r\nRollback returns to the previous game and its saves.",
                 WS_CHILD|WS_VISIBLE|WS_VSCROLL|ES_MULTILINE|ES_READONLY|ES_AUTOVSCROLL,
                 37,269,630,95,win,(HMENU)(INT_PTR)110,GetModuleHandleW(NULL),NULL);
        if(!view || !GetDlgItem(win,PLAY) || !GetDlgItem(win,ONLINE) ||
           !GetDlgItem(win,CHANNEL) || !GetDlgItem(win,ROLLBACK) || !GetDlgItem(win,VIEWLOG))return -1;
        SendMessageW(view,WM_SETFONT,(WPARAM)mono,TRUE);
        EnableWindow(GetDlgItem(win,VIEWLOG),GetFileAttributesW(LOG)!=INVALID_FILE_ATTRIBUTES);
        refresh();
        if(!SetTimer(win,1,400,NULL))return -1;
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
        if(busy && busy!=PLAY){
            RECT area={26,217,678,249};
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
    case WM_DESTROY:PostQuitMessage(0);return 0;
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
    titlefont=face(L"Segoe UI",30,FW_BOLD);keyfont=face(L"Segoe UI",21,FW_BOLD);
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
