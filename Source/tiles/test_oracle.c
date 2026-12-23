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
#define glyph_is_normal_object(g) ((g)>=400&&(g)<800)
#define DISPLAY_LAYERS
#define GLYPH_OBJ_OFF 400
#define GLYPH_BODY_OFF 800
#define glyph_is_body(g) ((g)>=800&&(g)<803)
static struct {struct {int hero_memory;} flags;} level;
static struct {int seenv,mem_bg,mem_obj,mem_corpse,mem_invis,mem_trap;} levl[80][21];
#define glyph_is_pet(g) ((g)>=20&&(g)<23)
#define glyph_is_normal_monster(g) ((g)>=10&&(g)<13)
#define glyph_to_mon(g) ((g)%10)
#define isok(x,y) ((x)>0&&(x)<80&&(y)>=0&&(y)<21)
#define WEATHER_FOG 7
enum { TORCH=1, MAGIC_LAMP, TOOL_CLASS, OBJ_INVENT };
struct obj {struct obj *nobj;int lamplit,where,dknown,oinvis,oinvisreal,oclass,otyp;} *invent;
#define ignitable(o) ((o)->otyp==TORCH)
#define GLYPH_CMAP_OFF 1000
#define MAXDCHARS 75
#define GLYPH_EXPLODE_OFF (GLYPH_CMAP_OFF+885)
enum {
    S_stone,S_vwall,S_hwall,S_tlcorn,S_trcorn,S_blcorn,S_brcorn,S_crwall,
    S_tuwall,S_tdwall,S_tlwall,S_trwall,S_rockwall,S_gravewall,S_tunnelwall,
    S_ndoor,S_vodoor,S_hodoor,S_vcdoor,S_hcdoor,
    S_room=24,S_darkroom,S_corr,S_litcorr,S_upstair,S_dnstair,S_upladder,
    S_dnladder,S_altar,S_fountain=37,S_pool,S_ice,S_lava,S_vodbridge,
    S_hodbridge,S_vcdbridge,S_hcdbridge,S_air,S_cloud,S_dungwall,S_water,
    S_watertunnel,S_crystalwater,S_burningwagon=58,S_snow=61,S_ash,S_sand,
    S_pavedfloor,S_highway,S_grassland,S_nethermist,S_cryptfloor=69,
    S_bubbles,S_raincloud,S_pentagram,S_grayglyph=74,S_arrow_trap,
    S_fire_trap=84,S_magic_portal=91,S_vbeam=860,S_rain_particle=865,S_sw_tl=877
};
#define zone_obscured() (dark || Blind || Hallucination || u.uswallow)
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
struct {int ux,uy,ulevel,mh,mhmax,uhp,uhpmax,uen,uenmax,uac,ugold,uburied,uswallow,currentweather;struct monst *ustuck;} u;
struct {int gameover;} program_state;
static int viz_array=1,vision[21][80],glyphs[21][80],dark,restoring,PlayerUninformation,
           UninformationXtra,MonsterGlyphHallu,Upolyd,moves;
static const char *plname="Sage";
static const OracleState *last;
void tile_oracle(const OracleState *s){last=s;}
static int glyph_at(int x,int y){
    assert(isok(x,y));
    if(x==u.ux && y==u.uy)assert(cansee(x,y) && youmonst.m_ap_type==M_AP_NOTHING);
    assert(cansee(x,y) || (level.flags.hero_memory && levl[x][y].seenv));
    return glyphs[y][x];
}
static int unavailable;
static struct { int tile,glyph; } tile_frames[21][80];
static int tile_choice(int g,int hero){
    assert(!hero);
    if(glyph_is_pet(g) || glyph_is_normal_monster(g))return g%10+100;
    if(glyph_is_body(g))return 77;
    assert(g>=GLYPH_CMAP_OFF && g<GLYPH_EXPLODE_OFF);
    return unavailable?1-unavailable:5000+g;
}
static void publish_terrain(int x,int y,int symbol){
    vision[y][x]=1;
    glyphs[y][x]=GLYPH_CMAP_OFF+symbol;
    tile_frames[y][x].tile=5000+glyphs[y][x];
}
#include "oracle.inc"
#define HIDDEN(v) do {int prev=(v);(v)=1;oracle_sync();assert(last->count==0);(v)=prev;}while(0)
static void assert_no_light(void){
    int x,y;
    for(y=0;y<21;y++)for(x=0;x<79;x++){
        assert(last->light[y][x].kind==FX_NONE && !last->light[y][x].tile && !last->backdrop[y][x]);
        assert(!last->terrain_sight[y][x]);
    }
}
static void test_light(void){
    static const struct { int symbol,kind; } samples[]={
        {S_lava,FX_LAVA},{S_burningwagon,FX_FLAME},{S_fire_trap,FX_FLAME},
        {S_magic_portal,FX_PORTAL},{S_pentagram,FX_PORTAL},{S_fountain,FX_FOUNTAIN},
        {S_pool,FX_WATER},{S_water,FX_WATER},{S_crystalwater,FX_WATER},
        {S_ice,FX_ICE},{S_altar,FX_ALTAR},{S_nethermist,FX_MIST},
        {S_room,FX_FLOOR},{S_corr,FX_FLOOR},{S_litcorr,FX_FLOOR},{S_ndoor,FX_FLOOR},
        {S_vodoor,FX_FLOOR},{S_hodoor,FX_FLOOR},{S_vodbridge,FX_FLOOR},
        {S_vwall,FX_WALL},{S_tlcorn,FX_WALL},{S_trwall,FX_WALL},{S_dungwall,FX_WALL},
        {S_vcdoor,FX_WALL},{S_hcdoor,FX_WALL},{S_vcdbridge,FX_WALL},
        {S_stone,FX_NONE},{S_darkroom,FX_FLOOR},{S_grayglyph,FX_NONE},
        {S_cloud,FX_FLOOR},{S_bubbles,FX_NONE},{S_raincloud,FX_NONE},
        {S_watertunnel,FX_NONE},{S_arrow_trap,FX_NONE},{S_vbeam,FX_NONE},
        {S_rain_particle,FX_NONE},{S_sw_tl,FX_NONE}
    };
    static const int overlays[]={
        INT_MIN,-1,0,11,21,31,GLYPH_CMAP_OFF-1,GLYPH_EXPLODE_OFF-1,
        GLYPH_EXPLODE_OFF,GLYPH_EXPLODE_OFF+9,INT_MAX
    };
    size_t i;
    int x,y;
    struct obj torch={NULL,1,OBJ_INVENT,1,0,0,TOOL_CLASS,TORCH};
    assert(!fmon);
    invent=&torch;
    oracle_sync();assert(last->lit_tool);
    torch.oinvis=1;oracle_sync();assert(!last->lit_tool);
    torch.oinvis=0;torch.lamplit=0;oracle_sync();assert(!last->lit_tool);
    torch.lamplit=1;torch.dknown=0;oracle_sync();assert(!last->lit_tool);
    torch.dknown=1;torch.otyp=MAGIC_LAMP;oracle_sync();assert(last->lit_tool);
    HIDDEN(Blind);assert(!last->lit_tool);
    invent=NULL;
    for(i=0;i<sizeof samples/sizeof *samples;i++)
        publish_terrain((int)i+1,0,samples[i].symbol);
    oracle_sync();
    for(i=0;i<sizeof samples/sizeof *samples;i++){
        OracleLight c=last->light[0][i];
        assert(c.kind==samples[i].kind);
        assert(c.tile==(c.kind==FX_NONE?0:5000+glyphs[0][i+1]));
        assert(last->terrain_sight[0][i]==
               (samples[i].symbol>S_stone && samples[i].symbol!=S_grayglyph &&
                samples[i].symbol<S_vbeam?tile_frames[0][i+1].tile:0));
    }
    /* Include both map edges and the invisible hero on a terrain glyph. */
    for(y=0;y<21;y++)for(x=1;x<=79;x++)publish_terrain(x,y,S_lava);
    oracle_sync();
    for(y=0;y<21;y++)for(x=1;x<=79;x++){
        OracleLight c=last->light[y][x-1];
        if(x==u.ux && y==u.uy)assert(c.kind==FX_NONE && !c.tile);
        else assert(c.kind==FX_LAVA && c.tile==5000+glyphs[y][x]);
    }
    /* Without map memory even an unchanged glyph must go dark. */
    memset(vision,0,sizeof vision);oracle_sync();assert_no_light();
    /* Buffered portal, still displaying lava. */
    vision[20][79]=1;
    glyphs[20][79]=GLYPH_CMAP_OFF+S_magic_portal;
    oracle_sync();assert_no_light();
    for(i=0;i<sizeof overlays/sizeof *overlays;i++){
        publish_terrain(79,20,S_magic_portal);
        oracle_sync();assert(last->light[20][78].kind==FX_PORTAL);
        glyphs[20][79]=overlays[i];oracle_sync();assert_no_light();
    }
    publish_terrain(79,20,S_fire_trap);
#define BLOCKED(field,value) do { \
    int saved=(field);oracle_sync();assert(last->light[20][78].kind==FX_FLAME); \
    (field)=(value);oracle_sync();assert_no_light();(field)=saved; \
} while(0)
    BLOCKED(tile_frames[20][79].tile,0);BLOCKED(tile_frames[20][79].tile,101);
    BLOCKED(unavailable,1);BLOCKED(unavailable,2);
    BLOCKED(viz_array,0);BLOCKED(restoring,1);BLOCKED(program_state.gameover,1);
    BLOCKED(PlayerUninformation,1);BLOCKED(UninformationXtra,1);BLOCKED(dark,1);
    BLOCKED(Blind,1);BLOCKED(Hallucination,1);BLOCKED(MonsterGlyphHallu,1);
    BLOCKED(u.uswallow,1);BLOCKED(u.uburied,1);BLOCKED(u.currentweather,WEATHER_FOG);
#undef BLOCKED
    glyphs[20][79]=500;tile_frames[20][79].tile=18;
    oracle_sync();assert_no_light();
    tile_frames[20][79].glyph=500;oracle_sync();
    assert(last->backdrop[20][78]==18 && last->light[20][78].kind==FX_NONE);
    vision[20][79]=0;oracle_sync();assert_no_light();
    vision[20][79]=1;tile_frames[20][79].tile=0;oracle_sync();assert_no_light();
    glyphs[20][79]=801;tile_frames[20][79].tile=77;
    oracle_sync();assert(last->backdrop[20][78]==77);
    tile_frames[20][79].tile=80;oracle_sync();assert_no_light();
}
static void test_cover(void){
    int x=u.ux,y=u.uy;
    /* Two identical objects, no glyph changes as the hero moves. */
    vision[y][x]=vision[y][x+1]=1;
    tile_frames[y][x].glyph=glyphs[y][x]=500;tile_frames[y][x].tile=18;
    tile_frames[y][x+1]=tile_frames[y][x];glyphs[y][x+1]=500;
    oracle_sync();
    assert(last->cover_x==x-1 && last->cover_y==y && last->cover_tile==18);
    assert(!last->backdrop[y][x-1] && last->backdrop[y][x]==18);
    u.ux++;oracle_sync();
    assert(last->cover_x==x && last->cover_tile==18 && last->backdrop[y][x-1]==18);
    u.ux--;u.currentweather=WEATHER_FOG;oracle_sync();
    assert(last->cover_tile==18);assert_no_light();u.currentweather=0;
    glyphs[y][x]=501;oracle_sync();assert(!last->cover_tile);
    glyphs[y][x]=801;tile_frames[y][x].tile=77;
    oracle_sync();assert(last->cover_tile==77);
    publish_terrain(x,y,S_fountain);oracle_sync();
    assert(last->cover_tile==tile_frames[y][x].tile && !last->terrain_sight[y][x-1]);
    assert(!last->light[y][x-1].kind);
#define NO_COVER(f,v) do {int old=(f);(f)=(v);oracle_sync();assert(!last->cover_tile);(f)=old;}while(0)
    NO_COVER(vision[y][x],0);NO_COVER(tile_frames[y][x].tile,0);
    NO_COVER(youmonst.m_ap_type,1);NO_COVER(u.uswallow,1);NO_COVER(u.uburied,1);
    NO_COVER(MonsterGlyphHallu,1);NO_COVER(Blind,1);NO_COVER(restoring,1);
    NO_COVER(program_state.gameover,1);NO_COVER(PlayerUninformation,1);
    NO_COVER(glyphs[y][x],10);NO_COVER(glyphs[y][x],21);
#undef NO_COVER
    publish_terrain(x,y,S_vbeam);oracle_sync();assert(!last->cover_tile);
    publish_terrain(x,y,S_grayglyph);oracle_sync();assert(!last->cover_tile);
    vision[y][x]=vision[y][x+1]=0;
    puts("PASS covered hero position, unchanged objects, corpse, fountain, fog and suppressed overlays");
}
static void test_memory(void){
    int i,x=79,y=20;
    const int terrain[]={S_room,S_darkroom,S_corr,S_litcorr,S_fountain,S_cloud,S_vwall};
    level.flags.hero_memory=1;
    levl[x][y].seenv=1;
    for(i=0;i<(int)(sizeof terrain/sizeof *terrain);i++){
        int bg=terrain[i];
        publish_terrain(x,y,bg);vision[y][x]=0;
        levl[x][y].mem_bg=bg;oracle_sync();
        assert(last->light[y][x-1].kind==oracle_light_kind(bg));
        assert(last->light[y][x-1].tile==tile_frames[y][x].tile);
        assert(last->terrain_sight[y][x-1]==-tile_frames[y][x].tile);
        assert(!last->count&&!last->backdrop[y][x-1]);
        levl[x][y].mem_bg=S_stone;oracle_sync();assert_no_light();
    }
    /* A remembered feature without light and a known trap both dim.
       Neither grants passage to light nor reveals the terrain below. */
    publish_terrain(x,y,S_watertunnel);vision[y][x]=0;
    levl[x][y].mem_bg=S_watertunnel;oracle_sync();
    assert(!last->light[y][x-1].kind && last->terrain_sight[y][x-1]==-tile_frames[y][x].tile);
    publish_terrain(x,y,S_fire_trap);vision[y][x]=0;
    levl[x][y].mem_bg=S_fountain;levl[x][y].mem_trap=S_fire_trap-MAXDCHARS+1;
    oracle_sync();
    assert(!last->light[y][x-1].kind && last->terrain_sight[y][x-1]==-tile_frames[y][x].tile);
    levl[x][y].mem_trap++;oracle_sync();assert_no_light();
    levl[x][y].mem_trap=0;
    publish_terrain(x,y,S_grayglyph);vision[y][x]=0;
    levl[x][y].mem_bg=S_grayglyph;oracle_sync();assert_no_light();
    publish_terrain(x,y,S_corr);vision[y][x]=0;
    levl[x][y].mem_bg=S_corr;
#define DARK_IF(f,v) do {int old=(f);(f)=(v);oracle_sync();assert_no_light();(f)=old;}while(0)
    DARK_IF(levl[x][y].seenv,0);DARK_IF(level.flags.hero_memory,0);
    DARK_IF(levl[x][y].mem_invis,1);DARK_IF(levl[x][y].mem_trap,1);
    DARK_IF(levl[x][y].mem_obj,1);DARK_IF(glyphs[y][x],10);
    DARK_IF(tile_frames[y][x].tile,77);DARK_IF(Blind,1);
    DARK_IF(Hallucination,1);DARK_IF(u.currentweather,WEATHER_FOG);
#undef DARK_IF
    glyphs[y][x]=tile_frames[y][x].glyph=500;tile_frames[y][x].tile=18;
    levl[x][y].mem_obj=101;oracle_sync();
    assert(!last->backdrop[y][x-1]&&last->remembered_item[y][x-1]==18);
    assert(last->light[y][x-1].tile==5000+GLYPH_CMAP_OFF+S_corr);
    assert(last->terrain_sight[y][x-1]==-last->light[y][x-1].tile);
    levl[x][y].mem_bg=S_fountain;oracle_sync();assert_no_light();
    assert(last->remembered_item[y][x-1]==18);
    levl[x][y].mem_corpse=1;levl[x][y].mem_obj=2;levl[x][y].mem_bg=S_room;
    glyphs[y][x]=801;tile_frames[y][x].tile=77;oracle_sync();
    assert(last->remembered_item[y][x-1]==77&&last->light[y][x-1].kind==FX_FLOOR);
    memset(levl,0,sizeof levl);level.flags.hero_memory=0;
    oracle_sync();assert_no_light();assert(!last->remembered_item[y][x-1]);
    puts("PASS mapped terrain, remembered items, cloud, corpse, lost sight and forgotten map");
}
int main(void){
    int n;
    struct monst *m=&population[0];
    oracle_sync();assert(!last->valid);
    u.ulevel=14;u.ux=1;u.uy=2;u.uhp=42;u.uhpmax=70;u.mh=12;u.mhmax=17;
    u.uen=11;u.uenmax=28;
    youmonst.data=&mons[0];
    test_light();test_cover();test_memory();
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
        Hallucination=1;oracle_sync();assert(!last->count && !oracle_wounds(m));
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
    oracle_sync();assert(last->count==ORACLE_MAX-1);assert_no_light();
    puts("PASS visible terrain and creatures, hidden states, overlays, HP, polymorph, profiles and full map");
    return 0;
}
