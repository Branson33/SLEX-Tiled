"""Side-on studies of scales, amphibia and annelids. All paths run tail to snout."""
import re
from .paws import Canvas, colors, rng


def spine(points):
    """Walk the vertebrae once, including the corners."""
    yield points[0]
    for (x,y),(u,v) in zip(points,points[1:]):
        n=max(abs(u-x),abs(v-y))
        for i in range(1,n+1):
            yield x+round(i*(u-x)/n),y+round(i*(v-y)/n)


class Study:
    def __init__(s,m,k):
        s.m=m
        s.r=rng(m,k)
        s.c=Canvas()
        s.name=m['name'].lower() if 'M5_JONADAB' not in m['flags'] else ''
        s.form=m['form']['shape']
        s.f=set(v[3:] for v in m['flags'] if v.startswith('M1_'))
        s.att=[a[0][3:] for a in m['attacks']]
        s.size=m['size']
        s.heavy=s.size>=3 or 'THICK_HIDE' in s.f
        s.wing='FLY' in s.f
        s.eyed=not s.f.intersection(('NOEYES','NOHEAD')) and 'blind' not in s.name
        s.base,s.sh,s.hi,s.trim=colors(m)
        # Keep dark earth tones legible against the black keyline.
        if s.base=='J':s.sh,s.hi='Y','X'
        if s.base=='A':s.base,s.sh,s.hi='R','A','Q'
        if s.base=='Y':s.sh,s.hi='J','C'
        if s.base=='S':s.sh,s.hi='R','T'
        s.inks=m['design']['inks'] or [s.base]
        s.notes=[]
        s.gear=' '.join(m['gear'])
        s.mouth=bool(set(s.att).intersection(('SPIT','BREA','ENGL','BEAM')))
        s.flash=next(({'FIRE':'C','COLD':'Z','ELEC':'H','ACID':'G','DRST':'G',
                       'POIS':'G','SLEE':'T','MAGM':'I'}.get(d[3:],s.trim)
                      for a,d,*_ in m['attacks'] if a in ('AT_BREA','AT_SPIT','AT_ENGL','AT_MAGC','AT_BEAM')),s.trim)

    def has(s,pat):
        return re.search(pat,s.name)

    def tube(s,path,w,taper=0,ring=0,spikes=0):
        """Width measured across, taper a tail and shade the belly below each bend."""
        c=s.c
        pts=list(spine(path))
        widths=[min(w,1+i//taper) if taper else w for i in range(len(pts))]
        # First the shadow of the whole curve, then the mid-tone along its
        # length. Painting shaded discs one at a time darkens return bends.
        for fill in (False,True):
            for i,((x,y),d) in enumerate(zip(pts,widths)):
                a,b=x-d//2,y-d//2
                if not fill:
                    if spikes and i and i%spikes==0 and b>1:
                        c.line(a-1,b-1,a,b,s.hi)
                    if d>=4:c.oval(a,b,d,d,s.sh)
                    else:c.box(a,b,d,d,s.sh)
                elif d==1:c.dot(x,y,s.base)
                elif d>=4:c.oval(a,b,d-1,d-1,s.base)
                else:c.box(a,b,d-1,d-1,s.base)
        for i,((x,y),d) in enumerate(zip(pts,widths)):
            a,b=x-d//2,y-d//2
            if d<2:continue
            if ring and i%ring==ring-1 and i+1<len(pts):
                u,v=pts[i+1]
                col=s.inks[(i//ring+1)%len(s.inks)] if len(s.inks)>1 else s.sh
                # A transverse line at right angles to the local tangent.
                if u==x:
                    c.line(a,y,a+d-2,y,col)
                    if d>2:c.dot(a,y,s.hi)
                elif v==y:
                    c.line(x,b,x,b+d-2,col)
                    if d>2:c.dot(x,b,s.hi)
                else:
                    j=1 if (v>y)==(u>x) else -1
                    c.line(x-1,y+j,x+1,y-j,col)
                    c.dot(x+j,y-1,s.hi)
            elif c.get(x,b-1)=='M' or (d>=3 and ring and i%ring==0):
                c.dot(x,b,s.hi)
            elif c.get(a-1,y)=='M':c.dot(a,y,s.hi)

    def wingpair(s,x,y):
        c,r=s.c,s.r
        u,v=r.randint(1,3),r.randint(1,max(1,y-4))
        # Swept leading edge and two scallops
        v=min(v,4)
        for i in range(x-u):
            c.line(u+i,v+i*(y-v-2)//(x-u),u+i,y-(2 if i<2 else i%3),s.sh)
        c.path(s.base,u,y-1,u,v,u+2,v,x,y)
        c.path(s.hi,u,v,u+2,v,x-1,y-2)
        c.line(u+2,v+1,u+3,y-2,s.base)
        s.notes.append('swept wing')

    def eye(s,x,y):
        if s.eyed:
            eye='D' if s.has('red.eye') else 'H' if 'GAZE' in s.att or 'POIS' in s.f else 'N'
            s.c.box(x-1,y,2,1,'A')
            s.c.dot(x,y,eye)

    def muzzle(s,x,y,kind='plain'):
        """Profile facing right. x,y marks the eye."""
        c,r=s.c,s.r
        if 'NOHEAD' in s.f:
            s.notes.append('blunt headless neck')
            c.oval(x-2,y-1,4,4,s.base,s.sh)
            return
        horn=kind in ('wyrm','cattle','dragon','horn')
        gape=s.mouth or kind in ('rex','wyrm') or ('BITE' in s.att and r.randrange(5)==0)
        length=min(14-x,3 if kind in ('rex','wyrm','dragon','croc') else r.choice([2,2,3]))
        tip=x+length
        if kind=='dragon' and r.randrange(3)==0:
            horn=False
            c.path(s.hi,x-1,y,x-3,y-2,x-3,y+2,x-1,y+1)
            c.dot(x-2,y,s.trim)
            s.notes.append('ear frill')
        if horn:
            h=r.choice((2,3))
            c.line(x-2,y,x-3,max(1,y-h),'O')
            c.line(x,y,x+1,max(1,y-h),'X' if s.has(r'\b(?:king|gold|golden)\b') else 'O')
            s.notes.append('paired horns')
        if kind=='frog':
            c.oval(x-3,y,6,4,s.base,s.sh)
            c.box(x-2,y+1,5,2,s.base)
            c.dot(x-2,y,s.hi)
            c.box(x-1,y+3,4,1,s.hi)
            c.box(x-1,y-1,2,1,s.hi)
            s.eye(x,y)
            return
        thick=kind in ('rex','croc','viper','wyrm','dragon','cattle')
        width=4 if thick else 3
        c.box(x-width+2,y-1,width,3,s.base)
        c.box(x-width+2,y-1,width-1,1,s.hi)
        c.box(x,y,length+1,2,s.base)
        c.dot(tip,y,s.hi)
        c.dot(tip-1,y,s.sh)
        c.box(x-1,y+2,length+1,1,s.sh)
        if gape:
            c.box(x,y+2,length+1,1,'A')
            c.line(x-1,y+2,tip-1,y+3,s.base)
            c.dot(tip,y+2,'O')
            if length>=3:
                c.dot(x+1,y+2,'O')
            if s.mouth:
                if s.flash=='H':
                    c.path('H',tip+1,y+2,tip+2,y+3,tip+1,y+3,tip+2,y+4)
                elif s.flash=='C':
                    c.path('C',tip+1,y+2,tip+2,y+3,tip+3,y+1)
                    c.dot(tip+2,y+2,'H')
                elif s.flash=='Z':
                    c.box(tip+1,y+2,3,1,'Z')
                    c.box(tip+2,y+1,1,3,'N')
                else:c.line(tip+1,y+2,min(14,tip+2),y+3,s.flash)
            s.notes.append('open jaws')
        elif kind in ('snake','viper','cattle') and tip<=13:
            c.dot(tip+1,y+1,'U')
            if tip<=12:
                c.dot(tip+2,y,'D')
                c.dot(tip+2,y+2,'D')
        if kind=='viper':
            c.dot(tip,y+2,'N')
            s.notes.append('wedge head and fang')
        s.eye(x,y)

    def snake(s,dragon=False):
        c,r=s.c,s.r
        hood=s.form=='cobra' or s.has('cobra|^asp$')
        boa=s.form=='constrictor' or s.has(r'\b(?:boa|boadile|gnoboa|constrictor)\b|python|tsuchinoko|crush snake')
        viper=s.form=='viper' or s.has('mamba|viper')
        cattle=s.form=='bovine' or s.has('cerastes')
        twin=s.has('baena|double.head')
        foot=s.has('(two|four|six|eight|ten)-footed|legsnake')
        w=4 if boa else 3 if dragon or s.heavy or s.size==2 else 2
        x=r.randint(8,11)
        y=r.randint(3,5) if dragon or cattle else r.randint(2,5)
        a=r.randint(2,4)
        b=r.randint(9,12)
        d=r.randint(11,13)
        t=r.randint(2,5)
        mode=r.randrange(7)
        if dragon:mode=r.choice([0,1,3,4,5,6])
        if hood:mode=r.choice([0,1,4])
        if boa: mode=r.choice([1,2,4,6])
        if twin: mode=0
        if foot: mode=5
        if mode==0:
            path=[(2,t+2),(a,d-2),(6,d),(b,d),(b+1,d-2),(6,y+3),(x-2,y),(x,y)]
            if twin: path[0]=(3,4)
            label='raised tail and S bend'
        elif mode==1:
            path=[(14,d-3),(b,d),(a+2,d),(a,d-2),(a+1,d-4),(b,d-4),(x-1,y),(x,y)]
            label='double coil'
        elif mode==2:
            path=[(a,2),(a-1,6),(a+1,8),(b-1,8),(b+1,10),(b,13),(a+2,13),
                  (a,11),(a,y+2),(a+2,y),(x,y)]
            label='crossed loop'
        elif mode==3:
            path=[(r.randint(3,9),14),(a,d-1),(a+1,d-3),(b,d-3),(b+1,d-5),
                  (a+1,y+1),(a+2,y),(x,y)]
            label='sidewinding'
        elif mode==4:
            path=[(1,r.randint(6,11)),(a,d),(b,d),(b+1,d-2),(a+2,d-4),(a+1,y+2),(x-2,y),(x,y)]
            label='spring coil'
        elif mode==5:
            y=r.randint(4,6)
            path=[(1,t+1),(2,8),(4,10),(7,10),(x,9),(x-1,y),(x,y)]
            if not foot:
                path=[(1,t+2),(a,r.randint(8,12)),(b-3,d),(x,9),(x-1,y),(x,y)]
            label='low crawl'
        else:
            path=[(1,d),(a,d-4),(6,d-3),(b,d),(13,d-2),(13,d-4),(a+1,y+3),(a+1,y),(x,y)]
            label='horizontal knot'
        s.notes.append(('dragon worm' if dragon else 'constrictor' if boa else 'serpent')+' with '+label)
        if s.wing:s.wingpair(7,8)
        ring=3 if dragon or s.has(r'strip|coral|\bking(?:snake)?\b|garter|rainbow') else r.choice((0,0,4,5))
        s.tube(path,w,0 if twin else r.choice((1,2)),ring,3 if dragon else 0)
        if s.m.get('_wild'):s.m['_wild'].scales(c,path,w,dragon,hood,viper)
        if hood:
            h=r.randint(5,7)
            u=x-r.choice((1,2))
            c.oval(u-3,y-1,7,h,s.base,s.sh)
            c.oval(u-2,y,5,h-1,s.hi)
            c.box(u-1,y,3,h-1,s.base)
            c.dot(u-2,y+2,s.trim)
            c.dot(u+2,y+2,s.trim)
            s.notes.append('flared cobra hood')
        if twin:
            c.stamp(1,3,'.XX./XXNX/.YY.',s.base+s.sh)
            c.dot(1,5,'D')
            s.notes.append('second head on tail')
        if foot:
            n={'two':1,'four':2,'six':3,'eight':4,'ten':5}.get(foot.group(1),1)
            for j in range(n):
                q=8-2*j
                v=12+(j%2)
                c.line(q,10,q-1,v,s.sh)
                c.path(s.base,q,10,q+1,v+1,q+2,v+1)
            s.notes.append(str(2*n)+' feet from name')
        s.muzzle(x,y,'wyrm' if dragon else 'cattle' if cattle else 'viper' if viper else 'snake')

    def worm(s):
        c,r=s.c,s.r
        mass=s.form=='worm mass' or s.has('maggot mass|diseased mass')
        larva=s.form=='larva' or s.has('maggot')
        leech=s.form=='leech' or s.has('lamprey|leech|fluke')
        legs=s.has('centipede')
        tent=s.has('tentacle|writher|hellminth')
        drill='TUNNEL' in s.f or s.has('bore|drill')
        eng='ENGL' in s.att
        w=5 if s.size>=7 and s.r.randrange(3)==0 else 4 if s.heavy else 3
        x=r.randint(9,12)
        y=r.randint(3,6)
        a=r.randint(3,5)
        b=r.randint(9,12)
        d=r.randint(10,13)
        if mass:
            offset=r.randint(0,2)
            for i in range(r.randint(3,5)):
                j=3+2*i+offset
                s.tube([(r.randint(1,5),j+2),(a,j-1),(b-1,j+2),(r.randint(10,14),j-1)],2,2,r.choice((0,3)))
            s.tube([(r.randint(1,5),13),(5,12),(7,6),(b,3),(r.randint(9,14),r.randint(2,6))],r.choice((2,3)),1,3)
            s.notes.append('interwoven worm colony')
            return
        mode=r.randrange(6)
        if larva or legs:mode=4
        if s.wing:s.wingpair(8,8)
        if mode==0:
            path=[(1,d-3),(a,d),(b,d),(b+1,d-2),(a+1,y+3),(a+2,y),(x,y)]
            label='arched'
        elif mode==1:
            path=[(2,y),(a-1,9),(a+2,d),(b,d),(x,9),(x-1,y+1),(x,y)]
            label='upturned'
        elif mode==2:
            path=[(2,13),(a,d-4),(a+4,d),(12,d),(12,8),(a+1,y+2),(a+2,y),(x,y)]
            label='writhing'
        elif mode==3:
            path=[(a,14),(a+2,d),(a-1,d-3),(a,y+1),(7,y-1),(x,y)]
            label='reared'
        elif mode==4:
            y=r.randint(7,10)
            path=[(1,y+1),(a,y+1),(a+2,r.randint(4,7)),(b-1,y),(x,y)]
            label='humped'
        else:
            path=[(1,d),(a,d),(a+1,r.randint(4,7)),(7,4),(x-1,4),(x,7)]
            y=7
            label='looping'
        if tent:
            path=path[::-1]
            s.tube(path,w,3,3)
            s.notes.append('tapered tentacle with suckers')
            for u,v in list(spine(path))[::3]:
                c.dot(u,v,s.trim)
            return
        if legs:
            for u in range(2,11,2):
                v=min(14,y+r.choice([3,4]))
                c.path(s.sh,u,y,u+1,v-1,u,v)
                c.dot(u,v,s.hi)
            s.notes.append('jointed legs')
        ring=2 if larva else r.choice((2,3,3,4))
        s.tube(path,w,2 if not larva else 1,ring,0)
        s.notes.append(label+(' grub' if larva else ' ringed worm'))
        if s.m.get('_wild'):s.m['_wild'].rings(c,path,w,larva,drill)
        if s.has('glowworm'):
            u,v=path[0]
            c.oval(u-1,v-1,3,3,'H')
            c.dot(u,v,'N')
            s.notes.append('luminous tail')
        if 'NOHEAD' in s.f:
            s.notes.append('headless')
            return
        if leech or eng or (s.heavy and not larva and not legs and not drill):
            d=7 if eng and s.size>=3 else 5
            x=min(x,14-d//2)
            y=max(y,1+d//2)
            c.oval(x-d//2,y-d//2,d,d,s.base,s.sh)
            c.oval(x-d//2+1,y-d//2+1,d-2,d-2,'A')
            for dx,dy in ((-1,0),(1,0),(0,1),(0,-1)):
                c.dot(x+dx*(d//2-1),y+dy*(d//2-1),'O' if eng else s.hi)
            if d==7:c.dot(x,y,s.flash)
            s.notes.append('toothed gullet' if eng else 'sucker mouth')
        elif drill:
            for j in range(3):
                c.box(x+j,y-2+j,1,5-2*j,'P' if j%2==0 else 'Q')
                c.dot(x+j,y+j-2,'N')
            s.notes.append('tunnel drill snout')
        else:
            c.oval(x-2,y-2,5,5,s.base,s.sh)
            c.dot(x-1,y-1,s.hi)
            s.eye(x,y-1)
            c.box(x+1,y+1,2,1,'A')
            c.dot(x+2,y+2,'O' if 'BITE' in s.att else s.hi)
            if larva or legs:
                c.line(x,y-2,x-1,y-4,s.sh)
                c.line(x+1,y-2,x+2,y-3,s.hi)
                s.notes.append('antennae')

    def grip(s,u,y):
        """Draw held equipment with the hand at u,y."""
        c,r=s.c,s.r
        gear=s.gear
        if re.search('SHOTGUN|RIFLE|PISTOL',gear):
            c.line(u-2,y+2,u+1,y-2,'J')
            c.line(u,y-1,u+2,y-4,'P')
            c.line(u+1,y-1,u+3,y-4,'R')
            s.notes.append('shouldered firearm')
        elif 'SLING' in gear:
            c.path('K',u,y,u-1,y-3,u,y-5,u+2,y-5,u+1,y-2,u,y)
            c.box(u,y-5,2,1,'P')
            s.notes.append('loaded sling')
        elif re.search('TRIDENT|SPEAR|LANCE',gear):
            c.line(u,y+3,u+1,y-5,'K')
            c.line(u+1,y-5,u+1,y-6,'O')
            if 'TRIDENT' in gear:
                c.box(u,y-4,3,1,'P')
                for j in (0,2):c.box(u+j,y-6,1,2,'P')
            s.notes.append('long polearm')
        elif s.has('archer|bowman') or 'BOW' in gear:
            c.path('J',u-1,y-4,u+1,y-2,u+1,y+1,u-1,y+3)
            c.line(u-1,y-3,u-1,y+2,'O')
            c.line(u-2,y,u+2,y,s.hi)
            s.notes.append('strung bow')
        elif 'WHIP' in gear or 'KNOUT' in gear or s.has('whip'):
            c.path('K',u,y,u+2,y-3,u+1,2,u-1,1,u-2,3)
            s.notes.append('looped lash')
        elif 'FIST' in gear or s.has('fist'):
            c.oval(u-1,y-1,4,4,'P','R')
            c.box(u,y-1,2,1,'N')
            s.notes.append('steel fist')
        elif 'STAFF' in gear or 'ROD' in gear or 'MAGC' in s.att or s.has(r'\b(?:mage|archmage|shaman|witch|wizard|summoner|mystic)\b' if s.m.get('_wild') else 'mage|shaman|witch|wizard|summon|mystic'):
            c.line(u,y+3,u+1,y-4,'K')
            c.oval(u,y-6,3,3,s.flash)
            c.dot(u+1,y-5,'N')
            s.notes.append('orb staff')
        elif 'WEAP' in s.att or re.search('SWORD|KNIFE|QATAR|SABER|AXE|BARDICHE|SCALPEL|POLE|MACE',gear):
            h=r.randint(3,5)
            x=r.choice([u,u+1])
            if re.search('AXE|PICK|BARDICHE|POLE|MACE',gear) or (not gear and r.randrange(3)==0):
                c.line(u,y+3,x,y-h,'J')
                c.box(x-1,y-h,3,2,'P')
                c.box(x+1,y-h-1,1,4,'N')
                s.notes.append('hafted weapon')
            else:
                c.line(u,y-1,x,y-h,'P')
                c.line(u+1,y-2,x+1,y-h,'N')
                c.dot(x+1,y-h-1,'O')
                c.box(u-1,y-1,3,1,'X')
                s.notes.append('raised blade')
        else:
            c.path(s.base,u,y,u+1,y-1,u+2,y)
            c.dot(u+2,y+1,'O')
            s.notes.append('hooked claw')
        c.dot(u,y,s.hi)

    def walker(s,frog=False):
        c,r=s.c,s.r
        serpent=s.m['family']!='lizard' or 'NOLIMBS' in s.f
        draco=s.form=='draconian' or s.has('draconian|daedroth|deathclaw')
        x=r.randint(6,8)
        y=r.randint(3,5)
        arm=r.randint(7,10)
        hand=r.randint(11,12)
        d=r.randint(12,14)
        if serpent:
            s.tube([(1,r.randint(6,11)),(3,d),(10,d),(11,d-2),(x,10),(x,7)],3,2,
                   3 if s.m['family']=='worm' else 0)
            s.notes.append('coiled lower body')
        else:
            if not frog:
                s.tube([(1,r.randint(5,13)),(r.randint(1,4),12),(x-1,10),(x,8)],3,2,0,
                       2 if draco and not s.wing else 0)
            # A bent back knee, leading foot and two toes.
            for j in (-1,1):
                a=x+j*r.randint(2,3)
                b=a+r.randint(-1,1)
                f=d if j==1 else r.randint(12,14)
                s.tube([(x,9),(a,10),(b,f),(b+1,f)],2)
                c.dot(b+2,f,'O')
            s.notes.append('wide stance')
        if s.wing:s.wingpair(x,8)
        width=r.randint(4,6)
        c.oval(x-width//2,5,width,6,s.base,s.sh)
        c.box(x-1,5,2,5,s.base)
        c.path(s.hi,x+1,6,x,7,x+1,9)
        c.box(x-2,9,5,1,s.trim)
        c.dot(x,9,'X')
        if 'NOHANDS' not in s.f and 'NOLIMBS' not in s.f:
            s.tube([(x+1,6),(x+2,arm+1),(hand,arm)],2)
            elbow=r.randint(2,4)
            fist=r.choice((6,9,10))
            s.tube([(x-1,6),(elbow,8),(elbow-1,fist)],2)
            c.dot(elbow-1,fist,s.hi)
            s.grip(hand,arm)
        elif 'WEAP' in s.att and s.gear:
            # A serpent with a listed weapon and no hands braces it in a coil.
            c.path(s.base,x+1,10,hand,10,hand,arm)
            s.grip(hand,arm)
        if s.m['family']=='worm' and 'NOHEAD' not in s.f:
            c.oval(x-2,y-2,5,5,s.base,s.sh)
            c.oval(x-1,y-1,3,3,'A')
            c.dot(x,y-1,'O')
            c.dot(x,y+1,'O')
            s.notes.append('lamprey maw')
        else:
            s.muzzle(x,y,'frog' if frog else 'dragon' if draco else 'snake' if serpent else 'plain')

    def frog(s):
        c,r=s.c,s.r
        jump=r.choice([True,False,False]) or s.wing or s.m['speed']>=20
        toad='toad' in s.name
        d=r.randint(11,14)
        y=r.randint(3,6) if jump else r.randint(5,min(8,d-3))
        x=r.randint(9,11)
        if s.wing:s.wingpair(7,y+2)
        c.oval(r.randint(3,5),y,r.randint(7,9),6,s.base,s.sh)
        c.oval(7,y+2,5,4,s.hi)
        if jump:
            s.tube([(1,r.randint(11,14)),(4,y+5),(2,y+3),(6,y+2)],3)
            s.tube([(8,y+3),(10,y+5),(13,d-1)],2)
            c.box(13,d-2,2,3,s.hi)
            s.notes.append('leaping frog')
        else:
            a=r.randint(1,4)
            c.oval(a,y+1,6,5,s.base,s.sh)
            c.path(s.hi,a+1,y+2,a+3,y+2,a+4,y+4)
            c.path(s.base,a+1,y+4,a,d,a+3,d)
            c.dot(a+4,d,s.hi)
            for u in (r.randint(7,9),r.randint(11,13)):
                c.line(u-1,y+3,u,d,s.base)
                c.box(u-1,d,3,1,s.hi)
            s.notes.append('squatting toad' if toad else 'folded frog thighs')
        if toad or s.has('speck|leopard|poison|curare'):
            for u,v in ((5,y+2),(7,y+1),(4,y+4),(6,y+3)):
                c.dot(u,v,s.trim if s.trim!=s.hi else s.sh)
            s.notes.append('spotted back')
        s.muzzle(x,y,'frog')
        if s.has('horn'):c.line(x-1,y-1,x-2,y-3,'O')

    def runner(s,kind):
        c,r=s.c,s.r
        rex=kind=='rex'
        x=r.randint(9,11)
        y=r.randint(3,5)
        a=r.randint(5,7)
        b=r.randint(7,9)
        s.tube([(1,r.randint(4,10)),(3,b),(a,b),(x-1,y),(x,y)],4 if rex else 3,2)
        c.oval(a-2,b-1,6,4,s.base,s.sh)
        if s.wing or kind=='pterosaur':
            s.wingpair(a+1,b)
        if kind=='pterosaur':
            c.path(s.base,x,y,x-3,1,x-2,y)
            c.line(x,y+1,14,y+1,'X')
            c.line(a,b,a-3,b+2,s.sh)
            c.dot(a-4,b+2,'O')
        else:
            for j in (-1,1):
                u=a+j*r.randint(1,3)
                h=r.randint(11,14)
                v=u+r.choice((-1,0,1))
                s.tube([(a,b+1),(u,b+2),(v,h),(v+2,h)],2)
                c.dot(v+2,h,'O')
                if not rex:c.dot(v+2,h-1,'O')
            c.oval(a-1,b,4,3,s.base)
            c.line(a,b,a+1,b+1,s.hi)
            c.path(s.base,x-1,y+3,x+1,y+4,x+2,y+3)
            c.dot(x+3,y+3,'O')
        s.muzzle(x,y,'rex' if rex else 'plain')
        s.notes.append({'rex':'deep jaws and short forearms','raptor':'raised sickle claws',
                        'pterosaur':'crested flying reptile'}[kind])

    def gecko(s):
        """Top view for wall-clingers and low, splay-legged amphibians."""
        c,r=s.c,s.r
        x=r.randint(6,9)
        y=r.randint(3,4)
        left=r.choice((-1,1))
        w=4 if s.heavy else 3
        tail=x+left*r.randint(3,5)
        s.tube([(tail,r.randint(9,13)),(tail-left,14),(x,12),(x,7)],w,2)
        if s.wing:
            c.oval(2,5,12,5,s.sh)
            c.line(2,6,13,6,s.hi)
        for j in (-1,1):
            for k in (-1,1):
                u=x+j*r.randint(4,5)
                v=7+k*r.randint(3,5)
                c.path(s.base,x,7+k*2,x+3*j,7+k,u,v)
                c.line(u-1,v,u+1,v,s.hi)
                c.dot(u,v+k,s.base)
        c.oval(x-w//2,4,w+1,7,s.base,s.sh)
        c.box(x,5,1,5,s.hi)
        if 'NOHEAD' not in s.f:
            c.oval(x-2,y-2,5,4,s.base,s.sh)
            c.box(x-1,y-2,3,1,s.hi)
            if s.eyed:
                for j in (-1,1):
                    c.dot(x+j*2,y-1,'A')
                    c.dot(x+j*2,y,'N')
        s.notes.append('overhead view with splayed toes')

    def crawler(s,kind):
        c,r=s.c,s.r
        d=r.randint(11,14)
        h=3 if kind in ('croc','newt') else r.randint(4,5)
        x=r.randint(8,9) if s.mouth else r.randint(9,11)
        y=d-h
        u=r.randint(4,6)
        isdog=kind in ('hound','squirrel')
        longneck=kind=='sauropod'
        shell=kind=='turtle'
        if kind=='croc':
            x=9
            y=min(y,10)
        if kind=='chameleon':
            x=9
            c.stamp(1,y-2,'.XXX./XZZZX/XZXZX/XZ..X/.XXXX',s.base+s.sh+s.hi)
            c.line(5,y,u,y,s.base)
        elif kind=='squirrel':
            c.oval(1,2,5,8,s.base,s.sh)
            c.path(s.hi,2,5,3,4,4,5,3,8,u,y)
        elif shell:
            c.line(2,y+1,u,y,s.sh)
        else:
            tail=r.randint(1,4)
            tip=r.randint(max(1,y-6),min(13,y+2))
            s.tube([(1,tip),(tail,y+r.randint(-2,2)),(u,y),(x,y)],2 if isdog else 3,2)
            if kind=='ankylosaur':
                c.oval(1,tip-1,3,3,s.trim,s.sh)
        if 'NOLIMBS' not in s.f:
            for j in (-1,1):
                a=u if j<0 else x-1
                z=d-r.randint(0,2)
                v=min(13,a+j*r.randint(1,3))
                c.line(a,y,v,z,s.sh)
                c.dot(v+1,z,s.sh)
                b=a+r.choice((-1,0,1))
                s.tube([(a,y+1),(b,y+2),(b-j,d),(b-j+1,d)],2)
                c.dot(b-j+1,d,s.hi)
        if s.wing:s.wingpair(8,y)
        c.oval(u-1,y-h//2,x-u+3,h,s.base,s.sh)
        c.box(u,y-1,x-u,2,s.base)
        c.line(u,y-1,x-2,y-1,s.hi)
        if shell:
            size=r.randint(7,9)
            z=r.randint(4,6)
            c.oval(x-size+1,y-z+2,size,z,s.base,s.sh)
            c.box(x-size+1,y+1,size,1,s.hi)
            c.path(s.sh,x-5,y-2,x-4,y,x-2,y,x-1,y-2)
            c.line(x-4,y-1,x-4,y-z+2,s.hi)
            s.notes.append('domed shell and scutes')
        elif kind in ('stegosaur','sail','iguana','ankylosaur','spiny') or s.has('dragon|basilisk'):
            for i in range(3,x,2):
                h2=(5-abs(i-7)//2) if kind in ('sail','stegosaur') else r.randint(1,3)
                top=max(1,y-1-h2)
                c.line(i,y-1,i-1,top,s.trim)
                c.line(i+1,y-1,i,top+1,s.base)
                if kind=='sail':
                    c.line(i+1,y-2,i+1,top+1,s.sh)
            s.notes.append('raised dorsal plates')
        elif kind=='newt':
            c.line(u,y,x-1,y,s.trim)
            s.notes.append('smooth striped back')
        if s.m.get('_wild'):s.m['_wild'].crest(c,x,y,kind)
        if longneck:
            z=r.randint(2,4)
            s.tube([(x-1,y),(x-2,y-2),(x-1,z),(x+1,z)],3)
            x,y=x+1,z
            s.notes.append('long arched neck')
        elif isdog:
            y-=2
            c.line(x,y,x-1,y+2,s.base)
            c.line(x-1,y,x-2,y-2,s.sh)
            c.dot(x,y-1,s.hi)
            s.notes.append('upright ears')
        else:
            y=max(2,y-r.randint(0,2))
            c.line(x-1,y+2,x,y,s.base)
        if kind=='triceratops':
            c.oval(x-4,y-3,4,6,s.trim,s.sh)
            c.line(x-2,y-2,x,y,s.hi)
            s.muzzle(x,y,'horn')
            c.line(x+2,y,min(14,x+3),y-1,'O')
            s.notes.append('frill and nose horn')
        else:
            s.muzzle(x,y,'croc' if kind=='croc' else 'horn' if s.has('dragon turtle|yunicor') else 'plain')
        if kind=='chameleon':
            c.path('U',x+2,y+2,13,y+2,14,y+1)
            s.notes.append('curled tail and tongue')
        elif kind=='croc':
            c.box(11,y,4,2,s.base)
            c.box(11,y+2,4,1,s.sh)
            c.dot(14,y-1,s.hi)
            c.dot(12,y+2,'O')
            c.dot(14,y+2,'O')
            s.notes.append('long crocodile snout')
        s.notes.insert(0,kind)

    def hydra(s):
        c,r=s.c,s.r
        heads=6 if s.has('six-headed') else max(3,min(6,s.att.count('BITE')))
        b=r.randint(10,12)
        s.tube([(1,r.randint(10,13)),(5,b+1),(10,b),(13,b+1)],3,2)
        c.oval(4,b-2,8,5,s.base,s.sh)
        anchors=[(2,6),(4,2),(8,2),(12,3),(13,7),(7,6)]
        for i,(x,y) in enumerate(anchors[:heads]):
            y+=r.randrange(2)
            u=r.randint(6,9)
            s.tube([(u,b),(x+(-1 if x>=7 else 1),y+2),(x,y)],2)
            c.box(x-1,y-1,3,2,s.base)
            c.dot(x,y-1,'H' if s.mouth else 'N')
            c.dot(x-1 if x<7 else x+1,y,s.flash if s.mouth else s.hi)
        s.notes.append(str(heads)+' heads on fanned necks')

    def snail(s):
        c,r=s.c,s.r
        v=r.randint(9,11)
        s.tube([(1,v+2),(9,v+2),(12,v),(12,v-2)],3,2)
        size=r.randint(7,10)
        c.oval(11-size,v+2-size,size,size,s.base,s.sh)
        u=12-size
        c.path(s.hi,u,v,u,v-4,u+2,v+3-size,8,v+3-size,9,v-3,9,v-2,6,v-1,5,v-3,7,v-4)
        y,z=r.randint(2,6),r.randint(3,7)
        c.line(12,v-2,11,y,s.base)
        c.line(13,v-2,14,z,s.base)
        c.dot(11,y,'N')
        c.dot(14,z,'N')
        s.notes.append('spiral shell and eyestalks')

    def ring(s):
        c,r=s.c,s.r
        a=r.randint(2,4)
        b=r.randint(10,12)
        path=[(10,5),(b+1,7),(b,11),(8,13),(4,12),(a,9),(a,5),(5,3),(8,3)]
        s.tube(path,3,2,4)
        s.muzzle(8,3,'snake')
        s.notes.append('tail-biting ring')

    def machine(s):
        c,r=s.c,s.r
        v=r.randint(9,11)
        if s.has('roomba|roomer sweeper'):
            w,h=r.randint(8,13),r.randint(5,8)
            c.oval(13-w,v-4,w,h,s.sh)
            c.oval(13-w,v-5,w,h-1,s.base,s.hi)
            c.oval(r.randint(4,8),v-4,4,3,s.sh)
            c.dot(11,v-3,s.trim)
            a=15-w
            c.line(a,v+h-5,1,v+3,'P')
            c.line(a,v+h-5,a+2,v+3,'P')
            if r.randrange(2):c.line(10,v-4,11,v-r.randint(6,8),'P')
            s.notes.append('round sweeper with brush')
        else:
            h=r.randint(3,5)
            c.box(2,v-2,12,3,s.base)
            c.box(r.randint(3,5),v-h-2,7,h,s.base)
            c.box(6,v-h-1,2,h-1,'P')
            c.box(9,v-h-1,2,h-1,'Z')
            c.box(13,v-2,2,2,'H')
            for x in (3,r.randint(9,11)):
                c.oval(x,v-1,3,4,'A')
                c.dot(x+1,v+1,'P')
            s.notes.append('low wheeled cab')

    def crab(s):
        c,r=s.c,s.r
        y=r.randint(6,8)
        for j in (-1,1):
            x=7 if j<0 else 8
            for i in range(3):
                u=x+j*(3+i)
                c.path(s.base,x+j,y+i,u,y+2+i,u+j,y+4+i)
                c.dot(u+j,y+4+i,s.hi)
            p=x+5*j
            z=r.randint(2,4)
            c.line(x,y+1,p,z+2,s.sh)
            c.oval(p-1,z-1,3,4,s.base)
            c.box(p,z-1,1,2,'M')
            c.dot(p+j,z-1,s.hi)
        c.oval(4,y-2,8,6,s.base,s.sh)
        c.box(6,y-1,4,1,s.hi)
        if s.eyed:
            for x in (6,9):
                c.box(x,y-3,1,2,'A')
                c.dot(x,y-3,'N')
        if 'ARMOR' in s.gear:c.box(5,y+1,6,1,'P')
        s.notes.append('broad crab shell and two pincers')

    def ball(s):
        c,r=s.c,s.r
        x=r.randint(6,9)
        y=r.randint(6,9)
        if s.wing:s.wingpair(x,y)
        s.tube([(14,3),(13,y),(x,12),(x-3,y+2)],2,2)
        c.oval(x-4,y-4,9,9,s.base,s.sh)
        c.path(s.hi,x-3,y,x-2,y-2,x+1,y-3)
        if s.eyed:
            s.eye(x+2,y)
            c.line(x+1,y+2,x+3,y+1,s.sh)
        else:
            c.path(s.sh,x-2,y-3,x+2,y+2,x+2,y-2,x-2,y+1)
        s.notes.append('round body with a lashing tendril')

    def bookworm(s):
        c,r=s.c,s.r
        y=r.randint(8,10)
        x=r.randint(5,10)
        s.tube([(2,y-1),(4,y),(x,y),(x-1,5),(x,3),(x+1,3)],3,2,3)
        s.muzzle(x+1,3,'plain')
        c.box(3,y,10,4,'J')
        c.box(4,y+1,9,2,'O')
        c.line(4,y+2,12,y+2,'Q')
        c.box(r.randint(5,10),y+1,1,4,'D')
        s.notes.append('ringed worm rearing over a book')

    def choose(s):
        family=s.m['family']
        if s.has('crab'):return s.crab()
        if s.has('moyatto ball|entangled ball|spherical buoy'):return s.ball()
        if s.has('bookworm'):return s.bookworm()
        if s.has('hydra|six-headed'):return s.hydra()
        if s.has('snail|mollush|hugemoll'):return s.snail()
        if s.has('ouroboros|regeneboros'):return s.ring()
        if s.has('roomba|roomer sweeper|o-p-e-l|^iveco$|^long car$|^schmidt$'):return s.machine()
        if s.form=='hound' or s.has('clock wolf|brace wolf|squirrel'):
            return s.crawler('squirrel' if s.has('squirrel') else 'hound')
        if family=='worm' and (s.form=='wyrm' or s.has('dragon worm|frostwurm|great.+wyrm')):
            return s.snake(True)
        if family=='lizard':
            if s.form=='tyrannosaur' or s.has('tyrannosaur|t-rex'):return s.runner('rex')
            if s.has('pteranodon|pterodactyl|archaeopteryx'):return s.runner('pterosaur')
            if s.has('raptor|deinonychus|compsognathus|dromiceiomimus|nothronychus'):return s.runner('raptor')
            if s.form=='turtle' or s.has('koopa|troopa|hamtle'):return s.crawler('turtle')
            if s.form=='frogman' or s.has('toadsavage|toad villager|toad guard'):return s.walker(True)
            if s.form in ('frog','horned toad'):return s.frog()
            if s.has('croc|gator'):return s.crawler('croc')
        if 'HUMANOID' in s.f or s.has('archer|sniper|bowman|snakeman|armed snake|armviper|salamander|worm that walks'):
            return s.walker()
        if family=='worm':return s.worm()
        if family=='snake' or 'NOLIMBS' in s.f:return s.snake()
        if s.has('fire lizard|ice lizard|lightning lizard|blizzard lizard'):return s.crawler('spiny')
        if s.form in ('chameleon','triceratops'):return s.crawler(s.form)
        for pattern,body in [('brontsaurus|diplodocus','sauropod'),('dimetrodon','sail'),
                             ('steganosaurus|stegosaurus|kentro','stegosaur'),
                             ('ankylo','ankylosaur'),('iguana|komodo','iguana')]:
            if s.has(pattern):return s.crawler(body)
        if s.has('gecko|geggo|ambystoma|cling') or 'CLING' in s.f or (not s.mouth and s.r.randrange(5)==0):return s.gecko()
        if s.form=='newt' or s.has('newt|twen|nuut|dwen'):return s.crawler('newt')
        return s.crawler('spiny' if s.has('spiny') or s.heavy and s.r.randrange(3)==0 else 'lizard')


EDGE=[i for i in range(256) if i%16 in (0,15) or i//16 in (0,15)]

def draw(m,attempt):
    study=Study(m,attempt)
    study.choose()
    # Reserve the perimeter for the outline. Fold a toe or tail tip back
    # towards its extremity if the last step reached a boundary.
    p=study.c.p
    for i in EDGE:
        if p[i]=='M':continue
        j=min(14,max(1,i%16))+16*min(14,max(1,i//16))
        if p[j]=='M':p[j]=p[i]
        p[i]='M'
    study.c.outline()
    return study.c.tile(),', '.join(study.notes)
