"""Run in a patched Windows tree on Linux. Exercise actual filename handling
and session lock code, replacing only the OS functions and game globals."""
from pathlib import Path
import re
import subprocess
import tempfile

files = Path('src/files.c').read_text('latin1')
pc = Path('sys/share/pcunix.c').read_text('latin1')
ntconf = Path('include/ntconf.h').read_text('latin1')
tag, = re.findall(r'"%s\.SLEX(51|[0-9A-F]{4})-saved-game"', files)
mode, = re.findall(r'^#define FCMASK\s+([0-7]+)', ntconf, re.M)


def function(start):
    pos = files.index(start)
    return files[pos:files.index('\n}', pos)+2] + '\n'


host = r'''
#include <stdio.h>
#include <string.h>
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>
#include <assert.h>
#define WIN32 1
#define PREFIXES_IN_USE 1
#define LEVELPREFIX 0
#define BONESPREFIX 1
#define SAVEPREFIX 2
#define BUFSZ 2048
#define PL_NSIZ 32
#define SAVESIZE (PL_NSIZ + 40)
#define _S_IREAD 0400
#define _S_IWRITE 0200
#define _O_WRONLY O_WRONLY
#define _O_BINARY 0
#define _O_CREAT O_CREAT
#define _O_EXCL O_EXCL
#define _open open
#define unlock_file(x) do{unlocks++;errno=123;}while(0)
#define slex_trace(x) snprintf(last,sizeof last,"%s",x)
#define error(...) failures++
int failures,unlocks;
char last[300],lock[BUFSZ],SAVEF[SAVESIZE],plname[PL_NSIZ],user_name[BUFSZ];
char *fqn_prefix[3]={"C:\\Users\\A B\\Games\\","C:\\B%nes\\","C:\\Save To\\"};
char *get_username(int *unused) {return user_name;}
char *eos(char *p) {return p+strlen(p);}
'''
host += '#define FCMASK '+mode+'\n'
host += function('char *\nfname_encode(')
host += function('void\nset_levelfile_name(')
host += files[files.index('/* SLEX storage helpers.'):files.index('#endif /* SLEX storage helpers */')]
host += function('void\nset_savefile_name(')
host += r'''
void test_lock(const char *fq_lock){
 int fd; char tbuf[300];
''' + pc.split('gotlock:')[1].split('#ifdef WIN32')[1].split('#else')[0] + r'''
 assert(write(fd,"test",4)==4);assert(close(fd)==0);
}
void check_error(int number){
 char diagnostic[64];
 snprintf(diagnostic,sizeof diagnostic,"errno %d)", number);
 assert(strstr(last,diagnostic)!=NULL);
}
int main(void) {
 char path[]="Game 100% A B.0", data[5]={0}, before[SAVESIZE], level[BUFSZ], huge[300];
 int fd;
 test_lock(path); assert(!failures && unlocks==1);
 test_lock(path); assert(failures==1 && unlocks==2); check_error(EEXIST);
 fd=open(path,O_RDONLY); assert(read(fd,data,4)==4 && !strcmp(data,"test")); close(fd);
 test_lock("missing/guest-b.0"); assert(failures==2 && unlocks==3); check_error(ENOENT);

 strcpy(user_name,"Test User"); strcpy(plname,"B B");
 slex_lock_name(); set_savefile_name(); set_levelfile_name(lock,0);
 assert(!strcmp(lock, "Test User" SEP "B B.0"));
 assert(!strcmp(SAVEF, "Test%20User-B%20B" SUFFIX));
 set_levelfile_name(lock,40001);
 assert(!strcmp(lock,"Test User" SEP "B B.40001"));
 strcpy(user_name,"A.B+X"); strcpy(plname,"Z%9");
 slex_lock_name(); set_savefile_name(); set_levelfile_name(lock,17);
 assert(!strcmp(lock,"A%2EB%2BX" SEP "Z%259.17"));
 assert(!strcmp(SAVEF,"A.B%2BX-Z%259" SUFFIX));
 strcpy(user_name,"A+B"); strcpy(plname,"C"); slex_lock_name(); strcpy(level,lock);
 strcpy(user_name,"A"); strcpy(plname,"B+C"); slex_lock_name(); assert(strcmp(level,lock));
 strcpy(user_name,"P\xE9"); strcpy(plname,"../\\:*?"); slex_lock_name(); set_savefile_name();
 assert(!strpbrk(lock,"./\\:*?") && !strpbrk(SAVEF,"/\\:*?"));
 assert(strstr(SAVEF, "P%E9-")==SAVEF);

 /* Fill the existing recovery field exactly, then exercise the fallback. */
 memset(user_name,'x',sizeof user_name);
 user_name[sizeof SAVEF-1-strlen(SUFFIX)-2]=0;
 strcpy(plname,"p"); set_savefile_name();
 assert(strlen(SAVEF)==sizeof SAVEF-1 && SAVEF[0]=='x');
 memset(user_name,'u',255); user_name[255]=0;
 memset(plname,'p',sizeof plname-1); plname[sizeof plname-1]=0;
 slex_lock_name(); set_savefile_name();
 assert(SAVEF[0]=='@' && strstr(SAVEF,SUFFIX) && lock[0]=='@');
 strcpy(before,SAVEF); strcpy(level,lock);
 slex_lock_name(); set_savefile_name(); assert(!strcmp(before,SAVEF) && !strcmp(level,lock));
 user_name[254]='w'; slex_lock_name(); set_savefile_name();
 assert(strcmp(before,SAVEF) && strcmp(level,lock));
 assert(failures==2);
 memset(huge,'x',sizeof huge-1); huge[sizeof huge-1]=0; fqn_prefix[SAVEPREFIX]=huge;
 set_savefile_name(); assert(failures==3);
 printf("PASS %s, exclusive lock, stale file protection, errno, spaces, escapes, lengths\n",SUFFIX);
 return 0;
}
'''

for legacy in (False, True):
    sep = '-' if legacy else ('+' if tag == '51' else '+'+tag+'+')
    suffix = ('.NetHack' if legacy else '.SLEX'+tag)+'-saved-game'
    source = ('#define SLEX_V50 1\n' if legacy else '') + (
        f'#define SEP "{sep}"\n#define SUFFIX "{suffix}"\n' + host)
    with tempfile.TemporaryDirectory(prefix='SLEX lock test ') as tmp:
        subprocess.run(['gcc', '-std=gnu89', '-fstack-protector-all', '-x', 'c', '-',
                        '-o', 'test'], cwd=tmp, input=source, text=True, check=True)
        subprocess.run(['./test'], cwd=tmp, check=True)
