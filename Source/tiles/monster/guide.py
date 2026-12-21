"""Build the field guide and portable audit records beside a completed atlas.

python3 tiles/monster/guide.py STAGE
All paths are inputs under STAGE except the selected prior Audit directory.
"""
import argparse,base64,collections,gzip,hashlib,json,os,re,sys
from pathlib import Path
from collections import defaultdict,Counter
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from monster import audit,collection,facts,form,traits
from pigment import HEX,ANSI
from monster.audit import require

def dump(x):return json.dumps(x,ensure_ascii=True,separators=(',',':'))
def load(p):return json.loads(p.read_text('utf8'))
def writegz(file,lines):
    with file.open('wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=5) as fh:
        for line in lines:fh.write((dump(line)+'\n').encode('ascii'))
def code(x):return hashlib.sha256(dump(x).encode('ascii')).hexdigest()[:24]

PHASES={
 1:'Animals and insects',2:'People and professions',3:'Undead and demons',
 4:'Dragons and mythical beasts',5:'Constructs and elements',6:'SLEX oddities',
 7:'Uniques and special roles',8:'Special display entries'}
FAMILIES={
 1:'ant bat dog eel feline flyfish lizard quadruped rodent snake spider worm xan',
 2:'giant gnome humanoid human kobold kop ogre orc quantmech troll',
 3:'ghost lich mummy wraith vampire zombie demon imp',
 4:'angel centaur cockatrice dragon gremlin jabberwock leprechaun naga nymph umber unicorn xorn yeti zouthern',
 5:'blob elemental fungus golem jelly light piercer pudding vortex',
 6:'bad_coins bad_food eye grue mimic rubmonst rustmonst trapper trove turret wallmonst',
 7:'archfiend nemese',8:'worm_tail'}
FAMILY={q:p for p,s in FAMILIES.items() for q in s.split()}
# A few instructive pairs share an outline idea or have closely related names.
PAIRS=[
 ('mage','bard'),('ice lich','fire lich'),('death knight','black knight'),
 ('Kop','Undead Kop'),('old mummy','dog mummy'),('banshee','specter'),
 ('ghost bat','crypt bat'),('sea ogre','two-headed ogre'),('armorc','skeleton orc'),
 ('cook','blacksmith'),('new zombie','ant zombie'),('redcap','scamp'),
 ('woolly mammoth','mammoth'),('ice hound','fire hound'),('scarab','ladybug'),
 ('seahorse','sea horse'),('bookworm','glowworm'),('werewolf','wild wolf'),
 ('hawk','eagle'),('tarantula','werespider'),('alligator','snapping turtle'),('asp','viper'),
 ('tiny lich','real tiny lich'),('evasive fox','xof'),('worker ant','giant worker ant'),
 ('fire ant worker','metal fire ant'),('two-headed snake','three-headed snake'),
 ('baby golden dragon','adult golden dragon'),('perfume dispenser','almost empty perfume dispenser'),
 ('clockwork dood','clockwork soldier'),('round tuit','angular tuit'),('vipertex','viportex'),
 ('winged soldier ant','real soldier ant'),('boot goblin','goblin smith'),
 ('zebra spider','frostbite spider'),('fluffy cat','lazy cat'),('trainant','techant'),
 ('camera eye','cubic eye'),('minighost','glib hand'),('human thief','dualwield human')]
# A few interpretations intentionally go beyond generic family inference.
CURATED={
 'xof':'Backward fox','gakcoin':'Sling coin','plof anje':'Kicking spider','plunking embarked':'Skimming carapace',
 'principal bongo':'Drum spider','misinstruction reenlarged':'Plated ant lord','trainant':'Locomotive ant',
 'flying toaster':'Winged toaster','imipig':'Mirror pig','Pondrewanon':'Cloaked thief','sqaaker':'Throat-pouch amphibian',
 'fishel blubber':'Paddling spider','kniver':'Hooded knife fighter','mohat':'Long-eared bat',
 'round tuit':'Round bat mimic','angular tuit':'Angular bat mimic','viportex':'Coiled maw',
 'vipertex':'Viper funnel','snipehaha':'Long-billed fish','tiny lich':'Frost lich','real tiny lich':'Book lich',
 'firework cart':'Rocket cart','clockwork dood':'Spring walker','clockwork soldier':'Helmeted automaton',
 'newt zombie':'Undead newt','rat zombie':'Undead rat','glib hand':'Spectral hand',
 'cardboard golem':'Folded box golem','kop pie':'Pie officer',
 'truffe chocolate wisp':'Chocolate wisp','gibbermimic':'Mimic','swallowall':'Toothed wall',
 'monitor glitch':'Cracked monitor','scramble glyph':'Glyph fragments','techant':'Clock ant',
 'acid tschelli':'Acid jelly','fog dog':'Mist hound','lich lichen':'Lichen lich',
 'almost empty perfume dispenser':'Low reservoir','perfume dispenser':'Perfume pump','fungobot':'Mushroom robot',
 'radio plant':'Radio plant','pinball newt':'Spring newt','boot goblin':'Marching goblin','goblin smith':'Hammer smith'}
# Only the 48 exact alternate sound records in the reviewed 2.99 roster.
SOUND299=json.loads((HERE/'tag299.json').read_text('ascii'))
def sound_only(m):
    approved=SOUND299.get(m['key'])
    return bool(approved and approved[0]==m['traits_hash'])

def cues(m):
    return set(m['flags'])
def phase(m):
    f=m['family']
    if f=='worm_tail':return 8
    if 'G_UNIQ' in m['generation'] or m['sound'] in ('MS_LEADER','MS_RIDER','MS_NEMESIS') or f in ('archfiend','nemese'):return 7
    if m['sound']=='MS_SHOE' or 'M5_RANDOMIZED' in m['flags']:return 6
    if f=='golem' or 'clockwork ' in m['name'].lower() or m['name']=='firework cart':return 5
    if 'M2_UNDEAD' in m['flags'] or 'M2_DEMON' in m['flags']:return 3
    return FAMILY.get(f,6)

def glossary(native):
    out={}
    for name in ('monattk','monflag'):
        src=(native/'include'/(name+'.h')).read_text('cp1252',errors='replace')
        for k,t in re.findall(r'^#\s*define\s+((?:A[DT]|MS|MR2?|M[1-9]0?|G)_\w+)[^\n]*?/\*([^\n]*?)\*/',src,re.M):
            out.setdefault(k,' '.join(t.split()))
    return out

def lore(native):
    # Exact encyclopedia index only. No wildcard guessing across unrelated entries.
    out={}
    p=native/'dat/data.base'
    if p.exists():
        for n,line in enumerate(p.read_text('cp1252',errors='replace').splitlines(),1):
            if line and line[0] not in '# \t~' and not re.search('[*?]',line):
                out.setdefault(line.strip().casefold(),n)
    return out

def enrich(m,kit,refs,drawings,art,plates=None):
    # Check the frozen source against its artist archive and the finished
    # drawing against both its source and the game's final pixel digest.
    t=m['tile']
    original=art[t][1]
    if plates and t:
        master,trail=plates
        from registry import sha
        bound=master.appearance(m['key'],m['signature'])
        require(bound and bound[0]==m['status'],'Master binding mismatch for '+m['name'])
        original=bound[1]
        kind,label,before,after=trail[t-1]
        require(kind in ('monster','workshop') and sha(original)==before and sha(art[t][1])==after,
                'Unverified illustration for '+m['name'])
        if before!=after:m['illustration']=label
    m['gear']=kit.get(m['slot'],[])
    if m['name'].casefold() in refs:m['encyclopedia_line']=refs[m['name'].casefold()]
    shape=form.classify(m)
    design=traits.design(m,shape)
    require(shape['shape'] and shape['outline'] and shape['basis'] and shape['method'] in ('name','family','traits'),'Missing form for '+m['name'])
    require(design['pose'] and design['palette'] and design['details'],'Missing cues for '+m['name'])
    m.update(phase=phase(m),form=shape,design=design)
    tags=[]
    if m['note']:tags.append('note')
    if m['gear']:tags.append('gear')
    if 'G_UNIQ' in m['generation']:tags.append('unique')
    if 'M5_RANDOMIZED' in m['flags'] or m.get('runtime_fields'):tags.append('variable')
    if m['sound']=='MS_GRAKA':tags.append('scramble')
    if 'M4_SHAPESHIFT' in m['flags'] or 'M4_MULTIHUED' in m['flags']:tags.append('variable')
    if m.get('misplaced_flags') or any('0x' in v for v in m['flags']):tags.append('flag')
    if m['family']=='worm_tail':tags.append('special')
    if m['status']=='Ambiguous':tags.append('ambiguous')
    if m['status']=='Changed':tags.append('changed')
    if shape['method']=='family':tags.append('family')
    if shape['method']=='traits':tags.append('traits')
    if design.get('warnings'):tags.append('warning')
    if m['status']=='Study':
        p,desc=drawings[(m['family'],m['name'])]
        require(p==original and ANSI[m['color']] in p and ANSI[m['color']] in art[t][1],'Study palette or binding mismatch for '+m['name'])
        m['artist']=desc
        m['plate']=CURATED.get(m['name'],m['name'])
        if m['name'] in CURATED:tags.append('interpretation')
    if m['status'] in ('Fauna','People','Undead','Myth','Element','Oddity','Portrait','Special','Heritage'):
        src=drawings[m['key']]
        p=src['pixels']
        require(m['phase']==src.get('phase',1)=={'Fauna':1,'People':2,'Undead':3,'Myth':4,'Element':5,'Oddity':6,'Portrait':m['phase'],'Heritage':m['phase'],'Special':8}[m['status']] and all(m[k]==src[k] for k in ('family','name','signature')) and
                (src['traits_hash']==m['traits_hash'] or sound_only(m)),
                'Review changed monster definition for '+m['name'])
        require(p==original and all(c in p and c in art[t][1] for c in design['inks']+[ANSI[m['color']]]),
                'Monster palette or binding mismatch for '+m['name'])
        m['artist']=src['note']
        if 'review68' in src:
            review=src['review68']
            m['review68']=review
            tags.append({'heritage':'heritage68','special':'special68'}.get(review['decision'],review['decision']))
        if shape['method']!='name':tags.append('interpretation')
    if m['status']=='Generated':
        src=drawings[m['key']]
        pixels=art[m['tile']][1]
        require(all(m[k]==src[k] for k in ('family','name','signature','traits_hash','phase'))
                and src['digest']==code(original) and src['note'] and not src['reason']
                and all(c in pixels for c in design['inks']+[ANSI[m['color']]]),
                'Generated design or palette mismatch for '+m['name'])
        m['artist']=src['note']
        tags.append('generated')
    if m['status']=='Portrait':
        m['portrait_reasons']=src['reasons']
        tags.append('portrait')
    if m['status'] in ('People','Undead','Myth','Element','Oddity','Portrait','Special','Heritage'):
        if 'M5_JONADAB' in m['flags']:tags.append('invented')
        if 'M2_DEMON' in m['flags']:tags.append('demonic')
        if 'M2_UNDEAD' in m['flags']:tags.append('undead')
    if m.get('illustration'):
        m['artist']=m['illustration']
    if m['status']=='Candidate':tags.append('legacy')
    m['tags']=list(dict.fromkeys(tags))
    # Compare structure BEFORE accents. Names, hues, raw stats, slot and lore
    # are deliberately absent. This is an early warning, not an art approval.
    fields=[shape['shape'],shape.get('variant',''),shape.get('constraints',[]),m['size'],design['pose']]
    m['structure']=code(fields)

def match(rows):
    candidates=defaultdict(list);clusters=defaultdict(list);study={}
    parts={};shortlist={}
    for m in rows:
        i=m['slot']; f=m['family']
        parts[i]=(frozenset(a[0] for a in m['attacks']),frozenset(a[1] for a in m['attacks']),
                  frozenset(x for x in m['flags'] if x.startswith('M1_') or x in ('M2_UNDEAD','M2_DEMON','M4_BAT','M4_RAT','M3_NONMOVING')))
        if m.get('artist'):study.setdefault(m['name'],i)
        if m['tile'] or m['form']['method']=='name':candidates[f].append(i)
        if not m['tile'] and m['phase']!=8:clusters[m['structure']].append(i)
    # Select different silhouettes as well as similar named specimens.
    for f,indices in candidates.items():
        groups=defaultdict(list)
        for i in sorted(indices,key=lambda i:(not rows[i]['tile'],len(rows[i]['name']),rows[i]['name'])):
            groups[rows[i]['form']['shape']].append(i)
        shortlist[f]=tuple(i for level in range(8) for g in groups.values() for i in g[level:level+1])[:80]
    for a,b in PAIRS:
        if a in study and b in study:
            rows[study[a]]['pair']=study[b];rows[study[b]]['pair']=study[a]
    # The seven were-creatures have one beast and one person entry each.
    twins=defaultdict(list)
    for m in rows:
        if m['name'] in ('werewolf','werejackal','wererat','werepanther','weretiger','werespider','weresnake'):
            twins[m['name']].append(m)
    for pair in twins.values():
        if len(pair)==2 and {r['phase'] for r in pair}=={1,2}:
            a,b=pair
            a['alternate']=b['slot'];b['alternate']=a['slot']
    for ids in clusters.values():
        if len(ids)>1:
            for pos,i in enumerate(ids):
                rows[i]['tags'].append('overlap')
                rows[i]['siblings']=len(ids)-1
                rows[i]['peer']=ids[(pos+1)%len(ids)]
    hard={'M1_NOHEAD','M1_NOEYES','M1_NOLIMBS','M1_HUMANOID','M1_UNSOLID'}
    for m in rows:
        if m['form']['method']=='name' or m['phase']==8 or m.get('artist'):continue
        ma,md,mb=parts[m['slot']]; best=0
        for j in shortlist.get(m['family'],()):
            if j==m['slot']:continue
            r=rows[j]
            ra,rd,rb=parts[j]
            if (mb^rb)&hard or (r['sound']=='MS_SHOE')!=(m['sound']=='MS_SHOE'):continue
            score=(5*(r['form']['shape']==m['form']['shape'])+3*(m['sound']==r['sound'])+
                   2*(m['size']==r['size'])+len(ma&ra)*2+len(md&rd)+bool(r['tile'])-len(mb^rb))
            if score>best and score>=6:
                m['analogue']=j
                best=score
    return Counter(len(g) for g in clusters.values())

def protect(rows,prior):
    src=prior/'monster-index.json.gz'
    index=json.loads(gzip.decompress(src.read_bytes())) if src.is_file() else {}
    changed=[]
    for m in rows:
        previous=index.get(m['key'])
        now=[m['traits_hash'],m['signature']]
        if previous and previous[0]!=now[0]:
            changed.append([m['key'],m['name'],previous[0],now[0]])
            if 'changed' not in m['tags']:m['tags'].append('changed')
            # Five legacy fields can be identical when the bite becomes a
            # gaze. Never rebind a drawing automatically in that case.
            require(not m['tile'] or previous[1]!=now[1] or sound_only(m),
                 f"Monster anatomy or behavior changed for {m['name']} despite an unchanged catalog signature. Review the tile before updating.")
        index[m['key']]=now
    return index,changed

def pack(data):
    return base64.b64encode(gzip.compress(dump(data).encode('ascii'),compresslevel=4,mtime=0)).decode()
def render(rows,art,stats,dictionary,target):
    deck=HERE/'guide.html'
    text=deck.read_text('utf8')
    index=[];pictures={};terms={};refs=[];blocks=[]
    for m in rows:
        t=m['tile']
        if t:pictures[t]=art[t][1]
        tokens=set(m['flags']+m['resists']+m['generation']+[m['sound']])
        for a,d,_,_ in m['attacks']:tokens.update((a,d))
        # Integers in the search index avoid parsing 50,000 complete entries on mobile.
        toks=[terms.setdefault(k,len(terms)) for k in sorted(tokens)]
        index.append([m['name'],m['family'],m['symbol'],m['phase'],m['form']['shape'],t,m['status'],
                     m['tags'],m['color'],m['level'],m['size'],toks,m['pm'],m.get('plate','')])
    for j in range(0,len(rows),192):
        blocks.append(pack(rows[j:j+192]))
    manifest=dict(summary=stats,phases=PHASES,entries=index,art=pictures,hex=HEX,
                  ansi=ANSI,terms=list(terms),lexicon=dictionary,chunk=192)
    output=text.replace('@@DATA@@',pack(manifest)).replace('@@BLOCKS@@','\n'.join(blocks))
    script=re.findall(r'<script>(.*?)</script>',text,re.S)
    require(len(script)==1,'Expected one self-contained guide script')
    target.write_text(output.replace('@@HASH@@',base64.b64encode(hashlib.sha256(script[0].encode()).digest()).decode()),'utf8')

def main(stage):
    native=stage/'native'; windows=stage/'SLASHEM-Extended-master'; root=stage/'Workshop'
    art=load(root/'art.json')
    kit=traits.gear(native)
    refs=lore(native)
    pictures=collection.studies()
    pictures.update(collection.fauna())
    pictures.update(collection.expansion(2))
    pictures.update(collection.expansion(3))
    pictures.update(collection.edition())
    pictures.update(collection.upgrades())
    arrivals=load(root/'arrival-art.json')
    pictures.update({k:v for k,v in arrivals.items() if v.get('digest')})
    from registry import Registry
    plates=(Registry(root,master=True),json.loads(gzip.decompress((root/'mural.json.gz').read_bytes())))
    rows=[]
    for m in facts.load(native,windows,root/'catalog.tsv'):
        require(m['slot']==len(rows),'Duplicate monster slot')
        enrich(m,kit,refs,pictures,art,plates)
        if m['key'] in arrivals and arrivals[m['key']]['reason']:
            m['review_reason']=arrivals[m['key']]['reason']
            m['tags'].append('review')
        rows.append(m)
    require(len(rows)==sum(load(root/'summary.json')['summary']['monster'].values()),'Incomplete roster')
    groups=match(rows)
    screen=audit.scan(rows,art)
    for m in rows:
        if 'similar_art' in m:m['tags'].append('similar')
    index,changed=protect(rows,Path(os.environ.get('SLEX_PRIOR',HERE.parents[1]/'Audit')))
    names=Counter(m['name'].casefold() for m in rows)
    for m in rows:
        if names[m['name'].casefold()]>1:m['tags'].append('homonym')
    stats=dict(total=len(rows),phase=Counter(m['phase'] for m in rows),
               family=Counter(m['family'] for m in rows),shape=Counter(m['form']['shape'] for m in rows),
               basis=Counter(m['form']['method'] for m in rows),status=Counter(m['status'] for m in rows),
               tags=Counter(t for m in rows for t in m['tags']),attacks=sum(len(m['attacks']) for m in rows),
               ambiguous_shapes=sum(v for k,v in groups.items() if k>1),
               linked=sum('analogue' in m for m in rows),lore=sum('encyclopedia_line' in m for m in rows),
               passive=sum(any(a[0]=='AT_NONE' for a in m['attacks']) for m in rows),
               proposals=len({code([m['form']['shape'],m['form'].get('variant'),m['design']['pose'],m['design']['details']]) for m in rows}),
               different=changed,**screen)
    writegz(root/'monster-plans.jsonl.gz',rows)
    writegz(root/'monster-index.json.gz',[index])
    (root/'monster-audit.json').write_text(json.dumps(stats,indent=1,ensure_ascii=True)+'\n','ascii')
    print(f"PASS {len(rows)} monster entries across {len(stats['family'])} families, {stats['attacks']} attacks, {len(stats['shape'])} body plans, {stats['illustrated']} illustrations.")
    print(f"PASS {stats['studies']} published studies, independent outlines and source colors. {len(stats['near_studies'])} near matches for review.")
    print(f"PASS {stats['fauna']} fauna plates verified against name, family, signature, trait hash and palette. {stats['compared']} illustrated pairs checked.")
    print(f"PASS {stats['people']} people and {stats['undead']} undead or demon drawings validated for identity, phase, trait hash, game color and named hues.")
    print(f"PASS {stats['myth']} mythical, {stats['element']} elemental and construct, {stats['oddity']} oddity and {stats['portrait']} fixed portrait bindings.")
    print('PASS 6.8 review', {key:stats['tags'][key] for key in ('refined','retained','corrected','special68','heritage68')}, 'across',stats['silhouettes'],'distinct illustrated outlines.')
    if (HERE/'guide.html').is_file():render(rows,art,stats,glossary(native),stage/'SLEX'/'SLEX-Monster-Guide.html')
    else:raise FileNotFoundError('Missing field guide template')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',type=Path)
    main(p.parse_args().stage.resolve())
