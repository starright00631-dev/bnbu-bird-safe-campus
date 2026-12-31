"""The long red and grey promenade on the V25 / T29 plinth.

The high angle in the UIC tour supplies the skewed bands and the small
glass roof beside them. Campus View 19 and 30 and the two street-facing
housing photos show the taper, the white seats and a much narrower path
under the windows. Only the main routes have map centrelines.
"""
from math import atan2,dist,ceil,pi
from random import Random
import shapely
from shapely.ops import nearest_points
from scipy.interpolate import CubicSpline
from shapely.geometry import Polygon,Point,LineString
from .bo_ya_access import BASE,CUTS,NORTH,crossing
from .catalogue import WAYS
from .model import shift,path_points
from .levels import strip
from .stonework import joints
from .trees import shrub
from .circulation import add_walls


def curve(*points):
    spline=CubicSpline(range(len(points)),points,bc_type='natural')
    return LineString(spline([i/12 for i in range((len(points)-1)*12+1)])).simplify(.04)


def roof_light(w,z):
    # Faceted low skylight next to the second red course. The low rim and
    # hip are visible from the green, but the room below is not documented.
    vertices=[(-34.14,36.429),(-42.44,42.613),(-41.22,44.036),
              (-36.712,46.238),(-33.287,44.447)]
    section=Polygon(vertices)
    w.slab(section,z-.097,z+.316,'c9c7ba','stone')
    w.rim(section,z+.236,z+.416,.164,'e0e0d9','frame')
    ridge=(-37.862,42.863,z+.837)
    for p,q in zip(vertices,vertices[1:]+vertices[:1]):
        w.face([(*q,z+.392),(*p,z+.392),ridge],'85a7ad','glass')
        w.bar((*p,z+.417),(*q,z+.417),.085,.068,'bcbbb1','metal')
        w.bar((*p,z+.417),ridge,.072,.047,'e0ddd4','metal')
        for j in range(1,4):
            a,b=(tuple(x+(y-x)*j/4 for x,y in zip(ridge,(*v,z+.402))) for v in (p,q))
            w.bar(a,b,.041,.038,'acb6b2','metal',1)
    add_walls(w,[(section,z,z+.838)])
    return section


def promenade(w,podium,blocks,rng):
    clear=podium.difference(blocks.buffer(.478)).difference(CUTS)
    roof=podium.buffer(-.31).difference(blocks.buffer(1.976)).difference(CUTS.buffer(.691))
    ground=BASE+.058
    # Five red courses and a side branch. The larger turn is
    # here on the plinth, well after the far end of the bridge.
    start=crossing()[0]
    axis=curve(start,(-29.825,48.526),(-41.149,48.175),(-50.213,49.124),
               (-55.528,51.236),(-59.278,55.491),(-63.1,60.751),(-67.219,64.449))
    widths=[12.761,12.754,12.24,11.38,9.627,8.391,7.16,5.122]
    rings=[]
    for i,p in enumerate(axis.coords):
        if not i:continue
        a=axis.coords[i-1]
        f=axis.project(Point(a),normalized=True)*(len(widths)-1)
        j=min(len(widths)-2,int(f))
        r=widths[j]+(widths[j+1]-widths[j])*(f-j)
        rings.append(strip(a,p,r))
        if i>1:rings.append(Point(a).buffer(r/2,quad_segs=7))
    walk=shapely.union_all(rings).buffer(.14).buffer(-.14).simplify(.053)
    walk=walk.union(strip((-22.1,48.66),(-17.44,48.812),12.892)).intersection(clear)
    third=LineString([(-27.685,27.813),(-27.347,47.251)]).buffer(1.409,cap_style=2)
    long=curve((-29.723,27.967),(-35.238,25.663),(-39.67,27.473),(-44.367,31.945),
               (-48.812,34.761),(-49.12,39.422),(-47.178,43.587)).buffer(.854)
    join=strip((-30.218,27.646),(-26.811,27.746),2.681)
    inset=Polygon([(-16.62,10.898),(-19.309,28.37),(-28.326,28.176),
                   (-33.853,22.612),(-22.993,13.915)])
    walk=walk.union(third).union(inset).union(join).intersection(clear)
    # The path from the open north stair crosses the turn in the
    # silver-grey walkway. It reaches the stairs beside V26 in two places.
    small=[curve((-38.87,86.693),NORTH.end,(-38.78,63.24),(-41.77,60.37),
                 (-40.82,56.82),(-45.57,47.81)).buffer(1.758),
           curve((-45.49,51.936),(-49.985,58.423),(-60.418,61.018),
                 (-66.65,66.58),(-62.88,74.72),(-54.89,72.25),(-45.0,75.51),NORTH.end).buffer(1.646),
           curve((-59.27,51.743),(-64.396,55.443),(-66.77,66.39),
                 (-70.58,72.19),(-84.1,78.7)).buffer(1.712),
           LineString(WAYS[1191589270]['xy'][:3]).buffer(1.883,join_style=1),
           curve((-68.083,64.601),(-75.424,69.528),(-85.83,71.84),(-93.677,76.83)).buffer(1.79)]
    branch=shapely.union_all([long,*small]).intersection(clear)
    light=roof_light(w,ground)
    red=[]
    for p,q in [((-25.249,40.524),(-25.387,56.687)),((-33.795,41.41),(-33.538,56.47)),
                ((-40.388,40.813),(-39.573,56.083)),((-46.527,41.621),(-45.278,55.768)),
                ((-52.32,42.299),(-49.84,57.947))]:
        red.append(strip(p,q,2.732).intersection(walk))
    red.extend([third,strip(start,(-25.3,48.66),4.346)])
    foot=walk.union(branch)
    courses=shapely.union_all(red).intersection(foot).difference(light)
    line=courses.buffer(.124,join_style=2).difference(courses).intersection(foot)
    w.slab(foot,BASE+.004,ground-.011,'d3cfc2','stone')
    w.slab(walk.buffer(-.147,join_style=2),ground-.016,ground,'807e80','paving')
    w.slab(branch.buffer(-.137,join_style=2).difference(walk),ground-.01,ground,'917e76','paving')
    w.slab(line,ground-.007,ground+.009,'d0cbbb','stone')
    w.slab(courses,ground-.002,ground+.014,'b06150','paving')
    joints(w,courses,ground+.015,start,.014,.3,.302,'935347',width=.009)
    joints(w,walk.difference(courses).difference(line),ground+.003,start,.011,.504,.51,'767476',width=.009)
    # Turf to either side. The outer wire guard stays clear of the walk.
    court=roof.intersection(Polygon([(-100,28),(-76,2),(-41,14),(-15,12),(-14,64),(-35,109),(-92,92)]))
    grass=court.difference(foot.buffer(.04)).difference(light).simplify(.063)
    w.slab(grass,BASE+.003,ground-.003,'79804c','meadow')
    from .groundcover import sward
    sward(w,grass,ground-.003,274,.82)
    w.rim(grass,ground-.009,ground+.015,.106,'b4b2a0','stone')
    return grass,ground


def bollards(w,grass,ground):
    """Low lamps and white slab seats at the turn, below the tree crowns."""
    for p,a in (((-49.08,56.623),.532),((-56.649,60.873),.87),
                ((-49.049,40.216),.917),((-69.29,57.27),.49),((-54.66,44.569),-.33)):
        if not grass.contains(Point(p).buffer(.872)):continue
        w.box(p,ground+.421,2.181,.627,.112,'d5d3c6',a,'stone')
        for s in (-.736,.736):
            w.box(shift(p,a,s),ground+.19,.127,.602,.419,'aaa89c',a,'stone')
    for i,p in enumerate([(-21.32,44.83),(-26.595,30.137),(-23.43,40.55),(-46.586,56.47),
                         (-55.1,44.45),(-37.962,38.446),(-53.171,61.983),
                         (-59.267,51.791),(-53.68,67.556),(-44.45,61.598),(-35.12,75.871),
                         (-31.621,55.726),(-19.819,55.161),(-27.034,24.652),(-44.225,68.516)]):
        near=nearest_points(grass.buffer(-.281),Point(p))[0]
        if near.distance(Point(p))>2.928:continue
        q=near.coords[0]
        for b,t,r,c,k in ((0,.496,.049,'4f4c45','metal'),(.487,.601,.086,'fce2ad','lamp'),
                  (.597,.628,.098,'494844','metal'),(.023,.064,.118,'50504c','metal')):
            w.pole(q,ground+b,ground+t,r,c,k)
