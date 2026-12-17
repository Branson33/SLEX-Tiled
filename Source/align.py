"""Checked build-time transforms for SLEX's native tools and Windows target.

Each command operates on a fresh extracted tree. Anchors must be unique (or
have the stated multiplicity). Check every edit in a batch before writing.
"""
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

TOOLS = Path(__file__).resolve().parent


class Patches:
    def __init__(self):
        self.files = {}

    def replace(self, file, old, new, expected=1):
        if file not in self.files:
            self.files[file] = Path(file).read_bytes().decode('latin1').replace('\r\n', '\n')
        text = self.files[file]
        count = text.count(old)
        if count != expected:
            raise ValueError(f'{file}: expected {expected} occurrence(s) of {old!r}, got {count}')
        self.files[file] = text.replace(old, new)

    def write(self):
        for file, text in self.files.items():
            Path(file).write_bytes(text.encode('latin1'))


def probe(native=False):
    """Read constants from .data without executing a Windows binary."""
    compiler = ['gcc', '-std=gnu89', '-w', '-Iinclude'] if native else ['bash', str(TOOLS/'cc')]
    with tempfile.TemporaryDirectory() as tmp:
        obj, data = Path(tmp)/'sizes.obj', Path(tmp)/'sizes.bin'
        subprocess.run([*compiler, '-c', TOOLS/'sizes.c', '-o', obj], check=True)
        subprocess.run(['objcopy', '-O', 'binary', '-j', '.data', obj, data], check=True)
        vals = struct.unpack('<13I', data.read_bytes())
    if not all(vals):
        raise ValueError(f'Invalid structure or table size: {vals}')
    return vals


def native():
    if sys.byteorder != 'little':
        raise ValueError('Generating Windows data requires a little-endian host')
    edits = Patches()
    patch = edits.replace
    patch('util/dgn_yacc.c', '#include "date.h"', '#include "verinfo.h"')
    for field in ('incarnation', 'feature_set', 'entity_count', 'struct_sizes'):
        patch('include/global.h', 'unsigned long\t'+field+';', 'unsigned int\t'+field+';')
        patch('util/makedefs.c', f'version.{field}, ul_sfx', f'(unsigned long) version.{field}, ul_sfx')
    patch('include/sp_lev.h', 'long  oflags;', 'int   oflags;')
    patch('include/qtext.h', 'long\toffset, size;', 'int\toffset, size;')
    patch('include/qtext.h', 'long\toffset[N_HDR];', 'int\toffset[N_HDR];')
    patch('util/makedefs.c', 'sizeof(char)*LEN_HDR + sizeof(long)',
          'sizeof(char)*LEN_HDR + sizeof(qt_hdr.offset[0])')
    patch('util/makedefs.c', '&(qt_hdr.offset[0]), sizeof(long),',
          '&(qt_hdr.offset[0]), sizeof(qt_hdr.offset[0]),')
    patch('util/lev_main.c', 'Write(fd, &flgs, sizeof flgs);',
          '{ int win_flags = (int) flgs; Write(fd, &win_flags, sizeof win_flags); }')
    patch('sys/unix/GNUmakefile',
          'include/date.h: util/makedefs .git/index $(filter-out src/version.o,$(GAME_O))',
          'include/date.h: util/makedefs')
    edits.write()


def fingerprint():
    # The first pass has only generated names/IDs. Feed the LLP64 sizes to
    # makedefs, keeping its original bitwise encoding and 32-bit wraparound.
    host = probe(native=True)
    target = probe()
    if host[:7] != target[:7] or host[11:] != target[11:]:
        raise ValueError(f'Host/Windows data layout mismatch: {host} vs {target}')
    edits = Patches()
    for name, size in zip(('flag', 'obj', 'monst', 'you'), target[7:11]):
        edits.replace('util/makedefs.c', f'sizeof (struct {name})', f'{size}U /* Windows {name} */')
    edits.write()
    print('Windows data sizes, save sizes and counts:', target)


def macro(path, name):
    values = re.findall(r'^#define[ \t]+'+name+r'[ \t]+(0x[0-9a-fA-F]+|[0-9]+)(?:UL|L|U)?[ \t]*$',
                        Path(path).read_text('latin1'), re.M)
    if len(values) != 1:
        raise ValueError(f'{path}: missing or ambiguous {name}')
    return int(values[0], 0)


def verify_version(sizes):
    flags, obj, mon, you, monsters, items = sizes[7:]
    artifacts = macro('include/onames.h', 'NROFARTIFACTS')
    expected = {
        'VERSION_SANITY1': ((artifacts << 24) | (items << 12) | monsters) & 0xffffffff,
        'VERSION_SANITY2': ((flags << 24) | (obj << 17) | (mon << 10) | you) & 0xffffffff,
    }
    for name in ('VERSION_NUMBER', 'VERSION_FEATURES'):
        expected[name] = macro('include/verinfo.h', name)
    for path in ('include/date.h', 'include/verinfo.h'):
        for name, value in expected.items():
            if not 0 <= value <= 0xffffffff or macro(path, name) != value:
                raise ValueError(f'{path}: {name} does not match generated Windows data ({value:#x})')
    print('Verified Windows data headers', ' '.join(f'{k}={v:#010x}' for k,v in expected.items()))


def port():
    verify_version(probe())
    edits = Patches()
    patch = edits.replace
    for path, expected in [('src/files.c', 2), ('sys/share/pcmain.c', 1), ('sys/winnt/nttty.c', 1)]:
        patch(path, r'#include <sys\stat.h>', '#include <sys/stat.h>', expected)
    patch('sys/winnt/nttty.c', r'#include <sys\types.h>', '#include <sys/types.h>')
    patch('src/windows.c', '#ifdef CURSES_GRAPHICS\n',
          '#if defined(CURSES_GRAPHICS) && !defined(WIN32)\n', 2)
    patch('src/dlb.c', '#ifdef DLBFILE2\n', '#if defined(DLBFILE2) && !defined(WIN32)\n')
    patch('include/date.h', '"Unix SlashEMExtended', '"Windows x64 SlashEMExtended')
    edits.write()


def save_tag():
    tag = os.environ.get('SLEX_SAVE_TAG', '').upper()
    if tag and not re.fullmatch('[0-9A-F]{4}', tag):
        raise ValueError('SLEX_SAVE_TAG must be four hexadecimal digits or empty')
    return tag


def storage(edits, tag):
    """Preserve 5.1 save and bones names. A modified build may opt into
    a private namespace at compile time. Never change the recovery field size.
    """
    patch = edits.replace
    files = 'src/files.c'
    main = 'sys/share/pcmain.c'
    suffix = tag or '51'
    separator = ('+'+tag+'+') if tag else '+'
    patch(files, '#define BONESNAMELEN 20 ', '#define BONESNAMELEN 96 ')
    patch(files, 'char lock[PL_NSIZ+25];', 'char lock[BUFSZ];')
    patch(files, 'sprintf(file, "bon%s", bonesid);', f'''
#if defined(WIN32) && !defined(SLEX_V50)
    sprintf(file, "b{suffix}%s", bonesid);
#else
    sprintf(file, "bon%s", bonesid);
#endif
''')
    # Signed char promoted to int can otherwise expand a byte into 8 hex digits.
    patch(files, 'quotechar, *sp);', 'quotechar, (unsigned int)(unsigned char)*sp);', 2)
    patch(files, 'void\nset_savefile_name()\n{', r'''
#ifdef WIN32
/* SLEX storage helpers. Keep ordinary paths, including spaces in locks.
 * Dots in lock components must be escaped: set_levelfile_name strips the
 * final extension. Reserve '+' for the build separator. '%' escapes itself.
 * A fallback beginning with '@' cannot equal a normally encoded filename.
 * FNV-1a provides a stable compact identifier for names that never fit in
 * the fixed-length recovery record. It is not an authentication mechanism.
 */
static void
slex_component(char *out, const char *name, const char *legal, size_t limit)
{
    const unsigned char *p;
    unsigned long long hash = 14695981039346656037ULL;
    if (strlen(name) <= (BUFSZ - 5) / 3) {
        (void)fname_encode(legal, '%', (char *)name, out, BUFSZ);
        if (strlen(out) <= limit) return;
    }
    for (p = (const unsigned char *)name; *p; ++p)
        hash = (hash ^ *p) * 1099511628211ULL;
    snprintf(out, BUFSZ, "@%08lX%08lX",
        (unsigned long)(hash >> 32), (unsigned long)(hash & 0xffffffffULL));
}

static void
slex_check_path(const char *file, int prefix, size_t extra)
{
    size_t n = strlen(file) + extra;
#ifdef PREFIXES_IN_USE
    if (fqn_prefix[prefix]) n += strlen(fqn_prefix[prefix]);
#endif
    if (n >= 260)
        error("Game path too long. Move SLEX to a shorter folder path.");
}

void
slex_lock_name(void)
{
    char user[BUFSZ], player[BUFSZ];
    const char *legal = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_- ";
    slex_component(user, get_username(0), legal, 64);
    slex_component(player, plname, legal, 64);
#ifdef SLEX_V50
    snprintf(lock, sizeof lock, "%s-%s", user, player);
#else
    snprintf(lock, sizeof lock, "%s@SEP@%s", user, player);
#endif
    /* MAXDUNGEON * MAXLEVEL currently allows a five-digit ledger. */
    slex_check_path(lock, LEVELPREFIX, 6);
    slex_check_path(lock, BONESPREFIX, 3);
}
#endif /* SLEX storage helpers */

void
set_savefile_name()
{'''.replace('@SEP@', separator))
    patch(files, 'char fnamebuf[BUFSZ], encodedfnamebuf[BUFSZ];',
          'char fnamebuf[BUFSZ + PL_NSIZ + 1], encodedfnamebuf[BUFSZ];')
    patch(files, '''sprintf(fnamebuf, "%s-%s", get_username(0), plname);
\t(void)fname_encode("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_-.",
\t\t\t\t'%', fnamebuf, encodedfnamebuf, BUFSZ);
\tsprintf(SAVEF, "%s.NetHack-saved-game", encodedfnamebuf);''', f'''snprintf(fnamebuf, sizeof fnamebuf, "%s-%s", get_username(0), plname);
#ifdef SLEX_V50
# define SLEX_SAVE_FORMAT "%s.NetHack-saved-game"
#else
# define SLEX_SAVE_FORMAT "%s.SLEX{suffix}-saved-game"
#endif
    slex_component(encodedfnamebuf, fnamebuf,
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_-.",
        sizeof SAVEF - (sizeof SLEX_SAVE_FORMAT - 2));
    snprintf(SAVEF, sizeof SAVEF, SLEX_SAVE_FORMAT, encodedfnamebuf);
    slex_check_path(SAVEF, SAVEPREFIX, 2);
#undef SLEX_SAVE_FORMAT''')
    patch(files, 'strcat(SAVEF, ".e");', '''if (strlen(SAVEF) > sizeof SAVEF - 3)
            SAVEF[sizeof SAVEF - 3] = '\\0';
        strcat(SAVEF, ".e");''')
    patch(main, 'sprintf(lock, "%s-%s",get_username(0),plname);',
          '''{
            extern void slex_lock_name(void);
            slex_lock_name();
            set_savefile_name(); /* preflight the save path before acquiring a lock */
        }''')


def align():
    tag = save_tag()
    edits = Patches()
    for file, signature in [('src/objects.c', 'SCROLL("mail",'),
                            ('src/monst.c', '    MON("mail daemon",')]:
        edits.replace(file, '#ifdef MAIL\n'+signature,
                      '/* Preserve data numbering without enabling mail. */\n'
                      '#if defined(MAIL) || (defined(WIN32) && !defined(SLEX_V50))\n'+signature)
    storage(edits, tag)
    edits.write()


if __name__ == '__main__':
    commands = {'native': native, 'fingerprint': fingerprint, 'port': port, 'align': align}
    commands[sys.argv[1] if len(sys.argv) > 1 else 'align']()
