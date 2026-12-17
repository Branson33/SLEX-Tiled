"""Pack the existing human tile as a Win32 application icon."""
from pathlib import Path
import json,struct,sys
from pigment import HEX
p=Path(sys.argv[1])
name,hero=json.loads((p/'art.json').read_text())[665]
if name!='human' or len(hero)!=256:raise ValueError('Review the player tile')
images=[]
for size in [16,32,48,64]:
    data=b''.join(struct.pack('<I',0xff000000|int(HEX[ord(hero[y*16//size*16+x*16//size])-65],16))
        for y in reversed(range(size)) for x in range(size))
    mask=bytes(size*((size+31)//32)*4)
    dib=struct.pack('<IiiHHIIiiII',40,size,2*size,1,32,0,len(data),0,0,0,0)+data+mask
    images.append((size,dib))
offset=6+16*len(images)
out=struct.pack('<HHH',0,1,len(images))
for size,dib in images:
    out+=struct.pack('<BBBBHHII',size,size,0,0,1,32,len(dib),offset)
    offset+=len(dib)
Path('hero.ico').write_bytes(out+b''.join(v for _,v in images))
Path('hero.rc').write_text('101 ICON "hero.ico"\n')
