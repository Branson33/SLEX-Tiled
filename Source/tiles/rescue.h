/* Last-resort icon composer. Only the displayed glyph and its tint enter
   here. This cannot expose the type of an unidentified object, a cloaked
   monster or the contents of a square below it. Never save these icons. */
static const DWORD *rescue_icon(unsigned ch, unsigned tint){
 static DWORD image[256];
 static const unsigned short flask[16]={0,0x03c0,0x03c0,0x0240,0x0240,0x0240,0x07e0,0x0ff0,0x1ff8,0x1ff8,0x1ff8,0x1ff8,0xff0,0x7e0,0,0};
 static const unsigned short blade[16]={0,6,14,30,60,120,240,480,9152,8064,3840,7680,14592,24576,24576,0};
 static const unsigned short staff[16]={0,14,31,31,30,48,96,192,384,768,1536,3072,6144,12288,24576,0};
 static const unsigned short ring[16]={0,0,0x03c0,0x0ff0,0x1ff8,0x381c,0x300c,0x300c,0x300c,0x300c,0x381c,0x1ff8,0x0ff0,0x03c0,0,0};
 static const unsigned short coin[16]={0,0,0,0x7e0,0xff0,0x1ff8,0x1ff8,0x1ff8,0x1ff8,0x1ff8,0x1ff8,0xff0,0x7e0,0,0,0};
 static const unsigned short scroll[16]={0,0,0x0ffe,0x1ffe,0x1ff6,0x1ff0,0x1ff0,0x1ff0,0x1ff0,0x1ff0,0x1ff0,0x7ff0,0x7fe0,0x3fc0,0,0};
 static const unsigned short creature[16]={0,0,0x0810,0x0c30,0x0ff0,0x1ff8,0x1ff8,0x1ff8,0xff0,0x1ff8,0x3ffc,0x37ec,0x07e0,0x0c30,0x1c38,0};
 static const unsigned short sealed[16]={0,0,0x180,0x3c0,0x7e0,0xff0,0x1ff8,0x3ffc,0x3ffc,0x1ff8,0xff0,0x7e0,0x3c0,0x180,0,0};
 static const unsigned char inks[16]={15,3,5,23,4,8,21,16,14,24,6,7,19,20,22,13};
 const unsigned short *mask=sealed;
 unsigned x,y,b,ink=(tint>=1&&tint<=16)?inks[tint-1]:22;
 if(ch=='!')mask=flask;
 else if(ch==')')mask=blade;
 else if(ch=='/')mask=staff;
 else if(ch=='=')mask=ring;
 else if(ch=='$'){mask=coin;ink=23;}
 else if(ch=='?'||ch=='+')mask=scroll;
 else if((ch>='a'&&ch<='z')||(ch>='A'&&ch<='Z')||ch=='@')mask=creature;
 for(y=0;y<16;y++)for(x=0;x<16;x++){
  unsigned c=12; b=0x8000u>>x;
  if(mask[y]&b){
   c=ink;
   if(!(mask[y-1]&b)||!(mask[y]&(b<<1)))c=14;
   else if(!(mask[y+1]&b)||!(mask[y]&(b>>1)))c=17;
   if(mask==creature&&y==6&&(x==5||x==10))c=13;
   if(mask==creature&&y==7&&(x==5||x==10))c=0;
   if(mask==scroll&&x>=5&&x<=9&&y>=5&&y<=9&&(y&1))c=0;
   if(mask==coin&&x==7&&y>=6&&y<=9)c=7;
   if(mask==flask&&y==8&&x>=5&&x<=10)c=25;
   if(mask==sealed&&x>=6&&x<=9&&y>=6&&y<=9)c=18;
  }
  image[16*y+x]=pal[c];
 }
 return image;
}
