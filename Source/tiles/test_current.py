"""Validate the Workshop from any source revision. Run with python3 test_current.py Workshop."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from atlas import digest, duplicates, unique_pairs
from items import size
from pigment import color_words
from registry import Registry, sha


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pixels(art, tile, where):
    require(type(tile) is int and 0 <= tile < len(art), f'{where} has invalid tile {tile!r}')
    return art[tile][1]


def design(art, info, where, named=(), allow_missing=False):
    p = pixels(art, info['tile'], where)
    if not p:
        require(allow_missing or info.get('review'), f'{where} has an unexplained missing design')
        return p
    require(len(set(p)) > 1 and info['form'], f'{where} is blank or missing its shape')
    require(info['extent'] == list(size(p)), f'{where} has incorrect dimensions')
    require(info['inks'] and all(c in p and c != 'M' for c in info['inks']),
            f'{where} lists absent pigments')
    for c in named:
        require(p.count(c) >= 2, f'{where} is missing named color {c}')
    return p


def negative_checks():
    # Reject a stale numeric reference and a named color missing from the image.
    # These probes operate on local data only and also run under python -O.
    art = [['ASCII',''], ['sample', 'M'*252 + 'QQDD']]
    info = dict(tile=1, extent=[4,1,4], form='sample', inks='QD')
    design(art, info, 'positive control', 'QD')
    for bad, hues in [(dict(info, tile=-1), ''), (dict(info, tile=len(art)), ''),
                      (info, 'QE'), (dict(info, extent=[4,1,3]), '')]:
        try:
            design(art, bad, 'negative control', hues)
        except ValueError:
            continue
        raise AssertionError('Invalid sprite metadata was accepted')


def exported(path):
    # These host tables are copied into the Workshop at the end of a build.
    # Quotes are literal characters in this export, not CSV quoting.
    with path.open(encoding='cp1252', errors='replace') as stream:
        for line in stream:
            if line.strip():
                yield line.rstrip('\n').split('\t')


def validate(root):
    def load(name):
        return json.loads((root/(name+'.json')).read_text(encoding='utf8'), object_pairs_hook=unique_pairs)

    art, items, relics, summary, rooms = map(load, ('art','items','artifacts','summary','rooms'))
    require(art and art[0] == ['ASCII',''], 'Missing ASCII sentinel')
    for i, (name, p) in enumerate(art[1:], 1):
        # A solid color is valid for legacy terrain such as air.
        require(isinstance(name,str) and re.fullmatch('[A-Z]{256}',p), f'Malformed artwork at tile {i}')
    require(len(art)-1 == summary['sprites'] and len({p for _,p in art[1:]}) == summary['distinct'],
            'Artwork totals disagree with the summary')
    dup = load('duplicates')
    require(duplicates(art) == dup, 'Inconsistent duplicate groups')
    require({k:len(v) for k,v in dup.items()} == summary['duplicate_groups'], 'Duplicate totals disagree')
    reg = Registry(root) if (root/'registry.json.gz').exists() else None
    if reg:
        require(len(reg.data['images']) == load('preservation')['stored_images'], 'Registry count mismatch')
    edits = load('decisions') if (root/'decisions.json').exists() else None
    snapshot = reg.prior if reg else load('snapshot')
    changes = load('changes')
    require({k:len(v) for k,v in changes.items()} == summary['changes'], 'Change totals disagree')
    for key, data in changes['new']:
        require(snapshot.get(key) == data, f'Stale insertion report for {key}')
    for key, before in changes['retired']:
        require(key not in snapshot, f'Retired key {key} is still present')
    for key, before, after in changes['changed']:
        require(snapshot.get(key) == after and before[0] != after[0], f'Stale change report for {key}')
    for key, before, after in changes['moved']:
        require(snapshot[key][1] == after and before != after, f'Stale move report for {key}')

    def locked(kind, family, label, other, p, where):
        if reg and p:
            old = reg.frozen(kind, family, label, other)
            require(old and old['pixels'] == p, f'{where} disagrees with the sprite registry')

    stats = defaultdict(Counter)
    slots = Counter()
    objects = []
    groups = {}
    members = defaultdict(list)
    overrides = set()
    counts = Counter()
    entities = exported(root/'entities.tsv') if (root/'entities.tsv').exists() else None
    with (root/'catalog.tsv').open(encoding='utf8', newline='') as stream:
        for r in csv.DictReader(stream, delimiter='\t'):
            kind, i, t = r['kind'], int(r['slot']), int(r['tile'])
            state, key, sig = r['status'], r['key'], r['signature']
            f, name, desc = r['family'], r['name'], r['appearance']
            label = desc or name
            where = f'{kind} {i} ({label})'
            channel = 'map' if kind in ('dungeon','trap','effect') else kind
            require(i == slots[channel], f'{where} has an unexpected slot')
            slots[channel] += 1
            stats[kind][state] += 1
            p = pixels(art,t,where)
            require(bool(p) == (state not in ('Changed','Missing','Ambiguous','Blocked')),
                    f'{where} has inconsistent visibility and status')
            require(key == digest([kind,f,label]), f'{where} has an obsolete appearance key')
            fields = [kind,f,name,desc] + [r[k] for k in ('size_or_material','color','level','speed')]
            if entities and channel != 'map':
                raw = next(entities,None)
                require(raw and raw[:4] == [kind,str(i),name,desc] and raw[5:] == fields[4:],
                        f'{where} disagrees with the compiled object or monster table')
            members[key].append((i,digest(fields)))
            group = (sig,state,t,int(r['sharing']),label)
            require(groups.setdefault(key,group) == group, f'{where} disagrees with a shared appearance')
            if state in ('Reviewed','Blocked'):
                overrides.add(key)
                if edits is not None:
                    require(edits.get(key) == dict(signature=sig,pixels=p or None), f'{where} has stale edits')
            if reg and (p or state == 'Blocked'):
                require(reg.appearance(key,sig) == (state,p), f'{where} differs from its registered appearance')
            if reg and state == 'Changed':
                require(reg.data['pending'].get(key) == sig, f'{where} has no pending review')
            if kind != 'object':
                continue
            objects.append((f,name,label,t))
            item = items[str(i)]
            m, alt = item['visible'], item['known']
            require((m['tile'],m['label']) == (t,label), f'{where} is mapped to the wrong appearance')
            # Hand-painted replacements can intentionally override all name-derived colors.
            named = color_words(f,label) if state == 'Item' else ()
            design(art,m,where,named,allow_missing=state != 'Item')
            counts['colors'] += bool(named)
            if state != 'Item':
                require(alt is None and m['basis'] == state, f'{where} retained a hidden alternate')
                continue
            locked('visible',f,label,'',p,where)
            if alt is not None:
                require(name and desc and name != desc and alt['tile'] != t, f'{where} has an invalid alternate')
                hues = alt['inks'] if alt['basis'] == 'label' else ()
                q = design(art,alt,where+' identified',hues)
                locked('known',f,name,label,q,where+' identified')
                counts['known'] += bool(q)
                counts['colors'] += bool(q and hues)
    if entities:
        require(next(entities,None) is None, 'The catalog omits compiled entities')
    require(sum(slots.values()) == summary['slots'] and stats == summary['summary'], 'Catalog totals disagree')
    require(len(objects) == len(items) == slots['object'], 'Item index does not match the catalog')
    require(len(groups) == len(snapshot) == summary['keys'], 'Appearance counts disagree')
    require(counts['known'] == summary['items']['known_alternates'], 'Alternate count mismatch')
    require(len({(f,label) for f,n,label,t in objects}) == summary['items']['visible_keys'],
            'Item appearance count mismatch')
    if edits is not None:
        require(overrides == set(edits), 'Unexpected or missing Workshop decisions')
    for k, group in groups.items():
        sig,state,t,share,label = group
        ids, hashes = zip(*members[k])
        require(len(ids) == share and digest(sorted(hashes)) == sig, f'Invalid signature or sharing for {label}')
        require(snapshot.get(k) == [sig,sorted(ids),label], f'Snapshot mismatch for {label}')

    require(relics and all(relics[0][k] == 0 for k in ('tile','slot','id')), 'Missing artifact sentinel')
    if (root/'artifacts.tsv').exists():
        expected = [[str(a['id']),str(a['slot']),a['label']] for a in relics]
        require(list(exported(root/'artifacts.tsv')) == expected, 'Compiled artifact table mismatch')
    for i,a in enumerate(relics[1:],1):
        label, slot = a['label'], a['slot']
        where = f'artifact {i} ({label})'
        require(a['id'] == i and type(slot) is int, f'{where} has a stale identifier')
        hues = color_words('artifact', label)
        p = design(art,a,where,hues)
        if not p:
            continue  # An unresolved base can deliberately be outside the current object table.
        require(0 < slot < len(objects) and objects[slot][3], f'{where} has an unavailable base')
        require(a['explicit'] == bool(hues), f'{where} has an incorrect explicit-color flag')
        f,name,appearance,_ = objects[slot]
        locked('artifact',f,label,name or appearance,p,where)
        counts['colors'] += bool(hues)
        counts['artifacts'] += 1
    require(counts['artifacts'] == summary['artifacts'], 'Artifact count mismatch')
    room_ids = set()
    for name, room in rooms.items():
        i = room['id']
        require(type(i) is int and i >= 0 and i not in room_ids, f'Invalid room ID for {name}')
        room_ids.add(i)
        require(len(room['tiles']) == (0 if room['silent'] else 2), f'Wrong room layers for {name}')
        designs = [pixels(art,t,name) for t in room['tiles']]
        require(all(designs), f'Empty room design for {name}')
        if reg:
            require(reg.data['rooms'].get(name) == list(map(sha,designs)), f'Room registry mismatch for {name}')

    print(f"PASS {summary['sprites']} sprites, {summary['slots']} catalog rows, {len(objects)} objects, "
          f"{counts['known']} alternates, {counts['artifacts']} artifacts, {len(rooms)} rooms.")
    print(f"PASS {counts['colors']} explicit color checks, {len(overrides)} Workshop decisions, "
          f"{sum(not t for f,n,l,t in objects)} ASCII objects, {len(relics)-1-counts['artifacts']} unavailable artifacts.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workshop',type=Path)
    args = parser.parse_args()
    negative_checks()
    validate(args.workshop)
