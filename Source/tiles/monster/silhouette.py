"""Bounded-memory comparisons. The temporary native code runs on the
builder, never on the player's Windows machine."""
import ctypes as ct
from pathlib import Path
import subprocess, tempfile
from functools import lru_cache
@lru_cache(maxsize=1)
def native():
    with tempfile.TemporaryDirectory(prefix='shapes-') as tmp:
        target=Path(tmp)/'compare.so'
        subprocess.run(['gcc','-std=c99','-march=native','-fPIC','-O3','-shared',
                       str(Path(__file__).with_name('compare.c')),'-o',str(target)],check=True)
        lib=ct.CDLL(str(target))
        fn=lib.overlaps
        fn.argtypes=[ct.c_char_p,ct.POINTER(ct.c_uint16),ct.c_size_t,ct.c_char_p,
                     ct.c_uint,ct.c_uint,ct.POINTER(ct.c_uint32),ct.POINTER(ct.c_uint16),ct.c_char_p,ct.c_char_p,ct.POINTER(ct.c_double)]
        fn.restype=ct.c_size_t
        lib.project.argtypes=[ct.c_char_p,ct.c_char_p]
        lib.project.restype=None
        return fn,lib.project

class Index:
    def __init__(self,n,stream=False):
        self.best=(ct.c_double*(n+1))() if stream else None
        self.ids=[]
        self.data=ct.create_string_buffer(96*n)
        self.areas=(ct.c_uint16*n)()
        self.indices=(ct.c_uint32*n)()
        self.hits=(ct.c_uint16*n)()
        self.run,self.project=native()
        self.projs=ct.create_string_buffer(48*n)
        self.tmp=ct.create_string_buffer(48)
    def add(self,k,a):
        i=len(self.ids)
        self.areas[i]=a[0].bit_count()
        self.data[96*i:96*(i+1)]=b''.join(v.to_bytes(48,'little') for v in a)
        self.project(self.data[96*i:96*(i+1)],self.tmp)
        self.projs[48*i:48*(i+1)]=self.tmp.raw
        self.ids.append(k)
    def scores(self,b,floor=600):
        test=b''.join(((v<<19)>>d).to_bytes(48,'little') for d in (0,1,2,18,19,20,36,37,38) for v in b)
        area=b[0].bit_count()
        self.project(b''.join(v.to_bytes(48,'little') for v in b),self.tmp)
        q=self.tmp.raw
        padded=b''.join(b'\0'+q[i:i+16]+b'\0' for i in (0,16,32))
        n=self.run(self.data,self.areas,len(self.ids),test,area,max(floor-1,0),self.indices,self.hits,self.projs,padded,self.best)
        for j in range(n):
            i,hit=self.indices[j],self.hits[j]
            score=round(1000*(hit/(area+self.areas[i]-hit)))
            if score>=floor:yield self.ids[i],score
