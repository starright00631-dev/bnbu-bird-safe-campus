"""The superposed routes between the teaching green and Zhonghe Square.

Horizontal evidence comes from the library and teaching aerial views and
OSM ways 1202694748, 1091010372, 1203403796, 1202694749 and 1203855694.
The lane runs between the side stair and the supporting piers, under the
paved path, and passes the driveway opening before reaching the lake.
Only the alignment and relative levels are known.
"""
from math import atan2, ceil, dist, pi, sin, cos
from random import Random

import shapely
from shapely.geometry import LineString, Polygon, Point
from .catalogue import WAYS
from .circulation import add_walls
from .facade import Elevation,WHITE
from .land import rail
from .landmarks import stairs
from .model import parts, shift, edges, path_points
from .square import SQUARE, DATUM, LOW, at, uv, shape, panel, pad, surface, guard, column
from .library_terrace import TOP,planted

LANE=1202694748
DRIVE=1203855694
ROAD=1091010372
SERVICE=1203403796
GREEN=1202694749
STRIP='a4a29e'
PAVE='c9c6bd'


def line(way):
    return LineString(WAYS[way]['xy'])


def driveway():
    start,end=WAYS[DRIVE]['xy']
    path=LineString([end,start])
    a=path.interpolate(10.281).coords[0]
    b=path.interpolate(path.length-3.46).coords[0]
    return a,b,LineString([a,b]).buffer(3.268,cap_style=2)


def cross_lane(w):
    """Service road, ceiling steelwork and slots of daylight at both ends."""
    from .society_court import pipe
    from .grounds import grade
    w.use('Lower_concourse')
    route=LineString(WAYS[LANE]['xy'][:5])
    strip=route.buffer(3.552,cap_style=3,join_style=2)
    a,b,drive=driveway()
    q=WAYS[DRIVE]['xy'][1]
    base=LineString([q,a]).buffer(3.265,cap_style=3)
    floor=strip.union(base).difference(drive)
    w.slab(floor,.018,LOW-.052,'8c8b84','stone')
    w.slab(floor,LOW-.054,LOW,'c1bdb6','paving')
    surface(w,floor,LOW)
    w.exclusion.extend([strip,base,drive])
    for n in (1.184,-1.186):
        w.slab(route.offset_curve(n).buffer(.089,cap_style=2),LOW,LOW+.012,'98958e','stone')
    # Piers just inside the retaining wall keep the whole centre clear.
    for v in [4.674]:
        for i in range(10):
            u=-106.932+i*7.202
            d=v-(u+65.53)*.0574
            column(w,u,d,LOW,SQUARE-.492)
            p=at(u,d)
            w.box(p,4.56,.931,.915,.317,'dedfd8',-.68,'frame')
    for i in range(11):
        u=-108.542+i*6.753
        v=3.319-.0583*(u+112.36)
        if i==8:
            panel(w,u,v+1.37,SQUARE-.506,.437,5.511,.31,'cdcfc6','frame')
        else:
            panel(w,u,v,SQUARE-.506,.437,8.488,.31,'cdcfc6','frame')
        for s in (-1,1):
            at_y=v+.813*s
            panel(w,u+.583,at_y,SQUARE-.452,1.183,.268,.086,'696b68','metal')
            panel(w,u+.583,at_y,SQUARE-.514,1.048,.148,.045,'ffe8bb','lamp')
    for d,r in [(2.073,.094),(2.303,.062),(2.539,.092)]:
        for p,q in zip(route.coords,list(route.coords)[1:]):
            a0=atan2(q[1]-p[1],q[0]-p[0])
            pipe(w,shift(p,a0,0,-d),shift(q,a0,0,-d),4.156,0,r)
    # Descending ramp along the strip visible beside the end wall of T1.
    vec=LineString([a,b])
    ang=atan2(b[1]-a[1],b[0]-a[0])
    def level(x,y):return LOW+(SQUARE-LOW)*vec.project(Point(x,y),normalized=True)
    grade(w,drive,level,.34,'88888a','asphalt',True)
    w.access.setdefault('ramps',[]).append([list(a),list(b),LOW,SQUARE,6.536])
    for side in (-1,1):
        x=shift(a,ang,0,side*3.264)
        y=shift(b,ang,0,side*3.264)
        w.bar((*x,LOW+.072),(*y,SQUARE+.072),.116,.147,'d5d3c8','stone')
        w.bar((*x,LOW+.201),(*y,SQUARE+.201),.053,.066,'8b8982','metal')
        # The retaining walls terminate at the horizontal ground plane.
        w.face([(*x,LOW),(*y,SQUARE-.039),(*y,SQUARE+.06),(*x,SQUARE+.06)],'656566','slate')
        rail(w,x,ang,dist(x,y),SQUARE+.04,1.047,True)
        add_walls(w,[(LineString([x,y]).buffer(.043,cap_style=2),LOW,SQUARE+1.084)])
    for i in range(12):
        p=shift(a,ang,.361+i*5.127)
        w.box(p,level(*p)+.012,.259,.027,.021,'d7dacb',ang,'mark',1)


def small_stair(w):
    """Narrow parallel stair on the side of the LRC facing T1."""
    top,start=WAYS[SERVICE]['xy']
    theta=atan2(top[1]-start[1],top[0]-start[0])
    width=2.094
    length=dist(start,top)
    half=(length-.952)/2
    def p(d,v=0):return shift(start,theta,d,v)
    floor=(LOW+SQUARE)/2
    for x,X,z,Z in [(0,half,LOW,floor),(length-half,length,floor,SQUARE)]:
        stairs(w,p(x),p(X),z,Z,width,False,'bcb9ae',(Z-z)/14,True)
        w.bar((*p(x),z-.174),(*p(X),Z-.174),width+.012,.238,'cac7be','stone')
        for side in (-1,1):
            d=side*(width/2-.063)
            a=p(x,d)
            b=p(X,d)
            w.bar((*a,z+.096),(*b,Z+.096),.121,.393,'dbd8d1','frame')
            for h in (.313,1.057):
                w.bar((*a,z+h),(*b,Z+h),.052,.064,'6f7673','metal')
            if side>0:
                w.bar((*a,z+.621),(*b,Z+.621),.032,.764,'849991','balustrade')
            for j in range(4):
                h=z+(Z-z)*j/3
                w.pole(p(x+(X-x)*j/3,d),h+.112,h+1.09,.027,'919086','metal')
    flat=LineString([p(half-.018),p(length-half+.018)]).buffer(width*.5,cap_style=2)
    w.slab(flat,floor-.349,floor,'c1bfb4','paving')
    surface(w,flat,floor,True)
    for s in (-1,1):
        rail(w,p(half,(width*.5-.063)*s),theta,length-2*half,floor+.079,1.,True)
    # The upper landing also spans the lower lane, to the T1 walkway.
    lid=LineString([p(length-.037),p(length+2.411)]).buffer(1.128,cap_style=2)
    w.slab(lid,SQUARE-.316,SQUARE+.011,'d4cfc1','paving')
    surface(w,lid,SQUARE,True)
    slot=LineString([start,p(length-.01)]).buffer(width*.5+.078,cap_style=2)
    w.exclusion.append(slot)
    rail(w,p(-.072,width*.5+.128),theta,length+.12,SQUARE,1.062,True)
    return slot


def covered_stair(w,top):
    """Long inclined stair beside the planted slope and white roof."""
    from .grounds import grade
    start=(83.63,-74.75)
    end=(88.11,-61.25)
    theta=atan2(end[1]-start[1],end[0]-start[0])
    length=dist(start,end)
    mid=(length-1.522)/2
    high=top(*end)+.065
    z=(high+LOW)*.5
    def p(d,v=0):return shift(start,theta,d,v)
    width=4.53
    slot=LineString([start,end]).buffer(width*.5,cap_style=2)
    # Matching pairs of treads run between the paved platforms.
    for a,b,x,y in [(0,mid,LOW,z),(length-mid,length,z,high)]:
        stairs(w,p(a),p(b),x,y,width,False,'bbb9b0',(y-x)/21)
        for sign in (-1,1):
            l=sign*2.187
            r=p(a,l)
            s=p(b,l)
            w.bar((*r,x+.121),(*s,y+.121),.178,.457,'e5e2da','stone')
            w.bar((*r,x+.68),(*s,y+.68),.033,.934,'5b9688','balustrade')
            w.bar((*r,x+1.161),(*s,y+1.161),.063,.054,'656b61','metal')
            for j in range(5):
                h=x+(y-x)*j/4
                w.pole(p(a+(b-a)*j/4,l),h+.109,h+1.189,.024,'838888','metal',1)
    landing=LineString([p(mid-.012),p(length-mid+.012)]).buffer(width*.5,cap_style=2)
    w.slab(landing,LOW-.116,z,'c7c5bf','paving')
    surface(w,landing,z,True)
    end_pad=LineString([p(length-.05),p(length+2.37)]).buffer(2.297,cap_style=2)
    w.slab(end_pad,high-.314,high,'c9c5b8','paving')
    surface(w,end_pad,high,True)
    for s in (-1,1):
        rail(w,p(mid,2.19*s),theta,length-2*mid,z+.117,1.054,True)
        for x,h in [(1.237,LOW+.72),(mid+.793,z),(length-.792,high-.399)]:
            w.box(p(x,2.315*s),h+1.862,.351,.287,4.144,'e6e4dc',theta,'frame')
    # View from above shows two recessed roof strips with three cross
    # members. Use a common plane for the four sides of each opening.
    def height(x,y):
        d=(x-start[0])*cos(theta)+(y-start[1])*sin(theta)
        return SQUARE+1.816+4.274*d/length
    canopy=LineString([p(-.513),p(length+.193)]).buffer(2.541,cap_style=2)
    grade(w,canopy,height,.291,'aba998','roof')
    for s in (-1,1):
        for d in (2.466,1.89):
            r=p(-.549,d*s)
            q=p(length+.227,d*s)
            w.bar((*r,height(*r)),(*q,height(*q)),.24,.564,'f1efea','frame')
    for d in (-.499,mid+.64,length+.201):
        w.box(p(d),height(*p(d)),.214,5.132,.567,'e6e4dc',theta,'frame')
    for j in range(6):
        d=.746+j*2.38
        w.box(p(d),height(*p(d))-.327,.168,1.698,.072,'ffedc4',theta,'lamp',1)
    w.exclusion.append(slot)
    return slot


def main_floor(w,openings):
    """The open, gently striped forecourt of T1 continues to T2 and T3."""
    w.use('Academic_walk')
    edge=shape((-30.066,-7.114),(-39.848,-6.464),(-99.981,-.669),
      (-104.493,-7.634),(-145.521,-32.343),(-166.576,-42.212),
      (-181.608,-23.461),(-205.43,-3.516),(-212.879,7.468),
      (-214.263,56.713),(-199.018,82.516),(-90.711,79.237),(-21.384,74.578),
      (-19.924,33.083),(-25.079,18.327),(-29.938,4.071))
    # The short T1 stair arrives on the street side of the green roof.
    # The cut follows the mapped direction under the grass edge.
    edge=edge.union(w.green_contour).union(line(ROAD).buffer(3.401))
    a,b,drive=driveway()
    corridor=line(LANE).buffer(4.375,cap_style=3,join_style=2).union(
        LineString([a,WAYS[DRIVE]['xy'][1]]).buffer(3.721,cap_style=3))
    border=shapely.union_all([Polygon(p) for p in w.access['lightWells']])
    holes=shapely.union_all([openings,drive,border])
    # The wing stands above Virtue Road. Clip the west end to the bank
    # so it cannot cut across the residence entrance at eye level.
    from .virtue import apron_cut
    edge=edge.difference(apron_cut())
    ground=edge.difference(holes)
    # Hollow only the underside above the service aisle.
    solid=ground.difference(corridor)
    w.slab(solid,.06,SQUARE-.399,'a7a298','stone')
    surface(w,solid,SQUARE)
    upper=ground.intersection(corridor)
    surface(w,upper,SQUARE,True)
    w.slab(ground,SQUARE-.411,SQUARE-.045,'cccac1','frame')
    w.slab(ground,SQUARE-.047,SQUARE-.018,'c1bdb5','paving')
    w.exclusion.append(edge)
    # Garden and road lines are projected onto the raised site too.
    mask=ground.difference(w.base.buffer(-.061)).difference(w.green_contour)
    w.slab(w.gardens.intersection(mask),SQUARE-.019,SQUARE+.018,'889443','meadow')
    w.slab(w.paving.intersection(mask),SQUARE-.022,SQUARE+.009,'c9c6bb','paving')
    w.slab(w.roads.intersection(mask),SQUARE-.017,SQUARE+.01,'8c8a88','asphalt')
    trace=line(ROAD).buffer(3.039,cap_style=2,join_style=2).intersection(mask)
    w.slab(trace,SQUARE+.004,SQUARE+.021,PAVE,'paving')
    for d in (-2.411,2.424):
        lane=line(ROAD).offset_curve(d,join_style=2).buffer(.149,cap_style=2).intersection(trace)
        w.slab(lane,SQUARE+.019,SQUARE+.031,STRIP,'stone')
    # Bands turn the corner beside the glass of the library.
    for j in range(4):
        v=-5.842+j*5.892
        g=pad(-47.914,-29.969,v-1.282,v+1.63).intersection(mask)
        w.slab(g,SQUARE+.013,SQUARE+.025,'dfd5c4','paving')
        g=pad(-48.041,-29.966,v+1.623,v+4.601).intersection(mask)
        w.slab(g,SQUARE+.013,SQUARE+.027,'aaa8a2','paving')
    planted_area=shape((-48.31,12.511),(-68.343,17.318),(-69.348,22.452),(-60.511,21.424))
    planted(w,planted_area.intersection(mask).difference(trace),SQUARE,'466529',412,.413)
    w.south_terrace=ground


def roof_link(w):
    # Long tiled walk and the small glazed strip between the two roofs.
    path=shape((-56.029,-27.742),(-99.959,-27.662),(-100.057,-31.291),
               (-74.39,-35.25),(-67.339,-38.894),(-56.029,-43.176))
    w.slab(path,TOP-.363,TOP-.024,'e0ddd5','frame')
    w.slab(path,TOP-.027,TOP,'c3c2bb','paving')
    surface(w,path,TOP,True)
    skylight=shape((-71.327,-27.87),(-76.32,-27.927),(-77.063,-34.667),(-71.526,-36.656))
    w.slab(skylight,TOP-.021,TOP+.038,'708892','glass')
    w.rim(skylight,TOP+.034,TOP+.093,.074,'536a72','metal')
    for i in range(1,4):
        a,b=at(-71.332-1.284*i,-27.912),at(-71.53-1.384*i,-36.65+.495*i)
        w.bar((*a,TOP+.051),(*b,TOP+.051),.071,.049,'526a76','metal')
    w.exclusion.append(path)
    # The path on the planting side of the glazing is part of the
    # access route and is connected to the same floor as the top riser.
    w.slab(path.intersection(pad(-99.876,-77.23,-31.22,-27.81)),
           TOP-.011,TOP+.047,'cccbc2','paving')


def library_approach(w,top):
    w.use('Academic_walk')
    roof_link(w)
    slot=small_stair(w)
    other=covered_stair(w,top)
    w.lrc_stair_slots=slot.union(other)
    main_floor(w,w.lrc_stair_slots)
    cross_lane(w)
