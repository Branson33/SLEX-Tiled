#ifndef SLEX_ORACLE_H
#define SLEX_ORACLE_H
/* The view owns a copy. Only the game thread reads NetHack structures.
   Coordinates are zero-based, as in the renderer. No pointers cross threads. */
#define ORACLE_MAX (79*21)
enum {
    FX_NONE,FX_FLOOR,FX_WALL,FX_LAVA,FX_FLAME,FX_PORTAL,FX_FOUNTAIN,
    FX_WATER,FX_ICE,FX_ALTAR,FX_MIST,FX_COUNT
};
/* A light cell only applies while the renderer still shows this exact tile.
   Empty cells neither receive nor transmit light. */
typedef struct { int tile; unsigned char kind; } OracleLight;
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
    int lit_tool; /* A visible carried tool marked lit by the game. */
    /* The tty can leave the item or terrain glyph unchanged as the
       hero moves across it. Zero means no separate hero layer. */
    int cover_x,cover_y,cover_tile;
    OracleLight light[21][79];
    int backdrop[21][79]; /* Exact published object ID, never the ground beneath it. */
    int remembered_item[21][79]; /* Replace only this stale display tile with remembered floor. */
    /* Exact displayed terrain ID. Positive in sight, negative in map
       memory, zero for unverified, obscured or non-terrain cells. */
    int terrain_sight[21][79];
    OracleMonster monsters[ORACLE_MAX];
} OracleState;
extern void tile_oracle(const OracleState *);
#endif
