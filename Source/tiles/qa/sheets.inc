/* At character creation there may be no map yet. After newgame/restore the
 * published cells, hero, overlays and palette flags must survive each sheet. */
static int qa_in_play;
void qa_sheet_playing(void){ qa_in_play=1; }
void qa_sheet(int kind,char **lines,int *ids,int n,const char *prompt,int page){
    static int opened,previous[21][79][4];
    int i,x,y,hero=0,tiles=0;
    FILE *log;
    if(!getenv("TILE_QA_SHEETS"))return;
    log=fopen("sheets.tsv","a");
    if(!log || (kind!=3 && kind!=4))abort();
    if(n<0){
        if(opened)abort();
        opened=kind;
        memcpy(previous,grid,sizeof previous);
    }else{
        if(opened!=kind)abort();
        if(n==0)opened=0;
        else if(!lines||!prompt||memcmp(previous,grid,sizeof previous))abort();
    }
    for(y=0;y<21;y++)for(x=0;x<79;x++){
        if(grid[y][x][1])tiles++;
        if(grid[y][x][2])hero++;
    }
    if(qa_in_play && (!hero||tiles<2))abort();
    fprintf(log,"sheet\t%d\t%d\t%d\t%d\t%d\t%d\t%s\n",
            kind,n,page,qa_in_play,hero,tiles,prompt?prompt:"");
    for(i=0;i<n;i++){
        int id=ids?ids[i]:0;
        if(!lines[i] || id<0 || id>=(int)(sizeof artwork / sizeof *artwork))abort();
        fprintf(log,"row\t%d\t%s\n",id,lines[i]);
    }
    fclose(log);
}
