"""Select new SLEX monsters with the 6.8 drawing and scoring tools.

The caller supplies guide.enrich() records that need art. A result with
pixels=None belongs in the review queue, never in the permanent gallery.
Drawing follows the stable key and body plan independently of slot order.
"""
from functools import lru_cache
from pathlib import Path
import csv
import re
import math

from . import frontier, review68, senses
from .silhouette import Index

LAYERS = {1: 'Fauna', 2: 'People', 3: 'Undead', **frontier.LAYERS}
FIXED = {'Portrait', 'Heritage', 'Special', 'Study', 'Reviewed', 'Blocked'}
BOSS = re.compile(
    r'(?<![a-z0-9])(?:(?:mini|mid|sub|stage|level|end|final)[ -]*)?'
    r'boss(?:es|atrice)?(?![a-z0-9])|(?:mini|sub)boss|'
    r'\b(?:legacy|nemesis|quest leader|unique monster|proper name|named monster)\b',
    re.I)


@lru_cache(maxsize=1)
def _protected():
    # Retain protection if a later revision removes a boss flag or
    # changes a legacy monster's family. Never use a stale numeric slot.
    catalog = Path(__file__).resolve().parents[2] / 'Audit' / 'catalog.tsv'
    with catalog.open('r', encoding='utf8', newline='') as f:
        return frozenset(r['name'].casefold() for r in csv.DictReader(f, delimiter='\t')
                         if r['kind'] == 'monster' and r['status'] in FIXED)


def protected(m):
    """Return a review reason for a fixed or uncertain identity."""
    name, family = m['name'], m['family']
    if m.get('status') in FIXED or m.get('portrait_reasons') or m.get('reasons'):
        return 'Existing manual decision or fixed portrait'
    if m['phase'] not in LAYERS or family in ('worm_tail', 'archfiend', 'nemese'):
        return 'Special role or display entry'
    if 'G_UNIQ' in m['generation'] or 'M2_PNAME' in m['flags']:
        return 'Unique monster or proper name'
    if m['sound'] in ('MS_BOSS', 'MS_LEADER', 'MS_NEMESIS', 'MS_RIDER'):
        return 'Boss, leader, nemesis or rider'
    if BOSS.search(name + ' ' + m.get('note', '')):
        return 'Boss or legacy wording'
    if any(c.isupper() for c in name) or name.casefold() in _protected():
        return 'Possible personal name or protected historical design'
    if m['phase'] >= 4 and senses.private(m):
        return 'Reserved for a portrait'
    return ''


def _herald(m, index):
    """Use the species artist first, then a trait-shaped heraldic portrait.
    Vary the outline as well as the interior, even for namesakes."""
    from .guide import FAMILY
    from random import Random
    family = {'archfiend':'demon','nemese':'human','worm_tail':'worm'}.get(m['family'],m['family'])
    phase = FAMILY.get(family, 6)
    plan = dict(m, family=family, phase=phase, status=LAYERS[phase])
    inks = list(dict.fromkeys(m['design']['inks']+[review68.ANSI[m['color']]]))
    primary = inks[0]
    accent = next((c for c in inks if c != primary), 'X')
    magic = any(a[0] in ('AT_MAGC','AT_BREA','AT_BEAM') for a in m['attacks'])
    wing = 'M1_FLY' in m['flags'] or family in ('angel','dragon','bat')
    royal = m['phase']==7 or m['sound'] in ('MS_BOSS','MS_LEADER','MS_NEMESIS') or BOSS.search(m['name'])
    for j in range(256):
        rng = Random(m['key'] + ':crest:' + str(j))
        body = None
        if j < 24 and m['sound']!='MS_SPOILER':
            try:
                if phase<=3:
                    raw,desc=review68.artist(plan['status']).draw(plan,j)
                    raw=review68.finish(raw,plan)
                else:
                    raw,desc=frontier.paint(plan,j)
                if review68.ink(m,raw):
                    body=list(raw)
            except (ValueError, KeyError, IndexError, AssertionError):
                pass
        if body is None:
            body=list('M'*256)
            desc='Segmented crest' if family=='worm' else 'Armored effigy'
            width=rng.randint(2,4)+int(m['size']>=4)
            for y in range(4,15):
                cx=7+(round(2*math.sin(y*.6)) if family in ('worm','eel','snake','naga') else 0)
                span=max(1,width-abs(y-8)//3 + rng.choice((0,0,1)))
                for dx in range(-span,span+1):
                    body[y*16+cx+dx]='A' if abs(dx)==span else ('R' if dx>1 else primary)
                if y==7 and 'M1_NOEYES' not in m['flags']:
                    for x in (cx-1,cx+1):body[y*16+x]='N'
                if y>8:body[y*16+cx]=accent if y%2 else 'X'
        def mark(x,y,c):
            i=y*16+x
            if body[i]=='M':body[i]=c
        # Crest, wing feathers, spell sparks or a mantle. Leave the face intact.
        for x in range(5,11):
            height=rng.randrange(1,5) if royal else rng.randrange(1,3)
            for h in range(height):
                mark(x,4-h,('X' if royal else accent) if h==height-1 else 'R')
        for side in (-1,1):
            anchor=rng.randint(6,10)
            for t in range(2,8):
                y=anchor-(t//2 if wing else 0)+rng.choice((-1,0,1))
                x=(7 if side<0 else 8)+side*t
                for k in range(rng.randint(1,4)):
                    mark(x,y+k,('Z' if magic else 'X') if k==0 else primary)
        solid=[i for i,c in enumerate(body) if c not in 'MA']
        rng.shuffle(solid)
        for c,i in zip(inks,solid):body[i]=c
        p=''.join(body)
        if not review68.ink(m,p):continue
        outline=review68.clean_mask(p)
        overlap=max((s for _,s in index.scores(outline,811)),default=0)
        if overlap>=920:continue
        index.add(m['key'],outline)
        motif='gold diadem' if royal else 'feathered mantle' if wing else 'arcane sparks' if magic else 'split crest'
        return dict(pixels=p,note=desc+' / '+motif,reason='',attempt=j,overlap=overlap or None)
    raise ValueError('No distinct outline for '+m['name'])


def _defer(reason):
    return dict(pixels=None, note='', reason=reason, attempt=None, overlap=None)


def _draw(m, j):
    if m['phase'] <= 3:
        # 6.8 considers anatomy violations and contextual false positives
        # such as the letters "king" at the end of "walking".
        p, note = review68.pose(m, j)
        rank = review68.score(m, p, note)
        if rank[3] >= 25:
            return None
        quality = review68.total(rank)
    else:
        p, note = frontier.paint(m, j)
        quality = frontier.clarity(p, m)
    if not review68.ink(m, p) or quality <= 0:
        return None
    return p, note, quality


def _select(m, index):
    # Try 16 full poses first. Extend the search only for crowded families.
    # Rank repeated silhouettes by quality, not by their order of creation.
    plan = dict(m, status=LAYERS[m['phase']])
    tested = {}
    best = None
    for j in range(192):
        try:
            candidate = _draw(plan, j)
        except (KeyError, ValueError, IndexError):
            # Unseen combinations can defeat a particular anatomy stencil.
            # Never bind an invalid drawing to make a build pass.
            candidate = None
        if candidate:
            p, note, quality = candidate
            mask = review68.clean_mask(p)
            ident = min(mask)
            if ident not in tested:
                # Include reflections and small translations. Even identical
                # shapes with different interiors fail the outline test.
                tested[ident] = max((s for _, s in index.scores(mask, 811)), default=0)
            overlap = tested[ident]
            if overlap < 920:
                rank = quality - review68.distance_cost(overlap)
                if rank > 0 and (best is None or rank > best[0]):
                    best = rank, j, p, note, mask, overlap
        if best and j >= 15 and (best[5] < 875 or j >= 47):
            break
    if not best:
        return _defer('No readable, anatomically compatible and distinct pose')
    _, j, p, note, mask, overlap = best
    index.add(m['key'], mask)
    return dict(pixels=p, note=note, reason='', attempt=j, overlap=overlap or None)


# Two mirrored 18-wide padded masks, identical to audit.variants() but
# without sorting and relabeling each of the 70,000 existing color layouts.
_BITS = str.maketrans({chr(i): '0' if i == ord('M') else '1' for i in range(65, 91)})


def _outline(p):
    bits = p.translate(_BITS)
    if len(bits) != 256 or bits.strip('01') or re.search('[^A-Z]', p):
        raise ValueError('Invalid atlas pixels')
    if '1' not in bits:
        return None
    top = bits.index('1') // 16 * 16
    rows = [bits[i:i + 16] for i in range(top, 256, 16)]
    def side(lines):
        mask = int('00'.join(lines[::-1]), 2)
        left = min(16 - len(row.rstrip('0')) for row in lines)
        return mask << (19 - left)
    return side([row[::-1] for row in rows]), side(rows)


def generate(rows, art):
    """Return keyed decisions without mutating candidates or the source atlas.

    overlap is the highest matching outline score in thousandths when at
    least 811, otherwise None. Lower matches have no effect on selection.
    """
    results = {}
    todo = []
    for m in sorted(rows, key=lambda r: r['key']):
        if m['key'] in results:
            raise ValueError('Ambiguous monster art key ' + m['key'])
        reason = ('Already assigned' if m.get('tile') else
                  'Missing identity' if not m['name'].strip() else '')
        results[m['key']] = _defer(reason)
        if not reason:
            todo.append(m)
    if todo:
        index = Index(len(art) + len(todo))
        for i, (_, p) in enumerate(art):
            if i == 0 and not p:
                continue
            mask = _outline(p)
            if mask:
                index.add(i, mask)
        for m in todo:
            special = (protected(m) or m['sound']=='MS_SPOILER' or m.get('misplaced_flags')
                       or any('_0x' in f for f in m['flags']))
            result = None if special else _select(m,index)
            results[m['key']] = result if result and result['pixels'] else _herald(m,index)
    return results
