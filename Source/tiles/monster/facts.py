"""Extract Windows monster traits and cross-check a separate native build.

All six attack positions are represented. An attack absent from attack_slots
has a zero tuple. AT_NONE with any other nonzero field is a passive attack.
Definitions describe the initial species table, not runtime equipment,
polymorphs, randomized traits or illusions.
"""
from pathlib import Path
import argparse
import ast
from collections import defaultdict
import csv
import hashlib
import json
import re
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
if str(HERE.parents[1]) not in sys.path:
    sys.path.insert(0, str(HERE.parents[1]))
from verify_win_tables import Coff, require, token

# Windows AMD64, struct permonst in include/permonst.h. Host values come
# from a separate C export to catch offsets changing before matching art.
ROW = struct.Struct('<8xB5bH24BHHh2xiB3x12IB7x')
ATTACKS = 6
HEADERS = b'#include "config.h"\n#include "permonst.h"\n#include "monsym.h"\n#include "color.h"\n'


def digest(value, width=24):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:width]


def definitions(include):
    """Use active macros, avoiding commented definitions and disabled aliases."""
    raw = subprocess.check_output(['gcc','-E','-dM','-I',str(include),'-x','c','-'],input=HEADERS)
    texts = dict(re.findall(r'^#define (\w+) (.+)$',raw.decode('cp1252','replace'),re.M))
    defs = {}
    for name, expr in texts.items():
        if not re.fullmatch(r'(?:S|M[0-9]+|MR2?|MS|MZ|AT|AD|G|CLR)_\w+|NO_COLOR',name):
            continue
        if name in ('G_GONE','AT_ANY','AD_ANY','MS_ANIMAL','MS_ORC','MZ_HUMAN'):
            continue
        match = re.fullmatch(r'(0x[\da-fA-F]+|[0-9]+)[uUlL]*',expr)
        require(match, f'Review changed macro {name} = {expr}')
        defs[name] = int(match[1],0)

    def table(prefix):
        tab = {}
        for key,value in defs.items():
            if key.startswith(prefix):
                require(value not in tab, f'Review alias {key} for {tab.get(value)}')
                tab[value] = key
        return tab

    # Source symbols here are single bytes, including four extended glyphs.
    glyphs = {}
    for key,num in defs.items():
        if key.startswith('S_') and 'DEF_'+key[2:] in texts:
            glyph = texts['DEF_'+key[2:]]
            glyph = glyph[1:-1].replace("\\'", "'")
            require(len(glyph)==1, f'Check the class symbol for {key}')
            glyphs[num] = glyph
    require(defs['S_ZOUTHERN']==defs['S_ZRUTY'], 'Update the shared z symbol')
    colors = {i:k for i,k in table('CLR_').items() if k!='CLR_MAX'}
    # VIDEOSHADES swaps black and no color. Store the Windows values.
    colors[0] = 'CLR_BLACK'
    colors[8] = 'NO_COLOR'
    groups = {}
    for prefix in ['MR','G']+['M'+str(i) for i in range(1,11)]:
        banks = (prefix+'_','MR2_') if prefix=='MR' else (prefix+'_',)
        pairs = []
        for key,val in defs.items():
            if not key.startswith(banks): continue
            # mvitals flags use the same prefix and have no meaning in geno.
            if key in {'G_KNOWN','G_GENOD','G_EXTINCT','G_FREQ','MR_TYPEMASK',
                       'M3_COVETOUS','M3_WAITMASK','M3_WANTSALL'}:
                continue
            pairs.append((val, key))
        groups[prefix] = sorted(pairs)
    return defs, glyphs, colors, groups, table('AT_'), table('AD_'), table('MZ_'), table('MS_')


def unpack_mask(value,prefix,groups):
    """Include composites only on a full match. NOHANDS alone is not NOLIMBS."""
    names = []
    rest = value
    for mask,name in groups[prefix]:
        if mask and value & mask == mask:
            names.append(name)
            rest &= ~mask
    if rest:
        names.append(f'{prefix}_0x{rest:08X}')
    return names


def host_rows(root, tmp):
    out = tmp/'host'
    subprocess.run(['gcc','-w','-std=gnu99','-I',str(root/'include'),str(HERE/'extract.c'),
                    str(root/'src/monst.o'),'-o',str(out)],check=True)
    with (tmp/'host.tsv').open('wb') as stream:
        subprocess.run([str(out)],stdout=stream,check=True)
    with (tmp/'host.tsv').open('rb') as stream:
        for line in stream:
            name, fields = line.split(b'\t')
            yield name, tuple(map(int, fields.split()))


def notes(source):
    """Collect notes that begin on a MON opening line. Skip quoted markers."""
    labels = {}
    lines = source.split(b'\n')
    for i,first in enumerate(lines):
        if b'MON(' not in first or (b'/*' not in first and b'//' not in first):
            continue
        bare = re.sub(rb'"(?:[^"\\]|\\.)*"', b'""', first)
        if b'/*' not in bare and b'//' not in bare:
            continue
        parts = []
        line = first.decode('cp1252','replace')
        pos = line.find('MON(')+4
        while pos < len(line):
            m = re.search(r'"(?:[^"\\]|\\.)*"|/\*|//', line[pos:])
            if not m:
                break
            pos += m.end()
            if m[0].startswith('"'):
                continue
            if m[0]=='//':
                parts.append(line[pos:])
                break
            comment,stop,tail = line[pos:].partition('*/')
            j = i
            while not stop:
                j += 1
                require(j<len(lines), f'Unclosed monster comment at line {i+1}')
                more,stop,tail = lines[j].decode('cp1252','replace').partition('*/')
                comment += ' '+more.lstrip(' \t*')
            parts.append(comment)
            if i!=j:
                break
            pos = len(line)-len(tail)
        labels[i+1]=' '.join(' '.join(parts).split())
    return labels


def provenance(root,tmp):
    """Stringify the selected MON arguments before their macros expand.

    The compiler resolves comments, line continuations and conditional
    compilation. Looking for MON(...) in the text directly would admit
    inactive records and shift the associations. These labels supplement
    the two compiled tables. None can override the Windows values.
    """
    source=(root/'src/monst.c').read_bytes().replace(b'\r\n',b'\n')
    annotations=notes(source)
    where=re.search(rb'(?m)^[ \t]*(?:NEARDATA\s+)?struct\s+permonst\s+mons_init\s*\[\s*\]\s*=',source)
    require(where, 'Check mons_init source declaration')
    start=where.start()
    marker=b"""#undef MON
#define MON(nam,sym,lvl,gen,atk,siz,mr1,mr2,f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,col) SLEX_ROW __LINE__ nam #sym #siz #f1 #f2 #f3 #f4 #f5 #f6 #f7 #f8 #f9 #f10 #col END_SLEX_ROW
"""
    marker+=b'#line %d\n' % (source[:start].count(b'\n')+1)
    with (tmp/'source').open('wb') as out:
        subprocess.run(['gcc','-w','-E','-P','-I',str(root/'include'),'-I',str(root/'src'),'-x','c','-'],
                       input=source[:start]+marker+source[start:],stdout=out,check=True)
    del source
    with (tmp/'source').open('r',encoding='latin1') as stream:
        for line in stream:
            for num,fields in re.findall(r'SLEX_ROW (\d+) (.*?) END_SLEX_ROW',line):
                parts=re.findall(r'"((?:[^"\\]|\\.)*)"',fields)
                require(len(parts)==14,f'Check MON arguments at line {num}')
                name,symbol,body,*banks,color=parts
                if '\\' in name:
                    name=ast.literal_eval('"'+name+'"')
                require(body.startswith('SIZ(') and body.endswith(')'),f'Check SIZ at line {num}')
                _,_,extension,sound,size=(v.strip() for v in body[4:-1].split(','))
                displaced=[]
                for bank,expr in enumerate(banks,1):
                    for field in re.findall(r'\bM[0-9]+_\w+',expr):
                        if not field.startswith(f'M{bank}_'):
                            displaced.append([field,bank])
                yield name.encode('latin1'),dict(
                    source_line=int(num),source_family=symbol,source_sound=sound,
                    source_size=size,source_color=color,source_extension=extension,
                    misplaced_flags=displaced,note=annotations.get(int(num),''))


def validate_layout(obj, count):
    size = (count+1)*ROW.size
    require(obj.symbols['mons']==(0,size) and len(obj.data)-obj.base==size,
            'Monster count or Windows ABI changed')
    sentinel = obj.base+count*ROW.size
    require(sentinel in obj.ptr and obj.string(sentinel)==b'' and not any(obj.data[sentinel+8:]),
            'Invalid Windows monster terminator')


def crosscheck(i, name, host, obj):
    pos = obj.base + i*ROW.size
    require(pos in obj.ptr and obj.string(pos)==name and name, f'Monster name mismatch at {i}')
    win = ROW.unpack_from(obj.data, pos)
    # The extension field is sizeof(struct ...), or sizeof(long), and
    # therefore platform-dependent. Never substitute the host byte count.
    require(len(host)==len(win) and win[:33]==host[:33] and win[34:-1]==host[34:-1]
            and (win[33]==host[33] or (win[33],host[33]) in {(4,8),(3360,4992),(296,304)})
            and (win[-1]==host[-1] or (win[-1],host[-1])==(0,8)),
            f'Native and Windows monster fields disagree at slot {i} {name!r}')
    return win


def identities(include):
    text = (include/'pm.h').read_text('latin1')
    names = {}
    for name,i in re.findall(r'^#define\s+(PM_\w+)\s+(\d+)\b',text,re.M):
        require(int(i) not in names, f'Duplicate monster ID {i}')
        names[int(i)] = name
    n = int(re.search(r'^#define\s+NUMMONS\s+(\d+)',text,re.M)[1])
    require(set(names)==set(range(n)), 'Missing monster ID')
    return names


def runtime_fields(native):
    """Find potential writes through named species pointers in u_init.c.

    This is a conservative source hint, not a model of any particular run.
    The preprocessor removes inactive code and resolves the same PM_ macros
    checked against the COFF tables. Direct assignments, compound assignments
    and writes through an alias of a monster's attack array are recognized.
    Other files, general-purpose pointer arithmetic and runtime branch
    conditions are outside this scan.
    """
    src=native/'src/u_init.c'
    if not src.is_file():
        return {}
    code=subprocess.check_output(['gcc','-w','-E','-P','-I',str(native/'include'),str(src)])
    text=code.decode('latin1')
    text=re.sub(r'"(?:[^"\\]|\\.)*"', '""', text)
    ptrs={}
    for ptr,slot in re.findall(r'struct\s+permonst\s*\*\s*(\w+)\s*=\s*&mons\[(\d+)\];',text):
        require(ptrs.setdefault(ptr,int(slot))==int(slot),f'Ambiguous monster pointer {ptr}')
    writes=defaultdict(set)
    alias={}
    # Match in source order. A new attack pointer assignment replaces the
    # previous binding even when the target is an unknown monster.
    pattern=re.compile(
        r'\b(\w+)\s*=\s*&\s*(\w+)\s*->\s*mattk\s*\['
        r'|\b(\w+)\s*->\s*(\w+)\s*(?:\[[^\]]*\](?:\.\w+)?)?\s*[-+*/&|^]?=(?!=)'
        r'|\bmons\[(\d+)\]\.(\w+)\s*(?:\[[^\]]*\](?:\.\w+)?)?\s*[-+*/&|^]?=(?!=)')
    for m in pattern.finditer(text):
        ap,target,ptr,field,slot,member=m.groups()
        if ap:
            alias[ap]=ptrs.get(target)
        elif slot is not None:
            writes[int(slot)].add(member)
        elif ptr in ptrs:
            writes[ptrs[ptr]].add(field)
        elif alias.get(ptr) is not None and field in {'aatyp','adtyp','damn','damd'}:
            writes[alias[ptr]].add('mattk')
    return {i:sorted(fields) for i,fields in writes.items()}


def load(native, windowsroot, catalog):
    """Yield one record per source slot in Windows order. No sorting by name."""
    native, windowsroot, catalog = map(Path,(native, windowsroot, catalog))
    obj = Coff(windowsroot/'build/monst.o')
    pms = identities(windowsroot/'include')
    validate_layout(obj,len(pms))
    defs,glyphs,colors,groups,at,ad,sizes,sounds = definitions(native/'include')
    writes=runtime_fields(native)
    require(writes.keys()<=pms.keys(),'Initializer references an unknown monster slot')
    freq = defs['G_FREQ']
    seen = set()
    with tempfile.TemporaryDirectory(prefix='slex-monsters-') as folder, catalog.open(encoding='utf8',newline='') as stream:
        host = host_rows(native,Path(folder))
        source = provenance(native,Path(folder))
        rows = (r for r in csv.DictReader(stream,delimiter='\t') if r['kind']=='monster')
        for i,pm in sorted(pms.items()):
            item = next(host,None)
            row = next(rows,None)
            require(item is not None and row is not None, f'Missing monster row {i}')
            name,h = item
            w = crosscheck(i,name,h,obj)
            source_name,info = next(source,(None,None))
            require(source_name==name, f'Source name mismatch for monster {i}')
            label=name.decode('cp1252','replace')
            cls,level,speed,ac,mr,align,geno=w[:7]
            require(defs[info['source_family']]==cls, f'Source family mismatch for {pm}')
            weight,nutrition,extension,noise,size,resist,convey=w[31:38]
            raw_flags = w[38:48]
            family = row['family']
            require(int(row['slot'])==i and row['name']==label and defs['S_'+family.upper()]==cls and
                    tuple(int(row[x]) for x in ['color','size_or_material','level','speed'])==(h[-1],size,level,speed),
                    f'Catalog mismatch at monster {i} {label!r}')
            require(pm in ('PM_'+token(name),'PM_HUMAN_'+token(name)),f'Check {pm} at slot {i}')
            key = digest(['monster',family,label])
            require(key==row['key'] and key not in seen,f'Duplicate or incorrect monster key at {i} {label!r}')
            seen.add(key)
            attacks = []
            slots = []
            for slot in range(ATTACKS):
                a,b,n,d=w[7+slot*4:11+slot*4]
                if a or b or n or d:
                    attacks.append([at[a],ad[b],n,d])
                    slots.append(slot+1)
            flags = []
            for bank,value in enumerate(raw_flags,1):
                flags.extend(unpack_mask(value,f'M{bank}',groups))
            yield dict(slot=i,name=label,family=family,key=key,pm=pm,class_id=cls,
                       symbol=glyphs[cls],size=size,size_name=sizes[size],color=w[-1],
                       color_name=colors[w[-1]],host_color=h[-1],level=level,speed=speed,
                       ac=ac,mr=mr,align=align,weight=weight,nutrition=nutrition,
                       extension=extension,sound=sounds[noise],raw_sound=noise,
                       flags=flags,raw_flags=list(raw_flags),
                       resists=unpack_mask(resist,'MR',groups),raw_resists=resist,
                       conveys=unpack_mask(convey,'MR',groups),raw_conveys=convey,
                       generation=unpack_mask(geno & ~freq,'G',groups),raw_generation=geno,
                       frequency=geno & freq,attacks=attacks,attack_slots=slots,
                       signature=row['signature'],traits_hash=digest([family,label,w[1:]]),
                       tile=int(row['tile']),status=row['status'],runtime_fields=writes.get(i,[]),**info)
        require(next(host,None) is None and next(rows,None) is None,'Unexpected extra monster row')
        require(next(source,(None,None))[0]==b'' and next(source,None) is None,
                'Missing or misplaced source sentinel')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('native',type=Path)
    cli.add_argument('windowsroot',type=Path)
    cli.add_argument('catalog',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    with args.output.open('w',encoding='ascii') as stream:
        for row in load(args.native,args.windowsroot,args.catalog):
            stream.write(json.dumps(row,separators=(',',':'))+'\n')
    print('PASS',row['slot']+1,'compiled monster definitions, host and Windows')
