"""Artifact variants from compiled base types. The caller gates visibility.
Synthetic artifact slots and unresolvable bases deliberately receive tile zero.
"""
import re
from pathlib import Path
from items import (code,draw,repair,size,details,painted_inks,frozen_art,
                   related_shape,_RENDER_ERRORS,_FAMILIES,_review,glove_alias)
from pigment import color_words
from item_fallback import signature as _signature, detailing

# Carved emblem shapes are placed in the negative space around a relic.
# h = highlight, j = central jewel and t = setting.
_SIGNS={
 'flame':('.j../.jj./jhhj/tjjt','fire|flame|burn|blaze|heat|hot|torch|magma|inferno|volcano|ember|pyro|hell'),
 'frost':('j.h.j/.tht./hhjhh/.tht./j.h.j','ice|cold|frost|snow|blizzard|arctic|chill|winter|glacier|frozen'),
 'sun':('..h../.jjj./hjhjh/.jjj./..h..','sun|light|solar|bright|day|shine|angel|radiant|brilliance|holy|dawn'),
 'moon':('.jhh/jt../h.../jt../.jhh','moon|night|dream|dusk|sleep|lunar|shadow|eclipse'),
 'skull':('.jj./jhhj/tjjt/.tt.','death|dead|doom|slay|dark|curse|undead|skull|soul|grim|demon|devil|fear|evil'),
 'leaf':('..jh/.jhj/jhjj/ht..','leaf|green|earth|tree|flora|nature|garden|rose|flower|wood|forest|elf|elven|druid'),
 'tear':('..h./.hj./hjjj/.jt.','water|rain|flood|ocean|river|sea|wave|mist|storm|aqua|tears'),
 'heart':('j..j/hjjj/.jj./.t..','heart|love|life|heal|lover|blood|sacred|vital|mercyshard'),
 'thunder':('..jj/.jh./hjjj/..j./.t..','thunder|lightning|electric|shock|spark|speed|quick|flash|rapid'),
 'crown':('h.j.h/jjjjj/.tht.','royal|lord|king|queen|prince|crown|master|god|throne|emperor|empress|power'),
 'wing':('hhjj/hjj./jt../t...','fly|wing|feather|sky|bird|air|wind|cloud|dragon'),
 'gem':('..h../.hjh./jjhjj/.tjt./..t..','diamond|jewel|gem|crystal|pearl|stone|ruby|emerald'),
 'star':('..h../..j../hjhjh/..j../..h..','star|space|comet|planet|galaxy|cosmic|heaven'),
 'mark':('.jj./htth/.jt./.h..','mark|rune|seal|symbol|insignia|sign'),
 'spiral':('jjjh/j..j/jtj./.hh.','time|eternal|infinite|chaos|magic|arcane|wizard|wizardry|mystic'),
 'link':('.jh./j..j/h..t/.tj.','ring|circle|bound|link|chain')
}
# Keep word matches strict. Compounds like "Bloodcount" and "Mirrorshard"
# are real names and can be handled without treating "walking" as a king.
_SIGNS.update({
 'shield':('hhhhh/hjjjh/hjtjh/.hjh./..h..','shield|guard|resister|resistance|wards?'),
 'hourglass':('hhhhh/.tjt./..j../.tjt./hhjhh','temporal|hourglass|chrono|age|stasis'),
 'mirror':('.hhh./hjhhj/hhhjj/.jjj./..t..','mirror|mirrorshard|reflect|reflection'),
 'eye':('.hhh./hjhjj/jhtjj/.hhh.','eye|watcher|sight|vigil'),
 'echo':('..h../..jh./h.j.h/..jh./..h..','echo|whisper|voice|sound'),
 'mask':('j...j/hjjjh/htjth/.hjh./..t..','mask|maskstone|disguise'),
 'mist':('...h./.hjjj/hh..h/jjjjh','fog|fogcore|mist|vapor'),
 'quill':('...hh/..hjh/.hjh./.jh../t....','quill|narrative|author|ink'),
 'coin':('.hhh./hjhhj/hjtjj/hjjjj/.jjj.','treasure|hoard|hoarder|money'),
 'arrow':('..h../...hj/hhhhj/...hj/..h..','momentum|speedupresel|accelerant'),
 'rewind':('..h.h/.hjhj/hjhjh/.hjhj/..h.h','rewind|reverse'),
 'question':('.hhh./h...j/..hj./...../..t..','doubt|doubtstone|paranoia'),
 'mountain':('..h../.hjj./.tjjh/htjjt/jtttt','groundgravel|mountain|crag'),
 'pulse':('..h../..j.h/h.j.j/.jhj./.t...','pulse|echoheart|bloodcount|obsession'),
})
# Specific visual nouns take precedence over generic materials.
_PRIORITY=('shield','hourglass','mirror','eye','echo','mask','mist','quill','coin',
           'arrow','rewind','question','mountain','pulse','thunder','heart','spiral')
_RULES=[(name,re.compile(r'\b(?:'+_SIGNS[name][1]+r')(?:s|ed|ing)?\b',re.I))
        for name in dict.fromkeys((*_PRIORITY,*_SIGNS))]
def emblem(name):
    words=re.sub(r'(?<=[a-z])(?=[A-Z])',' ',name)
    return next((k for k,rx in _RULES if rx.search(words)),None)
_DEFAULT=('star','gem','wing','mark','link','spiral','sun','moon')
_EMB={k:[(x,y,c) for y,row in enumerate(mask.split('/')) for x,c in enumerate(row) if c!='.'] for k,(mask,_) in _SIGNS.items()}

def _stamp(sprite,sign,seed,inks):
    pattern=_EMB[sign]
    w=max(x for x,y,c in pattern)+1;h=max(y for x,y,c in pattern)+1
    tone=inks[0]
    jewel=inks[1] if len(inks)>1 else {'flame':'C','frost':'B','leaf':'G','heart':'D','tear':'W','moon':'Z','skull':'O','thunder':'H'}.get(sign,'XHWBTIU'[(seed>>8)%7])
    ink={'t':'R' if tone!='R' else 'A','j':jewel,'h':'N' if jewel!='N' else 'H'}
    # Prefer the upper corners and never paint over the actual item.
    candidates=[]
    for y in (0,1,15-h,16-h):
        for x in (0,1,15-w,16-w):
            pts=[((y+v)*16+x+u,ink[c]) for u,v,c in pattern]
            free=[(j,c) for j,c in pts if sprite[j]=='M']
            candidates.append((len(free),free))
    best=max(n for n,p in candidates)
    places=[p for n,p in candidates if n==best]
    b=list(sprite)
    loc=places[(seed>>24)%len(places)]
    for i,c in loc:b[i]=c
    # Engraved shoulder accents in free space along an existing item edge.
    edges=[i for i,c in enumerate(sprite) if c=='M' and b[i]=='M' and
           ((i>=16 and sprite[i-16]!='M') or (i<240 and sprite[i+16]!='M'))]
    if edges:
        pos=(seed>>32)%len(edges)
        for j in range(2+((seed>>11)&1)):
            b[edges[(pos+j)%len(edges)]]='X' if j!=1 else 'N'
    return ''.join(b)

def build_relics(rows,art,index,tsv,frozen=None):
    byslot={r[1]:r for r in rows if r[0]=='object'}
    reserved={_signature(p) for n,p in art[1:]}
    result=[];saved={};ready=set()
    for line in Path(tsv).read_bytes().decode('cp1252','replace').split('\n'):
        if not line:continue
        field,base,name=line.rstrip('\r').split('\t',2)
        i=int(field);slot=int(base)
        if i!=len(result):raise ValueError('Artifact order error at '+str(i))
        if i==0 and (name or slot):raise ValueError('Artifact dummy missing')
        entry=dict(id=i,label=name,slot=slot,tile=0,inks='',form='',extent=[])
        result.append(entry)
        if not i:continue
        if not name.strip():
            entry['review']='Missing artifact name'
            continue
        if slot<=0 or slot not in byslot or slot not in index:
            entry['review']='Unresolved artifact base'
            continue
        if not index[slot]['visible']['tile']:
            entry['review']='Unavailable or changed base appearance'
            continue
        _,_,actual,desc,family,*_=byslot[slot]
        ready.add(i)
        old=frozen_art(frozen,'artifact',family,name,actual or desc)
        if not old and glove_alias(byslot[slot]):
            old=frozen_art(frozen,'artifact',family,name,glove_alias(byslot[slot]))
        if old:
            pixels,info=old
            if info.pop('appearance',desc or actual)!=(desc or actual):
                entry['review']='Base appearance changed'
            else:
                saved[i]=pixels,info
                reserved.add(_signature(pixels))
    if not result:raise ValueError('Missing artifact table')
    for entry in result[1:]:
        i,slot,name=entry['id'],entry['slot'],entry['label']
        if i in saved:
            p,info=saved[i]
            entry.update(info,tile=len(art))
            art.append([name+' · artifact',p])
            continue
        if i not in ready:continue
        _,_,actual,desc,family,*_=byslot[slot]
        item=index[slot]
        meta=item['known'] if item['known'] and item['known']['tile'] else item['visible']
        if not (actual or desc).strip():
            entry['review']='Unrecognized base type'
            continue
        # Equipment uses the real type. Colored fluids, jewelry and books
        # keep a physical description rather than depicting a magic effect.
        baseform=(desc or actual) if family in ('potion','amulet','ring','wand','implant','scroll','spbook') else (actual or desc)
        if family in ('tool','food','venom','rock','coin','gem'):baseform=meta['label']
        scale=details('artifact',name)
        prefix={'oversized':'giant ','large':'large ','small':'tiny '}.get(scale,'')
        if prefix and family in ('weapon','armor','ball','chain'):baseform=prefix+baseform
        explicit=color_words('artifact',name)
        basecolors=color_words(family,baseform)
        inks=explicit or basecolors or list(meta['inks'])
        if not inks:
            entry['review']='Unresolved artifact colors'
            continue
        sign=emblem(name)
        root=family+'\0'+actual+'\0'+name+'\0'
        model=baseform
        use_painted_base=family not in _FAMILIES
        for trial in range(96):
            seed=code(root+str(trial))
            motif=sign or _DEFAULT[seed%len(_DEFAULT)]
            if not use_painted_base:
                try:p,form=draw(family,model,inks,seed)
                except _RENDER_ERRORS:
                    noun=related_shape(family,baseform)
                    if noun and noun!=model:
                        model=noun;entry.setdefault('review','Estimated shape from '+noun)
                        continue
                    use_painted_base=True
            if use_painted_base:
                # The base was validated and is visible already. Its
                # decorated form is available only for known artifacts.
                p,form=art[meta['tile']][1],meta['form']
                entry.setdefault('review','Estimated from the base item')
            if trial>=12:p=detailing(p,seed)
            if not re.fullmatch('[A-Z]{256}',p) or len(set(p))<2:
                entry['review']='Invalid artifact pixels'
                break
            if explicit or basecolors:p=repair(p,inks)
            decorated=_stamp(p,motif,seed,inks)
            sig=_signature(decorated)
            if sig in reserved:continue
            if explicit and min(decorated.count(c) for c in inks)<2:
                entry['review']='Cannot represent all named colors'
                break
            reserved.add(sig)
            entry.update(tile=len(art),form=form+' / '+motif+' emblem',inks=painted_inks(decorated,inks),explicit=bool(explicit),extent=size(decorated))
            if frozen is not None:
                reason=meta.get('review') or _review(family,baseform,form)
                if reason:entry.setdefault('review',reason)
            art.append([name+' · artifact',decorated])
            break
        else:entry['review']='No distinct artifact design available'
    return result
