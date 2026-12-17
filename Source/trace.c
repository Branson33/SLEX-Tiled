/* Windows startup diagnostics */
#include <windows.h>
#include <stdio.h>
#include <errno.h>
#include <string.h>
static HANDLE loghandle=INVALID_HANDLE_VALUE;
static void line(const char *s) {
 DWORD n;
 if(loghandle==INVALID_HANDLE_VALUE)return;
 WriteFile(loghandle,s,(DWORD)strlen(s),&n,NULL);
 WriteFile(loghandle,"\r\n",2,&n,NULL);
}
static LONG WINAPI failure(EXCEPTION_POINTERS *e){
 char buf[180]; MEMORY_BASIC_INFORMATION m;
 void *pc=e->ExceptionRecord->ExceptionAddress;
 if(VirtualQuery(pc,&m,sizeof m)){
 snprintf(buf,sizeof buf,"Exception 0x%08lX in %s at offset 0x%llX",e->ExceptionRecord->ExceptionCode,
 m.AllocationBase==(void*)GetModuleHandleA(NULL)?"SLEX.exe":"external module",
 (unsigned long long)pc-(unsigned long long)m.AllocationBase);
 line(buf);
 }
 return EXCEPTION_CONTINUE_SEARCH;
}
void slex_trace(const char *stage){
 int saved_errno=errno;
 DWORD saved_error=GetLastError();
 if(!stage){
 loghandle=CreateFileA("SLEX-startup.log",GENERIC_WRITE,FILE_SHARE_READ|FILE_SHARE_WRITE,NULL,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,NULL);
 SetUnhandledExceptionFilter(failure);
#ifdef SLEX_V50
 line("SLEX Tiled 1.2 x64 / 5.0 save compatibility - entered main");
#else
 line("SLEX Tiled 1.2 x64 - entered main");
#endif
 }else line(stage);
 errno=saved_errno;
 SetLastError(saved_error);
}
