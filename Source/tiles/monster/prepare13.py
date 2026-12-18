"""Bind only newly unassigned species, using compiled gameplay data."""
import csv, json, re, subprocess
from pathlib import Path

def assign(root, dest, rows, art, mapping, signatures, registry, key):
    from monster import auto13, facts, guide, traits
    windows = root.resolve()
    native = windows.parent/'native'
    species = [r for r in rows if r[0]=='monster']
    new = set()
    results = {}
    for r in species:
        k = key(r)
        tile, state, count = mapping[k]
        if state == 'Generated':
            # A reused generated tile also needs its original full trait hash.
            src = registry.parent/'arrival-art.json'
            if not results and src.is_file():
                results.update(json.loads(src.read_text('utf8')))
            if k not in results:raise ValueError('Missing provenance for '+r[2])
        if state in ('Blocked','Ambiguous','Changed','Missing') or not tile:
            new.add(k)
    results = {key(r):results[key(r)] for r in species if mapping[key(r)][1]=='Generated'}
    if new:
        # The same independent host and Windows records are used for the field guide.
        # Build the species module early, before compiling the new sprite tables.
        subprocess.run(['build/cc','-c','src/monst.c','-o','build/monst.o'],cwd=windows,check=True)
        staging = dest/'monster-input.tsv'
        with staging.open('w',encoding='utf8',newline='') as f:
            writer = csv.writer(f,delimiter='\t')
            writer.writerow('kind slot name appearance family key signature tile status sharing size_or_material color level speed'.split())
            for r in species:
                k=key(r)
                writer.writerow([*r[:5],k,signatures[k],*mapping[k],*r[5:]])
        plans = []
        kit, refs = traits.gear(native),guide.lore(native)
        for m in facts.load(native,windows,staging):
            if m['key'] not in new:continue
            guide.enrich(m,kit,refs,{},art)
            plans.append(m)
        if len(new)!=len(plans):raise ValueError('Incomplete new species metadata')
        draws=auto13.generate(plans,art)
        for m in plans:
            k=m['key']
            result=draws[k]
            pixels=result.pop('pixels')
            results[k]=dict(result,name=m['name'],family=m['family'],signature=m['signature'],
                            traits_hash=m['traits_hash'],phase=m['phase'])
            if pixels:
                if not re.fullmatch('[A-Z]{256}',pixels) or not auto13.review68.ink(m,pixels):
                    raise ValueError('Invalid generated plate for '+m['name'])
                mapping[k]=(len(art),'Generated',1)
                art.append([m['name'],pixels])
                results[k]['digest']=guide.code(pixels)
        staging.unlink()
    (dest/'arrival-art.json').write_text(json.dumps(results,ensure_ascii=True,sort_keys=True),'ascii')
    print('Automatic monster art:',sum(bool(v.get('digest')) for v in results.values()),
          'drawn,',sum(not v.get('digest') for v in results.values()),'for manual review.')
