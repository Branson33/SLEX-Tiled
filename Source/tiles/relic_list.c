/* Host-only exporter for the static artifact base types and names. */
#include "hack.h"
#include "artifact.h"
#include "artilist.h"
int main(void) {
    int i;
    for(i=0;i<SIZE(artilist_pre)-1;i++){
        const struct artifact *a=&artilist_pre[i];
        if(!a->name || strpbrk(a->name, "\t\r\n")) return 1;
        printf("%d\t%d\t%s\n", i, a->otyp, a->name);
    }
    if (artilist_pre[i].otyp || artilist_pre[i].name) return 2;
    return ferror(stdout)?3:0;
}
