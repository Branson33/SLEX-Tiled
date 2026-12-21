"""Linux integration test for a completed Classic Tiles build.

Place this folder next to or inside Source/tiles. Run
python3 live.py /path/to/Build-directory [--tiles /path/to/Source/tiles].
Requires GCC, libtinfo.so.6, Python 3 and pexpect. No existing save is used.
All game writes and test objects stay in a new temporary directory.
"""
import argparse, collections, csv, os, re, shutil, struct, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pexpect
from live_sheets import test_sheets
from live_inventory import test_inventory
from live_pickup import test_pickup
from live_monsters import MonsterChecks

if not __debug__:
    raise SystemExit("Run QA without -O. It requires Python assertions.")
here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('build', type=Path)
parser.add_argument('--tiles', type=Path)
parser.add_argument('--old',action='store_true',help='Reproduce the Windows 5.0 runtime table omissions and exercise the compatibility renderer')
args = parser.parse_args()
root = args.build.resolve()
src = root / 'SLASHEM-Extended-master'
native = root / 'native'
tiles = args.tiles.resolve() if args.tiles else next(
    d for d in (here, here.parent, here.parent/'tiles') if (d/'probe.c').is_file())
work = Path(tempfile.mkdtemp(prefix='gear5-qa-'))
print('Isolated QA directory', work, flush=True)

# Build the Linux TTY port with the production hooks and an observer.
def build():
    for h in ['art.h','bridge.h','classic.h','itemgate.h','zone.h','inventory.h']:
        shutil.copyfile(src/'include'/h, work/h)
    (work/'curses.h').write_text('#define TRUE 1\n#define FALSE 0\nextern char *tparm(const char *, ...);\n')
    main = (native/'sys/unix/unixmain.c').read_text('latin1')
    assert main.count('moveloop();') == 1 and 'extern int recover_main' in main
    main = main.replace('extern int recover_main', '#include "fixture.c"\n#include "inventory.inc"\n#include "pickup.inc"\n#include "extrasheet.inc"\nextern int recover_main')
    main = main.replace('goto not_recovered;', 'goto not_recovered;\n        qa_restored=1;')
    main = main.replace('moveloop();', 'if (getenv("TILE_QA_SHEETS")) qa_sheets(); else if (getenv("TILE_QA_PICKUP")) qa_pickup(); else if (qa_restored) { qa_verify(); look_here(0,FALSE); } else if (getenv("TILE_QA_INVENTORY")) qa_inventory(); else qa_run();\n    if (getenv("TILE_QA_TURN")) { (void) fflush(stdout); fprintf(stderr,"[QA:after pile]"); (void) fflush(stderr); }\n    moveloop();')
    main = main.replace('newgame();', 'srandom(2023); srand(2023); newgame();')
    (work/'unixmain.c').write_text(main, encoding='latin1')
    probe = (tiles/'probe.c').read_text().replace('void tile_page_icons(', 'void unused_page_icons(')
    probe = probe.replace('void tile_inventory(', 'void unused_inventory(')
    probe = probe.replace('void tile_pickup(', 'void unused_pickup(')
    probe = probe.replace('void tile_sheet(', 'void unused_sheet(')
    (work/'observer.c').write_text(probe + '\n#include "observer.inc"\n')
    # Omit the optional curses port's registration in this TTY-only test.
    windows = (native/'src/windows.c').read_text('latin1')
    (work/'windows.c').write_text(windows.replace('#ifdef CURSES_GRAPHICS','#if 0'), encoding='latin1')
    # Match the archive's 32-bit quest offsets and flags on LP64 hosts.
    quest = (native/'src/questpgr.c').read_text('latin1')
    quest = re.sub(r'long\s+qt_offsets\[', 'int qt_offsets[', quest)
    (work/'questpgr.c').write_text(quest.replace('qt_offsets, sizeof(long)', 'qt_offsets, sizeof(int)'), 'latin1')
    level = (native/'src/sp_lev.c').read_text('latin1')
    (work/'sp_lev.c').write_text(re.sub(r'long\s+lev_flags;', 'int lev_flags;', level),'latin1')
    rules = (native/'sys/unix/GNUmakefile').read_text().replace('\\\n', ' ')
    # Use actual compiled table definitions. For old layouts match the two
    # missing MAIL rows, even though the host has Unix mail enabled.
    for basename in ('objects.c','monst.c'):
        data=(src/'src'/basename).read_bytes()
        token=b'#if defined(MAIL) || (defined(WIN32) && !defined(SLEX_V50))'
        assert data.count(token)==1
        (work/basename).write_bytes(data.replace(token,b'#if 0' if args.old else b'#if 1'))
    inputs = [work/'observer.c']
    for group, folder in [('SRCOBJ','src'),('SYSUNIXOBJ','sys/unix'),('SYSSHAREOBJ','sys/share'),('WINTTYOBJ','win/tty')]:
        names = re.search('^'+group+' = (.*)$', rules, re.M)[1].split()
        for name in names:
            f = Path(name).with_suffix('.c')
            owner = src if f.stem in ('display','invent','pickup','hack','cmd','wintty','topl') else native
            inputs.append(work/f if f.stem in ('unixmain','windows','questpgr','sp_lev','objects','monst') else owner/folder/f)
    def compile_one(path):
        obj = path.stem+'.o'
        subprocess.run(['gcc', '-DSLEX_V50' if args.old else '-USLEX_V50','-std=gnu89','-w','-O0','-fcommon','-I.', '-I'+str(here),
            '-I'+str(tiles),'-I'+str(native/'include'),'-DDLB','-DDLBAREA=FILE_AREA_SHARE',
            '-DDLBFILE="nhdat"','-c',str(path),'-o',obj], cwd=work, check=True)
        return obj
    with ThreadPoolExecutor(4) as pool:
        objects = list(pool.map(compile_one,inputs))
    subprocess.run(['gcc', *objects, '-l:libtinfo.so.6','-o','live'], cwd=work, check=True)
    for name in ['nhdat','license']:
        shutil.copyfile(native/'dat'/name,work/name)
    shutil.copyfile(native/'include/verinfo.h',work/'verinfo.h')
    (work/'save').mkdir()
    for name in ['record','perm','logfile','xlogfile','livelog']:
        (work/name).touch()

build()
monster_checks=MonsterChecks(root/"Workshop/catalog.tsv",work,args.old)

def read(name):
    path = work/name
    return path.read_text('latin1') if path.exists() else ''

def play(restore=False):
    options = '-u TileQA -p Valkyrie -r human -g female -a neutral'.split()
    env = dict(TERM='xterm', TILE_QA_TURN='1', HOME=str(work), NETHACKDIR=str(work), PATH=os.environ['PATH'])
    if restore:
        for name in ('panel.txt','pile-icons.txt','qa.tsv'):
            (work/name).rename(work/('new-'+name))
    with (work/('restore.log' if restore else 'tty.log')).open('w', encoding='latin1') as log:
        p = pexpect.spawn(str(work/'live'), options, cwd=str(work), env=env,
                          dimensions=(30,160), encoding='latin1', timeout=30, maxread=8192)
        p.logfile_read = log
        try:
            # Synchronize on the fixture returning from look_here, not the
            # wording or repetition of item names in a terminal redraw.
            for _ in range(36):
                if p.expect_exact(['--More--','[QA:after pile]']) == 1:
                    break
                p.send(' ')
            else:
                raise AssertionError('The item pile never closed')
            # Count the icons actually published by the hook on BOTH runs.
            rows = [line.split()[1:] for line in read('pile-icons.txt').splitlines()]
            icons = [int(v) for row in rows for v in row if int(v)]
            ration = next(int(row['actual']) for row in csv.DictReader(
                read('qa.tsv').splitlines(), delimiter='\t') if row['test']=='ration')
            assert ration and icons.count(ration) == 18, (restore, ration, icons)
            # A new message can still page after the pile closes. Wait for
            # the first real turn before sending S, never bypass a prompt.
            for _ in range(16):
                if p.expect_exact(['Exp1 T1', '--More--']) == 0:
                    break
                p.send(' ')
            else:
                raise AssertionError('First turn did not start')
            p.delaybeforesend=0.2
            p.send('S')
            for _ in range(16):
                choice = p.expect_exact(['--More--','[yn]','[ynq]',pexpect.EOF])
                if choice == 3:
                    break
                p.send(' ' if choice==0 else 'y')
            else:
                raise AssertionError('The game failed to save')
        except Exception:
            log.flush()
            print('Restore' if restore else 'New game', 'terminal tail:',
                  repr(read('restore.log' if restore else 'tty.log')[-2500:]))
            raise
        finally:
            p.close()
    assert p.exitstatus == 0 and any((work/'save').iterdir())
    monster_checks.verify(restore)
    if restore:
        assert 'Restoring save file' in read('restore.log')
        assert 'a gray stone' in read('panel.txt') or 'gray stone' in read('panel.txt')
        restored=list(csv.DictReader(read('qa.tsv').splitlines(),delimiter='\t'))
        assert len(restored)==28
        for row in restored:
            assert int(row['expected']) and row['expected']==row['actual'],row
        current = {r['test']:r['actual'] for r in restored}
        prior = {r['test']:r['actual'] for r in csv.DictReader(read('new-qa.tsv').splitlines(),delimiter='\t')}
        for label in ('coin','wand-unknown','wand-stout','wand-wrapped','wand-last'):
            assert current[label]==prior[label] and int(current[label])>0
        print('PASS restored companion save, preserved gold and four wand cases, then saved again.')

def check():
    rows = list(csv.DictReader(read('qa.tsv').splitlines(), delimiter='\t'))
    labels={r['test'] for r in rows}
    assert len(rows)==len(labels)==33 and {'synthetic','synthetic-X','replaced-object',
        'hallucination','description-unknown','artifact-unexamined','live-object'}<=labels
    for row in rows:
        assert int(row['expected']) and row['expected']==row['actual'], row
    ids = {r['test']:int(r['actual']) for r in rows}
    import json
    idx=json.loads((root/'Workshop/items.json').read_text())
    # Resolve slots from the generated catalog independently of C's bases[].
    with (root/'Workshop/catalog.tsv').open(encoding='utf8',newline='') as stream:
        catalog=[r for r in csv.DictReader(stream,delimiter='\t') if r['kind']=='object']
    def find(family,key,value):
        return int(next(r['slot'] for r in catalog if r['family']==family and r[key]==value))
    mail=find('scroll','name','mail')
    slots={'coin':find('coin','name','gold piece')}
    slots['wand-last']=max(int(r['slot']) for r in catalog if r['family']=='wand')
    assert slots['wand-last']==slots['coin']-1
    for label in ('stout','wrapped'):
        slots['wand-'+label]=find('wand','appearance',label)
    for test,slot in slots.items():
        row=next(r for r in rows if r['test']==test)
        assert int(row['desc'])==slot-int(args.old and slot>mail)
        assert ids[test]==idx[str(slot)]['visible']['tile']
    assert len({ids[n] for n in ['coin','wand-last','wand-stout','wand-wrapped']})==4
    assert ids['gray-unknown-A']==ids['gray-unknown-B']
    assert len({v for k,v in ids.items() if k.startswith('gray-')})==3
    assert any(r['desc']!=r['type'] for r in rows)
    assert ids['potion-known']==ids['potion-unknown']
    panel = read('panel.txt').partition('open=1 lines=-1')[2]
    assert all(s in panel for s in ('Things that are here:', 'dagger','food ration','open=0 lines=0'))
    assert 'mode switch' not in panel
    pages = [list(map(int,line.split()[1:])) for line in read('pile-icons.txt').splitlines()]
    items = ['gray-known-A','gray-unknown-B','potion-unknown'] + ['dagger','ration']*18 + ['dagger']
    assert len(pages)==2 and [v for page in pages for v in page if v]==[ids[k] for k in items], pages
    assert "blocks the modron monodrone's attack." in read('joined.txt')
    assert 'Welcome to experience level 3.  The modron monodrone misses.' in read('joined.txt')
    assert 'END-MESSAGE--More--' in read('messages.txt')
    counts = collections.Counter(struct.unpack('=1659i',(work/'inlays.bin').read_bytes()))
    del counts[0]
    assert len(counts)==2, counts
    print('5.0 order' if args.old else 'current order',f'PASS {len(rows)} item checks, 40 icons on two pages, joined and wrapped messages, room inlays, save')

play()
check()

play(restore=True)
test_inventory(work)
test_pickup(work)
test_sheets(work)

