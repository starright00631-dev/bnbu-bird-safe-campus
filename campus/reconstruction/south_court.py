"""Raised approach, road junction and garden between the two halls.

The square, both sides of University Avenue and the landing of the
Changsheng Road ramp meet at a common datum. The slope outside the
campus blends into the coarser terrain. Its run is an estimate.
"""
from math import atan2, pi, dist, sin, cos, tau
from random import Random
import shapely
from shapely.geometry import LineString, Point, Polygon

from .catalogue import WAYS,way
from .approach import driveway,line
from .square import at,uv,shape,pad,panel,surface,DATUM,SQUARE,AXIS
from .model import parts,shift,path_points
from .circulation import add_walls
from .land import outline
from .facade import WHITE
from .grounds import grade
from .trees import shrub


def local_grade(w,pt):
    p=Point(pt)
    if w.south_bank.covers(p) or w.south_terrace.covers(p) or w.square_apron.covers(p):
        return DATUM
    return 0.


def transition(w,p,q,r,s):
    """Continue both the walking surface and road paint down the outer bank."""
    a,b,c,d=[at(*pt) for pt in (p,q,r,s)]
    span=Polygon([a,b,c,d])
    dx,dy=b[0]-a[0],b[1]-a[1]
    k=(.105-SQUARE)/(dx*(c[1]-a[1])-dy*(c[0]-a[0]))
    X,Y,Z=-dy*k,dx*k,SQUARE+k*(dy*a[0]-dx*a[1])
    def elevation(offset):
        return lambda x,y:X*x+Y*y+Z+offset
    grade(w,span,elevation(-.029),.212,'8da455','meadow',True)
    road=span.intersection(w.roads)
    grade(w,road.buffer(.39).intersection(span),elevation(-.022),.023,'bdb8a6','paving')
    grade(w,road,elevation(-.008),.027,'737579','asphalt')
    grade(w,w.paving.intersection(span).difference(road),elevation(-.013),.049,'bdbab1','paving')
    w.exclusion.append(span)
    w.access.setdefault('inclines',[]).append([outline(span),X,Y,Z])


def district(w):
    w.use('South_grounds')
    # Only the right end of the theatre forecourt rests directly on
    # earth. At the other end the walkway continues under the plaza.
    from .virtue import hillside
    footprint=shape((-119.,70.),(-119.,172.),(119.,172.),(119.,-21.939),(94.013,-21.939),(93.794,-18.192),
                    (49.094,-18.192),(49.094,3.104), (28.818,4.419),
                    (23.575,31.781),(-24.281,31.78),(-60.,61.286))
    cut=driveway()[2]
    w.south_bank=footprint.difference(cut)
    solid=w.south_bank.difference(w.south_terrace).difference(w.square_apron)
    w.slab(solid,.039,SQUARE-.097,'aaa597','stone')
    w.slab(solid,SQUARE-.11,SQUARE-.038,'c1bcae','paving')
    surface(w,solid.buffer(.018,join_style=2).difference(cut),SQUARE)
    w.exclusion.append(footprint)
    # Jintong Road continues around the edge of the site. Intersect
    # paint and curbs with its mapped centreline before lifting them.
    street=shapely.line_merge(shapely.union_all([line(i) for i in (876760181,1208305747,1488489602)]))
    cross=line(664082925)
    limits=w.south_bank.difference(w.base.buffer(-.08))
    w.slab(w.gardens.intersection(limits),SQUARE-.049,SQUARE-.023,'83984f','meadow')
    w.slab(w.paving.intersection(limits),SQUARE-.048,SQUARE-.017,'d3cfc4','paving')
    middle=pad(-20.853,24.61,22.2,143.42)
    roads=w.roads.difference(middle).intersection(limits)
    w.slab(roads.buffer(.433,join_style=2).intersection(limits),SQUARE-.029,SQUARE-.014,'bdbbac','stone')
    w.slab(roads,SQUARE-.018,SQUARE-.007,'797878','asphalt')
    back=cross.buffer(3.624,cap_style=2).intersection(limits.union(w.south_terrace)).difference(cut).difference(w.base)
    w.slab(back.buffer(.385).difference(cut),SQUARE-.037,SQUARE+.026,'dad5ca','stone')
    w.slab(back,SQUARE+.013,SQUARE+.032,'817f7d','asphalt')
    for s in (-1,1):
        side=street.offset_curve(s*9.78)
        protected=side.buffer(1.715).intersection(footprint).difference(pad(-9.64,14.26,132.,158.21))
        w.slab(protected,SQUARE-.017,SQUARE+.04,'b86b57','paving')
        for d,color in ((.129,'e8b94c'),(7.269,'efede0')):
            mark=street.offset_curve(s*d).buffer(.059).intersection(footprint)
            w.slab(mark,SQUARE-.008,SQUARE+.007,color,'mark')
        for point,a in path_points(street,7.577):
            if not footprint.contains(Point(point).buffer(3.87)):continue
            w.box(shift(point,a,0,s*3.79),SQUARE+.006,3.85,.12,.027,'f4f1eb',a,'mark')
    for u,v,a in [(-15.8,157.16,-.028),(26.3,155.6,-.041),(72.48,153.89,-.032),(-116.1,160.,-.029)]:
        for j in range(-8,9):
            q=shift(at(u,v),AXIS-a,0,j*.883)
            w.box(q,SQUARE+.013,3.74,.457,.026,'f1efeb',AXIS-a,'mark')
    for j in range(-13,14):
        point=shift(at(3.855,146.83),AXIS+.029,.896*j,0)
        w.box(point,SQUARE+.087,.37,4.383,.029,'edeee7',AXIS+.029,'mark')
    # At the edge of the modeled district the high road surface runs
    # down over the surrounding terrain. Continue the verge at the ends.
    transition(w,(-119.,172.),(119.,172.),(157.,209.),(-119.,209.))
    transition(w,(119.,172.),(119.,-21.939),(157.,-21.939),(157.,209.))
    transition(w,(119.,-21.939),(94.013,-21.939),(94.014,-34.284),(157.,-34.284))
    hillside(w)
    perimeter(w,limits,street)


def perimeter(w,limits,street):
    rng=Random(60159)
    # Treed verge, alternating pale and dark sections of the curb, and
    # a pedestrian path behind the sports complex.
    verge=street.offset_curve(14.52)
    green=verge.buffer(2.573).intersection(limits).difference(w.roads).difference(pad(-19.26,27.81,119.53,152.12))
    w.slab(green,SQUARE-.013,SQUARE+.072,'7f9946','meadow')
    for p,a in path_points(verge,7.886):
        if not green.contains(Point(p)):continue
        w.streetProps.append(('tree',p,SQUARE+.053,rng.uniform(6.18,9.316)))
        for j in range(8):
            q=shift(p,a,rng.uniform(-2.85,2.85),rng.uniform(-.773,.773))
            shrub(w,q,rng.uniform(.374,.674),SQUARE+.061,rng.choice(('579042','8b9e40','537937')),width=1.364)
    for p,a in path_points(street.offset_curve(-10.156),9.68):
        if limits.contains(Point(p)) and w.roads.distance(Point(p))>.53:
            w.streetProps.append(('tree',p,SQUARE+.031,rng.uniform(6.21,10.331)))
    for side in (-1,1):
        path=line(1208305746).offset_curve(side*4.482)
        for p,a in path_points(path,8.57):
            if limits.contains(Point(p)) and w.base.distance(Point(p))>2.13 and w.roads.distance(Point(p))>.282:
                w.streetProps.append(('tree',p,SQUARE+.022,rng.uniform(5.87,7.791)))


def plaza_garden(w):
    w.use('Zhonghe_square')
    rng=Random(9072)
    circle=way(1202212889)
    center=circle.centroid.coords[0]
    w.slab(circle,SQUARE+.012,SQUARE+.141,'a9a58e','stone')
    w.slab(circle.buffer(-.094),SQUARE+.133,SQUARE+.216,'537d2e','meadow')
    for inner,outer,h,swatch in [(4.28,5.276,.316,'4a7624'),(3.1,4.271,.538,'a5ba25'),(2.71,3.07,.38,'5c7827'),(.01,2.66,.47,'638e2f')]:
        ring=Point(center).buffer(outer,quad_segs=28).difference(Point(center).buffer(inner,quad_segs=28))
        w.slab(ring,SQUARE+.174,SQUARE+h,swatch,'turf')
        for i in range(round(ring.area*5.6)):
            q=shift(center,rng.uniform(0,tau),rng.uniform(inner+.025,outer-.04))
            shrub(w,q,rng.uniform(.129,.233),SQUARE+h-.071,swatch,width=.638,lod=1)
    w.exclusion.append(circle)
    add_walls(w,[(circle.buffer(-.157),SQUARE,SQUARE+.552)])
    # Split planted strips flank the two glass lanterns west of the bed.
    for u,v,width,depth,b,roof in [(24.37,18.847,4.291,3.646,1.17,1.752),(24.47,14.466,3.328,1.98,1.47,1.538)]:
        area=pad(u-width/2,u+width/2,v-depth/2,v+depth/2)
        planting=area.buffer(.932,join_style=2)
        w.slab(planting,SQUARE+.01,SQUARE+.207,'c3c3b8','stone')
        w.slab(planting.buffer(-.13),SQUARE+.206,SQUARE+.327,'92a641','turf')
        for pt,a in path_points(LineString(planting.buffer(-.421).exterior),.51):
            shrub(w,pt,rng.uniform(.341,.482),SQUARE+.251,'8da943',width=.864,lod=1)
        w.slab(area,SQUARE+.21,SQUARE+b,'46727b','glass')
        for x,X,di in ((u-width*.5,u+width*.5,1),(u+width*.5,u-width*.5,-1)):
            panel(w,x,v,SQUARE+b/2,.131,depth,b,'d3d2c9','metal')
            for i in range(5):
                panel(w,x+(X-x)*i/4,v+di*depth*.5,SQUARE+b/2,.068,.095,b,'c5c3bc','metal')
        top=area.buffer(.21,join_style=2)
        def z(x,y):return SQUARE+b+(roof-b)*((uv((x,y))[0]-u)/width+.5)
        grade(w,top,z,.11,'789299' if depth>3 else 'e8e9e5','glass' if depth>3 else 'frame')
        for i in range(6):
            x=u+(i/5-.5)*width
            p,q=at(x,v-depth/2-.208),at(x,v+depth/2+.208)
            w.bar((*p,z(*p)+.045),(*q,z(*q)+.045),.081,.061,'c3cbc8','metal')
        add_walls(w,[(area,SQUARE,SQUARE+roof+.07)])
