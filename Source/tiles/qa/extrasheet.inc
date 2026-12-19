/* Exercise the production tty menu state machine at a fixed height before
 * entering moveloop. Count, page and group changes must survive repainting. */
extern void qa_sheet_playing(void);
static void qa_sheets(void){
    int i,n;
    winid win;
    char buf[BUFSZ];
    anything id;
    menu_item *selected=0;
    display_nhwindow(WIN_MESSAGE,TRUE);
    flush_screen(1);
    qa_sheet_playing();
    if(!qa_restored){
        win=create_nhwindow(NHW_MENU);
        start_menu(win);
        for(i=1;i<=61;i++){
            id.a_void=0;
            id.a_int=i;
            sprintf(buf,"QA choice %02d",i);
            add_menu(win,NO_GLYPH,&id,0,i<=2?'$':0,ATR_NONE,buf,MENU_UNSELECTED);
        }
        end_menu(win,"QA multiple selection");
        n=select_menu(win,PICK_ANY,&selected);
        destroy_nhwindow(win);
        if(n!=2 || !selected || selected[0].item.a_int!=1 || selected[0].count!=12L
           || selected[1].item.a_int!=57 || selected[1].count!=-1L)abort();
        free((void *)selected);
        /* Force several streaming flushes and a partial final page. */
        win=create_nhwindow(NHW_TEXT);
        for(i=1;i<=65;i++){
            sprintf(buf,"QA reading line %02d",i);
            putstr(win,i==1?ATR_BOLD:ATR_NONE,buf);
        }
        display_nhwindow(win,FALSE);
        destroy_nhwindow(win);
    }
    /* Record actual starting conditions without consuming any RNG. */
    if(getenv("TILE_QA_ACTIONS")){
        struct monst *qa_pet;
        struct obj *qa_item;
        FILE *qa_out=fopen("start.tsv","w");
        if(!qa_out)abort();
        for(qa_pet=fmon;qa_pet;qa_pet=qa_pet->nmon)
            if(qa_pet->mtame && isok(qa_pet->mx,qa_pet->my))
                fprintf(qa_out,"pet\t%d\t%d\t%s\n",
                        qa_pet->mx-u.ux,qa_pet->my-u.uy,qa_pet->data->mname);
        for(qa_item=invent;qa_item;qa_item=qa_item->nobj)
            fprintf(qa_out,"item\t%c\t%ld\t%d\t%s\n",qa_item->invlet,
                    (long)qa_item->quan,qa_item->blessed?1:qa_item->cursed?-1:0,
                    OBJ_NAME(objects[qa_item->otyp]));
        if(fclose(qa_out))abort();
    }
    pline(qa_restored?"QA-SHEETS-RESTORED":"QA-SHEETS-READY");
    display_nhwindow(WIN_MESSAGE,TRUE);
}
