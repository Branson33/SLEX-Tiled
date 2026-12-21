/* Only compiled for the Windows renderer. Do not evaluate combat, generate
   names via randomized reporting routines, or call glyph generation here.
   Read the actual glyph already authorized by the engine. */
#include "oracle.h"
static const char *oracle_method(int code){
    switch(code){
#ifdef AT_NONE
    case AT_NONE:return "Passive";
#endif
#ifdef AT_CLAW
    case AT_CLAW:return "Claw";
#endif
#ifdef AT_BITE
    case AT_BITE:return "Bite";
#endif
#ifdef AT_KICK
    case AT_KICK:return "Kick";
#endif
#ifdef AT_BUTT
    case AT_BUTT:return "Headbutt";
#endif
#ifdef AT_TUCH
    case AT_TUCH:return "Touch";
#endif
#ifdef AT_STNG
    case AT_STNG:return "Sting";
#endif
#ifdef AT_HUGS
    case AT_HUGS:return "Hug";
#endif
#ifdef AT_SCRA
    case AT_SCRA:return "Scratch";
#endif
#ifdef AT_LASH
    case AT_LASH:return "Lash";
#endif
#ifdef AT_SPIT
    case AT_SPIT:return "Spit";
#endif
#ifdef AT_ENGL
    case AT_ENGL:return "Engulf";
#endif
#ifdef AT_BREA
    case AT_BREA:return "Breath";
#endif
#ifdef AT_EXPL
    case AT_EXPL:return "Explosion";
#endif
#ifdef AT_BOOM
    case AT_BOOM:return "Death burst";
#endif
#ifdef AT_GAZE
    case AT_GAZE:return "Gaze";
#endif
#ifdef AT_TENT
    case AT_TENT:return "Tentacle";
#endif
#ifdef AT_TRAM
    case AT_TRAM:return "Trample";
#endif
#ifdef AT_BEAM
    case AT_BEAM:return "Beam";
#endif
#ifdef AT_RATH
    case AT_RATH:return "Thorns";
#endif
#ifdef AT_MULTIPLY
    case AT_MULTIPLY:return "Multiply";
#endif
#ifdef AT_WEAP
    case AT_WEAP:return "Weapon";
#endif
#ifdef AT_MAGC
    case AT_MAGC:return "Spell";
#endif
    default:return NULL;
    }
}
static const char *oracle_effect(int code){
    switch(code){
#ifdef AD_PHYS
    case AD_PHYS:return "physical";
#endif
#ifdef AD_MAGM
    case AD_MAGM:return "magic missile";
#endif
#ifdef AD_FIRE
    case AD_FIRE:return "fire";
#endif
#ifdef AD_COLD
    case AD_COLD:return "cold";
#endif
#ifdef AD_SLEE
    case AD_SLEE:return "sleep";
#endif
#ifdef AD_DISN
    case AD_DISN:return "disintegration";
#endif
#ifdef AD_ELEC
    case AD_ELEC:return "shock";
#endif
#ifdef AD_DRST
    case AD_DRST:return "poison";
#endif
#ifdef AD_ACID
    case AD_ACID:return "acid";
#endif
#ifdef AD_LITE
    case AD_LITE:return "light";
#endif
#ifdef AD_SPC2
    case AD_SPC2:return "special";
#endif
#ifdef AD_BLND
    case AD_BLND:return "blinding";
#endif
#ifdef AD_STUN
    case AD_STUN:return "stun";
#endif
#ifdef AD_SLOW
    case AD_SLOW:return "slow";
#endif
#ifdef AD_PLYS
    case AD_PLYS:return "paralysis";
#endif
#ifdef AD_DRLI
    case AD_DRLI:return "life drain";
#endif
#ifdef AD_DREN
    case AD_DREN:return "energy drain";
#endif
#ifdef AD_LEGS
    case AD_LEGS:return "wounded legs";
#endif
#ifdef AD_STON
    case AD_STON:return "petrify";
#endif
#ifdef AD_STCK
    case AD_STCK:return "stick";
#endif
#ifdef AD_SGLD
    case AD_SGLD:return "steal gold";
#endif
#ifdef AD_SITM
    case AD_SITM:return "theft";
#endif
#ifdef AD_SEDU
    case AD_SEDU:return "seduce";
#endif
#ifdef AD_TLPT
    case AD_TLPT:return "teleport";
#endif
#ifdef AD_RUST
    case AD_RUST:return "rust";
#endif
#ifdef AD_CONF
    case AD_CONF:return "confusion";
#endif
#ifdef AD_DGST
    case AD_DGST:return "digest";
#endif
#ifdef AD_HEAL
    case AD_HEAL:return "healing";
#endif
#ifdef AD_WRAP
    case AD_WRAP:return "wrap";
#endif
#ifdef AD_WERE
    case AD_WERE:return "lycanthropy";
#endif
#ifdef AD_DRDX
    case AD_DRDX:return "drain Dex";
#endif
#ifdef AD_DRCO
    case AD_DRCO:return "drain Con";
#endif
#ifdef AD_DRIN
    case AD_DRIN:return "drain Int";
#endif
#ifdef AD_DISE
    case AD_DISE:return "disease";
#endif
#ifdef AD_DCAY
    case AD_DCAY:return "decay";
#endif
#ifdef AD_SSEX
    case AD_SSEX:return "seduce";
#endif
#ifdef AD_HALU
    case AD_HALU:return "hallucination";
#endif
#ifdef AD_DETH
    case AD_DETH:return "death";
#endif
#ifdef AD_PEST
    case AD_PEST:return "pestilence";
#endif
#ifdef AD_FAMN
    case AD_FAMN:return "famine";
#endif
#ifdef AD_SLIM
    case AD_SLIM:return "slime";
#endif
#ifdef AD_CALM
    case AD_CALM:return "calm";
#endif
#ifdef AD_ENCH
    case AD_ENCH:return "disenchant";
#endif
#ifdef AD_POLY
    case AD_POLY:return "polymorph";
#endif
#ifdef AD_CORR
    case AD_CORR:return "corrosion";
#endif
#ifdef AD_TCKL
    case AD_TCKL:return "tickle";
#endif
#ifdef AD_NGRA
    case AD_NGRA:return "erase";
#endif
#ifdef AD_GLIB
    case AD_GLIB:return "disarm";
#endif
#ifdef AD_DARK
    case AD_DARK:return "darkness";
#endif
#ifdef AD_WTHR
    case AD_WTHR:return "wither";
#endif
#ifdef AD_LUCK
    case AD_LUCK:return "bad luck";
#endif
#ifdef AD_NUMB
    case AD_NUMB:return "numb";
#endif
#ifdef AD_FRZE
    case AD_FRZE:return "freeze";
#endif
#ifdef AD_DISP
    case AD_DISP:return "displace";
#endif
#ifdef AD_BURN
    case AD_BURN:return "burn";
#endif
#ifdef AD_FEAR
    case AD_FEAR:return "fear";
#endif
#ifdef AD_NPRO
    case AD_NPRO:return "weaken armor";
#endif
#ifdef AD_POIS
    case AD_POIS:return "poison";
#endif
#ifdef AD_THIR
    case AD_THIR:return "leech";
#endif
#ifdef AD_LAVA
    case AD_LAVA:return "lava";
#endif
#ifdef AD_FAKE
    case AD_FAKE:return "false messages";
#endif
#ifdef AD_LETH
    case AD_LETH:return "amnesia";
#endif
#ifdef AD_CNCL
    case AD_CNCL:return "cancel";
#endif
#ifdef AD_BANI
    case AD_BANI:return "banish";
#endif
#ifdef AD_WISD
    case AD_WISD:return "drain Wis";
#endif
#ifdef AD_SHRD
    case AD_SHRD:return "shred";
#endif
#ifdef AD_WET
    case AD_WET:return "drench";
#endif
#ifdef AD_SUCK
    case AD_SUCK:return "strip gear";
#endif
#ifdef AD_MALK
    case AD_MALK:return "shock grip";
#endif
#ifdef AD_UVUU
    case AD_UVUU:return "head spike";
#endif
#ifdef AD_ABDC
    case AD_ABDC:return "abduct";
#endif
#ifdef AD_AXUS
    case AD_AXUS:return "elements";
#endif
#ifdef AD_CHKH
    case AD_CHKH:return "escalation";
#endif
#ifdef AD_HODS
    case AD_HODS:return "mirror";
#endif
#ifdef AD_CHRN
    case AD_CHRN:return "cursed horn";
#endif
#ifdef AD_WEEP
    case AD_WEEP:return "exile";
#endif
#ifdef AD_VAMP
    case AD_VAMP:return "blood drain";
#endif
#ifdef AD_WEBS
    case AD_WEBS:return "web";
#endif
#ifdef AD_STTP
    case AD_STTP:return "teleport gear";
#endif
#ifdef AD_DEPR
    case AD_DEPR:return "depression";
#endif
#ifdef AD_WRAT
    case AD_WRAT:return "wrath";
#endif
#ifdef AD_LAZY
    case AD_LAZY:return "sloth";
#endif
#ifdef AD_DRCH
    case AD_DRCH:return "drain Cha";
#endif
#ifdef AD_DFOO
    case AD_DFOO:return "pride";
#endif
#ifdef AD_NEXU
    case AD_NEXU:return "nexus";
#endif
#ifdef AD_SOUN
    case AD_SOUN:return "sound";
#endif
#ifdef AD_GRAV
    case AD_GRAV:return "gravity";
#endif
#ifdef AD_INER
    case AD_INER:return "inertia";
#endif
#ifdef AD_TIME
    case AD_TIME:return "time";
#endif
#ifdef AD_MANA
    case AD_MANA:return "mana drain";
#endif
#ifdef AD_PLAS
    case AD_PLAS:return "plasma";
#endif
#ifdef AD_SKIL
    case AD_SKIL:return "skill loss";
#endif
#ifdef AD_VENO
    case AD_VENO:return "venom";
#endif
#ifdef AD_DREA
    case AD_DREA:return "dream eater";
#endif
#ifdef AD_NAST
    case AD_NAST:return "nasty trap";
#endif
#ifdef AD_BADE
    case AD_BADE:return "affliction";
#endif
#ifdef AD_SLUD
    case AD_SLUD:return "sludge";
#endif
#ifdef AD_ICUR
    case AD_ICUR:return "curse gear";
#endif
#ifdef AD_VULN
    case AD_VULN:return "vulnerability";
#endif
#ifdef AD_FUMB
    case AD_FUMB:return "fumble";
#endif
#ifdef AD_DIMN
    case AD_DIMN:return "dimness";
#endif
#ifdef AD_AMNE
    case AD_AMNE:return "forget map";
#endif
#ifdef AD_ICEB
    case AD_ICEB:return "ice";
#endif
#ifdef AD_VAPO
    case AD_VAPO:return "vaporize";
#endif
#ifdef AD_EDGE
    case AD_EDGE:return "stone edge";
#endif
#ifdef AD_VOMT
    case AD_VOMT:return "nausea";
#endif
#ifdef AD_LITT
    case AD_LITT:return "litter";
#endif
#ifdef AD_FREN
    case AD_FREN:return "frenzy";
#endif
#ifdef AD_NGEN
    case AD_NGEN:return "weaken gear";
#endif
#ifdef AD_CHAO
    case AD_CHAO:return "chaos";
#endif
#ifdef AD_INSA
    case AD_INSA:return "insanity";
#endif
#ifdef AD_TRAP
    case AD_TRAP:return "trap";
#endif
#ifdef AD_WGHT
    case AD_WGHT:return "weight";
#endif
#ifdef AD_NTHR
    case AD_NTHR:return "nether";
#endif
#ifdef AD_ALIN
    case AD_ALIN:return "alignment";
#endif
#ifdef AD_SIN
    case AD_SIN:return "sin";
#endif
#ifdef AD_CONT
    case AD_CONT:return "contaminate";
#endif
#ifdef AD_AGGR
    case AD_AGGR:return "aggravate";
#endif
#ifdef AD_DEST
    case AD_DEST:return "destroy gear";
#endif
#ifdef AD_TREM
    case AD_TREM:return "tremble";
#endif
#ifdef AD_IDAM
    case AD_IDAM:return "damage gear";
#endif
#ifdef AD_ANTI
    case AD_ANTI:return "antimatter";
#endif
#ifdef AD_PAIN
    case AD_PAIN:return "pain";
#endif
#ifdef AD_TECH
    case AD_TECH:return "impair tech";
#endif
#ifdef AD_MEMO
    case AD_MEMO:return "forget spells";
#endif
#ifdef AD_TRAI
    case AD_TRAI:return "lose training";
#endif
#ifdef AD_STAT
    case AD_STAT:return "stat loss";
#endif
#ifdef AD_NACU
    case AD_NACU:return "armor curse";
#endif
#ifdef AD_SANI
    case AD_SANI:return "sanity";
#endif
#ifdef AD_RBAD
    case AD_RBAD:return "affliction";
#endif
#ifdef AD_BLEE
    case AD_BLEE:return "bleeding";
#endif
#ifdef AD_SHAN
    case AD_SHAN:return "shank";
#endif
#ifdef AD_SCOR
    case AD_SCOR:return "score drain";
#endif
#ifdef AD_TERR
    case AD_TERR:return "terrain";
#endif
#ifdef AD_FEMI
    case AD_FEMI:return "trap effect";
#endif
#ifdef AD_LEVI
    case AD_LEVI:return "levitation";
#endif
#ifdef AD_MCRE
    case AD_MCRE:return "reduce MC";
#endif
#ifdef AD_FLAM
    case AD_FLAM:return "flames";
#endif
#ifdef AD_DEBU
    case AD_DEBU:return "debuff";
#endif
#ifdef AD_UNPR
    case AD_UNPR:return "unproof";
#endif
#ifdef AD_NIVE
    case AD_NIVE:return "weaken";
#endif
#ifdef AD_TDRA
    case AD_TDRA:return "tech drain";
#endif
#ifdef AD_BLAS
    case AD_BLAS:return "blasphemy";
#endif
#ifdef AD_DROP
    case AD_DROP:return "drop gear";
#endif
#ifdef AD_DEBT
    case AD_DEBT:return "debt";
#endif
#ifdef AD_INVE
    case AD_INVE:return "invert";
#endif
#ifdef AD_WNCE
    case AD_WNCE:return "wince";
#endif
#ifdef AD_SWAP
    case AD_SWAP:return "swap";
#endif
#ifdef AD_TPTO
    case AD_TPTO:return "summon";
#endif
#ifdef AD_ILLU
    case AD_ILLU:return "illusion";
#endif
#ifdef AD_PART
    case AD_PART:return "variable";
#endif
#ifdef AD_RUNS
    case AD_RUNS:return "nasty trap";
#endif
#ifdef AD_DAMA
    case AD_DAMA:return "damage gear";
#endif
#ifdef AD_THIE
    case AD_THIE:return "theft";
#endif
#ifdef AD_RAGN
    case AD_RAGN:return "ragnarok";
#endif
#ifdef AD_DATA
    case AD_DATA:return "data loss";
#endif
#ifdef AD_MINA
    case AD_MINA:return "nasty effect";
#endif
#ifdef AD_CAST
    case AD_CAST:return "spell";
#endif
#ifdef AD_RNG
    case AD_RNG:return "random";
#endif
#ifdef AD_MIDI
    case AD_MIDI:return "variable";
#endif
#ifdef AD_CLRC
    case AD_CLRC:return "clerical";
#endif
#ifdef AD_SPEL
    case AD_SPEL:return "arcane";
#endif
#ifdef AD_RBRE
    case AD_RBRE:return "random breath";
#endif
#ifdef AD_SAMU
    case AD_SAMU:return "Amulet theft";
#endif
#ifdef AD_CURS
    case AD_CURS:return "curse";
#endif
    default:return NULL;
    }
}
static void oracle_add(char *out,size_t cap,const char *word){
    size_t n=strlen(out);
    if(n+strlen(word)+(n?2:0)>=cap)return;
    if(n)strcat(out,", ");
    strcat(out,word);
}
static void oracle_profile(OracleMonster *r,struct monst *m){
    int i;
    const struct permonst *p=m->data;
    const char *species=p->mname?p->mname:"Creature";
    r->uid=m->m_id;
    r->hp=m->mhp;r->maxhp=m->mhpmax;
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

