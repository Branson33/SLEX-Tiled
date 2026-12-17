#include "config.h"
#include "permonst.h"
#include "objclass.h"
#include "pm.h"
#include "onames.h"
extern struct permonst mons_init[];
int main(void){
 for(int i=0;i<NUMMONS;i++){
  struct permonst *m=&mons_init[i];
  printf("monster\t%d\t%s\t\t%d\t%d\t%d\t%d\t%d\n",i,m->mname,(unsigned char)m->mlet,m->msize,m->mcolor,m->mlevel,m->mmove);
 }
 for(int i=0;i<NUM_OBJECTS;i++){
  printf("object\t%d\t%s\t%s\t%d\t%d\t%d\t%d\t%d\n",i,obj_descr[i].oc_name?obj_descr[i].oc_name:"",obj_descr[i].oc_descr?obj_descr[i].oc_descr:"",(unsigned char)objects[i].oc_class,objects[i].oc_material,objects[i].oc_color,0,0);
 }
}
