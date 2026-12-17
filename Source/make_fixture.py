"""Build private test inputs only. Outputs are not playable releases."""
import zipfile,sys
from pathlib import Path
from sourcezip import BUNDLED
def fixture(output,broken=False):
    assert not output.exists()
    with zipfile.ZipFile(BUNDLED) as old,zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for info in old.infolist():
            k=info.filename.partition('/')[2]
            if not k:continue
            data=old.read(info)
            if broken:
                if k=='win/tty/wintty.c':data=data.replace(b'mapglyph(glyph, &ch, &color, &special, x, y);',b'mapglyph(glyph, &ch, &color, &special, x,y);')
            elif k=='src/monst.c':
                i=data.index(b'    MON("small ant"');j=data.index(b'    MON("slow ant"',i)
                data=data[:j]+data[i:j].replace(b'small ant',b'copper test ant')+data[j:]
            elif k=='src/objects.c':
                i=data.index(b'WAND((char *)0,        "forked"')
                j=data.index(b'\n',i)+1
                data=data[:i]+data[i:j].replace(b'"forked"',b'"grey and red"')+data[i:]
            elif k=='include/artilist.h':
                i=data.index(b'A("Firewall",');j=data.index(b'\n\n',i)+2
                data=data[:j]+data[i:j].replace(b'"Firewall"',b'"Giant Red Ember"')+data[j:]
            z.writestr('SLEX-test-copy/'+k,data)
if __name__=='__main__':fixture(Path(sys.argv[1]),'--broken' in sys.argv)
