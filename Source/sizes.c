/* Compile separately with build/cc to inspect the Windows data layout. */
#include "hack.h"
#include "sp_lev.h"
#include "dgn_file.h"
#include "qtext.h"
#include "artifact.h"
#include <stddef.h>

int sizes[] = {
    sizeof(boolean), sizeof(lev_init), sizeof(lev_region), sizeof(object),
    sizeof(monster), sizeof(struct qtmsg), sizeof(struct version_info),
    sizeof(struct flag), sizeof(struct obj), sizeof(struct monst),
    sizeof(struct you), NUMMONS, NUM_OBJECTS
};

#ifdef _WIN64
/* The COFF reader relies on these byte offsets. Refuse a changed ABI. */
#define CHECK_ABI(field,cond) typedef char check_##field[(cond)?1:-1]
CHECK_ABI(descriptor, sizeof(struct objdescr)==16);
CHECK_ABI(objects, sizeof(struct objclass)==88);
CHECK_ABI(material, offsetof(struct objclass,oc_material)==20);
CHECK_ABI(objclass, offsetof(struct objclass,oc_class)==32);
CHECK_ABI(objcolor, offsetof(struct objclass,oc_color)==40);
CHECK_ABI(monsters, sizeof(struct permonst)==112);
CHECK_ABI(mlet, offsetof(struct permonst,mlet)==8);
CHECK_ABI(mlevel, offsetof(struct permonst,mlevel)==9);
CHECK_ABI(mmove, offsetof(struct permonst,mmove)==10);
CHECK_ABI(msize, offsetof(struct permonst,msize)==52);
CHECK_ABI(mcolor, offsetof(struct permonst,mcolor)==104);
CHECK_ABI(artifacts, sizeof(struct artifact)==64);
CHECK_ABI(arttype, offsetof(struct artifact,otyp)==0);
CHECK_ABI(artname, offsetof(struct artifact,name)==8);
CHECK_ABI(versions, sizeof(struct version_info)==16);
CHECK_ABI(quest, sizeof(struct qtmsg)==16);
#endif
