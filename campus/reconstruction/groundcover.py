"""Plant layers inside existing lawns, verge strips and soil beds.

A seeded, patchy distribution gives a denser edge and a worn open middle.
Site coordinates are in the same horizontal grid as the paths. Always pass
the local top of the soil: many lawns are on roofs, well above the terrain.
"""
from math import cos, sin, sqrt, tau
from random import Random

import shapely
from shapely.geometry import Point, Polygon

from .model import shift, shade

OLIVE = ('758731', '7f9249', '667c37', '6d813e', '8b9248')
DEEP = ('375829', '587b35', '648336', '466537', '747e33')
LIME = ('88a83d', '719a35', 'a0b943', '7c9542', '667e32')


def roots(area, rng, count, margin):
    """Stratify across the bounding box and clip to the inset soil outline."""
    area = area.buffer(-margin, quad_segs=2)
    if area.is_empty or area.area < .04:
        return
    shapely.prepare(area)
    x,y,X,Y = area.bounds
    step = sqrt(area.area/max(1, count))
    for j in range(1+int((Y-y)/step)):
        for i in range(1+int((X-x)/step)):
            p = (x+(i+rng.random())*step,y+(j+rng.random())*step)
            if shapely.contains_xy(area,*p):
                yield p


def sward(w, area, z, seed, density=.86, palette=OLIVE):
    """Short blades on the open lawn. Keep clear of tile and kerb edges."""
    rng = Random(seed)
    for x,y in roots(area, rng, min(3400,round(area.area*density)), .23):
        wave = .47 + .19*sin(x*.491+y*.27) + .17*cos(y*.756-x*.327) + .14*sin(x*1.5+y*.817)
        if rng.random() > wave+.17:
            continue
        tall = rng.uniform(.046,.133)*(.52+.87*wave)
        spread = rng.uniform(.26,.58)
        col = shade(rng.choice(palette),rng.uniform(.92,1.08))
        soil=z((x,y)) if callable(z) else z
        w.item('sward',(x,y),soil+.48*tall,spread,spread*.79,tall,col,rng.uniform(0,tau),'foliage',2)


def border(w, area, z, seed, palette, scale=.58, flowers=None):
    """Layer strappy leaves, mounded low shrubs and optional flower sprays."""
    rng = Random(seed)
    for p in roots(area, rng, round(area.area*4.8), .219):
        a = rng.uniform(0,tau)
        vigor = .72+.17*sin(p[0]*1.25+p[1])+.15*cos(p[1]*1.77)+rng.uniform(-.14,.19)
        h = max(.121,scale*vigor)
        d = rng.uniform(.526,.851)
        col = rng.choice(palette)
        w.item('blossoms',p,z+h*.439,d,d*.903,h,col,a,'leaves',0)
        if rng.random()<.64:
            w.item('flush',p,z+h*.53,d,d*.89,h,shade(col,1.124),a,'sprays',2)
        if rng.random()<.35:
            w.item('tuft',p,z+h*.486,d*.68,d*.68,h*1.23,shade(col,1.06),a,'foliage',2)
        if flowers and rng.random()<.35:
            for j in range(3):
                q = shift(p,a+j*2.4,rng.uniform(.052,.166))
                size = rng.uniform(.102,.226)
                w.item('petals',q,z+h*.877,size,size,size*.83,
                       rng.choice(flowers),a+j,'foliage',2)


def crossing(w):
    """Grass below the north rail, distinct from the elevated T8 landing."""
    from .trees import tree
    # The south bank is on the clock terrace. On this bank the mature
    # crowns reach across from the lower level. Nothing grows on the span.
    low = Polygon([(-11.56,52.97),(-6.44,52.792),(.962,53.94),(2.92,54.57),
                   (3.18,56.91),(-5.73,57.35),(-11.31,57.27)])
    low = low.difference(w.roads.buffer(.416)).difference(w.paving.buffer(.216)).difference(w.base)
    w.use('Clock_verge')
    # As elsewhere in this district the local terrain is slightly below
    # zero. Keep the plant bases in that terrain even beside the stair wall.
    border(w,low,-.064,631,DEEP,.69)
    growth = Random(186)
    for q,h in [((-5.318,56.327),11.453),((.259,56.504),10.463)]:
        if low.contains(Point(q).buffer(.305)):
            tree(w,q,h,-.064,'broad','Clock_verge',rng=growth)
