"""Real Workshop update and registry tests.

Run with two prepared source trees. The second fixture inserts entries before
the slow ant and forked wand. Each must have generated headers and build/*.tsv.
The input trees are read-only throughout this test.
"""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
WAND = ('object','wand','forked')
ANT = ('monster','ant','slow ant')
GRAY = ('object','gem','gray')
CUSTOM = ''.join('D' if x+y == 15 else 'B' if x == y and x%3 else 'M'
                 for y in range(16) for x in range(16))


def load(folder, name):
    return json.loads((folder/(name+'.json')).read_text(encoding='utf8'))


def selected(folder):
    out = {k:[] for k in (WAND,ANT,GRAY)}
    with (folder/'catalog.tsv').open(newline='',encoding='utf8') as stream:
        for row in csv.DictReader(stream, delimiter='\t'):
            key = (row['kind'],row['family'],row['appearance'] or row['name'])
            if key in out:
                out[key].append(row)
    assert len(out[WAND]) == len(out[ANT]) == 1 and len(out[GRAY]) > 1
    return out


def run(folder, root, prior, edits=None, stale=False):
    folder.mkdir()
    dst = folder/'Workshop'
    env = dict(os.environ, SLEX_PRIOR=str(prior), PYTHONDONTWRITEBYTECODE='1')
    env.pop('SLEX_EDITS',None)
    if edits is not None:
        incoming = folder/'input.json'
        incoming.write_text(json.dumps(edits),encoding='utf8')
        env['SLEX_EDITS'] = str(incoming)
    command = [sys.executable,str(HERE/'atlas.py'),str(root),str(root/'build/entities.tsv'),str(dst)]
    result = subprocess.run(command,env=env,cwd=folder,capture_output=True,text=True)
    if stale:
        assert result.returncode and 'Stale decision' in result.stderr, result.stderr
        assert not (dst/'registry.json.gz').exists()
        print('PASS stale Workshop import rejected',flush=True)
        return
    if result.returncode:
        raise RuntimeError(result.stderr)
    print('Built',folder.name,flush=True)
    return dst


def add_stone(src, root):
    # Append a gray stone without disturbing any existing artifact base IDs.
    for folder, names in [('include','onames.h pm.h monsym.h objclass.h mkroom.h rm.h'),
                          ('win/share','monsters.txt other.txt objects.txt'),
                          ('build','entities.tsv artifacts.tsv')]:
        (root/folder).mkdir(parents=True)
        for name in names.split():
            shutil.copyfile(src/folder/name,root/folder/name)
    header = root/'include/onames.h'
    raw = header.read_bytes()
    pattern = rb'(?m)^#define\s+NUM_OBJECTS\s+(\d+)\b'
    match = re.search(pattern,raw)
    n = int(match[1])
    header.write_bytes(raw[:match.start(1)] + str(n+1).encode() + raw[match.end(1):])
    path = root/'build/entities.tsv'
    rows = path.read_bytes().splitlines()
    entry = next(line.split(b'\t') for line in rows if b'\tluckstone\tgray\t' in line)
    entry[1:3] = [str(n).encode(),b'cobalt test stone']
    rows.append(b'\t'.join(entry))
    path.write_bytes(b'\n'.join(rows)+b'\n')


def main(args, tmp):
    first = selected(args.prior)
    wand, ant, stone = [first[k][0] for k in (WAND,ANT,GRAY)]
    edits = {r['key']:dict(signature=r['signature'],pixels=p) for r,p in ((wand,CUSTOM),(ant,None))}
    prior_art = load(args.prior,'art')
    prior_gray = prior_art[int(stone['tile'])][1]
    prior_items = load(args.prior,'items')
    def known(rows, art, items):
        return {r['name']:art[m['tile']][1] for r in rows if (m:=items[r['slot']]['known']) and m['tile']}
    hidden = known(first[GRAY],prior_art,prior_items)
    assert hidden
    def retained(folder, expanded=False):
        data = selected(folder)
        w,a = data[WAND][0], data[ANT][0]
        art = load(folder,'art')
        items = load(folder,'items')
        assert w['status']=='Reviewed' and art[int(w['tile'])][1]==CUSTOM
        assert items[w['slot']]['visible']['tile']==int(w['tile']) and items[w['slot']]['known'] is None
        assert a['status']=='Blocked' and int(a['tile'])==0
        assert load(folder,'decisions')==edits
        stones = data[GRAY]
        assert len(stones)==len(first[GRAY])+int(expanded)
        assert all(r['status']=='Item' and art[int(r['tile'])][1]==prior_gray for r in stones)
        current = known(stones,art,items)
        assert hidden.items() <= current.items()
        if expanded:
            assert current['cobalt test stone'] != prior_gray
        return w['slot'],a['slot']
    base = run(tmp/'current',args.current,args.prior,edits)
    old = retained(base)
    shifted = run(tmp/'shifted',args.shifted,base)
    moved = retained(shifted)
    assert all(i!=j for i,j in zip(old,moved)), 'Expected both test slots to move'
    reload = run(tmp/'reload',args.shifted,shifted)
    assert retained(reload)==moved
    assert load(shifted,'art')==load(reload,'art')
    print('PASS custom item and blocked monster survived renumbering and registry reload',flush=True)
    extra = tmp/'extra'
    add_stone(args.shifted,extra)
    stale = {stone['key']:dict(signature=stone['signature'],pixels=None)}
    run(tmp/'stale',extra,reload,stale,stale=True)
    expanded = run(tmp/'expanded',extra,reload)
    assert retained(expanded,True)==moved
    assert any(e[0]=='Shared appearance membership changed' and e[-1]==stone['key']
               for e in load(expanded,'preservation')['events'])
    print('PASS expanded gray appearance, old identified designs and new alternate',flush=True)
    subprocess.run([sys.executable,str(HERE/'test_current.py'),str(expanded)],check=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current', type=lambda p: Path(p).resolve())
    parser.add_argument('shifted', type=lambda p: Path(p).resolve())
    parser.add_argument('--prior', type=lambda p: Path(p).resolve(), default=HERE.parent/'Audit')
    with TemporaryDirectory(prefix='slex-retention-') as folder:
        main(parser.parse_args(),Path(folder))
