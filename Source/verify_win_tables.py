"""Check the actual x64 Windows object files against the host's tile export.

Usage: python3 verify_win_tables.py build/objects.o build/monst.o build/entities.tsv
Also reads the sibling artifact.o and artifacts.tsv plus the generated
include directory of the same build. Pass --old only for the separate
compatibility binary. This reads ordinary AMD64 COFF files produced
by the supplied Zig/Clang build. Structure sizes and offsets below refer to
the Windows ABI of this snapshot. Recheck them if the game headers change.
"""
import argparse
from pathlib import Path
import re
import struct
import sys


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


class Coff:
    """Read COFF symbols and resolve 64-bit pointers to string literals."""
    def __init__(self, path):
        raw = path.read_bytes()
        machine, count, _, symtab, nsym, extra, _ = struct.unpack_from('<HHIIIHH', raw)
        require(machine == 0x8664 and not extra, 'Expected a regular AMD64 COFF object')
        self.sections = {}
        for idx in range(1, count + 1):
            header = struct.unpack_from('<8sIIIIIIHHI', raw, 20 + 40*(idx-1))
            _, _, _, size, start, rel, _, nrel, _, flags = header
            if start:
                require(start + size <= len(raw), 'Truncated COFF section')
                self.sections[idx] = (raw[start:start+size], rel, nrel, flags)
        self.symbols = {}
        symbols = {}
        i = 0
        while i < nsym:
            name, offset, idx, _, _, aux = struct.unpack_from('<8sIhHBB', raw, symtab + 18*i)
            if name[:4] == bytes(4):
                start = symtab + nsym*18 + struct.unpack_from('<I', name, 4)[0]
                name = raw[start:raw.index(0, start)]
            name = name.rstrip(b'\0').decode('ascii')
            self.symbols[name] = symbols[i] = (idx, offset)
            i += 1 + aux
        start = next(s for s in ('obj_descr','mons_init','artilist_pre') if self.symbols.get(s,(0,))[0]>0)
        self.section, self.base = self.symbols[start]
        self.data, rel, nrel, flags = self.sections[self.section]
        # COFF uses a dummy first relocation once a section exceeds 65535.
        if flags & 0x01000000:
            require(nrel == 0xffff, 'Bad extended relocation count')
            nrel = struct.unpack_from('<I', raw, rel)[0] - 1
            rel += 10
        require(0 <= nrel <= (len(raw)-rel)//10, 'Truncated relocation table')
        self.ptr = {}
        for i in range(nrel):
            pos, target, kind = struct.unpack_from('<IIH', raw, rel + 10*i)
            require(kind == 1 and pos not in self.ptr, 'Expected distinct ADDR64 relocations')
            self.ptr[pos] = symbols[target]

    def string(self, pos):
        addend = struct.unpack_from('<Q', self.data, pos)[0]
        if pos not in self.ptr:
            require(addend == 0, f'Unresolved string pointer at offset {pos}')
            return b''
        section, offset = self.ptr[pos]
        buf = self.sections[section][0]
        start = offset + addend
        return buf[start:buf.index(0, start)]


def exported_rows(path):
    rows = {'object': [], 'monster': []}
    # Compare source bytes, preserving the game's original encoding.
    for line in path.read_bytes().split(b'\n'):
        if not line:
            continue
        kind, slot, name, appearance, cls, *stats = line.rstrip(b'\r').split(b'\t')
        group = rows[kind.decode('ascii')]
        require(int(slot) == len(group) and len(stats) == 4, f'Bad export row {line!r}')
        group.append((name, appearance, int(cls), *map(int, stats)))
    return rows


def definitions(path):
    text = path.read_text('latin1')
    rows = re.findall(r'^#define[ \t]+(\w+)[ \t]+(\d+)\b', text, re.M)
    return {name: int(value) for name, value in rows}


def artifact_rows(path):
    rows = []
    for line in path.read_bytes().split(b'\n'):
        if not line:
            continue
        ident, slot, label = line.rstrip(b'\r').split(b'\t')
        require(int(ident) == len(rows), f'Bad artifact slot {line!r}')
        rows.append((int(slot), label))
    require(rows and rows[0] == (0, b''), 'Missing artifact dummy')
    return rows


def token(name):
    # makedefs uppercases ASCII and substitutes each other byte individually.
    return re.sub(rb'[^A-Z]', b'_', name.upper()).decode('ascii')


def layout(entities, old=False):
    rows = exported_rows(entities)
    artifacts = artifact_rows(entities.with_name('artifacts.tsv'))
    include = entities.parent.parent/'include'
    names = definitions(include/'onames.h')
    pm = definitions(include/'pm.h')
    classes = definitions(include/'objclass.h')
    items, monsters = rows['object'], rows['monster']
    require(len(items) == names['NUM_OBJECTS'], 'NUM_OBJECTS mismatch')
    require(len(monsters) == pm['NUMMONS'], 'NUMMONS mismatch')
    require(len(artifacts) == names['NROFARTIFACTS']+1, 'NROFARTIFACTS mismatch')
    gold = names['GOLD_PIECE']
    require(items[gold][0] == b'gold piece' and items[gold][2] == classes['COIN_CLASS'],
            'GOLD_PIECE does not refer to a coin')
    prefixes = {classes[k+'_CLASS']:k[:3]+'_' for k in ('WAND','RING','POTION','SPBOOK','SCROLL')}
    prefixes[classes['SPBOOK_CLASS']] = 'SPE_'
    for i, (name, _, group, *rest) in enumerate(items):
        if name:
            prefix = prefixes.get(group, '')
            key = prefix + token(name)[:26 if prefix else 30]
            if group == classes['AMULET_CLASS'] and i == names.get('FAKE_AMULET_OF_YENDOR'):
                key = 'FAKE_AMULET_OF_YENDOR'
            require(names.get(key) == i, f'Object macro {key} disagrees with slot {i}')
    for i, row in enumerate(monsters):
        key = token(row[0])
        require(i in (pm.get('PM_'+key),pm.get('PM_HUMAN_'+key)),
                f'Monster macro for {key} disagrees with slot {i}')
    for i, (slot, name) in enumerate(artifacts[1:],1):
        require(name and 0 < slot < len(items), f'Invalid artifact base at {i}')
        key = re.sub('^PLATINUM_', '', re.sub('^THE_', '', token(name)))[:26]
        require(names.get('ART_'+key) == i, f'Artifact macro ART_{key} disagrees with slot {i}')
    if old:
        cut, mon = names['SCR_MAIL'], pm['PM_MAIL_DAEMON']
        require(items[cut][0] == b'mail' and monsters[mon][0] == b'mail daemon',
                'Compatibility gap symbols do not identify the mail entries')
        del items[cut], monsters[mon]
        gold -= int(cut < gold)
    rows['artifact'] = artifacts
    return rows, (gold, classes['COIN_CLASS'])


def verify_artifacts(obj, expected):
    stride = 64  # struct artifact, x64 Windows
    base = obj.base
    size = (len(expected)+1)*stride
    require(obj.symbols['artilist'] == (0, size) and base+size <= len(obj.data),
            'Artifact count or structure size mismatch')
    for i, (slot, name) in enumerate(expected):
        at = base + i*stride
        require(at+8 in obj.ptr and obj.string(at+8)==name and
                struct.unpack_from('<i',obj.data,at)[0]==slot,
                f'Artifact {i} name or base mismatch for {name!r}')
    last = base+size-stride
    require(last+8 not in obj.ptr and not any(obj.data[last:last+16]),
            'Artifact terminator must have zero type and NULL name')


def verify(obj, kind, expected, coin):
    data, start = obj.data, obj.base
    is_object = kind == 'object'
    if is_object:
        sec, base = obj.symbols['objects']
        require(sec == obj.section and base > start, 'Unexpected obj_descr/objects layout')
        stride = 88  # struct objclass
        count, rem = divmod(base - start, 16)  # two 64-bit pointers
        require(not rem and len(data) - base == count*stride, 'Descriptor/class size mismatch')
        last = base - 16
        require(last not in obj.ptr and last+8 not in obj.ptr and not any(data[last:base]),
                'Expected two NULL pointers at the end of obj_descr')
        require(data[-stride:] == bytes(32)+b'\1'+bytes(55), 'Invalid ILLOBJ_CLASS sentinel')
    else:
        base = start
        stride = 112  # struct permonst
        count, rem = divmod(len(data) - base, stride)
        require(not rem and obj.symbols['mons'] == (0, count*stride),
                'Unexpected mons_init layout or mons allocation')
        last = len(data) - stride
        require(last in obj.ptr and obj.string(last) == b'' and not any(data[last+8:]),
                'Expected an empty monster name and zeroed monster sentinel')
    count -= 1  # exclude the now-verified terminator
    require(count > 0 and expected, 'Empty table')
    wrong = []
    gold = []
    for i, wanted in enumerate(expected[:count]):
        at = base + i*stride
        if is_object:
            name = obj.string(start + i*16)
            desc = obj.string(start + i*16 + 8)
            cls, material, color = data[at+32], struct.unpack_from('<i', data, at+20)[0], data[at+40]
            extra = (material, color, 0, 0)
            if name == b'gold piece':
                gold.append((i, cls))
        else:
            require(at in obj.ptr, f'Missing monster name pointer at slot {i}')
            name, desc, cls = obj.string(at), b'', data[at+8]
            extra = (data[at+52], data[at+104], *struct.unpack_from('<bb', data, at+9))
        actual = (name, desc, cls, *extra)
        # VIDEOSHADES maps CLR_BLACK to 8 on the host and 0 on Windows.
        if actual[4] == 0 and wanted[4] == 8:
            actual = (*actual[:4], 8, *actual[5:])
        if actual != wanted:
            wrong.append(f'slot {i} expected {wanted!r}, got {actual!r}')
    errors = []
    if count != len(expected):
        errors.append(f'{count} Windows entries, expected {len(expected)}')
    if wrong:
        errors.append(f'{len(wrong)} differing rows, first {wrong[0]}')
    if is_object and gold != [coin]:
        errors.append(f'Expected gold at {coin}, got {gold!r}')
    require(not errors, '. '.join(errors))


def validated(objects, monst, entities, old=False, verbose=False):
    rows, coin = layout(entities, old)
    result = {}
    errors = []
    for kind, path in [('object',objects), ('monster',monst),
                       ('artifact',entities.with_name('artifact.o'))]:
        try:
            obj = Coff(path)
            if kind == 'artifact':
                verify_artifacts(obj, rows[kind])
            else:
                verify(obj, kind, rows[kind], coin)
            result[kind] = obj
            if verbose:
                count = len(rows[kind])-int(kind=='artifact')
                print(f'PASS Windows COFF {count} {kind} entries and sentinel' +
                      (f', gold piece at {coin[0]} (class {coin[1]})' if kind=='object' else ''))
        except (ValueError, KeyError, IndexError, StopIteration, struct.error, OSError) as error:
            errors.append(f'FAIL {path}: {error}')
    require(not errors, '\n'.join(errors))
    return result, rows, coin


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('objects', type=Path)
    parser.add_argument('monst', type=Path)
    parser.add_argument('entities', type=Path)
    parser.add_argument('--old', action='store_true', help='Check old save layout only')
    args = parser.parse_args()
    try:
        validated(args.objects, args.monst, args.entities, args.old, verbose=True)
    except (ValueError, KeyError, IndexError, OSError) as error:
        sys.exit(str(error))


if __name__ == '__main__':
    main()
