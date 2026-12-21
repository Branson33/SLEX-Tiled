"""Exercise the build transforms in temporary copies from the bundled source.
Run from any directory with python3 -B test_port.py. No cross compiler needed.
"""
import os
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import align

TOOLS = Path(__file__).resolve().parent
BASE = (4, 28, 56, 48, 56, 16, 16, 736, 136, 392, 88248, 49673, 9167)


class PortTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory(prefix='SLEX Port Test ')
        self.addCleanup(work.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(work.name)
        archive = zipfile.ZipFile(TOOLS/'SLASHEM-Extended-master.zip')
        self.addCleanup(archive.close)
        self.archive = archive

    def extract(self, *paths):
        for name in paths:
            src = 'sys/share/dgn_yacc.c' if name=='util/dgn_yacc.c' else name
            dest=Path(name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(self.archive.read('SLASHEM-Extended-master/'+src))

    def test_native_generator(self):
        names = ('util/dgn_yacc.c', 'include/global.h', 'include/sp_lev.h', 'include/qtext.h',
                 'util/makedefs.c', 'util/lev_main.c', 'sys/unix/GNUmakefile')
        self.extract(*names)
        path = Path('util/makedefs.c')
        # Line number shifts are fine. A missing anchor must stop the batch.
        path.write_bytes(b'\n'*20 + path.read_bytes())
        original = path.read_bytes()
        path.write_bytes(original.replace(b'sizeof(char)*LEN_HDR + sizeof(long)', b'changed'))
        with self.assertRaisesRegex(ValueError, 'util/makedefs.c'):
            align.native()
        self.assertIn(b'#include "date.h"', Path(names[0]).read_bytes())
        path.write_bytes(original)
        align.native()
        self.assertIn(b'sizeof(qt_hdr.offset[0])', path.read_bytes())
        target = BASE[:10]+(BASE[10]+8,)+BASE[11:]
        with patch.object(align, 'probe', side_effect=[BASE,target]):
            align.fingerprint()
        self.assertIn(b'88256U /* Windows you */', path.read_bytes())
        with patch.object(align, 'probe', side_effect=[BASE,(8,)+BASE[1:]]):
            with self.assertRaisesRegex(ValueError, 'layout mismatch'):
                align.fingerprint()
        with self.assertRaisesRegex(ValueError, 'struct flag'):
            with patch.object(align, 'probe', return_value=BASE):
                align.fingerprint()

    def test_port_header(self):
        self.extract('src/files.c', 'sys/share/pcmain.c', 'sys/winnt/nttty.c',
                     'src/windows.c', 'src/dlb.c')
        Path('include').mkdir()
        Path('include/onames.h').write_text('#define NROFARTIFACTS 7340\n')
        header = ('#define VERSION_NUMBER 0x03000000UL\n#define VERSION_FEATURES 0x000feec6UL\n'
                  '#define VERSION_SANITY1 0xae3dc20aUL\n#define VERSION_SANITY2 0xe11778b8UL\n')
        Path('include/verinfo.h').write_text(header)
        Path('include/date.h').write_text(header+'"Unix SlashEMExtended"\n')
        with patch.object(align, 'probe', return_value=BASE):
            with self.assertRaisesRegex(ValueError, 'VERSION_SANITY1'):
                align.port()
        table = BASE[:11]+(49674,9168)
        with patch.object(align, 'probe', return_value=table):
            align.port()
        self.assertIn('Windows x64', Path('include/date.h').read_text())
        Path('include/verinfo.h').write_text(header.replace('e11778b8','e11778bb'))
        with self.assertRaisesRegex(ValueError, 'VERSION_SANITY2'):
            align.verify_version(table)

    def test_mail_and_storage(self):
        self.extract('src/objects.c', 'src/monst.c', 'src/files.c', 'sys/share/pcmain.c')
        for invalid in ('51', 'AB/G', '1A2B3', ' +AA', '123\n'):
            with patch.dict(os.environ, SLEX_SAVE_TAG=invalid):
                with self.assertRaisesRegex(ValueError, 'SLEX_SAVE_TAG'):
                    align.align()
        path = Path('src/monst.c')
        original = path.read_bytes()
        path.write_bytes(original.replace(b'MON("mail daemon",', b'MON("other",'))
        with self.assertRaisesRegex(ValueError,'src/monst.c'):
            align.align()
        self.assertNotIn(b'SLEX_V50',Path('src/objects.c').read_bytes())
        path.write_bytes(original)
        with patch.dict(os.environ, SLEX_SAVE_TAG='7abc'):
            align.align()
        code = Path('src/files.c').read_text('latin1')
        for literal in ('%s.SLEX7ABC-saved-game','b7ABC%s','%s+7ABC+%s'):
            self.assertEqual(code.count(literal),1)

    def test_hooks_and_lock(self):
        self.extract('sys/share/pcmain.c', 'sys/share/pcunix.c', 'include/ntconf.h',
                     'src/files.c', 'src/restore.c', 'src/save.c',
                     'sys/winnt/nttty.c','sys/winnt/nhdefkey.c','sys/winnt/nh340key.c','sys/winnt/nhraykey.c')
        for script in ('hooks.py','locks.py','desktop.py'):
            runpy.run_path(str(TOOLS/script))
            with self.assertRaises(ValueError):
                runpy.run_path(str(TOOLS/script))
        self.assertIn(b'_O_EXCL', Path('sys/share/pcunix.c').read_bytes())


if __name__=='__main__':
    unittest.main()
