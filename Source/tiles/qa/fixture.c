#include "classic.h"
#ifdef SLEX_V50
#define QA_SHIFT 1
#else
#define QA_SHIFT 0
#endif
/* Translate the legacy gap using the current generated constants. */
#define QA_SLOT(t) ((t)>=SCR_MAIL ? (t)+QA_SHIFT : (t))
#define QA_TYPE(t) ((t)>SCR_MAIL ? (t)-QA_SHIFT : (t))
#define QA_LUCK QA_TYPE(LUCKSTONE)
#define QA_TOUCH QA_TYPE(TOUCHSTONE)
static int qa_wand(const char *label){
    int i;
    for(i=bases[WAND_CLASS];i<NUM_OBJECTS-QA_SHIFT && objects[i].oc_class==WAND_CLASS;i++){
        const char *s=obj_descr[i].oc_descr;
        if(s && !strcmp(s,label))return i;
    }
    fprintf(stderr,"Missing wand appearance %s\n",label);
    abort();
}
extern int qa_read(int,int);
static int qa_restored;
static FILE *qa_log;
static void qa_note(char *title,int x,int y,int type,int expect) {
    int desc = objects[type].oc_descr_idx;
    fprintf(qa_log,"%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n", title, type, desc,
        tileObj[QA_SLOT(desc)], tileNamed[QA_SLOT(type)], expect, qa_read(x,y), x, y);
    fflush(qa_log);
}
static void qa_floor(int x,int y,int type,int identified,char *title) {
    int v, saved=objects[type].oc_name_known;
    struct obj *a=mksobj_at(type,x,y,FALSE,3,FALSE);
    int original=tileObj[QA_SLOT(objects[type].oc_descr_idx)];
    int chosen=identified&&objects[type].oc_descr_idx==type&&tileNamed[QA_SLOT(type)]?tileNamed[QA_SLOT(type)]:original;
    if (!a || a->otyp!=type || !cansee(x,y) || level.objects[x][y]!=a) abort();
    a->oinvis=a->oinvisreal=0;
    objects[type].oc_name_known=identified;
    a->dknown=1;
    a->known=identified;
    newsym(x,y);
    flush_screen(1);
    qa_note(title,x,y,type,chosen);
    if(identified && type==QA_LUCK) {
        /* Exercise the renderer's appearance-only fallback with explicit
           TTY redraws. None of these may substitute the identified art. */
        objects[type].oc_name_known=0;a->known=a->dknown=0;
        newsym(x,y);flush_screen(1);
        qa_note("forget",x,y,type,original);
        objects[type].oc_name_known=1;a->known=a->dknown=1;
        newsym(x,y);flush_screen(1);
        qa_note("rediscover",x,y,type,chosen);
        a->dknown=0;
        flush_screen(1);
        qa_note("description-unknown",x,y,type,original);
        a->dknown=1;
        {
            unsigned old_id=a->o_id;
            long old_hallu=HHallucination;
            a->o_id=old_id+1;
            flush_screen(1);
            qa_note("replaced-object",x,y,type,original);
            a->o_id=old_id;
            HHallucination=7;
            flush_screen(1);
            qa_note("hallucination",x,y,type,original);
            HHallucination=old_hallu;
            flush_screen(1);
            qa_note("vision-restored",x,y,type,chosen);
        }
        show_glyph(x,y,objnum_to_glyph(type));
        flush_screen(1);
        qa_note("synthetic",x,y,type,original);
        newsym(x,y);flush_screen(1);
        show_glyphX(x,y,objnum_to_glyph(type));
        flush_screen(1);
        qa_note("synthetic-X",x,y,type,original);
        newsym(x,y);flush_screen(1);
        qa_note("live-object",x,y,type,chosen);
        v=viz_array[y][x];
        viz_array[y][x]&=~IN_SIGHT;
        newsym(x,y);flush_screen(1);
        qa_note("leave-sight",x,y,type,original);
        viz_array[y][x]=v;
        newsym(x,y);flush_screen(1);
        qa_note("return-sight",x,y,type,chosen);
        a->oinvis=a->oinvisreal=1;
        print_glyph(WIN_MAP,x,y,objnum_to_glyph(type));
        qa_note("invisible",x,y,type,original);
        a->oinvis=a->oinvisreal=0;
        v=viz_array[y][x];
        viz_array[y][x]&=~IN_SIGHT;
        print_glyph(WIN_MAP,x,y,objnum_to_glyph(type));
        qa_note("memory",x,y,type,original);
        viz_array[y][x]=v;
    }
    delobj(a);
    newsym(x,y);flush_screen(1);
    if(identified && type==QA_LUCK) {
        print_glyph(WIN_MAP,x,y,objnum_to_glyph(type));
        qa_note("absent",x,y,type,original);
        print_glyph(WIN_MAP,x,y,glyph_at(x,y));
    }
    objects[type].oc_name_known=saved;
}
#include "monsters.inc"
#include <sys/wait.h>
static void qa_verify(void){
    int x,y;
    qa_log=fopen("qa.tsv","w");
    if(!qa_log)abort();
    fprintf(qa_log,"test\ttype\tdesc\tappearance\tnamed\texpected\tactual\tx\ty\n");
    for(y=0;y<ROWNO;y++) for(x=1;x<COLNO;x++){
        if(cansee(x,y) && IS_ROOM(levl[x][y].typ) && !OBJ_AT(x,y) &&
           !MON_AT(x,y) && (x!=u.ux || y!=u.uy) && !t_at(x,y) &&
           dist2(u.ux,u.uy,x,y)<8)goto found;
    }
    fprintf(qa_log,"No clear, visible floor square found\n");fclose(qa_log);abort();
found:
    /* Some creatures change the observer's status or display conditions.
       Run the full encounter sweep on a snapshot of this exact live game
       so those side effects cannot contaminate independent object tests. */
    {
        int status=0;
        pid_t child;
        fflush(NULL);
        child=fork();
        if(child<0)abort();
        if(!child){qa_monsters(x,y);fflush(NULL);_exit(0);}
        if(waitpid(child,&status,0)!=child||!WIFEXITED(status)||WEXITSTATUS(status))abort();
    }
    qa_floor(x,y,QA_LUCK,0,"gray-unknown-A");
    qa_floor(x,y,QA_TOUCH,0,"gray-unknown-B");
    qa_floor(x,y,QA_LUCK,1,"gray-known-A");
    qa_floor(x,y,QA_TOUCH,1,"gray-known-B");
    qa_floor(x,y,POT_HEALING,0,"potion-unknown");
    qa_floor(x,y,POT_HEALING,1,"potion-known");
    qa_floor(x,y,SCR_TELEPORTATION,0,"scroll-unknown");
    {
      int w=bases[WAND_CLASS],c=bases[COIN_CLASS],prev=objects[w].oc_descr_idx;
      if(w<=0||w>=NUM_OBJECTS-QA_SHIFT||objects[w].oc_class!=WAND_CLASS||
         c!=QA_TYPE(GOLD_PIECE)||objects[c].oc_class!=COIN_CLASS||
         strcmp(OBJ_NAME(objects[c]),"gold piece")||objects[c].oc_descr_idx!=c)abort();
      qa_floor(x,y,w,0,"wand-unknown");
      objects[w].oc_descr_idx=qa_wand("stout");
      qa_floor(x,y,w,0,"wand-stout");
      objects[w].oc_descr_idx=qa_wand("wrapped");
      qa_floor(x,y,w,0,"wand-wrapped");
      /* The final wand before gold is humming in 2.99 and uncovered
         in 3.00. Exercise the actual boundary in each generated table. */
      if(c<=w || objects[c-1].oc_class!=WAND_CLASS)abort();
      objects[w].oc_descr_idx=c-1;
      qa_floor(x,y,w,0,"wand-last");
      objects[w].oc_descr_idx=prev;
    }
    qa_floor(x,y,DAGGER,1,"dagger");
    qa_floor(x,y,FOOD_RATION,1,"ration");
    qa_floor(x,y,bases[COIN_CLASS],1,"coin");
    if(!qa_restored) { int type=ELVEN_DAGGER;
      struct obj *o=onameX(mksobj_at(type,x,y,FALSE,3,FALSE),"Sting");
      int appearance=tileObj[QA_SLOT(objects[type].oc_descr_idx)];
      if (!o || o->oartifact!=ART_STING || !tileRelic[ART_STING])abort();
      o->known=o->dknown=1;
      o->oinvis=o->oinvisreal=0;
      newsym(x,y);flush_screen(1);
      qa_note("artifact-undiscovered",x,y,type,appearance);
      discover_artifact(ART_STING);
      o->known=0;
      newsym(x,y);flush_screen(1);
      qa_note("artifact-unexamined",x,y,type,appearance);
      o->known=1;
      newsym(x,y);flush_screen(1);
      qa_note("artifact-discovered",x,y,type,tileRelic[ART_STING]);
      o->fakeartifact=1;
      newsym(x,y);flush_screen(1);
      qa_note("artifact-fake",x,y,type,appearance);
      o->fakeartifact=0;
      ONAME(o)[0]='X';
      newsym(x,y);flush_screen(1);
      qa_note("artifact-name-mismatch",x,y,type,appearance);
      ONAME(o)[0]='S';
      delobj(o);newsym(x,y);flush_screen(1);
    }
    fclose(qa_log);
}
static void qa_pile(void){
    struct obj *a;
    {int z;for(z=0;z<37;z++){
        a=mksobj_at(z%2?FOOD_RATION:DAGGER,u.ux,u.uy,FALSE,3,FALSE);
        a->oinvis=a->oinvisreal=0;
    }}
    a=mksobj_at(POT_HEALING,u.ux,u.uy,FALSE,3,FALSE);
    a->oinvis=a->oinvisreal=0;
    a->dknown=0;objects[POT_HEALING].oc_name_known=a->known=0;
    a=mksobj_at(QA_TOUCH,u.ux,u.uy,FALSE,3,FALSE);
    a->oinvis=a->oinvisreal=0;
    a->dknown=0;objects[QA_TOUCH].oc_name_known=a->known=0;
    a=mksobj_at(QA_LUCK,u.ux,u.uy,FALSE,3,FALSE);
    a->oinvis=a->oinvisreal=0;
    objects[QA_LUCK].oc_name_known=a->dknown=a->known=1;
}

static void qa_run(void) {
    display_nhwindow(WIN_MESSAGE,TRUE);
    { int xx,yy;
      for(xx=u.ux-2;xx<=u.ux+2;xx++)for(yy=u.uy-2;yy<=u.uy+2;yy++)
        if(isok(xx,yy))levl[xx][yy].roomno=ROOMOFFSET;
      rooms[0].rtype=MACHINEROOM;
      u.urooms[0]=0;
      check_special_room(FALSE);
      display_nhwindow(WIN_MESSAGE,TRUE);
    }
    pline("You kill the modron monodrone!");
    pline("Your ring mail blocks the modron monodrone's attack.");
    display_nhwindow(WIN_MESSAGE,TRUE);
    pline("You kill the modron monodrone!");
    pline("Welcome to experience level 3.");
    pline("The modron monodrone misses.");
    display_nhwindow(WIN_MESSAGE,TRUE);
    pline("START-MESSAGE This message deliberately wraps past the first row in a standard eighty-column terminal. Additional lines must remain readable through the final word of this three line test. END-MESSAGE"); display_nhwindow(WIN_MESSAGE,TRUE);
    qa_verify();
    qa_pile();
    look_here(0,FALSE);
}
