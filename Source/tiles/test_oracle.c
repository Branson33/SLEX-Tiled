/* Compile with cc -std=c11 -Wall -Wextra -Werror test_oracle.c -o test_oracle */
#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>
#include "oracle.h"
#define AT_BITE 2
#define AD_FIRE 2
#define NATTK 6
#define MFAST 2
#define MSLOW 1
#define M_AP_NOTHING 0
#define MR_FIRE (1UL << 0)
#define MR_COLD (1UL << 1)
#define MR_SLEEP (1UL << 2)
#define MR_DISINT (1UL << 3)
#define MR_ELEC (1UL << 4)
#define MR_POISON (1UL << 5)
#define MR_ACID (1UL << 6)
#define MR_STONE (1UL << 7)
#define MR_DEATH (1UL << 8)
#define MR_DRAIN (1UL << 9)
#define M2_UNDEAD (1UL << 10)
#define M2_DEMON (1UL << 11)
#define M2_GIANT (1UL << 12)
#define M2_VAMPIRE (1UL << 13)
#define M1_FLY (1UL << 14)
#define M1_SWIM (1UL << 15)
#define M1_WALLWALK (1UL << 16)
#define M1_REGEN (1UL << 17)
#define M1_TPORT (1UL << 18)
#define M1_SEE_INVIS (1UL << 19)
#define M1_POIS (1UL << 20)
#define M1_MINDLESS (1UL << 21)
#define M2_MAGIC (1UL << 22)
#define NUMMONS 3
#define DEADMONSTER(m) ((m)->mhp < 1)
enum { PM_HERBALIST=1, PM_ALCHEMIST, PM_HEALER, PM_SCIENTIST, PM_EMPATH,
       PM_NECROMANCER, PM_UNDERTAKER, MS_PAIN };
static int role,race,sound,Hallucination,Blind;
#define Role_if(id) (role==(id))
#define Race_if(id) (race==(id))
#define monstersoundtype(m) sound
#define canseemon(m) (!Blind && cansee((m)->mx,(m)->my) && mon_visible(m))
#define cansee(x,y) (vision[y][x])
#define mon_visible(m) (!(m)->invisible)
#define glyph_is_pet(g) ((g)>=20&&(g)<23)
#define glyph_is_normal_monster(g) ((g)>=10&&(g)<13)
#define glyph_to_mon(g) ((g)%10)
#define isok(x,y) ((x)>0&&(x)<80&&(y)>=0&&(y)<21)
#define tile_choice(g,h) ((g)%10+100)
#define glyph_at(x,y) glyphs[y][x]
#define zone_obscured() dark
#define NAME(m) ((m)->nickname)
#define depth(lev) 12
#define ACURR(a) 15
struct attack {unsigned char aatyp,adtyp,damn,damd;};
struct permonst {
    const char *mname;
    int ac,mmove,mr,maligntyp;
    unsigned long mflags1,mflags2,mresists;
    struct attack mattk[NATTK];
} mons[3];
struct monst {
    struct monst *nmon;
    struct permonst *data;
    int m_id,mhp,mhpmax,m_lev,mtame,mpeaceful,mnamelth,mxlth,msleeping,mcanmove,mflee,
        mtrapped,mstun,mconf,mcansee,mspeed,mx,my,mundetected,m_ap_type,invisible;
    char nickname[122];
} *fmon,youmonst,population[ORACLE_MAX];
struct {int ux,uy,ulevel,mh,mhmax,uhp,uhpmax,uen,uenmax,uac,ugold,uburied,uswallow;struct monst *ustuck;} u;
struct {int gameover;} program_state;
static int viz_array=1,vision[21][80],glyphs[21][80],dark,restoring,PlayerUninformation,
           UninformationXtra,MonsterGlyphHallu,Upolyd,moves;
static const char *plname="Sage";
static const OracleState *last;
void tile_oracle(const OracleState *s){last=s;}
#include "oracle.inc"
#define HIDDEN(v) do {int prev=(v);(v)=1;oracle_sync();assert(last->count==0);(v)=prev;}while(0)
int main(void){
    int n;
    struct monst *m=&population[0];
    oracle_sync();assert(!last->valid);
    u.ulevel=14;u.ux=1;u.uy=2;u.uhp=42;u.uhpmax=70;u.mh=12;u.mhmax=17;
    u.uen=11;u.uenmax=28;
    youmonst.data=&mons[0];
    mons[1].mname="red dragon";
    mons[1].mflags1=M1_FLY;mons[1].mresists=MR_FIRE;
    mons[1].mattk[0]=(struct attack){AT_BITE,AD_FIRE,2,6};
    fmon=m;
    m->data=&mons[1];m->mx=79;m->my=20;m->mhp=4;m->mhpmax=56;
    m->m_id=123;m->mtame=1;m->mcanmove=m->mcansee=1;
    strcpy(m->nickname,"Basil");m->mnamelth=6;
    glyphs[20][79]=21;vision[20][79]=1;
    oracle_sync();
    assert(last->valid && last->count==1 && last->hp==42 && last->mp==11);
    assert(last->monsters[0].x==78 && last->monsters[0].y==20);
    assert(!last->monsters[0].wounds && last->monsters[0].attitude==2);
    {
        OracleMonster previous=last->monsters[0];
        /* Neither a hidden HP change nor a change within a band can be
           recovered from the snapshot, even for a named companion. */
        m->mhp=m->mhpmax=120;oracle_sync();
        assert(!memcmp(&previous,last->monsters,sizeof previous));
        role=PM_HEALER;oracle_sync();assert(last->monsters[0].wounds==6);
        m->mhp=90;oracle_sync();assert(last->monsters[0].wounds==4);
        previous=last->monsters[0];
        m->mhp=41;oracle_sync();assert(!memcmp(&previous,last->monsters,sizeof previous));
        role=0;oracle_sync();assert(!last->monsters[0].wounds);
        sound=MS_PAIN;oracle_sync();assert(last->monsters[0].wounds==4);
        Hallucination=1;oracle_sync();assert(!last->monsters[0].wounds);
        Hallucination=0;sound=0;race=PM_HERBALIST;
        m->mhpmax=INT_MAX;m->mhp=INT_MAX/4*3+2;oracle_sync();assert(last->monsters[0].wounds==4);
        m->mhp++;oracle_sync();assert(last->monsters[0].wounds==5);
        m->mhpmax=0;oracle_sync();assert(!last->monsters[0].wounds);
        race=0;m->mhp=4;m->mhpmax=56;oracle_sync();
    }
    assert(!strcmp(last->monsters[0].name,"Basil"));
    assert(!strcmp(last->monsters[0].species,"red dragon"));
    assert(!strcmp(last->monsters[0].traits,"flies"));
    assert(!strcmp(last->monsters[0].defenses,"fire"));
    assert(!strcmp(last->monsters[0].attacks[0],"Bite  2d6  fire"));
    Upolyd=1;oracle_sync();assert(last->hp==12 && last->maxhp==17);
    HIDDEN(dark);HIDDEN(MonsterGlyphHallu);HIDDEN(m->mundetected);HIDDEN(m->invisible);
    HIDDEN(m->m_ap_type);HIDDEN(u.uburied);HIDDEN(restoring);HIDDEN(program_state.gameover);
    HIDDEN(PlayerUninformation);HIDDEN(UninformationXtra);
    vision[20][79]=0;oracle_sync();assert(!last->count);
    vision[20][79]=1;glyphs[20][79]=12;oracle_sync();assert(!last->count);
    glyphs[20][79]=31;oracle_sync();assert(!last->count);
    glyphs[20][79]=11;m->mhp=0;oracle_sync();assert(!last->count);
    m->mhp=9;
    for(n=0;n<ORACLE_MAX;n++){
        struct monst *a=&population[n];
        *a=*m;
        a->mx=n%79+1;a->my=n/79;a->m_id=n+1;
        a->nmon=n+1<ORACLE_MAX?&population[n+1]:NULL;
        vision[a->my][a->mx]=1;glyphs[a->my][a->mx]=21;
    }
    oracle_sync();assert(last->count==ORACLE_MAX-1);
    puts("PASS visible creatures, hidden states, HP, polymorph, profiles and full map");
    return 0;
}
