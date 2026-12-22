"""Compare the tile bar with SLEX's own wound descriptions. Run with src/hack.c."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def function(path, signature):
    source = path.read_text(encoding='latin1')
    bodies = re.findall('^' + signature + r'.*?^\}', source, re.M | re.S)
    if len(bodies) != 1:
        raise ValueError(f'Expected one definition of {signature} in {path}')
    return bodies[0]


fixture = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef int boolean;
enum { BUFSZ=256, S_ZOMBIE, S_MUMMY, S_VAMPIRE, MS_PAIN, MS_COMMON };
enum { PM_SKELETON, PM_FLESH_GOLEM, OTHER };
enum { NONE, PM_HERBALIST, PM_ALCHEMIST, PM_HEALER, PM_SCIENTIST,
       PM_EMPATH, PM_NECROMANCER, PM_UNDERTAKER };
struct permonst { int mlet, msound, unliving; } mons[3];
struct monst { struct permonst *data; int mhp, mhpmax, visible; };
static struct { struct monst *ustuck; int uswallow, commonsound; } u;
static int role, race, Blind, Hallucination;
#define Role_if(p) (role==(p))
#define Race_if(p) (race==(p))
#define nonliving(p) ((p)->unliving)
#define vegetarian(p) 0
#define canseemon(m) ((m)->visible && !Blind)
#define monstersoundtype(m) ((m)->data->msound==MS_COMMON ? u.commonsound : (m)->data->msound)
static const char *hallu_adverb[]={"unused"};
#define SIZE(a) (sizeof(a)/sizeof((a)[0]))
static int rn2(int n){fprintf(stderr,"Unexpected RNG call rn2(%d)\n",n);exit(1);}
'''

checks = r'''
static int expected(struct monst *m){
    static const char *labels[]={"almost ", "horribly ", "heavily ", "moderately ", "lightly "};
    if(Hallucination)return 0; /* The engine would roll a random description. */
    if(m->mhp>0 && m->mhp==m->mhpmax){
        /* Healthy monsters have no description. Probe eligibility using a wound
           on the same simulated monster, preserving u.ustuck identity. */
        int full=m->mhpmax;
        m->mhp=1;m->mhpmax=2;
        int eligible=mon_wounds(m)!=NULL;
        m->mhp=m->mhpmax=full;
        return eligible?6:0;
    }
    const char *s=mon_wounds(m);
    if(!s)return 0;
    for(int i=0;i<5;i++)if(!strncmp(s,labels[i],strlen(labels[i])))return i+1;
    fprintf(stderr,"Unknown SLEX wound description '%s'\n",s);exit(1);
}
int main(void){
    struct monst m={.data=&mons[OTHER]},other={0};
    int count=0;
    /* Try each identity as both a role and a race to catch swapped checks. */
    for(int id=-PM_UNDERTAKER;id<=PM_UNDERTAKER;id++)
    for(int sound=0;sound<4;sound++)
    for(int state=0;state<32;state++){
        role=id>0?id:NONE;race=id<0?-id:NONE;
        m.data->msound=sound==0?0:sound==1?MS_PAIN:MS_COMMON;
        u.commonsound=sound==3?MS_PAIN:0;
        m.visible=state&1;Blind=state&2;Hallucination=state&4;
        u.uswallow=state&8;u.ustuck=state&16?&m:&other;
        for(int max=1;max<=72;max++){
            m.data->unliving=max%2;
            for(int hp=-1;hp<=max;hp++){
                m.mhp=hp;m.mhpmax=max;
                int want=expected(&m),got=oracle_wounds(&m);
                if(got!=want || m.mhp!=hp || m.mhpmax!=max){
                    fprintf(stderr,"role=%d race=%d sound=%d state=%d hp=%d/%d expected %d got %d\n",
                            role,race,sound,state,hp,max,want,got);
                    return 1;
                }
                count++;
            }
        }
    }
    printf("PASS %d wound comparisons with hack.c, including full health and hidden states\n",count);
}
'''

if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 test_wounds.py src/hack.c')
    native = function(Path(sys.argv[1]), r'char \*\s*mon_wounds\(mon\)')
    helper = function(Path(__file__).with_name('oracle.inc'), r'static int oracle_wounds\(')
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / 'test_wounds'
        subprocess.run(['gcc', '-std=c11', '-Wall', '-Wextra', '-O1', '-x', 'c', '-', '-o', binary],
                       input='\n'.join((fixture, native, helper, checks)), text=True, check=True)
        subprocess.run([binary], check=True)
