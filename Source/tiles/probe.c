#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "art.h"
void tile_equipment(int weapon,int shield,int base,int both){}
static int grid[21][79][4];
void tile_start(int w,int h){}
void tile_menu(int d){FILE *f=fopen("panel.txt","a");fprintf(f,"mode switch %d\n",d);fclose(f);}
void tile_reset(void){memset(grid,0,sizeof grid);}
void tile_cell(int x,int y,int ch,int id,int hero,unsigned flags){
 if(x<0||x>=79||y<0||y>=21||id<0||id>=sizeof artwork/sizeof artwork[0])abort();
 grid[y][x][0]=ch;grid[y][x][1]=id;grid[y][x][2]=hero;grid[y][x][3]=flags;
}
#include "panels.h"
static Panels snap;
void tile_letter(int x,int y,int c){
 note(&snap,x,y,c);
 if(snap.last && c=='-'){FILE *f=fopen("messages.txt","a");fprintf(f,"%s\n",snap.top);fclose(f);}
}
void tile_page(char **p,int n,const char *s){
 pagecopy(&snap,p,n,s);
 FILE *f=fopen("panel.txt","a");
 fprintf(f,"open=%d lines=%d\n%s%s\n",snap.open,n,snap.items,snap.prompt);fclose(f);
}
void tile_joined(const char *text){
 FILE *log;
 joined(&snap,text);
 log=fopen("joined.txt","a");
 if(log){fprintf(log,"%s\n",snap.top);fclose(log);}
}
void tile_ground(const int *data){
 FILE *f=fopen("inlays.bin","wb");
 if(f){fwrite(data,sizeof(int),79*21,f);fclose(f);}
}

void tile_page_icons(int *ids,int n){(void)ids;(void)n;}
void tile_pickup(char **lines,int *ids,int n,const char *prompt,int page){
 (void)lines;(void)ids;(void)n;(void)prompt;(void)page;
}

void tile_sheet(int kind,char **lines,int *ids,int n,const char *prompt,int page){
 (void)kind;(void)lines;(void)ids;(void)n;(void)prompt;(void)page;
}
