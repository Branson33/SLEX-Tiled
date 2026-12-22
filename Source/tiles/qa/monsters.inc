/* Disposable game test only. The fixture runs outside the turn loop. Each
 * temporary monster occupies one visible square, without entering fmon or
 * consuming a birth, taking a turn, picking up the coin or entering a save. */
#include "edog.h"
extern int qa_hero_at(int,int);
extern int qa_character_at(int,int);
/* MS_GRAKA intentionally substitutes a fresh terrain, trap, monster,
 * object or warning glyph. Verify what the game published before issuing
 * a direct test draw of that monster's own otherwise obscured tile. */
static void qa_mon_view(struct monst *m,int x,int y,int direct,FILE *trace){
    int g,t,expected=0;
    newsym(x,y);
    if(m->data->msound!=MS_GRAKA)return;
    flush_screen(1);
    g=glyph_at(x,y);
    /* In 2.99 MS_GRAKA can still display the actual pet or species.
       QA_FRAME checks the normal path when the glyph was unmodified. */
    if(g==direct)return;
    if(glyph_is_normal_monster(g)){
        t=glyph_to_mon(g);
        if(QA_SHIFT&&t>=PM_MAIL_DAEMON)t++;
        if(t<NUMMONS)expected=tileMon[t];
#ifdef SLEX_V50
        if(glyph_to_mon(g)==PM_MISNAMED_STARLIT_SKY || glyph_to_mon(g)==PM_WRONG_NAMED_STARLIT_SKY ||
           glyph_to_mon(g)==PM_ERRONEOUS_STARLIT_SKY)expected=tileMarker[1];
#endif
    }else if(glyph_is_normal_object(g)){
        t=QA_SLOT(objects[glyph_to_obj(g)].oc_descr_idx);
        if(t<NUM_OBJECTS)expected=tileObj[t];
    }else if(g>=GLYPH_CMAP_OFF&&g<GLYPH_EXPLODE_OFF)
        expected=tileTerrain[g-GLYPH_CMAP_OFF];
    else if(glyph_is_warning(g))expected=tileWarn[g-GLYPH_WARNING_OFF]; else abort();
    if(qa_character_at(x,y)==' ')expected=0;
    fprintf(trace,"%d\t%d\t%d\t%d\n",direct,g,expected,qa_read(x,y));
    if(qa_read(x,y)!=expected||qa_hero_at(x,y))abort();
    show_glyph(x,y,direct);
}
static void qa_monsters(int x,int y){
    struct obj *coin;
    struct monst *m;
    int a,slot,k,initial,gold;
    FILE *list=fopen("studies.txt","r");
    FILE *log=fopen(qa_restored?"restored-monsters.tsv":"monsters.tsv","w");
    FILE *trace=fopen(qa_restored?"restored-scrambled.tsv":"scrambled.tsv","w");
    if(!list||!log||!trace||m_at(x,y)||OBJ_AT(x,y))abort();
#ifdef SLEX_V50
    /* Cross-check the live pointers against the actual saved name buffers.
     * The old layout deliberately retains the off-by-one initialization. */
    {
        FILE *dyn=fopen(qa_restored?"restored-sky.tsv":"sky.tsv","w");
        int ix,sky[3]={PM_MISNAMED_STARLIT_SKY,PM_WRONG_NAMED_STARLIT_SKY,PM_ERRONEOUS_STARLIT_SKY};
        const char *names[3]={u.starlit1,u.starlit2,u.starlit3};
        if(!dyn)abort();
        for(ix=0;ix<3;ix++){
            if(mons[sky[ix]].mname!=names[ix]||!*names[ix])abort();
            fprintf(dyn,"%d\t%s\n",sky[ix],names[ix]);
        }
        fclose(dyn);
    }
#endif
    /* Match the actual per-character strings on new and restored games. */
    {
        FILE *dyn=fopen(qa_restored?"restored-dynamic.tsv":"dynamic.tsv","w");
        if(!dyn)abort();
#define QA_NAME(n,b) do { if(mons[n].mname!=u.b || !*u.b)abort(); fprintf(dyn,"%d\t%s\n",n,u.b); }while(0)
        QA_NAME(PM_SUIKUN_X,strpokshamblert);
        QA_NAME(PM_HOUOU_X,strpokshamblertp);
        QA_NAME(PM_INTERHACK_HORROR_X,strshamblerx);
        QA_NAME(PM_NHTNG_HORROR_X,strshamblerxa);
        QA_NAME(PM_PETROGRAPHY_HORROR_X,strshamblerza);
        QA_NAME(PM_STONE_COLD_HORROR_X,strshamblerz);
        QA_NAME(PM_MISNAMED_STARLIT_SKY,starlit1);
        QA_NAME(PM_WRONG_NAMED_STARLIT_SKY,starlit2);
        QA_NAME(PM_ERRONEOUS_STARLIT_SKY,starlit3);
        QA_NAME(PM_UNKNOWN_MIMIC_X,strandommimic);
        QA_NAME(PM_UNKNOWN_PERMAMIMIC_X,strandommimicb);
        QA_NAME(PM_COLORLESS_MOLD_X,strandomfungus);
        QA_NAME(PM_COLORLESS_FUNGUS_X,strandomfungusb);
        QA_NAME(PM_COLORLESS_PATCH_X,strandomfungusc);
        QA_NAME(PM_COLORLESS_FORCE_FUNGUS_X,strandomfungusd);
        QA_NAME(PM_COLORLESS_WORT_X,strandomfungusd);
        QA_NAME(PM_COLORLESS_FORCE_PATCH_X,strandomfunguse);
        QA_NAME(PM_COLORLESS_WARP_FUNGUS_X,strandomfungusf);
        QA_NAME(PM_COLORLESS_WARP_PATCH_X,strandomfungusg);
        /* The bundled u_init and restore use two different orders.
           Check both by address. The sprite still follows the species. */
        if(qa_restored){
        QA_NAME(PM_COLORLESS_STALK_X,strandomfungush);
        QA_NAME(PM_COLORLESS_SPORE_X,strandomfungusi);
        QA_NAME(PM_COLORLESS_MUSHROOM_X,strandomfungusj);
        QA_NAME(PM_COLORLESS_GROWTH_X,strandomfungusk);
        }else{
            QA_NAME(PM_COLORLESS_GROWTH_X,strandomfungush);
            QA_NAME(PM_COLORLESS_MUSHROOM_X,strandomfungusi);
            QA_NAME(PM_COLORLESS_STALK_X,strandomfungusj);
            QA_NAME(PM_COLORLESS_SPORE_X,strandomfungusk);
        }
        QA_NAME(PM_COLORLESS_COLONY_X,strandomfungusl);
        QA_NAME(PM_KRONG_SEPHIRAH_X,strandomkopb);
        QA_NAME(PM_ADULT_TATZELWORM_X,strandomdragonb);
        QA_NAME(PM_ADULT_AMPHITERE_X,strandomdragonc);
        QA_NAME(PM_BABY_TATZELWORM_X,strandombdragonb);
        QA_NAME(PM_BABY_AMPHITERE_X,strandombdragonc);
#undef QA_NAME
        fclose(dyn);
    }
    fprintf(trace,"direct\temitted\texpected\tobserved\n");
    newsym(x,y);flush_screen(1);
    initial=glyph_at(x,y);
    if(!glyph_is_cmap(initial))abort();
    fprintf(log,"slot\truntime\tname\tmode\tglyph\trequested\ttile\thero\n");
    coin=mksobj_at(bases[COIN_CLASS],x,y,FALSE,3,FALSE);
    if(!coin||level.objects[x][y]!=coin)abort();
    coin->oinvis=coin->oinvisreal=0;
    coin->known=coin->dknown=1;
    newsym(x,y);flush_screen(1);
    gold=objnum_to_glyph(coin->otyp);
    if(glyph_at(x,y)!=gold)abort();
    while((a=fscanf(list,"%d",&slot))==1){
        long saved_suppression=MessageSuppression;
        if(slot<0||slot>=NUMMONS||(QA_SHIFT&&slot==PM_MAIL_DAEMON))abort();
        k=slot-((QA_SHIFT&&slot>PM_MAIL_DAEMON)?1:0);
        m=newmonst(sizeof(struct edog));
        memset(m,0,sizeof(*m)+sizeof(struct edog));
        m->data=&mons[k];m->mnum=k;m->mhp=m->mhpmax=10;
        m->mcansee=m->mcanmove=1;
#define QA_FRAME(mode,request) do { \
    flush_screen(1); \
    fprintf(log,"%d\t%d\t%s\t%s\t%d\t%d\t%d\t%d\n",slot,k,mons[k].mname,mode, \
        glyph_at(x,y),(int)(request),qa_read(x,y),qa_hero_at(x,y)); \
    fflush(log); \
} while(0)
        /* Drawing ultrayousee can call badeffect() in mapglyph and
         * reroll the display during this very frame. Use SLEX's own
         * guard only for this encounter in the disposable test child.
         * All glyph, sprite and restoration checks still run. */
        if(k==PM_ULTRAYOUSEE)MessageSuppression=1L;
        place_monster(m,x,y);
        if(m_at(x,y)!=m)abort();
        qa_mon_view(m,x,y,monnum_to_glyph(k),trace);QA_FRAME("seen",monnum_to_glyph(k));
        m->mtame=m->mpeaceful=1;
        qa_mon_view(m,x,y,petnum_to_glyph(k),trace);QA_FRAME("pet",petnum_to_glyph(k));
        m->mtame=m->mpeaceful=0;
        /* Explicit alternate glyphs only. No attempt to detect, ride or
         * kill a monster in the character's actual game. */
        show_glyph(x,y,detected_monnum_to_glyph(k));QA_FRAME("detected",detected_monnum_to_glyph(k));
        show_glyph(x,y,ridden_monnum_to_glyph(k));QA_FRAME("ridden",ridden_monnum_to_glyph(k));
        show_glyph(x,y,GLYPH_INVISIBLE);QA_FRAME("unseen",GLYPH_INVISIBLE);
        qa_mon_view(m,x,y,monnum_to_glyph(k),trace);QA_FRAME("revealed",monnum_to_glyph(k));
        remove_monster(x,y);
        if(k==PM_ULTRAYOUSEE){
            if(MessageSuppression!=1L)abort();
            MessageSuppression=saved_suppression;
        }
        free((void *)m);
        if(m_at(x,y))abort();
        show_glyph(x,y,body_to_glyph(k));QA_FRAME("corpse",body_to_glyph(k));
        newsym(x,y);QA_FRAME("gold",gold);
    }
    if(!feof(list)||ferror(list))abort();
    delobj(coin);
    slot=k=-1;
    newsym(x,y);flush_screen(1);
    fprintf(log,"-1\t-1\t-\tfloor\t%d\t%d\t%d\t%d\n",glyph_at(x,y),initial,qa_read(x,y),qa_hero_at(x,y));
    if(m_at(x,y)||OBJ_AT(x,y))abort();
    fclose(list);fclose(log);fclose(trace);
#undef QA_FRAME
}
