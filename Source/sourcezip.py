"""Normalize a trusted upstream source archive, without running it during inspection."""
import hashlib, json, os, re, stat, sys, unicodedata, zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
BUNDLED=HERE/'SLASHEM-Extended-master.zip'
REQUIRED={'src/monst.c','src/objects.c','include/artilist.h','include/rm.h','include/config.h','sys/unix/GNUmakefile','sys/winnt/Makefile.gcc','win/tty/wintty.c','win/share/objects.txt','util/makedefs.c','dat/license'}
LIMIT=128*1024**2

def ensure(ok,reason):
    if not ok:raise ValueError(reason)

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def scan(path,dest=None):
    ensure(0<path.stat().st_size<=LIMIT,'Choose a source ZIP up to 128 MiB.')
    files={};seen=set();total=0
    with zipfile.ZipFile(path) as z:
        infos=z.infolist()
        ensure(len(infos)<=20000,'Too many entries in source ZIP')
        for t in infos:
            name=t.filename
            parts=name.rstrip('/').split('/')
            ensure(name==t.orig_filename and len(name)<440 and len(parts)<=40 and all(
                a not in ('','.','..') and len(a.encode())<=240 and not a.endswith((' ','.'))
                and not re.search(r'[\x00-\x1f\x7f\\:*?"<>|]',a)
                and not re.fullmatch('CON|AUX|NUL|PRN|COM[1-9]|LPT[1-9]',a.split('.')[0],re.I) for a in parts),
                'Unsafe or ambiguous ZIP path: '+repr(name[:90]))
            ensure(not t.flag_bits & 1 and stat.S_IFMT(t.external_attr>>16) in (0,stat.S_IFREG,stat.S_IFDIR),
                   'Links, device files and encrypted entries are not allowed')
            key=unicodedata.normalize('NFC',name.rstrip('/')).casefold()
            ensure(key not in seen,'Duplicate or case-colliding ZIP member: '+name)
            seen.add(key)
            if t.is_dir():continue
            total+=t.file_size
            ensure(total<=512*1024**2 and t.file_size<=96*1024**2,'Expanded source is too large')
            files[name]=t
        prefix='' if 'src/monst.c' in files else next((s[:-len('src/monst.c')] for s in files if s.endswith('/src/monst.c')),None)
        ensure(prefix is not None and all(f.startswith(prefix) for f in files),'Select a source archive with one game tree.')
        rel={f[len(prefix):]:t for f,t in files.items()}
        ensure(REQUIRED<=set(rel),'Missing SLEX files: '+', '.join(sorted(REQUIRED-set(rel))))
        ensure(not any(f.startswith('build/') or f in ('build','data') or '.git' in f.split('/') for f in rel),'Choose a clean source archive without build or .git folders.')
        entries={}
        for f,t in sorted(rel.items()):
            buf=z.read(t)
            ensure(len(buf)==t.file_size,'Truncated archive entry.')
            entries[f]=hashlib.sha256(buf).hexdigest()
            if dest:
                out=dest/f
                out.parent.mkdir(parents=True,exist_ok=True)
                with out.open('xb') as stream:stream.write(buf)
                if (t.external_attr>>16)&0o111:out.chmod(0o755)
        tree=hashlib.sha256(json.dumps(entries,sort_keys=True).encode()).hexdigest()
        rev=z.comment.decode('ascii','replace')
        return dict(sha256=digest(path),revision=rev if re.fullmatch('[0-9a-f]{40}',rev) else '',tree=tree,files=entries)

def delta(a,b):
    x,y=a['files'],b['files']
    return {'added':sorted(y.keys()-x.keys()),'removed':sorted(x.keys()-y.keys()),
            'modified':sorted(k for k in x.keys()&y.keys() if x[k]!=y[k])}

def tag(tree,baseline):
    return '' if tree==baseline else tree[:4].upper()

if __name__=='__main__':
    path=Path(sys.argv[1]);work=Path(sys.argv[2])
    ref=scan(BUNDLED)
    report=scan(path,work/'SLASHEM-Extended-master')
    (work/'upstream.json').write_text(json.dumps(report,sort_keys=True))
    (work/'storage-tag').write_text(tag(report['tree'],ref['tree']))
    print('Input tree',report['tree'],'files',len(report['files']))
