int qa_character_at(int x, int y) { return grid[y][x-1][0]; }
int qa_hero_at(int x, int y) { return grid[y][x-1][2]; }
int qa_read(int x, int y) { return grid[y][x-1][1]; }
void tile_page_icons(int *icons,int n) {
   int i;
   FILE *log=fopen("pile-icons.txt","a");
   fprintf(log,"%d", n);
   for(i=0;i<n;i++)fprintf(log," %d",icons[i]);
   fprintf(log,"\n");
   fclose(log);
}

/* Observe the production inventory interface without invoking Windows GDI.
 * The underlying map must stay published while moving between inventory pages. */
void tile_inventory(char **lines,int *ids,int n,const char *prompt,int page){
    int x,y,hero=0,tiles=0,i;
    static int opened;
    static int previous[21][79][4];
    FILE *log=fopen("inventory.tsv","a");
    if(!log)abort();
    for(y=0;y<21;y++)for(x=0;x<79;x++){
        if(grid[y][x][1])tiles++;
        if(grid[y][x][2])hero++;
    }
    if(n<0){
        if(n!=-1||opened)abort();
        opened=1;
        memcpy(previous,grid,sizeof previous);
    }else if(n==0){
        if(!opened||lines)abort();
        opened=0;
    }else{
        if(!opened||!lines||!ids||n>52||!hero||tiles<2||
           memcmp(previous,grid,sizeof grid))abort();
    }
    fprintf(log,"menu\t%d\t%d\t%d\t%d\t%s\n",n,page,hero,tiles,prompt?prompt:"");
    for(i=0;i<n;i++){
        if(!lines[i]||ids[i]<0||ids[i]>=(int)(sizeof artwork/sizeof *artwork))abort();
        fprintf(log,"row\t%d\t%s\n",ids[i],lines[i]);
    }
    fclose(log);
}

static int ice_x,ice_y,floor_x,floor_y,ice_id,floor_id;
void qa_watch_floor(int x,int y,int id,int fx,int fy,int fid){
    if(!id||!fid||id==fid||qa_read(x,y)!=id||qa_read(fx,fy)!=fid)abort();
    ice_x=x;ice_y=y;ice_id=id;floor_x=fx;floor_y=fy;floor_id=fid;
}
/* Observe PICK_ANY updates between keystrokes, including a redraw after
 * changing count. The hero and all displayed cells must persist. */
void tile_pickup(char **lines,int *ids,int n,const char *prompt,int page){
    static int opened,previous[21][79][4];
    int x,y,hero=0,tiles=0,i;
    FILE *log=fopen("pickup.tsv","a");
    if(!log)abort();
    if(!ice_id||qa_read(ice_x,ice_y)!=ice_id||qa_read(floor_x,floor_y)!=floor_id)abort();
    for(y=0;y<21;y++)for(x=0;x<79;x++){
        if(grid[y][x][1])tiles++;
        if(grid[y][x][2])hero++;
    }
    if(n<0){
        if(n!=-1||opened||!hero||tiles<2)abort();
        opened=1;
        memcpy(previous,grid,sizeof previous);
    }else{
        if(!opened||!hero||tiles<2||memcmp(previous,grid,sizeof grid))abort();
        if(n==0){
            if(lines)abort();
            opened=0;
        }else if(!lines||!ids||n>52)abort();
    }
    fprintf(log,"menu\t%d\t%d\t%d\t%d\t%s\n",n,page,hero,tiles,prompt?prompt:"");
    for(i=0;i<n;i++){
        if(!lines[i]||ids[i]<0||ids[i]>=(int)(sizeof artwork/sizeof *artwork))abort();
        fprintf(log,"row\t%d\t%s\n",ids[i],lines[i]);
    }
    fclose(log);
}

#include "sheets.inc"
void tile_sheet(int kind,char **lines,int *ids,int n,const char *prompt,int page){
 qa_sheet(kind,lines,ids,n,prompt,page);
}
