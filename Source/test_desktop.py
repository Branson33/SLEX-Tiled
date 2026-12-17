"""Host-side Win32 launch contract tests and optional GUI PE validation.

Run with no arguments for the mocked launch tests or pass the packaged
desktop launcher and (optionally) the 5.0 desktop launcher, in that order.
This is not a substitute for a Windows play test.
"""
from pathlib import Path
import ast
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
HEADER = r'''
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <wchar.h>
#include <string.h>
typedef uint32_t DWORD;
typedef int32_t LONG;
typedef int BOOL, HANDLE, HINSTANCE, MSG;
typedef wchar_t WCHAR;
typedef char *LPSTR;
typedef struct {HANDLE hProcess, hThread; DWORD dwProcessId;} PROCESS_INFORMATION;
typedef struct {DWORD cb, dwFlags, wShowWindow;} STARTUPINFOW;
#define WINAPI
#define ERROR_ENVVAR_NOT_FOUND 203
#define ERROR_BAD_PATHNAME 161
#define ERROR_BAD_LENGTH 24
#define INVALID_HANDLE_VALUE -1
#define FILE_APPEND_DATA 4
#define FILE_SHARE_READ 1
#define FILE_SHARE_WRITE 2
#define OPEN_ALWAYS 4
#define FILE_ATTRIBUTE_NORMAL 128
#define MB_OK 0
#define MB_ICONERROR 16
#define FALSE 0
#define PM_NOREMOVE 0
#define CREATE_NO_WINDOW 0x08000000u
#define INFINITE 0xffffffffu
#define WAIT_OBJECT_0 0

enum {
    NORMAL, MISSING, NONZERO, FAILURE_PATH, TRUNCATED, FAILURE_CD, FAILURE_ENV,
    WAIT_FAILED, BAD_STATUS, UNC, DRIVE, NO_LOG, EMPTY_ASCII, DIRECT, NO_SEPARATOR,
    COUNT_CASES
};
static int scenario;
static DWORD error_code = 5;
static int launched, closed, cwd, env, notified, focus, logged, waited;
static const WCHAR *directory;
static const WCHAR *original_args =
    L"\"C:\\Games & 50% Ω\\SLEX Tiled.exe\" -u \"A B\" \"\" -r \"quoted\\\"name\"";
static DWORD GetLastError(void) {return error_code;}
static DWORD GetModuleFileNameW(void *module, WCHAR *path, DWORD cap) {
    assert(!module && cap > 260);
    if (scenario == FAILURE_PATH) return 0;
    if (scenario == TRUNCATED) return cap;
    assert(wcslen(directory)+32 < cap);
    wcscpy(path,directory);
    wcscat(path,L"SLEX Tiled.exe");
    return (DWORD)wcslen(path);
}
static BOOL SetCurrentDirectoryW(const WCHAR *path) {
    assert(!wcscmp(path,directory));
    if (scenario == FAILURE_CD) return 0;
    cwd = 1;
    return 1;
}
static BOOL SetEnvironmentVariableW(const WCHAR *name, const WCHAR *value) {
    assert(cwd);
    if (scenario == FAILURE_ENV) return 0;
    if (!wcscmp(name,L"NETHACKDIR")) {assert(!wcscmp(value,L"."));env |= 1;}
    else if (!wcscmp(name,L"SLEX_DESKTOP")) {assert(!wcscmp(value,L"1"));env |= 2;}
    else {assert(!wcscmp(name,L"SLEX_ASCII") && !value);env |= 4;
          if (scenario == EMPTY_ASCII) {error_code=ERROR_ENVVAR_NOT_FOUND;return 0;}}
    return 1;
}
static const WCHAR *GetCommandLineW(void) {return original_args;}
static void PeekMessageW(MSG *msg, void *wnd, DWORD a, DWORD b, DWORD how) {
    assert(msg && !wnd && !a && !b && how==PM_NOREMOVE);
}
static BOOL CreateProcessW(const WCHAR *exe, WCHAR *cmd, void *sa, void *ta,
        BOOL inherit, DWORD flags, void *environment, const WCHAR *dir,
        STARTUPINFOW *si, PROCESS_INFORMATION *pi) {
    WCHAR expected[32768];
    assert(cwd && env == 7);
    wcscpy(expected,directory);
#ifdef SLEX_V50
    wcscat(expected,L"Continue-5.0.exe");
#else
    wcscat(expected,L"SLEX.exe");
#endif
    assert(!wcscmp(exe,expected) && !wcscmp(dir,directory));
    assert(!wcscmp(cmd,original_args) && cmd != original_args);
    cmd[0]=0; /* CreateProcessW may modify its command-line argument. */
    assert(!sa && !ta && !inherit && flags==CREATE_NO_WINDOW && !environment);
    assert(si->cb==sizeof *si && !si->dwFlags);
    if (scenario==MISSING) {error_code=2;return 0;}
    pi->hThread=2;pi->hProcess=3;pi->dwProcessId=42;launched=1;
    return 1;
}
static void AllowSetForegroundWindow(DWORD pid) {
    assert(pid==42 && launched);focus++;
}
static DWORD WaitForSingleObject(HANDLE process,DWORD timeout) {
    assert(process==3 && timeout==INFINITE && closed==1);waited++;
    return scenario == WAIT_FAILED ? 0xffffffffu : WAIT_OBJECT_0;
}
static BOOL GetExitCodeProcess(HANDLE process,DWORD *code) {
    assert(process==3 && waited==1);
    if (scenario==BAD_STATUS) return 0;
    *code=scenario==NONZERO ? 0xc000001du : 0;
    return 1;
}
static HANDLE CreateFileW(const WCHAR *path,DWORD access,DWORD share,void *a,
                          DWORD creation,DWORD attr,void *b) {
    assert(cwd && !wcscmp(path,L"SLEX-startup.log"));
    assert(access==FILE_APPEND_DATA && share==(FILE_SHARE_READ|FILE_SHARE_WRITE));
    assert(!a && !b && creation==OPEN_ALWAYS && attr==FILE_ATTRIBUTE_NORMAL);
    return scenario==NO_LOG ? INVALID_HANDLE_VALUE : 4;
}
static void WriteFile(HANDLE h, const char *line,DWORD n,DWORD *written,void *ov) {
    assert(h==4 && strlen(line)==n && !ov);
    if (scenario==NONZERO) assert(strstr(line,"0xC000001D"));
    logged++;*written=n;
}
static void CloseHandle(HANDLE h) {
    if (h==4) {assert(logged);return;}
    assert((h==2 && !closed) || (h==3 && closed==1 && waited));closed++;
}
static void MessageBoxW(void *wnd,const WCHAR *text,const WCHAR *title,DWORD flags) {
    assert(!wnd && !wcscmp(title,L"SLEX Tiled 1.3") && flags==MB_ICONERROR);
    assert(wcsstr(text,L"SLEX-startup.log"));
    if (scenario==NONZERO) assert(wcsstr(text,L"-1073741795 (0xC000001D)"));
    notified++;
}
'''

HARNESS = r'''
#include "desktop.c"
int main(void) {
    for (scenario=0;scenario<COUNT_CASES;scenario++) {
        int rc, expected=0;
        launched=closed=cwd=env=notified=focus=logged=waited=0;
        error_code=5;
        directory=L"C:\\Games & 50% Ω\\";
        if (scenario==UNC) directory=L"\\\\server\\share\\SLEX\\";
        if (scenario==DRIVE) directory=L"D:\\";
        if (scenario==DIRECT) original_args=L"SLEX.exe -X -u b";
        if (scenario==NO_SEPARATOR) directory=L"";
        switch(scenario) {
            case NONZERO:expected=(int)0xc000001du;break;
            case MISSING:expected=2;break;
            case TRUNCATED:case NO_SEPARATOR:expected=ERROR_BAD_PATHNAME;break;
            case FAILURE_PATH:case FAILURE_CD:case FAILURE_ENV:
            case WAIT_FAILED:case BAD_STATUS:expected=5;break;
        }
        folder[0]=0; /* Fresh process static storage. */
        rc=WinMain(0,0,NULL,0);
        assert(rc==expected && notified==!!expected);
        assert(focus==launched && closed==launched*2 && waited==launched);
        assert(logged==(cwd && scenario!=NO_LOG));
    }
    printf("%d desktop launcher scenarios passed\n",COUNT_CASES);
    return 0;
}
'''


ENGINE_PRELUDE = r'''
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>
typedef int HWND;
typedef unsigned long DWORD;
#define MB_OK 0
#define MB_ICONINFORMATION 64
#define MB_YESNO 4
#define MB_DEFBUTTON2 256
#define MB_ICONWARNING 48
#define IDYES 6
#define IDNO 7
int tiled_discard(void){return 1;}
void tile_close_request(HWND);
static int clicks, confirmed, killed, choice, pages;
static size_t delivered;
static void slex_trace(const char *s) {
    assert(strstr(s,"explicitly confirmed"));
    confirmed++;
}
static int GetCurrentProcess(void) {return 42;}
static void TerminateProcess(int handle,int rc) {
    assert(handle==42 && !rc && confirmed==killed+1);
    killed++;
}
static int MessageBoxW(HWND win, const wchar_t *text,const wchar_t *title,int flags) {
    assert(win==17 && !wcscmp(title,L"SLEX Tiled 1.3"));
    assert(wcsstr(text,L"Shift+S") && wcsstr(text,L"without saving"));
    assert(flags==(MB_YESNO|MB_DEFBUTTON2|MB_ICONWARNING));
    clicks++;
    if (clicks==1) tile_close_request(win); /* Reentrant WM_CLOSE */
    return choice;
}
static void MessageBoxA(void *win,const char *text,const char *title,int flags) {
    assert(!win && !strcmp(title,"SLEX Tiled 1.3") && flags==MB_ICONINFORMATION);
    pages++;
    delivered+=strlen(text);
}
'''
ENGINE_TEST = r'''
int main(void) {
    char longmsg[5000];
    (void)cmode;
    assert(desktop_mode());
    choice=IDNO;tile_close_request(17);
    assert(clicks==1 && !confirmed && !killed);
    choice=0;tile_close_request(17);
    assert(clicks==2 && !confirmed && !killed);
    choice=IDYES;tile_close_request(17);
    assert(clicks==3 && confirmed==1 && killed==1);
    desktop_message("\n");
    desktop_message("\n");
    desktop_flush();
    assert(!pages && !delivered);
    desktop_message("--help");
    desktop_message(" and scores");
    assert(!pages);
    desktop_flush();
    assert(pages==1 && delivered==17);
    memset(longmsg,'a',sizeof longmsg-1);
    longmsg[sizeof longmsg-1]=0;
    desktop_message(longmsg);
    desktop_flush();
    assert(pages==3 && delivered==5016);
    puts("Desktop close confirmation and raw output tests passed");
    return 0;
}
'''


# The full rebuild also gives us the transformed nttty.c. Exercise its real
# startup branch with deterministic Win32 stand-ins and explicit failure cases.
CONSOLE_PRELUDE = r'''
#include <assert.h>
#include <stdlib.h>
#include <string.h>
typedef int HANDLE;
typedef unsigned long DWORD;
typedef struct {int X,Y;} COORD;
typedef struct {
    COORD dwSize, dwCursorPosition;
    struct {int Left,Top,Right,Bottom;} srWindow;
} CONSOLE_SCREEN_BUFFER_INFO;
#define TRUE 1
#define STD_INPUT_HANDLE 11
#define STD_OUTPUT_HANDLE 12
#define ENABLE_PROCESSED_INPUT 1
#define ENABLE_LINE_INPUT 2
#define ENABLE_ECHO_INPUT 4
#define ENABLE_WINDOW_INPUT 8
#define ENABLE_MOUSE_INPUT 16
#define SET_IN_GAME 1
#define PHANDLER_ROUTINE int
#define CtrlHandler 23
static int scenario, sizes, loaded, delay, GUILaunched, TTYInitialized, CO, LI;
static HANDLE hConIn,hConOut;
static DWORD cmode;
static COORD cursor;
static CONSOLE_SCREEN_BUFFER_INFO state,origcsbi,csbi;
static struct {int debug_fuzzer;} iflags;
static int (*nt_kbhit)(void);
static int nttty_kbhit(void) {return 1;}
static void load_keyboard_handler(void) {loaded++;}
static void really_move_cursor(void) {}
static void desktop_flush(void) {}
static int desktop_mode(void) {return 1;}
static void desktop_abort(const char *reason) {
    assert(*reason && !loaded && !TTYInitialized);
    exit(17);
}
static HANDLE GetStdHandle(int handle) {return handle;}
static int GetConsoleMode(HANDLE h, DWORD *mode) {
    assert(h==STD_INPUT_HANDLE);*mode=15;return scenario!=3;
}
static int GetConsoleScreenBufferInfo(HANDLE h,CONSOLE_SCREEN_BUFFER_INFO *b) {
    assert(h==STD_OUTPUT_HANDLE);*b=state;return scenario!=4;
}
static int SetConsoleMode(HANDLE h,DWORD mode) {
    assert(h==STD_INPUT_HANDLE && mode==ENABLE_MOUSE_INPUT);return scenario!=5;
}
static int SetConsoleCtrlHandler(int handler,int add) {
    assert(handler==CtrlHandler && add);return scenario!=6;
}
static int SetConsoleScreenBufferSize(HANDLE h,COORD size) {
    assert(h==STD_OUTPUT_HANDLE);
    assert(size.X>=state.dwSize.X && size.Y>=state.dwSize.Y);
    sizes++;state.dwSize=size;return scenario!=7;
}
static void set_option_mod_status(const char *key,int mode) {
    assert(!strcmp(key,"mouse_support") && mode==SET_IN_GAME);
}
static void Sleep(int ms) {assert(ms==50);delay++;}
'''
CONSOLE_TEST = r'''
int main(int argc,char **argv) {
    int width,height;
    assert(argc==2);
    scenario=atoi(argv[1]);
    state.dwSize.X=scenario==0?130:40;
    state.dwSize.Y=scenario==1?9000:scenario==0?50:20;
    nttty_open();
    tty_startup(&width,&height);
    assert(width==80 && height==30 && width==CO && height==LI);
    assert(!GUILaunched && loaded==1 && TTYInitialized && nt_kbhit==nttty_kbhit);
    assert(sizes==(scenario!=0) && state.dwSize.X>=80 && state.dwSize.Y>=30);
    tty_delay_output();
    iflags.debug_fuzzer=1;
    tty_delay_output();
    assert(delay==1);
    return 0;
}
'''


def check_console(path, source):
    text = source.read_text(encoding='latin1')

    def function(name):
        begin = text.index('\nvoid\n' + name + '(')
        return text[begin:text.index('\n}', begin) + 2] + '\n'

    dimensions = '\n'.join(line for line in text.splitlines()
                           if line.startswith('#define DESKTOP_'))
    # Any execution of the legacy path, which allocates and foregrounds a
    # console, must fail this test. Omit its platform-only declarations.
    check = function('nttty_check_stdio')
    guard = check[check.index('    if (desktop_mode())'):check.index('    if (fd < 0')]
    test = (CONSOLE_PRELUDE + dimensions +
            '\nvoid nttty_check_stdio(void) {\n' + guard + '\nabort();\n}\n' +
            ''.join(function(fn) for fn in ('get_scr_size', 'nttty_open',
                                            'tty_startup', 'tty_delay_output')) +
            CONSOLE_TEST)
    (path/'console.c').write_text(test)
    subprocess.run(['gcc', '-std=gnu11', '-Wall', '-Wextra', '-Werror',
                    path/'console.c', '-o', path/'console-test'], check=True)
    for scenario in range(8):
        rc = subprocess.run([path/'console-test', str(scenario)]).returncode
        if rc != (0 if scenario < 3 else 17):
            raise ValueError(f'Private console scenario {scenario} returned {rc}')
    print('Private console initialization, input and delay tests passed (8 cases)')


def mock():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path/'windows.h').write_text(HEADER, encoding='utf-8')
        (path/'test.c').write_text(HARNESS, encoding='utf-8')
        for flags in ([], ['-DSLEX_V50']):
            subprocess.run(['gcc', '-std=c11', '-Wall', '-Wextra', '-Werror',
                            '-I', tmp, '-I', HERE, *flags, path/'test.c',
                            '-o', path/'desktop-test'], check=True)
            subprocess.run([path/'desktop-test'], check=True)
        source = Path('sys/winnt/nttty.c')
        if source.is_file():
            check_console(path, source)
        # Compile the actual injected C, without requiring an extracted tree.
        tree = ast.parse((HERE/'desktop.py').read_text(encoding='utf-8'))
        injected, = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)
                     and isinstance(n.value, str) and 'void tile_close_request(' in n.value]
        (path/'engine.c').write_text(ENGINE_PRELUDE + injected + ENGINE_TEST)
        subprocess.run(['gcc', '-std=c11', '-Wall', '-Wextra', '-Werror',
                        path/'engine.c', '-o', path/'engine-test'], check=True)
        subprocess.run([path/'engine-test'], env={'SLEX_DESKTOP': '1'}, check=True)


def check_exe(path, legacy):
    data = path.read_bytes()
    offset, = struct.unpack_from('<I', data, 60)
    if data[:2] != b'MZ' or data[offset:offset+6] != b'PE\0\0\x64\x86':
        raise ValueError(f'Expected x64 Windows executable in {path}')
    if struct.unpack_from('<H', data, offset + 24 + 68)[0] != 2:
        raise ValueError(f'{path} is not a GUI executable')
    engine = 'Continue-5.0.exe' if legacy else 'SLEX.exe'
    for pattern in (engine.encode('utf-16le'), b'CreateProcessW', b'MessageBoxW',
                    b'GetExitCodeProcess', b'SetEnvironmentVariableW'):
        if pattern not in data:
            raise ValueError(f'{path} missing {pattern!r} marker')
    print(f'{path.name} is a Windows x64 GUI launcher for {engine}')


if __name__ == '__main__':
    mock()
    for index, file in enumerate(sys.argv[1:]):
        check_exe(Path(file), bool(index))
