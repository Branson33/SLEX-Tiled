/* Independently read the host table in field order, including empty and
 * passive attacks. Numbers are written as decimal to avoid ABI padding. */
#include "config.h"
#include "permonst.h"
#include "pm.h"
#include <stdio.h>
extern struct permonst mons_init[];

#if NATTK != 6
#error Review the monster export because the attack array changed
#endif

int main(void) {
    int i, j;
    for (i=0; i<NUMMONS; i++) {
        const struct permonst *m=&mons_init[i];
        if (!m->mname || !*m->mname) return 2;
        printf("%s\t%d %d %d %d %d %d %d", m->mname,
               (unsigned char)m->mlet, m->mlevel, m->mmove, m->ac,
               m->mr, m->maligntyp, m->geno);
        for (j=0; j<NATTK; j++) {
            const struct attack *a=&m->mattk[j];
            printf(" %d %d %d %d",a->aatyp,a->adtyp,a->damn,a->damd);
        }
        printf(" %d %d %d %d %d", m->cwt, m->cnutrit, m->pxlth, m->msound, m->msize);
        printf(" %lu %lu %lu %lu %lu %lu %lu %lu %lu %lu %lu %lu %d\n",
               m->mresists,m->mconveys,m->mflags1,m->mflags2,m->mflags3,
               m->mflags4,m->mflags5,m->mflags6,m->mflags7,m->mflags8,
               m->mflags9,m->mflags10,m->mcolor);
    }
    if (!mons_init[i].mname || *mons_init[i].mname) return 3;
    return fflush(stdout) || ferror(stdout);
}
