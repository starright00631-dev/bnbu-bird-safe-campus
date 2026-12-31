"""The lawn at the foot of the planted library roof.

The portal in the tour, the wide evening frame and the two closer
day views show a diagonal tiled walk, two benches round the lychee
and individual stone pads beyond its edge. The red paving lies south
of this grassy area by T3. Neither aerial resolves absolute levels.
"""
from math import atan2,dist,cos,sin,pi
import shapely
from shapely.geometry import Polygon,LineString,Point
from .model import shift,path_points
from .trees import shrub
from .green import hedge
from .stonework import joints
from .catalogue import WAYS
from .circulation import add_walls


def lychee_garden(w,ground,rng):
    # Do not place grass under the three approaches or on the bridge.
    w.use('Lychee_plaza')
    lawn=Polygon([(12.443,-1.88),(58.311,-6.319),(72.49,8.748),(63.307,35.63),
                  (50.264,48.719),(13.141,48.98)]).intersection(ground)
    front=LineString(WAYS[1091010424]['xy'])
    side=LineString(WAYS[1201716523]['xy'])
    along=LineString(WAYS[1091010425]['xy'][3:7])
    deck=LineString(WAYS[1091010376]['xy'])
    pale=shapely.union_all([front.buffer(1.908,join_style=2),side.buffer(1.58,join_style=2),
                    along.buffer(2.118,join_style=2),deck.buffer(2.262,join_style=2)])
    verge=Polygon([(7.8,47.043),(13.45,43.76),(18.19,37.21),(20.112,41.97),
            (27.643,46.89),(28.14,50.95),(10.33,56.243),(6.58,52.488)])
    walks=pale.union(verge).intersection(ground)
    # The stepped outline next to the sculpture runs in and out of the
    # lawn. The two smaller polygonal pads sit free of the main court.
    apron=Polygon([(21.27,11.44),(24.18,7.47),(40.68,-3.32),(44.417,-5.221),
        (53.84,5.197),(51.76,9.109),(48.25,10.51),(46.81,9.65),(45.33,9.91),
        (44.12,11.46),(42.11,11.39),(40.26,10.102),(38.76,11.21),
        (39.46,12.263),(37.07,13.922),(34.261,12.81),(33.27,14.21),
        (30.81,13.98),(28.72,11.61),(24.57,14.382)])
    walks=walks.union(apron)
    from .groundcover import sward
    green=lawn.difference(walks)
    w.slab(green,.128,.174,'81934a','meadow')
    pads=shapely.union_all([Point(p).buffer(r) for p,r in
           [((40.32,13.6),1.1),((43.11,14.252),1.19),((46.12,15.93),1.52),
            ((47.762,14.484),.948),((30.86,29.38),2.6)]])
    sward(w,green.difference(pads),.174,730)
    w.slab(walks,.133,.202,'c9c5ba','paving')
    w.rim(walks,.195,.223,.149,'dad7c8','stone')
    inside=apron.buffer(-.371,join_style=2).difference(front.buffer(1.75))
    w.slab(inside,.195,.211,'b0aa9b','paving')
    joints(w,walks.intersection(lawn.buffer(5)),.22,(42.92,-3.57),.816,.593,.593,'9f9e93',width=.011)
    for x,y,r in ((40.32,13.6,.925),(43.11,14.252,1.056),(46.12,15.93,1.392),(47.762,14.484,.808)):
        pts=[shift((x,y),.123+k*2*pi/6,r*rng.uniform(.93,1.1)) for k in range(6)]
        pad=Polygon(pts)
        w.slab(pad,.12,.228,'bcbbaf','paving')
        w.rim(pad,.211,.263,.124,'dbd8c9','stone')
    # Two slatted seats along the inside of the tiled angle.
    walls=[]
    for p,q in [((28.856,9.73),(36.9,3.743)),((46.74,2.519),(50.981,6.777))]:
        az=atan2(q[1]-p[1],q[0]-p[0])
        l=dist(p,q)
        pt=shift(p,az,l*.5)
        w.box(pt,.383,l,.831,.453,'ceccbc',az,'stone')
        for j in range(8):
            w.box(shift(pt,az,0,(j-3.5)*.112),.651,l+.018,.101,.106,'ae643d',az,'timber')
        walls.append((LineString([p,q]).buffer(.438,cap_style=2),.16,.72))
    # Y-shaped seats and low ball planting, clearly separate from the clock.
    for x,y in ((38.87,-7.82),(46.433,-5.176),(50.176,-5.794)):
        a=rng.uniform(.13,2.46)
        for j in range(3):
            angle=a+j*2*pi/3
            w.box(shift((x,y),angle,.802),.528,1.812,.639,.132,'e3e0d5',angle,'frame')
            w.box(shift((x,y),angle,1.241),.278,.133,.576,.423,'a4a8a2',angle,'frame')
    for x,y,r in ((38.1,16.91,1.917),(45.58,21.421,1.477),(31.604,17.428,.897),(46.18,23.61,1.47)):
        for k in range(38):
            a=k*2.39
            t=(k/38)**.5
            shrub(w,shift((x,y),a,r*t),r*(1.01-.33*t**2),.144,
                '8c9e42' if x<39 else '507e38',width=r*.72,lod=1 if k%4 else 0)
    # The near edge is a hedge with tree trunks behind, leaving the
    # long view of the clock unobstructed from the T7 classroom side.
    for s in (-1,1):
        line=LineString([(19.94,-14.22),(19.,13.22),(14.7,47.23)])
        bed=line.offset_curve(s*3.127).buffer(.709,cap_style=2).difference(walks.buffer(.76))
        hedge(w,bed,'617c30' if s>0 else '7c912c',.682,rng)
    for pt in ((19.661,29.088),(18.463,35.027),(17.447,41.22),(23.146,4.41),(15.441,20.312)):
        if not walks.contains(Point(pt)):w.streetProps.append(('tree',pt,.155,rng.uniform(5.9,8.682)))
    add_walls(w,walls)
