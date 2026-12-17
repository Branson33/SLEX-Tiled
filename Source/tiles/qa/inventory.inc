/* A separate new character for the real tty inventory and selector paths.
 * These test items never enter the save/restore regression character. */
static struct obj *qa_carry(int type,int enchantment){
    struct obj *o=mksobj(type,FALSE,3,FALSE);
    if(!o||o->otyp!=type)abort();
    o->spe=enchantment;
    o->oinvis=o->oinvisreal=0;
    o->known=0;
    o->dknown=1;
    o->quan=1;
    o->owt=weight(o);
    return addinv(o);
}
static void qa_inv_expected(FILE *file,const char *test,struct obj *o){
    int t=o->otyp,d=objects[t].oc_descr_idx;
    fprintf(file,"%s\t%c\t%d\t%d\n",test,o->invlet,tileObj[QA_SLOT(d)],tileNamed[QA_SLOT(t)]);
}
static void qa_inventory(void){
    int saved=u.tempsupernastytrap_uninformation;
    int z=0,w=bases[WAND_CLASS];
    char selected,cancelled;
    FILE *file;
    struct obj *stone,*touch,*potion,*wand,*arrow=0;
    display_nhwindow(WIN_MESSAGE,TRUE);
    flags.invlet_constant=TRUE;
    flags.sortpack=TRUE;
    flags.perm_invent=FALSE;
    stone=qa_carry(QA_LUCK,0);
    touch=qa_carry(QA_TOUCH,0);
    potion=qa_carry(POT_HEALING,0);
    /* This label deliberately exceeds the 80-column tty when prefixed
     * with the description and inventory selector. */
    wand=oname(qa_carry(w,2),"QA carrier for the full inventory text with its END-LABEL");
    objects[QA_LUCK].oc_name_known=objects[QA_TOUCH].oc_name_known=0;
    objects[POT_HEALING].oc_name_known=objects[w].oc_name_known=0;
    /* Separate enchantments prevent stacks merging and force a second page. */
    while(inv_cnt()<38 && z<45)arrow=qa_carry(ARROW,++z);
    if(!arrow||inv_cnt()<38)abort();
    newsym(u.ux,u.uy);
    flush_screen(1);
    file=fopen("inventory.expected","w");
    if(!file)abort();
    qa_inv_expected(file,"luck",stone);
    qa_inv_expected(file,"touch",touch);
    qa_inv_expected(file,"potion",potion);
    qa_inv_expected(file,"wand",wand);
    qa_inv_expected(file,"arrow",arrow);
    fclose(file);
    /* Explicit PICK_ONE and cancel results are easier to inspect here.
     * The final menu is driven by 'i' through the normal command loop. */
    file=fopen("panel.txt","w");
    if(!file)abort();
    fclose(file);
    selected=display_inventory((char *)0,TRUE);
    /* Deliberately consecutive pickers. No intervening game flush. */
    u.tempsupernastytrap_uninformation=1;
    cancelled=display_inventory((char *)0,TRUE);
    u.tempsupernastytrap_uninformation=saved;
    file=fopen("inventory.reply","w");
    if(!file)abort();
    fprintf(file,"%d %d\n",(unsigned char)selected,(unsigned char)cancelled);
    fclose(file);
    objects[QA_LUCK].oc_name_known=stone->known=1;
    pline("QA-INVENTORY-READY");
    display_nhwindow(WIN_MESSAGE,TRUE);
}
