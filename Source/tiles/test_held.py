"""Run the exact C equipment compositor against a complete built atlas.
Usage: python3 test_held.py Workshop [--sanitize]
"""
import json
from pathlib import Path
import subprocess
import tempfile

import grip

HERE=Path(__file__).resolve().parent
TEST=r"""
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include "held.h"
int main(void){
 char hero[256],p[256],spare[256],o[1024],blank[1024],layer[1024];
 int i,k,count=0,missing=0,weak=0;
 unsigned char shields[1024]={0},weapons[1024]={0};
 int offhands=0,mainhands=0;
 if(fread(hero,1,256,stdin)!=256 || fread(spare,1,256,stdin)!=256)return 1;
 int spare_kind=getchar();
 if(spare_kind!=GRIP_SHIELD && spare_kind!=GRIP_BUCKLER)return 14;
 compose(blank,hero,NULL,0,NULL,0);
 for(i=0;i<1024;i++)if(blank[i]!=hero[i/64*16+i%32/2])return 2;
 while((k=getchar())!=EOF){
  char original[256];
  if(!k||fread(p,1,256,stdin)!=256)return 3;
  memcpy(original,p,256);
  int shield=(k==GRIP_SHIELD||k==GRIP_BUCKLER),both=two_hand_pose(k);
  int x=shield?24:(both?10:8),y=shield?21:(both?19:20);
  memset(layer,'M',sizeof(layer));
  int pixels=held(layer,p,k);
  int hit=0;
  if(shield)offhands++;
  else if(!(k&GRIP_TWO))mainhands++;
  for(i=0;i<1024;i++)if(layer[i]!='M'){
   if(!(i%32) || i%32==31 || i<32 || i>=992)return 4;
   if(shield)shields[i]=1;
   else if(!(k&GRIP_TWO))weapons[i]=1;
   if(abs(i%32-x)<=2 && abs(i/32-y)<=2)hit++;
  }
  if(!hit||pixels<4){
   if(missing<20)fprintf(stderr,"Miss at case %d, grip %d, visible %d and hand area %d\n",count,k,pixels,hit);
   missing++;
  }
  if(pixels<12)weak++;
  if(shield)compose(o,hero,NULL,0,p,k);
  else compose(o,hero,p,k,(k&GRIP_TWO)?NULL:spare,spare_kind);
  if(memcmp(original,p,256))return 5;
  for(i=0;i<1024;i++){
   if(o[i]<'A'||o[i]>'Z')return 6;
   if(i/32<16 && i%32>=10 && i%32<=23 && o[i]!=blank[i])return 7;
  }
  if(both && (o[19*32+10]!='L'||o[23*32+13]!='L'))return 8;
  if(!shield && !both && o[20*32+8]!='L')return 9;
  if(fwrite(o,1,1024,stdout)!=1024)return 10;
  count++;
 }
 fprintf(stderr,"%d equipped poses, %d missed grips, %d under 12 pixels\n",count,missing,weak);
 /* In a paired pose the two layers use independent transforms. If
    their unions never touch, no combination can overlap either. */
 int overlap=0;
 for(i=0;i<1024;i++)if(shields[i]){
  if(abs(i%32-8)<=2 && abs(i/32-20)<=2)return 12;
  if(weapons[i])overlap++;
 }
 fprintf(stderr,"%d shields x %d main-hand layers, %d shared pixel positions\n",offhands,mainhands,overlap);
 return missing?11:(overlap?13:0);
}
"""

def cases(root):
    def read(name):return json.loads((root/(name+'.json')).read_text())
    art=read('art');items=read('items');relics=read('artifacts')
    for key,p in read('equipment').items():
        t=int(key)
        if not 0<t<len(art) or len(p)!=256 or not p.strip('M'):
            raise AssertionError('Invalid held image '+key)
        if any(a=='M' and b!='M' for a,b in zip(art[t][1],p)):
            raise AssertionError('Held copy grew beyond the stock '+key)
        art[t][1]=p
    k=grip.mapping(items,len(art),relics)
    shields=[i for i,value in enumerate(k) if value in (7,8)]
    if not shields:raise AssertionError('No shield binding')
    shield=next((i for i in shields if art[i][0].split(' · ',1)[0]=='small shield'),shields[0])
    raw=bytearray((art[665][1]+art[shield][1]).encode())
    raw.append(k[shield])
    configs=[]
    for i,kind in enumerate(k):
        if not kind:continue
        for value in ([kind] if kind in (7,8) else [kind,kind|32]):
            raw.append(value)
            raw.extend(art[i][1].encode())
            configs.append((i,value,art[i][0]))
    return raw,configs

def run(folder,sanitize=False):
    raw,configs=cases(Path(folder))
    with tempfile.TemporaryDirectory(prefix='grips-') as temp:
        binary=Path(temp)/'held'
        cmd=['gcc','-std=c11','-Wall','-Wextra','-Werror','-O1','-I',str(HERE)]
        if sanitize:cmd+=['-fsanitize=address,undefined','-fno-omit-frame-pointer','-no-pie']
        subprocess.run(cmd+['-x','c','-','-lm','-o',str(binary)],input=TEST.encode(),check=True)
        result=subprocess.run([str(binary)],input=raw,stdout=subprocess.PIPE)
        result.check_returncode()
        if not configs or len(result.stdout)!=len(configs)*1024:raise AssertionError('Missing poses')
        return configs,result.stdout

if __name__=='__main__':
    import sys
    run(sys.argv[1],'--sanitize' in sys.argv)
