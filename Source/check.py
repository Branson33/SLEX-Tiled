"""Run from the build root. Use --header PATH to supply a generated date.h."""
import argparse
from pathlib import Path
import re
import struct
import subprocess


def require(ok, message):
    if not ok:
        raise ValueError(message)


def version_header(path):
    macros = ('VERSION_NUMBER','VERSION_FEATURES','VERSION_SANITY1','VERSION_SANITY2')
    if path is None:
        path = Path('SLASHEM-Extended-master/include/date.h')
        if not path.is_file():
            path = Path('Workshop/date.h')
        if not path.is_file():
            # A binary-only 5.1 distribution lacks the generated headers.
            # Updated trees must pass --header or run in the build root.
            return struct.pack('<4I',0x03000000,0xfeec6,0xab3cf209,0xe11778b8)
    values = {k:int(v,0) for k,v in re.findall(
        r'^#define[ \t]+(VERSION_\w+)[ \t]+(0[xX][0-9a-fA-F]+|\d+)[uUlL]*\b',
        path.read_text('latin1'), re.M)}
    return struct.pack('<4I',*(values[k] for k in macros))


def check_pe(folder, header):
    for filename in ['SLEX.exe','SLEX Tiled.exe','nhdefkey.dll','nh340key.dll','nhraykey.dll']:
        path = folder/filename
        report = subprocess.check_output(['objdump','-p',path], text=True, errors='replace')
        require('pei-x86-64' in report, f'Unexpected PE architecture for {path}')
        if filename=='SLEX Tiled.exe':
            require('Windows GUI' in report and 'CreateProcessW' in report,'Expected desktop launcher')
        elif path.suffix=='.dll':
            for name in ['CheckInput','NHkbhit','ProcessKeystroke','SourceWhere','SourceAuthor','KeyHandlerName']:
                require(name in report, f'{path} missing {name}')
        else:
            require('Windows CUI' in report, 'Expected a console executable')
            require(header in path.read_bytes(), 'Game version and archive header disagree')
        print(path,'x64 OK')


def archive(path):
    data = path.read_bytes()
    with path.open('rb') as f:
        _, n, _, start, size = map(int, f.readline().split())
        require(size==len(data), 'Truncated nhshare archive')
        idx = [f.readline().split() for _ in range(n)]
        require(f.tell()==start and int(idx[1][1])==start, 'Archive directory size mismatch')
    files = {}
    for (name,a),b in zip(idx,[entry[1] for entry in idx[1:]]+[size]):
        require(0<=int(a)<int(b)<=size, f'Archive offsets invalid for {name!r}')
        files[name[1:].decode()] = data[int(a):int(b)]
    require(len(files)==n, 'Duplicate archive entries')
    return files


def check_data(files, header):
    levels = [k for k in files if k.endswith('.lev')]
    dungeons = [k for k in files if re.fullmatch(r'dungeon\d*', k)]
    required = {'dungeon'+('' if i==1 else str(i)) for i in range(1,9)}
    require(levels and required<=set(dungeons), 'Missing game levels or dungeon archives')
    for k in levels+dungeons:
        require(files[k].startswith(header), f'Bad version header in {k}')
    print(len(files)-1,'archive members,',len(levels),'level headers,',len(dungeons),'dungeon headers OK')
    quest = files['quest.dat']
    num = struct.unpack_from('<I',quest)[0]
    require(0<num and 4+7*num<=len(quest), 'Bad quest directory')
    count = 0
    for off in struct.unpack_from(f'<{num}I',quest,4+3*num):
        m = struct.unpack_from('<I',quest,off)[0]
        require(off+4+16*m<=len(quest), 'Truncated quest message table')
        for j in range(m):
            pos, length = struct.unpack_from('<II',quest,off+4+16*j+8)
            require(pos+length<=len(quest), 'Quest message outside file')
            count += 1
    print(num,'quest sections,',count,'message ranges OK')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--header', type=Path)
    args = parser.parse_args()
    header = version_header(args.header)
    check_pe(Path('SLEX'), header)
    check_data(archive(Path('SLEX/nhshare')),header)
