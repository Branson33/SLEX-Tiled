"""Exercise verifier failure cases against a completed build, without editing it."""
import argparse
from pathlib import Path
from unittest.mock import patch

from verify_release import Image, maps
from verify_win_tables import validated, verify, verify_artifacts, layout, require


def rejects(operation, message):
    try:
        operation()
    except ValueError as exc:
        require(message in str(exc), f'Unexpected diagnostic {exc}')
        return
    raise AssertionError(f'Expected rejection for {message}')


def moved_slots():
    # Add three new entries in front of existing rows. The caller supplies
    # fresh makedefs symbols and artifact bases as in a real rebuild.
    headers = {
        'objclass.h': {'WAND_CLASS':12, 'RING_CLASS':4, 'POTION_CLASS':9,
                       'SPBOOK_CLASS':11, 'SCROLL_CLASS':10, 'COIN_CLASS':13,
                       'AMULET_CLASS':5},
        'onames.h': {'NUM_OBJECTS':5,'NROFARTIFACTS':2,'STRANGE_OBJECT':0,
                     'NEW_DAGGER':1,'SCR_MAIL':2,'WAN_LIGHT':3,'GOLD_PIECE':4,
                     'ART_NOVEL':1,'ART_OLD':2},
        'pm.h': {'NUMMONS':3,'PM_NEW':0,'PM_MAIL_DAEMON':1,'PM_OLD':2}
    }
    def sample(_):
        return {'object': [(b'strange object',b'',1),(b'new dagger',b'',2),
                           (b'mail',b'stamped',10),(b'light',b'glass',12),(b'gold piece',b'',13)],
                'monster': [(b'new',),(b'mail daemon',),(b'old',)]}
    artifacts = [(0,b''),(1,b'Novel'),(3,b'The Old')]
    with patch('verify_win_tables.definitions',lambda path: headers[path.name]), \
         patch('verify_win_tables.exported_rows',sample), \
         patch('verify_win_tables.artifact_rows',lambda path: artifacts):
        path = Path('build/entities.tsv')
        rows, gold = layout(path)
        require(gold==(4,13) and rows['artifact']==artifacts,'Moved slot check failed')
        rows, gold = layout(path,old=True)
        require(gold==(3,13) and rows['monster'][1][0]==b'old','Legacy gap translation failed')
        headers['onames.h']['ART_OLD']=1
        rejects(lambda: layout(path), 'Artifact macro')


def test(root):
    moved_slots()
    src = root/'SLASHEM-Extended-master'
    build = src/'build'
    objects, rows, coin = validated(build/'objects.o', build/'monst.o', build/'entities.tsv')
    image = Image(root/'SLEX/SLEX.exe')
    atlas, arrays = maps(root/'Workshop',src/'include',rows)
    image.check_maps(atlas, arrays)
    for name, values in arrays.items():
        alternate = values.copy()
        alternate[len(values)//2] = -1
        rejects(lambda: image.check_maps(atlas, {name:alternate}),name)
    rejects(lambda: image.check_maps(b'!'+atlas[1:], {}),'artwork')
    for kind, table in objects.items():
        image.compare(kind, table)
        original = table.data
        modified = bytearray(original)
        if kind=='artifact':
            offset = table.base + 64  # first non-dummy artifact
        elif kind=='object':
            offset = table.symbols['objects'][1] + 88*coin[0] + 32
        else:
            offset = table.base + 8
        modified[offset] ^= 1
        table.data = bytes(modified)
        if kind=='artifact':
            rejects(lambda: verify_artifacts(table,rows[kind]),'base mismatch')
        else:
            rejects(lambda: verify(table,kind,rows[kind],coin),'differing rows')
        rejects(lambda: image.compare(kind,table),'table mismatch')
        table.data = original
    print(f'PASS moved slot and legacy gap tests, rejected bad symbols, three damaged tables, '
          f'{len(arrays)} stale lookups and stale artwork')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    test(parser.parse_args().root)
