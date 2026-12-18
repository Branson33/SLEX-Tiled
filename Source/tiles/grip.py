"""Classify by visible atlas art, never by hidden object identity."""
def classify(m):
    form=m['form']
    if form in ('Round shield','Kite shield','Tower shield','Dragonhide shield'):
        return 8 if m.get('scale')=='small' else 7
    if form in ('Sword','Crescent sword','Rapier','Broadsword'):
        return 12 if 'short' in m['label'].lower() else 1
    return {'Linked weight':17,'Dagger':2,'Tapered stake':2,'Flared axe':3,'Crescent pole axe':3,
            'Lance':4,'Knobbed mace':5,'Tapered club':5,'Bow':6,'Broad mallet':10,
            'Fork':11,'Staff':13,'Slender stick':13,'Pick':14,'Crossbow':15,
            'Brush':5,'Broad paddle':5,'Arrow':2,'Dart':2,'Mesh paddle':5,
            'Orb':9,'Fantasy sidearm':9,'Sling':9,'Coil':9,'Star':9,
            'Returning crescent':9,'Claw set':9,'Knuckle guard':9,'Wheel':9,
            'Fan':9,'Fang':16,'Jointed rods':9,'Light bulb':16}.get(form,9)

def mapping(items,count):
    kinds=[0]*count
    for v in items.values():
        for m in (v['visible'],v['known']):
            if m and m.get('tile'):
                kinds[m['tile']]=classify(m)
    return kinds

def emit(f,items,count):
    print('static const unsigned char heroGrip[]={',file=f)
    k=mapping(items,count)
    for i in range(0,count,128):print(','.join(map(str,k[i:i+128]))+',',file=f)
    print('};',file=f)
