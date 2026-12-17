static int apply_inlay(int tile,int accent){
 return (accent && ROOM_FLOOR_ID && tile==ROOM_FLOOR_ID)?accent:tile;
}
