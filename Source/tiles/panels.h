/* TTY snapshots. No level, object or player pointers reach the UI thread. */
#define TEXTCAP 8192
#define PILECAP 131072
#define PANELROWS 256
typedef struct {
 char top[TEXTCAP],items[PILECAP],prompt[256];
 int icons[PANELROWS],linepos[PANELROWS],lines;
 int offsets[PANELROWS],used,last,open,inventory,page;
 unsigned serial;
} Panels;
static void note(Panels *p,int x,int y,int c){
 int i;
 if(x<0 || (!x&&!y)){p->used=p->last=0;p->offsets[0]=0;p->top[0]=0;}
 if(x<0||y<0||y>=PANELROWS||x>=TEXTCAP-1||!c)return;
 /* Reserve room for every intervening newline and a terminator before
    updating offsets. An overlong row must never overwrite an earlier one. */
 if(y>p->last && x+(y-p->last)+p->used>=TEXTCAP-1)return;
 while(p->last<y){
  p->top[p->used++]='\n';p->offsets[++p->last]=p->used;
 }
 i=p->offsets[y]+x;
 if(i>=TEXTCAP-1 || (y<p->last && i>=p->offsets[y+1]-1))return;
 while(p->used<i)p->top[p->used++]=' ';
 p->top[i]=(char)c;
 if(p->used<=i)p->used=i+1;
 p->top[p->used]=0;
}
static void copy_rows(Panels *p,char **lines,int n,const char *prompt,int inventory){
 int i,off=0;
 p->lines=0;memset(p->icons,0,sizeof p->icons);p->items[0]=0;p->prompt[0]=0;
 p->open=(lines!=NULL||n!=0);p->inventory=inventory;
 /* A single TTY page is bounded by its unsigned byte row count. */
 for(i=0;lines&&i<n&&i<PANELROWS&&off<PILECAP-1;i++){
  /* Only ground rows carry a leading TTY style byte. */
  const char *s=lines[i]?lines[i]:"";
  if(!inventory&&s[0])s++;
  size_t len=strlen(s),room=(size_t)(PILECAP-off-2);
  if(len>room)len=room;
  p->linepos[p->lines++]=off;
  memcpy(p->items+off,s,len);off+=(int)len;p->items[off++]='\n';p->items[off]=0;
 }
 if(prompt)snprintf(p->prompt,sizeof p->prompt,"%s",prompt);
}
static void pagecopy(Panels *p,char **lines,int n,const char *prompt){
 p->serial++;
 copy_rows(p,lines,n,prompt,0);
}
static void inventorycopy(Panels *p,char **lines,int *ids,int n,const char *prompt,int page,int tile_count){
 int i;
 /* A selection redraw may replace the text without changing the page. */
 if(n<0||!p->open||p->page!=page||(!lines&&!n))p->serial++;
 p->page=page;
 copy_rows(p,lines,n,prompt,1);
 for(i=0;ids&&i<p->lines;i++)
  if(ids[i]>0&&ids[i]<tile_count)p->icons[i]=ids[i];
}
typedef struct {int pos,len;} Span;
static int wrap(const char *s,int width,Span *runs,int cap){
 int pos=0,n=0;
 if(width<1)return 0;
 while(s[pos]&&n<cap){
  int len=0,brk=-1;
  while(len<width&&s[pos+len]&&s[pos+len]!='\n'){
   if(s[pos+len]==' ')brk=len;
   ++len;
  }
  if(len==width&&s[pos+len]&&s[pos+len]!='\n'&&s[pos+len]!=' '&&brk>0)len=brk;
  runs[n++]=(Span){pos,len};pos+=len;
  while(s[pos]==' ')pos++;
  if(s[pos]=='\n')pos++;
 }
 return n;
}
static void joined(Panels *p,const char *text){
 int i;
 size_t n=text?strlen(text):0;
 if(n>=TEXTCAP)n=TEXTCAP-1;
 if(n)memcpy(p->top,text,n);
 p->top[n]=0;
 p->used=(int)n;
 p->last=p->offsets[0]=0;
 for(i=0;i<p->used&&p->last<PANELROWS-1;i++)
  if(p->top[i]=='\n')p->offsets[++p->last]=i+1;
}
