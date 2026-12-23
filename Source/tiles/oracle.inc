/* Only compiled for the Windows renderer. Do not evaluate combat, generate
   names via randomized reporting routines, or call glyph generation here.
   Read the actual glyph already authorized by the engine. */
#include "oracle.h"
/* The game thread initializes each table once. Keep the first symbol if
   a later SLEX version aliases two codes, and preserve numeric fallbacks
   for unrecognized entries. Wildcards are signed and never byte indices. */
static void oracle_label(const char **table,int code,const char *label){
    if(code>=0 && code<256 && !table[code])table[code]=label;
}
static const char *oracle_method(int code){
    static const char *table[256];
    static int ready;
#ifdef AT_ANY
    if(code==AT_ANY)return "Any attack";
#endif
    if(!ready){
#ifdef AT_NONE
        oracle_label(table,AT_NONE,"Passive");
#endif
#ifdef AT_CLAW
        oracle_label(table,AT_CLAW,"Claw");
#endif
#ifdef AT_BITE
        oracle_label(table,AT_BITE,"Bite");
#endif
#ifdef AT_KICK
        oracle_label(table,AT_KICK,"Kick");
#endif
#ifdef AT_BUTT
        oracle_label(table,AT_BUTT,"Headbutt");
#endif
#ifdef AT_TUCH
        oracle_label(table,AT_TUCH,"Touch");
#endif
#ifdef AT_STNG
        oracle_label(table,AT_STNG,"Sting");
#endif
#ifdef AT_HUGS
        oracle_label(table,AT_HUGS,"Hug");
#endif
#ifdef AT_SCRA
        oracle_label(table,AT_SCRA,"Scratch");
#endif
#ifdef AT_LASH
        oracle_label(table,AT_LASH,"Lash");
#endif
#ifdef AT_SPIT
        oracle_label(table,AT_SPIT,"Spit");
#endif
#ifdef AT_ENGL
        oracle_label(table,AT_ENGL,"Engulf");
#endif
#ifdef AT_BREA
        oracle_label(table,AT_BREA,"Breath");
#endif
#ifdef AT_EXPL
        oracle_label(table,AT_EXPL,"Explosion");
#endif
#ifdef AT_BOOM
        oracle_label(table,AT_BOOM,"Death burst");
#endif
#ifdef AT_GAZE
        oracle_label(table,AT_GAZE,"Gaze");
#endif
#ifdef AT_TENT
        oracle_label(table,AT_TENT,"Tentacle");
#endif
#ifdef AT_TRAM
        oracle_label(table,AT_TRAM,"Trample");
#endif
#ifdef AT_BEAM
        oracle_label(table,AT_BEAM,"Beam");
#endif
#ifdef AT_RATH
        oracle_label(table,AT_RATH,"Thorns");
#endif
#ifdef AT_MULTIPLY
        oracle_label(table,AT_MULTIPLY,"Multiply");
#endif
#ifdef AT_WEAP
        oracle_label(table,AT_WEAP,"Weapon");
#endif
#ifdef AT_MAGC
        oracle_label(table,AT_MAGC,"Spell");
#endif
        ready=1;
    }
    return code>=0 && code<256 ? table[code] : NULL;
}
static const char *oracle_effect(int code){
    static const char *table[256];
    static int ready;
#ifdef AD_ANY
    if(code==AD_ANY)return "any effect";
#endif
    if(!ready){
#ifdef AD_PHYS
        oracle_label(table,AD_PHYS,"physical");
#endif
#ifdef AD_MAGM
        oracle_label(table,AD_MAGM,"magic missile");
#endif
#ifdef AD_FIRE
        oracle_label(table,AD_FIRE,"fire");
#endif
#ifdef AD_COLD
        oracle_label(table,AD_COLD,"cold");
#endif
#ifdef AD_SLEE
        oracle_label(table,AD_SLEE,"sleep");
#endif
#ifdef AD_DISN
        oracle_label(table,AD_DISN,"disintegration");
#endif
#ifdef AD_ELEC
        oracle_label(table,AD_ELEC,"shock");
#endif
#ifdef AD_DRST
        oracle_label(table,AD_DRST,"strength poison");
#endif
#ifdef AD_ACID
        oracle_label(table,AD_ACID,"acid");
#endif
#ifdef AD_LITE
        oracle_label(table,AD_LITE,"light");
#endif
#ifdef AD_SPC2
        oracle_label(table,AD_SPC2,"special ray");
#endif
#ifdef AD_BLND
        oracle_label(table,AD_BLND,"blinding");
#endif
#ifdef AD_STUN
        oracle_label(table,AD_STUN,"stun");
#endif
#ifdef AD_SLOW
        oracle_label(table,AD_SLOW,"slow");
#endif
#ifdef AD_PLYS
        oracle_label(table,AD_PLYS,"paralysis");
#endif
#ifdef AD_DRLI
        oracle_label(table,AD_DRLI,"life drain");
#endif
#ifdef AD_DREN
        oracle_label(table,AD_DREN,"energy drain");
#endif
#ifdef AD_LEGS
        oracle_label(table,AD_LEGS,"wounded legs");
#endif
#ifdef AD_STON
        oracle_label(table,AD_STON,"petrify");
#endif
#ifdef AD_STCK
        oracle_label(table,AD_STCK,"adhesion");
#endif
#ifdef AD_SGLD
        oracle_label(table,AD_SGLD,"steal gold");
#endif
#ifdef AD_SITM
        oracle_label(table,AD_SITM,"theft");
#endif
#ifdef AD_SEDU
        oracle_label(table,AD_SEDU,"seduce and rob");
#endif
#ifdef AD_TLPT
        oracle_label(table,AD_TLPT,"teleport");
#endif
#ifdef AD_RUST
        oracle_label(table,AD_RUST,"rust");
#endif
#ifdef AD_CONF
        oracle_label(table,AD_CONF,"confusion");
#endif
#ifdef AD_DGST
        oracle_label(table,AD_DGST,"digest");
#endif
#ifdef AD_HEAL
        oracle_label(table,AD_HEAL,"healing");
#endif
#ifdef AD_WRAP
        oracle_label(table,AD_WRAP,"wrap");
#endif
#ifdef AD_WERE
        oracle_label(table,AD_WERE,"lycanthropy");
#endif
#ifdef AD_DRDX
        oracle_label(table,AD_DRDX,"drain Dex");
#endif
#ifdef AD_DRCO
        oracle_label(table,AD_DRCO,"drain Con");
#endif
#ifdef AD_DRIN
        oracle_label(table,AD_DRIN,"drain Int");
#endif
#ifdef AD_DISE
        oracle_label(table,AD_DISE,"disease");
#endif
#ifdef AD_DCAY
        oracle_label(table,AD_DCAY,"decay");
#endif
#ifdef AD_SSEX
        oracle_label(table,AD_SSEX,"seduce");
#endif
#ifdef AD_HALU
        oracle_label(table,AD_HALU,"hallucination");
#endif
#ifdef AD_DETH
        oracle_label(table,AD_DETH,"death");
#endif
#ifdef AD_PEST
        oracle_label(table,AD_PEST,"pestilence");
#endif
#ifdef AD_FAMN
        oracle_label(table,AD_FAMN,"famine");
#endif
#ifdef AD_SLIM
        oracle_label(table,AD_SLIM,"slime");
#endif
#ifdef AD_CALM
        oracle_label(table,AD_CALM,"calm");
#endif
#ifdef AD_ENCH
        oracle_label(table,AD_ENCH,"disenchant");
#endif
#ifdef AD_POLY
        oracle_label(table,AD_POLY,"polymorph");
#endif
#ifdef AD_CORR
        oracle_label(table,AD_CORR,"corrosion");
#endif
#ifdef AD_TCKL
        oracle_label(table,AD_TCKL,"tickle");
#endif
#ifdef AD_NGRA
        oracle_label(table,AD_NGRA,"erase engraving");
#endif
#ifdef AD_GLIB
        oracle_label(table,AD_GLIB,"disarm");
#endif
#ifdef AD_DARK
        oracle_label(table,AD_DARK,"darkness");
#endif
#ifdef AD_WTHR
        oracle_label(table,AD_WTHR,"wither");
#endif
#ifdef AD_LUCK
        oracle_label(table,AD_LUCK,"bad luck");
#endif
#ifdef AD_NUMB
        oracle_label(table,AD_NUMB,"numb");
#endif
#ifdef AD_FRZE
        oracle_label(table,AD_FRZE,"freeze");
#endif
#ifdef AD_DISP
        oracle_label(table,AD_DISP,"displace");
#endif
#ifdef AD_BURN
        oracle_label(table,AD_BURN,"burn");
#endif
#ifdef AD_FEAR
        oracle_label(table,AD_FEAR,"fear");
#endif
#ifdef AD_NPRO
        oracle_label(table,AD_NPRO,"weaken defense");
#endif
#ifdef AD_POIS
        oracle_label(table,AD_POIS,"stat poison");
#endif
#ifdef AD_THIR
        oracle_label(table,AD_THIR,"life leech");
#endif
#ifdef AD_LAVA
        oracle_label(table,AD_LAVA,"lava");
#endif
#ifdef AD_FAKE
        oracle_label(table,AD_FAKE,"false messages");
#endif
#ifdef AD_LETH
        oracle_label(table,AD_LETH,"amnesia");
#endif
#ifdef AD_CNCL
        oracle_label(table,AD_CNCL,"cancellation");
#endif
#ifdef AD_BANI
        oracle_label(table,AD_BANI,"banish");
#endif
#ifdef AD_WISD
        oracle_label(table,AD_WISD,"drain Wis");
#endif
#ifdef AD_SHRD
        oracle_label(table,AD_SHRD,"shred armor");
#endif
#ifdef AD_WET
        oracle_label(table,AD_WET,"drench");
#endif
#ifdef AD_SUCK
        oracle_label(table,AD_SUCK,"strip gear");
#endif
#ifdef AD_MALK
        oracle_label(table,AD_MALK,"shock grip");
#endif
#ifdef AD_UVUU
        oracle_label(table,AD_UVUU,"head spike");
#endif
#ifdef AD_ABDC
        oracle_label(table,AD_ABDC,"abduct");
#endif
#ifdef AD_AXUS
        oracle_label(table,AD_AXUS,"elemental counter");
#endif
#ifdef AD_CHKH
        oracle_label(table,AD_CHKH,"rising damage");
#endif
#ifdef AD_HODS
        oracle_label(table,AD_HODS,"mirror damage");
#endif
#ifdef AD_CHRN
        oracle_label(table,AD_CHRN,"cursed horn");
#endif
#ifdef AD_WEEP
        oracle_label(table,AD_WEEP,"exile or drain");
#endif
#ifdef AD_VAMP
        oracle_label(table,AD_VAMP,"blood drain");
#endif
#ifdef AD_WEBS
        oracle_label(table,AD_WEBS,"web");
#endif
#ifdef AD_STTP
        oracle_label(table,AD_STTP,"teleport gear");
#endif
#ifdef AD_DEPR
        oracle_label(table,AD_DEPR,"depression");
#endif
#ifdef AD_WRAT
        oracle_label(table,AD_WRAT,"wrath");
#endif
#ifdef AD_LAZY
        oracle_label(table,AD_LAZY,"sloth");
#endif
#ifdef AD_DRCH
        oracle_label(table,AD_DRCH,"drain Cha");
#endif
#ifdef AD_DFOO
        oracle_label(table,AD_DFOO,"pride drain");
#endif
#ifdef AD_NEXU
        oracle_label(table,AD_NEXU,"nexus");
#endif
#ifdef AD_SOUN
        oracle_label(table,AD_SOUN,"sound");
#endif
#ifdef AD_GRAV
        oracle_label(table,AD_GRAV,"gravity");
#endif
#ifdef AD_INER
        oracle_label(table,AD_INER,"inertia");
#endif
#ifdef AD_TIME
        oracle_label(table,AD_TIME,"time");
#endif
#ifdef AD_MANA
        oracle_label(table,AD_MANA,"mana drain");
#endif
#ifdef AD_PLAS
        oracle_label(table,AD_PLAS,"plasma");
#endif
#ifdef AD_SKIL
        oracle_label(table,AD_SKIL,"skill loss");
#endif
#ifdef AD_VENO
        oracle_label(table,AD_VENO,"potent venom");
#endif
#ifdef AD_DREA
        oracle_label(table,AD_DREA,"dream eater");
#endif
#ifdef AD_NAST
        oracle_label(table,AD_NAST,"nasty trap");
#endif
#ifdef AD_BADE
        oracle_label(table,AD_BADE,"random affliction");
#endif
#ifdef AD_SLUD
        oracle_label(table,AD_SLUD,"acidic sludge");
#endif
#ifdef AD_ICUR
        oracle_label(table,AD_ICUR,"curse gear");
#endif
#ifdef AD_VULN
        oracle_label(table,AD_VULN,"vulnerability");
#endif
#ifdef AD_FUMB
        oracle_label(table,AD_FUMB,"fumble");
#endif
#ifdef AD_DIMN
        oracle_label(table,AD_DIMN,"dimness");
#endif
#ifdef AD_AMNE
        oracle_label(table,AD_AMNE,"forget map");
#endif
#ifdef AD_ICEB
        oracle_label(table,AD_ICEB,"ice");
#endif
#ifdef AD_VAPO
        oracle_label(table,AD_VAPO,"vaporize");
#endif
#ifdef AD_EDGE
        oracle_label(table,AD_EDGE,"stone edge");
#endif
#ifdef AD_VOMT
        oracle_label(table,AD_VOMT,"nausea");
#endif
#ifdef AD_LITT
        oracle_label(table,AD_LITT,"rapid sliming");
#endif
#ifdef AD_FREN
        oracle_label(table,AD_FREN,"frenzy");
#endif
#ifdef AD_NGEN
        oracle_label(table,AD_NGEN,"drain enchantment");
#endif
#ifdef AD_CHAO
        oracle_label(table,AD_CHAO,"chaos");
#endif
#ifdef AD_INSA
        oracle_label(table,AD_INSA,"insanity");
#endif
#ifdef AD_TRAP
        oracle_label(table,AD_TRAP,"trap");
#endif
#ifdef AD_WGHT
        oracle_label(table,AD_WGHT,"weight");
#endif
#ifdef AD_NTHR
        oracle_label(table,AD_NTHR,"nether");
#endif
#ifdef AD_ALIN
        oracle_label(table,AD_ALIN,"drain alignment");
#endif
#ifdef AD_SIN
        oracle_label(table,AD_SIN,"sin");
#endif
#ifdef AD_CONT
        oracle_label(table,AD_CONT,"contaminate");
#endif
#ifdef AD_AGGR
        oracle_label(table,AD_AGGR,"aggravate");
#endif
#ifdef AD_DEST
        oracle_label(table,AD_DEST,"destroy gear");
#endif
#ifdef AD_TREM
        oracle_label(table,AD_TREM,"trembling");
#endif
#ifdef AD_IDAM
        oracle_label(table,AD_IDAM,"damage gear");
#endif
#ifdef AD_ANTI
        oracle_label(table,AD_ANTI,"antimatter");
#endif
#ifdef AD_PAIN
        oracle_label(table,AD_PAIN,"pain");
#endif
#ifdef AD_TECH
        oracle_label(table,AD_TECH,"delay techniques");
#endif
#ifdef AD_MEMO
        oracle_label(table,AD_MEMO,"forget spells");
#endif
#ifdef AD_TRAI
        oracle_label(table,AD_TRAI,"training loss");
#endif
#ifdef AD_STAT
        oracle_label(table,AD_STAT,"stat loss");
#endif
#ifdef AD_NACU
        oracle_label(table,AD_NACU,"armor curse");
#endif
#ifdef AD_SANI
        oracle_label(table,AD_SANI,"sanity");
#endif
#ifdef AD_RBAD
        oracle_label(table,AD_RBAD,"severe affliction");
#endif
#ifdef AD_BLEE
        oracle_label(table,AD_BLEE,"bleeding");
#endif
#ifdef AD_SHAN
        oracle_label(table,AD_SHAN,"shank and disarm");
#endif
#ifdef AD_SCOR
        oracle_label(table,AD_SCOR,"score drain");
#endif
#ifdef AD_TERR
        oracle_label(table,AD_TERR,"change terrain");
#endif
#ifdef AD_FEMI
        oracle_label(table,AD_FEMI,"feminism trap");
#endif
#ifdef AD_LEVI
        oracle_label(table,AD_LEVI,"levitation");
#endif
#ifdef AD_MCRE
        oracle_label(table,AD_MCRE,"lower magic guard");
#endif
#ifdef AD_FLAM
        oracle_label(table,AD_FLAM,"flames");
#endif
#ifdef AD_DEBU
        oracle_label(table,AD_DEBU,"stat debuff");
#endif
#ifdef AD_UNPR
        oracle_label(table,AD_UNPR,"remove proofing");
#endif
#ifdef AD_NIVE
        oracle_label(table,AD_NIVE,"drain max HP/Pw");
#endif
#ifdef AD_TDRA
        oracle_label(table,AD_TDRA,"technique drain");
#endif
#ifdef AD_BLAS
        oracle_label(table,AD_BLAS,"blasphemy");
#endif
#ifdef AD_DROP
        oracle_label(table,AD_DROP,"drop gear");
#endif
#ifdef AD_DEBT
        oracle_label(table,AD_DEBT,"debt");
#endif
#ifdef AD_INVE
        oracle_label(table,AD_INVE,"invert");
#endif
#ifdef AD_WNCE
        oracle_label(table,AD_WNCE,"wince");
#endif
#ifdef AD_SWAP
        oracle_label(table,AD_SWAP,"swap");
#endif
#ifdef AD_TPTO
        oracle_label(table,AD_TPTO,"pull to attacker");
#endif
#ifdef AD_ILLU
        oracle_label(table,AD_ILLU,"illusion effect");
#endif
#ifdef AD_PART
        oracle_label(table,AD_PART,"randomized attack");
#endif
#ifdef AD_RUNS
        oracle_label(table,AD_RUNS,"preset trap");
#endif
#ifdef AD_DAMA
        oracle_label(table,AD_DAMA,"gear sabotage");
#endif
#ifdef AD_THIE
        oracle_label(table,AD_THIE,"random theft");
#endif
#ifdef AD_RAGN
        oracle_label(table,AD_RAGN,"Ragnarok");
#endif
#ifdef AD_DATA
        oracle_label(table,AD_DATA,"data loss");
#endif
#ifdef AD_MINA
        oracle_label(table,AD_MINA,"signature trap");
#endif
#ifdef AD_CAST
        oracle_label(table,AD_CAST,"random spell");
#endif
#ifdef AD_RNG
        oracle_label(table,AD_RNG,"random damage");
#endif
#ifdef AD_MIDI
        oracle_label(table,AD_MIDI,"signature attack");
#endif
#ifdef AD_CLRC
        oracle_label(table,AD_CLRC,"clerical spell");
#endif
#ifdef AD_SPEL
        oracle_label(table,AD_SPEL,"arcane spell");
#endif
#ifdef AD_RBRE
        oracle_label(table,AD_RBRE,"random breath");
#endif
#ifdef AD_SAMU
        oracle_label(table,AD_SAMU,"Amulet theft");
#endif
#ifdef AD_ENDS
        oracle_label(table,AD_ENDS,"reserved effect");
#endif
#ifdef AD_CURS
        oracle_label(table,AD_CURS,"random curse");
#endif
        ready=1;
    }
    return code>=0 && code<256 ? table[code] : NULL;
}
static void oracle_add(char *out,size_t cap,const char *word){
    size_t n=strlen(out);
    if(n+strlen(word)+(n?2:0)>=cap)return;
    if(n)strcat(out,", ");
    strcat(out,word);
}
/* Mirror hack.c:mon_wounds without asking for the randomized hallucination
   text or touching the game RNG. Healthy is the sixth band for observers
   who could detect a wound. test_wounds.py checks the upstream boundaries. */
static int oracle_wounds(struct monst *m){
    int hp=m->mhp, maxhp=m->mhpmax;
    if(hp<1 || maxhp<1 || Hallucination)return 0;
    if(!(canseemon(m) || (u.ustuck==m && u.uswallow && !Blind)))return 0;
    if(!Race_if(PM_HERBALIST) && !Race_if(PM_ALCHEMIST) &&
       !Role_if(PM_HEALER) && !Role_if(PM_SCIENTIST) && !Role_if(PM_EMPATH) &&
       !Role_if(PM_NECROMANCER) && !Role_if(PM_UNDERTAKER) &&
       monstersoundtype(m)!=MS_PAIN)return 0;
    if(hp==maxhp)return 6;
    if(hp<=maxhp/6)return 1;
    if(hp<=maxhp/4)return 2;
    if(hp<=maxhp/3)return 3;
    if(hp<=3LL*maxhp/4)return 4;
    return 5;
}
static void oracle_profile(OracleMonster *r,struct monst *m){
    int i;
    const struct permonst *p=m->data;
    const char *species=p->mname?p->mname:"Creature";
    r->uid=m->m_id;
    r->wounds=oracle_wounds(m);
    r->level=m->m_lev;
    r->ac=p->ac;r->speed=p->mmove;r->mr=p->mr;
    r->alignment=p->maligntyp;
    r->attitude=m->mtame?2:(m->mpeaceful?1:0);
    snprintf(r->species,sizeof r->species,"%s",species);
    if(m->mnamelth && m->mxlth>=0 && *NAME(m))
        snprintf(r->name,sizeof r->name,"%.*s",(int)m->mnamelth,NAME(m));
    else snprintf(r->name,sizeof r->name,"%s",species);
#define ORACLE_FLAG(bit,label) if(p->mresists & (bit))oracle_add(r->defenses,sizeof r->defenses,label)
    ORACLE_FLAG(MR_FIRE,"fire");ORACLE_FLAG(MR_COLD,"cold");
    ORACLE_FLAG(MR_SLEEP,"sleep");ORACLE_FLAG(MR_DISINT,"disintegration");
    ORACLE_FLAG(MR_ELEC,"shock");ORACLE_FLAG(MR_POISON,"poison");
    ORACLE_FLAG(MR_ACID,"acid");ORACLE_FLAG(MR_STONE,"petrification");
    ORACLE_FLAG(MR_DEATH,"death");ORACLE_FLAG(MR_DRAIN,"drain");
#undef ORACLE_FLAG
#define ORACLE_TRAIT(condition,label) if(condition)oracle_add(r->traits,sizeof r->traits,label)
    ORACLE_TRAIT(m->msleeping,"asleep");
    ORACLE_TRAIT(!m->mcanmove,"immobile");
    ORACLE_TRAIT(m->mflee,"fleeing");
    ORACLE_TRAIT(m->mtrapped,"trapped");
    ORACLE_TRAIT(m->mstun,"stunned");
    ORACLE_TRAIT(m->mconf,"confused");
    ORACLE_TRAIT(!m->mcansee,"blind");
    ORACLE_TRAIT(m->mspeed==MFAST,"hasted");
    ORACLE_TRAIT(m->mspeed==MSLOW,"slowed");
    ORACLE_TRAIT(p->mflags2&M2_UNDEAD,"undead");
    ORACLE_TRAIT(p->mflags2&M2_DEMON,"demon");
    ORACLE_TRAIT(p->mflags2&M2_GIANT,"giant");
    ORACLE_TRAIT(p->mflags2&M2_VAMPIRE,"vampire");
    ORACLE_TRAIT(p->mflags1&M1_FLY,"flies");
    ORACLE_TRAIT(p->mflags1&M1_SWIM,"swims");
    ORACLE_TRAIT(p->mflags1&M1_WALLWALK,"phases");
    ORACLE_TRAIT(p->mflags1&M1_REGEN,"regenerates");
    ORACLE_TRAIT(p->mflags1&M1_TPORT,"teleports");
    ORACLE_TRAIT(p->mflags1&M1_SEE_INVIS,"sees invisible");
    ORACLE_TRAIT(p->mflags1&M1_POIS,"poisonous");
    ORACLE_TRAIT(p->mflags1&M1_MINDLESS,"mindless");
    ORACLE_TRAIT(p->mflags2&M2_MAGIC,"seeks magic");
#undef ORACLE_TRAIT
    for(i=0;i<NATTK && r->attack_count<8;i++){
        const struct attack *a=&p->mattk[i];
        const char *method=oracle_method(a->aatyp),*effect=oracle_effect(a->adtyp);
        char number[24],kind[24],dice[24]="";
        if(!a->aatyp&&!a->adtyp&&!a->damn&&!a->damd)continue;
        if(!effect){snprintf(number,sizeof number,"effect %d",(int)a->adtyp);effect=number;}
        if(!method){snprintf(kind,sizeof kind,"Attack %d",(int)a->aatyp);method=kind;}
        if(a->damn && a->damd)snprintf(dice,sizeof dice,"  %dd%d",(int)a->damn,(int)a->damd);
        snprintf(r->attacks[r->attack_count++],sizeof r->attacks[0],"%s%s  %s",method,dice,effect);
    }
}
/* Only classify the symbol in the display buffer. A disguised wall stays
   a wall, and a trap can only glow if its own symbol is on the screen. */
static int oracle_light_kind(int symbol){
    switch(symbol){
    case S_room: case S_darkroom: case S_corr: case S_litcorr: case S_cloud:
    case S_ndoor: case S_vodoor: case S_hodoor:
    case S_vodbridge: case S_hodbridge:
    case S_upstair: case S_dnstair: case S_upladder: case S_dnladder:
    case S_snow: case S_ash: case S_sand: case S_pavedfloor:
    case S_highway: case S_grassland: case S_cryptfloor:
        return FX_FLOOR;
    case S_vwall: case S_hwall: case S_tlcorn: case S_trcorn:
    case S_blcorn: case S_brcorn: case S_crwall:
    case S_tuwall: case S_tdwall: case S_tlwall: case S_trwall:
    case S_rockwall: case S_gravewall: case S_tunnelwall: case S_dungwall:
    case S_vcdoor: case S_hcdoor: case S_vcdbridge: case S_hcdbridge:
        return FX_WALL;
    case S_lava: return FX_LAVA;
    case S_burningwagon: case S_fire_trap: return FX_FLAME;
    case S_magic_portal: case S_pentagram: return FX_PORTAL;
    case S_fountain: return FX_FOUNTAIN;
    case S_pool: case S_water: case S_crystalwater: return FX_WATER;
    case S_ice: return FX_ICE;
    case S_altar: return FX_ALTAR;
    case S_nethermist: return FX_MIST;
    default: return FX_NONE;
    }
}
/* Outside sight, use only an explored map square, the tty's existing
   glyph and the hero's remembered layers. memory_glyph() itself can
   roll random effects, so never call it from the renderer. */
static void oracle_memory(OracleState *s,int x,int y){
#ifdef DISPLAY_LAYERS
    int g,bg,t,kind,shown=tile_frames[y][x].tile;
    if(!level.flags.hero_memory || !levl[x][y].seenv ||
       levl[x][y].mem_invis || shown<=0)return;
    g=glyph_at(x,y);
    bg=levl[x][y].mem_bg;
    if(levl[x][y].mem_obj){
        int id=levl[x][y].mem_obj-1;
        if(levl[x][y].mem_corpse){
            if(!glyph_is_body(g) || g!=GLYPH_BODY_OFF+id || tile_choice(g,0)!=shown)return;
        }else if(!glyph_is_normal_object(g) || g!=GLYPH_OBJ_OFF+id ||
                 tile_frames[y][x].glyph!=g)return;
        /* Do not expose a trap or special feature under an old item. */
        s->remembered_item[y][x-1]=shown;
        if(bg!=S_room && bg!=S_darkroom && bg!=S_corr && bg!=S_litcorr)return;
    }else if(levl[x][y].mem_trap){
        /* Dim only the already displayed trap. Do not light it or
           consult the terrain underneath it. */
        if(g==GLYPH_CMAP_OFF+MAXDCHARS+levl[x][y].mem_trap-1 &&
           g<GLYPH_CMAP_OFF+S_vbeam && tile_choice(g,0)==shown)
            s->terrain_sight[y][x-1]=-shown;
        return;
    }else if(g!=GLYPH_CMAP_OFF+bg)return;
    if(bg<=S_stone || bg>=MAXDCHARS || bg==S_grayglyph)return;
    t=tile_choice(GLYPH_CMAP_OFF+bg,0);
    if(t<=0 || (!s->remembered_item[y][x-1] && t!=shown))return;
    s->terrain_sight[y][x-1]=-t;
    kind=oracle_light_kind(bg);
    if(!kind)return;
    s->light[y][x-1].tile=t;
    s->light[y][x-1].kind=(unsigned char)kind;
#else
    (void)s;(void)x;(void)y;
#endif
}
/* Accept only the item, corpse or terrain already on the tty. Its
   glyph buffer can run ahead during a redraw. Exclude blank cells,
   disguises handled by the caller, beams and explosion frames. */
static int oracle_surface(int x,int y,int g){
    int shown=tile_frames[y][x].tile;
    if(shown<=0)return 0;
    if(glyph_is_normal_object(g))return tile_frames[y][x].glyph==g?shown:0;
    if(!glyph_is_body(g) &&
       (g<=GLYPH_CMAP_OFF+S_stone || g>=GLYPH_EXPLODE_OFF ||
        g==GLYPH_CMAP_OFF+S_grayglyph || g>=GLYPH_CMAP_OFF+S_vbeam))return 0;
    return tile_choice(g,0)==shown?shown:0;
}
/* Hiding under an object or being invisible can leave only a floor
   glyph, even without a tty update. Track that square independently
   of lighting and the look cursor. Never read an object under the hero. */
static void oracle_cover(OracleState *s){
    int x=u.ux,y=u.uy;
    if(youmonst.m_ap_type!=M_AP_NOTHING || !cansee(x,y))return;
    s->cover_tile=oracle_surface(x,y,glyph_at(x,y));
    if(s->cover_tile){s->cover_x=x-1;s->cover_y=y;}
}
static void oracle_lights(OracleState *s){
    int x,y,g,kind,t;
    struct obj *o;
    if(u.currentweather==WEATHER_FOG)return;
    /* Match the visible "(lit)" inventory state. Do not infer a light
       source from an item's hidden identity, power or remaining fuel. */
    for(o=invent;o;o=o->nobj){
        if(!o->lamplit || o->where!=OBJ_INVENT || !o->dknown ||
           o->oinvis || o->oinvisreal || o->oclass!=TOOL_CLASS)continue;
        if(ignitable(o) || o->otyp==MAGIC_LAMP
#ifdef FEANORIAN_LAMP
           || o->otyp==FEANORIAN_LAMP
#endif
        ){
            s->lit_tool=1;
            break;
        }
    }
    for(y=0;y<21;y++)for(x=1;x<=79;x++){
        if(x==u.ux && y==u.uy)continue;
        if(!cansee(x,y)){oracle_memory(s,x,y);continue;}
        g=glyph_at(x,y);
        t=oracle_surface(x,y,g);
        if(!t)continue;
        /* Reflect light around a visible item without looking beneath it. */
        if(glyph_is_normal_object(g) || glyph_is_body(g)){
            s->backdrop[y][x-1]=t;
            continue;
        }
        s->terrain_sight[y][x-1]=t;
        kind=oracle_light_kind(g-GLYPH_CMAP_OFF);
        if(kind==FX_NONE)continue;
        s->light[y][x-1].tile=t;
        s->light[y][x-1].kind=(unsigned char)kind;
    }
}
static void oracle_sync(void){
    static OracleState frame0;
    struct monst *m;
    OracleState *s=&frame0;
    memset(s,0,(size_t)((char *)s->monsters-(char *)s));
    if(!youmonst.data || !viz_array || program_state.gameover || restoring ||
       !isok(u.ux,u.uy) || !u.ulevel || PlayerUninformation || UninformationXtra){
        tile_oracle(s);return;
    }
    s->valid=1;
    s->polymorphed=Upolyd?1:0;
    s->hp=Upolyd?u.mh:u.uhp;s->maxhp=Upolyd?u.mhmax:u.uhpmax;
    s->mp=u.uen;s->maxmp=u.uenmax;s->ac=u.uac;
    s->level=u.ulevel;s->turn=(int)moves;s->depth=depth(&u.uz);
    s->str=ACURR(A_STR);s->dex=ACURR(A_DEX);s->con=ACURR(A_CON);
    s->intel=ACURR(A_INT);s->wis=ACURR(A_WIS);s->cha=ACURR(A_CHA);
#ifndef GOLDOBJ
    s->gold=u.ugold;
#else
    s->gold=money_cnt(invent);
#endif
    snprintf(s->name,sizeof s->name,"%s",plname);
    if(!zone_obscured() && !MonsterGlyphHallu && !u.uburied){
        oracle_cover(s);
        oracle_lights(s);
        for(m=fmon;m && s->count<ORACLE_MAX;m=m->nmon){
            int x=m->mx,y=m->my,g,k,t;
            OracleMonster *r;
            if(!m->data || !m->m_id || DEADMONSTER(m) || !isok(x,y) ||
               (x==u.ux && y==u.uy) || !cansee(x,y) || m->mundetected ||
               m->m_ap_type!=M_AP_NOTHING || !mon_visible(m))continue;
            g=glyph_at(x,y);
            if(!glyph_is_normal_monster(g) && !glyph_is_pet(g))continue;
            k=glyph_to_mon(g);
            if(k<0 || k>=NUMMONS || m->data!=&mons[k])continue;
            t=tile_choice(g,0);
            if(t<=0)continue;
            r=&s->monsters[s->count++];
            memset(r,0,sizeof *r);
            r->x=x-1;r->y=y;r->tile=t;
            oracle_profile(r,m);
        }
    }
    tile_oracle(s);
}


