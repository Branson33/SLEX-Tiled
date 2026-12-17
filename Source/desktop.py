"""Checked Windows desktop adaptations. Run after hooks.py and locks.py."""
from align import Patches

changes = Patches()
patch = changes.replace
tty = 'sys/winnt/nttty.c'
main = 'sys/share/pcmain.c'

# Old command-line -d code used an unbounded copy (also used by shortcuts).
patch(main, '\t\tstrcpy(hackdir, dir);', '''        if (strlen(dir) >= PATHLEN)
            error("SLEX -d directory path too long.");
        strcpy(hackdir, dir);''')

# Yield to the renderer and other programs for the same nominal delay.
patch(tty, '''volatile int junk;\t/* prevent optimizer from eliminating loop below */

void
tty_delay_output()
{
\t/* delay 50 ms - uses ANSI C clock() function now */
\tclock_t goal;
\tint k;
\tif (iflags.debug_fuzzer) return;

\tgoal = 50 + clock();
\twhile (goal > clock()) {
\t    k = junk;  /* Do nothing */
\t}
}''', '''void
tty_delay_output()
{
    if (iflags.debug_fuzzer) return;
    Sleep(50);
}''')

patch(tty, 'static DWORD cmode;', r'''static DWORD cmode;
extern void slex_trace(const char *);
#define DESKTOP_COLS 80
#define DESKTOP_ROWS 30
static int desktop_mode(void)
{
    const char *setting = getenv("SLEX_DESKTOP");
    return setting && !strcmp(setting, "1");
}

static void desktop_abort(const char *reason)
{
    slex_trace(reason);
    exit(EXIT_FAILURE);
}

/* Runs exclusively on the UI thread. MessageBox runs a nested message
   loop, so guard against a repeated WM_CLOSE. Discard only an owned, idle session. Never inject a key into a prompt. */
void tile_close_request(HWND win)
{
    static int asking;
    int choice;
    if (asking) return;
    asking = 1;
    choice = MessageBoxW(win,
        L"Close without saving your latest progress?\n\n"
        L"Choose No to return to the game. To save and exit, finish any "
        L"prompt, then press Shift+S on your turn and confirm the save.\n\n"
        L"Yes returns a loaded character to the last save. A new, unsaved "
        L"character will be lost.",
        L"SLEX Tiled 1.3", MB_YESNO | MB_DEFBUTTON2 | MB_ICONWARNING);
    if (choice == IDYES) {
        extern int tiled_discard(void);
        if (!tiled_discard()) {
            MessageBoxW(win,L"Close cancelled. A save or restore is active, or the previous save could not be put back. Finish the current action and use Shift+S.",L"SLEX Tiled 1.3",MB_OK|MB_ICONINFORMATION);
            asking=0;
            return;
        }
        slex_trace("Close explicitly confirmed at tile window");
        TerminateProcess(GetCurrentProcess(), 0);
    }
    asking = 0;
}

/* Keep raw startup output (including --help and -s) and final scores
   readable even outside the lifetime of the tile window. */
static char desktop_page[4096];
static int desktop_registered;
static void desktop_flush(void)
{
    /* done_stopprint can emit two trailing empty lines after the final
       score window. Do not open a blank dialog on the way out. */
    if (desktop_page[strspn(desktop_page, " \t\r\n")]) {
        MessageBoxA(NULL, desktop_page, "SLEX Tiled 1.3", MB_OK | MB_ICONINFORMATION);
    }
    desktop_page[0] = 0;
}
static void desktop_message(const char *text)
{
    size_t len;
    if (!desktop_registered) {
        if (atexit(desktop_flush)) desktop_abort("Cannot install desktop output handler");
        desktop_registered = 1;
    }
    if (!*text) return;
    len = strlen(desktop_page);
    if (len + strlen(text) >= sizeof desktop_page || len >= 1400)
        desktop_flush();
    while (strlen(text) >= sizeof desktop_page) {
        memcpy(desktop_page, text, sizeof desktop_page - 1);
        desktop_page[sizeof desktop_page - 1] = 0;
        desktop_flush();
        text += sizeof desktop_page - 1;
    }
    strcat(desktop_page, text);
}''')

# CREATE_NO_WINDOW supplies a console device without a user-facing terminal.
# Never invoke the legacy AllocConsole/SetForegroundWindow fallback here.
patch(tty, '\tMSG msg;\n\tif (fd < 0 ||', '''    MSG msg;
    if (desktop_mode()) {
        DWORD mode;
        CONSOLE_SCREEN_BUFFER_INFO info;
        if (!GetConsoleMode(GetStdHandle(STD_INPUT_HANDLE), &mode) ||
            !GetConsoleScreenBufferInfo(GetStdHandle(STD_OUTPUT_HANDLE), &info))
            desktop_abort("Private Windows console unavailable");
        return;
    }
    if (fd < 0 ||''')

# Don't use the user's console font, window geometry or history size as
# the logical viewport. Never shrink a larger buffer below its window.
patch(tty, '\thConOut = GetStdHandle(STD_OUTPUT_HANDLE);', '''    hConOut = GetStdHandle(STD_OUTPUT_HANDLE);
    if (desktop_mode()) {
        COORD size;
        GUILaunched = 0; /* no terminal-only getreturn("to end") on exit */
        if (!GetConsoleScreenBufferInfo(hConOut, &origcsbi))
            desktop_abort("Cannot read private console geometry");
        size = origcsbi.dwSize;
        if (size.X < DESKTOP_COLS || size.Y < DESKTOP_ROWS) {
            if (size.X < DESKTOP_COLS) size.X = DESKTOP_COLS;
            if (size.Y < DESKTOP_ROWS) size.Y = DESKTOP_ROWS;
            if (!SetConsoleScreenBufferSize(hConOut, size))
                desktop_abort("Cannot enlarge private console buffer");
        }
    }''')
patch(tty, '\tif (cmode) {\n\t\tload_keyboard_handler();', '''    if (!cmode && desktop_mode())
        desktop_abort("Cannot enable private console input");
    if (cmode) {
        load_keyboard_handler();''')
patch(tty, 'get_scr_size()\n{', '''get_scr_size()
{
    if (desktop_mode()) {
        CO = DESKTOP_COLS;
        LI = DESKTOP_ROWS;
        return;
    }''')
patch(tty, '\t*hgt = origcsbi.srWindow.Bottom - origcsbi.srWindow.Top + 1;',
      '''    *hgt = origcsbi.srWindow.Bottom - origcsbi.srWindow.Top + 1;
    if (desktop_mode()) {
        desktop_flush();
        *wid = DESKTOP_COLS;
        *hgt = DESKTOP_ROWS;
    }''')
patch(tty, '\tnttty_check_stdio();\n\txputs(buf);', '''    if (desktop_mode() && (!ttyDisplay ||
            (program_state.gameover && !iflags.window_inited))) {
        desktop_message(buf);
        return;
    }
    nttty_check_stdio();
    xputs(buf);''')
patch(tty, '\tmsmsg("%s", buf);\n\treally_move_cursor();', '''    if (desktop_mode()) slex_trace(buf);
    msmsg("%s", buf);
    really_move_cursor();''')
import resume
resume.apply(patch)
resume.test()
changes.write()
