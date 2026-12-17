"""Compare generated assets, linked PE tables and save paths to one build.

Run python3 verify_release.py BUILD [--old]. The optional switch checks the
baseline compatibility binary in addition to the current Windows release.
"""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import struct
from verify_win_tables import validated, definitions, require


class Image:
    """Map the initialized data of a linked x64 Windows image."""
    def __init__(self, path):
        raw = path.read_bytes()
        off = struct.unpack_from('<I', raw, 60)[0]
        require(raw[:2] == b'MZ' and raw[off:off+6] == b'PE\0\0\x64\x86',
                f'{path} is not an x64 PE')
        count = struct.unpack_from('<H',raw,off+6)[0]
        opt = struct.unpack_from('<H',raw,off+20)[0]
        require(struct.unpack_from('<H',raw,off+24)[0] == 0x20b, 'Expected PE32+')
        base = struct.unpack_from('<Q',raw,off+48)[0]
        sections = {}
        for i in range(count):
            at = off + 24 + opt + i*40
            name, _, rva, size, pos = struct.unpack_from('<8sIIII', raw, at)
            require(pos+size <= len(raw), 'Truncated PE section')
            sections[name.rstrip(b'\0')] = (base+rva,raw[pos:pos+size])
        self.address, self.literals = sections[b'.rdata']
        self.data = sections[b'.data'][1]

    def check_maps(self, atlas, arrays):
        require(atlas in self.literals, 'Linked artwork mismatch')
        for key, values in arrays.items():
            packed = struct.pack(f'<{len(values)}i',*values)
            require(packed in self.literals, f'Linked {key} mismatch')

    def compare(self, kind, coff):
        # Find a name reference from the actual COFF table. Neither a fixed
        # item number nor a fixed string is stable across upstream releases.
        pointers = [p for p in coff.ptr if p >= coff.base]
        anchor = max(pointers, key=lambda p: len(coff.string(p)))
        needle = coff.string(anchor) + b'\0'
        offsets = []
        pos = self.literals.find(needle)
        while pos >= 0:
            pointer = struct.pack('<Q', self.address+pos)
            ref = self.data.find(pointer)
            while ref >= 0:
                offsets.append(ref-anchor)
                ref = self.data.find(pointer,ref+1)
            pos = self.literals.find(needle,pos+1)
        # Compare every linked string via its relocated address, then verify
        # all remaining bytes including classes, base types and sentinels.
        def matches(start):
            if start+coff.base < 0 or start+len(coff.data) > len(self.data):
                return False
            block = bytearray(self.data[start+coff.base:start+len(coff.data)])
            for p in pointers:
                j = p-coff.base
                target = struct.unpack_from('<Q',block,j)[0]-self.address
                if target < 0 or not self.literals.startswith(coff.string(p)+b'\0',target):
                    return False
                block[j:j+8] = coff.data[p:p+8]
            return block == coff.data[coff.base:]
        require(any(matches(pos) for pos in offsets), f'Linked {kind} table mismatch')


def decode(raw):
    return raw.decode('cp1252','replace')


def maps(folder, include, rows):
    def load(name):
        return json.loads((folder/(name+'.json')).read_text(encoding='utf8'))

    art = load('art')
    require(art[0][1]=='' and all(re.fullmatch('[A-Z]{256}',p) for _,p in art[1:]),
            'Bad 16x16 pixel table')
    atlas = b''.join(p.encode()+b'\0' for _,p in art[1:])
    items = load('items')
    relics = load('artifacts')
    rooms = load('rooms')
    arrays = {name:[int(i) for i in re.findall(r'\d+',values)]
              for name,values in re.findall(r'static const int (\w+)\[\]=\{([^}]+)\}',
                                            (include/'classic.h').read_text('latin1'))}
    room_count = max(entry['id'] for entry in rooms.values())+1
    expected = {k:[] for k in ('tileObj','tileMon','tileTerrain','tileNamed',
                               'tileRelic','relicType','relicHue')}
    expected.update(roomBase=[0]*room_count,roomAccent=[0]*room_count)
    families = {
        'object':{n:k[:-6].lower() for k,n in definitions(include/'objclass.h').items()
                  if k.endswith('_CLASS')},
        'monster':{n:k[2:].lower() for k,n in definitions(include/'monsym.h').items()
                   if k.startswith('S_')}}
    with (folder/'catalog.tsv').open(encoding='utf8',newline='') as f:
        for entry in csv.DictReader(f, delimiter='\t'):
            kind = entry['kind']
            key = {'object':'tileObj','monster':'tileMon'}.get(kind,'tileTerrain')
            slot = len(expected[key])
            require(int(entry['slot'])==slot, f'Noncontiguous {key} catalog')
            tile = int(entry['tile'])
            expected[key].append(tile)
            if kind in families:
                name, desc, cls = rows[kind][slot][:3]
                require((entry['name'],entry['appearance'],entry['family']) ==
                        (decode(name),decode(desc),families[kind][cls]),
                        f'Catalog mismatch for {kind} {slot}')
            if kind=='object':
                meta = items[str(slot)]
                require(meta['visible']['tile']==tile,f'Item appearance mismatch at {slot}')
                expected['tileNamed'].append((meta['known'] or {}).get('tile',0))
    require(len(items)==len(rows['object'])==len(expected['tileObj']) and
            len(rows['monster'])==len(expected['tileMon']) and
            len(relics)==len(rows['artifact']), 'Incomplete catalog')
    for i, relic in enumerate(relics):
        base, label = rows['artifact'][i]
        require((relic['id'],relic['slot'],relic['label'])==(i,base,decode(label)),
                f'Artifact metadata mismatch at {i}')
        expected['tileRelic'].append(relic['tile'])
        expected['relicType'].append(base)
        expected['relicHue'].append(int(relic.get('explicit',False)))
    for room in rooms.values():
        if room['tiles']:
            expected['roomBase'][room['id']],expected['roomAccent'][room['id']] = room['tiles']
    extra=load('effects')
    require({k:len(v) for k,v in extra.items()}==dict(tileBlast=63,tileZap=40,tileWarn=6,tileMarker=2), 'Unexpected FX dimensions')
    expected.update(extra)
    require(set(expected)==set(arrays), f'Unexpected mapping tables {set(arrays)^set(expected)}')
    for key, values in expected.items():
        require(values==arrays[key], f'Generated {key} differs from exported metadata')
        if key not in ('relicHue','relicType'):
            require(all(0<=v<len(art) for v in values), f'Bad {key} pixel reference')
    return atlas, arrays


def check(root, old=False):
    src = root/'SLASHEM-Extended-master'
    build = src/'build'
    paths = (src/'src/files.c').read_text('latin1')
    save = re.search(r'"%s\.SLEX(51|[A-F0-9]{4})-saved-game"', paths)
    require(save is not None, 'Missing isolated save path')
    tag = save[1]
    if os.environ.get('SLEX_SAVE_TAG'):
        require(tag==os.environ['SLEX_SAVE_TAG'].upper(), 'Unexpected save namespace')
    require(not old or tag=='51','Legacy mode is for baseline builds only')
    for legacy in ([False,True] if old else [False]):
        directory = src/'legacy' if legacy else build
        file = root/('Compatibility/Continue-5.0.exe' if legacy else 'SLEX/SLEX.exe')
        objects, rows, coin = validated(directory/'objects.o', directory/'monst.o',
                                        build/'entities.tsv',legacy)
        if not legacy:
            atlas, arrays = maps(root/'Workshop',src/'include',rows)
        image = Image(file)
        for kind, coff in objects.items():
            image.compare(kind,coff)
        image.check_maps(atlas,arrays)
        for pattern in ['%s.NetHack-saved-game','bon%s']:
            require((pattern.encode()+b'\0' in image.literals)==legacy, 'Legacy save/bones path')
        lock = '%s+%s' if tag=='51' else f'%s+{tag}+%s'
        for pattern in [f'%s.SLEX{tag}-saved-game',f'b{tag}%s',lock]:
            require((pattern.encode()+b'\0' in image.literals)!=legacy, 'Current save, lock or bones path')
        print(f'PASS {file.name} x64, {len(rows["object"])} items, gold at {coin[0]}, '
              f'{len(rows["monster"])} monsters, {len(rows["artifact"])-1} artifacts, '
              f'{len(arrays)} lookup tables, {len(atlas)//257} sprites and isolated save/bones paths.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--old',action='store_true',help='Also check the baseline compatibility executable')
    args = parser.parse_args()
    check(args.root,args.old)
