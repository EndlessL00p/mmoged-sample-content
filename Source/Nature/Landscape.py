"""Plant the Stage 2 district using the same grid and linked meshes."""
from random import Random


def plant(place):
    rng = Random(81)

    def add(name,x,y,z=0,scale=1,turn=None):
        obj = place(name,x,y,z,rng.uniform(0,4) if turn is None else turn)
        obj.scale = (scale,)*3

    def bed(x,y,z):
        for i in range(7):
            add('Shrub01',x+.24*(i-3),y+(.12 if i%2 else -.12),z+.79,1.13)
        add('Shrub02',x,y,z+.78,.8)

    # Preserve access to seating and alternate open lawn with planted islands.
    for i,x in enumerate(range(-68,69,8)):
        bed(x-2,-15,0)
        if x%16 == 4:
            bed(x-2,-2.7,0)
        if i in (3,8,13):
            continue
        tree = ('IslandTree01','IslandTree02','IslandTree03')[i%3]
        add(tree,x+rng.uniform(-.8,.8),-17.7,0,rng.uniform(.84,1.04))
        add(('Rock07','MoonRock01','Rock09')[i%3],x+2,-18.1,-.09)
        for _ in range(21):
            add(rng.choice(['Shrub01','Shrub02']),x+rng.uniform(-3,3),
                rng.uniform(-19.3,-16.5),0,rng.uniform(.55,1.14))
    for x in (-31.5,9.5,43,67):
        for y in (3,12,18):
            add('IslandTree01',x,y,0,.74)
    # Courtyard behind the street and outer edge of the promenade.
    for x in range(-68,69,8):
        for y in (32,-32):
            place('Grass',x,y,0)
            add(rng.choice(['IslandTree02','IslandTree01']),x,y,0,rng.uniform(.8,1.12))
    for start,count in [(-27,9),(14,7)]:
        for i in range(count):
            bed(start+4*i,1.5,9 if count == 9 else 12)
