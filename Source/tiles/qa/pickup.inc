/* Separate disposable character. The real command loop controls which
 * floor stacks change. No player files, production pickup code or timers
 * are edited by the test. */
static struct obj *qa_drop_stack(int t,int count,const char *name,FILE *log){
    struct obj *o=mksobj_at(t,u.ux,u.uy,FALSE,3,FALSE);
    int d=objects[t].oc_descr_idx,id=tileObj[QA_SLOT(d)];
    if(!o||o->otyp!=t)abort();
    o->known=o->dknown=1;
    o->oinvis=o->oinvisreal=o->cursed=o->blessed=0;
    /* Do not merge this dagger with the Valkyrie's starting stack. */
    o->spe=(t==DAGGER)?7:0;
    o->quan=count;
    o->owt=weight(o);
    o=oname(o,name);
    if(!o||o->where!=OBJ_FLOOR||o->oartifact||!o->onamelth)abort();
    if(d==t&&objects[t].oc_name_known&&tileNamed[QA_SLOT(t)])id=tileNamed[QA_SLOT(t)];
    fprintf(log,"%s\t%d\t%d\n",name,count,id);
    return o;
}
extern void qa_watch_floor(int,int,int,int,int,int);
static void qa_pickup_floor(void){
    int x,y,xx[2],yy[2],n=0;
    for(y=0;y<ROWNO && n<2;y++)for(x=1;x<COLNO && n<2;x++){
        if(levl[x][y].typ==ROOM&&cansee(x,y)&&!OBJ_AT(x,y)&&!MON_AT(x,y)
           &&(x!=u.ux||y!=u.uy)&&!t_at(x,y)&&dist2(x,y,u.ux,u.uy)<8){
            xx[n]=x;yy[n]=y;
            levl[x][y].typ=n?ROOM:ICE;
            newsym(x,y);
            ++n;
        }
    }
    flush_screen(1);
    if(n!=2||glyph_at(xx[0],yy[0])!=cmap_to_glyph(S_ice)
       ||glyph_at(xx[1],yy[1])!=cmap_to_glyph(S_room))abort();
    qa_watch_floor(xx[0],yy[0],tileTerrain[S_ice],xx[1],yy[1],tileTerrain[S_room]);
}
static void qa_pickup(void){
    FILE *f;
    struct obj *extra[32],*o;
    int i,was_hidden;
    display_nhwindow(WIN_MESSAGE,TRUE);
    f=fopen("panel.txt",qa_restored?"a":"w");
    if(!f)abort();
    fclose(f);
    if(qa_restored){
        f=fopen("after-reload.tsv","w");
        if(!f)abort();
        for(o=invent;o;o=o->nobj)
            if(o->onamelth)fprintf(f,"carried\t%s\t%ld\n",ONAME(o),o->quan);
        for(o=level.objects[u.ux][u.uy];o;o=o->nexthere)
            if(o->onamelth)fprintf(f,"floor\t%s\t%ld\n",ONAME(o),o->quan);
        fclose(f);
        pline("QA-PICKUP-RESTORED");
        display_nhwindow(WIN_MESSAGE,TRUE);
        return;
    }
    flags.menu_style=MENU_FULL;
    flags.perm_invent=FALSE;
    flags.pickup=FALSE;
    flags.sortpack=TRUE;
    f=fopen("pickup.expected","w");
    if(!f)abort();
    objects[QA_LUCK].oc_name_known=1;
    objects[QA_TOUCH].oc_name_known=objects[bases[WAND_CLASS]].oc_name_known=0;
    qa_drop_stack(ARROW,5,"QA-SPLIT",f);
    qa_drop_stack(DAGGER,1,"QA-DAGGER",f);
    qa_drop_stack(QA_LUCK,1,"QA-LUCK",f);
    qa_drop_stack(QA_TOUCH,1,"QA-STONE",f);
    qa_drop_stack(bases[WAND_CLASS],1,"QA-WAND",f);
    fclose(f);
    newsym(u.ux,u.uy);
    flush_screen(1);
    qa_pickup_floor();
    /* Force two real tty pages before testing the keyboard command. */
    for(i=0;i<32;i++){
        extra[i]=mksobj_at(ARROW,u.ux,u.uy,FALSE,3,FALSE);
        extra[i]->oinvis=extra[i]->oinvisreal=0;
        extra[i]->dknown=1;
        extra[i]->spe=i+1;
    }
    if(pickup(0))abort();
    for(i=0;i<32;i++)delobj(extra[i]);
    was_hidden=u.tempsupernastytrap_uninformation;
    u.tempsupernastytrap_uninformation=1;
    if(pickup(0))abort();
    u.tempsupernastytrap_uninformation=was_hidden;
    pline("QA-PICKUP-READY");
    display_nhwindow(WIN_MESSAGE,TRUE);
}
