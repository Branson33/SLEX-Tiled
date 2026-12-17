"""Tiny raster primitives for the animal plates. M is the slate field."""
import hashlib, random
from functools import lru_cache
from pigment import ANSI, HEX
TONES=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ',[
 'RQ','EZ','JH','YC','SB','VG','FH','XN','ST','AK','JX','KN','MP',
 'PZ','QN','MZ','RO','AQ','AT','SI','IN','FW','VZ','KO','AD','PN']))
TONES['P']='RZ'

def colors(m):
    inks=m['design']['inks']
    game=ANSI[m['color']]
    base=inks[0] if inks else game
    shade,light=TONES[base]
    accent=next((c for c in inks[1:]+[game] if c!=base),light)
    return base,shade,light,accent

def rng(m,attempt=0):
    return random.Random(int(m['key'],16)+(attempt*0x9e3779b97f4a7c15))

@lru_cache(maxsize=512)
def ellipse(w,h):
    pts={(x,y) for y in range(h) for x in range(w)
         if ((2*x+1-w)*h)**2+((2*y+1-h)*w)**2<=w*w*h*h}
    return [(x,y,any(pt not in pts for pt in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)))) for x,y in sorted(pts)]
class Canvas:
    def __init__(self,base='M'):self.p=[base]*256
    def get(self,x,y):
        x,y=round(x),round(y)
        return self.p[y*16+x] if 0<=x<16 and 0<=y<16 else 'M'
    def dot(self,x,y,color):
        x,y=round(x),round(y)
        if 0<=x<16 and 0<=y<16:self.p[y*16+x]=color
    def box(self,x,y,w,h,color):
        for j in range(round(h)):
            for i in range(round(w)):self.dot(x+i,y+j,color)
    def line(self,x1,y1,x2,y2,color):
        n=max(1,round(max(abs(x2-x1),abs(y2-y1))))
        for i in range(n+1):self.dot(round(x1+(x2-x1)*i/n),round(y1+(y2-y1)*i/n),color)
    def path(self,color,*a):
        for j in range(0,len(a)-2,2):self.line(*a[j:j+4],color)
    def oval(self,x,y,w,h,fill,edge=None):
        for i,j,border in ellipse(round(w),round(h)):
            if border and edge is not None:self.dot(x+i,y+j,edge)
            elif fill is not None:self.dot(x+i,y+j,fill)
    def stamp(self,x,y,pattern,swap=''):
        table=dict(zip('XYZ',swap))
        for j,row in enumerate(pattern.split('/') if isinstance(pattern,str) else pattern):
            for i,k in enumerate(row):
                if k!='.':self.dot(x+i,y+j,table.get(k,k))
    def outline(self,color='A'):
        pixels=self.p[:]
        for i,p in enumerate(pixels):
            if p!='M':continue
            if ((i%16 and pixels[i-1]!='M') or (i%16!=15 and pixels[i+1]!='M') or
                (i>=16 and pixels[i-16]!='M') or (i<240 and pixels[i+16]!='M')):self.p[i]=color
    def tile(self):return ''.join(self.p)
