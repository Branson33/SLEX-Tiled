"""Guard Windows paths, CRT modes and session lock handling."""
from align import Patches
edits = Patches()
patch = edits.replace
patch('include/ntconf.h','#define FCMASK\t0660','#define FCMASK 0600 /* Windows CRT read/write only */')
p='sys/share/pcunix.c'
patch(p,'#include "wintty.h"','''#include "wintty.h"
#ifdef WIN32
extern void slex_trace(const char *);
#endif''')
patch(p,'sprintf(tbuf,fqname(lock, LEVELPREFIX, 0));','snprintf(tbuf,sizeof tbuf,"%s",fqname(lock, LEVELPREFIX, 0));')
patch(p,'fd = creat(fq_lock, FCMASK);\n\tunlock_file(HLOCK);','#ifdef WIN32\n'+'''    {
        int why;
        typedef char mode_check[FCMASK == (_S_IREAD | _S_IWRITE) ? 1 : -1];
        fd = _open(fq_lock, _O_WRONLY | _O_CREAT | _O_BINARY | _O_EXCL, FCMASK);
        why = errno;
        unlock_file(HLOCK);
        if (fd < 0) {
            snprintf(tbuf,sizeof tbuf,"Lock creation failed (errno %d): %s",why,strerror(why));
            slex_trace(tbuf);
            error("%s [%s]",tbuf,fq_lock);
            return;
        }
        slex_trace("created session lock");
    }
#else
    fd = creat(fq_lock, FCMASK);
    unlock_file(HLOCK);
#endif''')
p='sys/share/pcmain.c'
patch(p,'\tgetlock();','\tslex_trace("acquire session lock");\n\tgetlock();\n\tslex_trace("session lock written");')
patch(p,'fd = create_levelfile(0, (char *)0);','''{
            char problem[BUFSZ];
            slex_trace("open level zero exclusively");
            fd = create_levelfile(0, problem);
            if (fd < 0) {
                slex_trace(problem);
                error("%s",problem);
                return;
            }
        }''')
patch(p,'#define EXEPATHBUFSZ 256','#define EXEPATHBUFSZ BUFSZ')
patch(p, r"*(tmp + GetModuleFileName((HANDLE)0, tmp, bsize)) = '\0';",r'''{
            DWORD n = GetModuleFileNameA((HANDLE)0, tmp, bsize);
            if (!n || n >= (DWORD)bsize)
                error("Unable to determine SLEX executable directory.");
            tmp[n] = '\0';
        }''')
patch(p,'(void) strncpy(hackdir, dir, PATHLEN - 1);','''if (strlen(dir) >= PATHLEN)
            error("SLEX game directory path too long.");
        (void) strncpy(hackdir, dir, PATHLEN - 1);''')
patch(p,'''write(fd, (void *) &hackpid, sizeof(hackpid));
\t\tclose(fd);''','''if (write(fd, (void *) &hackpid, sizeof(hackpid)) != sizeof(hackpid)) {
            close(fd);
            error("Could not write level zero. Check available disk space.");
            return;
        }
        if (close(fd) < 0) {
            error("Could not retain the session lock.");
            return;
        }''')
patch('src/files.c','''if (lftrack.fd == fd) {''','''if (lftrack.init && fd >= 0 && lftrack.fd == fd) {''')
patch('src/files.c','''fd = open_levelfile(0, (char *)0);
\t\tlftrack.nethack_thinks_it_is_open = FALSE;
\t\treturn 0;''','''fd = open_levelfile(0, (char *)0);
        lftrack.nethack_thinks_it_is_open = FALSE;
        return fd < 0 ? -1 : 0;''')
# Never interpret '%' in already-formatted paths or errors as a format string.
patch('sys/winnt/nttty.c', 'msmsg(buf);', 'msmsg("%s", buf);')
patch('sys/winnt/nttty.c', 'vsprintf(buf, fmt, VA_ARGS);', 'vsnprintf(buf, sizeof buf, fmt, VA_ARGS);')
patch('sys/winnt/nttty.c', 'vsprintf(&buf[1], s, VA_ARGS);', 'vsnprintf(&buf[1], sizeof buf - 1, s, VA_ARGS);')
edits.write()
