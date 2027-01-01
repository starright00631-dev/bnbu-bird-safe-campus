"""The uncovered island landing between the Gallery arch and the boardwalk.

The two enlarged timber pads and the strip of exposed stone follow the
oblique Gallery views and overhead tour. Only the centre lines are mapped.
Build the floor, walking mask and guard rail from the same outline.
"""
from math import atan2, ceil, dist
from random import Random

import shapely
from shapely.geometry import LineString, Polygon
from shapely.ops import substring

from .catalogue import WAYS
from .circulation import add_walls
from .land import outline, lake_rail
from .model import edges, shift, shade

HEIGHT = .71
WIDTH = 3.08
BOW = 1.38
INSET = 8.36


def rectangle(origin, angle, start, end, low, high):
    return Polygon([shift(origin,angle,x,y) for x,y in
                    ((start,low),(end,low),(end,high),(start,high))])


def direction(a,b):
    return atan2(b[1]-a[1],b[0]-a[0])


def platforms(curve):
    """Cut a single opening at each end, keeping the bridge abutment flush."""
    start=curve.length-INSET
    boardwalk=substring(curve,0,start)
    tail=substring(curve,start,curve.length)
    link=LineString(WAYS[1091010409]['xy'])
    a,b=link.coords
    arch=WAYS[1091010408]['xy']
    assert dist(a,tail.coords[-1])<.01 and dist(b,arch[0])<.01
    first=direction(*tail.coords[:2])
    angle=direction(a,b)
    last=direction(*arch)
    island=rectangle(a,angle,-4.87,3.21,-8.88,1.93)
    foot=rectangle(b,last,-5.77,0,-3.33,5.072)
    neck=link.buffer(WIDTH/2,cap_style=2)
    # Clip the link to the angled edge at the foot of the arch.
    neck=neck.difference(rectangle(b,last,-1.4,2,-3.5,3.5))
    deck=shapely.union_all([island,foot,neck,tail.buffer(2.105,cap_style=2)])
    assert deck.geom_type=='Polygon' and not deck.interiors
    # A low apron of exposed irregular stone projects beyond the timber
    # only at the water-facing corner of the larger platform.
    shelf=rectangle(a,angle,-2.37,4.91,-10.48,-5.93)
    openings=[LineString([shift(p,t,0,s*r) for s in (-1,1)])
              for p,t,r in [(tail.coords[0],first,2.105),(b,last,WIDTH/2)]]
    guard=deck.exterior.difference(shapely.union_all(openings).buffer(.085))
    return boardwalk,deck,shelf,guard,angle


def landing(w,curve):
    from .model import path_points
    boardwalk,deck,shelf,guard,angle=platforms(curve)
    rng=Random(1091010409)
    w.use('Island_landing')
    stone=deck.union(shelf)
    w.slab(stone,-.236,.443,'918776','stone')
    w.slab(deck,.44,HEIGHT,'b57560','timber')
    # The bridge ramp and timber cap are triangulated independently. Lap
    # the end boards across the joint so rounding can't leave a slit.
    arch=WAYS[1091010408]['xy']
    w.box(arch[0],HEIGHT-.022,.089,WIDTH-.014,.05,'925e4b',direction(*arch),'timber')
    w.exclusion.append(stone)
    w.access.setdefault('decks',[]).append([outline(deck),HEIGHT])

    # Vary stone sizes along the low retaining face, below the board level.
    for pt,t,length in edges(shapely.orient_polygons(stone)):
        count=ceil(length/.45)
        for j in range(count):
            q=shift(pt,t,(j+.5)*length/count,-.021)
            w.item('rock',q,.248,length/count*1.13,.196,rng.uniform(.269,.394),
                   rng.choice(('655f51','847d6e','6f6c60','af9e8a','756957')),t,'stone',1)
    for pt,t in path_points(LineString(shelf.exterior.coords),.297,.16):
        if deck.distance(shapely.Point(pt))<.186:continue
        w.item('rock',pt,.454,.314,.246,.125,'8f8670',t,'stone',1)
    # Cut each floorboard joint to the combined footprint so the narrow
    # connection remains open without a rail across its middle.
    origin=curve.coords[-1]
    for j in range(-36,55):
        seam=LineString([shift(origin,angle,j*.208,side) for side in (-12,7)])
        for seg in shapely.get_parts(seam.intersection(deck)):
            if seg.length<.009:continue
            w.box(seg.centroid.coords[0],HEIGHT-.002,.007,seg.length,.007,
                  shade('764d3d',rng.uniform(.94,1.08)),angle,'timber',1)
    for line in shapely.get_parts(guard):
        for p,q in zip(line.coords,list(line.coords)[1:]):
            lake_rail(w,p,direction(p,q),dist(p,q),HEIGHT,1.04)
    add_walls(w,[(guard.buffer(.046,quad_segs=2),HEIGHT,HEIGHT+1.04)])
    return boardwalk,deck
