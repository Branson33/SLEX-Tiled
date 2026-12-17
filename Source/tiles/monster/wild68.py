"""Fauna refinements in native pixel coordinates.

Each anatomy has its own contact points. Elbow, fin, neck and scute details
are applied while the underlying layers are still open, before keylining.
"""
import re
from . import chitin, wolves, claws, wings, reptiles, water
from .paws import Canvas, colors, rng, ANSI
from .senses import vocabulary

BANK={'ant':chitin,'xan':chitin,'dog':wolves,'feline':wolves,
      'quadruped':claws,'rodent':claws,'bat':wings,'spider':wings,
      'snake':reptiles,'lizard':reptiles,'worm':reptiles,'eel':water,'flyfish':water}
ENERGY=[('AD_FIRE AD_LAVA','fire lava fiery firefly flame','DCH'),
        ('AD_COLD','ice iced icy cold frost freezing','EBZ'),
        ('AD_ELEC','lightning thunder electric spark','BHN'),
        ('AD_DRST AD_POIS AD_ACID AD_DRDX','poison toxic venom acid','VFG'),
        ('AD_DRLI AD_BLEE','blood vampire','YDU'),
        ('AD_SLEE AD_CONF','dream sleep','STU')]
def limit(x):return min(14,max(1,x))

class Ink:
    def __init__(self,m,j):
        self.r=rng(m,131072+j)
        self.step=self.r.choice((-1,0,1))
        self.m=m
        self.w=vocabulary(m)
        self.f=set(m['flags'])
        self.att={a[0] for a in m['attacks']}
        self.dam={a[1] for a in m['attacks']}
        self.b,self.s,self.h,self.a=colors(m)
        if self.b=='A':self.b,self.s,self.h='R','A','Q'
        if self.b=='J':self.s,self.h='Y','X'
        self.energy=next((pal for dm,nm,pal in ENERGY if self.dam.intersection(dm.split()) or self.w.intersection(nm.split())),None)
        self.mark=''
    def inlay(self,c,x,y,ink):
        if c.get(x,y) in (self.b,self.s,self.h) and c.get(x,y) not in 'AM':c.dot(x,y,ink)
    def shell(self,c,x,y,w,h,k,dorsal):
        """Follow the slope of the wing covers or the rings of a gaster."""
        b,s,l=self.b,self.s,self.h
        u,v=x+w//2,y+h//2
        if self.w.intersection(['healing','rainbow']) or self.att.intersection(['AT_BOOM','AT_EXPL']):return
        if dorsal and k=='beetle' and w>=7:
            for d in (-1,1):
                for i in range(1,max(2,h-4),2):
                    self.inlay(c,u+2*d,y+2+i,l if d<0 else s)
                    self.inlay(c,u+d,y+3+i,s)
            self.mark='paired grooves along the wing covers'
        elif self.energy and k not in ('bee','wasp') and w>=5:
            for a in (-1,0,1):
                tx,ty=(u+a,v+abs(a)) if dorsal else (u+abs(a),v+a)
                self.inlay(c,tx,ty,self.energy[2-abs(a)])
            self.mark='a bright chevron across the shell'
        elif k not in ('bee','wasp','roach','louse','termite'):
            if dorsal:
                for q in range(y+2,y+h-1,3):
                    self.inlay(c,u-1,q,l);self.inlay(c,u,q,s);self.inlay(c,u+1,q-1,s)
            elif h>=4:
                q=u+self.step
                self.inlay(c,q,v-1,l);self.inlay(c,q+1,v,s);self.inlay(c,q,v+1,s)
                self.inlay(c,q-1,v+1,b)
        if 'M1_THICK_HIDE' in self.f and not dorsal and y>2:
            dx=self.r.choice([-1,1])
            c.path(s,u,y+1,u+dx,y-1,u+dx,y-2)
            c.dot(u+dx,y-2,l)
            self.mark='an upturned ridge on the abdomen'
    def fur(self,c,x,y,u,v,width,k):
        """Shade the upper haunch and separate the belly from the back leg."""
        if self.w.intersection(['striped','tabby','cheetah','leopard','spotted']) or k in ('tiger','hyena'):return
        if width>=2:
            for a,d in [(-1,-1),(0,-2),(1,-2)]:self.inlay(c,u+a,v+d,self.h)
            self.inlay(c,u-1,v,self.s)
            self.inlay(c,u+1,v+1,self.s)
        if k in ('wolf','fox','jackal') or self.w.intersection(['shaggy','fur','fluffy','winter']):
            ear=self.r.choice((2,3))
            z=limit(y-width-1)
            c.path(self.s,x+1,y-1,x+2,z,x+ear,z-1,x+ear,z+1)
            c.line(x+1,z,x+ear,z-1,self.h)
            c.dot(x+ear-1,z+1,self.b)
            self.mark='a lifted ridge of neck fur'
        elif k in ('hound','cat') and self.w.intersection(['house','police','doggy','collared','trained','guard','pet','show']):
            c.path('K',x,y-1,x+1,y,x,y+1,x-1,y+1)
            c.dot(x,y,'X');c.dot(x-1,y+2,'H')
            self.mark='a brass tag on a collar'
        elif k in ('cat','panther','lynx'):
            self.inlay(c,x+2,y,self.h)
            self.inlay(c,x+3,y,self.s)
            self.inlay(c,x+3,y-1,self.h)
    def pelt(self,c,front,shoulder,back,hip,top,k,hoof):
        """Keep feet, ear edges and the base of the tail separate."""
        if k in ('rat','mouse','marmot','rabbit','mole','weasel','brush mouse'):
            for x in range(front+1,back+1):
                self.inlay(c,x,hip+1,'O' if k in ('mouse','rabbit') else self.h)
            self.inlay(c,back-2,hip,self.s)
            if self.w.intersection(['diseased','plague','rabid','sewer']):
                self.inlay(c,back,hip,self.a)
                self.inlay(c,back-2,hip-1,self.a)
            elif k in ('rat','mouse','rabbit'):
                self.inlay(c,back-1,top+1,self.h)
                self.inlay(c,back,top+1,self.h)
        if k in ('bear','beast','boar','hound','bovine'):
            if self.m['size']>=3 or self.att.intersection(['AT_BUTT','AT_HUGS']):
                tx=limit(front+2)
                hump=limit(top-self.r.choice((1,2)))
                c.path(self.b,front,shoulder,tx,hump,tx+2,top,tx+1,hip)
                c.path(self.h,tx-1,hump+1,tx,hump,tx+1,hump)
                c.dot(tx+1,hump+1,self.b)
                self.mark='a raised shoulder hump'
        if k in ('rhino','elephant','hippo','bear','bovine','beast'):
            for i in range(2,5):
                self.inlay(c,front+i//3,top+i,self.s)
                self.inlay(c,front+1+i//3,top+i,self.b)
            self.inlay(c,back-1,hip-1,self.h)
        elif hoof:
            self.inlay(c,front+1,shoulder,self.h)
            self.inlay(c,front+2,shoulder,self.s)
            self.inlay(c,back-1,hip+1,self.h)
    def weave(self,c,mid,top,w,h,web,fur):
        if h>=5 and w>=5:
            for dx in (-1,1):
                self.inlay(c,mid+dx,top+2,self.s)
                self.inlay(c,mid+dx,top+3,self.h)
                if h>=7:self.inlay(c,mid+dx,top+4,self.s)
        if web and top>=4 and 'funnel' not in self.w:
            reach=self.r.randint(2,min(mid-1,14-mid))
            c.path('Q',mid-reach,0,mid,top,mid+reach,0)
            c.path('O',mid-reach//2,top//2,mid,top//2+1,mid+reach//2,top//2)
            self.mark='radiating silk threads'
        elif fur and w>=6:
            for dx in (-2,2):
                c.dot(mid+dx,top,'A');c.dot(mid+dx,top+1,self.h)
    def keel(self,c,y,low,gaunt,vampire):
        if low-y>=2:
            c.path('Y' if vampire else self.s,6,y+1,7,y+2,9,y+1)
            c.dot(7,y+1,'D' if vampire else self.h)
        if low<=11 and not gaunt and 'AT_STNG' not in self.att:
            x=7+self.step
            if 'M1_NOLIMBS' not in self.f:
                c.path(self.b,6,low-1,x,low+2,9,low-1)
                c.path(self.s,7,low-1,x,low+1,8,low-1)
                self.mark='a folded tail membrane'
        if self.energy:
            for t in (-1,1):
                x=7+4*t+(t>0)
                for z in range(1,14):
                    if c.get(x,z)==self.b and c.get(x,z+1)==self.b:
                        c.dot(x,z,self.energy[2]);c.dot(x,z+1,self.energy[1]);break
    def plume(self,c,x,y,duck,hunter,flying,phoenix):
        if hunter or flying:
            for dx in (-2,0,2):
                self.inlay(c,x+dx,y-1,self.h)
                self.inlay(c,x+dx-1,y,self.s)
        elif not duck:
            self.inlay(c,x-2,y,self.h)
            self.inlay(c,x-1,y+1,self.s)
            self.inlay(c,x,y,self.h)
        if phoenix:
            c.path('C',x-2,y,x-4,y-3,x-5,y-4)
            c.line(x-3,y-1,x-5,y-3,'H')
    def shoal(self,c,peak,root,y,ty,r,whale,strong,wing):
        if root-peak<3:return
        if not whale and not strong:
            for x in range(peak+1,root):
                z=round(y+(ty-y)*((x-peak)/(root-peak))**2)
                self.inlay(c,x,z+1,self.s)
                if r>=3 and (x-peak)%2:self.inlay(c,x,z-1,self.h)
        if self.w.intersection(['koi','trout','salmon','spotted','goldfish']):
            self.inlay(c,peak+2,y-1,self.a)
            self.inlay(c,peak+3,y,self.s)
        if wing or (not whale and self.m['speed']>=16 and self.step>=0):
            # Add the far fin behind the base of the tail.
            u=limit(root-2);v=limit(y+r+self.r.choice([1,2]))
            c.path(self.s,u,y+1,u+2,v,u+2,v-1)
            c.line(u,y+1,u+1,v-1,self.h)
            self.mark='a second swept fin'
    def ribbon(self,c,spine,thick,horse,electric):
        if horse or thick<=1:return
        for i,(x,y) in enumerate(spine[1:-1]):
            if i%2==0:self.inlay(c,x,y-1,'H' if electric else self.h)
            self.inlay(c,x,y+1,self.s)
        if electric or self.w.intersection(['spiny','moray','thorn','saw']):
            x,y=spine[1]
            for u in range(2):
                c.line(x+u,y-1,x+1+u,limit(y-3+u),'X' if electric else self.s)
            c.dot(x+1,limit(y-3),'H' if electric else self.h)
            self.mark='two high dorsal rays'
    def scales(self,c,path,w,dragon,hood,viper):
        if w<2:return
        if not self.w.intersection(['coral','striped','strip','rainbow','garter']):
            for j,(x,y) in enumerate(path[1:-2]):
                if j%2==0 or viper:
                    self.inlay(c,x,y-1,self.h)
                    self.inlay(c,x,y,self.s if w>2 else self.b)
                    self.inlay(c,x+1,y,self.h)
        if dragon and not hood:
            x,y=path[-2]
            c.line(x,y,x-1,limit(y-2),self.b)
            c.dot(x-1,limit(y-2),self.h)
        elif self.w.intersection(['rattle','rattler','rattlesnake']):
            x,y=path[0]
            c.stamp(limit(x-1),limit(y-1),'Z./XY/ZX/.Y',self.b+self.s+'X')
            self.mark='an amber-tipped tail rattle'
    def rings(self,c,path,w,larva,drill):
        step=self.r.choice((3,4,5))
        for x,y in list(reptiles.spine(path))[::step]:
            self.inlay(c,x,y-1,self.h);self.inlay(c,x,y+1,self.s)
            if w>=4:self.inlay(c,x+1,y,self.b)
        if drill or 'M1_THICK_HIDE' in self.f:
            x,y=path[-3]
            c.line(x,y,x-1,limit(y-2),self.s)
            c.dot(x-1,limit(y-2),self.h)
    def crest(self,c,x,y,k):
        if k in ('turtle','newt','stegosaur','triceratops','hound','squirrel'):return
        if k in ('iguana','spiny','croc','sail') or self.att.intersection(['AT_BREA','AT_STNG']):
            for z in range(4,x-1,2):
                for t in range(max(y-4,1),min(y+1,14)):
                    if c.get(z,t) not in 'AM':
                        c.dot(z,t-1,self.h);c.dot(z+1,t,self.s);break
        else:
            for a in range(4,x,3):self.inlay(c,a,y,self.h);self.inlay(c,a+1,y+1,self.s)
    def shroud(self):
        """A moving mantle for a headless swimmer. No implied face or teeth."""
        c=Canvas()
        x=self.r.randint(5,9);y=self.r.randint(5,8)
        w=self.r.randint(5,9);h=self.r.randint(4,7)
        for i in range(self.r.randint(3,5)):
            u=x+i*2-3
            v=self.r.randint(11,14)
            t=self.r.randint(-2,2)
            c.path(self.s,x,y,u,y+3,u+t,v-1,u+t+1,v)
            c.line(x,y+1,u,y+3,self.b)
            c.dot(u+t,v-1,self.h)
        if 'M1_FLY' in self.f or self.m['family']=='flyfish':
            for d in (-1,1):
                u=limit(x+d*self.r.randint(4,7))
                v=self.r.randint(1,4)
                c.path(self.h,x,y,u,v,u-d,y)
                c.line(u-d,v+1,x,y+1,self.b)
        c.oval(x-w//2,y-h//2,w,h,self.b,self.s)
        c.path(self.h,x-2,y-1,x,y-h//2,x+1,y-h//2)
        c.line(x-1,y+1,x+2,y+1,self.s)
        c.outline()
        return c.tile(),'Headless swimmer with a rippling mantle and trailing filaments.'

def draw(m,j):
    if 'M2_PNAME' in m['flags'] or 'G_UNIQ' in m['generation'] or m['sound'] in ('MS_LEADER','MS_BOSS','MS_NEMESIS','MS_RIDER') or m.get('status')=='Portrait':
        raise ValueError('Fixed portrait is not a fauna candidate')
    ink=Ink(m,j)
    flags=set(m['flags'])
    n='' if 'M5_JONADAB' in flags else m['name']
    if 'M1_NOHEAD' in flags and 'M5_JONADAB' in flags and m['family'] in ('flyfish','eel'):
        return ink.shroud()
    proxy=dict(m,name=n,_wild=ink)
    p,note=BANK[m['family']].draw(proxy,4096+j)
    if 'M1_NOHEAD' in flags and m['family']=='bat':
        note=note.replace(' and blood-tipped fangs.', ' on a headless body.').replace(' with tall pointed ears.', ' on a headless body.')
    if ink.mark and not ('collar' in ink.mark and 'collar' in note):
        note=note.rstrip('. ')+', '+ink.mark+'.'
    note=note.replace('a collar with brass tag','a brass-tagged collar')
    return p,note

def penalty(m,p,note):
    """Compare the metadata of either drawing with the actual anatomy and name."""
    q=0
    words=vocabulary(m)
    flags=set(m['flags'])
    label=note.lower()
    if 'M1_NOHEAD' in flags and 'headless' not in label and 'terminal' not in label and re.search('snout|horns|teeth|fang|ears|jaw|muzzle|beak|eye|antennae',label):q+=55
    if 'M1_NOEYES' in flags and ('wide-eyed' in label or 'bright eyes' in label):q+=52
    if 'M1_NOLIMBS' in flags and re.search('jointed legs|heavy hairy legs|wide stance|four feet|arched paws|webbed toes|tall legs',label):q+=44
    if 'M5_JONADAB' in flags and re.search('wearing a crown|jewelled crown|clock hands|mobile terminal',label) and not flags.intersection(['M2_PRINCE','M2_LORD']):q+=45
    if 'frost spines' in label or 'rime on the back' in label:
        if not words.intersection(['ice','iced','icy','chilly','snow','frost','cold','winter','freeze','frozen','polar']) and not any(a[1] in ('AD_COLD','AD_FRZE') for a in m['attacks']):q+=72
    if 'terminal' in label and words.intersection(['kaleidoscope','terror']):q+=85
    if m['name']=='backwheel sculpin' and 'and toothed jaw' in label:q+=78
    if 'magenta' in words and 'orb staff' in label and not any(k[0]=='AT_MAGC' for k in m['attacks']) and not m['gear']:q+=78
    if m['family']=='bat' and 'sparrow' in words and 'arrow' not in words and 'KKKKK' in p:q+=52
    if m['family']=='spider' and 'jewelled crown' in label and not words.intersection(['queen','magus']) and 'M2_PRINCE' not in flags:q+=70
    if 'M1_NOHEAD' in flags and 'M5_JONADAB' in flags and m['family'] in ('flyfish','eel') and 'headless' not in label:q+=45
    if 'M1_NOEYES' not in flags and 'M1_NOHEAD' not in flags and len(set(p)-set('AM'))<3:q+=6
    return min(q,100)
