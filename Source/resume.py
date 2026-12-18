"""Keep the last successfully loaded Windows save until normal save or death."""
SESSION = r'''
static int tiled_owned, tiled_busy, tiled_parked;
static char tiled_original[BUFSZ], tiled_backup[BUFSZ];

void tiled_claim(void) { tiled_owned = 1; }
void tiled_save_guard(int delta) { tiled_busy += delta; }

void tiled_park(void)
{
    const char *p = fqname(SAVEF, SAVEPREFIX, 0);
    if (!tiled_owned || !p || !*p || strlen(p)+8 >= sizeof tiled_backup) return;
    strcpy(tiled_original,p);
    strcpy(tiled_backup,p);
    strcat(tiled_backup,".resume");
    /* The Windows CRT refuses to rename over an existing file. If this
       fails leave the real save in place, including on a read-only drive. */
    if (rename(tiled_original,tiled_backup)==0) tiled_parked=1;
}

static void tiled_finish(void)
{
    if (tiled_owned && tiled_parked) (void) unlink(tiled_backup);
    tiled_owned=tiled_parked=0;
}

int tiled_discard(void)
{
    /* Called on the game's message thread. Never act on another game's
       lock, including when our own player-name prompt detects a conflict. */
    if (!tiled_owned) return 1;
    if (tiled_busy || restoring || program_state.preserve_locks) return 0;
    if (tiled_parked && rename(tiled_backup,tiled_original)!=0) return 0;
    tiled_parked=0;
    clearlocks();
    return 1;
}
'''

def apply(patch):
    patch('src/files.c','void\nclearlocks()\n{',SESSION+'''
void
clearlocks()
{
    tiled_finish();''')
    patch('sys/share/pcmain.c','\tslex_trace("session lock written");',
          '\t{ extern void tiled_claim(void); tiled_claim(); }\n\tslex_trace("session lock written");')
    patch('src/restore.c','if (!wizard && !discover)\n\t\t(void) delete_savefile();',
          'if (!wizard && !discover) { extern void tiled_park(void); tiled_park(); }')
    patch('src/save.c','int\ndosave0()\n{','''static int tiled_write_save(void);
int
dosave0()
{
    int result;
    extern void tiled_save_guard(int);
    tiled_save_guard(1);
    result = tiled_write_save();
    tiled_save_guard(-1);
    return result;
}

static int tiled_write_save(void)
{''')

def test():
    from pathlib import Path
    import subprocess, tempfile
    harness=r'''
#include <assert.h>
#include <string.h>
#include <stdio.h>
#include <unistd.h>
#define BUFSZ 256
#define SAVEF "hero.sav"
#define SAVEPREFIX 0
#define fqname(file, prefix, slot) (file)
static int restoring;
static struct { int preserve_locks; } program_state;
static void clearlocks(void);
static int windows_move(const char *a,const char *b) {
    return access(b,F_OK)==0 ? -1 : rename(a,b);
}
#define rename windows_move
''' + SESSION + r'''
static void clearlocks(void){tiled_finish();assert(unlink("hero.0")==0);}
static void put(const char *path,int value){
    FILE *f=fopen(path,"wb");assert(f);fputc(value,f);fclose(f);
}
int main(void){
    int i;
    put(SAVEF,73);
    for(i=0;i<3;i++){
        FILE *f;
        put("hero.0",1);
        assert(tiled_discard() && !access("hero.0",F_OK));
        tiled_claim();tiled_park();assert(access(SAVEF,F_OK));
        restoring=1;assert(!tiled_discard());restoring=0;
        tiled_save_guard(1);assert(!tiled_discard());tiled_save_guard(-1);
        put(SAVEF,42);assert(!tiled_discard());unlink(SAVEF);
        assert(tiled_discard() && access("hero.0",F_OK));
        f=fopen(SAVEF,"rb");assert(f && fgetc(f)==73);fclose(f);
    }
    put("hero.0",1);tiled_claim();tiled_park();put(SAVEF,79);clearlocks();
    assert(access("hero.sav.resume",F_OK) && !access(SAVEF,F_OK));
    put("hero.0",1);tiled_claim();tiled_park();clearlocks();
    assert(tiled_discard() && access(SAVEF,F_OK) && access("hero.sav.resume",F_OK));
    puts("PASS loaded game close, lock isolation, failed restore, resave and death");
}
'''
    with tempfile.TemporaryDirectory() as d:
        Path(d,'test.c').write_text(harness)
        subprocess.run(['gcc','-Wall','-Werror','test.c','-o','test'],cwd=d,check=True)
        subprocess.run(['./test'],cwd=d,check=True)
