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
    pline(qa_restored?"QA-SHEETS-RESTORED":"QA-SHEETS-READY");
    display_nhwindow(WIN_MESSAGE,TRUE);
}
