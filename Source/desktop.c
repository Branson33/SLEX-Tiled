/* SLEX Tiled 1.3. Windows GUI launcher. The console engine needs a private
   console for its screen buffer and INPUT_RECORD queue, but no terminal UI. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <wchar.h>
#include <string.h>

#define TITLE L"SLEX Tiled 1.3"
#ifdef SLEX_V50
#define ENGINE L"Continue-5.0.exe"
#else
#define ENGINE L"SLEX.exe"
#endif
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))
static WCHAR folder[32768], executable[32768], command[32768];

static void log_status(const char *stage, DWORD code)
{
    HANDLE log;
    char line[160];
    DWORD written;
    if (!*folder) return;
    log = CreateFileW(L"SLEX-startup.log", FILE_APPEND_DATA,
                      FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_ALWAYS,
                      FILE_ATTRIBUTE_NORMAL, NULL);
    if (log == INVALID_HANDLE_VALUE) return;
    snprintf(line, sizeof line, "Desktop: %s (0x%08lX)\r\n", stage, (unsigned long)code);
    WriteFile(log, line, (DWORD)strlen(line), &written, NULL);
    CloseHandle(log);
}

static int failure(const char *stage, const WCHAR *reason, DWORD code)
{
    WCHAR text[1024];
    log_status(stage, code);
    swprintf(text, COUNT(text), L"%ls\n\nCode %ld (0x%08lX)\n\n"
              L"Keep the extracted files together in a writable folder. "
              L"Look for SLEX-startup.log there for more details.",
              reason, (long)(LONG)code, (unsigned long)code);
    MessageBoxW(NULL, text, TITLE, MB_OK | MB_ICONERROR);
    return code ? (int)code : 1;
}

int WINAPI WinMain(HINSTANCE app, HINSTANCE previous, LPSTR args, int show)
{
    PROCESS_INFORMATION child = {0};
    STARTUPINFOW start = {0};
    MSG msg;
    DWORD code, length;
    WCHAR *base;
    const WCHAR *original;
    (void)app; (void)previous; (void)args; (void)show;

    length = GetModuleFileNameW(NULL, executable, COUNT(executable));
    if (!length || length >= COUNT(executable) ||
        !(base = wcsrchr(executable, L'\\')) ||
        (size_t)(++base - executable) + COUNT(ENGINE) > COUNT(executable))
        return failure("launcher path", L"Cannot locate the SLEX Tiled folder.",
                       length ? ERROR_BAD_PATHNAME : GetLastError());
    *base = 0; /* Retain the final slash, including for a drive root. */
    wcscpy(folder, executable);
    wcscpy(base, ENGINE);
    if (!SetCurrentDirectoryW(folder)) {
        code = GetLastError();
        folder[0] = 0; /* Never append a log in the caller's directory. */
        return failure("working directory", L"Cannot open the SLEX Tiled folder.", code);
    }

    /* Changes are private to this short-lived process and its child. "."
       keeps the engine's ANSI configuration prefix independent of the full
       Unicode path. Set lpCurrentDirectory explicitly too. */
    if (!SetEnvironmentVariableW(L"NETHACKDIR", L".") ||
        !SetEnvironmentVariableW(L"SLEX_DESKTOP", L"1") ||
        (!SetEnvironmentVariableW(L"SLEX_ASCII", NULL) &&
         GetLastError() != ERROR_ENVVAR_NOT_FOUND))
        return failure("environment", L"Cannot prepare the game environment.", GetLastError());

    /* Use the original launcher invocation unchanged for argv, including
       spaces, empty arguments, escaped quotes and trailing backslashes.
       Only the absolute lpApplicationName selects the executable. */
    original = GetCommandLineW();
    if (!original || wcslen(original) >= COUNT(command))
        return failure("arguments", L"Game command line too long.", ERROR_BAD_LENGTH);
    wcscpy(command, original);
    start.cb = sizeof start;
    /* No STARTF_USESHOWWINDOW/SW_HIDE. That could hide the tile window too.
       Do not inherit redirected standard handles or another process's console. */
    PeekMessageW(&msg, NULL, 0, 0, PM_NOREMOVE);
    if (!CreateProcessW(executable, command, NULL, NULL, FALSE, CREATE_NO_WINDOW,
                        NULL, folder, &start, &child))
        return failure("start engine", L"Could not start " ENGINE L".", GetLastError());
    AllowSetForegroundWindow(child.dwProcessId);
    CloseHandle(child.hThread);
    if (WaitForSingleObject(child.hProcess, INFINITE) != WAIT_OBJECT_0 ||
        !GetExitCodeProcess(child.hProcess, &code)) {
        code = GetLastError();
        CloseHandle(child.hProcess);
        return failure("wait", L"Cannot read the game's exit status.", code);
    }
    CloseHandle(child.hProcess);
    if (code) return failure("engine exit", L"The game exited with an error.", code);
    log_status("engine exit", 0);
    return 0;
}
