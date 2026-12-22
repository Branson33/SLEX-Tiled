#ifndef SLEX_ORACLE_H
#define SLEX_ORACLE_H
/* The view owns a copy. Only the game thread reads NetHack structures.
   Coordinates are zero-based, as in the renderer. No pointers cross threads. */
#define ORACLE_MAX (79*21)
typedef struct {
    int x,y,tile,level,ac,speed,mr,alignment,attitude;
    int wounds; /* 0 hides the bar. Only a coarse 1..6 rating reaches the UI. */
    unsigned long uid;
    char name[96],species[96],traits[192],defenses[128],attacks[8][96];
    int attack_count;
} OracleMonster;
typedef struct {
    int hp,maxhp,mp,maxmp,level,ac,turn,depth,polymorphed,valid,count;
    int str,dex,con,intel,wis,cha;
    long gold;
    char name[64];
    OracleMonster monsters[ORACLE_MAX];
} OracleState;
extern void tile_oracle(const OracleState *);
#endif
