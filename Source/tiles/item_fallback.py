"""Last-resort 16 px shapes. Only the public appearance seeds a ground icon."""
from terrain import Canvas
from alchemy import ramp

# 1=body, 2=shade, 3=highlight, 4=decoration. A=outline, M=unpainted.
# A wrapped ration, articulated device, splash and coin are built separately
# from the full renderers so even an exotic noun can be represented safely.
_MASKS = {
 'tool': ('jointed device',
   '......AA....AA/.....A33A..A3A/.....A311AA11A/.....A3111112A/......A31112A/.....A41AAAA/...AA114A/..A311AA/.A311A/A3312A/A3112A/.A22A/..AA'),
 'food': ('wrapped ration',
   '..AA....AA/.A13AAAA31A/A3111441112A/A3111441112A/.A22244222A/.A33344332A/A3111441112A/A3111441112A/A1111441122A/.A22244222A/..AAAAAAAA'),
 'rock': ('crag',
   '....AAAAA/...A333312A/..A3111112A/.A311114112A/.A3114411122A/A31111112222A/A11111122122A/A11112221122A/.A222222222A/..AAAAAAAAA'),
 'venom': ('viscous drop',
   '.....A/....A1A/....A12A/...A311A/...A3112A/..A331112A/.A33111112A/..A111112A/...A2222A/.A..AAAA..AA/A14A.....A12A/.AA.......AA'),
 'coin': ('stamped coin',
   '...AAAAAA/..A333331A/.A31111112A/A3111441112A/A3114114112A/A3114114112A/A3111441112A/.A21111112A/..A222222A/...AAAAAA'),
 'other': ('sealed parcel',
   '....AAAA/..AA3311AA/AA33144111AA/A3114114112A/A1311141122A/A1131411222A/A1113422212A/A1111422112A/A1111421112A/.A11142112A/..AA1422AA/....AAAA'),
}

def provisional(family, inks, seed):
    name, mask = _MASKS.get(family, _MASKS['other'])
    main = inks[0]
    shadow, light = ramp(main)
    trim = inks[1] if len(inks)>1 else 'XWOT'[(seed>>10)%4]
    table = str.maketrans('1234',main+shadow+light+trim)
    rows = mask.split('/')
    width = max(map(len,rows))
    if seed&1:rows = [row.ljust(width,'.')[::-1] for row in rows]
    canvas=Canvas()
    canvas.stamp((16-width)//2,(16-len(rows))//2,'/'.join(rows).translate(table))
    return canvas.tile(),name

def detailing(pixels, seed):
    """Engrave a connected, seeded mark, preserving the outline and empty area."""
    body = list(pixels)
    interior = [i for i,c in enumerate(body) if c!='M' and 0<i%16<15 and 16<=i<240
                and all(body[i+j]!='M' for j in (-1,1,-16,16))]
    if not interior:return pixels
    start = interior[seed%len(interior)]
    marks = ((1,16,17),(1,2,18),(16,17,32),(1,17,33),(1,16,-16),(-1,1,16,-16))
    mark=marks[(seed>>12)%len(marks)]
    ink='XWBNOHR'[(seed>>16)%7]
    for j in (0,)+mark:
        if j+start in interior:
            body[j+start]=ink if body[j+start]!=ink else 'A'
    return ''.join(body)

def signature(pixels):
    """Compare patterns while ignoring palette swaps."""
    cmap={}
    return bytes(cmap.setdefault(c,len(cmap)) for c in pixels)
