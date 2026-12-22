/* Work in native pixels even for the double-resolution equipment layer.
   Each column contributes once, strongest where it reaches the ground.
   This keeps the gaps between paws and follows off-center objects. */
static const DWORD *contact_shadow(int x,int y,const DWORD *src,const DWORD *lit,int size){
 static DWORD out[32*32];
 static const int spread[]={1,3,6,8,6,3,1};
 static const int height[]={8,5,3,1};
 static const int depth[]={1,4,4,1};
 int foot[16],bottom=-1,u,v,i,j,scale=size/16,changed=0;
 int strength=field[y][x].kind==FX_ITEM?108:144;
 DWORD matte=pal['M'-'A'];
 for(u=0;u<16;u++){
  /* A partial equipment pixel counts as occupied. */
  for(v=15;v>=0;v--){
   i=(v*size+u)*scale;
   if(src[i]!=matte||(scale==2&&(src[i+1]!=matte||src[i+size]!=matte||src[i+size+1]!=matte)))break;
  }
  foot[u]=v;
  if(v>bottom)bottom=v;
 }
 if(bottom<0)return lit;
 for(u=0;u<16;u++){
  int weight=0;
  for(j=max(0,u-3);j<=min(15,u+3);j++){
   int gap=bottom-foot[j];
   if(foot[j]>=0&&gap<4)weight+=spread[3+j-u]*height[gap];
  }
  /* Restrict the shadow to open matte at the base of the silhouette.
     Even a boot touching the frame gets soft contact at either side. */
  for(v=max(foot[u]+1,bottom-1);v<=min(15,bottom+2);v++){
   int alpha=strength*weight*depth[v-bottom+1]/(28*8*4);
   if(!alpha)continue;
   if(!changed){memcpy(out,lit,size*size*sizeof *out);changed=1;}
   for(j=0;j<scale;j++)for(i=0;i<scale;i++){
    int k=(v*scale+j)*size+u*scale+i;
    out[k]=ink_mix(lit[k],0x080e1a,alpha);
   }
  }
 }
 return changed?out:lit;
}
