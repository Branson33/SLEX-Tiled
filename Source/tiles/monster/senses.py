"""Word-level drawing vocabulary for 6.4–6.6. The generator cannot select
a costume from an incidental substring or random text. Recorded personal
names are excluded by stable identity before these rules are evaluated."""
import re
from .paws import Canvas,colors,rng,ANSI,TONES
from . import myths

def words(name):
    return frozenset(re.findall(r"[a-z0-9]+",name.casefold()))
def vocabulary(m):
    return frozenset() if 'M5_JONADAB' in m['flags'] else words(m['name'])
def royal(m):
    return bool(vocabulary(m)&{'king','queen','emperor','empress','prince','princess','monarch','deepking','lichking','royal'})
def private(m):
    return (m['phase'] not in (4,5,6) or 'G_UNIQ' in m['generation'] or 'M2_PNAME' in m['flags']
            or m['sound'] in ('MS_BOSS','MS_LEADER','MS_RIDER','MS_NEMESIS')
            or bool({'boss','miniboss','bossatrice','legacy'} & words(m['name']))
            or any(c.isupper() for c in m['name']))
def clip(v,l=1,r=14):return min(r,max(l,v))

FX=[('fire flame flaming fiery lava burning ember','AD_FIRE','DCH'),
    ('frost ice cold snow icy frozen blizzard','AD_COLD','PZN'),
    ('shocking static electric lightning thunder','AD_ELEC','BHN'),
    ('poison toxic acid corrosive noxious','AD_ACID AD_DRST','FGH'),
    ('death drain dark shadow void nether','AD_DRLI AD_DETH','STI'),
    ('water mist rain steam ocean sea','AD_WATR','VBZ'),
    ('blood bleeding vampire','AD_VAMP','YDU'),
    ('sleep dream confusion hypnotic','AD_SLEE AD_CONF','STU')]
class Detail:
    def __init__(self,m,attempt):
        self.m=m;self.f=m['family'];self.shape=m['form']['shape']
        self.w=vocabulary(m);self.flags=set(m['flags'])
        self.c=Canvas();self.r=rng(m,attempt);self.n=self.r.randint;self.pick=self.r.choice
        self.b,self.s,self.h,self.a=colors(m)
        if self.b in 'AJES':self.s,self.h={'A':('R','Q'),'J':('R','K'),'E':('S','B'),'S':('A','T')}[self.b]
        self.pal=self.b+self.s+self.h
        self.medium=1 if m['size']>=3 else -1 if m['size']<=1 else 0
        self.hits={i[0] for i in m['attacks']};self.effects={i[1] for i in m['attacks']}
        self.eye='H' if self.b not in 'NHOGXL' else 'D'
        self.eyed='M1_NOEYES' not in self.flags and 'M1_NOHEAD' not in self.flags
        self.legs='M1_NOLIMBS' not in self.flags
        self.fx=next((p for w,a,p in FX if self.has(w)),None)
        if not self.fx:self.fx=next((p for w,a,p in FX if self.effects.intersection(a.split())),self.pal)
    def has(self,phrase):return bool(self.w.intersection(phrase.split()))
    def finish(self,note):
        c=self.c
        if self.b in 'AERSJ':
            p=c.p[:]
            for i,z in enumerate(p):
                if z==self.b and i>=16 and p[i-16]=='M' and p[i-1] in ('M',self.b):
                    c.p[i]=self.h
        c.outline()
        return c.tile(),note.rstrip(' .')+'.'
    def glint(self,x,y):
        if self.eyed:
            self.c.dot(x,y,'A');self.c.dot(x-1,y,self.eye)
    def glyph(self,x,y,metal=False):
        c=self.c
        c.stamp(x-1,y-1,self.pick(('.Z./YXY/.Y.','Z.Y/.X./.Y.','ZY./.X./.YZ','YYZ/.X./.Y.', '.ZY/YX./.YZ')),'XPN' if metal else self.fx)
    def arc(self,x,y,t,dy=1):
        c=self.c;u=self.n(1,3);v=self.n(1,2)
        for i,col in enumerate(self.fx):
            c.path(col,x,y,clip(x+u*t),clip(y+dy-i),clip(x+(u+v)*t),clip(y+2*dy-i))
    def foot(self,x,y,t):
        c=self.c;k=clip(x+self.n(-2,2));ex=clip(k+t*self.n(1,3));ey=self.n(max(y+1,12),15)
        c.path(self.s,x,y,k,y+2,ex,ey,clip(ex-1),ey)
        c.line(x-1,y,k-1,clip(y+2),self.b);c.dot(clip(ex-2),ey,self.h)

def drake(d):
    c=d.c;n=d.n;b,s,h=d.pal
    baby=d.has('baby infant young hatchling tiny wee little')
    aged=d.has('ancient great elder elderling venerable old colossal')
    size=-1 if baby else 1 if aged else d.medium
    w=n(6,8)+size;y=n(8,10);x=n(7,9)
    marine=d.shape=='seadragon' or d.has('sea aquatic water')
    hydra=d.shape=='hydra' or d.has('hydra')
    # Tapered tail goes behind the far legs. The end can be forked, finned or spined.
    tx=n(11,14);ty=n(4,12)
    c.path(s,x,y+1,12,clip(y+3),14,y+1,tx,ty)
    c.path(b,x,y,12,y+2,13,y+1,tx,ty)
    if marine:c.stamp(tx-2,ty-1,'X.Z/.XY/X..',d.pal)
    elif aged or 'AT_STNG' in d.hits:c.path(h,tx-1,ty+1,tx,ty,tx-1,ty-2)
    if d.legs and not marine:
        d.foot(x+2,y+1,1);d.foot(x-2,y+1,-1)
    elif marine:
        c.path(h,x+2,y,x+1,y+4,x-2,y+3)
    wing='M1_FLY'in d.flags or d.has('winged wyvern') or d.shape=='wyvern'
    if wing:
        tip=n(9,13);top=n(1,4)+int(baby);far=clip(tip+n(1,4));low=n(5,8)
        for xx in range(x,far+1):
            u=round((top-y)*(xx-x)/max(1,tip-x))+y if xx<=tip else round((low-top)*(xx-tip)/max(1,far-tip))+top
            v=round((low-y)*(xx-x)/max(1,far-x))+y-int(xx%3==0)
            c.line(xx,u,xx,max(u,v),s if xx%3 else b)
        c.path(h,x,y,tip,top,far,low)
        c.line(tip,top+1,tip-2,low,b);c.dot(tip,top-1,'O')
    else:
        for xx in range(x-2,x+3,2):c.line(xx,y-1,xx+1,y-n(3,5),h)
    c.oval(x-w//2,y-2,w,n(4,5)+int(aged),b,s)
    c.line(x-2,y-1,x+1,y-1,h)
    for xx in range(x-1,x+3,2):c.dot(xx,y+1,s)
    if 'M1_NOHEAD' in d.flags:return d.finish('A headless drake with a low spine and hooked tail')
    if hydra:
        count=next((i for i,word in enumerate('zero one two three four five six seven eight nine ten'.split()) if word in d.w),3)
        # Head clusters stand for counts too large to separate at native size.
        for j in range(min(count,5)):
            hx=2+round(j*11/max(1,min(count,5)-1));hy=n(1,4)+(j%2)*2
            c.path(s,x,y,hx+1,hy+3,hx,hy)
            c.path(b,x-1,y,hx,hy+3,hx-1,hy)
            c.stamp(hx-1,hy,'ZXX/XXY/O..',d.pal);d.glint(hx+1,hy)
        return d.finish('Hydra with staggered necks and a fan of small fanged heads')
    hx=n(3,5);hy=n(4,7) if baby else n(3,6)
    kx=n(4,7);ky=(y+hy)//2+1
    for dx,col in ((1,s),(0,b),(-1,h)):
        c.path(col,x-1+dx,y+1,kx+dx,ky,hx+dx,hy)
    if aged or d.has('horned great'):
        c.line(hx,hy-1,hx+2,hy-3,'O')
        c.line(hx+1,hy,hx+3,hy-2,h)
    elif not baby:c.line(hx,hy,hx+1,hy-2,h)
    if baby:
        c.stamp(hx-2,hy-1,'.ZZX/XXXX/XYXY',d.pal)
    else:
        c.stamp(hx-3,hy-1,'..ZZXX/.ZXXXY/XXXYX./.O.O..',d.pal)
        c.line(hx-2,hy+3,hx+1,hy+2,s)
    d.glint(hx+1,hy)
    if royal(d.m):c.stamp(hx-2,hy-3,'X.X.X/.XXX.','X')
    if 'AT_BREA'in d.hits and hx>=4 and not baby:
        c.stamp(hx-4,hy+1,'XY./.YZ/XY.',d.fx)
    if d.shape=='mantidragon':
        c.path(h,6,9,4,12,2,10,3,9)
    return d.finish(('Short-snouted hatchling' if baby else 'Horned elder drake' if aged else 'Long-jawed drake')+
                    (' with a ribbed wing' if wing else ' with a row of spines')+
                    (' and a finned tail' if marine else ' and a hooked tail'))

def fungus(d):
    c=d.c;n=d.n;b,s,h=d.pal;f=d.shape
    if f=='fungus' and 'M5_JONADAB' in d.flags:f=d.pick(('fungus','mold','patch','spore','stalk','growth','wort','colony','lichen'))
    if f in ('mushroom','shrieker','mushroom patch') or d.has('mushroom'):f='mushroom'
    y=n(11,14);x=n(5,10)
    def root(ex,ey):
        tx=clip(ex+n(-4,4));ty=clip(ey+n(1,3))
        c.path(s,ex,ey,tx,ty,clip(tx+n(-2,2)),ty)
    for i in range(n(2,5)):root(x,y-1)
    if f in ('mushroom','fungus','shrieker','stalk','force fungus','warp fungus'):
        for i in range(1 if f=='stalk' else n(1,3)):
            u=clip(x+n(-2,2),4,11) if i==0 else n(2,5) if i==1 else n(10,13)
            ht=n(5,9) if i==0 else n(2,5)
            v=clip(y-ht,3,11)
            bend=clip(u+n(-2,2))
            for off,col in ((1,s),(0,b),(-1,'O' if i==0 else h)):
                c.path(col,x+off,y,bend+off,v+ht//2,u+off,v)
            if f=='stalk':
                c.oval(u-2,v-2,5,5,b,s);c.line(u-1,v-1,u+1,v-1,h)
                for t in (-1,1):
                    ex=clip(bend+t*n(3,5))
                    c.path(b,bend,y-3,ex,v+2,ex,v-1)
                    c.oval(ex-1,v-1,3,3,h)
            elif f=='warp fungus':
                c.path(b,u,v+1,u-3,v,u-2,v-2,u+1,v-3,u+3,v-1,u+1,v+1)
                c.path(h,u-3,v,u-2,v-2,u+1,v-3);c.dot(u,v,d.a)
            else:
                rad=(n(3,5) if f!='fungus' else n(2,4)) if not i else n(1,3)
                if f=='force fungus':
                    for t in (-1,1):c.path(d.a,u,v,clip(u+rad*t),v-1,clip(u+rad*t),v-3)
                    rad=2
                top=n(1,3)
                c.oval(u-rad,v-top,2*rad+1,top+2,b)
                c.line(u-rad,v+1,u+rad,v+1,s)
                for xx in range(u-rad+1,u+rad,2):c.dot(xx,v+1,'Q' if i else 'O')
                c.line(u-1,v-top,u+1,v-top,h)
                c.dot(u-rad+1,v,h);c.dot(u+1,v,d.a)
        note={'stalk':'Forked stalks with round fruiting heads','warp fungus':'Spiral caps on winding stems','force fungus':'A horned cup around the fruiting head','mushroom':'Wide mushroom cap with a pale ribbed underside'}.get(f,'Crooked stems with bright cap spots and gill lines')
    elif f in ('spore','colony','growth','wort'):
        number={'spore':1,'colony':n(3,6),'growth':n(2,4),'wort':n(3,5)}[f]
        for j in range(number):
            u=n(4,11) if j==0 else n(2,13);v=n(4,8) if j==0 else n(4,11)
            rad=n(3,5) if f=='spore' else n(1,3)
            c.path(s,x,y,u+1,v+2,u,v)
            c.path(b,x-1,y,u,v+2,u,v)
            if f=='wort':
                c.path(b,u,v,u+n(-2,2),v-3,u+2,v-1,u,v)
                c.dot(u,v-1,h)
            else:
                c.oval(u-rad,v-rad,rad*2+1,rad*2+1,b,s)
                c.line(u-rad+1,v-1,u,v-rad+1,h)
                c.dot(u+1,v,d.a);c.dot(u,v+1,s)
                if f=='spore':
                    for t in (-1,1):
                        cx=clip(u+t*rad);ey=clip(v+n(-4,4))
                        c.line(cx,v,clip(cx+t*2),ey,b)
                        c.dot(clip(cx+t*2),ey,h)
        note={'spore':'Bristles on a single round spore sac','colony':'Interlocking pods on a shared root','growth':'Budding nodules on an angled stem','wort':'Folded leaf tips in a fan'}[f]
    else:
        u=n(3,6);v=n(9,13);y=n(9,13)
        c.line(u,y,v,y,s)
        for j in range(u-1,v+2):
            end=clip(j+n(-2,2))
            top=y-n(1,5)
            if f in ('warp patch','force patch'):top-=abs(x-j)//2
            c.line(j,y,end,top,b);c.dot(end,top,h)
            if f in ('lichen','mold'):c.oval(end-1,top-1,3,3,b);c.dot(end-1,top-1,h)
            if f=='force patch':c.dot(end,top+1,d.a)
            if f=='warp patch':c.line(end,top,clip(end+2),top-2,d.a)
            if j%3==1:root(j,y)
        note={'mold':'Soft tufts on an irregular bed','lichen':'A branching crust of overlapping lobes','force patch':'Spikes with a bright inner rim','warp patch':'A mat with outward curling tendrils'}.get(f,'Tapered fronds spreading over a low bed')
    if 'AT_TENT' in d.hits:
        c.path(h,x,y,2,y-1,1,y-4,2,y-5)
    if d.effects-{'AD_PHYS','AD_COLD'}:d.glyph(x,y-1)
    return d.finish(note)
